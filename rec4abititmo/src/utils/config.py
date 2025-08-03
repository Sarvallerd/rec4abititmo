import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# Telegram Bot конфигурация
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


# URLs программ
PROGRAM_URLS = {
    "ai": "https://abit.itmo.ru/program/master/ai",
    "ai_product": "https://abit.itmo.ru/program/master/ai_product"
}

# Пути к файлам данных
DATA_DIR = "rec4abititmo/src/data"
PROGRAMS_DATA_FILE = os.path.join(DATA_DIR, "programs.json")

# Настройки парсинга
PARSING_DELAY = 1  # секунды между запросами
REQUEST_TIMEOUT = 30  # секунды таймаут для запросов

# Настройки бота
MAX_MESSAGE_LENGTH = 4096
MAX_HISTORY_LENGTH = 10 