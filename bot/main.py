"""
Точка входа приложения.
Инициализация бота, базы данных и планировщика задач.
"""

import logging
import asyncio
from telegram.ext import ApplicationBuilder
from telegram.constants import ParseMode

from bot.config import settings
from bot.database import Database
from bot.handlers import setup_handlers
from bot.scheduler import setup_schedulers

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=[
        logging.FileHandler("logs/bot.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


async def post_init(application):
    """Инициализация после запуска бота."""
    logger.info("Бот запущен! Инициализация базы данных и планировщика...")
    
    # Инициализация БД
    await Database.init()
    logger.info("База данных подключена")
    
    # Настройка обработчиков команд
    setup_handlers(application)
    logger.info("Обработчики команд настроены")
    
    # Настройка планировщика задач (check-in уведомления)
    await setup_schedulers(application.job_queue)
    logger.info("Планировщик задач настроен")
    
    logger.info("=" * 50)
    logger.info("Бот полностью готов к работе!")
    logger.info("=" * 50)


async def shutdown(application):
    """Очистка при остановке бота."""
    logger.info("Остановка бота...")
    await Database.close()
    logger.info("Соединение с БД закрыто")


def main():
    """Запуск бота."""
    logger.info("Запуск AI Life-Coach Bot v0.1.0")
    logger.info(f"Timezone по умолчанию: {settings.default_timezone}")
    
    # Создание приложения
    application = ApplicationBuilder().token(settings.telegram_bot_token).build()
    
    # Настройка режима парсинга
    application.bot.defaults = application.bot.defaults._replace(
        parse_mode=ParseMode.HTML
    )
    
    # Регистрация хуков жизненного цикла
    application.post_init = post_init
    application.post_shutdown = shutdown
    
    # Запуск поллинга
    logger.info("Запуск polling...")
    application.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()
