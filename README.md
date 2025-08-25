# TradeBot for Definedge API

## Features
- Portfolio tracking (positions, holdings, PnL)
- Order book, trade book, live LTP (websocket)
- Place/modify/cancel orders, GTT/OCO management
- Scanners, watchlists, historical data
- Trading journal, logs, analytics

## Getting Started
1. Copy `config/secrets.toml` and fill your API credentials
2. Configure `config/config.json` as needed
3. Install packages:  
   ```
   pip install -r requirements.txt
   ```
4. Run the Streamlit app:
   ```
   streamlit run streamlit_app.py
   ```
5. Build strategies in `strategies/` and scanners in `utils/`

## Directory Structure
See project files for details.

## Security
Never commit `secrets.toml` or sensitive files to public repos.

## Contribution
Open issues or PRs for enhancements and bug fixes.