"""
dashboards/streamlit_reconciliation_dashboard.py

TradeBot Streamlit App: Portfolio Reconciliation Dashboard

Features:
- Displays reconciliation between broker positions and expected positions (from order tracker)
- Highlights mismatches, ghost positions, missing fills
- Allows upload of broker position CSV and order log JSON
- Shows summary and downloadable report

Folder: trading_bot/dashboards/
"""

import streamlit as st
import pandas as pd
import json
from utils.portfolio_reconciliation import reconcile_portfolio

st.set_page_config(page_title="Portfolio Reconciliation", layout="wide")
st.title("Portfolio Reconciliation Dashboard")

st.sidebar.header("Upload Broker Positions & Order Log")

broker_file = st.sidebar.file_uploader("Broker Positions CSV", type=["csv"])
order_file = st.sidebar.file_uploader("Order Log JSON", type=["json"])

if broker_file and order_file:
    broker_df = pd.read_csv(broker_file)
    order_events = json.load(order_file)
    order_df = pd.DataFrame(order_events)
    st.subheader("Broker Positions")
    st.dataframe(broker_df)
    st.subheader("Order Events")
    st.dataframe(order_df)

    # Reconciliation
    report = reconcile_portfolio(broker_df, order_df)
    st.subheader("Reconciliation Report")
    st.dataframe(report)

    mismatches = report[report["mismatch"]]
    if not mismatches.empty:
        st.warning(f"{len(mismatches)} mismatches found!")
        st.dataframe(mismatches)
        st.download_button("Download Mismatches CSV", mismatches.to_csv(index=False), file_name="reconciliation_mismatches.csv")
    else:
        st.success("No mismatches found. Portfolio reconciled!")

    st.download_button("Download Full Report CSV", report.to_csv(index=False), file_name="reconciliation_report.csv")
else:
    st.info("Upload both broker positions CSV and order log JSON to view reconciliation report.")
