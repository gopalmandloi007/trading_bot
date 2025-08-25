# strategies/strategy_1.py
class Strategy:
    def __init__(self):
        self.name = "Strategy_1"

    def scan(self, market_data):
        # Implement live scanning logic
        return []

    def backtest(self, historical_data):
        # Implement backtest logic
        return {"PnL": 0, "WinRate": 0}
