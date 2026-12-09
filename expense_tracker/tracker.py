from expense_tracker.expense import Expense
from expense_tracker.storage import DEFAULT_FILE_PATH, load_expenses, save_expenses
from typing import List, Dict
from pathlib import Path

class ExpenseTracker:
    """Manages a collection of expenses."""

    def __init__(self, file_path: Path = DEFAULT_FILE_PATH) -> None:
        self.file_path: Path = file_path
        self.expenses: List[Expense] = load_expenses(self.file_path)

    def add_expense(self, amount: float | str, category: str, description: str, date: str) -> Expense:
        expense = Expense(amount, category, description, date)
        self.expenses.append(expense)
        save_expenses(self.expenses, self.file_path)
        return expense

    def get_all_expenses(self) -> List[Expense]:
        return sorted(self.expenses, key=lambda expense: expense.date)

    def monthly_summary(self, year: int, month: int) -> Dict[str, float]:
        if not 1 <= month <= 12:
            raise ValueError("Month must be between 1 and 12.")

        prefix = f"{year}-{month:02d}"
        summary: Dict[str, float] = {}

        for expense in self.expenses:
            if expense.date.startswith(prefix):
                current_total = summary.get(expense.category, 0)
                summary[expense.category] = current_total + expense.amount

        return {category: round(total, 2) for category, total in summary.items()}