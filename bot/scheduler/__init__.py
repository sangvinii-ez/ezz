"""
Планировщик задач для check-in уведомлений.
Использует APScheduler через встроенный JobQueue python-telegram-bot.
"""

from datetime import datetime, time, timedelta
import pytz

from bot.config import settings


async def setup_schedulers(job_queue):
    """Настройка глобальных планировщиков."""
    
    # Еженедельный отчёт - воскресенье 19:00
    job_queue.run_weekly(
        send_weekly_report,
        time=time(hour=19, minute=0),
        weekday=6,  # Воскресенье
        name="weekly_report"
    )


async def schedule_user_checkins(user, job_queue):
    """Настройка индивидуальных check-in уведомлений для пользователя."""
    
    if not user or not user.wake_time or not user.sleep_time:
        return
    
    tz = pytz.timezone(user.timezone or settings.default_timezone)
    
    # Парсинг времени
    wake_parts = str(user.wake_time).split(":")
    sleep_parts = str(user.sleep_time).split(":")
    
    wake_time = time(hour=int(wake_parts[0]), minute=int(wake_parts[1]))
    sleep_time = time(hour=int(sleep_parts[0]), minute=int(sleep_parts[1]))
    
    # Утренний check-in (через 5 минут после подъёма)
    morning_minute = wake_time.minute + 5
    morning_hour = wake_time.hour
    if morning_minute >= 60:
        morning_hour += 1
        morning_minute -= 60
    
    job_queue.run_daily(
        send_morning_checkin_job,
        time=time(hour=morning_hour, minute=morning_minute),
        days=tuple(range(7)),
        chat_id=user.id,
        name=f"morning_{user.id}",
        data={"user_id": user.id}
    )
    
    # Дневной check-in (13:00)
    job_queue.run_daily(
        send_afternoon_checkin_job,
        time=time(hour=13, minute=0),
        days=tuple(range(7)),
        chat_id=user.id,
        name=f"afternoon_{user.id}",
        data={"user_id": user.id}
    )
    
    # Вечерний check-in (за 1 час до сна)
    evening_hour = sleep_time.hour - 1
    evening_minute = sleep_time.minute
    if evening_hour < 0:
        evening_hour += 24
    
    job_queue.run_daily(
        send_evening_checkin_job,
        time=time(hour=evening_hour, minute=evening_minute),
        days=tuple(range(7)),
        chat_id=user.id,
        name=f"evening_{user.id}",
        data={"user_id": user.id}
    )


async def send_morning_checkin_job(context):
    """Задача утреннего check-in."""
    from telegram.ext import Application
    
    user_id = context.job.data["user_id"]
    app = Application.get_instance()
    
    await app.bot.send_message(
        chat_id=user_id,
        text=(
            "🌅 <b>Доброе утро! Быстрый утренний отчёт</b>\n\n"
            "1. Сколько часов спал?\n"
            "[5 и меньше] [6] [7] [8] [9+]\n\n"
            "2. Как чувствуешь себя прямо сейчас?\n"
            "[😴 Разбит] [😐 Нормально] [😊 Хорошо] [⚡ Заряжен]\n\n"
            "3. Главная задача на сегодня (одним предложением)?"
        ),
        parse_mode="HTML"
    )


async def send_afternoon_checkin_job(context):
    """Задача дневного check-in."""
    from telegram.ext import Application
    
    user_id = context.job.data["user_id"]
    app = Application.get_instance()
    
    await app.bot.send_message(
        chat_id=user_id,
        text=(
            "☀️ <b>Экватор дня! Пара вопросов</b>\n\n"
            "1. Выпил воды с утра (стаканы, ~250мл)?\n"
            "[1-2] [3-4] [5-6] [7+]\n\n"
            "2. Насколько продуктивно прошло утро? (1-5)\n"
            "[1] [2] [3] [4] [5]\n\n"
            "3. Главная задача выполнена?\n"
            "[Да ✅] [В процессе 🔄] [Нет, застрял 🚫]"
        ),
        parse_mode="HTML"
    )


async def send_evening_checkin_job(context):
    """Задача вечернего check-in."""
    from telegram.ext import Application
    
    user_id = context.job.data["user_id"]
    app = Application.get_instance()
    
    await app.bot.send_message(
        chat_id=user_id,
        text=(
            "🌙 <b>Вечерний итог дня</b>\n\n"
            "1. Уровень стресса сегодня?\n"
            "[😤 Высокий] [😑 Средний] [😌 Низкий]\n\n"
            "2. Ты занимался физической активностью?\n"
            "[Нет] [Лёгкая (прогулка)] [Средняя (30+ мин)] [Интенсивная]\n\n"
            "3. Оцени день в целом (1-10)\n\n"
            "4. Одно слово о сегодняшнем дне?"
        ),
        parse_mode="HTML"
    )


async def send_weekly_report(context):
    """Задача еженедельного отчёта."""
    from bot.database import Database
    from bot.services.analytics import aggregate_stats
    from bot.services.llm_service import LLMService
    from telegram.ext import Application
    
    app = Application.get_instance()
    
    # Получаем всех пользователей с завершённым онбордингом
    # В реальной реализации нужен метод get_all_users
    # Для MVP отправляем только активным пользователям
    
    # Здесь должна быть логика получения всех пользователей
    # и генерации персонализированных отчётов
    pass
