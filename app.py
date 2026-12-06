import streamlit as st

dashboard = st.Page("views/dashboard.py", title="Dashboard", default=True)
transactions = st.Page("views/transactions.py", title="Transactions")
settings = st.Page("views/settings.py", title="Settings")

selected_page = st.navigation([dashboard, transactions, settings])
selected_page.run()