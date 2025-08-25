"""
modules/analytics.py

TradeBot Core Module: Analytics & Reporting

Features:
- Calculates portfolio equity curve (daily capital value)
- Computes win rate, average P&L per trade, max drawdown, sharpe ratio, and risk metrics
- Analyzes capital allocation impact (per trade, per stock, per strategy)
- Tracks individual stock performance: highest high, lowest low, SMA distance at exit
- Generates summary tables and plots for Streamlit or reporting
- Reads from trading journal and portfolio modules

This module helps optimize money management, strategy selection, and performance review.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from modules.trading_journal import get_trades

def get_equity_curve(date_range=None):
    """
    Returns DataFrame for daily equity curve using closed trades.
    date_range: tuple (start_date, end_date) as strings "YYYY-MM-DD"
    """
    # For demo, assume get_trades() returns all closed trades for each day
    # In real usage, iterate over all journal files in logs/trade_journal/
    # Simulate by reading last N days
    dates = []
    eq = []
    closed_pnls = []
    for i in range(30):  # Last 30 days
        d = (datetime.now() - timedelta(days=29-i)).date().isoformat()
        closed = get_trades("closed", date=d)
        pnl = sum(t.get("realized_pnl", 0) for t in closed)
        dates.append(d)
        closed_pnls.append(pnl)
    eq = np.cumsum(closed_pnls) + 1200000  # Start capital
    df = pd.DataFrame({"Date": dates, "Equity": eq})
    return df

def get_win_rate():
    """
    Returns win rate (percentage of profitable trades), avg win, avg loss.
    """
    closed_trades = get_trades("closed")
    wins = [t for t in closed_trades if t.get("realized_pnl", 0) > 0]
    losses = [t for t in closed_trades if t.get("realized_pnl", 0) <= 0]
    win_rate = len(wins) / len(closed_trades) * 100 if closed_trades else 0
    avg_win = np.mean([t.get("realized_pnl", 0) for t in wins]) if wins else 0
    avg_loss = np.mean([t.get("realized_pnl", 0) for t in losses]) if losses else 0
    return {"win_rate": win_rate, "avg_win": avg_win, "avg_loss": avg_loss}

def get_max_drawdown():
    """
    Computes maximum drawdown from equity curve.
    """
    df = get_equity_curve()
    eq = df["Equity"].values
    peak = eq[0]
    max_dd = 0
    for val in eq:
        if val > peak: peak = val
        dd = (peak - val)
        if dd > max_dd: max_dd = dd
    return max_dd

def get_sharpe_ratio():
    """
    Computes sharpe ratio using daily closed PnL.
    """
    df = get_equity_curve()
    returns = df["Equity"].pct_change().dropna()
    if len(returns) == 0:
        return 0
    sharpe = np.mean(returns) / np.std(returns) * np.sqrt(252)
    return sharpe

def allocation_impact():
    """
    Analyzes capital allocation impact per stock, strategy, etc.
    Returns DataFrame.
    """
    trades = get_trades("closed")
    data = []
    for t in trades:
        data.append({
            "Symbol": t["symbol"],
            "Strategy": t.get("strategy", ""),
            "Invested": t.get("allocation", 0),
            "P&L": t.get("realized_pnl", 0)
        })
    df = pd.DataFrame(data)
    impact = df.groupby("Symbol")[["Invested", "P&L"]].sum().sort_values("P&L", ascending=False)
    return impact

def stock_performance():
    """
    Returns summary per stock: highest high, lowest low after entry, SMA distance at exit
    """
    trades = get_trades("closed")
    data = []
    for t in trades:
        data.append({
            "Symbol": t["symbol"],
            "Highest High": t.get("highest_high", 0),
            "Lowest Low": t.get("lowest_low", 0),
            "SMA at Exit": t.get("sma_at_exit", 0),
            "Exit Price": t.get("exit_price", 0),
            "Entry Price": t.get("entry_price", 0),
            "P&L": t.get("realized_pnl", 0)
        })
    df = pd.DataFrame(data)
    return df

# Example usage:
# eq_curve = get_equity_curve()
# win_stats = get_win_rate()
# max_dd = get_max_drawdown()
# sharpe = get_sharpe_ratio()
# alloc_df = allocation_impact()
# perf_df = stock_performance()