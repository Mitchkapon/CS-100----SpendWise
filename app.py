import streamlit as st

dashboard = st.Page("views/dashboard.py", title="Dashboard", default=True)
transactions = st.Page("views/transactions.py", title="Transactions")

selected_page = st.navigation([dashboard, transactions])
selected_page.run()
