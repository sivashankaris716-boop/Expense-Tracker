"""
ai_insights.py
--------------
Generates rule-based "smart" financial insights from transaction data.
No external AI API is required — insights are derived from statistical
analysis of the user's own data (highest category, savings rate, trends).
"""

import pandas as pd
from datetime import timedelta


def generate_insights(df: pd.DataFrame, budget: float = 0.0) -> list:
    """
    Analyzes the transactions DataFrame and returns a list of
    human-readable insight strings.
    """
    insights = []

    if df.empty:
        insights.append("📊 Add some transactions to start receiving personalized insights!")
        return insights

    income_total = df[df["type"] == "Income"]["amount"].sum()
    expense_total = df[df["type"] == "Expense"]["amount"].sum()
    savings = income_total - expense_total

    # --- Highest spending category ---
    expenses = df[df["type"] == "Expense"]
    if not expenses.empty:
        top_cat = expenses.groupby("category")["amount"].sum().idxmax()
        top_amt = expenses.groupby("category")["amount"].sum().max()
        insights.append(
            f"🏆 Your highest spending category is **{top_cat}**, totaling ₹{top_amt:,.2f}."
        )

    # --- Estimated monthly savings ---
    if income_total > 0:
        savings_rate = (savings / income_total) * 100
        if savings > 0:
            insights.append(
                f"💰 Estimated savings: ₹{savings:,.2f} ({savings_rate:.1f}% of income). Great job!"
            )
        else:
            insights.append(
                f"⚠️ You're spending more than you earn by ₹{abs(savings):,.2f}. Consider cutting back."
            )
    else:
        insights.append("ℹ️ No income recorded yet — add income transactions for savings insights.")

    # --- Suggestion to reduce unnecessary expenses ---
    discretionary = expenses[expenses["category"].isin(["Entertainment", "Shopping"])]
    if not discretionary.empty and expense_total > 0:
        disc_pct = (discretionary["amount"].sum() / expense_total) * 100
        if disc_pct > 20:
            insights.append(
                f"🛍️ Entertainment & Shopping make up {disc_pct:.1f}% of expenses — "
                "consider setting a stricter limit on these categories."
            )

    # --- Weekly spending summary ---
    if not expenses.empty:
        last_week = expenses[expenses["date"] >= (expenses["date"].max() - timedelta(days=7))]
        if not last_week.empty:
            week_total = last_week["amount"].sum()
            insights.append(f"📅 You spent ₹{week_total:,.2f} in the last 7 days of recorded data.")

    # --- Budget-based insight ---
    if budget > 0:
        used_pct = (expense_total / budget) * 100
        if used_pct >= 100:
            insights.append("🚨 You have exceeded your monthly budget! Review your expenses immediately.")
        elif used_pct >= 80:
            insights.append(f"⚠️ You've used {used_pct:.1f}% of your monthly budget. Slow down on spending.")
        else:
            insights.append(f"✅ You're within budget — {used_pct:.1f}% utilized so far.")

    return insights
