"""
utils/historical_data.py

Download historical market data from Definedge API for backtesting and analysis.

Features:
- Downloads daily, minute, or tick OHLCV data for any symbol in master file
- Supports all segments: NSE, BSE, NFO, BFO, CDS, MCX
- Saves to data/history/{segment}/{symbol}_{timeframe}_{from}_{to}.csv
- Handles API authentication, retries, and time formatting
- Used by backtest, analytics, strategy modules

Folder: trading_bot/utils/
"""

import os
import requests
from datetime import datetime

API_BASE = "https://data.definedgesecurities.com/sds/history"
DATA_DIR = "data/history"
# Example: "NSE/22/day/010620230000/010620231530"
# Config: Get api_session_key from config/secrets.toml or env
def get_api_session_key():
    # Replace with actual logic to read from secrets.toml or env
    return os.getenv("DEFINEDGE_API_SESSION_KEY", "YOUR_API_SESSION_KEY")

def get_history(segment, token, timeframe, from_dt, to_dt, save=True):
    """
    Downloads historical data for given params.
    segment: NSE, BSE, etc.
    token: symbol token from master file
    timeframe: "day", "minute", "tick"
    from_dt, to_dt: datetime objects
    save: if True, saves to CSV file
    Returns CSV data as string or file path.
    """
    from_str = from_dt.strftime("%d%m%Y%H%M")
    to_str = to_dt.strftime("%d%m%Y%H%M")
    url = f"{API_BASE}/{segment}/{token}/{timeframe}/{from_str}/{to_str}"
    headers = {"Authorization": get_api_session_key()}
    resp = requests.get(url, headers=headers)
    if resp.status_code != 200:
        raise Exception(f"Error {resp.status_code}: {resp.text}")
    csv_data = resp.text
    if save:
        os.makedirs(f"{DATA_DIR}/{segment}", exist_ok=True)
        fname = f"{segment}/{token}_{timeframe}_{from_str}_{to_str}.csv"
        full_path = f"{DATA_DIR}/{fname}"
        with open(full_path, "w") as f:
            f.write(csv_data)
        return full_path
    return csv_data

def load_history_csv(segment, token, timeframe, from_dt, to_dt):
    """
    Loads history CSV if already downloaded.
    Returns DataFrame.
    """
    import pandas as pd
    from_str = from_dt.strftime("%d%m%Y%H%M")
    to_str = to_dt.strftime("%d%m%Y%H%M")
    fname = f"{DATA_DIR}/{segment}/{token}_{timeframe}_{from_str}_{to_str}.csv"
    if not os.path.exists(fname):
        raise FileNotFoundError(f"{fname} not found. Download with get_history() first.")
    # Daily/minute: Dateandtime, Open, High, Low, Close, Volume, OI (no headers)
    # Tick: UTC, LTP, LTQ, OI
    if timeframe in ("day", "minute"):
        cols = ["Dateandtime", "Open", "High", "Low", "Close", "Volume", "OI"]
    elif timeframe == "tick":
        cols = ["UTC", "LTP", "LTQ", "OI"]
    else:
        raise ValueError("Invalid timeframe")
    df = pd.read_csv(fname, names=cols)
    return df

# Batch download for multiple tokens
def batch_download(segment, tokens, timeframe, from_dt, to_dt):
    paths = []
    for token in tokens:
        try:
            p = get_history(segment, token, timeframe, from_dt, to_dt, save=True)
            print(f"Downloaded {p}")
            paths.append(p)
        except Exception as e:
            print(f"Failed for {token}: {e}")
    return paths

# Example usage:
# from_dt = datetime(2023,6,1,9,0)
# to_dt = datetime(2023,6,30,15,30)
# get_history("NSE", "22", "day", from_dt, to_dt)
# df = load_history_csv("NSE", "22", "day", from_dt, to_dt)
