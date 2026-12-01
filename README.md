## About SpendWise

[Try the Live Demo Here](https://cs-100----spendwise-czxcxxhhtu9lto5cwkb7iw.streamlit.app/?fbclid=PAVERFWAV7FmpleHRuA2FlbQIxMABwZG9mAmZkaWQWUTTi_Z1nXj9lCo2bZCZfFszgrOEiAXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2ORGERLhewrUPCJxwlAQ6Nki2hZuJzekwV88gI865ladwymcZAOYhdZkFoK_aem_c_97P-a4UVLx3XW0hlr7Tw)

SpendWise is a personal expense tracker built with Python and Streamlit. Use it to record purchases, review spending, and manage transaction history.

## Features

- View total spending, transaction count, and average transaction amount on the dashboard.
- Add purchases with a date, category, and optional description.
- Calculate purchase totals with no tax, percentage tax, or a fixed tax amount.
- Filter transaction history by date and category, and sort by date or amount.
- Edit purchases or review and confirm bulk deletions.
- Store transaction data locally in [`transactions.json`](./transactions.json).

## Run locally

Install the dependencies and start the Streamlit app:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
