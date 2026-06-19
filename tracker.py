import argparse
import json
import os
from datetime import datetime

# Define the flat-file storage location
FILE_NAME = "expenses.json"

def load_expenses():
    """Loads expenses from the JSON file. Returns an empty list if the file doesn't exist."""
    if not os.path.exists(FILE_NAME):
        return []
    
    try:
        with open(FILE_NAME, 'r') as file:
            return json.load(file)
    except json.JSONDecodeError:
        print("Error: The data file is corrupted. Starting with an empty tracker.")
        return []

def save_expenses(expenses):
    """Saves the list of expense dictionaries to the JSON file."""
    try:
        with open(FILE_NAME, 'w') as file:
            json.dump(expenses, file, indent=4)
    except IOError as e:
        print(f"Error saving to file: {e}")

def add_expense(args):
    """Handles adding a new expense."""
    expenses = load_expenses()
    
    # Generate a simple ID based on the highest existing ID
    new_id = 1 if not expenses else max(emp["id"] for emp in expenses) + 1
    date_str = datetime.today().strftime('%Y-%m-%d')
    
    new_expense = {
        "id": new_id,
        "date": date_str,
        "amount": args.amount,
        "category": args.category.title(),
        "description": args.description
    }
    
    expenses.append(new_expense)
    save_expenses(expenses)
    print(f"Success! Added expense #{new_id}: ${args.amount:.2f} for '{args.description}'.")

def view_expenses(args):
    """Displays all expenses in a formatted table."""
    expenses = load_expenses()
    
    if not expenses:
        print("No expenses recorded yet.")
        return

    print(f"{'ID':<5} | {'Date':<12} | {'Category':<15} | {'Amount':<10} | {'Description'}")
    print("-" * 70)
    
    total = 0
    for exp in expenses:
        total += exp['amount']
        print(f"{exp['id']:<5} | {exp['date']:<12} | {exp['category']:<15} | ${exp['amount']:<9.2f} | {exp['description']}")
    
    print("-" * 70)
    print(f"Total Expenses: ${total:.2f}")

def delete_expense(args):
    """Deletes an expense based on its ID."""
    expenses = load_expenses()
    
    # Find the expense with the matching ID
    original_count = len(expenses)
    expenses = [exp for exp in expenses if exp["id"] != args.id]
    
    if len(expenses) < original_count:
        save_expenses(expenses)
        print(f"Success! Expense #{args.id} has been deleted.")
    else:
        print(f"Error: Expense #{args.id} not found.")

def main():
    # Setup the main argument parser
    parser = argparse.ArgumentParser(description="A robust CLI Expense Tracker.")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    subparsers.required = True # Ensure a command is always provided

    # Subparser for the 'add' command
    add_parser = subparsers.add_parser("add", help="Add a new expense")
    add_parser.add_argument("-a", "--amount", type=float, required=True, help="Cost of the expense")
    add_parser.add_argument("-c", "--category", type=str, required=True, help="Category (e.g., Food, Travel)")
    add_parser.add_argument("-d", "--description", type=str, required=True, help="Brief description")
    add_parser.set_defaults(func=add_expense)

    # Subparser for the 'view' command
    view_parser = subparsers.add_parser("view", help="View all expenses")
    view_parser.set_defaults(func=view_expenses)

    # Subparser for the 'delete' command
    delete_parser = subparsers.add_parser("delete", help="Delete an expense by ID")
    delete_parser.add_argument("--id", type=int, required=True, help="ID of the expense to delete")
    delete_parser.set_defaults(func=delete_expense)

    # Parse arguments and trigger the appropriate function
    try:
        args = parser.parse_args()
        args.func(args)
    except ValueError as e:
        print(f"Input Error: {e}")

if __name__ == "__main__":
    main()