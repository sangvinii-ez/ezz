"""
Обработчик команды /start.
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка команды /start."""
    
    user = update.effective_user
    
    welcome_message = (
        f"👋 Привет, {user.first_name}!\n\n"
        "Я твой личный AI-коуч. Буду помогать отслеживать энергию, "
        "сон и продуктивность — и объяснять, что влияет на что.\n\n"
        "✨ <b>Что я умею:</b>\n"
        "• Ежедневные check-in (утро/день/вечер)\n"
        "• Персонализированные советы на основе твоих данных\n"
        "• Еженедельные отчёты с инсайтами\n"
        "• Анализ корреляций между сном, питанием и продуктивностью\n\n"
        "⏱ Онбординг займёт ~3 минуты. Поехали?"
    )
    
    keyboard = [
        [InlineKeyboardButton("✅ Да, погнали!", callback_data="onboarding_start")],
        [InlineKeyboardButton("⏳ Позже", callback_data="onboarding_later")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        welcome_message,
        reply_markup=reply_markup,
        parse_mode="HTML"
    )


# Экспорт хендлера
start_handler = CommandHandler("start", start_command)
