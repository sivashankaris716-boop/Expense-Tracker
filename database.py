"""
database.py
------------
Handles all database operations for the Smart Expense Tracker.
Uses SQLite for lightweight, file-based persistent storage.

Tables:
    transactions -> stores every income/expense record
    budget       -> stores the single monthly budget value set by the user
"""

import sqlite3
import pandas as pd
from datetime import datetime
from contextlib import contextmanager

DB_NAME = "expense_tracker.db"


@contextmanager
def get_connection():
    """
    Context manager that yields a SQLite connection and guarantees
    it is closed properly, even if an error occurs.
    """
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """
    Creates the required tables if they do not already exist.
    Should be called once at application startup.
    """
    with get_connection() as conn:
        cursor = conn.cursor()

        # Main transactions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL CHECK(type IN ('Income', 'Expense')),
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Budget table - only ever holds one row (id = 1)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS budget (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                monthly_budget REAL NOT NULL DEFAULT 0
            )
        """)

        # Ensure a default budget row exists
        cursor.execute("""
            INSERT OR IGNORE INTO budget (id, monthly_budget) VALUES (1, 0)
        """)

        conn.commit()


def add_transaction(t_type: str, amount: float, category: str, date, description: str = ""):
    """
    Inserts a new transaction into the database.

    Args:
        t_type: 'Income' or 'Expense'
        amount: transaction amount (must be positive)
        category: category name
        date: transaction date (datetime.date or string 'YYYY-MM-DD')
        description: optional free-text note
    """
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if t_type not in ("Income", "Expense"):
        raise ValueError("Transaction type must be 'Income' or 'Expense'.")

    date_str = date.strftime("%Y-%m-%d") if hasattr(date, "strftime") else str(date)

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO transactions (type, amount, category, date, description)
               VALUES (?, ?, ?, ?, ?)""",
            (t_type, amount, category, date_str, description),
        )
        conn.commit()


def get_all_transactions() -> pd.DataFrame:
    """
    Returns all transactions as a pandas DataFrame, sorted by date (newest first).
    """
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM transactions ORDER BY date DESC, id DESC", conn
        )
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
    return df


def delete_transaction(transaction_id: int) -> bool:
    """Deletes a transaction by its ID and returns whether anything was removed."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
        conn.commit()
        return cursor.rowcount > 0


def update_transaction(transaction_id: int, t_type: str, amount: float,
                        category: str, date, description: str):
    """Updates an existing transaction with new values."""
    date_str = date.strftime("%Y-%m-%d") if hasattr(date, "strftime") else str(date)
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE transactions
               SET type = ?, amount = ?, category = ?, date = ?, description = ?
               WHERE id = ?""",
            (t_type, amount, category, date_str, description, transaction_id),
        )
        conn.commit()


def set_budget(amount: float):
    """Sets (overwrites) the monthly budget."""
    if amount < 0:
        raise ValueError("Budget cannot be negative.")
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE budget SET monthly_budget = ? WHERE id = 1", (amount,))
        conn.commit()


def get_budget() -> float:
    """Returns the currently set monthly budget."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT monthly_budget FROM budget WHERE id = 1")
        row = cursor.fetchone()
    return row[0] if row else 0.0
