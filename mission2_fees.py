"""Coaching fee ledger that never loses data (Class 07: File & Error Handling)"""

import csv
import json
from datetime import datetime
from pathlib import Path

# ---------- File paths (pathlib) ----------
DATA_DIR = Path("data")
FEES_FILE = DATA_DIR / "fees.json"
LOG_FILE = DATA_DIR / "payments.log"
CSV_FILE = DATA_DIR / "fee_report.csv"


# ---------- 1. Load data ----------
def load_data():
    try:
        with open(FEES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {}  # First run: no file yet, start with an empty ledger
    except json.JSONDecodeError:
        print("File is corrupted, starting a new ledger")
        return {}

    # Valid JSON but not a dict (e.g. [1, 2] or 5) is treated as corrupted too
    if not isinstance(data, dict):
        print("File is corrupted, starting a new ledger")
        return {}
    return data


# ---------- 2. Save data ----------
def save_data(data):
    with open(FEES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------- 3. Payment log ----------
def write_log(name, amount):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(LOG_FILE, "a", encoding="utf-8") as f:  # "a" = append mode
        f.write(f"{now} | {name} | {amount}\n")


# ---------- 4. Input protection ----------
def read_amount(prompt):
    """Raise ValueError for non-numeric input, or for zero / negative amounts."""
    try:
        amount = int(input(prompt))
    except ValueError:
        raise ValueError("Please enter numbers only") from None
    if amount <= 0:
        raise ValueError("Amount cannot be zero or negative")
    return amount


# ---------- Menu actions ----------
def add_student(data):
    name = input("Student name: ").strip()
    if not name:
        raise ValueError("Name cannot be empty")
    if name in data:
        raise ValueError(f"{name} is already in the ledger")
    fee = read_amount("Monthly fee: ")

    data[name] = {"fee": fee, "paid": 0}
    save_data(data)  # Save right after adding
    print(f"Added {name} (monthly fee {fee})")


def pay_fee(data):
    name = input("Student name: ").strip()
    if name not in data:
        raise KeyError(name)  # Caught by the except KeyError in main()

    amount = read_amount("Amount paid: ")
    due = data[name]["fee"] - data[name]["paid"]
    if amount > due:
        raise ValueError(f"Only {due} is due, cannot accept more than that")

    # Data is changed only after every check has passed
    data[name]["paid"] += amount
    save_data(data)
    write_log(name, amount)
    print(f"{name}: {amount} received, {due - amount} still due")


def show_report(data):
    if not data:
        print("The ledger is empty.")
        return
    total_paid = 0
    total_due = 0
    for name, info in data.items():
        due = info["fee"] - info["paid"]
        total_paid += info["paid"]
        total_due += due
        print(f"{name}: due {due}")
    print(f"-> Total paid {total_paid} | Total due {total_due}")


def make_csv(data):
    # newline="" prevents blank lines between rows on Windows
    # utf-8-sig adds a BOM so Excel detects UTF-8 and shows non-English text correctly
    try:
        with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Monthly Fee", "Paid", "Due"])
            for name, info in data.items():
                writer.writerow([name, info["fee"], info["paid"], info["fee"] - info["paid"]])
    except PermissionError:
        # Windows refuses to write if the file is open in Excel
        print("The CSV file is open in another program. Close it and try again")
        return
    print(f"CSV report created: {CSV_FILE}")


# ---------- Menu and main loop ----------
def show_menu():
    print("\n===== Fee Ledger =====")
    print("1. Add student")
    print("2. Record payment")
    print("3. View report")
    print("4. Create CSV report")
    print("0. Exit")


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)  # Create the data folder if missing
    data = load_data()

    actions = {
        "1": add_student,
        "2": pay_fee,
        "3": show_report,
        "4": make_csv,
    }

    while True:
        show_menu()
        choice = input("Choice: ").strip()

        if choice == "0":
            print("Ledger closed. Goodbye!")
            break

        action = actions.get(choice)
        if action is None:
            print("Please choose a number from 0 to 4")
            continue

        try:
            action(data)
        except ValueError as e:
            print(f"Error: {e}")
        except KeyError:
            print("Error: No student with this name")
        except OSError as e:
            print(f"Error: file problem: {e}")
        # After any error the loop continues, so the menu comes back


if __name__ == "__main__":
    main()