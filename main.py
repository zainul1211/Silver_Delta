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

# 30min candles
url = f"https://api.india.delta.exchange/v2/history/candles?symbol={SYMBOL}&resolution=30m&start={start}&end={end}"
res = requests.get(url, timeout=20).json()
candles = res.get("result", [])
print(f"Candles mile: {len(candles)}")

if len(candles) < 20:
    print("Delta se data nahi aaya", res)
    send_telegram("Delta se data nahi aaya")
    exit()

df = pd.DataFrame(candles)
df = df.rename(columns={"open":"Open","high":"High","low":"Low","close":"Close"})
df = df.astype({"Open":float,"High":float,"Low":float,"Close":float})
df = df.sort_values("time")

high = df['High']; low = df['Low']; close = df['Close']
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
   
