"""
utils/portfolio_reconciliation.py

TradeBot Utility: Position/Portfolio Reconciliation

Features:
- Compares actual positions/holdings (from broker API) with expected positions (from order_tracker/logs)
- Detects mismatches, unfilled orders, ghost positions, and reconciliation errors
- Generates reconciliation report for compliance and error fixing
- Used daily at EOD, or after system restart/crash

Folder: trading_bot/utils/
"""

import pandas as pd

def reconcile_portfolio(broker_positions_df, order_tracker_df):
    """
    Compares broker-reported positions with order tracker/order logs.
    broker_positions_df: DataFrame from broker API (symbol, qty, avg_price, etc.)
    order_tracker_df: DataFrame from logs/order_tracker/ (filled orders)
    Returns: DataFrame of mismatches, missing fills, ghost positions
    """
    # Build expected positions from order_tracker
    expected = order_tracker_df.groupby("symbol").agg({
        "info": lambda x: sum([evt.get("filled_qty", evt.get("qty", 0)) if evt["event"] == "filled" else 0 for evt in x])
    }).rename(columns={"info": "expected_qty"})
    actual = broker_positions_df.set_index("symbol")[["qty"]].rename(columns={"qty": "actual_qty"})
    merged = expected.join(actual, how="outer").fillna(0)
    merged["mismatch"] = merged["expected_qty"] != merged["actual_qty"]
    return merged

# Example usage:
# broker_df = pd.DataFrame([{"symbol": "TATAMOTORS", "qty": 100}, {"symbol": "TATASTEEL", "qty": 50}])
# order_df = pd.DataFrame(order_events) # from logs/order_tracker/
# report = reconcile_portfolio(broker_df, order_df)