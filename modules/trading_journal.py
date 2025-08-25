"""
modules/trading_journal.py

TradeBot Core Module: Trading Journal

Features:
- Auto-logs every executed trade, strategy signal, TSL/exit event
- Stores: stock name, segment, entry/exit dates/times, qty, entry/exit prices, SL/TSL/targets, realized/unrealized P&L, allocation
- Records highest high/lowest low after entry, SMA distance at exit, chart snapshot file path, and more for strategy optimization
- Differentiates between open trades and closed trades
- Data is saved per day in JSON for easy reporting and analysis
- DRY structure: called by order, strategy, websocket, and analytics modules

Log directory example: logs/trade_journal/YYYY-MM-DD.json
"""

import os
import json
from datetime import datetime

JOURNAL_DIR = "logs/trade_journal"

def _get_journal_path(date=None):
    """
    Returns the file path for today's or given date's journal.
    """
    if date is None:
        date = datetime.now().date().isoformat()
    os.makedirs(JOURNAL_DIR, exist_ok=True)
    return os.path.join(JOURNAL_DIR, f"{date}.json")

def log_trade(trade_data, status="open"):
    """
    Logs a trade (open or closed) to the trading journal.
    trade_data: dict with keys: symbol, segment, qty, entry_price, entry_time, exit_price, exit_time, sl, tsl, targets, realized_pnl, unrealized_pnl, allocation, highest_high, lowest_low, sma_at_exit, chart_path, strategy, etc.
    status: "open" or "closed"
    """
    path = _get_journal_path()
    journal = {"open": [], "closed": []}
    if os.path.exists(path):
        with open(path, "r") as f:
            journal = json.load(f)
    journal.setdefault("open", [])
    journal.setdefault("closed", [])
    journal[status].append(trade_data)
    with open(path, "w") as f:
        json.dump(journal, f, indent=2)

def move_trade_to_closed(symbol, entry_time=None):
    """
    Moves a trade from open to closed in the journal by symbol and entry_time (optional).
    Sets exit_time as now.
    """
    path = _get_journal_path()
    if not os.path.exists(path):
        return False
    with open(path, "r") as f:
        journal = json.load(f)
    open_trades = journal.get("open", [])
    closed_trades = journal.get("closed", [])
    found = None
    for t in open_trades:
        if t["symbol"] == symbol and (entry_time is None or t["entry_time"] == entry_time):
            found = t
            break
    if found:
        open_trades.remove(found)
        found["exit_time"] = datetime.now().isoformat()
        closed_trades.append(found)
        journal["open"] = open_trades
        journal["closed"] = closed_trades
        with open(path, "w") as f:
            json.dump(journal, f, indent=2)
        return True
    return False

def get_trades(status="all", date=None):
    """
    Returns trades (open, closed, or all) for the given date.
    """
    path = _get_journal_path(date)
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        journal = json.load(f)
    if status == "all":
        return journal.get("open", []) + journal.get("closed", [])
    return journal.get(status, [])

# Example usage:
# log_trade({...}, status="open")
# move_trade_to_closed("TATASTEEL")
# trades_today = get_trades("closed")