import pytest
import json
from pathlib import Path
from typing import Any
from expense_tracker.expense import Expense
from expense_tracker.tracker import ExpenseTracker
from expense_tracker.main import parse_year_month
from expense_tracker.storage import load_expenses, save_expenses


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


# Expense class 

def test_expense_is_created_with_valid_data() -> None:
    expense = Expense("250.5", "  food ", "  Lunch ", "2026-12-08")

    assert expense.amount == 250.5
    assert expense.category == "Food"
    assert expense.description == "Lunch"
    assert expense.date == "2026-12-08"


def test_amount_is_rounded_to_two_decimals() -> None:
    assert Expense(10.123, "Food", "Snack", "2026-12-08").amount == 10.12


@pytest.mark.parametrize("bad_amount", ["abc", "", -5, 0, "-1.5", None])
def test_invalid_amount_raises_error(bad_amount: Any) -> None:
    with pytest.raises(ValueError):
        Expense(bad_amount, "Food", "Test", "2026-12-08")


@pytest.mark.parametrize("bad_category", ["Games", "", "Foood"])
def test_invalid_category_raises_error(bad_category: str) -> None:
    with pytest.raises(ValueError):
        Expense(10, bad_category, "Test", "2026-12-08")


@pytest.mark.parametrize("bad_date", ["2026-13-45", "08/12/2026", "abc", "", None])
def test_invalid_date_raises_error(bad_date: Any) -> None:
    with pytest.raises(ValueError):
        Expense(10, "Food", "Test", bad_date)


def test_date_without_zero_padding_is_normalized() -> None:
    assert Expense(10, "Food", "Test", "2026-1-5").date == "2026-01-05"


def test_to_dict_and_from_dict_round_trip() -> None:
    original = Expense(250.5, "Food", "Lunch", "2026-12-08")
    rebuilt = Expense.from_dict(original.to_dict())

    assert rebuilt.to_dict() == original.to_dict()


# ExpenseTracker class

def test_add_expense_stores_it(tracker: ExpenseTracker) -> None:
    tracker.add_expense(100, "Food", "Dinner", "2026-12-09")

    assert len(tracker.expenses) == 1
    assert tracker.expenses[0].description == "Dinner"


def test_invalid_expense_is_not_added_or_saved(tracker: ExpenseTracker) -> None:
    with pytest.raises(ValueError):
        tracker.add_expense("abc", "Food", "Bad", "2026-12-08")

    assert tracker.expenses == []
    assert not tracker.file_path.exists()


def test_get_all_expenses_is_sorted_by_date(tracker: ExpenseTracker) -> None:
    tracker.add_expense(10, "Food", "Later", "2026-12-10")
    tracker.add_expense(20, "Food", "Earlier", "2026-11-01")

    dates = [expense.date for expense in tracker.get_all_expenses()]

    assert dates == ["2026-11-01", "2026-12-10"]


# Monthly summary 

def test_monthly_summary_totals_each_category(filled_tracker: ExpenseTracker) -> None:
    assert filled_tracker.monthly_summary(2026, 12) == {"Food": 350.5, "Transport": 50.0}


def test_monthly_summary_ignores_other_months(filled_tracker: ExpenseTracker) -> None:
    assert filled_tracker.monthly_summary(2026, 11) == {"Shopping": 900.0}


def test_monthly_summary_for_month_without_expenses_is_empty(filled_tracker: ExpenseTracker) -> None:
    assert filled_tracker.monthly_summary(2026, 1) == {}


@pytest.mark.parametrize("bad_month", [0, 13])
def test_monthly_summary_rejects_invalid_month(tracker: ExpenseTracker, bad_month: int) -> None:
    with pytest.raises(ValueError):
        tracker.monthly_summary(2026, bad_month)


def test_monthly_summary_avoids_float_noise(tracker: ExpenseTracker) -> None:
    tracker.add_expense(0.1, "Food", "A", "2026-12-01")
    tracker.add_expense(0.2, "Food", "B", "2026-12-02")

    assert tracker.monthly_summary(2026, 12) == {"Food": 0.3}


def test_monthly_summary_works_for_single_digit_month(tracker: ExpenseTracker) -> None:
    tracker.add_expense(75, "Bills", "Internet", "2026-05-14")

    assert tracker.monthly_summary(2026, 5) == {"Bills": 75.0}


# JSON storage 

def test_save_and_load_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "expenses.json"
    original = [
        Expense(250.5, "Food", "Lunch", "2026-12-08"),
        Expense(50, "Transport", "Bus pass", "2026-12-10"),
    ]

    save_expenses(original, path)
    loaded = load_expenses(path)

    assert [e.to_dict() for e in loaded] == [e.to_dict() for e in original]


def test_saved_file_contains_expected_json(tmp_path: Path) -> None:
    path = tmp_path / "expenses.json"
    save_expenses([Expense(250.5, "Food", "Lunch", "2026-12-08")], path)

    data = json.loads(path.read_text(encoding="utf-8"))

    assert data == [
        {"amount": 250.5, "category": "Food", "description": "Lunch", "date": "2026-12-08"}
    ]


def test_save_creates_missing_folder(tmp_path: Path) -> None:
    path = tmp_path / "data" / "expenses.json"

    save_expenses([], path)

    assert path.exists()


def test_load_missing_file_returns_empty_list(tmp_path: Path) -> None:
    assert load_expenses(tmp_path / "missing.json") == []


def test_load_invalid_json_raises_error(tmp_path: Path) -> None:
    path = tmp_path / "bad.json"
    path.write_text("{ this is not json", encoding="utf-8")

    with pytest.raises(ValueError, match="valid JSON"):
        load_expenses(path)


def test_load_json_that_is_not_a_list_raises_error(tmp_path: Path) -> None:
    path = tmp_path / "wrong_shape.json"
    path.write_text('{"amount": 5}', encoding="utf-8")

    with pytest.raises(ValueError, match="list of expenses"):
        load_expenses(path)


@pytest.mark.parametrize(
    "bad_record",
    [
        {"amount": 10, "category": "Food", "description": "No date"},
        {"amount": -5, "category": "Food", "description": "Negative", "date": "2026-12-08"},
        "not a dictionary",
    ],
)
def test_load_invalid_record_raises_error(tmp_path: Path, bad_record: Any) -> None:
    path = tmp_path / "bad_record.json"
    path.write_text(json.dumps([bad_record]), encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid expense record"):
        load_expenses(path)


def test_tracker_remembers_expenses_after_restart(tmp_path: Path) -> None:
    path = tmp_path / "expenses.json"

    first_session = ExpenseTracker(path)
    first_session.add_expense(250.5, "Food", "Lunch", "2026-12-08")

    second_session = ExpenseTracker(path)   # like restarting the program

    assert len(second_session.expenses) == 1
    assert second_session.expenses[0].description == "Lunch"


# CLI helper 

def test_parse_year_month_valid_input() -> None:
    assert parse_year_month("2026-12") == (2026, 12)


@pytest.mark.parametrize("bad_text", ["abc", "2026", "2026-12-01", "2026-ab", ""])
def test_parse_year_month_invalid_input(bad_text: str) -> None:
    with pytest.raises(ValueError):
        parse_year_month(bad_text)