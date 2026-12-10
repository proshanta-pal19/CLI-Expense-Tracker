from datetime import datetime
from typing import List, Dict

CATEGORIES: List[str] = ['Food', 'Transport', 'Education', 'Shopping', 'Bills']
DATE_FORMAT: str = '%Y-%m-%d'


class Expense:
    """Single Expense Record"""

    def __init__(self, amount: float | str, category: str, description: str, date: str) -> None:
        self.amount = self._validate_amount(amount)
        self.category = self._validate_category(category)
        self.description = description
        self.date = self._validate_date(date)

    @staticmethod
    def _validate_amount(amount: float | str) -> float:
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise ValueError('Amount must be a number')

        if amount <= 0:
            raise ValueError('Amount must be greater than 0')

        return round(amount, 2)

    @staticmethod
    def _validate_category(category: str) -> str:
        category = str(category).strip().title()

        if category not in CATEGORIES:
            raise ValueError(f'Category must be one of: {', '.join(CATEGORIES)}')

        return category

    @staticmethod
    def _validate_date(date: str) -> str:
        try: 
            parsed_date = datetime.strptime(date, DATE_FORMAT)
        except (TypeError, ValueError):
            raise ValueError('Date must be in YYYY-MM-DD format, e.g. 2026-12-08')

        return parsed_date.strftime(DATE_FORMAT)

    # JSON can't store a custom object, but store a dictionary
    def to_dict(self) -> Dict[str, float | str]:
        return {
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "date": self.date
        }

    # It rebuilds an Expense from a dictionary loaded from JSON
    @classmethod
    def from_dict(cls, data: Dict[str, float | str]) -> "Expense":
        return cls(
            amount = data['amount'],
            category = data['category'],
            description = data['description'],
            date = data['date']
        )

    def __str__(self) -> str:
        return f"{self.date} | {self.category:<10} | {self.amount:>9.2f} | {self.description}"