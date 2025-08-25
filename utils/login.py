"""
utils/login.py

Handles login and session management for Definedge API.

- Loads credentials from config/secrets.toml.
- Performs 2-step login (OTP-based).
- Returns api_session_key (for REST API) and susertoken (for WebSocket).
- Can be reused by all other modules.
"""

import requests
import toml
import os

def load_secrets(path="config/secrets.toml"):
    """
    Loads API credentials from toml file.
    Returns: dict with api_token, api_secret, uid, actid
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Secrets file not found: {path}")
    return toml.load(path)

def login_step_one(api_token, api_secret):
    """
    Step 1: Send API token and secret, get OTP token.
    Returns: otp_token (string)
    """
    url = f"https://signin.definedgesecurities.com/auth/realms/debroking/dsbpkc/login/{api_token}"
    headers = {"api_secret": api_secret}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    if "otp_token" not in data:
        raise Exception("Failed to get otp_token. Response: " + str(data))
    return data["otp_token"]

def login_step_two(otp_token, otp_code):
    """
    Step 2: Send OTP token and OTP code, get session key and websocket token.
    Returns: api_session_key, susertoken, user_data (dict)
    """
    url = "https://signin.definedgesecurities.com/auth/realms/debroking/dsbpkc/token"
    payload = {"otp_token": otp_token, "otp": otp_code}
    resp = requests.post(url, json=payload)
    resp.raise_for_status()
    data = resp.json()
    # Basic validation
    if "api_session_key" not in data or "susertoken" not in data:
        raise Exception("Login failed: missing api_session_key or susertoken")
    return data["api_session_key"], data["susertoken"], data

def login(interactive=True):
    """
    Main login function. Integrates both steps and returns session info.
    If interactive: asks user for OTP input; else expects OTP code as argument.
    Returns: api_session_key, susertoken, user_data
    """
    secrets = load_secrets()
    print("Starting Definedge API login...")
    otp_token = login_step_one(secrets["api_token"], secrets["api_secret"])
    print("OTP sent to your mobile/email. Please check and enter OTP.")
    if interactive:
        otp_code = input("Enter OTP: ")
    else:
        raise ValueError("Non-interactive login requires otp_code argument.")
    api_session_key, susertoken, user_data = login_step_two(otp_token, otp_code)
    print("Login successful!")
    return api_session_key, susertoken, user_data

# Example usage for other modules:
# from utils.login import login
# api_session_key, susertoken, user_data = login()