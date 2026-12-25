
import os
import time
import requests
import telebot

TOKEN = os.environ.get("BOT_TOKEN")
ODDS_API_KEY = os.environ.get("ODDS_API_KEY")

if not TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN")

if not ODDS_API_KEY:
    raise RuntimeError("Не задан ODDS_API_KEY")

bot = telebot.TeleBot(TOKEN)

API_URL = "https://api.the-odds-api.com/v4/sports"

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(
        message,
        "🔥 BET RADAR запущен!\n"
        "Сканер спортивных коэффициентов подключён.\n\n"
        "/sports — доступные виды спорта\n"
        "/status — статус бота"
    )

@bot.message_handler(commands=['status'])
def status(message):
    bot.reply_to(message, "🟢 BET RADAR работает.")

@bot.message_handler(commands=['sports'])
def sports(message):
    try:
        response = requests.get(
            API_URL,
            params={"apiKey": ODDS_API_KEY},
            timeout=20
        )
        response.raise_for_status()
        data = response.json()

        active = [
            item for item in data
            if item.get("active") and item.get("has_outrights") is not None
        ]

        if not active:
            bot.reply_to(message, "Пока нет доступных спортивных рынков.")
            return

        result = "🏆 ДОСТУПНЫЕ ВИДЫ СПОРТА:\n\n"

        for item in active[:40]:
            result += f"• {item.get('title', item.get('key'))}\n"

        bot.reply_to(message, result)

    except requests.RequestException as error:
        bot.reply_to(message, f"Ошибка API: {error}")
    except Exception as error:
        bot.reply_to(message, f"Ошибка: {error}")

print("BET RADAR запущен!")
bot.infinity_polling()
