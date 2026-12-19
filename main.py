import os, time, threading
from datetime import datetime, timezone
from collections import deque
import requests
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Nifty 50 Project")
app.mount("/static", StaticFiles(directory="static"), name="static")

UPSTOX_TOKEN = os.getenv("UPSTOX_ACCESS_TOKEN", "").strip()
INSTRUMENT_KEY = os.getenv("NIFTY_INSTRUMENT_KEY", "NSE_INDEX|Nifty 50")
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "60"))
history = deque(maxlen=300)
latest = {"connected": False, "message": "Add Upstox token in Render environment variables.", "price": None}

def fetch_live_quote():
    if not UPSTOX_TOKEN:
        raise RuntimeError("Upstox access token is not configured.")
    url = "https://api.upstox.com/v2/market-quote/ltp"
    r = requests.get(url, params={"instrument_key": INSTRUMENT_KEY},
                     headers={"Authorization": f"Bearer {UPSTOX_TOKEN}", "Accept": "application/json"},
                     timeout=15)
    r.raise_for_status()
    payload = r.json()
    data = payload.get("data", {})
    if not data:
        raise RuntimeError("No quote returned. Verify instrument key and API access.")
    item = next(iter(data.values()))
    price = float(item["last_price"])
    return price

def background_loop():
    global latest
    while True:
        try:
            price = fetch_live_quote()
            history.append({"time": datetime.now(timezone.utc).isoformat(), "price": price})
            latest = {"connected": True, "message": "Live quote received from Upstox", "price": price,
                      "updated": history[-1]["time"], "predictions": forecast()}
        except Exception as e:
            latest = {"connected": False, "message": str(e), "price": latest.get("price"),
                      "updated": latest.get("updated"), "predictions": None}
        time.sleep(POLL_SECONDS)

def forecast():
    # Transparent baseline only; not a trained or accuracy-validated ML model.
    if len(history) < 6:
        return {"1m": "Collecting data", "2m": "Collecting data", "5m": "Collecting data"}
    vals = [x["price"] for x in history]
    delta = vals[-1] - vals[-6]
    direction = "UP" if delta > 0 else "DOWN" if delta < 0 else "NEUTRAL"
    return {"1m": direction, "2m": direction, "5m": direction}

threading.Thread(target=background_loop, daemon=True).start()

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/status")
def status():
    return JSONResponse(latest)

@app.get("/health")
def health():
    return {"ok": True}
