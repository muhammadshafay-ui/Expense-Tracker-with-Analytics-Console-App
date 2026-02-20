# 💰 Terminal Expense Tracker with Analytics

A production-quality, feature-rich terminal-based expense tracking application built with Python. Track your expenses, set budgets, and gain insights into your spending habits—all from your command line.

![Python Version](https://img.shields.io/badge/python-3.10+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

---

## 📋 Table of Contents

- [Features](#-features)
- [Demo](#-demo)
- [Installation](#-installation)
- [Usage](#-usage)
- [Project Structure](#-project-structure)
- [Architecture](#-architecture)
- [Examples](#-examples)
- [Dependencies](#-dependencies)
- [Contributing](#-contributing)
- [License](#-license)

---

## ✨ Features

### 💵 Expense Management
- **Add Expenses** - Record expenses with amount, category, description, and date
- **List Expenses** - View all expenses in a formatted table with totals
- **Search Expenses** - Filter by ID, Date, or Category with detailed summaries
- **Update Expenses** - Modify any field (date, category, description, amount)
- **Delete Expenses** - Remove expenses by ID with confirmation

### 📊 Analytics & Reporting
- **Monthly Summary** - Total spending, expense count, daily averages
- **Category Breakdown** - Visual bar charts showing spending distribution
- **Highest Category Detection** - Automatically identifies top spending category

### 💳 Budget Management
- **Set Budgets** - Define spending limits per category
- **Check Budget Status** - Monitor spending vs. limits with color-coded warnings
- **Budget Alerts** - Visual indicators for exceeded (>100%), warning (>80%), and on-track budgets

### 🎨 User Interface
- **Interactive Menu** - Hierarchical navigation with colored options
- **CLI Commands** - Direct command-line access for power users
- **Rich Tables** - Beautiful formatted tables with borders and colors
- **ASCII Bar Charts** - Visual spending comparison across categories
- **Color-Coded Messages** - Green success, red errors, yellow warnings

---

## 🎬 Demo

### Interactive Menu
```
╔══════════════════════════════════════════╗
║           Expense Tracker Menu           ║
╚══════════════════════════════════════════╝

  1. Manage Expenses
  2. Analytics
  3. Budget Management
  4. Exit
```

### Add Expense (CLI)
```bash
$ expense add -a 50 -c Food -d "Lunch" --date 2026-02-20
[OK] Expense added: $50.00 in 'Food'
```

### List Expenses
```
Expenses : All Records

+----+------------+---------------+--------------------------+--------+
| ID | Date       | Category      | Description              | Amount |
+----+------------+---------------+--------------------------+--------+
|  1 | 2026-02-20 | Food          | Lunch                    | $50.00 |
|  2 | 2026-02-20 | Transport     | Bus fare                 | $30.00 |
|  3 | 2026-02-20 | Shopping      | Groceries                | $150.00|
+----+------------+---------------+--------------------------+--------+

Total: $230.00 (3 expenses)
```

### Monthly Summary
```
Monthly Summary - 2026-02

+----------------------------------------+
| Metric               |           Value |
+----------------------+-----------------+
| Total Spending       |         $230.00 |
| Number of Expenses   |               3 |
| Days with Expenses   |               1 |
| Daily Average        |         $230.00 |
| Highest Category     |        Shopping |
+----------------------------------------+

Category Breakdown

Shopping      ##############################  $150.00  (65.2%)
Food          #############   $50.00  (21.7%)
Transport     ####  $30.00  (13.0%)
```

### Budget Status
```
Budget Status : 2026-02

+------------------------------------------------------------------+
| Category        |  Spent   |   Limit    |   Used    |   Status   |
+-----------------+----------+------------+-----------+------------+
| Food            |  $200.00 |   $300.00  |   66.7%   |     OK     |
| Transport       |  $450.00 |   $500.00  |   90.0%   |  ⚡ Warning |
| Shopping        |  $250.00 |   $200.00  |  125.0%   | ⚠ Exceeded |
+------------------------------------------------------------------+
```

---

## 📦 Installation

### Prerequisites
- **Python 3.10 or higher**
- **pip** or **uv** package manager

### Option 1: Using uv (Recommended)

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone https://github.com/muhammadshafay2497-arch/Terminal-Expense-Tracker-with-Analytics.git
cd Terminal-Expense-Tracker-with-Analytics

# Install dependencies
uv pip install -e .
```

### Option 2: Using pip

```bash
# Clone the repository
git clone https://github.com/muhammadshafay2497-arch/Terminal-Expense-Tracker-with-Analytics.git
cd Terminal-Expense-Tracker-with-Analytics

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install typer rich
```

---

## 🚀 Usage

### Interactive Mode (Recommended for Beginners)

Run the application without any arguments to launch the interactive menu:

```bash
# Using uv
uv run python -m expense_tracker

# Using python directly
python -m expense_tracker
```

Navigate through the menus:
1. **Manage Expenses** - Add, list, search, update, delete expenses
2. **Analytics** - View monthly summaries and category breakdowns
3. **Budget Management** - Set and check budgets
4. **Exit** - Close the application

### CLI Commands (For Power Users)

#### Add an Expense
```bash
# Basic usage
expense add -a 50 -c Food -d "Lunch"

# With specific date
expense add -a 75 -c Transport -d "Uber ride" --date 2026-02-15

# Using short flags
expense add -a 100 -c Shopping -d "New shoes" -d 2026-02-20
```

#### List All Expenses
```bash
expense list
```

#### Delete an Expense
```bash
expense delete 5  # Deletes expense with ID 5
```

#### View Monthly Summary
```bash
# Current month
expense summary

# Specific month
expense summary -m 2026-02
```

#### Set a Budget
```bash
expense budget set -c Food -l 500
expense budget set -c Transport -l 300
```

#### Check Budget Status
```bash
# Current month
expense budget check

# Specific month
expense budget check -m 2026-02
```

#### Get Help
```bash
# Main help
expense --help

# Command-specific help
expense add --help
expense summary --help
```

---

## 📁 Project Structure

```
Terminal-Expense-Tracker-with-Analytics/
├── expense_tracker/
│   ├── __init__.py       # Package initialization
│   ├── __main__.py       # Entry point for python -m
│   ├── main.py           # CLI commands + Interactive UI
│   ├── database.py       # SQLite database operations
│   ├── models.py         # Data classes (Expense, Budget)
│   ├── services.py       # Business logic layer
│   ├── analytics.py      # Metrics and calculations
│   └── utils.py          # Helper functions
├── expenses.db           # SQLite database file (auto-created)
├── pyproject.toml        # Project configuration & dependencies
├── uv.lock              # Dependency lock file
└── README.md            # This file
```

---

## 🏗️ Architecture

This project follows a **clean architecture** pattern with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────┐
│                      CLI Layer                          │
│                    (main.py)                            │
│  Typer Commands + Interactive Menu (Rich UI)            │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                   Services Layer                        │
│                  (services.py)                          │
│  Business Logic: add, list, delete, update, budget      │
└─────────────────────────────────────────────────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
┌──────────────────┐ ┌──────────┐ ┌──────────────┐
│   Database       │ │ Analytics│ │    Models    │
│  (database.py)   │ │(analytics│ │  (models.py) │
│  SQLite queries  │ │  .py)    │ │  Data classes│
└──────────────────┘ └──────────┘ └──────────────┘
```

### Layer Responsibilities

| Layer | File | Responsibility |
|-------|------|----------------|
| **CLI** | `main.py` | User interface, input validation, output formatting |
| **Services** | `services.py` | Business logic, orchestrates database calls |
| **Database** | `database.py` | SQLite connection, queries, schema management |
| **Analytics** | `analytics.py` | Calculations, metrics, aggregations |
| **Models** | `models.py` | Data classes (Expense, Budget) |
| **Utils** | `utils.py` | Helper functions (date parsing, currency formatting) |

---

## 📝 Examples

### Example 1: Track Daily Expenses
```bash
# Add breakfast
expense add -a 15 -c Food -d "Breakfast at cafe"

# Add lunch
expense add -a 25 -c Food -d "Office lunch"

# Add transportation
expense add -a 5 -c Transport -d "Metro card"

# View all expenses
expense list
```

### Example 2: Set and Monitor Budgets
```bash
# Set monthly budgets
expense budget set -c Food -l 400
expense budget set -c Transport -l 150
expense budget set -c Entertainment -l 200

# Check status throughout the month
expense budget check
```

### Example 3: Analyze Spending Patterns
```bash
# View current month summary
expense summary

# View previous month
expense summary -m 2026-01

# Search expenses by category
# (Use interactive mode: option 4 → Search Expenses)
```

### Example 4: Correct a Mistake
```bash
# Update an expense with wrong amount
# (Use interactive mode: option 5 → Update Expense)
# Enter expense ID → Select "Update Amount" → Enter correct value
```

---

## 📋 Dependencies

### Required Packages

| Package | Version | Purpose |
|---------|---------|---------|
| **typer** | >=0.9.0 | CLI framework |
| **rich** | >=13.0.0 | Terminal formatting & colors |

### Python Version
- **Minimum:** Python 3.10
- **Recommended:** Python 3.11 or higher

### Install Dependencies

```bash
# Using pip
pip install typer rich

# Using uv
uv pip install typer rich

# Using requirements.txt style
pip install -r requirements.txt  # If you create one
```

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Code Style
- Follow PEP 8 guidelines
- Use type hints where possible
- Add docstrings to functions
- Keep functions focused and single-purpose

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **Typer** - For the excellent CLI framework
- **Rich** - For beautiful terminal formatting
- **SQLite** - For the lightweight database

---

## 📧 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Contact: muhammadshafay2497@gmail.com

---

**Made with ❤️ by Muhammad Shafay**
