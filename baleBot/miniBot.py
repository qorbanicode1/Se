import os
import time
import random
import requests

BALE_TOKEN = os.environ.get("BALE_TOKEN", "1250838689:8pDq320d8h0uCDFj1KURBhO76oYZMJdlq3k")
BALE = f"https://tapi.bale.ai/bot{BALE_TOKEN}"


RULES = [
    (["سلام", "درود", "hi", "hello"],
    ["سلام! خوش اومدی ", "درود! چطور می‌تونم کمکت کنم؟"]),

    (["کاربرد", "چرا", "چه کاری", "جواب"],
    ["باتی برای تمرین کدنویسی هستم!"]),

    
]

START_TEXT = " سوالت رو بپرس "
DEFAULT_REPLY = "متوجه نشدم. می‌تونی سوالت رو یه شکل دیگه بپرسی؟"
# ==========================================


def normalize(text):
    text = text.replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    return " ".join(text.lower().split())


def find_reply(text):
    t = normalize(text)
    for keywords, reply in RULES:
        if any(normalize(k) in t for k in keywords):
            return random.choice(reply) if isinstance(reply, list) else reply
    return DEFAULT_REPLY


def send(chat_id, text):
    requests.post(f"{BALE}/sendMessage",
                  json={"chat_id": chat_id, "text": text}, timeout=20)


offset = 0
while True:
    try:
        r = requests.get(f"{BALE}/getUpdates",
                         params={"offset": offset, "timeout": 30}, timeout=40)
        for upd in r.json().get("result", []):
            offset = upd["update_id"] + 1
            msg = upd.get("message")
            if not msg or "text" not in msg:
                continue
            chat_id, text = msg["chat"]["id"], msg["text"]

            if text == "/start":
                send(chat_id, START_TEXT)
            else:
                send(chat_id, find_reply(text))
    except Exception as e:
        print("خطا:", e)
        time.sleep(3)
