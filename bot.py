
import os
import json
import time
import urllib.request
import urllib.parse

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("Не найден BOT_TOKEN в переменных окружения")

API = f"https://api.telegram.org/bot{TOKEN}/"

users = set()
states = {}

def request(method, data=None):
    url = API + method
    payload = urllib.parse.urlencode(data or {}).encode()
    req = urllib.request.Request(url, data=payload)
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.loads(response.read().decode())

def send(chat_id, text, keyboard=None):
    data = {
        "chat_id": chat_id,
        "text": text
    }
    if keyboard:
        data["reply_markup"] = json.dumps({
            "keyboard": keyboard,
            "resize_keyboard": True
        })
    request("sendMessage", data)

def menu(chat_id):
    keyboard = [
        ["📝 Рекламный текст", "🛍 Описание товара"],
        ["💡 Бизнес-идеи", "📢 Пост для Telegram"],
        ["ℹ️ О боте"]
    ]
    send(
        chat_id,
        "Привет! Я DANY BOT 🤖\n\n"
        "Помогаю создавать тексты и идеи.\n"
        "Выбери нужную функцию:",
        keyboard
    )

def generate_text(kind, user_text):
    if kind == "ad":
        return (
            "📢 Рекламный текст\n\n"
            f"Представляем: {user_text}!\n"
            "Узнайте больше о предложении и его преимуществах.\n"
            "Свяжитесь с продавцом для подробностей."
        )

    if kind == "product":
        return (
            "🛍 Описание товара\n\n"
            f"{user_text}\n\n"
            "Практичный выбор для тех, кто ценит "
            "удобство и качество.\n"
            "Уточните характеристики и наличие у продавца."
        )

    if kind == "post":
        return (
            "📢 Пост для Telegram\n\n"
            f"Сегодня рассказываем о теме: {user_text}\n\n"
            "Поделитесь своим мнением в комментариях!"
        )

    return "Неизвестная функция."

def handle(chat_id, text):
    if text == "/start":
        menu(chat_id)
        return

    if text == "ℹ️ О боте":
        send(
            chat_id,
            "DANY BOT — помощник для создания "
            "рекламы, описаний товаров и идей.\n\n"
            "Проект находится в разработке."
        )
        return

    options = {
        "📝 Рекламный текст": "ad",
        "🛍 Описание товара": "product",
        "📢 Пост для Telegram": "post"
    }

    if text in options:
        states[chat_id] = options[text]
        send(chat_id, "Напиши тему или название товара:")
        return

    if text == "💡 Бизнес-идеи":
        send(
            chat_id,
            "💡 Идеи небольших проектов:\n\n"
            "1. Создание рекламных текстов.\n"
            "2. Оформление Telegram-каналов.\n"
            "3. Написание описаний товаров.\n"
            "4. Создание контент-планов.\n"
            "5. Помощь с объявлениями."
        )
        return

    if chat_id in states:
        kind = states.pop(chat_id)
        result = generate_text(kind, text)
        send(chat_id, result)
        send(chat_id, "Можешь выбрать следующую функцию:")
        return

    send(chat_id, "Выбери функцию в меню или напиши /start.")

def main():
    print("DANY BOT запущен!")

    offset = 0

    while True:
        try:
            updates = request("getUpdates", {
                "offset": offset,
                "timeout": 30
            })

            for update in updates.get("result", []):
                offset = update["update_id"] + 1

                message = update.get("message")
                if not message:
                    continue

                chat_id = message["chat"]["id"]
                text = message.get("text", "")

                users.add(chat_id)

                if text:
                    handle(chat_id, text)

        except Exception as error:
            print("Ошибка:", error)
            time.sleep(5)

if __name__ == "__main__":
    main()
