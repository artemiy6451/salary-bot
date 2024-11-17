import telebot
from commands import report
from time import sleep
from config import TOKEN

# Ваш токен
bot = telebot.TeleBot(TOKEN)

report.register_commands(bot)

if __name__ == '__main__':
    while True:
        try:
            bot.polling(none_stop=True)
        except Exception: 
            sleep(0.3)
