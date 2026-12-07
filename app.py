import streamlit as st

dashboard = st.Page("Views/dashboard.py", title="Dashboard", default=True)
transactions = st.Page("Views/transactions.py", title="Transactions")
settings = st.Page("Views/settings.py", title="Settings")

selected_page = st.navigation([dashboard, transactions, settings])
selected_page.run()
