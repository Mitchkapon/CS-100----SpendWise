from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
import uuid
import constants
import streamlit as st

# Load this visitor's purchases, starting with an empty history on their first visit.
def load_assignments():
    if "purchases" not in st.session_state:
        st.session_state["purchases"] = []

    return st.session_state["purchases"]


# Keep the updated purchase history available across pages in this visitor's session.
def save_assignments(purchases):
    st.session_state["purchases"] = purchases

def add_missing_purchase_ids(purchases):
    changed = False

    for purchase in purchases:
        if not purchase.get("id"):
            purchase["id"] = uuid.uuid4().hex
            changed = True

    return changed

# Calculate the added tax and the final price in dollars.
def calculate_purchase_total(amount, tax_type, tax_value):
    cent = Decimal("0.01")
    # Convert from strings so binary float approximations do not affect half-cent rounding.
    subtotal = Decimal(str(amount)).quantize(cent, rounding=ROUND_HALF_UP)
    if tax_type == "Percentage (%)":
        added_tax = subtotal * Decimal(str(tax_value)) / 100
    elif tax_type == "Dollar amount ($)":
        added_tax = Decimal(str(tax_value))
    else:
        added_tax = Decimal("0")

    added_tax = added_tax.quantize(cent, rounding=ROUND_HALF_UP)
    # Convert back to ordinary numbers for Streamlit and JSON.
    return float(added_tax), float(subtotal + added_tax)

# Build a filtered, sorted view without rearranging the stored purchase list.
def filter_and_sort_purchases(purchases, start, end, categories, sort_order):
    visible_purchases = []

    for purchase in purchases:
        purchase_date = date.fromisoformat(purchase["Date of Purchase"])

        if start and purchase_date < start:
            continue
        if end and purchase_date > end:
            continue
        if categories and purchase["Item Category"] not in categories:
            continue

        visible_purchases.append(purchase)

    # ISO dates (YYYY-MM-DD) sort correctly as strings. Amounts are numbers.
    if sort_order in ("Highest amount", "Lowest amount"):
        sort_field = "Amount"
    else:
        sort_field = "Date of Purchase"

    descending = sort_order in ("Newest first", "Highest amount")
    # Use the chosen field of each purchase as its sort key.
    visible_purchases.sort(key=lambda purchase: purchase[sort_field], reverse=descending)
    return visible_purchases

# Load the saved preferences, or use the initial values on the first launch.
def load_settings():
    try:
        with open(constants.SETTINGS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {
            "weekly_budget": None,
            "default_tax_rate": 0.0
        }


# Save both preferences together when the user clicks Save settings.
def save_settings(weekly_budget, default_tax_rate):
    settings = {
        "weekly_budget": weekly_budget,
        "default_tax_rate": default_tax_rate
    }

    with open(constants.SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)

# Find the Monday and Sunday of the week containing the given date.
def get_week_dates(day):
    # weekday() returns 0 for Monday and 6 for Sunday.
    monday = day - timedelta(days=day.weekday())
    sunday = monday + timedelta(days=6)
    return monday, sunday


# Calculate total spending and spending by category, including both dates.
def summarize_spending(purchases, start_date, end_date):
    total_spent = Decimal("0.00")
    category_totals = {}

    for purchase in purchases:
        purchase_date = date.fromisoformat(purchase["Date of Purchase"])

        if start_date <= purchase_date <= end_date:
            # The stored amount already includes tax.
            amount = Decimal(str(purchase["Amount"]))
            category = purchase["Item Category"]

            total_spent += amount

            if category not in category_totals:
                category_totals[category] = Decimal("0.00")
            category_totals[category] += amount

    return total_spent, category_totals