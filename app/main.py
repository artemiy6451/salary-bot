import telebot
from commands import report, bill
from time import sleep

# Ваш токен
TOKEN = '7382989998:AAH4rfawWIEdQtM77Yx7CNWkgjS_RF5Jvnc'
bot = telebot.TeleBot(TOKEN)

report.register_commands(bot)
bill.register_commands(bot)

if __name__ == '__main__':
    while True:
        try:
            bot.polling(none_stop=True)
        except Exception: 
            sleep(0.3)
