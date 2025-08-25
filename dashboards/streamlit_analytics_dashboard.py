
streamlit_analytics_dashboard.py

TradeBot Streamlit App Analytics & Reporting Dashboard

Features
- Visualizes equity curve, win rate, drawdown, sharpe ratio, allocation impact, stock performance
- Interactive summary tables and plots
- Reads from modules.analytics and modules.trading_journal
- For daily, weekly, monthly review and optimization

Usage
- Run as Streamlit app with all backend modules and logstrade_journal data in place


import streamlit as st
import pandas as pd
from modules.analytics import (
    get_equity_curve, get_win_rate, get_max_drawdown,
    get_sharpe_ratio, allocation_impact, stock_performance
)

st.set_page_config(page_title=TradeBot Analytics, layout=wide)
st.title(TradeBot Analytics Dashboard)

# --- Equity Curve ---
st.subheader(Portfolio Equity Curve (Daily))
eq_curve = get_equity_curve()
st.line_chart(eq_curve.set_index(Date)[Equity])

# --- Win Rate & Stats ---
st.subheader(Win Rate and Trade Stats)
win_stats = get_win_rate()
col1, col2, col3 = st.columns(3)
col1.metric(Win Rate (%), f{win_stats['win_rate'].2f})
col2.metric(Avg Win P&L, f{win_stats['avg_win'].2f})
col3.metric(Avg Loss P&L, f{win_stats['avg_loss'].2f})

# --- Drawdown & Sharpe ---
st.subheader(Risk Metrics)
col4, col5 = st.columns(2)
col4.metric(Max Drawdown (₹), f{get_max_drawdown().2f})
col5.metric(Sharpe Ratio, f{get_sharpe_ratio().2f})

# --- Allocation Impact ---
st.subheader(Capital Allocation Impact (by Stock))
alloc_df = allocation_impact()
st.dataframe(alloc_df, use_container_width=True)
st.bar_chart(alloc_df[P&L])

# --- Stock Performance Table ---
st.subheader(Individual Stock Performance (closed trades))
perf_df = stock_performance()
st.dataframe(perf_df, use_container_width=True)

# --- Downloadable Reports ---
st.subheader(Download Reports)
csv_eq = eq_curve.to_csv(index=False)
csv_perf = perf_df.to_csv(index=False)
st.download_button(Download Equity Curve CSV, csv_eq, equity_curve.csv)
st.download_button(Download Stock Performance CSV, csv_perf, stock_performance.csv)

# --- Strategy Optimization Feedback ---
st.markdown(
Strategy Optimization Suggestions
- Review stocks with frequent stop-loss hits (see 'Lowest Low' and P&L)
- Consider re-allocating capital to strategiesstocks with highest win rate or positive P&L impact
- Analyze trades with high SMA distance at exit for timing improvement
- Use equity curve and drawdown to adjust risk management parameters
)