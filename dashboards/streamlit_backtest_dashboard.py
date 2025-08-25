"""
dashboards/streamlit_backtest_dashboard.py

TradeBot Streamlit App: Backtest Visualization Dashboard

Features:
- Visualizes backtest results: equity curve, drawdown, win rate, trade summary
- Loads results from logs/backtest/*.csv
- Lets user select symbol, timeframe, date range, and strategy
- Interactive charts/tables for PnL, trades, risk metrics
- Download summary as CSV

Folder: trading_bot/dashboards/
"""

import streamlit as st
import pandas as pd
import glob
import os

BACKTEST_DIR = "logs/backtest"

st.set_page_config(page_title="Backtest Dashboard", layout="wide")
st.title("TradeBot Backtest Results Dashboard")

# --- File selector ---
st.sidebar.header("Select Backtest Result")
csv_files = glob.glob(os.path.join(BACKTEST_DIR, "*.csv"))
file_options = [os.path.basename(f) for f in csv_files]
selected_file = st.sidebar.selectbox("Backtest Result File", file_options)

if selected_file:
    file_path = os.path.join(BACKTEST_DIR, selected_file)
    trades_df = pd.read_csv(file_path)
    st.subheader(f"Trades from {selected_file}")
    st.dataframe(trades_df, use_container_width=True)

    # --- Equity Curve ---
    st.subheader("Equity Curve")
    initial_cap = st.sidebar.number_input("Initial Capital", value=1200000)
    equity_curve = [initial_cap]
    for i, row in trades_df.iterrows():
        pnl = row.get("realized_pnl", 0)
        equity_curve.append(equity_curve[-1] + pnl)
    st.line_chart(equity_curve)

    # --- Win Rate & Summary ---
    st.subheader("Win Rate & Trade Summary")
    wins = trades_df["realized_pnl"] > 0
    win_rate = wins.mean() * 100 if len(trades_df) > 0 else 0
    avg_win = trades_df[wins]["realized_pnl"].mean() if wins.any() else 0
    avg_loss = trades_df[~wins]["realized_pnl"].mean() if (~wins).any() else 0
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Number of Trades", len(trades_df))
    col2.metric("Win Rate (%)", f"{win_rate:.2f}")
    col3.metric("Avg Win ₹", f"{avg_win:.2f}")
    col4.metric("Avg Loss ₹", f"{avg_loss:.2f}")

    # --- Drawdown Calculation ---
    st.subheader("Drawdown")
    curve = pd.Series(equity_curve)
    roll_max = curve.cummax()
    drawdown = curve - roll_max
    max_drawdown = drawdown.min()
    st.metric("Max Drawdown ₹", f"{max_drawdown:.2f}")
    st.area_chart(drawdown)

    # --- Download Results ---
    st.subheader("Download Trades CSV")
    st.download_button("Download", trades_df.to_csv(index=False), file_name=selected_file)

    st.markdown("""
    **Backtest Review Suggestions:**
    - Review losing streaks and large drawdowns for risk tuning
    - Check consistency of wins/losses by symbol/timeframe
    - Use equity curve and win rate to compare strategy performance
    - Export results for deeper analysis in Excel or Python
    """)

else:
    st.info("No backtest results found in logs/backtest/. Run a backtest first.")
