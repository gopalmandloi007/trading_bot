import requests

API_BASE = "https://integrate.definedgesecurities.com/dart/v1"

def get_limits(api_session_key):
    url = f"{API_BASE}/limits"
    headers = {"Authorization": api_session_key}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()

def get_basket_margin(api_session_key, basketlists):
    url = f"{API_BASE}/margin"
    headers = {"Authorization": api_session_key}
    payload = {"basketlists": basketlists}
    resp = requests.post(url, json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()