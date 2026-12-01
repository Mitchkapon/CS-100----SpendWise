from datetime import date
from decimal import ROUND_HALF_UP, Decimal
import uuid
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
