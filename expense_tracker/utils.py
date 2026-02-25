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


def parse_id_input(input_string: str) -> list[int]:
    """
    Parse expense ID input string into a list of unique integers.

    Supports:
        - Comma-separated IDs: "1,3,5" → [1, 3, 5]
        - Ranges: "2-6" → [2, 3, 4, 5, 6]
        - Combinations: "1,3,7-10" → [1, 3, 7, 8, 9, 10]
        - Single ID: "5" → [5]

    Args:
        input_string: String containing IDs, ranges, or combinations.

    Returns:
        Sorted list of unique positive integers.

    Raises:
        ValueError: If input is empty, contains invalid format, or non-positive IDs.
    """
    if not input_string or not input_string.strip():
        raise ValueError("Input cannot be empty.")

    result = set()
    segments = input_string.replace(" ", "").split(",")

    for segment in segments:
        if not segment:
            raise ValueError(f"Empty segment in input: '{input_string}'")

        if "-" in segment:
            # Handle range (e.g., "2-6")
            parts = segment.split("-")
            if len(parts) != 2:
                raise ValueError(f"Invalid range format: '{segment}'. Use format like '2-6'.")

            try:
                start = int(parts[0])
                end = int(parts[1])
            except ValueError:
                raise ValueError(f"Invalid range: '{segment}'. Both values must be integers.")

            if start <= 0 or end <= 0:
                raise ValueError(f"Invalid range: '{segment}'. IDs must be positive integers.")

            if start > end:
                raise ValueError(f"Invalid range: '{segment}'. Start must be less than or equal to end.")

            result.update(range(start, end + 1))
        else:
            # Handle single ID
            try:
                id_value = int(segment)
            except ValueError:
                raise ValueError(f"Invalid ID: '{segment}'. Must be a positive integer.")

            if id_value <= 0:
                raise ValueError(f"Invalid ID: '{segment}'. Must be a positive integer.")

            result.add(id_value)

    if not result:
        raise ValueError("No valid IDs found in input.")

    return sorted(result)
