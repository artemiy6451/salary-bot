import datetime
from telebot import types
from config import ALLOWED_USERS

def generate_time_markup():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    button1 = types.KeyboardButton('8:00')
    button2 = types.KeyboardButton('20:00')
    markup.add(button1, button2)
    return markup

def generate_collections_markup():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    button1 = types.KeyboardButton('0')
    markup.add(button1)
    return markup


def register_commands(bot):
    user_data = {}

    @bot.message_handler(commands=['report'])
    def report(message):
        user_data[message.chat.id] = {}
        if message.from_user.id in ALLOWED_USERS.keys():
            user_data[message.chat.id]["name"] = ALLOWED_USERS[message.from_user.id]
        
        bot.send_message(message.chat.id, "Когда началась смена?", reply_markup=generate_time_markup())
        bot.register_next_step_handler(message, get_time_start)

    def get_time_start(message):
        user_data[message.chat.id]['time_start'] = message.text
        bot.send_message(message.chat.id, "Когда закончилась смена?")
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

        bot.send_message(message.chat.id, "Нал на начало смены (например, 1000):", reply_markup=types.ReplyKeyboardRemove())
        bot.register_next_step_handler(message, get_old_cash)

    def get_old_cash(message):
        try:
            user_data[message.chat.id]['old_cash'] = int(message.text)
            bot.send_message(message.chat.id, "Нал на конец смены (в кассе):")
            bot.register_next_step_handler(message, get_new_cash)
        except ValueError:
            bot.send_message(message.chat.id, "Пожалуйста, введите число.")
            bot.register_next_step_handler(message, get_old_cash)

    def get_new_cash(message):
        try:
            user_data[message.chat.id]['new_cash'] = int(message.text)
            bot.send_message(message.chat.id, "Сумма на карте:")
            bot.register_next_step_handler(message, get_card_money)
        except ValueError:
            bot.send_message(message.chat.id, "Пожалуйста, введите число.")
            bot.register_next_step_handler(message, get_new_cash)


    def get_card_money(message):
        try:
            user_data[message.chat.id]['card_money'] = int(message.text)
            bot.send_message(message.chat.id, "Сумма инкасации:", reply_markup=generate_collections_markup())
            bot.register_next_step_handler(message, get_collections)
        except ValueError:
            bot.send_message(message.chat.id, "Пожалуйста, введите число.")
            bot.register_next_step_handler(message, get_card_money)

    def get_collections(message):
        try:
            user_data[message.chat.id]['collections'] = int(message.text)
            bot.send_message(message.chat.id, "Отправь фото отчета из Gizmo.", reply_markup=types.ReplyKeyboardRemove())
            bot.register_next_step_handler(message, get_gizmo_photo)
        except ValueError:
            bot.send_message(message.chat.id, "Пожалуйста, введите число.")
            bot.register_next_step_handler(message, get_collections)

    def get_gizmo_photo(message):
        if message.content_type == 'photo':
            # Сохраняем файл
            file_info = bot.get_file(message.photo[-1].file_id)
            downloaded_file = bot.download_file(file_info.file_path)
            user_data[message.chat.id]['gizmo_photo'] = downloaded_file
            
            # Формирование итогового шаблона
            collections = user_data[message.chat.id]['collections']
            print(collections)
            old_cash = user_data[message.chat.id]['old_cash'] - collections
            print(old_cash)
            new_cash = user_data[message.chat.id]['new_cash']
            print(new_cash)
            card_money = user_data[message.chat.id]['card_money']
            working_total = new_cash - old_cash + card_money
            print(working_total)
            percentage = int(working_total * 0.06)
            
            template = f"""
{user_data[message.chat.id]['time_start']}-{user_data[message.chat.id]['time_end']}
{user_data[message.chat.id]['name']}
{user_data[message.chat.id]['date']}
Касса: {working_total}
Нал: {new_cash - old_cash}
Карта: {card_money}
Денег в кассе: {new_cash}
Инкасация: {collections}
Процент: {percentage}"""

            bot.send_message(message.chat.id, "Вот твой отчёт:", reply_markup=types.ReplyKeyboardRemove())
            
            # Отправка фото
            bot.send_photo(message.chat.id, user_data[message.chat.id]['gizmo_photo'], caption=template)
            
            # Очистка данных после завершения
            user_data.pop(message.chat.id)
        else:
            bot.send_message(message.chat.id, "Пожалуйста, отправьте фото.")
            bot.register_next_step_handler(message, get_gizmo_photo)

