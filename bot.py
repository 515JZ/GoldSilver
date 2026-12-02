import os
import requests
from datetime import datetime, timezone

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]

API_URL = "https://api.gold-api.com/price/{}"

def get_price(symbol):
    url = API_URL.format(symbol)
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.json()

def format_change(data):
    change = data.get("chp")

    if change is None:
        return "N/A"

    change = float(change)

    if change > 0:
        return f"🟢 +{change:.2f}%"

    if change < 0:
        return f"🔴 {change:.2f}%"

    return "⚪ 0.00%"

def send_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        data={
            "chat_id": CHANNEL_ID,
            "text": message
        },
        timeout=20
    )

    response.raise_for_status()

def main():
    gold = get_price("XAU")
    silver = get_price("XAG")

    gold_price = float(gold["price"])
    silver_price = float(silver["price"])

    gold_change = format_change(gold)
    silver_change = format_change(silver)

    now = datetime.now(timezone.utc)
    updated = now.strftime("%H:%M UTC")

    message = f"""
🟡 GOLD & SILVER
🌍 GLOBAL MARKET

━━━━━━━━━━━━━━

🥇 GOLD (XAU/USD)
💰 Price: ${gold_price:,.2f}
📊 Change: {gold_change}

━━━━━━━━━━━━━━

🥈 SILVER (XAG/USD)
💰 Price: ${silver_price:,.2f}
📊 Change: {silver_change}

━━━━━━━━━━━━━━

🕒 Updated: {updated}
🔄 Update: Every 15 Minutes
"""

    send_message(message)
    print("GoldSilver message sent successfully!")

if __name__ == "__main__":
    main()
