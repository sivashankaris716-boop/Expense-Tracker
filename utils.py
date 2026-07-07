"""
utils.py
--------
Shared helper functions used across the app: default categories,
filtering logic, currency formatting, and CSV export helpers.
"""

import pandas as pd
import io

# Default categories available when adding a transaction
DEFAULT_CATEGORIES = [
    "Food", "Transport", "Shopping", "Entertainment",
    "Bills", "Education", "Health", "Salary", "Others",
]


def format_currency(amount: float) -> str:
    """Formats a number as an Indian-Rupee-style currency string."""
    return f"₹{amount:,.2f}"


def build_transaction_label(transaction) -> str:
    """Builds a concise, human-friendly label for a transaction row."""
    date_value = transaction["date"]
    if hasattr(date_value, "strftime"):
        date_text = date_value.strftime("%Y-%m-%d")
    else:
        date_text = str(date_value)

    amount = float(transaction["amount"])
    return f"{date_text} | {transaction['type']} | {transaction['category']} | {format_currency(amount)}"


def filter_transactions(df: pd.DataFrame, start_date=None, end_date=None,
                         category=None, t_type=None, search_text=None) -> pd.DataFrame:
    """
    Applies a combination of filters to the transactions DataFrame.
    Any filter left as None/'All' is skipped.
    """
    filtered = df.copy()

    if filtered.empty:
        return filtered

    if start_date is not None:
        filtered = filtered[filtered["date"] >= pd.to_datetime(start_date)]
    if end_date is not None:
        filtered = filtered[filtered["date"] <= pd.to_datetime(end_date)]
    if category and category != "All":
        filtered = filtered[filtered["category"] == category]
    if t_type and t_type != "All":
        filtered = filtered[filtered["type"] == t_type]
    if search_text:
        filtered = filtered[
            filtered["description"].str.contains(search_text, case=False, na=False)
        ]

    return filtered


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Converts a DataFrame to CSV bytes suitable for st.download_button."""
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    return buffer.getvalue().encode("utf-8")


def build_summary_report(df: pd.DataFrame, budget: float) -> str:
    """
    Builds a plain-text summary report (income, expenses, balance,
    budget utilization, top category) suitable for export as .txt/.csv.
    """
    income_total = df[df["type"] == "Income"]["amount"].sum() if not df.empty else 0
    expense_total = df[df["type"] == "Expense"]["amount"].sum() if not df.empty else 0
    balance = income_total - expense_total
    utilization = (expense_total / budget * 100) if budget > 0 else 0

    top_cat = "N/A"
    if not df.empty:
        expenses = df[df["type"] == "Expense"]
        if not expenses.empty:
            top_cat = expenses.groupby("category")["amount"].sum().idxmax()

    report_lines = [
        "SMART EXPENSE TRACKER - SUMMARY REPORT",
        "=" * 45,
        f"Total Income:        {format_currency(income_total)}",
        f"Total Expenses:      {format_currency(expense_total)}",
        f"Current Balance:     {format_currency(balance)}",
        f"Monthly Budget:      {format_currency(budget)}",
        f"Budget Utilization:  {utilization:.1f}%",
        f"Top Spending Category: {top_cat}",
        "=" * 45,
        f"Total Transactions:  {len(df)}",
    ]
    return "\n".join(report_lines)
