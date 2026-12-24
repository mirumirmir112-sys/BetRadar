
import os
import requests
import telebot

TOKEN = os.environ.get("BOT_TOKEN")
ODDS_KEY = os.environ.get("ODDS_API_KEY")

if not TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN")

if not ODDS_KEY:
    raise RuntimeError("Не задан ODDS_API_KEY")

bot = telebot.TeleBot(TOKEN)

API_URL = "https://api.the-odds-api.com/v4"


@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "🔥 BET RADAR запущен!\n\n"
        "Команды:\n"
        "/help — помощь\n"
        "/status — статус\n"
        "/sports — доступные виды спорта\n"
        "/scan — поиск ближайших матчей и коэффициентов"
    )


@bot.message_handler(commands=["help"])
def help_command(message):
    bot.reply_to(
        message,
        "BET RADAR — спортивный аналитический бот.\n\n"
        "/status — проверка работы\n"
        "/sports — список видов спорта\n"
        "/scan — проверка ближайших событий"
    )


@bot.message_handler(commands=["status"])
def status(message):
    bot.reply_to(message, "🟢 BET RADAR работает.")


@bot.message_handler(commands=["sports"])
def sports(message):
    bot.send_message(message.chat.id, "🔎 Получаю список видов спорта...")

    try:
        response = requests.get(
            f"{API_URL}/sports",
            headers={"x-api-key": ODDS_KEY},
            timeout=20
        )

        if response.status_code != 200:
            bot.send_message(
                message.chat.id,
                f"Ошибка API: {response.status_code}\n{response.text[:1000]}"
            )
            return

        data = response.json()
        active = [s for s in data if s.get("active")]

        if not active:
            bot.send_message(message.chat.id, "Сейчас активных видов спорта не найдено.")
            return

        result = "🏆 ДОСТУПНЫЕ ВИДЫ СПОРТА:\n\n"

        for sport in active[:60]:
            result += f"• {sport.get('title', 'Без названия')}\n"

        result += f"\nВсего активных турниров: {len(active)}"

        bot.send_message(message.chat.id, result)

    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка: {str(e)[:800]}")


@bot.message_handler(commands=["scan"])
def scan(message):
    bot.send_message(
        message.chat.id,
        "📡 BET RADAR проверяет ближайшие события и коэффициенты..."
    )

    try:
        response = requests.get(
            f"{API_URL}/sports/upcoming/odds",
            headers={"x-api-key": ODDS_KEY},
            params={
                "regions": "eu",
                "markets": "h2h",
                "oddsFormat": "decimal",
                "dateFormat": "iso"
            },
            timeout=30
        )

        if response.status_code != 200:
            bot.send_message(
                message.chat.id,
                f"Ошибка API: {response.status_code}\n{response.text[:1000]}"
            )
            return

        events = response.json()

        remaining = response.headers.get("x-requests-remaining", "неизвестно")

        if not events:
            bot.send_message(
                message.chat.id,
                "Пока нет доступных событий с коэффициентами."
            )
            return

        result = "📊 BET RADAR — РЕЗУЛЬТАТ СКАНИРОВАНИЯ\n\n"

        for event in events[:8]:
            home = event.get("home_team", "?")
            away = event.get("away_team", "?")

            result += f"⚔️ {home} — {away}\n"

            bookmakers = event.get("bookmakers", [])

            if not bookmakers:
                result += "Коэффициенты не найдены.\n\n"
                continue

            for bookmaker in bookmakers[:3]:
                result += f"\n{bookmaker.get('title', 'Букмекер')}:\n"

                for market in bookmaker.get("markets", []):
                    for outcome in market.get("outcomes", []):
                        name = outcome.get("name", "")
                        price = outcome.get("price", "")
                        result += f"  {name}: {price}\n"

            result += "\n--------------------\n\n"

            if len(result) > 3200:
                bot.send_message(message.chat.id, result)
                result = ""

        if result:
            bot.send_message(message.chat.id, result)

        bot.send_message(
            message.chat.id,
            f"✅ Проверка завершена.\nОсталось запросов API: {remaining}"
        )

    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка сканирования: {str(e)[:800]}")


print("BET RADAR запущен!")
bot.infinity_polling()
