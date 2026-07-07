"""
app.py
------
Main entry point for the Smart Expense Tracker Streamlit application.
Wires together the database, analytics, ai_insights, and utils modules
into a multi-page dashboard experience navigated via the sidebar.
"""

import streamlit as st
import pandas as pd
from datetime import date

import database as db
import analytics as an
import ai_insights as ai
import utils

# ------------------------------------------------------------------
# PAGE CONFIG & INITIAL SETUP
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

db.init_db()  # Create tables if they don't exist yet

# Session state defaults
if "theme" not in st.session_state:
    st.session_state.theme = "Light"
if "edit_id" not in st.session_state:
    st.session_state.edit_id = None
if "pending_delete_id" not in st.session_state:
    st.session_state.pending_delete_id = None
if "pending_delete_label" not in st.session_state:
    st.session_state.pending_delete_label = None


# ------------------------------------------------------------------
# THEME (DARK / LIGHT MODE) STYLING
# ------------------------------------------------------------------
def inject_theme_css(theme: str):
    """Injects custom CSS depending on the selected theme."""
    if theme == "Dark":
        bg, card_bg, text, accent = "#0E1117", "#1E222A", "#FAFAFA", "#4FD1C5"
    else:
        bg, card_bg, text, accent = "#F7F9FB", "#FFFFFF", "#1A1A1A", "#4A90E2"

    st.markdown(f"""
        <style>
            .stApp {{ background-color: {bg}; color: {text}; }}
            .metric-card {{
                background-color: {card_bg};
                border-radius: 14px;
                padding: 20px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.08);
                border-left: 6px solid {accent};
                text-align: center;
            }}
            .metric-card h3 {{ margin: 0; font-size: 15px; color: {text}; opacity: 0.75; }}
            .metric-card h1 {{ margin: 5px 0 0 0; font-size: 28px; color: {accent}; }}
            .insight-box {{
                background-color: {card_bg};
                border-radius: 10px;
                padding: 14px 18px;
                margin-bottom: 10px;
                border-left: 5px solid {accent};
            }}
        </style>
    """, unsafe_allow_html=True)


# ------------------------------------------------------------------
# REUSABLE UI COMPONENTS
# ------------------------------------------------------------------
def metric_card(label: str, value: str, emoji: str):
    """Renders a single colorful metric card using custom HTML/CSS."""
    st.markdown(f"""
        <div class="metric-card">
            <h3>{emoji} {label}</h3>
            <h1>{value}</h1>
        </div>
    """, unsafe_allow_html=True)


def get_income_expense_balance(df: pd.DataFrame):
    """Computes total income, total expenses, and balance from a DataFrame."""
    income = df[df["type"] == "Income"]["amount"].sum() if not df.empty else 0.0
    expense = df[df["type"] == "Expense"]["amount"].sum() if not df.empty else 0.0
    return income, expense, income - expense


def clear_delete_state():
    """Resets the pending delete state used for confirmation prompts."""
    st.session_state.pending_delete_id = None
    st.session_state.pending_delete_label = None


def render_delete_controls(row: pd.Series, key_prefix: str = ""):
    """Renders delete controls with confirmation for a single transaction row."""
    transaction_id = int(row["id"])
    label = utils.build_transaction_label(row)

    if st.session_state.pending_delete_id == transaction_id:
        st.warning(f"Delete this transaction?\n{label}")
        col_confirm, col_cancel = st.columns(2)
        with col_confirm:
            if st.button("✅ Confirm Delete", key=f"{key_prefix}confirm_{transaction_id}", use_container_width=True):
                try:
                    deleted = db.delete_transaction(transaction_id)
                    if not deleted:
                        raise ValueError("The transaction could not be found.")
                    clear_delete_state()
                    st.success("Transaction deleted successfully!")
                    st.rerun()
                except Exception as exc:
                    clear_delete_state()
                    st.error(f"❌ Failed to delete transaction: {exc}")
                    st.rerun()
        with col_cancel:
            if st.button("❌ Cancel", key=f"{key_prefix}cancel_{transaction_id}", use_container_width=True):
                clear_delete_state()
                st.rerun()
        return

    if st.button("🗑️ Delete", key=f"{key_prefix}delete_{transaction_id}", use_container_width=True):
        st.session_state.pending_delete_id = transaction_id
        st.session_state.pending_delete_label = label
        st.rerun()


# ------------------------------------------------------------------
# PAGE: DASHBOARD
# ------------------------------------------------------------------
def page_dashboard(df: pd.DataFrame, budget: float):
    st.title("💰 Smart Expense Tracker")
    st.caption("Your personal finance command center")

    income, expense, balance = get_income_expense_balance(df)
    remaining_budget = budget - expense

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        metric_card("Total Income", utils.format_currency(income), "📈")
    with col2:
        metric_card("Total Expenses", utils.format_currency(expense), "📉")
    with col3:
        metric_card("Current Balance", utils.format_currency(balance), "🏦")
    with col4:
        metric_card("Budget Remaining", utils.format_currency(remaining_budget), "🎯")

    st.markdown("---")

    col_a, col_b = st.columns(2)
    with col_a:
        fig = an.expense_pie_chart(df)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No expense data yet to display a category breakdown.")
    with col_b:
        fig = an.monthly_income_vs_expense(df)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No data yet to compare income vs expenses.")

    st.subheader("🧾 Recent Transactions")
    if df.empty:
        st.info("No transactions recorded yet. Add one from the sidebar!")
    else:
        recent = df.head(8).copy()
        for _, row in recent.iterrows():
            st.markdown(f"<div class='insight-box'>{utils.build_transaction_label(row)}</div>", unsafe_allow_html=True)
            col_left, col_right = st.columns([4, 1])
            with col_left:
                st.caption(f"Description: {row['description'] or '—'}")
            with col_right:
                render_delete_controls(row, key_prefix="dashboard_")
            st.markdown("---")


# ------------------------------------------------------------------
# PAGE: ADD TRANSACTION
# ------------------------------------------------------------------
def page_add_transaction():
    st.title("➕ Add Transaction")

    with st.form("add_transaction_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            t_type = st.selectbox("Transaction Type", ["Expense", "Income"])
            amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0, format="%.2f")
            t_date = st.date_input("Date", value=date.today())
        with col2:
            category = st.selectbox("Category", utils.DEFAULT_CATEGORIES)
            description = st.text_input("Description (optional)")

        submitted = st.form_submit_button("💾 Save Transaction", use_container_width=True)

        if submitted:
            try:
                db.add_transaction(t_type, amount, category, t_date, description)
                st.success(f"✅ {t_type} of {utils.format_currency(amount)} added successfully!")
                st.rerun()
            except ValueError as e:
                st.error(f"❌ {e}")


# ------------------------------------------------------------------
# PAGE: ANALYTICS
# ------------------------------------------------------------------
def page_analytics(df: pd.DataFrame):
    st.title("📊 Analytics")

    if df.empty:
        st.info("Add some transactions to unlock analytics.")
        return

    tab1, tab2, tab3, tab4 = st.tabs(
        ["🥧 By Category", "📅 Monthly Trend", "📈 Daily Trend", "🏆 Top Categories"]
    )
    with tab1:
        fig = an.expense_pie_chart(df)
        st.plotly_chart(fig, use_container_width=True) if fig else st.info("No expense data.")
    with tab2:
        fig = an.monthly_income_vs_expense(df)
        st.plotly_chart(fig, use_container_width=True) if fig else st.info("No data.")
    with tab3:
        fig = an.daily_spending_trend(df)
        st.plotly_chart(fig, use_container_width=True) if fig else st.info("No expense data.")
    with tab4:
        fig = an.top_categories_chart(df)
        st.plotly_chart(fig, use_container_width=True) if fig else st.info("No expense data.")

    st.subheader("🧾 All Transactions")
    if df.empty:
        st.info("No transactions to display yet.")
    else:
        for _, row in df.iterrows():
            st.markdown(f"<div class='insight-box'>{utils.build_transaction_label(row)}</div>", unsafe_allow_html=True)
            col_left, col_right = st.columns([4, 1])
            with col_left:
                st.caption(f"Description: {row['description'] or '—'}")
            with col_right:
                render_delete_controls(row, key_prefix="analytics_")
            st.markdown("---")


# ------------------------------------------------------------------
# PAGE: BUDGET MANAGER
# ------------------------------------------------------------------
def page_budget_manager(df: pd.DataFrame, budget: float):
    st.title("🎯 Budget Manager")

    with st.form("budget_form"):
        new_budget = st.number_input(
            "Set your monthly budget (₹)", min_value=0.0, value=float(budget), step=100.0
        )
        if st.form_submit_button("💾 Save Budget"):
            db.set_budget(new_budget)
            st.success("✅ Budget updated!")
            st.rerun()

    st.markdown("---")

    _, expense, _ = get_income_expense_balance(df)
    if budget > 0:
        pct = min(expense / budget, 1.5)
        st.subheader("Budget Utilization")
        st.progress(min(pct, 1.0))

        col1, col2 = st.columns([2, 1])
        with col1:
            fig = an.budget_gauge_chart(expense, budget)
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            st.metric("Spent", utils.format_currency(expense))
            st.metric("Budget", utils.format_currency(budget))
            st.metric("Remaining", utils.format_currency(budget - expense))

        used_pct = (expense / budget) * 100
        if used_pct >= 100:
            st.error(f"🚨 Danger! You have exceeded your budget by {used_pct - 100:.1f}%.")
        elif used_pct >= 80:
            st.warning(f"⚠️ Warning: You've used {used_pct:.1f}% of your budget.")
        else:
            st.success(f"✅ You're on track — {used_pct:.1f}% of budget used.")
    else:
        st.info("Set a monthly budget above to track your utilization.")


# ------------------------------------------------------------------
# PAGE: AI INSIGHTS
# ------------------------------------------------------------------
def page_ai_insights(df: pd.DataFrame, budget: float):
    st.title("🤖 AI Insights")
    st.caption("Smart, data-driven observations about your spending habits")

    insights = ai.generate_insights(df, budget)
    for insight in insights:
        st.markdown(f'<div class="insight-box">{insight}</div>', unsafe_allow_html=True)


# ------------------------------------------------------------------
# PAGE: SEARCH & FILTERS (also supports edit/delete)
# ------------------------------------------------------------------
def page_search_filters(df: pd.DataFrame):
    st.title("🔍 Search & Filters")

    col1, col2, col3 = st.columns(3)
    with col1:
        t_type = st.selectbox("Transaction Type", ["All", "Income", "Expense"])
    with col2:
        category = st.selectbox("Category", ["All"] + utils.DEFAULT_CATEGORIES)
    with col3:
        search_text = st.text_input("Search Description")

    col4, col5 = st.columns(2)
    with col4:
        start_date = st.date_input("From", value=None)
    with col5:
        end_date = st.date_input("To", value=None)

    filtered = utils.filter_transactions(
        df, start_date or None, end_date or None, category, t_type, search_text
    )

    st.subheader(f"Results: {len(filtered)} transaction(s)")

    if filtered.empty:
        st.info("No transactions match your filters.")
        return

    for _, row in filtered.iterrows():
        with st.expander(
            f"{row['date'].strftime('%Y-%m-%d')} | {row['type']} | {row['category']} | "
            f"{utils.format_currency(row['amount'])}"
        ):
            st.write(f"**Description:** {row['description'] or '—'}")
            col_e, col_d = st.columns(2)
            with col_e:
                if st.button("✏️ Edit", key=f"edit_{row['id']}"):
                    st.session_state.edit_id = int(row["id"])
                    st.rerun()
            with col_d:
                render_delete_controls(row, key_prefix=f"search_{row['id']}_")

    # --- Edit form appears when a transaction is selected for editing ---
    if st.session_state.edit_id is not None:
        st.markdown("---")
        st.subheader("✏️ Edit Transaction")
        record = df[df["id"] == st.session_state.edit_id].iloc[0]

        with st.form("edit_form"):
            e_type = st.selectbox("Type", ["Expense", "Income"],
                                   index=0 if record["type"] == "Expense" else 1)
            e_amount = st.number_input("Amount", min_value=0.0, value=float(record["amount"]))
            e_category = st.selectbox(
                "Category", utils.DEFAULT_CATEGORIES,
                index=utils.DEFAULT_CATEGORIES.index(record["category"])
                if record["category"] in utils.DEFAULT_CATEGORIES else 0,
            )
            e_date = st.date_input("Date", value=record["date"].date())
            e_desc = st.text_input("Description", value=record["description"] or "")

            col_save, col_cancel = st.columns(2)
            with col_save:
                if st.form_submit_button("💾 Save Changes"):
                    db.update_transaction(
                        st.session_state.edit_id, e_type, e_amount, e_category, e_date, e_desc
                    )
                    st.session_state.edit_id = None
                    st.success("Transaction updated.")
                    st.rerun()
            with col_cancel:
                if st.form_submit_button("❌ Cancel"):
                    st.session_state.edit_id = None
                    st.rerun()


# ------------------------------------------------------------------
# PAGE: EXPORT
# ------------------------------------------------------------------
def page_export(df: pd.DataFrame, budget: float):
    st.title("📤 Export Data")

    st.subheader("Export Transactions")
    if df.empty:
        st.info("No transactions to export yet.")
    else:
        csv_bytes = utils.dataframe_to_csv_bytes(df)
        st.download_button(
            "⬇️ Download Transactions (CSV)", data=csv_bytes,
            file_name="transactions.csv", mime="text/csv", use_container_width=True,
        )

    st.markdown("---")
    st.subheader("Export Summary Report")
    report_text = utils.build_summary_report(df, budget)
    st.code(report_text, language=None)
    st.download_button(
        "⬇️ Download Summary Report (TXT)", data=report_text.encode("utf-8"),
        file_name="summary_report.txt", mime="text/plain", use_container_width=True,
    )


# ------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ------------------------------------------------------------------
def sidebar_navigation():
    st.sidebar.title("💰 Expense Tracker")
    st.sidebar.markdown("---")

    st.session_state.theme = st.sidebar.radio(
        "🌗 Theme", ["Light", "Dark"],
        index=0 if st.session_state.theme == "Light" else 1,
        horizontal=True,
    )

    page = st.sidebar.radio(
        "Navigate",
        [
            "🏠 Dashboard", "➕ Add Transaction", "📊 Analytics",
            "🎯 Budget Manager", "🤖 AI Insights", "🔍 Search & Filters", "📤 Export",
        ],
    )
    st.sidebar.markdown("---")
    st.sidebar.caption("Built with ❤️ using Streamlit, Pandas & Plotly")
    return page


# ------------------------------------------------------------------
# MAIN APP DRIVER
# ------------------------------------------------------------------
def main():
    inject_theme_css(st.session_state.theme)
    page = sidebar_navigation()

    df = db.get_all_transactions()
    budget = db.get_budget()

    if page == "🏠 Dashboard":
        page_dashboard(df, budget)
    elif page == "➕ Add Transaction":
        page_add_transaction()
    elif page == "📊 Analytics":
        page_analytics(df)
    elif page == "🎯 Budget Manager":
        page_budget_manager(df, budget)
    elif page == "🤖 AI Insights":
        page_ai_insights(df, budget)
    elif page == "🔍 Search & Filters":
        page_search_filters(df)
    elif page == "📤 Export":
        page_export(df, budget)


if __name__ == "__main__":
    main()
