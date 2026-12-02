import os, requests, time, hmac, hashlib, json

# Secrets GitHub se aayenge, yaha number nahi likhna hai
TOKEN = os.getenv("8871567794:AAF2ii9RQ0_pSy9S6y8qbFCC1u9Au_hjC18")
CHAT_ID = os.getenv("8691824164")
DELTA_KEY = os.getenv("1Ya3sJB9XOz8iT6aFIjRjml0kYmFpG")
DELTA_SECRET = os.getenv("Bq73BAdsWYCR5PFBvmXeuh2ga3oKfwKiNn3QYUQwUhdz4CTTREsWlQX6N0HN")

# Delta India ka link hai
BASE_URL = "https://api.india.delta.exchange"

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"})

def get_silver_price():
    # Yahoo se Live Silver Price
    url = "https://query1.finance.yahoo.com/v8/finance/chart/SI=F"
    headers = {"User-Agent": "Mozilla/5.0"}
    data = requests.get(url, headers=headers).json()
    meta = data['chart']['result'][0]['meta']
    price = meta['regularMarketPrice']
    prev = meta['chartPreviousClose']
    change = ((price - prev) / prev) * 100
    return price, change

def place_delta_order(side):
    # Delta pe Order lagane ke liye
    timestamp = str(int(time.time()))
    path = "/v2/orders"
    body = {
        "product_id": 15845,  # SILVER/USD
        "size": 1,
        "side": side,
        "order_type": "market_order"
    }
    payload = json.dumps(body, separators=(',', ':'))
    signature_data = "POST" + timestamp + path + payload
    signature = hmac.new(DELTA_SECRET.encode(), signature_data.encode(), hashlib.sha256).hexdigest()
    headers = {
        "api-key": DELTA_KEY,
        "timestamp": timestamp,
        "signature": signature,
        "Content-Type": "application/json"
    }
    r = requests.post(BASE_URL + path, headers=headers, data=payload)
    return r.json()

# --- Main Kaam Yaha Se ---
try:
    price, change = get_silver_price()
    print(f"Price: {price}, Change: {change}%")

    if change > 0.5:
        signal = "BUY"
        side = "buy"
    elif change < -0.5:
        signal = "SELL"
        side = "sell"
    else:
        signal = "HOLD"
        side = None

    msg = f"🥈 *SILVER SIGNAL*\n\nPrice: ${price:.2f}\nChange: {change:.2f}%\nSignal: {signal} 🟢" if signal != "HOLD" else f"🥈 *SILVER SIGNAL*\n\nPrice: ${price:.2f}\nChange: {change:.2f}%\nSignal: HOLD ⚪"
    send_telegram(msg)
    print("Telegram bhej diya")

    if side:
        result = place_delta_order(side)
        print(f"Delta Result: {result}")
        send_telegram(f"✅ Delta pe Order Try Kiya:\n`{result}`")
    else:
        print("HOLD hai, order nahi lagaya")

except Exception as e:
    print(f"Error: {e}")
    send_telegram(f"❌ Bot me Error: {e}")
