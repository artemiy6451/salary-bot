def register_commands(bot):
    user_data = {}

    @bot.message_handler(commands=['bill'])
    def bill(message):
        user_data[message.chat.id] = {}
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
            # Формирование итогового шаблона
            old_cash = user_data[message.chat.id]['old_cash']
            new_cash_with_coins = user_data[message.chat.id]['new_cash_with_coins']
            money_in_bank = user_data[message.chat.id]['money_in_bank']
            working_total = new_cash_with_coins - old_cash + money_in_bank
            percentage = int(working_total * 0.05)
            
            template = f"""
Касса: {working_total}
Нал: {new_cash_with_coins - old_cash}
Карта: {money_in_bank}
Денег в кассе: {new_cash_with_coins}
Процент: {percentage}"""

            bot.send_message(message.chat.id, f"Вот ваша смена:\n{template}")
        except ValueError:
            bot.send_message(message.chat.id, "Пожалуйста, введите число.")
            bot.register_next_step_handler(message, get_money_in_bank)

