"""Analytics and statistical calculations for expense data."""

from collections import defaultdict


def calculate_monthly_metrics(expenses: list[dict], month_yyyy_mm: str) -> dict:
    """
    Calculate analytics metrics for a list of expenses within a specific month.
    
    Args:
        expenses: List of expense dicts with keys: amount, category, date
        month_yyyy_mm: Month filter in YYYY-MM format
    
    Returns:
        Dictionary with computed metrics
    """
    # Filter expenses for the specified month
    monthly_expenses = [e for e in expenses if e["date"].startswith(month_yyyy_mm)]
    
    if not monthly_expenses:
        return {
            "month": month_yyyy_mm,
            "total": 0,
            "count": 0,
            "category_breakdown": {},
            "highest_category": None,
            "daily_average": 0,
            "days_with_expenses": 0,
        }
    
    # Total spending
    total = sum(e["amount"] for e in monthly_expenses)
    
    # Category breakdown
    category_breakdown: dict[str, float] = defaultdict(float)
    for e in monthly_expenses:
        category_breakdown[e["category"]] += e["amount"]
    category_breakdown = dict(category_breakdown)
    
    # Highest spending category
    highest_category = max(category_breakdown, key=category_breakdown.get) if category_breakdown else None
    
    # Daily average
    days_with_expenses = len(set(e["date"] for e in monthly_expenses))
    daily_average = total / days_with_expenses if days_with_expenses > 0 else 0
    
    return {
        "month": month_yyyy_mm,
        "total": round(total, 2),
        "count": len(monthly_expenses),
        "category_breakdown": {k: round(v, 2) for k, v in category_breakdown.items()},
        "highest_category": highest_category,
        "daily_average": round(daily_average, 2),
        "days_with_expenses": days_with_expenses,
    }


def calculate_category_trends(expenses: list[dict], categories: list[str] | None = None) -> dict[str, dict]:
    """
    Calculate spending trends per category across all months.
    
    Returns:
        Dict mapping category to {total, count, average}
    """
    if categories is None:
        categories = list(set(e["category"] for e in expenses))
    
    trends = {}
    for category in categories:
        cat_expenses = [e for e in expenses if e["category"] == category]
        total = sum(e["amount"] for e in cat_expenses)
        count = len(cat_expenses)
        trends[category] = {
            "total": round(total, 2),
            "count": count,
            "average": round(total / count, 2) if count > 0 else 0,
        }
    
    return trends


def get_spending_distribution(expenses: list[dict]) -> dict:
    """
    Analyze spending distribution by amount ranges.
    
    Returns:
        Dict with ranges: small (<50), medium (50-200), large (>200)
    """
    distribution = {"small": 0, "medium": 0, "large": 0}
    
    for e in expenses:
        amount = e["amount"]
        if amount < 50:
            distribution["small"] += 1
        elif amount <= 200:
            distribution["medium"] += 1
        else:
            distribution["large"] += 1
    
    return distribution
