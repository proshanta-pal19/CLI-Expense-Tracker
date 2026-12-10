import pytest
from pathlib import Path
from expense_tracker.tracker import ExpenseTracker


@pytest.fixture
def tracker(tmp_path: Path) -> ExpenseTracker:
    """An empty tracker that saves to a temporary file"""

    return ExpenseTracker(tmp_path / "expenses.json")

@pytest.fixture
def filled_tracker(tracker: ExpenseTracker) -> ExpenseTracker:
    """A tracker with 4 expenses"""

    tracker.add_expense(250.5, "Food", "Lunch", "2026-12-08")
    tracker.add_expense(100, "Food", "Dinner", "2026-12-09")
    tracker.add_expense(50, "Transport", "Bus pass", "2026-12-10")
    tracker.add_expense(900, "Shopping", "Shoes", "2026-11-20")
    return tracker