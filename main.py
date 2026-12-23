
import os
import json
import urllib.request
from datetime import datetime

DATA_URL = "https://raw.githubusercontent.com/iran-market/iran-market.github.io/main/data/popular.json"
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def get_prices():
    request = urllib.request.Request(
        DATA_URL,
        headers={"User-Agent": "DARIC-Price-Bot"}
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode("utf-8"))

    prices = {
        item["symbol"]: item
        for item in data["data"]
    }

    required = {
        "GOLD_18K_IRR": "طلای ۱۸ عیار (هر گرم)",
        "USD_IRR_FREE": "دلار آزاد",
        "EUR_IRR_FREE": "یورو",
        "COIN_EMAMI_IRR": "سکه امامی"
    }

    lines = []
    for symbol, title in required.items():
        item = prices.get(symbol)
        if not item or item.get("price") is None:
            raise ValueError(f"Price missing: {symbol}")

        price = f'{int(item["price"]):,}'
        lines.append(f"🔹 {title}: {price} تومان")

    updated = data.get("meta", {}).get("updated_at", "")
    return lines, updated

def send_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({
        "chat_id": CHAT_ID,
        "text": message
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))

    if not result.get("ok"):
        raise RuntimeError("Telegram send failed")

def main():
    lines, updated = get_prices()
    message = (
        "🏛 DARIC | GOLD & CURRENCY\n"
        "━━━━━━━━━━━━━━\n"
        + "\n".join(lines)
        + "\n━━━━━━━━━━━━━━\n"
        + "📊 منبع: ایران مارکت دیتا\n"
        + f"🕒 آخرین به‌روزرسانی داده: {updated}"
    )
    send_message(message)

if __name__ == "__main__":
    main()
    
