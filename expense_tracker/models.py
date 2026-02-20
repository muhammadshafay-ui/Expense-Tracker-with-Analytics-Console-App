"""Data classes for expense tracker entities."""

from dataclasses import dataclass


@dataclass
class Expense:
    """Represents an expense record."""
    id: int
    amount: float
    category: str
    description: str | None
    date: str


@dataclass
class Budget:
    """Represents a budget limit for a category."""
    category: str
    budget_limit: float
