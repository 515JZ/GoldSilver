import os
import requests
from datetime import datetime, timezone

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()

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
    response = requests.get(
        CURRENCY_API,
        timeout=20
    )
    response.raise_for_status()

    data = response.json()

    if data.get("result") != "success":
        raise ValueError(f"Currency API error: {data}")

    return float(data["rates"]["AFN"])


def format_price(value, rate):
    usd = value
    afn = value * rate

    return f"${usd:,.2f} | {afn:,.2f} AFN"


def send_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    try:
        response = requests.post(
            url,
            data={
                "chat_id": CHANNEL_ID,
                "text": message
            },
            timeout=20
        )

        print("Telegram HTTP Status:", response.status_code)
        print("Telegram Response:", response.text)

        data = response.json()

        if not data.get("ok"):
            raise RuntimeError(
                f"Telegram rejected message: {data}"
            )

        print("Message sent successfully!")

    except requests.exceptions.RequestException as error:
        print("Telegram connection error:", error)
        raise


def main():
    print("Getting gold price...")

    gold = get_price("XAU")
    silver = get_price("XAG")

    print("Getting USD to AFN exchange rate...")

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
💰 Price per Gram:
{format_price(gold_24, exchange_rate)}

━━━━━━━━━━━━━━

🥇 GOLD 22K
💰 Price per Gram:
{format_price(gold_22, exchange_rate)}

━━━━━━━━━━━━━━

🥈 SILVER
💰 Price per Gram:
{format_price(silver_gram, exchange_rate)}

━━━━━━━━━━━━━━

💱 USD/AFN: {exchange_rate:,.2f}

🕒 Updated: {updated}
🔄 Automatic Update: Every 15 Minutes

📊 Global Market Prices
"""

    print("Sending message to Telegram...")

    send_message(message)


if __name__ == "__main__":
    main()
