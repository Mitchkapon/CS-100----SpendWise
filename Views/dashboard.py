from datetime import date
from decimal import Decimal

import streamlit as st
import helpers


st.title("Dashboard")

purchases = helpers.load_assignments()
settings = helpers.load_settings()


# Show spending across all recorded purchases.
st.subheader("All Time")

total_spending = 0
for purchase in purchases:
    total_spending += purchase["Amount"]

if purchases:
    avg_spending = total_spending / len(purchases)
else:
    avg_spending = 0

col1, col2, col3 = st.columns(3)
col1.metric("Total Amount Spent", f"${total_spending:,.2f}")
col2.metric("Number of Transactions", len(purchases))
col3.metric("Average Transaction", f"${avg_spending:,.2f}")


# Calculate spending for the current Monday–Sunday week.
st.subheader("This Week")

today = date.today()
monday, sunday = helpers.get_week_dates(today)
weekly_total, category_totals = helpers.summarize_spending(purchases, monday, sunday)

st.caption(f"{monday:%b %d, %Y} – {sunday:%b %d, %Y}")

weekly_budget = settings["weekly_budget"]

# A blank budget means the user hasn't set one. A $0 budget is still valid.
if weekly_budget is None:
    st.metric("Weekly Spending", f"${weekly_total:,.2f}")
    st.info("Set a weekly budget in Settings to see your balance and daily allowance.")
else:
    # The weekly total is a Decimal, so convert the saved budget before subtracting.
    weekly_budget = Decimal(str(weekly_budget))
    remaining = weekly_budget - weekly_total

    # Include today: Friday has three days remaining, and Sunday has one.
    days_left = (sunday - today).days + 1
    if remaining > 0:
        daily_allowance = remaining / days_left
    else:
        daily_allowance = 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Weekly Budget", f"${weekly_budget:,.2f}")
    col2.metric("Weekly Spending", f"${weekly_total:,.2f}")

    if remaining < 0:
        col3.metric("Over Budget By", f"${abs(remaining):,.2f}")
    else:
        col3.metric("Remaining Budget", f"${remaining:,.2f}")

    col4.metric("Daily Allowance", f"${daily_allowance:,.2f}")
    st.caption("Daily allowance divides the remaining budget across today through Sunday.")

    # A $0 budget has no percentage. For other budgets, the bar fills up to 100%.
    if weekly_budget > 0:
        fraction_used = float(weekly_total / weekly_budget)
        st.progress(min(fraction_used, 1.0), text=f"{fraction_used:.0%} of weekly budget used")


# Show the category breakdown even if the user hasn't set a budget.
st.subheader("Weekly Spending by Category")

if not category_totals:
    st.info("No purchases recorded this week.")
else:
    chart_data = {
        "Category": list(category_totals),
        "Amount ($)": [float(amount) for amount in category_totals.values()]
    }
    st.bar_chart(chart_data, x="Category", y="Amount ($)")

    # Include every category tied for the highest amount.
    highest_amount = max(category_totals.values())
    highest_categories = []

    for category, amount in category_totals.items():
        if amount == highest_amount:
            highest_categories.append(category)

    if highest_amount == 0:
        st.write("This week's recorded purchases total $0.00.")
    elif len(highest_categories) == 1:
        st.write(f"Highest-spending category: {highest_categories[0]} (${highest_amount:,.2f}).")
    else:
        names = ", ".join(highest_categories)
        st.write(f"Tied for highest spending: {names} (${highest_amount:,.2f} each).")


# Display the full purchase history, including purchases from earlier weeks.
st.subheader("Transactions")

if purchases:
    st.dataframe(
        purchases,
        column_config={
            "id": None,
            "Amount": st.column_config.NumberColumn("Amount", format="$%.2f")
        },
        hide_index=True
    )
else:
    st.info("No purchases recorded yet.")