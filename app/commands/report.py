import datetime
from telebot.util import quick_markup

markup = quick_markup({
    "Отмена": {"callback_data": "exit"}
}, row_width=2)

def register_commands(bot):
    user_data = {}

    @bot.message_handler(commands=['report'])
    def report(message):
        user_data[message.chat.id] = {}
        bot.send_message(message.chat.id, "Введи своё имя:")
        bot.register_next_step_handler(message, get_name)

    def get_name(message):
        user_data[message.chat.id]['name'] = message.text
        bot.send_message(message.chat.id, "Когда началась смена? (например, 09:00)")
        bot.register_next_step_handler(message, get_time_start)

    def get_time_start(message):
        user_data[message.chat.id]['time_start'] = message.text
        bot.send_message(message.chat.id, "Когда закончилась смена? (например, 18:00)")
        bot.register_next_step_handler(message, get_time_end)

    def get_time_end(message):
        user_data[message.chat.id]['time_end'] = message.text
        time_start = user_data[message.chat.id]['time_start']
        
        # Определение даты на основе времени начала смены
        if time_start.startswith("1") or time_start.startswith("2"):
            date = datetime.datetime.now() - datetime.timedelta(days=1)
            user_data[message.chat.id]['date'] = date.strftime("%d.%m")
        else:
            user_data[message.chat.id]['date'] = datetime.datetime.now().strftime("%d.%m")

        bot.send_message(message.chat.id, "Нал на начало смены (например, 1000):")
        bot.register_next_step_handler(message, get_old_cash)

    def get_old_cash(message):
        try:
            user_data[message.chat.id]['old_cash'] = int(message.text)
            bot.send_message(message.chat.id, "Нал на конец смены (в кассе):")
            bot.register_next_step_handler(message, get_new_cash_with_coins)
        except ValueError:
            bot.send_message(message.chat.id, "Пожалуйста, введите число.")
            bot.register_next_step_handler(message, get_old_cash)

    def get_new_cash_with_coins(message):
        try:
            user_data[message.chat.id]['new_cash_with_coins'] = int(message.text)
            bot.send_message(message.chat.id, "Сумма на карте:")
            bot.register_next_step_handler(message, get_money_in_bank)
        except ValueError:
            bot.send_message(message.chat.id, "Пожалуйста, введите число.")
            bot.register_next_step_handler(message, get_new_cash_with_coins)

    def get_money_in_bank(message):
        try:
            user_data[message.chat.id]['money_in_bank'] = int(message.text)
            bot.send_message(message.chat.id, "Отправь фото отчета из Gizmo.")
            bot.register_next_step_handler(message, get_gizmo_photo)
        except ValueError:
            bot.send_message(message.chat.id, "Пожалуйста, введите число.")
            bot.register_next_step_handler(message, get_money_in_bank)

    def get_gizmo_photo(message):
        if message.content_type == 'photo':
            # Сохраняем файл
            file_info = bot.get_file(message.photo[-1].file_id)
            downloaded_file = bot.download_file(file_info.file_path)
            user_data[message.chat.id]['gizmo_photo'] = downloaded_file
            
            # Формирование итогового шаблона
            old_cash = user_data[message.chat.id]['old_cash']
            new_cash_with_coins = user_data[message.chat.id]['new_cash_with_coins']
            money_in_bank = user_data[message.chat.id]['money_in_bank']
            working_total = new_cash_with_coins - old_cash + money_in_bank
            percentage = int(working_total * 0.05)
            
            template = f"""
{user_data[message.chat.id]['time_start']}-{user_data[message.chat.id]['time_end']}
{user_data[message.chat.id]['name']}
{user_data[message.chat.id]['date']}
Касса: {working_total}
Нал: {new_cash_with_coins - old_cash}
Карта: {money_in_bank}
Денег в кассе: {new_cash_with_coins}
Процент: {percentage}"""

            bot.send_message(message.chat.id, "Вот твой отчёт:")
            
            # Отправка фото
            bot.send_photo(message.chat.id, user_data[message.chat.id]['gizmo_photo'], caption=template)
            
            # Очистка данных после завершения
            user_data.pop(message.chat.id)
        else:
            bot.send_message(message.chat.id, "Пожалуйста, отправьте фото.")
            bot.register_next_step_handler(message, get_gizmo_photo)

