"""
Обработчик многошагового онбординга.
Использует ConversationHandler для последовательного сбора данных.
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters
)

from bot.database import Database


# Состояния онбординга
(
    ONBOARDING_START,
    ASK_AGE,
    ASK_WEIGHT,
    ASK_GOAL,
    ASK_SCHEDULE,
    ASK_WAKE_TIME,
    ASK_SLEEP_TIME,
    ASK_SATISFACTION,
    ONBOARDING_COMPLETE
) = range(9)


async def onboarding_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало онбординга (callback от кнопки "Да, погнали!")."""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        "🎉 Отлично! Начнём создание твоего профиля.\n\n"
        "<b>Шаг 1/8: Сколько тебе лет?</b>\n"
        "(введите число от 10 до 100)"
    )
    
    return ASK_AGE


async def handle_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка возраста."""
    try:
        age = int(update.message.text.strip())
        
        if not 10 <= age <= 100:
            await update.message.reply_text(
                "⚠️ Пожалуйста, введите возраст от 10 до 100 лет."
            )
            return ASK_AGE
        
        context.user_data["age"] = age
        
        await update.message.reply_text(
            f"✓ Возраст: {age} лет\n\n"
            "<b>Шаг 2/8: Твой вес в килограммах?</b>\n"
        "(введите число от 30 до 300)"
        )
        
        return ASK_WEIGHT
        
    except ValueError:
        await update.message.reply_text(
            "⚠️ Пожалуйста, введите число (например: 75)"
        )
        return ASK_AGE


async def handle_weight(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка веса."""
    try:
        weight = float(update.message.text.strip())
        
        if not 30 <= weight <= 300:
            await update.message.reply_text(
                "⚠️ Пожалуйста, введите вес от 30 до 300 кг."
            )
            return ASK_WEIGHT
        
        context.user_data["weight"] = weight
        
        keyboard = [
            [InlineKeyboardButton("💪 Больше энергии", callback_data="goal_energy")],
            [InlineKeyboardButton("🏃 Похудеть", callback_data="goal_weight")],
            [InlineKeyboardButton("📈 Продуктивность", callback_data="goal_productivity")],
            [InlineKeyboardButton("🧘 Снизить стресс", callback_data="goal_stress")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            f"✓ Вес: {weight} кг\n\n"
            "<b>Шаг 3/8: Главная цель на ближайшие 3 месяца?</b>",
            reply_markup=reply_markup
        )
        
        return ASK_GOAL
        
    except ValueError:
        await update.message.reply_text(
            "⚠️ Пожалуйста, введите число (например: 75.5)"
        )
        return ASK_WEIGHT


async def handle_goal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора цели."""
    query = update.callback_query
    await query.answer()
    
    goal_map = {
        "goal_energy": ("Больше энергии", "energy"),
        "goal_weight": ("Похудеть", "weight"),
        "goal_productivity": ("Продуктивность", "productivity"),
        "goal_stress": ("Снизить стресс", "stress")
    }
    
    goal_text, goal_value = goal_map[query.data]
    context.user_data["primary_goal"] = goal_value
    
    keyboard = [
        [InlineKeyboardButton("🏢 Офис (9-18)", callback_data="schedule_office")],
        [InlineKeyboardButton("🏠 Удалёнка", callback_data="schedule_remote")],
        [InlineKeyboardButton("🔄 Смены/нестабильный", callback_data="schedule_shifts")],
        [InlineKeyboardButton("📚 Учусь", callback_data="schedule_student")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        f"✓ Цель: {goal_text}\n\n"
        "<b>Шаг 4/8: Ты работаешь...</b>",
        reply_markup=reply_markup
    )
    
    return ASK_SCHEDULE


async def handle_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора графика работы."""
    query = update.callback_query
    await query.answer()
    
    schedule_map = {
        "schedule_office": ("Офис (9-18)", "office"),
        "schedule_remote": ("Удалёнка", "remote"),
        "schedule_shifts": ("Смены/нестабильный", "shifts"),
        "schedule_student": ("Учусь", "student")
    }
    
    schedule_text, schedule_value = schedule_map[query.data]
    context.user_data["work_schedule"] = schedule_value
    
    await query.edit_message_text(
        f"✓ График: {schedule_text}\n\n"
        "<b>Шаг 5/8: В котором часу обычно просыпаешься?</b>\n"
        "(формат: ЧЧ:ММ, например 07:30 или 7:30)"
    )
    
    return ASK_WAKE_TIME


async def handle_wake_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка времени подъёма."""
    from datetime import datetime
    
    try:
        time_str = update.message.text.strip()
        wake_time = datetime.strptime(time_str, "%H:%M").time()
        
        context.user_data["wake_time"] = wake_time.strftime("%H:%M")
        
        await update.message.reply_text(
            f"✓ Время подъёма: {wake_time.strftime('%H:%M')}\n\n"
            "<b>Шаг 6/8: Во сколько ложишься спать?</b>\n"
            "(формат: ЧЧ:ММ, например 23:00 или 00:30)"
        )
        
        return ASK_SLEEP_TIME
        
    except ValueError:
        await update.message.reply_text(
            "⚠️ Неверный формат времени. Используйте ЧЧ:ММ (например: 07:30)"
        )
        return ASK_WAKE_TIME


async def handle_sleep_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка времени сна."""
    from datetime import datetime
    
    try:
        time_str = update.message.text.strip()
        sleep_time = datetime.strptime(time_str, "%H:%M").time()
        
        context.user_data["sleep_time"] = sleep_time.strftime("%H:%M")
        
        await update.message.reply_text(
            f"✓ Время сна: {sleep_time.strftime('%H:%M')}\n\n"
            "<b>Шаг 7/8: Насколько ты сейчас доволен своей продуктивностью?</b>\n"
            "(введите число от 1 до 10, где 1 — совсем плохо, 10 — отлично)"
        )
        
        return ASK_SATISFACTION
        
    except ValueError:
        await update.message.reply_text(
            "⚠️ Неверный формат времени. Используйте ЧЧ:ММ (например: 23:00)"
        )
        return ASK_SLEEP_TIME


async def handle_satisfaction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка удовлетворённости продуктивностью."""
    try:
        satisfaction = int(update.message.text.strip())
        
        if not 1 <= satisfaction <= 10:
            await update.message.reply_text(
                "⚠️ Пожалуйста, введите число от 1 до 10."
            )
            return ASK_SATISFACTION
        
        context.user_data["satisfaction"] = satisfaction
        
        # Сохранение профиля в БД
        user_id = update.effective_user.id
        await Database.update_user(
            user_id,
            age=context.user_data["age"],
            weight_kg=context.user_data["weight"],
            primary_goal=context.user_data["primary_goal"],
            work_schedule=context.user_data["work_schedule"],
            wake_time=context.user_data["wake_time"],
            sleep_time=context.user_data["sleep_time"],
            onboarding_done=True
        )
        
        # Расчёт продолжительности сна
        wake_parts = context.user_data["wake_time"].split(":")
        sleep_parts = context.user_data["sleep_time"].split(":")
        wake_hours = int(wake_parts[0]) + int(wake_parts[1]) / 60
        sleep_hours = int(sleep_parts[0]) + int(sleep_parts[1]) / 60
        
        sleep_duration = wake_hours - sleep_hours
        if sleep_duration < 0:
            sleep_duration += 24
        
        # Первый совет на основе данных
        advice = ""
        if sleep_duration < 7:
            advice = (
                f"🔍 Первое наблюдение: ты спишь ~{sleep_duration:.1f} часов — "
                "чуть ниже оптимума для твоего возраста (ВОЗ рекомендует 7-9 ч).\n\n"
                "Попробуй ложиться на 30 минут раньше в течение недели и посмотри, "
                "как изменится твоё самочувствие!"
            )
        else:
            advice = (
                f"🔍 Первое наблюдение: ты спишь ~{sleep_duration:.1f} часов — "
                "это в пределах нормы!\n\n"
                "Отличная база для работы над другими аспектами продуктивности."
            )
        
        await update.message.reply_text(
            "🎉 <b>Профиль создан!</b>\n\n"
            f"{advice}\n\n"
            "📅 Завтра утром я пришлю первый check-in в "
            f"{context.user_data['wake_time']}.\n\n"
            "Используй команды:\n"
            "• /profile — просмотр профиля\n"
            "• /stats — статистика за неделю\n"
            "• /help — справка\n\n"
            "Увидимся завтра! 👋"
        )
        
        # Настройка расписания check-in для пользователя
        from bot.scheduler import schedule_user_checkins
        user = await Database.get_user(user_id)
        await schedule_user_checkins(user, None)  # job_queue будет передан из handlers
        
        return ConversationHandler.END
        
    except ValueError:
        await update.message.reply_text(
            "⚠️ Пожалуйста, введите число от 1 до 10."
        )
        return ASK_SATISFACTION


async def onboarding_later(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Пользователь выбрал "Позже"."""
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        "👌 Без проблем! Когда будешь готов — просто напиши /start\n\n"
        "Я всегда здесь, чтобы помочь стать продуктивнее! 💪"
    )
    
    return ConversationHandler.END


async def cancel_onboarding(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмена онбординга."""
    await update.message.reply_text(
        "❌ Онбординг отменён.\n"
        "Напиши /start, когда захочешь начать."
    )
    return ConversationHandler.END


# Создание ConversationHandler для онбординга
onboarding_handler = ConversationHandler(
    entry_points=[
        CallbackQueryHandler(onboarding_start, pattern="^onboarding_start$")
    ],
    states={
        ASK_AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_age)],
        ASK_WEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_weight)],
        ASK_GOAL: [CallbackQueryHandler(handle_goal)],
        ASK_SCHEDULE: [CallbackQueryHandler(handle_schedule)],
        ASK_WAKE_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_wake_time)],
        ASK_SLEEP_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_sleep_time)],
        ASK_SATISFACTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_satisfaction)],
    },
    fallbacks=[
        CallbackQueryHandler(onboarding_later, pattern="^onboarding_later$"),
        CommandHandler("cancel", cancel_onboarding)
    ],
    allow_reentry=False
)
