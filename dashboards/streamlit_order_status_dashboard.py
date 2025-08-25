"""
dashboards/streamlit_order_status_dashboard.py

TradeBot Streamlit App: Batch Order Status Dashboard

Features:
- Displays all order events for selected day (from logs/order_tracker/)
- Batch table: order ID, symbol, type, status, qty, price, fill info, errors
- Filters: by order status, symbol, time range
- Highlights errors and partial fills

Folder: trading_bot/dashboards/
"""

import streamlit as st
import pandas as pd
import glob
import os
import json
from datetime import datetime

ORDER_LOG_DIR = "logs/order_tracker"

st.set_page_config(page_title="Order Status Dashboard", layout="wide")
st.title("Order Status Dashboard")

# --- File selector ---
st.sidebar.header("Select Date")
order_files = glob.glob(os.path.join(ORDER_LOG_DIR, "*.json"))
dates = [os.path.basename(f).replace(".json", "") for f in order_files]
selected_date = st.sidebar.selectbox("Order Log Date", dates[::-1])

if selected_date:
    file_path = os.path.join(ORDER_LOG_DIR, f"{selected_date}.json")
    with open(file_path, "r") as f:
        events = json.load(f)
    df = pd.DataFrame(events)
    st.subheader(f"Order Events for {selected_date}")
    # Basic columns
    cols = ["timestamp", "order_id", "event", "info"]
    st.dataframe(df[cols], use_container_width=True)

    # Filters
    status_filter = st.sidebar.multiselect("Status/Event", df["event"].unique(), default=list(df["event"].unique()))
    symbol_filter = st.sidebar.text_input("Symbol Filter").upper()
    filtered = df[df["event"].isin(status_filter)]
    if symbol_filter:
        filtered = filtered[filtered["info"].apply(lambda x: x.get("symbol", "").upper() == symbol_filter)]
    st.subheader("Filtered Orders")
    st.dataframe(filtered[cols], use_container_width=True)

    # Highlight errors
    errors = filtered[filtered["event"].str.contains("error|rejected", case=False)]
    if not errors.empty:
        st.warning(f"{len(errors)} errors/rejected orders found.")
        st.dataframe(errors[cols], use_container_width=True)

    # Partial fills
    partials = filtered[filtered["event"] == "partial_fill"]
    if not partials.empty:
        st.info(f"{len(partials)} partial fills found.")
        st.dataframe(partials[cols], use_container_width=True)

    # Download
    st.download_button("Download All Order Events CSV", filtered.to_csv(index=False), file_name=f"{selected_date}_orders.csv")
else:
    st.info("No order logs found in logs/order_tracker/. Place orders to generate logs.")
