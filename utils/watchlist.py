import json
import os

WATCHLIST_DIR = "data/watchlists"

def save_watchlist(watchlist_name, symbols):
    os.makedirs(WATCHLIST_DIR, exist_ok=True)
    with open(f"{WATCHLIST_DIR}/{watchlist_name}.json", "w") as f:
        json.dump(symbols, f)

def load_watchlist(watchlist_name):
    try:
        with open(f"{WATCHLIST_DIR}/{watchlist_name}.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []