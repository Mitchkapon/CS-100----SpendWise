import json
import math
from datetime import date
import uuid


# Validates numeric input and rejects negative amounts
def get_nonnegative_number(prompt):
    while True:
        user_input = input(prompt).strip()
        digits_only = user_input.replace(".", "", 1)

        if digits_only and all(
            character in "0123456789" for character in digits_only
        ):
            number = float(user_input)

            if math.isfinite(number):
                return number

        print("Please enter a nonnegative number, such as 12.50.")


# Asks again until the user enters one of the allowed choices
def get_choice(prompt, choices):
    while True:
        choice = input(prompt).strip().lower()

        if choice in choices:
            return choice

        print(f"Invalid input. Choose from: {', '.join(choices)}.")


def add_tax(amount):
    # Determine if tax is included in the amount.
    includes_tax = get_choice(
        "Does the amount listed above already include tax? (y/n): ",
        ("y", "n")
    )

    if includes_tax == "y":
        print("No tax added to total.")
        return amount

    # Ask whether tax is in % or $. Otherwise, ask user to input again.
    tax_type = get_choice(
        "Is the tax amount in % or $?: ",
        ("%", "$")
    )

    tax_amount = get_nonnegative_number(
        f"Enter tax amount (in {tax_type}): "
    )

    # Convert percentage tax into a dollar amount
    if tax_type == "%":
        tax_amount = amount * tax_amount / 100

    print(f"Item tax of ${tax_amount:.2f} has been added to total.")
    return round(amount + tax_amount, 2)


def get_purchase_date():
    # NOTE: Streamlit has a date widget where the user can enter
    # the date through a dropdown calendar.
    # The widget returns a date object; use .isoformat() to convert
    # it to a string in YYYY-MM-DD format for JSON saving.
    while True:
        purchase_date = input("Enter purchase date (YYYY-MM-DD): ").strip()

        try:
            checked_date = date.fromisoformat(purchase_date)

            if checked_date.isoformat() != purchase_date:
                print("Use YYYY-MM-DD format.")
            elif checked_date > date.today():
                print("The purchase date cannot be in the future.")
            else:
                return purchase_date

        except ValueError:
            print("Enter a valid date in YYYY-MM-DD format.")


def get_purchase_description():
    # Upon user request, the user adds description of purchase.
    # Otherwise, no purchase description added.
    wants_description = get_choice(
        "Do you want to add a purchase description? (y/n): ",
        ("y", "n")
    )

    if wants_description == "y":
        description = input("Enter purchase description here: ")
        print("Purchase description added.")
        return description

    print("No description added to purchase.")
    return ""

# Loads purchases from the JSON file
def load_assignments(filename="transactions.json"):
    try:
        with open(filename, "r") as file:
            purchases = json.load(file)

    except FileNotFoundError:
        # Start with an empty list if no saved file exists yet
        return []

    # Save older purchases if we gave any of them a new ID
    if add_missing_purchase_ids(purchases):
        save_assignments(purchases, filename=filename)

    return purchases


# Saves purchases into the local JSON file
def save_assignments(purchases, filename="transactions.json"):
    with open(filename, "w") as file:
        # Indent for readability
        add_missing_purchase_ids(purchases)
        json.dump(purchases, file, indent=4)

def add_missing_purchase_ids(purchases):
    changed = False

    for purchase in purchases:
        if not purchase.get("id"):
            purchase["id"] = uuid.uuid4().hex
            changed = True

    return changed