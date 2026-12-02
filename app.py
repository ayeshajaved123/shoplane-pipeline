# ShopLane dashboard.
#
# Run from the shoplane-pipeline folder (after pipeline.py):
#     streamlit run app.py

from pathlib import Path

import pandas as pd
import streamlit as st

CLEAN = Path("data/clean/orders_clean.csv")

st.set_page_config(page_title="ShopLane dashboard", layout="wide")
st.title("ShopLane dashboard")
st.write("Fictional Pakistani online store, cleaned orders data.")

df = pd.read_csv(CLEAN, parse_dates=["order_date"])

# Filters
cities = st.multiselect("City", sorted(df["city"].unique()), default=sorted(df["city"].unique()))
categories = st.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))

view = df[df["city"].isin(cities) & df["category"].isin(categories)]

# Numbers at the top
col1, col2, col3, col4 = st.columns(4)
col1.metric("Orders", f"{len(view):,}")
col2.metric("Median order value", f"{view['order_value'].median():,.0f} PKR")
col3.metric("Total revenue", f"{view['order_value'].sum():,.0f} PKR")
col4.metric("Average rating", f"{view['rating'].mean():.2f}")

# Charts
st.subheader("Revenue by category")
st.bar_chart(view.groupby("category")["order_value"].sum())

st.subheader("Orders per month")
st.line_chart(view.groupby("month").size())

st.subheader("Orders")
st.dataframe(view, use_container_width=True)

# Findings
st.subheader("Findings")
st.write("- Hyderabad has the highest median order value (4,805 PKR, n = 208). Lahore is lowest (3,870 PKR, n = 1,278).")
st.write("- Orders taking 6+ days average a 2.7 rating (n = 744 rated orders), compared with 4.3 for 1-2 day deliveries (n = 763 rated orders).")
st.write("- Electronics is 15.8% of orders but 41.8% of revenue.")
st.write("- March 2026 had the most orders (1,357), about double the other months.")
