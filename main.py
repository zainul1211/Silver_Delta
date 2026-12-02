import os
print("--- DEBUG ---")
for k in ["TELEGRAM_TOKEN","TELEGRAM_CHAT_ID","DELTA_API_KEY","DELTA_API_SECRET"]:
    v = os.getenv(k)
    if v:
        print(f"{k} : MIL GAYA, length = {len(v)}")
    else:
        print(f"{k} : NAHI MILA")
print("--- DEBUG END ---")
