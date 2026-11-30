from datetime import date
from uuid import uuid4

import streamlit as st
import helpers


CATEGORIES = [
    "Food",
    "Groceries",
    "Transportation",
    "School",
    "Entertainment",
    "Shopping",
    "Other"
]


def build_purchase_labels(purchases):
    purchase_labels = {}

    for number, purchase in enumerate(purchases, start=1):
        label = (
            f"#{number} · {purchase['Item name']} · "
            f"{purchase['Date of Purchase']} · ${purchase['Amount']:.2f}"
        )

        description = " ".join((purchase.get("Purchase Description") or "").split())
        if description:
            preview = description[:40]
            if len(description) > 40:
                preview = preview.rstrip() + "…"
            label += f" · {preview}"

        purchase_labels[purchase["id"]] = label

    return purchase_labels


def dismiss_purchase_notification():
    st.session_state.pop("purchase_update_message", None)


def show_purchase_notification():
    if "purchase_update_message" not in st.session_state:
        return

    st.html("""
        <style>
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

    with st.container(key="purchase_notification"):
        st.text(st.session_state["purchase_update_message"])
        st.button(
            "Close",
            key="close_purchase_notification",
            on_click=dismiss_purchase_notification
        )


def show_purchase_editor(purchases, purchase_labels):
    st.subheader("Edit a Purchase")

    purchases_by_id = {purchase["id"]: purchase for purchase in purchases}

    selected_id = st.selectbox(
        "Choose a purchase to edit",
        options=list(purchase_labels),
        format_func=purchase_labels.get
    )

    purchase = purchases_by_id[selected_id]

    # Each purchase gets its own form so switching purchases loads its values.
    with st.form(f"edit_purchase_{selected_id}", enter_to_submit=False):
        edited_name = st.text_input(
            "Purchase name",
            value=purchase["Item name"]
        )

        # The stored amount already includes any tax applied at purchase entry.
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
            options=CATEGORIES,
            index=CATEGORIES.index(purchase["Item Category"])
        )

        edited_description = st.text_area(
            "Description (optional)",
            value=purchase.get("Purchase Description") or ""
        )

        save_clicked = st.form_submit_button("Save changes")

    if save_clicked:
        if not edited_name.strip():
            st.error("Please enter a purchase name.")
        elif edited_date is None:
            st.error("Please select a purchase date.")
        elif edited_date > date.today():
            st.error("The purchase date cannot be in the future.")
        else:
            purchase["Item name"] = edited_name.strip()
            purchase["Amount"] = round(edited_amount, 2)
            purchase["Date of Purchase"] = edited_date.isoformat()
            purchase["Item Category"] = edited_category
            purchase["Purchase Description"] = edited_description.strip()

            helpers.save_assignments(purchases)

            st.session_state["reset_delete_selection"] = True
            st.session_state["purchase_update_message"] = (
                f"Changes saved for {purchase['Item name']}."
            )
            st.rerun()


def clear_deletion_review():
    st.session_state.pop("pending_bulk_delete", None)


def show_bulk_delete(purchases, purchase_labels):
    st.subheader("Delete Purchases")

    selected_ids = st.multiselect(
        "Choose one or more purchases to delete",
        options=list(purchase_labels),
        format_func=purchase_labels.get,
        key="bulk_delete_selection",
        on_change=clear_deletion_review
    )

    if st.button("Review deletion", disabled=not selected_ids):
        st.session_state["pending_bulk_delete"] = selected_ids.copy()

    pending_ids = st.session_state.get("pending_bulk_delete", [])
    if not pending_ids or pending_ids != selected_ids:
        return

    st.warning(f"Purchases selected for deletion: {len(pending_ids)}")
    for purchase_id in pending_ids:
        st.text(purchase_labels[purchase_id])

    confirm_col, cancel_col = st.columns(2)

    if confirm_col.button("Confirm deletion"):
        remaining_purchases = [
            purchase for purchase in purchases
            if purchase["id"] not in pending_ids
        ]

        helpers.save_assignments(remaining_purchases)

        st.session_state["reset_delete_selection"] = True
        st.session_state["purchase_update_message"] = (
            f"{len(pending_ids)} purchases deleted."
        )
        st.rerun()

    if cancel_col.button("Cancel"):
        clear_deletion_review()
        st.rerun()


st.title("Transactions")

# Clear the selection before the deletion widget is created on this run.
if st.session_state.pop("reset_delete_selection", False):
    st.session_state["bulk_delete_selection"] = []
    clear_deletion_review()

purchases = helpers.load_assignments()

st.subheader("Add a Purchase")

# Keep the tax selector outside the form so the tax input updates immediately.
tax_type = st.selectbox(
    "Tax",
    ["Already included / No tax", "Percentage (%)", "Dollar amount ($)"]
)

with st.form("purchase_form", enter_to_submit=False):
    purchase_name = st.text_input("Purchase name")

    amount = st.number_input(
        "Purchase amount ($)",
        min_value=0.0,
        value=0.0,
        step=0.01,
        format="%.2f"
    )

    tax_value = 0.0

    if tax_type != "Already included / No tax":
        tax_value = st.number_input(
            "Tax rate (%)" if tax_type == "Percentage (%)" else "Tax amount ($)",
            min_value=0.0,
            value=0.0,
            step=0.01,
            format="%.3f" if tax_type == "Percentage (%)" else "%.2f"
        )

    purchase_date = st.date_input(
        "Purchase date",
        value=date.today(),
        max_value=date.today(),
        format="YYYY-MM-DD"
    )

    category = st.selectbox("Purchase category", CATEGORIES)
    purchase_description = st.text_area("Description (optional)")
    submitted = st.form_submit_button("Add purchase")

if submitted:
    if not purchase_name.strip():
        st.error("Please enter a purchase name.")
    elif purchase_date is None:
        st.error("Please select a purchase date.")
    elif purchase_date > date.today():
        st.error("The purchase date cannot be in the future.")
    else:
        amount = round(amount, 2)

        if tax_type == "Percentage (%)":
            tax_amount = amount * tax_value / 100
        elif tax_type == "Dollar amount ($)":
            tax_amount = tax_value
        else:
            tax_amount = 0.0

        total = round(amount + tax_amount, 2)

        purchase = {
            "id": uuid4().hex,
            "Item name": purchase_name.strip(),
            "Amount": total,
            "Date of Purchase": purchase_date.isoformat(),
            "Item Category": category,
            "Purchase Description": purchase_description.strip()
        }

        purchases.append(purchase)
        helpers.save_assignments(purchases)

        st.session_state["purchase_update_message"] = (
            f"Purchase saved! Total: ${total:.2f}"
        )

st.subheader("Purchase History")

if not purchases:
    st.info("No purchases recorded yet.")
else:
    st.dataframe(
        purchases,
        column_config={
            "id": None,
            "Amount": st.column_config.NumberColumn(
                "Amount",
                format="$%.2f"
            )
        },
        hide_index=True
    )

    purchase_labels = build_purchase_labels(purchases)
    show_purchase_editor(purchases, purchase_labels)
    show_bulk_delete(purchases, purchase_labels)

# Keep this outside the history block so deleting the last purchase
# still shows its confirmation.
show_purchase_notification()