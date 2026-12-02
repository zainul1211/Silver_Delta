import os, requests, yfinance as yf

# 1. Secrets lena
BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
DELTA_KEY = os.getenv("DELTA_API_KEY")
DELTA_SECRET = os.getenv("DELTA_API_SECRET")

# 2. Silver Price
ticker = yf.Ticker("SI=F")
price = ticker.history(period="1d")['Close'].iloc[-1]
prev = ticker.history(period="5d")['Close'].iloc[-2]
change = ((price - prev) / prev) * 100
print(f"Price: {price}, Change: {change}%")

# 3. Delta Check
if DELTA_KEY and DELTA_SECRET:
    print("Delta Secret mil gaya")
else:
    print("Error: Delta Secret nahi mila.")

# 4. Telegram bhejna
msg = f"Silver: {price:.2f}\nChange: {change:.2f}%\nDelta: {'Connected' if DELTA_KEY else 'Not Connected'}"
url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
requests.post(url, data={"chat_id": CHAT_ID, "text": msg})
print("Telegram bhej diya")
