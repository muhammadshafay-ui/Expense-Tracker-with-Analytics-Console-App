"""Business logic layer for expense tracker."""

from datetime import date

from . import database
from .models import Expense, Budget


def add_expense(amount: float, category: str, description: str | None = None, date_str: str | None = None) -> Expense:
    """Add a new expense. Uses today's date if not provided."""
    if date_str is None:
        date_str = date.today().isoformat()
    
    expense_id = database.insert_expense(amount, category, description, date_str)
    return Expense(id=expense_id, amount=amount, category=category, description=description, date=date_str)


def list_expenses() -> list[Expense]:
    """Retrieve all expenses."""
    rows = database.get_all_expenses()
    return [Expense(**row) for row in rows]


def remove_expense(expense_id: int) -> bool:
    """Delete an expense by ID."""
    return database.delete_expense(expense_id)


def remove_expenses(ids: list[int]) -> dict:
    """
    Delete multiple expenses by ID.

    Args:
        ids: List of expense IDs to delete.

    Returns:
        Dictionary with:
            - "deleted": list of IDs that were successfully deleted
            - "not_found": list of IDs that didn't exist
    """
    deleted_ids, not_found_ids = database.delete_multiple_expenses(ids)
    return {
        "deleted": deleted_ids,
        "not_found": not_found_ids,
    }


def get_monthly_summary(month_yyyy_mm: str) -> dict:
    """Get summary of expenses for a specific month."""
    expenses = database.get_monthly_expenses(month_yyyy_mm)
    
    total = sum(e["amount"] for e in expenses)
    by_category: dict[str, float] = {}
    for e in expenses:
        cat = e["category"]
        by_category[cat] = by_category.get(cat, 0) + e["amount"]
    
    return {
        "month": month_yyyy_mm,
        "total": total,
        "count": len(expenses),
        "by_category": by_category,
    }


def set_category_budget(category: str, limit: float) -> Budget:
    """Set budget limit for a category."""
    database.set_budget(category, limit)
    return Budget(category=category, budget_limit=limit)


def check_budget_status(month_yyyy_mm: str) -> list[dict]:
    """
    Check budget status for the given month.

    Returns a list of dicts with:
        - category
        - spent
        - limit
        - percentage (0-100)
        - exceeded (bool)
    """
    budgets = database.get_all_budgets()
    summary = get_monthly_summary(month_yyyy_mm)
    spent_by_category = summary["by_category"]

    results = []
    for budget in budgets:
        category = budget["category"]
        limit = budget["budget_limit"]
        spent = spent_by_category.get(category, 0)
        percentage = (spent / limit * 100) if limit > 0 else 0
        exceeded = spent > limit

        results.append({
            "category": category,
            "spent": spent,
            "limit": limit,
            "percentage": round(percentage, 1),
            "exceeded": exceeded,
        })

    return results
