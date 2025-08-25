"""
modules/backtest_engine.py

TradeBot Core Module: Strategy Backtesting Engine

Features:
- Runs trading strategies on historical OHLCV data (from data/history)
- Supports daily, minute, or tick timeframe backtesting
- Calculates PnL, win rate, drawdown, equity curve, allocation, etc.
- Saves backtest results to logs/backtest/
- Integrates with strategies, analytics, risk_manager modules
- Modular: plug any strategy from strategies/ folder

Folder: trading_bot/modules/
"""

import os
import pandas as pd
from datetime import datetime
from utils.historical_data import load_history_csv
from modules.analytics import get_max_drawdown, get_win_rate
from modules.risk_manager import can_trade

BACKTEST_LOG_DIR = "logs/backtest"
os.makedirs(BACKTEST_LOG_DIR, exist_ok=True)

def run_backtest(strategy_func, segment, token, timeframe, from_dt, to_dt, initial_capital=1200000, allocation_per_trade=100000):
    """
    Runs backtest for a strategy on historical data.
    strategy_func: function that returns signals (buy/sell/hold) for given row/data
    segment: NSE, BSE, etc.
    token: symbol token from master file
    timeframe: "day", "minute", "tick"
    from_dt, to_dt: datetime objects
    initial_capital: starting capital
    allocation_per_trade: amount to allocate per trade
    Returns: dict with results summary and DataFrame of trades
    """
    df = load_history_csv(segment, token, timeframe, from_dt, to_dt)
    trades = []
    capital = initial_capital
    position = None
    entry_price = 0
    for i, row in df.iterrows():
        signal = strategy_func(row)  # e.g. "buy", "sell", "hold"
        date = row.get("Dateandtime") if "Dateandtime" in row else row.get("UTC")
        price = row["Close"] if "Close" in row else row["LTP"]
        # Simple long-only strategy example
        if signal == "buy" and not position and can_trade():
            position = "long"
            entry_price = price
            allocation = allocation_per_trade
            capital -= allocation
            trades.append({
                "symbol": token,
                "date_entry": date,
                "entry_price": entry_price,
                "allocation": allocation
            })
        elif signal == "sell" and position == "long":
            exit_price = price
            pnl = (exit_price - entry_price) * (allocation / entry_price)
            capital += allocation + pnl
            trades[-1].update({
                "date_exit": date,
                "exit_price": exit_price,
                "realized_pnl": pnl
            })
            position = None
        # Extend for short/TSL/stop-loss as needed

    # Close open position at end
    if position == "long":
        exit_price = df.iloc[-1]["Close"] if "Close" in df.columns else df.iloc[-1]["LTP"]
        pnl = (exit_price - entry_price) * (allocation / entry_price)
        capital += allocation + pnl
        trades[-1].update({
            "date_exit": df.iloc[-1].get("Dateandtime", df.iloc[-1].get("UTC")),
            "exit_price": exit_price,
            "realized_pnl": pnl
        })
        position = None

    trades_df = pd.DataFrame(trades)
    # Calculate metrics
    total_pnl = trades_df["realized_pnl"].sum() if "realized_pnl" in trades_df else 0
    max_dd = get_max_drawdown()
    win_stats = get_win_rate()

    # Save results
    fname = f"{segment}_{token}_{timeframe}_{from_dt.strftime('%d%m%Y')}_{to_dt.strftime('%d%m%Y')}_backtest.csv"
    path = os.path.join(BACKTEST_LOG_DIR, fname)
    trades_df.to_csv(path, index=False)

    summary = {
        "total_pnl": total_pnl,
        "max_drawdown": max_dd,
        "win_rate": win_stats.get("win_rate", 0),
        "avg_win": win_stats.get("avg_win", 0),
        "avg_loss": win_stats.get("avg_loss", 0),
        "num_trades": len(trades_df),
        "equity_end": capital,
        "results_file": path
    }
    return summary, trades_df

# Example strategy function
def simple_sma_strategy(row):
    # Simple buy if close > previous close, sell if close < previous close
    # Replace with any strategy logic
    if "Close" in row:
        if row["Close"] > row["Open"]:
            return "buy"
        elif row["Close"] < row["Open"]:
            return "sell"
    return "hold"

# Example usage:
# from datetime import datetime
# summary, trades_df = run_backtest(simple_sma_strategy, "NSE", "22", "day",
#                                   datetime(2023,6,1), datetime(2023,6,30))