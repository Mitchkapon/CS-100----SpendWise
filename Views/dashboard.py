import streamlit as st
import json
import helpers

transactions = helpers.load_assignments()

st.set_page_config(layout="wide")
st.title("Dashboard")

# Calculate total spending amount
total_spending = 0
for purchase in transactions:
    total_spending += purchase["Amount"]

# Calculate average spending amount
if transactions:
    avg_spending = total_spending/len(transactions) 
else:
    avg_spending = 0

col1, col2, col3 = st.columns(3) # Creates 3 columns
col1.metric(label= "Total Amount Spent", value= total_spending, format="dollar") # Displays total spending
col2.metric(label= "Number of transactions", value= len(transactions)) # Displays number of transactions
col3.metric(label= "Average Transcation", value= avg_spending, format="dollar") # Displays average spending amount


st.subheader("Transactions")

if transactions:
    st.dataframe(
        transactions,
        column_config={
            "id": None,
            "Amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
        },
        hide_index=True,
    )
else:
    st.info("No purchases recorded yet.")

