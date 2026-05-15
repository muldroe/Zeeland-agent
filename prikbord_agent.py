
import os
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

URL = "https://www.zeelandnet.nl/prikbord/"

KEYWORDS = [
    "makita","bosch","loungeset","tuin","grasmaaier",
    "hogedrukreiniger","vijver","heggenschaar",
    "terrasheater","tuinmeubels","gratis","moet weg"
]

seen = set()

def send_telegram(msg):
    requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": msg}
    )

def estimate_market_value(title):
    title = title.lower()

    estimates = {
        "makita": 150,
        "bosch": 120,
        "loungeset": 250,
        "grasmaaier": 140,
        "hogedrukreiniger": 100,
        "heggenschaar": 90,
        "tuinmeubels": 180,
    }

    for key, value in estimates.items():
        if key in title:
            return value

    return None

def parse_price(text):
    digits = ''.join(c for c in text if c.isdigit())
    if not digits:
        return 0
    return int(digits)

while True:
    try:
        r = requests.get(URL, timeout=15)
        soup = BeautifulSoup(r.text, "html.parser")

        links = soup.find_all("a")

        for link in links:
            title = link.get_text(strip=True)

            if not title:
                continue

            if not any(k in title.lower() for k in KEYWORDS):
                continue

            href = link.get("href", "")

            if href in seen:
                continue

            seen.add(href)

            market = estimate_market_value(title)

            deal_score = ""

            if market:
                deal_score = f"Geschatte marktwaarde: €{market}"

            msg = f"""🔥 Nieuwe Deal

{title}

{deal_score}

https://www.zeelandnet.nl{href}
"""

            send_telegram(msg)
            print(msg)

        time.sleep(600)

    except Exception as e:
        print("Error:", e)
        time.sleep(60)
