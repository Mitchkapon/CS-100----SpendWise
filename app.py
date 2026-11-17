import streamlit as st
import helpers

st.title("SpendWise")
st.write("Your student budget and purchase planner.")

purchases = helpers.load_assignments()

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