from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

import streamlit as st

import constants
import helpers


# Show the same validation messages when adding or editing a purchase.
def valid_purchase_details(name, purchase_date):
    if not name.strip():
        st.error("Please enter a purchase name.")
        return False
    if purchase_date is None or purchase_date > date.today():
        st.error("Please choose a purchase date of today or earlier.")
        return False
    return True


# Show the purchase fields and total with tax. Save when the user clicks "Add purchase".
def show_add_purchase(purchases):
    st.subheader("Add a Purchase")

    purchase_name = st.text_input("Purchase name", key="add_purchase_name")
    amount = st.number_input(
        "Purchase amount ($)", min_value=0.0, value=0.0, step=0.01, format="%.2f"
    )

    default_rate = float(helpers.load_settings()["default_tax_rate"])

    # A new widget key restores the default after a purchase or a change in Settings.
    tax_entry = st.session_state.get("tax_entry", 0)
    tax_key = f"add_tax_{tax_entry}_{default_rate}"

    tax_type = st.selectbox(
        "Tax",
        ["Already included / No tax", "Percentage (%)", "Dollar amount ($)"],
        index=1 if default_rate > 0 else 0,
        key=f"{tax_key}_mode"
    )

    tax_value = 0.0
    if tax_type != "Already included / No tax":
        percentage = tax_type == "Percentage (%)"
        tax_value = st.number_input(
            "Tax rate (%)" if percentage else "Tax amount ($)",
            min_value=0.0,
            value=default_rate if percentage else 0.0,
            step=0.01,
            format="%.3f" if percentage else "%.2f",
            key=f"{tax_key}_{tax_type}"
        )

    purchase_date = st.date_input(
        "Purchase date", value=date.today(), max_value=date.today(),
        format="YYYY-MM-DD", key="add_purchase_date"
    )
    category = st.selectbox("Purchase category", constants.CATEGORIES, key="add_purchase_category")
    purchase_description = st.text_area("Description (optional)", key="add_purchase_description")

    # Use the same total for the preview and the saved purchase.
    added_tax, total = helpers.calculate_purchase_total(amount, tax_type, tax_value)
    if tax_type != "Already included / No tax":
        st.caption(f"Added tax: ${added_tax:.2f}")
    st.metric("Purchase total", f"${total:.2f}")

    # Changing an input refreshes the preview. Only the button writes a purchase.
    if not st.button("Add purchase"):
        return
    if not valid_purchase_details(purchase_name, purchase_date):
        return

    purchase = {
        # The ID distinguishes purchases even when all visible fields match.
        "id": uuid4().hex,
        "Item name": purchase_name.strip(),
        "Amount": total,
        "Date of Purchase": purchase_date.isoformat(),
        "Item Category": category,
        "Purchase Description": purchase_description.strip()
    }

    purchases.append(purchase)
    helpers.save_assignments(purchases)
    st.session_state["purchase_update_message"] = f"Purchase saved! Total: ${total:.2f}"

    # The next purchase starts with the saved tax rate, even after a one-time override.
    st.session_state["tax_entry"] = tax_entry + 1
    st.rerun()


# Cancel confirmation when the set of purchases being reviewed changes.
def clear_deletion_review():
    # Cancel is also safe when there is no pending review.
    st.session_state.pop("pending_bulk_delete", None)


# Clear both the selected purchases and their pending deletion confirmation.
def clear_delete_selection():
    clear_deletion_review()
    st.session_state["bulk_delete_selection"] = []


# Restore the initial history view and discard its deletion selection.
def reset_history_filters():
    st.session_state["history_start"] = None
    st.session_state["history_end"] = None
    st.session_state["history_categories"] = []
    st.session_state["history_sort"] = constants.SORT_OPTIONS[0]
    clear_delete_selection()

# Build readable dropdown labels keyed by permanent purchase IDs.
def build_purchase_labels(purchases):
    labels = {}

    for number, purchase in enumerate(purchases, start=1):
        label = (
            f"#{number} · {purchase['Item name']} · "
            f"{purchase['Date of Purchase']} · ${purchase['Amount']:.2f}"
        )

        # Collapse spaces and line breaks to keep the preview on one line.
        description = " ".join((purchase.get("Purchase Description") or "").split())
        if description:
            preview = description[:40]
            if len(description) > 40:
                preview = preview.rstrip() + "…"
            label += f" · {preview}"

        labels[purchase["id"]] = label

    return labels


# Handle the Close button by removing the saved notification.
def dismiss_purchase_notification():
    st.session_state.pop("purchase_update_message", None)


# After an edit or deletion, refresh the table and clear any old deletion selection.
def refresh_after_change(message):
    st.session_state["purchase_update_message"] = message
    # Streamlit requires the multiselect to be reset before it is drawn on the next run.
    st.session_state["reset_delete_selection"] = True
    st.rerun()


# Show the most recent purchase update until the user dismisses it.
def show_purchase_notification():
    if "purchase_update_message" not in st.session_state:
        return

    with st.container(key="purchase_notification"):
        st.text(st.session_state["purchase_update_message"])
        st.button("Close", key="close_purchase_notification", on_click=dismiss_purchase_notification)


# Edit a visible purchase and save the change to the complete history.
def show_purchase_editor(purchases, visible_labels):
    st.subheader("Edit a Purchase")

    # Users see the label, but the widget returns the ID.
    selected_id = st.selectbox(
        "Choose a purchase to edit",
        options=list(visible_labels),
        format_func=visible_labels.get
    )
    purchases_by_id = {purchase["id"]: purchase for purchase in purchases}
    # This dictionary is the actual record in the full purchases list.
    purchase = purchases_by_id[selected_id]

    # A different form key loads the selected purchase’s own input values.
    with st.form(f"edit_purchase_{selected_id}", enter_to_submit=False):
        edited_name = st.text_input("Purchase name", value=purchase["Item name"])
        # The saved amount already includes tax, so editing never reapplies it.
        edited_amount = st.number_input(
            "Total paid, including tax ($)",
            min_value=0.0,
            value=float(purchase["Amount"]),
            step=0.01,
            format="%.2f"
        )
        edited_date = st.date_input(
            "Purchase date",
            value=date.fromisoformat(purchase["Date of Purchase"]),
            max_value=date.today(),
            format="YYYY-MM-DD"
        )
        edited_category = st.selectbox(
            "Purchase category",
            options=constants.CATEGORIES,
            index=constants.CATEGORIES.index(purchase["Item Category"])
        )
        edited_description = st.text_area(
            "Description (optional)",
            value=purchase.get("Purchase Description") or ""
        )
        save_clicked = st.form_submit_button("Save changes")

    if not save_clicked:
        return
    if not valid_purchase_details(edited_name, edited_date):
        return

    purchase["Item name"] = edited_name.strip()
    purchase["Amount"] = round(edited_amount, 2)
    purchase["Date of Purchase"] = edited_date.isoformat()
    purchase["Item Category"] = edited_category
    purchase["Purchase Description"] = edited_description.strip()

    # Save the full list, even when the purchase no longer matches the filter.
    helpers.save_assignments(purchases)
    refresh_after_change(f"Changes saved for {purchase['Item name']}.")


# Let the user review and confirm one or more purchases for deletion.
def show_bulk_delete(purchases, visible_labels):
    st.subheader("Delete Purchases")

    selected_ids = st.multiselect(
        "Choose one or more purchases to delete",
        options=list(visible_labels),
        format_func=visible_labels.get,
        key="bulk_delete_selection",
        on_change=clear_deletion_review
    )

    if st.button("Review deletion", disabled=not selected_ids):
        # Snapshot the IDs so confirmation applies only to the reviewed selection.
        st.session_state["pending_bulk_delete"] = selected_ids.copy()

    pending_ids = st.session_state.get("pending_bulk_delete", [])
    # Only show Confirm while the current selection still matches the review.
    if not pending_ids or pending_ids != selected_ids:
        return

    st.warning(f"Purchases selected for deletion: {len(pending_ids)}")
    for purchase_id in pending_ids:
        st.text(visible_labels[purchase_id])

    confirm_col, cancel_col = st.columns(2)
    if confirm_col.button("Confirm deletion"):
        # Keep every record in the full history except the confirmed IDs.
        remaining = [purchase for purchase in purchases if purchase["id"] not in pending_ids]
        helpers.save_assignments(remaining)

        count = len(pending_ids)
        noun = "purchase" if count == 1 else "purchases"
        refresh_after_change(f"{count} {noun} deleted.")

    # Cancel dismisses the review and lets the user adjust the selection.
    if cancel_col.button("Cancel"):
        clear_deletion_review()
        st.rerun()


# Display the filtered history and offer editing and deletion for its visible rows.
def show_purchase_history(purchases):
    st.subheader("Purchase History")

    if not purchases:
        st.info("No purchases recorded yet.")
        return

    start_col, end_col = st.columns(2)
    start = start_col.date_input(
        "Start date", value=None, format="YYYY-MM-DD",
        key="history_start", on_change=clear_delete_selection
    )
    end = end_col.date_input(
        "End date", value=None, format="YYYY-MM-DD",
        key="history_end", on_change=clear_delete_selection
    )
    categories = st.multiselect(
        "Filter by category", constants.CATEGORIES, placeholder="All categories",
        key="history_categories", on_change=clear_delete_selection
    )
    sort_order = st.selectbox(
        "Sort purchases", constants.SORT_OPTIONS,
        key="history_sort", on_change=clear_delete_selection
    )
    st.button("Reset filters", on_click=reset_history_filters)

    if start and end and start > end:
        st.error("The end date must be on or after the start date.")
        return

    visible_purchases = helpers.filter_and_sort_purchases(purchases, start, end, categories, sort_order)
    if not visible_purchases:
        st.info("No purchases match these filters.")
        return

    st.dataframe(
        visible_purchases,
        column_config={
            # Hide internal IDs in the table while retaining them for edits and deletions.
            "id": None,
            "Amount": st.column_config.NumberColumn("Amount", format="$%.2f")
        },
        hide_index=True
    )

    # Number purchases in their original order so labels stay familiar when sorted.
    all_labels = build_purchase_labels(purchases)
    visible_labels = {}
    for purchase in visible_purchases:
        purchase_id = purchase["id"]
        visible_labels[purchase_id] = all_labels[purchase_id]
    show_purchase_editor(purchases, visible_labels)
    show_bulk_delete(purchases, visible_labels)


st.title("Transactions")

# Streamlit uses the container key as a CSS class. Fix that container to the viewport.
st.html("""
    <style>
    /* Hide the keyboard hint beneath input fields. */
    [data-testid="InputInstructions"],
    [data-testid="stInputInstructions"] {
        display: none;
    }

    .st-key-purchase_notification {
        position: fixed;
        bottom: 1rem;
        right: 1rem;
        z-index: 1000;
        box-sizing: border-box;
        width: min(24rem, calc(100vw - 2rem));
        padding: 1rem;
        border-left: 4px solid #21804b;
        border-radius: 0.75rem;
        background-color: var(--st-background-color, Canvas);
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
    }
    </style>
""")

# Widget selections must be reset before the multiselect is drawn again.
if st.session_state.pop("reset_delete_selection", False):
    clear_delete_selection()

purchases = helpers.load_assignments()

show_add_purchase(purchases)
show_purchase_history(purchases)
show_purchase_notification()