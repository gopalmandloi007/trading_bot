"""
modules/websocket_feed.py

TradeBot Core Module: WebSocket Feed Handler

Features:
- Connects to Definedge WebSocket for live market data
- Subscribes to Touchline (LTP), Depth, and Order updates (auto exit logic, TSL, etc.)
- Unified handler for subscribing/unsubscribing tokens
- Emits LTP/Order events for UI, auto-exit, and trading journal
- DRY class design: used by Streamlit, CLI, and strategy modules

Usage:
- Create client with UID, ACTID, SUserToken (from login)
- Use .subscribe_touchline(), .unsubscribe_touchline(), .subscribe_order_updates()
- Handle on_message to track LTP/Order changes in real time
"""

import websocket
import threading
import json
import time

class DefinedgeWebSocketClient:
    def __init__(self, uid, actid, susertoken):
        self.url = "wss://trade.definedgesecurities.com/NorenWSTRTP/"
        self.uid = uid
        self.actid = actid
        self.susertoken = susertoken
        self.ws = None
        self.connected = False
        self.ltp_callbacks = []
        self.order_callbacks = []
        self.subscribed_tokens = set()

    def connect(self):
        self.ws = websocket.WebSocketApp(
            self.url,
            on_open=self.on_open,
            on_message=self.on_message,
            on_close=self.on_close,
            on_error=self.on_error
        )
        threading.Thread(target=self.ws.run_forever, daemon=True).start()

    def on_open(self, ws):
        # Authenticate
        auth_msg = {
            "t": "c",
            "uid": self.uid,
            "actid": self.actid,
            "source": "TRTP",
            "susertoken": self.susertoken
        }
        ws.send(json.dumps(auth_msg))
        self.connected = True
        threading.Thread(target=self.heartbeat, daemon=True).start()

    def heartbeat(self):
        while self.connected:
            time.sleep(50)
            try:
                self.ws.send(json.dumps({"t": "h"}))
            except Exception:
                pass

    def subscribe_touchline(self, tokens):
        """
        Subscribe to LTP/Touchline updates for tokens (list of strings).
        """
        for token in tokens:
            if token not in self.subscribed_tokens:
                msg = {"t": "t", "k": token}
                self.ws.send(json.dumps(msg))
                self.subscribed_tokens.add(token)

    def unsubscribe_touchline(self, tokens):
        """
        Unsubscribe touchline updates for tokens.
        """
        for token in tokens:
            if token in self.subscribed_tokens:
                msg = {"t": "u", "k": token}
                self.ws.send(json.dumps(msg))
                self.subscribed_tokens.remove(token)

    def subscribe_order_updates(self):
        """
        Subscribe to order updates (fills, status changes).
        """
        msg = {"t": "o"}
        self.ws.send(json.dumps(msg))

    def on_message(self, ws, message):
        """
        Handle incoming messages: LTP, Depth, Order updates
        """
        try:
            msg = json.loads(message)
            # Touchline feed: t: "tf"
            if msg.get("t") == "tf":
                token = msg.get("tk", "")
                ltp = msg.get("ltp", None)
                if ltp is not None:
                    # Call all registered LTP callbacks
                    for cb in self.ltp_callbacks:
                        cb(token, ltp, msg)
            # Order update feed: t: "om"
            elif msg.get("t") == "om":
                # Call all registered order callbacks
                for cb in self.order_callbacks:
                    cb(msg)
            # You can handle depth, error, etc. here
        except Exception as e:
            print(f"WebSocket message error: {e}")

    def register_ltp_callback(self, callback):
        """
        Register a callback for LTP updates.
        Callback signature: func(token, ltp, full_msg)
        """
        self.ltp_callbacks.append(callback)

    def register_order_callback(self, callback):
        """
        Register a callback for order updates.
        Callback signature: func(order_msg)
        """
        self.order_callbacks.append(callback)

    def on_close(self, ws, close_status_code, close_msg):
        print("WebSocket closed:", close_status_code, close_msg)
        self.connected = False

    def on_error(self, ws, error):
        print("WebSocket error:", error)
        self.connected = False

# Example usage:
# ws_client = DefinedgeWebSocketClient(uid, actid, susertoken)
# ws_client.connect()
# ws_client.subscribe_touchline(["7929", "17635"])  # List of tokens
# ws_client.register_ltp_callback(lambda token, ltp, msg: print(f"LTP for {token}: {ltp}"))
# ws_client.subscribe_order_updates()
# ws_client.register_order_callback(lambda order_msg: print("Order update:", order_msg))