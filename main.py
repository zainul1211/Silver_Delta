import yfinance as yf
import pandas as pd
import requests
import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

def send_msg(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg})

def supertrend(df, period=10, multiplier=3):
    hl2 = (df['High'] + df['Low']) / 2
    tr = pd.concat([df['High']-df['Low'], (df['High']-df['Close'].shift()).abs(), (df['Low']-df['Close'].shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(period).mean()
    upper = hl2 + (multiplier * atr)
    lower = hl2 - (multiplier * atr)
    st = [True] * len(df)
    for i in range(1, len(df)):
        if df['Close'].iloc[i] > upper.iloc[i-1]:
            st[i] = True
        elif df['Close'].iloc[i] < lower.iloc[i-1]:
            st[i] = False
        else:
            st[i] = st[i-1]
    return st, atr

df = yf.download("SI=F", period="5d", interval="15m")
df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
df['VWAP'] = (df['Close'] * df['Volume']).cumsum() / df['Volume'].cumsum()
st, atr = supertrend(df)
df['Supertrend_Up'] = st
df['ATR'] = atr

last = df.iloc[-1]
prev = df.iloc[-2]
price = float(last['Close'])
vwap = float(last['VWAP'])
atr_val = float(last['ATR'])
is_up = bool(last['Supertrend_Up'])
prev_up = bool(prev['Supertrend_Up'])

signal = None
if is_up and not prev_up and price > vwap:
    signal = "BUY"
elif not is_up and prev_up and price < vwap:
    signal = "SELL"

if signal:
    if signal == "BUY":
        sl = price - (1.5 * atr_val)
        t1 = price + (1.5 * atr_val)
        t2 = price + (3 * atr_val)
        emoji = "🟢"
    else:
        sl = price + (1.5 * atr_val)
        t1 = price - (1.5 * atr_val)
        t2 = price - (3 * atr_val)
        emoji = "🔴"
    msg = f"""{emoji} SILVER SIGNAL - 15Min
{signal} SILVER

Entry: {price:.2f}
SL: {sl:.2f}
Target 1: {t1:.2f}
Target 2: {t2:.2f}

VWAP: {vwap:.2f}
ATR: {atr_val:.2f}
"""
    send_msg(msg)
    print("Signal Sent")
else:
    print(f"No Signal - Price: {price:.2f} VWAP: {vwap:.2f} Trend Up: {is_up}")
