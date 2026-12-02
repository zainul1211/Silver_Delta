import os
import requests
import yfinance as yf
import hmac
import hashlib
import time
import json

TELEGRAM_TOKEN = os.getenv("8871567794:AAF2ii9RQ0_pSy9S6y8qbFCC1u9Au_hjC18") or os.getenv("BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("8691824164") or os.getenv("CHAT_ID")
DELTA_API_KEY = os.getenv("1Ya3sJB9XOz8iT6aFIjRjml0kYmFpG") or os.getenv("DELTA_KEY")
DELTA_API_SECRET = os.getenv("Bq73BAdsWYCR5PFBvmXeuh2ga3oKfwKiNn3QYUQwUhdz4CTTREsWlQX6N0HN") or os.getenv("DELTA_SECRET")

def send_telegram(msg):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": TELEGRAM_CHAT_ID, "text": msg})
        print("Telegram bhej diya")
    except Exception as e:
        print(f"Telegram Error: {e}")

try:
    ticker = yf.Ticker("SI=F")
    hist = ticker.history(period="2d")
    price = float(hist['Close'].iloc[-1])
    prev = float(hist['Close'].iloc[-2])
    change = ((price - prev) / prev) * 100
    print(f"Price: {price}, Change: {change}%")
    send_telegram(f"Silver Price: {price}\nChange: {change}%")

    if not DELTA_API_KEY or not DELTA_API_SECRET:
        print("Error: Delta Secret nahi mila. Secrets me naam DELTA_API_KEY / DELTA_API_SECRET hona chahiye")
    else:
        print("Delta Secret mil gaya, Order try kar raha hu...")
        timestamp = str(int(time.time()))
        body = json.dumps({"product_id": 27, "size": 1, "side": "buy", "order_type": "market_order"})
        signature = hmac.new(DELTA_API_SECRET.encode(), (timestamp + "POST" + "/v2/orders" + body).encode(), hashlib.sha256).hexdigest()
        headers = {"api-key": DELTA_API_KEY, "timestamp": timestamp, "signature": signature, "Content-Type": "application/json"}
        r = requests.post("https://api.india.delta.exchange/v2/orders", headers=headers, data=body)
        print(f"Delta Result: {r.text}")

except Exception as e:
    print(f"Error: {e}")
