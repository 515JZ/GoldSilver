import os
import requests
from datetime import datetime, timezone

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]

GOLD_API = "https://api.gold-api.com/price/{}"
CURRENCY_API = "https://open.er-api.com/v6/latest/USD"

GRAMS_PER_OUNCE = 31.1035


def get_price(symbol):
    response = requests.get(
        GOLD_API.format(symbol),
        timeout=20
    )
    response.raise_for_status()
    return response.json()


def get_exchange_rate():
    response = requests.get(CURRENCY_API, timeout=20)
    response.raise_for_status()

    data = response.json()

    if data.get("result") != "success":
        raise ValueError("Currency API error")

    return float(data["rates"]["AFN"])


def format_price(value):
    return f"${value:,.2f}  |  {value * exchange_rate:,.2f} AFN"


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

    print("Telegram response:", response.text)
    response.raise_for_status()


def main():
    global exchange_rate

    gold = get_price("XAU")
    silver = get_price("XAG")

    exchange_rate = get_exchange_rate()

    gold_24 = float(gold["price"]) / GRAMS_PER_OUNCE
    gold_22 = gold_24 * (22 / 24)
    silver_gram = float(silver["price"]) / GRAMS_PER_OUNCE

    now = datetime.now(timezone.utc)
    updated = now.strftime("%H:%M UTC")

    message = f"""
🟡 GOLD & SILVER
🌍 GLOBAL MARKET

━━━━━━━━━━━━━━

🥇 GOLD 24K
💰 Per Gram:
{format_price(gold_24)}

━━━━━━━━━━━━━━

🥇 GOLD 22K
💰 Per Gram:
{format_price(gold_22)}

━━━━━━━━━━━━━━

🥈 SILVER
💰 Per Gram:
{format_price(silver_gram)}

━━━━━━━━━━━━━━

💱 USD/AFN: {exchange_rate:,.2f}

🕒 Updated: {updated}
🔄 Automatic Update: Every 15 Minutes

📊 Currency reference: ExchangeRate-API
"""

    send_message(message)

    print("GoldSilver message sent successfully!")


if __name__ == "__main__":
    main()
