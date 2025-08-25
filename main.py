# main.py
import sys
from utils.login import get_session
from modules.order_management import (
    place_order, slice_order, place_oco, gtt_place_order,
    cancel_order, get_orders, get_trades, get_gtt_orders
)

def print_menu():
    print("\n=== Definedge Trading Bot CLI ===")
    print("1. Place Market / Limit Order")
    print("2. Place Slice Order")
    print("3. Place OCO / SL Order")
    print("4. Place GTT Order")
    print("5. Cancel Order")
    print("6. View Open Orders")
    print("7. View Trades")
    print("8. View GTT Orders")
    print("0. Exit")

def main():
    # Step 1: Load or login session
    session = get_session()
    api_key = session.get("api_session_key")
    print(f"Logged in successfully! API Key: {api_key[:4]}****")

    while True:
        print_menu()
        choice = input("Enter choice: ")

        if choice == "1":
            symbol = input("Symbol: ")
            qty = int(input("Quantity: "))
            price_type = input("Price type (MARKET/LIMIT): ").upper()
            price = float(input("Price (0 for MARKET): "))
            order_type = input("Order type (BUY/SELL): ").upper()
            place_order(api_key, symbol, order_type, price_type=price_type, quantity=qty, price=price)
        elif choice == "2":
            symbol = input("Symbol: ")
            qty = int(input("Quantity: "))
            price = float(input("Price: "))
            slices = int(input("Number of slices: "))
            slice_order(api_key, symbol, qty, price, slices=slices)
        elif choice == "3":
            symbol = input("Symbol: ")
            qty = int(input("Quantity: "))
            target = float(input("Target Price: "))
            sl = float(input("Stoploss Price: "))
            order_type = input("Order type (SELL): ").upper()
            place_oco(api_key, symbol, target, sl, qty, order_type=order_type)
        elif choice == "4":
            symbol = input("Symbol: ")
            qty = int(input("Quantity: "))
            alert_price = float(input("Alert Price: "))
            condition = input("Condition (GREATER/LESSER): ").upper()
            order_type = input("Order type (BUY/SELL): ").upper()
            gtt_place_order(api_key, symbol, condition, alert_price, qty, order_type=order_type)
        elif choice == "5":
            order_id = input("Order ID to cancel: ")
            cancel_order(api_key, order_id)
        elif choice == "6":
            orders = get_orders(api_key)
            print(f"Open Orders:\n{orders}")
        elif choice == "7":
            trades = get_trades(api_key)
            print(f"Trades:\n{trades}")
        elif choice == "8":
            gtts = get_gtt_orders(api_key)
            print(f"GTT Orders:\n{gtts}")
        elif choice == "0":
            print("Exiting...")
            sys.exit(0)
        else:
            print("Invalid choice! Try again.")

if __name__ == "__main__":
    main()
