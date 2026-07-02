import telebot
import requests
import time
from telebot import types

# Ваш токен
TOKEN = '8343818749:AAHs0lhz8aDJusaXVI3Z1qt7s1f4DGveKHE'
bot = telebot.TeleBot(TOKEN)

# Функція для отримання ціни та аналізу
def get_crypto_data(message, symbol):
    try:
        # Приводимо до верхнього регістру для коректного запиту API
        symbol = symbol.upper()
        
        url_price = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}USDT"
        data_price = requests.get(url_price).json()
        
        url_24h = f"https://api.binance.com/api/v3/ticker/24hr?symbol={symbol}USDT"
        data_24h = requests.get(url_24h).json()

        if 'price' in data_price and 'priceChangePercent' in data_24h:
            price = float(data_price['price'])
            price_change = float(data_24h['priceChangePercent'])

            # Визначаємо напрямок
            if price_change > 0:
                direction = "🟢 LONG (очікується ріст)"
                tp = price * 1.05
                sl = price * 0.97
            else:
                direction = "🔴 SHORT (очікується падіння)"
                tp = price * 0.95
                sl = price * 1.03

            # Розрахунок ризику (1% від 1000 USDT)
            deposit = 1000 
            risk = 0.01
            position_size = deposit * risk

            response = (f"📈 Ціна {symbol}: {price:.4f} USDT\n"
                        f"📊 Напрямок: {direction}\n\n"
                        f"🎯 Тейк-профіт: {tp:.4f}\n"
                        f"🛑 Стоп-лосс: {sl:.4f}\n"
                        f"💰 Обсяг (1% ризику): {position_size:.2f} USDT")
            
            bot.reply_to(message, response)
        else:
            bot.reply_to(message, "Монету не знайдено. Введіть назву правильно (наприклад: BTC).")
    except Exception:
        bot.reply_to(message, "Помилка при отриманні даних. Спробуйте ще раз.")

# Обробник команди start
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup(row_width=3)
    # Додаємо 6 кнопок у 2 ряди
    buttons = [
        types.InlineKeyboardButton("BTC", callback_data="BTC"),
        types.InlineKeyboardButton("ETH", callback_data="ETH"),
        types.InlineKeyboardButton("SOL", callback_data="SOL"),
        types.InlineKeyboardButton("BNB", callback_data="BNB"),
        types.InlineKeyboardButton("XRP", callback_data="XRP"),
        types.InlineKeyboardButton("ADA", callback_data="ADA")
    ]
    markup.add(*buttons)
    bot.send_message(message.chat.id, "Привіт! Оберіть монету з меню або введіть її назву вручну:", reply_markup=markup)

# Обробка текстових повідомлень
@bot.message_handler(func=lambda m: True)
def handle_text(message):
    get_crypto_data(message, message.text)

# Обробка натискання кнопок
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    get_crypto_data(call.message, call.data)

# Головний цикл з автоперезапуском
print("Бот запущено...")
while True:
    try:
        bot.polling(none_stop=True)
    except Exception as e:
        print(f"Помилка: {e}. Перезапуск через 5 секунд...")
        time.sleep(5)
