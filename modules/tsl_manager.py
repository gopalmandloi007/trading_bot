# modules/tsl_manager.py
import threading
import time
from modules.order_management import OrderManagement
from utils.helpers import get_current_price  # You can implement LTP fetch here
from datetime import datetime
from pathlib import Path
import json

LOGS_PATH = Path(__file__).parent.parent / "logs/general_log"
LOGS_PATH.mkdir(parents=True, exist_ok=True)


class TSLManager:
    """
    Trailing Stop Loss & Conditional Auto-Adjustment Manager.
    """

    def __init__(self, poll_interval=5):
        """
        :param poll_interval: seconds between price checks
        """
        self.om = OrderManagement()
        self.poll_interval = poll_interval
        self.active_orders = []  # store dicts: {entry_order_id, sl_order_id, t_orders:[t1_id, t2_id], price_levels, qty}
        self.running = False

    def log_action(self, action: str, details: dict):
        log_file = LOGS_PATH / "tsl_manager.log"
        timestamp = datetime.now().isoformat()
        with open(log_file, "a") as f:
            f.write(f"{timestamp} | {action} | {json.dumps(details)}\n")

    def add_order(self, entry_order_id: str, sl_order_id: str, t_orders: list,
                  price_levels: dict, qty: int, tradingsymbol: str, exchange: str):
        """
        Add an order set to manage.
        :param entry_order_id: initial buy/sell order
        :param sl_order_id: stop loss order ID
        :param t_orders: list of target order IDs [T1, T2,...]
        :param price_levels: dict of price levels {'SL': 98, 'T1':110, 'T2':120}
        :param qty: total quantity
        :param tradingsymbol: symbol
        :param exchange: exchange
        """
        self.active_orders.append({
            "entry_order_id": entry_order_id,
            "sl_order_id": sl_order_id,
            "t_orders": t_orders,
            "price_levels": price_levels,
            "qty": qty,
            "tradingsymbol": tradingsymbol,
            "exchange": exchange,
            "completed": False
        })
        self.log_action("ADD_ORDER", {"entry_order_id": entry_order_id, "t_orders": t_orders})

    def start(self):
        self.running = True
        threading.Thread(target=self._monitor_orders, daemon=True).start()
        self.log_action("TSL_MANAGER_STARTED", {"poll_interval": self.poll_interval})

    def stop(self):
        self.running = False
        self.log_action("TSL_MANAGER_STOPPED", {})

    def _monitor_orders(self):
        while self.running:
            for order in self.active_orders:
                if order.get("completed"):
                    continue

                ltp = get_current_price(order["tradingsymbol"], order["exchange"])  # Implement this in helpers.py
                sl_price = order["price_levels"]["SL"]
                t_prices = {f"T{i+1}": p for i, p in enumerate(order["price_levels"].get("targets", []))}

                # ---------------- SL HIT ---------------- #
                if (order["price_levels"]["SL_TYPE"] == "BUY" and ltp <= sl_price) or \
                   (order["price_levels"]["SL_TYPE"] == "SELL" and ltp >= sl_price):
                    self.log_action("SL_HIT", {"entry_order": order["entry_order_id"], "ltp": ltp})
                    # Cancel remaining targets
                    for t_id in order["t_orders"]:
                        self.om.cancel_order(t_id)
                        self.log_action("TARGET_CANCELLED_SL_HIT", {"order_id": t_id})
                    order["completed"] = True
                    continue

                # ---------------- TARGET HIT ---------------- #
                for idx, (t_key, t_price) in enumerate(t_prices.items()):
                    if (order["price_levels"]["SL_TYPE"] == "BUY" and ltp >= t_price) or \
                       (order["price_levels"]["SL_TYPE"] == "SELL" and ltp <= t_price):
                        t_order_id = order["t_orders"][idx]
                        self.om.cancel_order(order["sl_order_id"])  # Adjust SL if needed
                        self.log_action("TARGET_HIT", {"target": t_key, "order_id": t_order_id, "ltp": ltp})
                        order["completed"] = True  # mark complete or update remaining
            time.sleep(self.poll_interval)


if __name__ == "__main__":
    tsl = TSLManager()
    tsl.start()
    # Example adding order set
    tsl.add_order(
        entry_order_id="12345",
        sl_order_id="12346",
        t_orders=["12347", "12348"],
        price_levels={"SL": 98, "targets": [110, 120], "SL_TYPE": "BUY"},
        qty=50,
        tradingsymbol="NIFTY23FEB23F",
        exchange="NFO"
    )
