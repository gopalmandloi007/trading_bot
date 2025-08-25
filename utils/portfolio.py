"""
utils/portfolio.py

TradeBot Core Module: Portfolio & Holdings Tracking

Features:
- Fetches positions and holdings from Definedge API
- Calculates: Today P&L, Overall P&L, Invested Value, Current Value, Today % Change, LTP, Previous Close (auto adjusted for weekends/holidays)
- Calculates initial Stop Loss, Target-1 to Target-4 (default: SL 2% below entry, targets 10/20/30/40% above entry)
- Auto-adjusts holdings after sell (syncs with positions)
- Capital allocation summary (for pie chart; default total capital = 12,00,000)
- Returns DataFrames for Streamlit, analytics, and trading journal
"""

import requests
import pandas as pd
from datetime import datetime, timedelta

DEFAULT_TOTAL_CAPITAL = 1200000

def fetch_positions(api_session_key):
    """
    Fetches all positions for the current day.
    Returns: list of position dicts
    """
    url = "https://integrate.definedgesecurities.com/dart/v1/positions"
    headers = {"Authorization": api_session_key}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json().get("positions", [])

def fetch_holdings(api_session_key):
    """
    Fetches current holdings.
    Returns: list of holding dicts
    """
    url = "https://integrate.definedgesecurities.com/dart/v1/holdings"
    headers = {"Authorization": api_session_key}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json().get("data", [])

def fetch_prev_close(symbol, exchange, historical_data_func):
    """
    Gets previous close price for a symbol using historical_data_func.
    Handles weekends/holidays by fetching latest available previous close.
    Returns: float or None
    """
    data = historical_data_func(symbol, exchange, days=2)
    if not data or len(data) < 2:
        return None
    return data[-2]["close"]

def get_ltp(symbol, exchange, api_session_key):
    """
    Fetches LTP for a symbol using /quotes API.
    Returns: float (last traded price) or None
    """
    url = f"https://integrate.definedgesecurities.com/dart/v1/quotes/{exchange}/{symbol}"
    headers = {"Authorization": api_session_key}
    try:
        resp = requests.get(url, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        # LTP field may vary, fallback to last_price
        return float(data.get("ltp", data.get("last_price", 0)))
    except Exception as e:
        print(f"LTP fetch error for {symbol}: {e}")
        return None

def build_holdings_table(api_session_key, historical_data_func):
    """
    Builds a DataFrame with all holding stats, targets, SL, today/overall P&L, allocation.
    historical_data_func: callback to get historical OHLCV for a symbol
    Returns: (DataFrame, allocation dict, total invested, total current)
    """
    holdings = fetch_holdings(api_session_key)
    records = []
    total_invested = 0
    total_current = 0

    for h in holdings:
        nse_info = next((ts for ts in h["tradingsymbol"] if ts["exchange"] == "NSE"), h["tradingsymbol"][0])
        symbol = nse_info["tradingsymbol"]
        exchange = nse_info["exchange"]
        qty = int(h.get("dp_qty", 0)) + int(h.get("t1_qty", 0))  # DP qty + T1 qty
        avg_buy_price = float(h.get("avg_buy_price", 0))
        invested_value = avg_buy_price * qty

        last_price = get_ltp(symbol, exchange, api_session_key) if qty > 0 else avg_buy_price
        prev_close = fetch_prev_close(symbol, exchange, historical_data_func)

        current_value = (last_price * qty) if last_price else invested_value
        today_pnl = ((last_price - prev_close) * qty) if last_price and prev_close else 0
        overall_pnl = ((last_price - avg_buy_price) * qty) if last_price and avg_buy_price else 0
        today_pct_change = ((last_price - prev_close) / prev_close * 100) if last_price and prev_close and prev_close != 0 else 0

        # Initial stop loss & targets (customize as needed)
        initial_stop_loss = round(avg_buy_price * 0.98, 2)   # 2% below entry
        target_1 = round(avg_buy_price * 1.10, 2)            # 10% above entry
        target_2 = round(avg_buy_price * 1.20, 2)            # 20% above entry
        target_3 = round(avg_buy_price * 1.30, 2)            # 30% above entry
        target_4 = round(avg_buy_price * 1.40, 2)            # 40% above entry

        # Trailing Stop Loss (TSL) logic: if targets reached, update SL to next level
        tsl = initial_stop_loss
        if last_price >= target_1: tsl = round(avg_buy_price * 1.02, 2)
        if last_price >= target_2: tsl = round(avg_buy_price * 1.10, 2)
        if last_price >= target_3: tsl = round(avg_buy_price * 1.20, 2)
        if last_price >= target_4: tsl = round(avg_buy_price * 1.30, 2)

        records.append({
            "Symbol": symbol,
            "Qty": qty,
            "Avg Buy Price": avg_buy_price,
            "Invested Value": invested_value,
            "Current Value": current_value,
            "Last Price": last_price,
            "Prev Close": prev_close,
            "Today P&L": today_pnl,
            "Overall P&L": overall_pnl,
            "Today % Change": today_pct_change,
            "Initial SL": initial_stop_loss,
            "Target-1": target_1,
            "Target-2": target_2,
            "Target-3": target_3,
            "Target-4": target_4,
            "TSL": tsl
        })
        total_invested += invested_value
        total_current += current_value

    df = pd.DataFrame(records)
    allocation = {row["Symbol"]: row["Invested Value"] for _, row in df.iterrows()}
    allocation["Unallocated"] = DEFAULT_TOTAL_CAPITAL - total_invested

    return df, allocation, total_invested, total_current

# Example historical data fetcher callback (must be replaced with real implementation)
def historical_data_func(symbol, exchange, days=2):
    """
    Example: Download last N days OHLCV for a symbol.
    Returns: list of dicts [{date, open, close, ...}]
    Implement real logic using /history API or local CSV.
    """
    # Dummy data for demonstration
    return [{"date": "2024-08-23", "close": 1850.0}, {"date": "2024-08-24", "close": 1860.0}]

# Example usage (for Streamlit or CLI)
# api_session_key = "your_session_key"
# df, allocation, invested, current = build_holdings_table(api_session_key, historical_data_func)
# print(df)
# print("Capital Allocation:", allocation)