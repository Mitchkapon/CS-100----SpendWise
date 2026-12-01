import streamlit as st

dashboard = st.Page("Views/dashboard.py", title="Dashboard", default=True)
transactions = st.Page("Views/transactions.py", title="Transactions")

selected_page = st.navigation([dashboard, transactions])
selected_page.run()
