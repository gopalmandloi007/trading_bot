"""
utils/master_data.py

TradeBot Core Module: Master Symbol Data Handler

Features:
- Downloads/extracts allmaster.csv from Definedge (all segments)
- Loads and parses the master symbol CSV for fast lookup/autocomplete
- Provides fast symbol search-as-you-type (first 3+ letters)
- Returns all symbol info needed for order placement (segment, token, tradingsymbol, etc.)
- DRY structure; used in order placement, watchlists, scanners, UI autocomplete

Path example: D:/Gopal Mandloi Data/Documents/trading_bot/data/master/allmaster.csv
"""

import os
import zipfile
import requests
import pandas as pd

MASTER_URL = "https://app.definedgesecurities.com/public/allmaster.zip"
MASTER_CSV_PATH = "data/master/allmaster.csv"

def download_master_file(save_path=MASTER_CSV_PATH):
    """
    Downloads and extracts the allmaster.zip file to get allmaster.csv.
    Run this every morning after 7:30am for latest symbols.
    """
    zip_path = save_path.replace(".csv", ".zip")
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with requests.get(MASTER_URL, stream=True) as r:
        r.raise_for_status()
        with open(zip_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
    # Extract CSV
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(os.path.dirname(save_path))
    # Clean up zip file optionally
    # os.remove(zip_path)

def load_master_df(csv_path=MASTER_CSV_PATH):
    """
    Loads the allmaster.csv into a pandas DataFrame.
    Returns: DataFrame
    """
    # Columns: SEGMENT, TOKEN, SYMBOL, TRADINGSYM, INSTRUMENT TYPE, EXPIRY, TICKSIZE, LOTSIZE, OPTIONTYPE, STRIKE, PRICEPREC, MULTIPLIER, ISIN, PRICEMULT, COMPANY
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Master CSV not found at {csv_path}")
    df = pd.read_csv(csv_path, sep="\t", header=None,
        names=[
            "SEGMENT","TOKEN","SYMBOL","TRADINGSYM","INSTRUMENT_TYPE","EXPIRY",
            "TICKSIZE","LOTSIZE","OPTIONTYPE","STRIKE","PRICEPREC","MULTIPLIER",
            "ISIN","PRICEMULT","COMPANY"
        ],
        dtype=str
    )
    return df

def symbol_search(prefix, segment="NSE", limit=20, csv_path=MASTER_CSV_PATH):
    """
    Fast lookup: returns all matching symbols where SYMBOL or COMPANY starts with prefix (case-insensitive).
    Default segment is NSE.
    Returns: list of dicts [{symbol, company, token, tradingsym, segment, ...}]
    """
    df = load_master_df(csv_path)
    prefix = prefix.upper()
    # Filter segment and prefix
    matches = df[
        (df["SEGMENT"] == segment) &
        (df["SYMBOL"].str.upper().str.startswith(prefix) | df["COMPANY"].str.upper().str.startswith(prefix))
    ].head(limit)
    return matches.to_dict(orient="records")

def get_symbol_info(symbol, segment="NSE", csv_path=MASTER_CSV_PATH):
    """
    Returns symbol info dict for exact symbol match (segment, token, tradingsym, etc.).
    """
    df = load_master_df(csv_path)
    row = df[(df["SEGMENT"] == segment) & (df["SYMBOL"].str.upper() == symbol.upper())]
    if row.empty:
        return None
    return row.iloc[0].to_dict()

# Example usage
# download_master_file()   # Run in morning to refresh CSV
# results = symbol_search("TAT", segment="NSE")   # autocomplete: "TAT" -> Tata Steel, Tata Motors...
# info = get_symbol_info("TATASTEEL", segment="NSE")