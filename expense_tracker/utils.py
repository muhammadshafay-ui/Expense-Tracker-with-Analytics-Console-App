"""Utility helper functions."""

from datetime import datetime


def parse_date(date_str: str) -> datetime:
    """Parse a date string in YYYY-MM-DD format."""
    return datetime.strptime(date_str, "%Y-%m-%d")


def format_currency(amount: float) -> str:
    """Format amount as currency."""
    return f"${amount:,.2f}"


def validate_amount(amount: float) -> bool:
    """Validate that amount is a positive number."""
    return amount > 0
