import os, requests, time
import pandas as pd

BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg})

KEY_VALUE = 1
ATR_PERIOD = 10
SYMBOL = "SLVONUSD"

end = int(time.time())
start = end - (200 * 30 * 60)

url = f"https://api.india.delta.exchange/v2/history/candles?symbol={SYMBOL}&resolution=30m&start={start}&end={end}"
res = requests.get(url, timeout=20).json()
candles = res.get("result", [])
print(f"Candles mile: {len(candles)}")

if len(candles) < 20:
    exit()

df = pd.DataFrame(candles)
for c in ["open","high","low","close"]:
    df[c] = pd.to_numeric(df[c], errors='coerce')
df = df.dropna().sort_values("time")

high = df['high']; low = df['low']; close = df['close']
tr1 = high - low
tr2 = (high - close.shift(1)).abs()
tr3 = (low - close.shift(1)).abs()
tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
atr = tr.rolling(ATR_PERIOD).mean()
nLoss = KEY_VALUE * atr

trailing = [0.0]*len(df)
pos = [0]*len(df)
for i in range(len(df)):
    if i == 0:
        trailing[i] = close.iloc[i] - nLoss.iloc[i]
        continue
    prev_trail = trailing[i-1]
    prev_close = close.iloc[i-1]
    curr_close = close.iloc[i]
    curr_nloss = nLoss.iloc[i]
    if curr_close > prev_trail and prev_close > prev_trail:
        trailing[i] = max(prev_trail, curr_close - curr_nloss)
    elif curr_close < prev_trail and prev_close < prev_trail:
        trailing[i] = min(prev_trail, curr_close + curr_nloss)
    elif curr_close > prev_trail:
        trailing[i] = curr_close - curr_nloss
    else:
        trailing[i] = curr_close + curr_nloss
    if curr_close > trailing[i] and prev_close < prev_trail:
        pos[i] = 1
    elif curr_close < trailing[i] and prev_close < prev_trail:
        pos[i] = -1
    else:
        pos[i] = pos[i-1]

last_price = float(close.iloc[-1])
last_pos = pos[-1]
prev_pos = pos[-2]
print(f"Delta Price: {last_price:.2f}, Pos: {last_pos}, Prev: {prev_pos}")

if last_pos == 1 and prev_pos != 1:
    send_telegram(f"🟢 UT BOT BUY SIGNAL\nSilver (SLVONUSD): {last_price:.2f}\nKey: 1 | ATR: 10 | 30min\nSource: Delta India")
elif last_pos == -1 and prev_pos != -1:
    send_telegram(f"🔴 UT BOT SELL SIGNAL\nSilver (SLVONUSD): {last_price:.2f}\nKey: 1 | ATR: 10 | 30min\nSource: Delta India")
else:
    print("Koi naya signal nahi, chup hu")
