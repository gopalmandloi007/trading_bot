"""
utils/portfolio_resync.py

TradeBot Utility: Advanced Position Error Fixing / Resync

Features:
- Detects and attempts to fix mismatches between broker and internal records
- Can trigger corrective actions: auto-close ghost positions, alert for missing fills, suggest manual intervention
- Logs all resync actions to logs/portfolio_resync/
- Used by reconciliation dashboard and risk management

Folder: trading_bot/utils/
"""

import os
import json
from datetime import datetime

RESYNC_LOG_DIR = "logs/portfolio_resync"
os.makedirs(RESYNC_LOG_DIR, exist_ok=True)

def log_resync_action(symbol, action, details=None):
    path = os.path.join(RESYNC_LOG_DIR, f"{datetime.now().date().isoformat()}.json")
    if os.path.exists(path):
        with open(path, "r") as f:
            actions = json.load(f)
    else:
        actions = []
    actions.append({
        "timestamp": datetime.now().isoformat(),
        "symbol": symbol,
        "action": action,
        "details": details or {}
    })
    with open(path, "w") as f:
        json.dump(actions, f, indent=2)

def fix_mismatches(reconciliation_df, broker_api=None):
    """
    Attempts to fix mismatches found in reconciliation report.
    If ghost position found (actual_qty > expected_qty), alerts or triggers order to close.
    If missing fill (expected_qty > actual_qty), alerts for manual review.
    broker_api: function to place corrective orders (optional)
    """
    for idx, row in reconciliation_df.iterrows():
        symbol = row.name
        expected = row["expected_qty"]
        actual = row["actual_qty"]
        if actual > expected:
            # Ghost position: extra qty at broker
            log_resync_action(symbol, "ghost_position", {"expected": expected, "actual": actual})
            if broker_api:
                # Attempt auto-close
                broker_api.place_order(symbol=symbol, qty=actual-expected, side="SELL")
                log_resync_action(symbol, "auto_close", {"qty": actual-expected})
        elif expected > actual:
            # Missing fill: internal expected more than broker
            log_resync_action(symbol, "missing_fill", {"expected": expected, "actual": actual})
            # Suggest manual intervention
        # else, ok

# Example usage:
# fix_mismatches(report_df, broker_api=my_broker_api_module)