from datetime import date
from expense_tracker.expense import CATEGORIES
from expense_tracker.tracker import ExpenseTracker


def print_menu() -> None:
    print("\n=== Expense Tracker ===")
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. Monthly Expense Summary")
    print("4. Exit")


def add_expense_flow(tracker: ExpenseTracker) -> None:
    print(f"Categories: {', '.join(CATEGORIES)}")
    amount = input("Amount: ")
    category = input("Category: ")
    description = input("Description: ")
    date_text = input("Date (YYYY-MM-DD, press Enter for today): ").strip()

    if not date_text:
        date_text = date.today().isoformat()

    try:
        expense = tracker.add_expense(amount, category, description, date_text)
    except ValueError as error:
        print(f"Could not add expense: {error}")
        return

    print(f"Added: {expense}")


def view_expenses_flow(tracker: ExpenseTracker) -> None:
    expenses = tracker.get_all_expenses()

    if not expenses:
        print("No expenses recorded yet.")
        return

    print(f"\n{'Date':<10} | {'Category':<10} | {'Amount':>9} | Description")
    print("-" * 55)
    for expense in expenses:
        print(expense)

    total = round(sum(expense.amount for expense in expenses), 2)
    print("-" * 55)
    print(f"Total: {total:.2f}")


def parse_year_month(text: str) -> tuple[int, int]:
    """Turn '2026-12' into (2026, 12)."""
    
    try:
        year_text, month_text = text.split("-")
        return int(year_text), int(month_text)
    except ValueError:
        raise ValueError("Month must be in YYYY-MM format, e.g. 2026-12.")


def monthly_summary_flow(tracker: ExpenseTracker) -> None:
    text = input("Month (YYYY-MM, press Enter for current month): ").strip()

    try:
        if text:
            year, month = parse_year_month(text)
        else:
            today = date.today()
            year, month = today.year, today.month
        summary = tracker.monthly_summary(year, month)
    except ValueError as error:
        print(f"Could not create summary: {error}")
        return

    if not summary:
        print(f"No expenses found for {year}-{month:02d}.")
        return

    print(f"\nSummary for {year}-{month:02d}")
    print("-" * 25)
    for category, total in sorted(summary.items()):
        print(f"{category:<12} {total:>12.2f}")
    print("-" * 25)
    print(f"{'Total':<12} {round(sum(summary.values()), 2):>12.2f}")


def main() -> None:
    try:
        tracker = ExpenseTracker()
    except ValueError as error:
        print(f"Could not load your saved data: {error}")
        print("Fix or delete the data file, then try again.")
        return

    try:
        while True:
            print_menu()
            choice = input("Choose an option (1-4): ").strip()

            if choice == "1":
                add_expense_flow(tracker)
            elif choice == "2":
                view_expenses_flow(tracker)
            elif choice == "3":
                monthly_summary_flow(tracker)
            elif choice == "4":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please enter 1, 2, 3, or 4.")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")


if __name__ == "__main__":
    main()