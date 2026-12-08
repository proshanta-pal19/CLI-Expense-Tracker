import json
from typing import List, Dict
from pathlib import Path
from expense_tracker.expense import Expense

DEFAULT_FILE_PATH: Path = Path('data') / 'expenses.json'

def load_expenses(file_path: Path = DEFAULT_FILE_PATH) -> List[Expense]:
    """Read expenses from a JSON file.
    A missing file means no expenses yet."""

    if not file_path.exists():
        return []

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            raw_data = json.load(file)
    except json.JSONDecodeError:
        raise ValueError(f"'{file_path}' does not contain valid JSON")

    if not isinstance(raw_data, List):
        raise ValueError(f"'{file_path} must contain a list of expenses'")

    expenses: List[Expense] = []
    for item in raw_data:
        try:
            expenses.append(Expense.from_dict(item))
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"Invalid expense record in file: {item}")

    return expenses


def save_expenses(expenses: List[Expense], file_path: Path = DEFAULT_FILE_PATH) -> None:
    """Write expenses to a JSON file,
    creating the folder if needed"""

    # Creates the data/ folder if it's missing, and does nothing if it already exists
    file_path.parent.mkdir(parents=True, exist_ok=True)

    data = [expense.to_dict() for expense in expenses]

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

