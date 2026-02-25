"""CLI entry point for Expense Tracker using Typer and Rich."""

from datetime import date
from typing import Callable, Optional

import typer
from rich.console import Console
from rich.table import Table
from rich import box
from rich.prompt import Prompt
from rich.panel import Panel
from rich.text import Text

from . import services
from . import analytics
from . import database
from .utils import parse_date, format_currency, validate_amount, parse_id_input

app = typer.Typer(help="Terminal Expense Tracker with Analytics")
console = Console(legacy_windows=True)

# Budget subcommand group
budget_app = typer.Typer()
app.add_typer(budget_app, name="budget")


# =============================================================================
# UI Helper Functions
# =============================================================================

def clear_screen():
    """Clear the console screen."""
    import os
    os.system("cls" if os.name == "nt" else "clear")
    console.clear()


def show_error(message: str):
    """Display an error message in red panel."""
    console.print(Panel(f"[red]{message}[/red]", style="red", title="Error"))


def show_success(message: str):
    """Display a success message in green panel."""
    console.print(Panel(f"[green]{message}[/green]", style="green", title="Success"))


def show_info(message: str):
    """Display an info message in yellow panel."""
    console.print(Panel(f"[yellow]{message}[/yellow]", style="yellow", title="Info"))


def _render_bar(value: float, max_value: float, max_width: int = 30) -> str:
    """Render a proportional colored bar chart."""
    if max_value == 0 or value == 0:
        return ""
    bar_width = max(1, int((value / max_value) * max_width))
    return "[green]" + "#" * bar_width + "[/green]"


# =============================================================================
# Action Functions (call services layer - reusable by any UI)
# =============================================================================

def action_add_expense() -> bool:
    """Handle adding expense interactively. Returns True on success."""
    try:
        amount_str = Prompt.ask("Amount")
        amount = float(amount_str)
        if not validate_amount(amount):
            show_error("Amount must be positive.")
            return False
    except ValueError:
        show_error("Amount must be a valid number.")
        return False

    category = Prompt.ask("Category").strip()
    if not category:
        show_error("Category cannot be empty.")
        return False

    description = Prompt.ask("Description (optional)", default="").strip()
    date_input = Prompt.ask("Date (YYYY-MM-DD, empty for today)", default="").strip()

    if date_input:
        try:
            parse_date(date_input)
        except ValueError:
            show_error("Invalid date format. Use YYYY-MM-DD.")
            return False
    else:
        date_input = None

    expense = services.add_expense(amount, category, description or None, date_input)
    show_success(f"Expense added: {format_currency(expense.amount)} in '{expense.category}'")
    return True


def action_list_expenses():
    """Handle listing expenses interactively."""
    expenses = services.list_expenses()

    if not expenses:
        show_info("No expenses recorded yet.")
        return

    console.print(f"\n[bold magenta]Expenses : All Records[/bold magenta]\n")

    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("ID", style="dim", justify="right", width=5)
    table.add_column("Date", width=12)
    table.add_column("Category", width=15)
    table.add_column("Description", width=25)
    table.add_column("Amount", justify="right", style="bold green")

    total = 0
    for e in expenses:
        table.add_row(
            str(e.id),
            e.date,
            e.category,
            (e.description or "-")[:25],
            format_currency(e.amount),
        )
        total += e.amount

    console.print(table)
    console.print(f"\n[bold]Total:[/bold] [green]{format_currency(total)}[/green] ([bold]{len(expenses)}[/bold] expenses)")


def action_delete_expense() -> bool:
    """Handle deleting expense(s) interactively. Returns True on success."""
    expenses = services.list_expenses()

    if not expenses:
        show_info("No expenses recorded yet.")
        return False

    console.print("\n[bold cyan]Current Expenses:[/bold cyan]\n")

    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("ID", style="dim", justify="right", width=5)
    table.add_column("Date", width=12)
    table.add_column("Category", width=15)
    table.add_column("Description", width=25)
    table.add_column("Amount", justify="right", style="bold green")

    for e in expenses:
        table.add_row(
            str(e.id),
            e.date,
            e.category,
            (e.description or "-")[:25],
            format_currency(e.amount),
        )

    console.print(table)
    console.print()
    console.print("[cyan]Examples:[/cyan]")
    console.print("  Single ID: [bold]5[/bold]")
    console.print("  Comma-separated: [bold]1,3,5[/bold]")
    console.print("  Range: [bold]2-6[/bold]")
    console.print("  Combination: [bold]1,3,7-10[/bold]")
    console.print()

    choice = Prompt.ask("Enter expense ID(s) to delete (or 'c' to cancel)", default="c")

    if choice.lower() == 'c':
        console.print("[yellow]Cancelled.[/yellow]")
        return False

    try:
        ids_to_delete = parse_id_input(choice)
    except ValueError as e:
        show_error(str(e))
        return False

    # Confirmation prompt for bulk deletion
    if len(ids_to_delete) > 1:
        ids_str = ", ".join(f"#{id}" for id in ids_to_delete)
        console.print(
            Panel(
                f"[yellow]You are about to delete {len(ids_to_delete)} expenses:[/yellow] {ids_str}",
                style="yellow",
                title="! Confirmation Required"
            )
        )

        while True:
            confirm = Prompt.ask("Are you sure?", choices=["y", "n"], default="n")
            if confirm.lower() in ["y", "yes"]:
                break
            elif confirm.lower() in ["n", "no"]:
                console.print("[yellow]Deletion cancelled.[/yellow]")
                return False
            else:
                console.print("[yellow]Please enter 'y' for yes or 'n' for no.[/yellow]")

    result = services.remove_expenses(ids_to_delete)

    deleted = result["deleted"]
    not_found = result["not_found"]

    if deleted:
        if len(deleted) == 1:
            show_success(f"Expense #{deleted[0]} deleted.")
        else:
            ids_str = ", ".join(f"#{id}" for id in deleted)
            show_success(f"[green]{len(deleted)} expenses deleted:[/green] {ids_str}")

    if not_found:
        ids_str = ", ".join(f"#{id}" for id in not_found)
        show_warning(f"[yellow]Not found:[/yellow] {ids_str}")

    return bool(deleted)


def show_warning(message: str):
    """Display a warning message in yellow panel."""
    console.print(Panel(f"[yellow]{message}[/yellow]", style="yellow", title="Warning"))


def action_search_expenses():
    """Handle searching/filtering expenses interactively."""
    console.print(f"\n[bold magenta]Search Expenses[/bold magenta]\n")
    console.print("  [bold cyan]1[/bold cyan]. Search by ID")
    console.print("  [bold cyan]2[/bold cyan]. Search by Date")
    console.print("  [bold cyan]3[/bold cyan]. Search by Category")
    console.print("  [bold red]4[/bold red]. Go Back")
    console.print()

    choice = Prompt.ask("Select search type", choices=["1", "2", "3", "4"], default="1")

    all_expenses = services.list_expenses()

    if not all_expenses:
        show_info("No expenses recorded yet.")
        return False

    filtered_expenses = []
    search_info = ""

    if choice == "1":
        try:
            expense_id = int(Prompt.ask("Enter expense ID"))
            filtered_expenses = [e for e in all_expenses if e.id == expense_id]
            search_info = f"ID: {expense_id}"
        except ValueError:
            show_error("Expense ID must be an integer.")
            return False

    elif choice == "2":
        date_input = Prompt.ask("Enter date (YYYY-MM-DD)")
        try:
            parse_date(date_input)
            filtered_expenses = [e for e in all_expenses if e.date == date_input]
            search_info = f"Date: {date_input}"
        except ValueError:
            show_error("Invalid date format. Use YYYY-MM-DD.")
            return False

    elif choice == "3":
        category = Prompt.ask("Enter category").strip()
        if not category:
            show_error("Category cannot be empty.")
            return False
        filtered_expenses = [e for e in all_expenses if e.category.lower() == category.lower()]
        search_info = f"Category: {category}"

    elif choice == "4":
        console.print("[yellow]Cancelled.[/yellow]")
        return False

    console.print()

    if not filtered_expenses:
        show_info("No expenses found matching your search criteria.")
        return False

    console.print(f"[bold green]Found {len(filtered_expenses)} expense(s) for {search_info}:[/bold green]\n")

    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("ID", style="dim", justify="right", width=5)
    table.add_column("Date", width=12)
    table.add_column("Category", width=15)
    table.add_column("Description", width=25)
    table.add_column("Amount", justify="right", style="bold green")

    total = 0
    for e in filtered_expenses:
        table.add_row(
            str(e.id),
            e.date,
            e.category,
            (e.description or "-")[:25],
            format_currency(e.amount),
        )
        total += e.amount

    console.print(table)
    console.print(f"\n[bold]Total:[/bold] [green]{format_currency(total)}[/green] ({len(filtered_expenses)} expenses)")

    if choice in ["2", "3"] and len(filtered_expenses) > 0:
        console.print(f"\n[bold magenta]Summary for {search_info}[/bold magenta]\n")

        summary_table = Table(box=box.DOUBLE_EDGE, header_style="bold cyan")
        summary_table.add_column("Metric", style="cyan", width=20)
        summary_table.add_column("Value", justify="right", style="bold green", width=15)

        category_breakdown = {}
        for e in filtered_expenses:
            cat = e.category
            category_breakdown[cat] = category_breakdown.get(cat, 0) + e.amount

        highest_category = max(category_breakdown, key=category_breakdown.get) if category_breakdown else "-"
        dates_with_expenses = len(set(e.date for e in filtered_expenses))
        daily_average = total / dates_with_expenses if dates_with_expenses > 0 else 0

        summary_table.add_row("Total Spending", format_currency(total))
        summary_table.add_row("Number of Expenses", str(len(filtered_expenses)))
        summary_table.add_row("Days with Expenses", str(dates_with_expenses))
        summary_table.add_row("Daily Average", format_currency(daily_average))
        summary_table.add_row("Highest Category", highest_category)

        console.print(summary_table)

        if len(category_breakdown) > 1:
            console.print(f"\n[bold cyan]Category Breakdown[/bold cyan]\n")
            max_amount = max(category_breakdown.values())
            sorted_categories = sorted(category_breakdown.items(), key=lambda x: x[1], reverse=True)
            max_cat_len = max(len(cat) for cat, _ in sorted_categories)
            max_amt_len = len(format_currency(max_amount))

            for cat, amount in sorted_categories:
                pct = (amount / total * 100) if total > 0 else 0
                bar = _render_bar(amount, max_amount)
                cat_padded = cat.ljust(max_cat_len)
                amt_formatted = format_currency(amount).rjust(max_amt_len)
                console.print(f"[cyan]{cat_padded}[/cyan]  {bar}  {amt_formatted}  [yellow]({pct:.1f}%)[/yellow]")

    return True


def action_update_expense():
    """Handle updating expense interactively."""
    while True:
        expenses = services.list_expenses()

        if not expenses:
            show_info("No expenses recorded yet.")
            return False

        console.print(f"\n[bold magenta]Update Expense[/bold magenta]\n")
        console.print("[bold cyan]Current Expenses:[/bold cyan]\n")

        table = Table(box=box.ROUNDED, header_style="bold cyan")
        table.add_column("ID", style="dim", justify="right", width=5)
        table.add_column("Date", width=12)
        table.add_column("Category", width=15)
        table.add_column("Description", width=25)
        table.add_column("Amount", justify="right", style="bold green")

        for e in expenses:
            table.add_row(
                str(e.id),
                e.date,
                e.category,
                (e.description or "-")[:25],
                format_currency(e.amount),
            )

        console.print(table)
        console.print()

        choice = Prompt.ask("Enter expense ID to update (or 'c' to cancel)", default="c")

        if choice.lower() == 'c':
            console.print("[yellow]Cancelled.[/yellow]")
            return False

        try:
            expense_id = int(choice)
        except ValueError:
            show_error("Expense ID must be an integer.")
            continue

        expense_to_update = next((e for e in expenses if e.id == expense_id), None)

        if not expense_to_update:
            show_error(f"Expense #{expense_id} not found.")
            continue

        while True:
            console.print(f"\n[bold]Updating expense #{expense_id}[/bold]")
            console.print(f"Current: {expense_to_update.date} | {expense_to_update.category} | {expense_to_update.description or '-'} | {format_currency(expense_to_update.amount)}\n")

            console.print("  [bold cyan]1[/bold cyan]. Update Date")
            console.print("  [bold cyan]2[/bold cyan]. Update Category")
            console.print("  [bold cyan]3[/bold cyan]. Update Description")
            console.print("  [bold cyan]4[/bold cyan]. Update Amount")
            console.print("  [bold yellow]5[/bold yellow]. Back to ID Selection")
            console.print("  [bold red]6[/bold red]. Back to Main Menu")
            console.print()

            update_choice = Prompt.ask("Select field to update", choices=["1", "2", "3", "4", "5", "6"], default="1")

            if update_choice == "5":
                break

            if update_choice == "6":
                console.print("[yellow]Returning to main menu.[/yellow]")
                return False

            from . import database

            if update_choice == "1":
                new_date = Prompt.ask("Enter new date (YYYY-MM-DD)")
                try:
                    parse_date(new_date)
                except ValueError:
                    show_error("Invalid date format. Use YYYY-MM-DD.")
                    continue

                with database.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE expenses SET date = ? WHERE id = ?", (new_date, expense_id))
                    conn.commit()

                show_success(f"Expense #{expense_id} date updated to {new_date}.")
                expense_to_update = next((e for e in services.list_expenses() if e.id == expense_id), expense_to_update)
                continue

            elif update_choice == "2":
                new_category = Prompt.ask("Enter new category").strip()
                if not new_category:
                    show_error("Category cannot be empty.")
                    return False

                with database.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE expenses SET category = ? WHERE id = ?", (new_category, expense_id))
                    conn.commit()

                show_success(f"Expense #{expense_id} category updated to '{new_category}'.")
                expense_to_update = next((e for e in services.list_expenses() if e.id == expense_id), expense_to_update)
                continue

            elif update_choice == "3":
                new_description = Prompt.ask("Enter new description (empty to clear)", default=expense_to_update.description or "")

                with database.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE expenses SET description = ? WHERE id = ?", (new_description or None, expense_id))
                    conn.commit()

                show_success(f"Expense #{expense_id} description updated.")
                expense_to_update = next((e for e in services.list_expenses() if e.id == expense_id), expense_to_update)
                continue

            elif update_choice == "4":
                try:
                    amount_str = Prompt.ask("Enter new amount", default=str(expense_to_update.amount))
                    new_amount = float(amount_str)
                    if not validate_amount(new_amount):
                        show_error("Amount must be positive.")
                        continue
                except ValueError:
                    show_error("Amount must be a valid number.")
                    continue

                with database.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE expenses SET amount = ? WHERE id = ?", (new_amount, expense_id))
                    conn.commit()

                show_success(f"Expense #{expense_id} amount updated to {format_currency(new_amount)}.")
                expense_to_update = next((e for e in services.list_expenses() if e.id == expense_id), expense_to_update)
                continue

    return False


def action_monthly_summary():
    """Handle monthly summary interactively."""
    month = Prompt.ask("Month (YYYY-MM, empty for current)", default="")
    if not month:
        month = date.today().strftime("%Y-%m")
    else:
        try:
            parse_date(month + "-01")
        except ValueError:
            show_error("Invalid month format. Use YYYY-MM.")
            return

    all_expenses = [e.__dict__ for e in services.list_expenses()]
    metrics = analytics.calculate_monthly_metrics(all_expenses, month)

    if metrics["count"] == 0:
        show_info(f"No expenses recorded for {month}.")
        return

    summary_table = Table(box=box.DOUBLE_EDGE, header_style="bold cyan")
    summary_table.add_column("Metric", style="cyan", width=20)
    summary_table.add_column("Value", justify="right", style="bold green", width=15)

    summary_table.add_row("Total Spending", format_currency(metrics["total"]))
    summary_table.add_row("Number of Expenses", str(metrics["count"]))
    summary_table.add_row("Days with Expenses", str(metrics["days_with_expenses"]))
    summary_table.add_row("Daily Average", format_currency(metrics["daily_average"]))
    summary_table.add_row("Highest Category", metrics["highest_category"] or "-")

    console.print(summary_table)

    console.print(f"\n[bold cyan]Category Breakdown[/bold cyan]\n")

    category_breakdown = metrics["category_breakdown"]
    if not category_breakdown:
        return

    max_amount = max(category_breakdown.values())
    sorted_categories = sorted(category_breakdown.items(), key=lambda x: x[1], reverse=True)
    max_cat_len = max(len(cat) for cat, _ in sorted_categories)
    max_amt_len = len(format_currency(max_amount))

    for cat, amount in sorted_categories:
        pct = (amount / metrics["total"] * 100) if metrics["total"] > 0 else 0
        bar = _render_bar(amount, max_amount)
        cat_padded = cat.ljust(max_cat_len)
        amt_formatted = format_currency(amount).rjust(max_amt_len)
        console.print(f"[cyan]{cat_padded}[/cyan]  {bar}  {amt_formatted}  [yellow]({pct:.1f}%)[/yellow]")


def action_set_budget() -> bool:
    """Handle setting budget interactively. Returns True on success."""
    category = Prompt.ask("Category").strip()
    if not category:
        show_error("Category cannot be empty.")
        return False

    try:
        limit_str = Prompt.ask("Budget limit")
        limit = float(limit_str)
        if not validate_amount(limit):
            show_error("Budget limit must be positive.")
            return False
    except ValueError:
        show_error("Budget limit must be a valid number.")
        return False

    budget = services.set_category_budget(category, limit)
    show_success(f"Budget set: {budget.category} = {format_currency(budget.budget_limit)}")
    return True


def action_check_budget():
    """Handle checking budget interactively."""
    month = Prompt.ask("Month (YYYY-MM, empty for current)", default="")
    if not month:
        month = date.today().strftime("%Y-%m")
    else:
        try:
            parse_date(month + "-01")
        except ValueError:
            show_error("Invalid month format. Use YYYY-MM.")
            return

    status_list = services.check_budget_status(month)

    if not status_list:
        show_info("No budgets configured. Use 'Set Budget' to add one.")
        return

    console.print(f"\n[bold magenta]Budget Status : {month}[/bold magenta]\n")

    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("Category", style="cyan", width=15)
    table.add_column("Spent", justify="right", width=12)
    table.add_column("Limit", justify="right", width=12)
    table.add_column("Used", justify="right", width=10)
    table.add_column("Status", width=15)

    for status in status_list:
        pct = status["percentage"]
        if status["exceeded"]:
            pct_style = "bold red"
            status_text = "[red]! Exceeded[/red]"
        elif pct >= 80:
            pct_style = "bold yellow"
            status_text = "[yellow]* Warning[/yellow]"
        else:
            pct_style = "green"
            status_text = "[green]OK[/green]"

        table.add_row(
            status["category"],
            format_currency(status["spent"]),
            format_currency(status["limit"]),
            f"[{pct_style}]{pct:.1f}%[/{pct_style}]",
            status_text,
        )

    console.print(table)


# =============================================================================
# Menu Configuration
# =============================================================================

class MenuItem:
    """Represents a menu item with key, label, action, and color."""

    def __init__(self, key: str, label: str, action: Optional[Callable] = None, color: str = "cyan"):
        self.key = key
        self.label = label
        self.action = action
        self.color = color


# =============================================================================
# Submenu Functions (each runs in a loop, returns on "Back")
# =============================================================================

def run_manage_expenses_menu():
    """Manage Expenses submenu loop."""
    menu_items = [
        MenuItem("1", "Add Expense", action_add_expense),
        MenuItem("2", "List Expenses", action_list_expenses),
        MenuItem("3", "Search Expenses", action_search_expenses),
        MenuItem("4", "Update Expense", action_update_expense),
        MenuItem("5", "Delete Expense", action_delete_expense),
        MenuItem("6", "Back", None, "red"),
    ]

    while True:
        clear_screen()

        header = Text()
        header.append("╔══════════════════════════════════════════╗\n", style="bold cyan")
        header.append("║           ", style="bold cyan")
        header.append("Manage Expenses", style="bold magenta")
        header.append("           ║\n", style="bold cyan")
        header.append("╚══════════════════════════════════════════╝", style="bold cyan")

        console.print(Panel(header, style="bold cyan"))
        console.print()

        for item in menu_items:
            console.print(f"  [{item.color}bold]{item.key}[/{item.color}bold]. {item.label}")

        console.print()
        choice = Prompt.ask("Select option", choices=[item.key for item in menu_items], default="1")

        menu_item = next((item for item in menu_items if item.key == choice), None)

        if menu_item is None:
            show_error("Invalid option.")
        elif menu_item.key == "6":
            return  # Back to main menu
        elif menu_item.action:
            clear_screen()
            console.print(Panel(f"[bold cyan]{menu_item.label}[/bold cyan]", style="cyan"))
            menu_item.action()

        Prompt.ask("\nPress Enter to continue")


def run_analytics_menu():
    """Analytics submenu loop."""
    menu_items = [
        MenuItem("1", "Monthly Summary", action_monthly_summary),
        MenuItem("2", "Back", None, "red"),
    ]

    while True:
        clear_screen()

        header = Text()
        header.append("╔══════════════════════════════════════════╗\n", style="bold cyan")
        header.append("║               ", style="bold cyan")
        header.append("Analytics", style="bold magenta")
        header.append("                ║\n", style="bold cyan")
        header.append("╚══════════════════════════════════════════╝", style="bold cyan")

        console.print(Panel(header, style="bold cyan"))
        console.print()

        for item in menu_items:
            console.print(f"  [{item.color}bold]{item.key}[/{item.color}bold]. {item.label}")

        console.print()
        choice = Prompt.ask("Select option", choices=[item.key for item in menu_items], default="1")

        menu_item = next((item for item in menu_items if item.key == choice), None)

        if menu_item is None:
            show_error("Invalid option.")
        elif menu_item.key == "2":
            return  # Back to main menu
        elif menu_item.action:
            clear_screen()
            console.print(Panel(f"[bold cyan]{menu_item.label}[/bold cyan]", style="cyan"))
            menu_item.action()

        Prompt.ask("\nPress Enter to continue")


def run_budget_menu():
    """Budget Management submenu loop."""
    menu_items = [
        MenuItem("1", "Check Budget", action_check_budget),
        MenuItem("2", "Set Budget", action_set_budget),
        MenuItem("3", "Back", None, "red"),
    ]

    while True:
        clear_screen()

        header = Text()
        header.append("╔══════════════════════════════════════════╗\n", style="bold cyan")
        header.append("║          ", style="bold cyan")
        header.append("Budget Management", style="bold magenta")
        header.append("          ║\n", style="bold cyan")
        header.append("╚══════════════════════════════════════════╝", style="bold cyan")

        console.print(Panel(header, style="bold cyan"))
        console.print()

        for item in menu_items:
            console.print(f"  [{item.color}bold]{item.key}[/{item.color}bold]. {item.label}")

        console.print()
        choice = Prompt.ask("Select option", choices=[item.key for item in menu_items], default="1")

        menu_item = next((item for item in menu_items if item.key == choice), None)

        if menu_item is None:
            show_error("Invalid option.")
        elif menu_item.key == "3":
            return  # Back to main menu
        elif menu_item.action:
            clear_screen()
            console.print(Panel(f"[bold cyan]{menu_item.label}[/bold cyan]", style="cyan"))
            menu_item.action()

        Prompt.ask("\nPress Enter to continue")


# =============================================================================
# Main Menu Runner
# =============================================================================

def run_main_menu():
    """Main menu loop - entry point for interactive mode."""
    database.init_db()

    menu_items = [
        MenuItem("1", "Manage Expenses", None, "cyan"),
        MenuItem("2", "Analytics", None, "cyan"),
        MenuItem("3", "Budget Management", None, "cyan"),
        MenuItem("4", "Exit", None, "red"),
    ]

    while True:
        clear_screen()

        header = Text()
        header.append("╔══════════════════════════════════════════╗\n", style="bold cyan")
        header.append("║           ", style="bold cyan")
        header.append("Expense Tracker", style="bold magenta")
        header.append(" Menu           ║\n", style="bold cyan")
        header.append("╚══════════════════════════════════════════╝", style="bold cyan")

        console.print(Panel(header, style="bold cyan"))
        console.print()

        for item in menu_items:
            console.print(f"  [{item.color}bold]{item.key}[/{item.color}bold]. {item.label}")

        console.print()
        choice = Prompt.ask("Select option", choices=[item.key for item in menu_items], default="1")

        if choice == "1":
            run_manage_expenses_menu()
        elif choice == "2":
            run_analytics_menu()
        elif choice == "3":
            run_budget_menu()
        elif choice == "4":
            clear_screen()
            console.print(Panel("[bold green]Goodbye![/bold green]", style="green"))
            raise typer.Exit()
        else:
            show_error("Invalid option.")


# =============================================================================
# Typer CLI Commands (unchanged - work independently of interactive mode)
# =============================================================================

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """Launch interactive mode if no subcommand given."""
    if ctx.invoked_subcommand is None:
        run_main_menu()


@app.command()
def add(
    amount: float = typer.Option(..., "--amount", "-a", help="Expense amount"),
    category: str = typer.Option(..., "--category", "-c", help="Expense category"),
    desc: str | None = typer.Option(None, "--desc", "-d", help="Description"),
    date: str | None = typer.Option(None, "--date", help="Date (YYYY-MM-DD, default: today)"),
):
    """Add a new expense."""
    database.init_db()

    if not validate_amount(amount):
        console.print("[red]Error:[/red] Amount must be a positive number.")
        raise typer.Exit(1)

    if not category.strip():
        console.print("[red]Error:[/red] Category cannot be empty.")
        raise typer.Exit(1)

    if date:
        try:
            parse_date(date)
        except ValueError:
            console.print("[red]Error:[/red] Invalid date format. Use YYYY-MM-DD.")
            raise typer.Exit(1)

    expense = services.add_expense(amount, category.strip(), desc, date)
    console.print(f"[green][OK][/green] Expense added: [bold]{format_currency(expense.amount)}[/bold] in '{expense.category}'")


@app.command()
def list():
    """List all expenses."""
    database.init_db()

    expenses = services.list_expenses()

    if not expenses:
        console.print("[yellow]No expenses recorded yet.[/yellow]")
        return

    console.print(f"\n[bold magenta]Expenses : All Records[/bold magenta]\n")

    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("ID", style="dim", justify="right", width=5)
    table.add_column("Date", width=12)
    table.add_column("Category", width=15)
    table.add_column("Description", width=25)
    table.add_column("Amount", justify="right", style="bold green")

    total = 0
    for e in expenses:
        table.add_row(
            str(e.id),
            e.date,
            e.category,
            (e.description or "-")[:25],
            format_currency(e.amount),
        )
        total += e.amount

    console.print(table)
    console.print(f"\n[bold]Total:[/bold] [green]{format_currency(total)}[/green] ([bold]{len(expenses)}[/bold] expenses)")


@app.command()
def delete(ids: str = typer.Argument(..., help="Expense ID(s) to delete. Supports: single ID (5), comma-separated (1,3,5), range (2-6), or combination (1,3,7-10)")):
    """
    Delete one or more expenses by ID.

    Examples:
        expense delete 5
        expense delete 1,3,5
        expense delete 2-6
        expense delete 1,3,7-10
    """
    database.init_db()

    try:
        ids_to_delete = parse_id_input(ids)
    except ValueError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)

    # Confirmation prompt for bulk deletion
    if len(ids_to_delete) > 1:
        ids_str = ", ".join(f"#{id}" for id in ids_to_delete)
        console.print(
            Panel(
                f"[yellow]You are about to delete {len(ids_to_delete)} expenses:[/yellow] {ids_str}",
                style="yellow",
                title="! Confirmation Required"
            )
        )

        while True:
            confirm = Prompt.ask("Are you sure? (y/n)", choices=["y", "n"], default="n")
            if confirm.lower() in ["y", "yes"]:
                break
            elif confirm.lower() in ["n", "no"]:
                console.print("[yellow]Deletion cancelled.[/yellow]")
                raise typer.Exit(0)
            else:
                console.print("[yellow]Please enter 'y' for yes or 'n' for no.[/yellow]")

    result = services.remove_expenses(ids_to_delete)

    deleted = result["deleted"]
    not_found = result["not_found"]

    if deleted:
        if len(deleted) == 1:
            console.print(f"[green][OK][/green] Expense #{deleted[0]} deleted.")
        else:
            ids_str = ", ".join(f"#{id}" for id in deleted)
            console.print(f"[green][OK][/green] [green]{len(deleted)} expenses deleted:[/green] {ids_str}")

    if not_found:
        ids_str = ", ".join(f"#{id}" for id in not_found)
        console.print(f"[yellow]Warning:[/yellow] Not found: {ids_str}")

    if not deleted:
        raise typer.Exit(1)


@app.command()
def summary(month: str = typer.Option(None, "--month", "-m", help="Month in YYYY-MM format (default: current month)")):
    """View monthly expense summary."""
    database.init_db()

    if month is None:
        month = date.today().strftime("%Y-%m")
    else:
        try:
            parse_date(month + "-01")
        except ValueError:
            console.print("[red]Error:[/red] Invalid month format. Use YYYY-MM.")
            raise typer.Exit(1)

    all_expenses = [e.__dict__ for e in services.list_expenses()]
    metrics = analytics.calculate_monthly_metrics(all_expenses, month)

    if metrics["count"] == 0:
        console.print(f"[yellow]No expenses recorded for {month}.[/yellow]")
        return

    console.print(f"\n[bold]Monthly Summary - {month}[/bold]\n")

    summary_table = Table(box=box.DOUBLE_EDGE, header_style="bold cyan")
    summary_table.add_column("Metric", style="cyan", width=20)
    summary_table.add_column("Value", justify="right", style="bold green", width=15)

    summary_table.add_row("Total Spending", format_currency(metrics["total"]))
    summary_table.add_row("Number of Expenses", str(metrics["count"]))
    summary_table.add_row("Days with Expenses", str(metrics["days_with_expenses"]))
    summary_table.add_row("Daily Average", format_currency(metrics["daily_average"]))
    summary_table.add_row("Highest Category", metrics["highest_category"] or "-")

    console.print(summary_table)

    console.print(f"\n[bold]Category Breakdown[/bold]\n")

    category_breakdown = metrics["category_breakdown"]
    if not category_breakdown:
        return

    max_amount = max(category_breakdown.values())
    sorted_categories = sorted(category_breakdown.items(), key=lambda x: x[1], reverse=True)
    max_cat_len = max(len(cat) for cat, _ in sorted_categories)
    max_amt_len = len(format_currency(max_amount))

    for cat, amount in sorted_categories:
        pct = (amount / metrics["total"] * 100) if metrics["total"] > 0 else 0
        bar = _render_bar(amount, max_amount)
        cat_padded = cat.ljust(max_cat_len)
        amt_formatted = format_currency(amount).rjust(max_amt_len)
        console.print(f"[cyan]{cat_padded}[/cyan]  {bar}  {amt_formatted}  [yellow]({pct:.1f}%)[/yellow]")


@budget_app.command("set")
def set_budget(
    category: str = typer.Option(..., "--category", "-c", help="Category name"),
    limit: float = typer.Option(..., "--limit", "-l", help="Budget limit amount"),
):
    """Set a budget limit for a category."""
    database.init_db()

    if not category.strip():
        console.print("[red]Error:[/red] Category cannot be empty.")
        raise typer.Exit(1)

    if not validate_amount(limit):
        console.print("[red]Error:[/red] Limit must be a positive number.")
        raise typer.Exit(1)

    budget = services.set_category_budget(category.strip(), limit)
    console.print(f"[green][OK][/green] Budget set: [bold]{budget.category}[/bold] = {format_currency(budget.budget_limit)}")


@budget_app.command("check")
def check_budget(month: str = typer.Option(None, "--month", "-m", help="Month in YYYY-MM format (default: current month)")):
    """Check budget status for the month."""
    database.init_db()

    if month is None:
        month = date.today().strftime("%Y-%m")
    else:
        try:
            parse_date(month + "-01")
        except ValueError:
            console.print("[red]Error:[/red] Invalid month format. Use YYYY-MM.")
            raise typer.Exit(1)

    status_list = services.check_budget_status(month)

    if not status_list:
        console.print("[yellow]No budgets configured. Use 'budget set' to add one.[/yellow]")
        return

    console.print(f"\n[bold magenta]Budget Status : {month}[/bold magenta]\n")

    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("Category", style="cyan", width=15)
    table.add_column("Spent", justify="right", width=12)
    table.add_column("Limit", justify="right", width=12)
    table.add_column("Used", justify="right", width=10)
    table.add_column("Status", width=15)

    for status in status_list:
        pct = status["percentage"]
        if status["exceeded"]:
            pct_style = "bold red"
            status_text = "[red]! Exceeded[/red]"
        elif pct >= 80:
            pct_style = "bold yellow"
            status_text = "[yellow]* Warning[/yellow]"
        else:
            pct_style = "green"
            status_text = "[green]OK[/green]"

        table.add_row(
            status["category"],
            format_currency(status["spent"]),
            format_currency(status["limit"]),
            f"[{pct_style}]{pct:.1f}%[/{pct_style}]",
            status_text,
        )

    console.print(table)


if __name__ == "__main__":
    app()
