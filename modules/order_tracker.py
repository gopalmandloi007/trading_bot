"""
modules/order_tracker.py

TradeBot Core Module: Order Execution Tracker

Features:
- Tracks every order placed, modified, cancelled, or executed (filled/partial/rejected)
- Records order details, timestamps, status changes, fills, errors
- Integrates with order_management, websocket_feed (for live status)
- Saves order events to logs/order_tracker/ for audit & debugging
- Used by analytics, risk_manager, dashboards

Folder: trading_bot/modules/
"""

import os
import json
from datetime import datetime

ORDER_LOG_DIR = "logs/order_tracker"
os.makedirs(ORDER_LOG_DIR, exist_ok=True)

def _get_order_log_path():
    date = datetime.now().date().isoformat()
    return os.path.join(ORDER_LOG_DIR, f"{date}.json")

def log_order_event(order_id, event, info):
    """
    Logs an order event with details.
    order_id: str (unique order identifier)
    event: str ("placed", "modified", "cancelled", "filled", "partial_fill", "rejected", etc.)
    info: dict (full order object, status, error, token, symbol, price, quantity, timestamps)
    """
    path = _get_order_log_path()
    if os.path.exists(path):
        with open(path, "r") as f:
            events = json.load(f)
    else:
        events = []
    evt = {
        "timestamp": datetime.now().isoformat(),
        "order_id": order_id,
        "event": event,
        "info": info
    }
    events.append(evt)
    with open(path, "w") as f:
        json.dump(events, f, indent=2)

def get_order_history(order_id=None, date=None):
    """
    Returns all order events for given order_id and/or date.
    If order_id is None, returns all for date.
    If date is None, uses today.
    """
    if date is None:
        date = datetime.now().date().isoformat()
    path = os.path.join(ORDER_LOG_DIR, f"{date}.json")
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        events = json.load(f)
    if order_id:
        events = [e for e in events if e["order_id"] == order_id]
    return events

def latest_order_status(order_id, date=None):
    """
    Returns the latest status/event for a given order_id.
    """
    events = get_order_history(order_id, date)
    if not events:
        return None
    # Return last event
    return events[-1]

# Example usage:
# log_order_event("ORD123", "placed", {"symbol": "TATASTEEL", "price": 132.5, "qty": 100, "type": "LIMIT"})
# log_order_event("ORD123", "filled", {"filled_qty": 100, "avg_price": 132.4, "status": "Complete"})
# status = latest_order_status("ORD123")