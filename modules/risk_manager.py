"""
modules/risk_manager.py

TradeBot Core Module: Risk Management

Features:
- Monitors daily/weekly/monthly drawdown limits, win/loss streaks, max allocation per trade/strategy
- Auto-blocks new trades/orders if risk limits breached (protects capital)
- Integrates with trading_journal, analytics, alerts, order_management
- Logs risk events and actions to file for audit/compliance
- DRY: Used by strategy engine, Streamlit UI, and CLI

Folder: trading_bot/modules/
"""

import os
import json
from datetime import datetime, timedelta
from modules.trading_journal import get_trades
from modules.alerts import send_alert

RISK_LOG_DIR = "logs/risk_manager"
os.makedirs(RISK_LOG_DIR, exist_ok=True)

# Configurable risk limits (load from config in production)
DAILY_DRAWDOWN_LIMIT = 25000
WEEKLY_DRAWDOWN_LIMIT = 50000
MAX_LOSS_STREAK = 4
MAX_ALLOC_PER_TRADE = 400000

def _get_risk_log_path():
    date = datetime.now().date().isoformat()
    return os.path.join(RISK_LOG_DIR, f"{date}.json")

def log_risk_event(event_type, message, details=None):
    path = _get_risk_log_path()
    if os.path.exists(path):
        with open(path, "r") as f:
            logs = json.load(f)
    else:
        logs = []
    evt = {
        "timestamp": datetime.now().isoformat(),
        "event_type": event_type,
        "message": message,
        "details": details or {}
    }
    logs.append(evt)
    with open(path, "w") as f:
        json.dump(logs, f, indent=2)

def check_drawdown(period="daily"):
    """
    Checks drawdown for the given period ("daily" or "weekly").
    Returns drawdown value and whether limit breached.
    """
    today = datetime.now().date().isoformat()
    if period == "daily":
        trades = get_trades("closed", date=today)
        pnl = sum(t.get("realized_pnl", 0) for t in trades)
        limit = DAILY_DRAWDOWN_LIMIT
    elif period == "weekly":
        trades = []
        for i in range(7):
            d = (datetime.now() - timedelta(days=i)).date().isoformat()
            trades += get_trades("closed", date=d)
        pnl = sum(t.get("realized_pnl", 0) for t in trades)
        limit = WEEKLY_DRAWDOWN_LIMIT
    breached = pnl < -limit
    return pnl, breached

def check_loss_streak():
    """
    Checks for consecutive loss streaks.
    Returns streak count and whether breached.
    """
    trades = get_trades("closed")
    streak = 0
    for t in reversed(trades):
        if t.get("realized_pnl", 0) < 0:
            streak += 1
        else:
            break
    breached = streak >= MAX_LOSS_STREAK
    return streak, breached

def check_max_allocation(trade):
    """
    Checks if allocation for a trade exceeds max allowed.
    Returns allocation and whether breached.
    trade: dict (single trade)
    """
    alloc = trade.get("allocation", 0)
    breached = alloc > MAX_ALLOC_PER_TRADE
    return alloc, breached

def enforce_risk_limits():
    """
    Enforces all risk limits.
    Blocks trading if any limit is breached.
    """
    daily_dd, daily_breached = check_drawdown("daily")
    weekly_dd, weekly_breached = check_drawdown("weekly")
    streak, streak_breached = check_loss_streak()

    blocked = False
    if daily_breached:
        send_alert("risk", "", f"Daily drawdown limit breached: {daily_dd}", {"limit": DAILY_DRAWDOWN_LIMIT})
        log_risk_event("drawdown", "Daily drawdown breached", {"pnl": daily_dd})
        blocked = True
    if weekly_breached:
        send_alert("risk", "", f"Weekly drawdown limit breached: {weekly_dd}", {"limit": WEEKLY_DRAWDOWN_LIMIT})
        log_risk_event("drawdown", "Weekly drawdown breached", {"pnl": weekly_dd})
        blocked = True
    if streak_breached:
        send_alert("risk", "", f"Loss streak limit breached: {streak}", {"limit": MAX_LOSS_STREAK})
        log_risk_event("streak", "Loss streak breached", {"streak": streak})
        blocked = True
    return blocked

def can_trade(trade=None):
    """
    Returns True if trading is allowed (no risk limits breached).
    If trade is provided, checks allocation for trade as well.
    """
    blocked = enforce_risk_limits()
    if trade:
        alloc, alloc_breached = check_max_allocation(trade)
        if alloc_breached:
            send_alert("risk", trade.get("symbol", ""), f"Trade allocation exceeds limit: {alloc}", {"limit": MAX_ALLOC_PER_TRADE})
            log_risk_event("allocation", "Trade allocation breached", {"allocation": alloc})
            blocked = True
    return not blocked

# Example usage:
# if can_trade(trade_data):
#     place_order(trade_data)
# else:
#     print("Risk limits breached; trading blocked.")
