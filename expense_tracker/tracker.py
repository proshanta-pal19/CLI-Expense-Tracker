from expense_tracker.expense import Expense
from typing import List, Dict

class ExpenseTracker:
    """Manages a collection of expenses."""

    def __init__(self) -> None:
        self.expenses: List[Expense] = []

    def add_expense(self, amount: float | str, category: str, description: str, date: str) -> Expense:
        expense = Expense(amount, category, description, date)
        self.expenses.append(expense)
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