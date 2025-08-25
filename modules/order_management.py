"""
modules/order_management.py

TradeBot Core Module: Order Management

Features:
- Place, modify, cancel orders (Regular, GTT, OCO, TSL, Slice)
- Square-off positions and holdings (partial/full, market/limit)
- Returns detailed status and error handling for each action
- Integrates with portfolio, websocket, and trading journal modules
- DRY functions ready for Streamlit UI, CLI, and automated strategy use

All functions require `api_session_key` for authentication.
"""

import requests

API_BASE = "https://integrate.definedgesecurities.com/dart/v1"

def place_order(api_session_key, order_details):
    """
    Places a regular BUY/SELL order.
    Args:
        order_details: dict with necessary fields (exchange, tradingsymbol, quantity, price, order_type, price_type, product_type, validity, etc.)
    Returns: dict (API response)
    """
    url = f"{API_BASE}/placeorder"
    headers = {"Authorization": api_session_key}
    resp = requests.post(url, json=order_details, headers=headers)
    resp.raise_for_status()
    return resp.json()

def modify_order(api_session_key, mod_details):
    """
    Modifies an existing OPEN or partially filled order.
    Args:
        mod_details: dict with necessary fields (exchange, order_id, tradingsymbol, quantity, price, product_type, order_type, price_type, etc.)
    Returns: dict (API response)
    """
    url = f"{API_BASE}/modify"
    headers = {"Authorization": api_session_key}
    resp = requests.post(url, json=mod_details, headers=headers)
    resp.raise_for_status()
    return resp.json()

def cancel_order(api_session_key, order_id):
    """
    Cancels an OPEN or partially filled order.
    Args:
        order_id: string (from order book)
    Returns: dict (API response)
    """
    url = f"{API_BASE}/cancel/{order_id}"
    headers = {"Authorization": api_session_key}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()

def place_slice_order(api_session_key, slice_details):
    """
    Places a sliced order (bulk execution split into slices).
    Args:
        slice_details: dict (similar to order_details + slices)
    Returns: dict (API response, includes list of order_ids)
    """
    url = f"{API_BASE}/sliceorder"
    headers = {"Authorization": api_session_key}
    resp = requests.post(url, json=slice_details, headers=headers)
    resp.raise_for_status()
    return resp.json()

def place_gtt_order(api_session_key, gtt_details):
    """
    Places a GTT (Good Till Triggered) order.
    Args:
        gtt_details: dict (exchange, tradingsymbol, condition, alert_price, order_type, quantity, price, product_type)
    Returns: dict (API response)
    """
    url = f"{API_BASE}/gttplaceorder"
    headers = {"Authorization": api_session_key}
    resp = requests.post(url, json=gtt_details, headers=headers)
    resp.raise_for_status()
    return resp.json()

def modify_gtt_order(api_session_key, gtt_mod_details):
    """
    Modifies an existing GTT order.
    Args:
        gtt_mod_details: dict (exchange, alert_id, tradingsymbol, etc.)
    Returns: dict (API response)
    """
    url = f"{API_BASE}/gttmodify"
    headers = {"Authorization": api_session_key}
    resp = requests.post(url, json=gtt_mod_details, headers=headers)
    resp.raise_for_status()
    return resp.json()

def cancel_gtt_order(api_session_key, alert_id):
    """
    Cancels an OPEN GTT order.
    Args:
        alert_id: string (GTT alert ID)
    Returns: dict (API response)
    """
    url = f"{API_BASE}/gttcancel/{alert_id}"
    headers = {"Authorization": api_session_key}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()

def place_oco_order(api_session_key, oco_details):
    """
    Places an OCO (One Cancels Other) order.
    Args:
        oco_details: dict (remarks, tradingsymbol, exchange, order_type, target_quantity, stoploss_quantity, target_price, stoploss_price, product_type)
    Returns: dict (API response)
    """
    url = f"{API_BASE}/ocoplaceorder"
    headers = {"Authorization": api_session_key}
    resp = requests.post(url, json=oco_details, headers=headers)
    resp.raise_for_status()
    return resp.json()

def modify_oco_order(api_session_key, oco_mod_details):
    """
    Modifies an existing OCO order.
    Args:
        oco_mod_details: dict (remarks, tradingsymbol, exchange, order_type, target_quantity, stoploss_quantity, target_price, stoploss_price, alert_id, product_type)
    Returns: dict (API response)
    """
    url = f"{API_BASE}/ocomodify"
    headers = {"Authorization": api_session_key}
    resp = requests.post(url, json=oco_mod_details, headers=headers)
    resp.raise_for_status()
    return resp.json()

def cancel_oco_order(api_session_key, alert_id):
    """
    Cancels an OPEN OCO order.
    Args:
        alert_id: string (OCO alert ID)
    Returns: dict (API response)
    """
    url = f"{API_BASE}/ococancel/{alert_id}"
    headers = {"Authorization": api_session_key}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()

def square_off_position(api_session_key, position, price_type="MARKET", quantity=None):
    """
    Square-off a position (from positions or holdings).
    Args:
        position: dict (must include exchange, tradingsymbol, net_quantity, product_type, etc.)
        price_type: "MARKET" or "LIMIT"
        quantity: if None, uses full position qty
    Returns: dict (API response)
    """
    order_details = {
        "exchange": position["exchange"],
        "tradingsymbol": position["tradingsymbol"],
        "order_type": "SELL" if int(position["net_quantity"]) > 0 else "BUY",  # Opposite side
        "quantity": abs(int(quantity or position["net_quantity"])),
        "product_type": position["product_type"],
        "price_type": price_type,
        "price": 0 if price_type == "MARKET" else position.get("lastPrice", 0),
        "validity": "DAY"
    }
    return place_order(api_session_key, order_details)

# Example usage:
# resp = place_order(api_session_key, {...})
# resp = modify_order(api_session_key, {...})
# resp = square_off_position(api_session_key, position_dict)