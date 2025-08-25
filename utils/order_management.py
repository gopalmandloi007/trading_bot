# utils/order_management.py
import requests
import json
import os
from datetime import datetime
import time

BASE_URL = "https://integrate.definedgesecurities.com/dart/v1"
LOG_PATH = "logs/general_log/activity.log"

def log_action(action: str):
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    with open(LOG_PATH, "a") as f:
        f.write(f"{datetime.now()} | {action}\n")

# --------------------------
# HELPER: REQUEST WITH RETRY
# --------------------------
def send_request(method, url, headers=None, json_data=None, retry=True):
    try:
        if method.lower() == "post":
            resp = requests.post(url, headers=headers, json=json_data, timeout=10)
        else:
            resp = requests.get(url, headers=headers, timeout=10)
        result = resp.json()
        return result
    except Exception as e:
        log_action(f"Request failed: {method.upper()} {url} | Error: {str(e)}")
        if retry:
            log_action("Retrying in 2 seconds...")
            time.sleep(2)
            return send_request(method, url, headers, json_data, retry=False)
        return {"status": "FAILED", "message": str(e)}

# --------------------------
# PLACE ORDER
# --------------------------
def place_order(api_session_key, tradingsymbol, order_type, price_type="MARKET",
                product_type="CNC", exchange="NSE", quantity=1, price=0.0,
                validity="DAY"):
    url = f"{BASE_URL}/placeorder"
    headers = {"api_session_key": api_session_key}
    data = {
        "tradingsymbol": tradingsymbol,
        "order_type": order_type,
        "price_type": price_type,
        "product_type": product_type,
        "exchange": exchange,
        "quantity": str(quantity),
        "price": str(price),
        "validity": validity
    }
    result = send_request("post", url, headers, data)
    log_action(f"Place order: {data} | Response: {result}")
    return result

# --------------------------
# SLICE ORDER
# --------------------------
def slice_order(api_session_key, tradingsymbol, quantity, price,
                slices=2, order_type="BUY", price_type="LIMIT",
                product_type="NORMAL", exchange="NFO", validity="DAY"):
    url = f"{BASE_URL}/sliceorder"
    headers = {"api_session_key": api_session_key}
    data = {
        "tradingsymbol": tradingsymbol,
        "quantity": str(quantity),
        "price": str(price),
        "slices": str(slices),
        "order_type": order_type,
        "price_type": price_type,
        "product_type": product_type,
        "exchange": exchange,
        "validity": validity
    }
    result = send_request("post", url, headers, data)
    log_action(f"Slice order: {data} | Response: {result}")
    return result

# --------------------------
# OCO / SL-LIMIT
# --------------------------
def place_oco(api_session_key, tradingsymbol, target_price, stoploss_price,
              quantity, order_type="SELL", exchange="NFO", remarks="admin"):
    url = f"{BASE_URL}/ocoplaceorder"
    headers = {"api_session_key": api_session_key}
    data = {
        "tradingsymbol": tradingsymbol,
        "order_type": order_type,
        "target_price": str(target_price),
        "stoploss_price": str(stoploss_price),
        "target_quantity": str(quantity),
        "stoploss_quantity": str(quantity),
        "exchange": exchange,
        "remarks": remarks
    }
    result = send_request("post", url, headers, data)
    log_action(f"OCO order: {data} | Response: {result}")
    return result

# --------------------------
# CANCEL ORDER
# --------------------------
def cancel_order(api_session_key, order_id):
    url = f"{BASE_URL}/cancel/{order_id}"
    headers = {"api_session_key": api_session_key}
    result = send_request("post", url, headers)
    log_action(f"Cancel order {order_id} | Response: {result}")
    return result

# --------------------------
# GTT ORDERS
# --------------------------
def gtt_place_order(api_session_key, tradingsymbol, condition, alert_price,
                    quantity, order_type="BUY", exchange="NSE"):
    url = f"{BASE_URL}/gttplaceorder"
    headers = {"api_session_key": api_session_key}
    data = {
        "tradingsymbol": tradingsymbol,
        "condition": condition,
        "alert_price": str(alert_price),
        "quantity": str(quantity),
        "order_type": order_type,
        "exchange": exchange
    }
    result = send_request("post", url, headers, data)
    log_action(f"GTT order: {data} | Response: {result}")
    return result

def get_gtt_orders(api_session_key):
    url = f"{BASE_URL}/gttorders"
    headers = {"api_session_key": api_session_key}
    result = send_request("get", url, headers)
    log_action("Fetched GTT orders")
    return result.get("pendingGTTOrderBook", [])

# --------------------------
# ORDERS & TRADES
# --------------------------
def get_orders(api_session_key):
    url = f"{BASE_URL}/orders"
    headers = {"api_session_key": api_session_key}
    result = send_request("get", url, headers)
    return result.get("orders", [])

def get_trades(api_session_key):
    url = f"{BASE_URL}/trades"
    headers = {"api_session_key": api_session_key}
    result = send_request("get", url, headers)
    return result.get("trades", [])
