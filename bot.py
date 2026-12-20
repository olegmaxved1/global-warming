import telebot
from main import weather
bot = telebot.TeleBot("")

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, f"""Привет! Я твой telegram бот.{bot.get_me().first_name}
/hello, информация обо мне, """)

@bot.message_handler(commands=["weather"])
def weather(message):
    city = message.text.split(maxsplit = 1)
    if len(city) < 2:
        bot.send_message(message.chat.id, "Вы неправильно указали запрос.пример:/weather Москва")
        return
    city = city[1]
    result = weather(city)
    bot.send_message(message.chat.id, f"Погода в {city}:{result}")

bot.polling()