"""
analytics.py
------------
Contains all chart-building functions used by the Analytics page.
Every function accepts a pandas DataFrame of transactions and returns
a Plotly figure, ready to be rendered with st.plotly_chart().
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Consistent color palette used across all charts
COLOR_SEQUENCE = px.colors.qualitative.Set2


def expense_pie_chart(df: pd.DataFrame):
    """
    Builds a pie chart showing the proportion of total expenses
    contributed by each category.
    """
    expenses = df[df["type"] == "Expense"]
    if expenses.empty:
        return None

    grouped = expenses.groupby("category", as_index=False)["amount"].sum()
    fig = px.pie(
        grouped,
        names="category",
        values="amount",
        title="Expenses by Category",
        hole=0.45,
        color_discrete_sequence=COLOR_SEQUENCE,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(margin=dict(t=60, b=20, l=20, r=20))
    return fig


def monthly_income_vs_expense(df: pd.DataFrame):
    """
    Builds a grouped bar chart comparing total income vs total expenses
    for each month present in the data.
    """
    if df.empty:
        return None

    temp = df.copy()
    temp["month"] = temp["date"].dt.to_period("M").astype(str)
    grouped = temp.groupby(["month", "type"], as_index=False)["amount"].sum()

    fig = px.bar(
        grouped,
        x="month",
        y="amount",
        color="type",
        barmode="group",
        title="Monthly Income vs Expenses",
        color_discrete_map={"Income": "#2ECC71", "Expense": "#E74C3C"},
    )
    fig.update_layout(xaxis_title="Month", yaxis_title="Amount")
    return fig


def daily_spending_trend(df: pd.DataFrame):
    """
    Builds a line chart showing daily total expenses over time,
    useful for spotting spending spikes.
    """
    expenses = df[df["type"] == "Expense"]
    if expenses.empty:
        return None

    grouped = expenses.groupby("date", as_index=False)["amount"].sum().sort_values("date")
    fig = px.line(
        grouped,
        x="date",
        y="amount",
        title="Daily Spending Trend",
        markers=True,
        color_discrete_sequence=["#E74C3C"],
    )
    fig.update_layout(xaxis_title="Date", yaxis_title="Amount Spent")
    return fig


def top_categories_chart(df: pd.DataFrame, top_n: int = 5):
    """
    Builds a horizontal bar chart of the top N spending categories.
    """
    expenses = df[df["type"] == "Expense"]
    if expenses.empty:
        return None

    grouped = (
        expenses.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
        .head(top_n)
    )
    fig = px.bar(
        grouped,
        x="amount",
        y="category",
        orientation="h",
        title=f"Top {top_n} Spending Categories",
        color="amount",
        color_continuous_scale="Reds",
    )
    fig.update_layout(yaxis=dict(autorange="reversed"), xaxis_title="Amount", yaxis_title="")
    return fig


def budget_gauge_chart(spent: float, budget: float):
    """
    Builds a gauge chart showing budget utilization percentage.
    """
    pct = (spent / budget * 100) if budget > 0 else 0
    color = "#2ECC71" if pct < 80 else ("#F39C12" if pct < 100 else "#E74C3C")

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=round(pct, 1),
        number={"suffix": "%"},
        title={"text": "Budget Utilization"},
        gauge={
            "axis": {"range": [0, max(100, pct)]},
            "bar": {"color": color},
            "steps": [
                {"range": [0, 80], "color": "#eafaf1"},
                {"range": [80, 100], "color": "#fef5e7"},
                {"range": [100, max(100, pct)], "color": "#fdedec"},
            ],
        },
    ))
    fig.update_layout(height=300, margin=dict(t=50, b=10, l=20, r=20))
    return fig
