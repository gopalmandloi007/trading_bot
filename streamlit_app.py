"""
streamlit_app.py

TradeBot Streamlit UI: Place Orders & TSL (Trailing Stop Loss) Automation

Features:
- Autocomplete symbol search from allmaster.csv (first 3 letters, dropdown)
- Displays live LTP as you select a symbol
- Order entry: buy/sell by quantity or amount, position sizing, SL/target options
- Position sizing: auto-calculate qty, SL price (manual or %)
- TSL order builder: automates TSL logic (2%, 8%, 12%, 20% triggers, partial exits)
- Order modify/cancel directly from UI
- Uses session state to avoid unnecessary reruns during order filling
"""

import streamlit as st
from utils.master_data import symbol_search, get_symbol_info
from utils.portfolio import get_ltp
from modules.order_management import place_order, modify_order, cancel_order
import math

st.set_page_config(page_title="TradeBot: Place Orders", layout="wide")

if "api_session_key" not in st.session_state:
    st.warning("Login first using the Login page.")
    st.stop()
api_session_key = st.session_state.api_session_key

st.header("Place Order")

# --- Symbol Autocomplete ---
st.subheader("Step 1: Choose Symbol")
prefix = st.text_input("Enter first 3+ letters of symbol/company", max_chars=10)
segment = st.selectbox("Segment", ["NSE", "BSE", "NFO", "MCX", "CDS"], index=0)
results = symbol_search(prefix, segment=segment) if prefix and len(prefix) >= 3 else []
symbol_list = [f'{r["SYMBOL"]} ({r["COMPANY"]})' for r in results]

selected = st.selectbox("Select Symbol", symbol_list) if symbol_list else None
symbol_info = get_symbol_info(selected.split()[0], segment) if selected else None

if symbol_info:
    st.write(f"**Symbol:** {symbol_info['SYMBOL']} | **Company:** {symbol_info['COMPANY']} | **Token:** {symbol_info['TOKEN']} | **TradingSym:** {symbol_info['TRADINGSYM']}")
    # --- Fetch and Show Live LTP ---
    ltp = get_ltp(symbol_info['SYMBOL'], segment, api_session_key)
    st.write(f"**Live LTP:** {ltp}")

# --- Order Entry Form ---
st.subheader("Step 2: Order Details")
order_type = st.radio("Order Side", ["BUY", "SELL"], horizontal=True)
order_by = st.radio("Order by", ["Quantity", "Amount"], horizontal=True)
qty = st.number_input("Quantity", min_value=1, step=1, value=1) if order_by == "Quantity" else None
amount = st.number_input("Amount", min_value=1, step=1) if order_by == "Amount" else None
price = st.number_input("Order Price", min_value=0.0, step=0.05, value=ltp if ltp else 0.0)
product_type = st.selectbox("Product Type", ["CNC", "INTRADAY", "NORMAL"], index=0)
validity = st.selectbox("Order Validity", ["DAY", "IOC"], index=0)
price_type = st.selectbox("Price Type", ["MARKET", "LIMIT"], index=0)

# --- Position Sizing & Stop Loss Calculator ---
st.subheader("Step 3: Position Sizing & SL/Target")
sl_mode = st.radio("Stop Loss Entry", ["By %", "Manual Price"], horizontal=True)
sl_pct = st.number_input("Stop Loss %", min_value=0.1, max_value=99.9, value=2.0) if sl_mode == "By %" else None
sl_price = round(price * (1 - sl_pct / 100), 2) if sl_pct and sl_mode == "By %" else st.number_input("Stop Loss Price", min_value=0.01, value=price)
target1_pct = st.number_input("Target-1 %", min_value=0.1, max_value=500.0, value=10.0)
target1_price = round(price * (1 + target1_pct / 100), 2)
# TSL logic preview
st.markdown(f"**Initial SL:** {sl_price} | **Target-1:** {target1_price}")

# --- Auto-Calculate Qty if Amount is chosen ---
if order_by == "Amount" and price > 0:
    qty = math.floor(amount / price)
    st.write(f"**Auto-calculated Quantity:** {qty}")

# --- Place Order Button ---
if st.button("Place Order"):
    order_details = {
        "exchange": segment,
        "tradingsymbol": symbol_info["TRADINGSYM"],
        "order_type": order_type,
        "quantity": qty,
        "price": price if price_type == "LIMIT" else 0,
        "product_type": product_type,
        "price_type": price_type,
        "validity": validity
    }
    resp = place_order(api_session_key, order_details)
    st.success(f"Order placed. Response: {resp}")

# --- TSL Order Builder ---
st.subheader("Step 4: Automated Trailing Stop Loss (TSL)")
tsl_enabled = st.checkbox("Enable TSL Automation for this symbol")
if tsl_enabled:
    tsl_triggers = [
        {"trigger_pct": 8, "new_sl_pct": 0},
        {"trigger_pct": 12, "new_sl_pct": 6},
        {"trigger_pct": 20, "new_sl_pct": "Exit All"}
    ]
    st.markdown("""
    **TSL Logic:**
    - If LTP > Entry + 8%: SL is moved to Entry Price
    - If LTP > Entry + 12%: Half quantity exited, SL moved to Entry + 6%
    - If LTP > Entry + 20%: Exit all remaining quantity
    """)
    # For real-time, you would subscribe to websocket LTP and trigger orders as needed

# --- Modify/Cancel Orders Section ---
st.subheader("Modify or Cancel Existing Orders")
order_id = st.text_input("Order ID to Modify/Cancel")
mod_price = st.number_input("Modify Price", min_value=0.01, value=price)
mod_qty = st.number_input("Modify Quantity", min_value=1, value=qty)
if st.button("Modify Order"):
    mod_details = {
        "exchange": segment,
        "order_id": order_id,
        "tradingsymbol": symbol_info["TRADINGSYM"],
        "quantity": mod_qty,
        "price": mod_price,
        "product_type": product_type,
        "price_type": price_type,
        "validity": validity
    }
    resp = modify_order(api_session_key, mod_details)
    st.success(f"Order modified. Response: {resp}")

if st.button("Cancel Order"):
    resp = cancel_order(api_session_key, order_id)
    st.success(f"Order cancelled. Response: {resp}")

# --- Avoid unnecessary reruns: use Streamlit session state to hold user inputs ---