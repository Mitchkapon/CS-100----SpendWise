import streamlit as st
import json
import helpers

purchases = helpers.load_assignments()


st.title("Dashboard")

# Calculate total spending amount
total_spending = 0
for purchase in purchases:
    total_spending += purchase["Amount"]

# Calculate average spending amount
if purchases:
    avg_spending = total_spending/len(purchases) 
else:
    avg_spending = 0

col1, col2, col3 = st.columns(3) # Creates 3 columns
col1.metric(label= "Total Amount Spent", value= total_spending, format="dollar") # Displays total spending
col2.metric(label= "Number of transactions", value= len(purchases)) # Displays number of transactions
col3.metric(label= "Average Transcation", value= avg_spending, format="dollar") # Displays average spending amount


st.subheader("Transactions")

if purchases:
    st.dataframe(
        purchases,
        column_config={
            "id": None,
            "Amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
        },
        hide_index=True,
    )
else:
    st.info("No purchases recorded yet.")

