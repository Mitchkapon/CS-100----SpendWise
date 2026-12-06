import streamlit as st
import helpers

st.title("Settings")

settings = helpers.load_settings()


with st.form("settings_form", enter_to_submit=False):
    weekly_budget = st.number_input(
        "Weekly spending budget ($)",
        min_value=0.0,
        value=settings["weekly_budget"],
        step=1.0,
        format="%.2f",
        placeholder="Enter a weekly budget",
        help="Leave this blank if you haven't chosen a weekly budget."
    )

    default_tax_rate = st.number_input(
        "Default tax rate (%)",
        min_value=0.0,
        value=settings["default_tax_rate"],
        step=0.125,
        format="%.3f",
        help="For a 6.625% tax rate, enter 6.625."
    )

    save_clicked = st.form_submit_button("Save settings")

if save_clicked:
    if default_tax_rate is None:
        st.error("Enter a default tax rate, or enter 0 for no added tax.")
    else:
        helpers.save_settings(weekly_budget, default_tax_rate)
        st.success("Settings saved.")