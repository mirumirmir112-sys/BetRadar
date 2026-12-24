
import os
import telebot

TOKEN = os.environ.get("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(
        message,
        "🔥 BET RADAR запущен!\n\n"
        "Я буду помогать отслеживать спортивные рынки.\n\n"
        "Команды:\n"
        "/help — помощь\n"
        "/status — статус бота"
    )

@bot.message_handler(commands=['help'])
def help_command(message):
    bot.reply_to(message, "BET RADAR готов к настройке аналитики.")

@bot.message_handler(commands=['status'])
def status(message):
    bot.reply_to(message, "🟢 Бот работает и принимает сообщения.")

print("BET RADAR запущен!")
bot.infinity_polling()
