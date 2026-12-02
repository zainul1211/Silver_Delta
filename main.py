import os, requests, time, hmac, hashlib, json

# Secrets GitHub se aayenge
TOKEN = os.getenv("8871567794:AAF2ii9RQ0_pSy9S6y8qbFCC1u9Au_hjC18")
CHAT_ID = os.getenv("8691824164")
DELTA_KEY = os.getenv("1Ya3sJB9XOz8iT6aFIjRjml0kYmFpG")
DELTA_SECRET = os.getenv("Bq73BAdsWYCR5PFBvmXeuh2ga3oKfwKiNn3QYUQwUhdz4CTTREsWlQX6N0HN")

# Delta India ka link hai
BASE_URL = "https://api.india.delta.exchange"

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"})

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

def place_delta_order(side, qty=1):
    # Delta pe order lagane ka function
    path = "/v2/orders"
    timestamp = str(int(time.time() * 1000))
    body = {
        "product_symbol": "XAGUSD",  # Silver ka Symbol Delta pe
        "size": qty,
        "side": side,  # buy ya sell
        "order_type": "market_order",
        "time_in_force": "gtc"
    }
    body_str = json.dumps(body, separators=(',', ':'))
    signature_data = "POST" + timestamp + path + body_str
    signature = hmac.new(DELTA_SECRET.encode(), signature_data.encode(), hashlib.sha256).hexdigest()
    
    headers = {
        "api-key": DELTA_KEY,
        "timestamp": timestamp,
        "signature": signature,
        "Content-Type": "application/json"
    }
    res = requests.post(BASE_URL + path, headers=headers, data=body_str)
    print(res.text)
    return res.json()

# ---- MAIN LOGIC ----
price, change = get_silver_price()

if change > 0.3:
    signal = "BUY 🟢"
    side = "buy"
elif change < -0.3:
    signal = "SELL 🔴"
    side = "sell"
else:
    signal = "WAIT ⚪"
    side = None

msg = f"<b>⚡ SILVER SIGNAL ⚡</b>\n\nPrice: ${price:.2f}\nChange: {change:.2f}%\nSignal: {signal}\n\nDelta se link: Connected ✅"

send_telegram(msg)
print(msg)

# Agar BUY/SELL hai to Delta pe auto order lagao
if side:
    result = place_delta_order(side, qty=1)
    send_telegram(f"Delta pe Order Lag Gaya: {side.upper()} | Result: {result}")
