
from deep_translator import GoogleTranslator

translator = GoogleTranslator(source="auto", target="ru")

translation_cache = {}

def translate(text):
    if not text:
        return text

    if text in translation_cache:
        return translation_cache[text]

    try:
        result = translator.translate(text)
        translation_cache[text] = result
        return result
    except Exception:
        return text
import os
import telebot
import requests
from datetime import datetime

TOKEN = os.environ.get("BOT_TOKEN")
ODDS_API_KEY = os.environ.get("ODDS_API_KEY")

if not TOKEN or not ODDS_API_KEY:
    raise RuntimeError("Проверь BOT_TOKEN и ODDS_API_KEY")

bot = telebot.TeleBot(TOKEN)

BASE_URL = "https://api.the-odds-api.com/v4"

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "🔥 BET RADAR работает!\n\n"
        "/sports — список видов спорта\n"
        "/matches — матчи и коэффициенты\n"
        "/status — статус"
    )

@bot.message_handler(commands=["status"])
def status(message):
    bot.reply_to(message, "🟢 BET RADAR на связи!")

@bot.message_handler(commands=["sports"])
def sports(message):
    try:
        r = requests.get(
            f"{BASE_URL}/sports",
            params={"apiKey": ODDS_API_KEY},
            timeout=20
        )
        r.raise_for_status()
        data = r.json()

        names = [
            x["title"] for x in data
            if x.get("active") and not x.get("has_outrights")
        ]

        bot.reply_to(
            message,
            "🏆 Доступные виды спорта:\n\n" + "\n".join(names[:60])
        )
    except Exception as e:
        bot.reply_to(message, f"Ошибка API: {e}")

@bot.message_handler(commands=["matches"])
def matches(message):
    bot.reply_to(message, "🔎 Сканирую доступные виды спорта. Подожди...")

    try:
        r = requests.get(
            f"{BASE_URL}/sports",
            params={"apiKey": ODDS_API_KEY},
            timeout=20
        )
        r.raise_for_status()
        sports_list = r.json()

        result = []
        checked = 0

        for sport in sports_list:
            if not sport.get("active") or sport.get("has_outrights"):
                continue

            key = sport["key"]
            title = sport["title"]

            try:
                odds_response = requests.get(
                    f"{BASE_URL}/sports/{key}/odds",
                    params={
                        "apiKey": ODDS_API_KEY,
                        "regions": "eu",
                        "markets": "h2h",
                        "oddsFormat": "decimal"
                    },
                    timeout=20
                )

                if odds_response.status_code == 401:
                    bot.reply_to(message, "Ошибка: проверь API-ключ.")
                    return

                if odds_response.status_code == 429:
                    bot.reply_to(message, "Достигнут лимит запросов API.")
                    return

                odds_response.raise_for_status()
                events = odds_response.json()
                checked += 1

                for event in events[:3]:
                    home = event.get("home_team", "?")
                    away = event.get("away_team", "?")
                    start_time = event.get("commence_time", "")
                    bookmakers = event.get("bookmakers", [])

                    prices = []

                    for bookmaker in bookmakers:
                        for market in bookmaker.get("markets", []):
                            if market.get("key") == "h2h":
                                for outcome in market.get("outcomes", []):
                                    prices.append(
                                        f"{outcome['name']}: {outcome['price']}"
                                    )

                    if prices:
                        result.append(
                            f"🏅 {title}\n"
                            f"{home} — {away}\n"
                            f"🕒 {start_time}\n"
                            + " | ".join(prices[:6])
                        )

            except requests.RequestException:
                continue

        if not result:
            bot.reply_to(
                message,
                f"Проверено видов спорта: {checked}\n"
                "Сейчас матчей с доступными коэффициентами нет."
            )
            return

        text = "🔥 BET RADAR — МАТЧИ И КОЭФФИЦИЕНТЫ\n\n"
        for item in result[:15]:
            if len(text) + len(item) > 3800:
                bot.send_message(message.chat.id, text)
                text = ""
            text += item + "\n\n"

        if text:
            bot.send_message(message.chat.id, text)

    except Exception as e:
        bot.reply_to(message, f"Ошибка сканера: {e}")

print("BET RADAR запущен!")
bot.infinity_polling()
