import os, requests, yfinance as yf
import pandas as pd
import numpy as np

BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
DELTA_KEY = os.getenv("DELTA_API_KEY")

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg})

# UT Bot Setting - Teri wali
KEY_VALUE = 1
ATR_PERIOD = 10

# 15 min ka data lena - 5 din ka
df = yf.download("SI=F", period="5d", interval="15m", progress=False)
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)
df = df.dropna()

# ATR nikalna
high = df['High']; low = df['Low']; close = df['Close']
tr1 = high - low
tr2 = (high - close.shift(1)).abs()
tr3 = (low - close.shift(1)).abs()
tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
atr = tr.rolling(ATR_PERIOD).mean()
nLoss = KEY_VALUE * atr

# UT Bot Trailing Stop Logic
trailing = [0.0]*len(df)
pos = [0]*len(df) # 1 = BUY, -1 = SELL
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
        pos[i] = 1 # BUY Signal
    elif curr_close < trailing[i] and prev_close > prev_trail:
        pos[i] = -1 # SELL Signal
    else:
        pos[i] = pos[i-1]

last_price = close.iloc[-1]
last_pos = pos[-1]
prev_pos = pos[-2]

print(f"Price: {last_price:.2f}, Last Signal Pos: {last_pos}, Prev: {prev_pos}")

# Sirf tabhi bhejna jab ABHI signal bana ho
if last_pos == 1 and prev_pos != 1:
    send_telegram(f"🟢 UT BOT BUY SIGNAL\nSilver: {last_price:.2f}\nKey: 1 | ATR: 10 | 15min\nDelta: {'Connected' if DELTA_KEY else 'Not Connected'}")
    print("BUY bhej diya")
elif last_pos == -1 and prev_pos != -1:
    send_telegram(f"🔴 UT BOT SELL SIGNAL\nSilver: {last_price:.2f}\nKey: 1 | ATR: 10 | 15min")
    print("SELL bhej diya")
else:
    print("Koi naya signal nahi, chup hu")
