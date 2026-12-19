# Nifty 50 Project

Prediction-only dashboard with a backend Upstox live quote adapter.

## Render setup
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Add environment variable `UPSTOX_ACCESS_TOKEN` using a valid Upstox OAuth access token.
- Optional: `NIFTY_INSTRUMENT_KEY` (default `NSE_INDEX|Nifty 50`)
- Optional: `POLL_SECONDS` (default 60)

## Important
This starter retrieves live LTP quotes when credentials and permissions are valid. Its forecast is a simple directional baseline, **not a trained AI model and not accuracy-validated**. It does not provide guaranteed predictions. Build proper candle history, backtesting, model training, and licensing checks before trading or publicly redistributing market data. Never commit API secrets to GitHub.
