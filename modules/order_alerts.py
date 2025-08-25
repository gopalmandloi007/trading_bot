"""
modules/order_alerts.py

TradeBot Module: Notification/Alert Integration for Order Events

Features:
- Sends notifications for order fills, partial fills, cancellations, and errors
- Integrates with order_tracker and main alerts module
- Supports Streamlit UI, console, email, Telegram (hooks for all)
- Logs all notifications to logs/alerts/

Folder: trading_bot/modules/
"""

from modules.alerts import send_alert

def notify_order_filled(order_id, symbol, qty, avg_price, details=None):
    message = f"Order {order_id} filled: {qty} {symbol} @ ₹{avg_price}"
    send_alert("order_fill", symbol, message, details, notify_streamlit=True)

def notify_order_error(order_id, symbol, error_msg, details=None):
    message = f"Order {order_id} error: {error_msg}"
    send_alert("order_error", symbol, message, details, notify_streamlit=True)

def notify_order_cancelled(order_id, symbol, details=None):
    message = f"Order {order_id} cancelled for {symbol}"
    send_alert("order_cancelled", symbol, message, details, notify_streamlit=True)

# Example usage in order_management or websocket_feed:
# notify_order_filled("ORD567", "TATAMOTORS", 150, 948.2)
# notify_order_error("ORD567", "TATAMOTORS", "Rejected: Insufficient margin")