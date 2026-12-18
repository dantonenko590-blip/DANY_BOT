
import os
import json
import urllib.request
import urllib.parse
from flask import Flask, request, jsonify

app = Flask(__name__)

TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_URL = os.environ["WEBHOOK_URL"]

API = f"https://api.telegram.org/bot{TOKEN}/"

states = {}

def telegram(method, data):
    url = API + method
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body)

    with urllib.request.urlopen(req, timeout=20) as response:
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

    telegram("sendMessage", data)

def menu(chat_id):
    keyboard = [
        ["📝 Реклама", "🛍 Описание товара"],
        ["💡 Бизнес-идеи", "📢 Telegram-пост"],
        ["ℹ️ О боте"]
    ]

    send(
        chat_id,
        "Привет! Это DANY BOT 🤖\n\n"
        "Твой помощник для создания текстов и идей.\n"
        "Выбери функцию:",
        keyboard
    )

def handle(chat_id, message):
    if message == "/start":
        states.pop(chat_id, None)
        menu(chat_id)
        return

    if message == "ℹ️ О боте":
        send(chat_id, "DANY BOT — помощник для создания контента.")
        return

    if message == "💡 Бизнес-идеи":
        send(
            chat_id,
            "💡 Идеи небольших проектов:\n\n"
            "1. Написание рекламных текстов.\n"
            "2. Оформление Telegram-каналов.\n"
            "3. Описания товаров.\n"
            "4. Контент-планы.\n"
            "5. Создание объявлений."
        )
        return

    options = {
        "📝 Реклама": "ad",
        "🛍 Описание товара": "product",
        "📢 Telegram-пост": "post"
    }

    if message in options:
        states[chat_id] = options[message]
        send(chat_id, "Напиши название товара или тему:")
        return

    if chat_id in states:
        kind = states.pop(chat_id)

        if kind == "ad":
            result = (
                f"📢 РЕКЛАМА\n\n"
                f"Представляем: {message}!\n"
                "Узнайте больше о преимуществах предложения.\n"
                "Свяжитесь с продавцом для подробностей."
            )
        elif kind == "product":
            result = (
                f"🛍 ОПИСАНИЕ ТОВАРА\n\n"
                f"{message}\n\n"
                "Практичный выбор для повседневных задач.\n"
                "Уточните характеристики и наличие у продавца."
            )
        else:
            result = (
                f"📢 ПОСТ\n\n"
                f"Сегодня поговорим о теме: {message}\n\n"
                "Делитесь своим мнением в комментариях!"
            )

        send(chat_id, result)
        return

    send(chat_id, "Напиши /start, чтобы открыть меню.")

@app.route("/", methods=["GET"])
def home():
    return "DANY BOT is running!", 200

@app.route("/webhook", methods=["POST"])
def webhook():
    update = request.get_json(silent=True) or {}

    message = update.get("message", {})
    chat = message.get("chat", {})
    chat_id = chat.get("id")
    text = message.get("text", "")

    if chat_id and text:
        try:
            handle(chat_id, text)
        except Exception as error:
            print("Bot error:", error)

    return jsonify({"ok": True})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    telegram("setWebhook", {
        "url": WEBHOOK_URL.rstrip("/") + "/webhook"
    })

    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
