from datetime import date

import streamlit as st
import helpers


st.title("SpendWise")
st.write("Your student budget and purchase planner.")

# Load previously saved purchases
purchases = helpers.load_assignments()

st.subheader("Add a Purchase")

# NOTE Tax has to be at the top in order to have conditional tax amouint field. May be better to have those next to each other
# but always show the tax amount field, idk
tax_type = st.selectbox(
    "Tax",
    ["Already included / No tax", "Percentage (%)", "Dollar amount ($)"]
)

# Collect purchase details together in one form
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

    category = st.selectbox(
        "Purchase category",
        [
            "Food",
            "Groceries",
            "Transportation",
            "School",
            "Entertainment",
            "Shopping",
            "Other"
        ]
    )

    purchase_description = st.text_area("Description (optional)")

    submitted = st.form_submit_button("Add purchase")

# Only add and save a purchase when the form is submitted
if submitted:
    if not purchase_name.strip():
        st.error("Please enter a purchase name.")
    elif purchase_date is None:
        st.error("Please select a purchase date.")
    elif purchase_date > date.today():
        st.error("The purchase date cannot be in the future.")
    else:
        # Calculate tax and the final purchase amount
        amount = round(amount, 2)

        if tax_type == "Percentage (%)":
            tax_amount = amount * tax_value / 100
        elif tax_type == "Dollar amount ($)":
            tax_amount = tax_value
        else:
            tax_amount = 0.0

        total = round(amount + tax_amount, 2)

        # Keep the same dictionary structure as the terminal version
        purchase = {
            "Item name": purchase_name.strip(),
            "Amount": total,
            "Date of Purchase": purchase_date.isoformat(),
            "Item Category": category,
            "Purchase Description": purchase_description.strip()
        }

        purchases.append(purchase)
        helpers.save_assignments(purchases)

        st.success(f"Purchase saved! Total: ${total:.2f}")

# Display purchases after processing the form so new entries appear immediately
st.subheader("Purchase History")

if not purchases:
    st.info("No purchases recorded yet.")
else:
    st.dataframe(
        purchases,
        column_config={
            "Amount": st.column_config.NumberColumn(
                "Amount",
                format="$%.2f"
            )
        },
        hide_index=True
    )