import json
import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv

LANG_FILE = "data/languages.json"
load_dotenv() # Загрузка переменных из .env файла
TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

def load_languages():
    """
    Загружает языки пользователей из файла
    """
    if not os.path.exists(LANG_FILE):
        return {}

    with open(LANG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_languages(data: dict):
    """
    Сохраняет языки пользователей в файл
    """
    with open(LANG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# 🧠 Хранилище языков пользователей (пока в памяти)
user_language = load_languages()



@dp.message(lambda message: message.text in [
    "ℹ️ Информация",
    "ℹ️ Information",
    "ℹ️ Ақпарат"
])
async def info_button_handler(message: types.Message):
    lang = user_language.get(message.from_user.id, "RU")

    if lang == "KZ":
        text = (
            "🆔 Мемлекеттік лицензия нөмірі: 0001170 (08.04.2008)\n"
            "📍 Мекенжай: Алматы қ., Жароков 188 к-сі\n"
            "🕘 Жұмыс уақыты: Дс–Сб 9:00–22:00\n"
            "📞 Телефон: +7 701 744 1360\n"
            "✉️ Электрондық пошта: dgala72@mail.ru\n"
        )
    elif lang == "EN":
        text = (
            "🆔 State License Number: 0001170 (08.04.2008)\n"
            "📍 Address: Almaty, Zharokova 188\n"
            "🕘 Working hours: Mon–Sat 9:00–122:00\n"
            "📞 Phone: +7 701 744 1360\n"
            "✉️ Email: dgala72@mail.ru\n"
        )
    else:
        text = (
            "🆔 Номер государственной лицензии: 0001170 (08.04.2008)\n"
            "📍 Адрес: Алматы, ул. Жарокова, 188\n"
            "🕘 График: Пн–Сб 9:00–22:00\n"
            "📞 Телефон: +7 701 744 1360\n"
            "✉️ Почта: dgala72@mail.ru\n"
        )

    await message.answer(text)


def language_keyboard():
    """
    Клавиатура выбора языка
    """
    keyboard = [
        [types.KeyboardButton(text="🇰🇿 Қазақша")],
        [types.KeyboardButton(text="🇷🇺 Русский")],
        [types.KeyboardButton(text="🇬🇧 English")]
    ]
    return types.ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )


def main_menu_keyboard(lang: str):
    """
    Главное меню в зависимости от языка
    """
    if lang == "KZ":
        buttons = [
            ["ℹ️ Ақпарат"],
            ["📋 Қызметтер"],
            ["📅 Қабылдауға жазылу"]
        ]
    elif lang == "EN":
        buttons = [
            ["ℹ️ Information"],
            ["📋 Services"],
            ["📅 Book an appointment"]
        ]
    else:  # RU common
        buttons = [
            ["ℹ️ Информация"],
            ["📋 Услуги"],
            ["📅 Записаться на приём"]
        ]

    return types.ReplyKeyboardMarkup(
        keyboard=[[types.KeyboardButton(text=b)] for row in buttons for b in row],
        resize_keyboard=True
    )


@dp.message(Command("start"))
async def start_handler(message: types.Message):
    """
    Telegram САМ показывает кнопку Start.
    После нажатия — выбор языка.
    """
    await message.answer(
        "Выберите язык / Тілді таңдаңыз / Choose language",
        reply_markup=language_keyboard()
    )


@dp.message(lambda message: message.text in ["🇰🇿 Қазақша", "🇷🇺 Русский", "🇬🇧 English"])
async def language_handler(message: types.Message):
    """
    Обработка выбора языка
    """
    if message.text.startswith("🇰🇿"):
        lang = "KZ"
        greeting = "Қош келдіңіз! 👋"
    elif message.text.startswith("🇬🇧"):
        lang = "EN"
        greeting = "Welcome! 👋"
    else:
        lang = "RU"
        greeting = "Добро пожаловать! 👋"

    # 🧠 сохраняем язык пользователя В ПАМЯТИ
    user_language[message.from_user.id] = lang

    # 💾 СОХРАНЯЕМ В ФАЙЛ (ВОТ ЭТОГО НЕ ХВАТАЛО)
    save_languages(user_language)

    await message.answer(
        greeting,
        reply_markup=main_menu_keyboard(lang)
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())