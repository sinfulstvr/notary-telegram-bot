import json
import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv

LANG_FILE = "data/languages.json"
load_dotenv() # Загрузка переменных из .env файла
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN is not set. Check your .env file")

bot = Bot(token=TOKEN)
dp = Dispatcher()

class LanguageManager:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.user_language = {}

    def load_languages(self): #1
        """
        Загружает языки пользователей из файла
        """
        if not os.path.exists(self.file_path):
            self.user_language = {}
            return 
        with open(self.file_path, "r", encoding="utf-8") as f:
            self.user_language = json.load(f)

    def save_languages(self):  #2
        """
        Сохраняет языки пользователей в файл
        """
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(self.user_language, f, ensure_ascii=False, indent=2)

    # 🧠 Хранилище языков пользователей (пока в памяти)
    def set_language(self, user_id: int, lang: str):
        self.user_language[user_id] = lang #сохранили язык из user_language в lang: str
        self.save_languages() #присвоили пользователю сохраненный язык
        
    def get_language(self, user_id: int):
            return self.user_language.get(user_id, "KZ") # вернули язык пользователя | вернем по умолчанию
     
language_manager = LanguageManager(LANG_FILE)
language_manager.load_languages()


class InfoService:
    def get_info(self, lang: str) -> str:
        """
        Возвращает текст информации в зависимости от языка
        """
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
                "🕘 Working hours: Mon–Sat 9:00–22:00\n"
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
        return text
info_service = InfoService()


class KeyboardFactory:
    def language_keyboard(self):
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
    
    def main_menu(self, lang: str):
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
        else:  # RU
            buttons = [
                ["ℹ️ Информация"],
                ["📋 Услуги"],
                ["📅 Записаться на приём"]
            ]

        keyboard = [[types.KeyboardButton(text=b)] for row in buttons for b in row]

        return types.ReplyKeyboardMarkup(
            keyboard=keyboard,
            resize_keyboard=True
        )
keyboard_factory = KeyboardFactory()


class ServicesService:
    def get_services(self, lang: str) -> str:
        """
        Возвращает текст услуг в зависимости от языка
        """
        if lang == "KZ":
            return (
                "НОТАРИАТТЫҚ ӘРЕКЕТТЕР ЖӘНЕ БАСҚА ҚЫЗМЕТТЕР ҮШІН ТӨЛЕМДЕР, "
                "Көшірмелерді (телнұсқаларды) БЕРГЕН ЖӘНЕ КЕҢЕС БЕРГЕНІ ҮШІН, "
                "2026 жылғы 1 қаңтардан бастап\n\n"
                "MRP — 4 325 теңге"
            )
        elif lang == "EN":
            return (
                "For more information\n"
                "on services, please\n"
                "contact our direct line\n"
                "☎️ +77017441360"
            )
        else:
            return (
                "РАЗМЕРЫ СТАВОК ЗА СОВЕРШЕНИЕ НОТАРИАЛЬНЫХ ДЕЙСТВИЙ И ИНЫХ УСЛУГ, "
                "ЗА ВЫДАЧУ КОПИЙ (ДУБЛИКАТОВ), ОСУЩЕСТВЛЕНИЕ КОНСУЛЬТИРОВАНИЯ "
                "с 01.01.2026 года\n\n"
                "МРП — 4325 тенге"
            )
services_service = ServicesService()
    
class BotHandlers:
    def __init__(self, dp, language_manager, info_service, keyboard_factory, services_service):
        self.dp = dp
        self.language_manager = language_manager
        self.info_service = info_service
        self.keyboard_factory = keyboard_factory
        self.services_service = services_service
        self.register_handlers()

    def register_handlers(self):
        @self.dp.message(Command("start"))
        async def start_handler(message: types.Message):
            """
            Telegram САМ показывает кнопку Start.
            После нажатия — выбор языка.
            """
            await message.answer(
                "Выберите язык / Тілді таңдаңыз / Choose language",
                reply_markup=self.keyboard_factory.language_keyboard()
                )
            
        @self.dp.message(lambda message: message.text in [
            "ℹ️ Информация",
            "ℹ️ Information",
            "ℹ️ Ақпарат"
        ])
        async def info_button_handler(message: types.Message):
            lang = self.language_manager.get_language(message.from_user.id)
            text = self.info_service.get_info(lang)
            await message.answer(text)

        @self.dp.message(lambda message: message.text in [
        "📋 Услуги",
        "📋 Services",
        "📋 Қызметтер"
        ])
        async def services_button_handler(message: types.Message):
            await message.answer_photo(
                types.FSInputFile("data/service1.png")
            )

            await message.answer_photo(
                types.FSInputFile("data/service2.png")
            )

            lang = self.language_manager.get_language(message.from_user.id)
            text = self.services_service.get_services(lang)
            await message.answer(text)

        @self.dp.message(lambda message: message.text in ["🇰🇿 Қазақша", "🇷🇺 Русский", "🇬🇧 English"])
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
            # сохраняем язык пользователя В ПАМЯТИ
            # СОХРАНЯЕМ В ФАЙЛ (ВОТ ЭТОГО НЕ ХВАТАЛО)
            self.language_manager.set_language(message.from_user.id, lang)
    
            await message.answer(
                greeting,
                reply_markup=self.keyboard_factory.main_menu(lang)
            )
handlers = BotHandlers(
    dp,
    language_manager,
    info_service,
    keyboard_factory,
    services_service
)
            
async def main():
    await dp.start_polling(bot)



if __name__ == "__main__":
    asyncio.run(main())