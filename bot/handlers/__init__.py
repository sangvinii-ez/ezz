"""
Обработчики Telegram сообщений и команд.
"""

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters
)

from bot.handlers.start import start_handler
from bot.handlers.onboarding import onboarding_handler


def setup_handlers(application: Application):
    """Настройка всех обработчиков приложения."""
    
    # Обработчик команды /start и онбординга
    application.add_handler(onboarding_handler)
    
    # Команда /help
    async def help_command(update, context):
        await update.message.reply_text(
            "📚 <b>Справка по боту</b>\n\n"
            "🔹 <code>/start</code> - Начать онбординг\n"
            "🔹 <code>/profile</code> - Мой профиль\n"
            "🔹 <code>/stats</code> - Статистика за неделю\n"
            "🔹 <code>/coach</code> - Режим коучинга\n"
            "🔹 <code>/pause</code> - Пауза уведомлений\n"
            "🔹 <code>/resume</code> - Возобновить уведомления\n"
            "🔹 <code>/reset</code> - Сброс данных\n\n"
            "Я твой личный AI-коуч. Задавай вопросы о продуктивности, "
            "сне, питании — и получай персонализированные советы!"
        )
    
    application.add_handler(CommandHandler("help", help_command))
    
    # Команда /profile
    async def profile_command(update, context):
        from bot.database import Database
        
        user_id = update.effective_user.id
        user = await Database.get_user(user_id)
        
        if not user or not user.onboarding_done:
            await update.message.reply_text(
                "⚠️ Вы ещё не прошли онбординг.\n"
                "Используйте /start для начала."
            )
            return
        
        profile_text = (
            f"👤 <b>Ваш профиль</b>\n\n"
            f"🎂 Возраст: {user.age} лет\n"
            f"⚖️ Вес: {user.weight_kg} кг\n"
            f"🎯 Цель: {user.primary_goal}\n"
            f"📅 График: {user.work_schedule}\n"
            f"🌅 Подъём: {user.wake_time}\n"
            f"🌙 Сон: {user.sleep_time}\n"
            f"🕐 Часовой пояс: {user.timezone}"
        )
        await update.message.reply_text(profile_text)
    
    application.add_handler(CommandHandler("profile", profile_command))
    
    # Команда /stats
    async def stats_command(update, context):
        from bot.database import Database
        from bot.services.analytics import aggregate_stats
        
        user_id = update.effective_user.id
        user = await Database.get_user(user_id)
        
        if not user or not user.onboarding_done:
            await update.message.reply_text(
                "⚠️ Вы ещё не прошли онбординг.\n"
                "Используйте /start для начала."
            )
            return
        
        logs = await Database.get_logs(user_id, days=7)
        
        if not logs:
            await update.message.reply_text(
                "📊 Пока нет данных для статистики.\n"
                "Ответьте на check-in вопросы, чтобы начать сбор данных!"
            )
            return
        
        stats = aggregate_stats(logs)
        
        stats_text = (
            f"📊 <b>Ваша неделя</b>\n\n"
            f"💤 Средний сон: {stats['avg_sleep']:.1f} ч\n"
            f"😊 Среднее настроение: {stats['avg_mood']:.1f}/5\n"
            f"⚡ Продуктивность: {stats['avg_productivity']:.1f}/10\n"
            f"💧 Вода: {stats['avg_water']:.1f} стак./день\n"
            f"😤 Дней с высоким стрессом: {stats['high_stress_days']}/7\n"
            f"🏃 Тренировок: {stats['exercise_days']}/7"
        )
        await update.message.reply_text(stats_text)
    
    application.add_handler(CommandHandler("stats", stats_command))
    
    # Обработчик текстовых сообщений (коучинг режим)
    async def handle_text(update, context):
        from bot.database import Database
        from bot.services.llm_service import LLMService
        
        user_id = update.effective_user.id
        message_text = update.message.text
        
        # Проверка наличия пользователя
        user = await Database.get_user(user_id)
        if not user:
            user = await Database.create_user(user_id, update.effective_user.username)
        
        # Сохранение сообщения пользователя
        await Database.add_conversation_message(user_id, "user", message_text)
        
        # Отправка действия "печатает..."
        await update.message.chat.send_action(action="typing")
        
        # Получение ответа от LLM
        llm = LLMService()
        response = await llm.get_response(user_id, message_text)
        
        # Сохранение ответа
        await Database.add_conversation_message(user_id, "assistant", response)
        
        # Отправка ответа
        await update.message.reply_text(response, parse_mode="HTML")
    
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text)
    )
