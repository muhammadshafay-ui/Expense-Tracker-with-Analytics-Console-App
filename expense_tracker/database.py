"""SQLite database connection & schema management."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATABASE_PATH = Path(__file__).parent.parent / "expenses.db"


@contextmanager
def get_connection():
    """Context manager for database connections."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    """Initialize database and create tables if they don't exist."""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                date TEXT NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                category TEXT PRIMARY KEY,
                budget_limit REAL NOT NULL
            )
        """)
        
        conn.commit()


def insert_expense(amount: float, category: str, description: str | None, date: str) -> int:
    """Insert a new expense record. Returns the expense ID."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO expenses (amount, category, description, date) VALUES (?, ?, ?, ?)",
            (amount, category, description, date)
        )
        conn.commit()
        return cursor.lastrowid


def get_all_expenses() -> list[dict]:
    """Retrieve all expenses ordered by date descending."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
        return [dict(row) for row in cursor.fetchall()]


def delete_expense(expense_id: int) -> bool:
    """Delete an expense by ID. Returns True if deleted, False if not found."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()
        return cursor.rowcount > 0


def delete_multiple_expenses(expense_ids: list[int]) -> tuple[list[int], list[int]]:
    """
    Delete multiple expenses by ID in a single query.

    Args:
        expense_ids: List of expense IDs to delete.

    Returns:
        Tuple of (deleted_ids, not_found_ids):
            - deleted_ids: IDs that were successfully deleted
            - not_found_ids: IDs that didn't exist in the database
    """
    if not expense_ids:
        return [], []

    with get_connection() as conn:
        cursor = conn.cursor()

        # First, check which IDs exist
        placeholders = ",".join("?" * len(expense_ids))
        cursor.execute(
            f"SELECT id FROM expenses WHERE id IN ({placeholders})",
            expense_ids
        )
        existing_ids = {row["id"] for row in cursor.fetchall()}

        # Determine which IDs exist and which don't
        deleted_ids = [id for id in expense_ids if id in existing_ids]
        not_found_ids = [id for id in expense_ids if id not in existing_ids]

        # Delete existing expenses in a single query
        if deleted_ids:
            placeholders = ",".join("?" * len(deleted_ids))
            cursor.execute(
                f"DELETE FROM expenses WHERE id IN ({placeholders})",
                deleted_ids
            )
            conn.commit()

        return deleted_ids, not_found_ids


def get_monthly_expenses(month_yyyy_mm: str) -> list[dict]:
    """Retrieve expenses for a specific month (YYYY-MM format)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM expenses WHERE date LIKE ? ORDER BY date DESC",
            (f"{month_yyyy_mm}%",)
        )
        return [dict(row) for row in cursor.fetchall()]


def set_budget(category: str, limit: float) -> None:
    """Set or update budget limit for a category."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO budgets (category, budget_limit) VALUES (?, ?)",
            (category, limit)
        )
        conn.commit()


def get_budget(category: str) -> dict | None:
    """Get budget for a specific category."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM budgets WHERE category = ?", (category,))
        row = cursor.fetchone()
        return dict(row) if row else None


def get_all_budgets() -> list[dict]:
    """Retrieve all budget records."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM budgets")
        return [dict(row) for row in cursor.fetchall()]
