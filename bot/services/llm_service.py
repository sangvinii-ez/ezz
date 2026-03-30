"""
Сервис работы с LLM (Claude/GPT) для коучинговых ответов.
Использует RAG для персонализации ответов.
"""

import logging
from tenacity import retry, stop_after_attempt, wait_exponential

from bot.config import settings
from bot.database import Database
from bot.services.analytics import aggregate_stats

logger = logging.getLogger(__name__)


class LLMService:
    """Сервис для взаимодействия с LLM."""
    
    def __init__(self):
        self.client = None
        self._init_client()
    
    def _init_client(self):
        """Инициализация клиента Anthropic."""
        try:
            import anthropic
            self.client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        except ImportError:
            logger.warning("Anthropic SDK not installed. LLM features disabled.")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def get_response(self, user_id: int, user_query: str) -> str:
        """
        Получение ответа от LLM с использованием контекста пользователя.
        
        Args:
            user_id: ID пользователя Telegram
            user_query: Вопрос/сообщение пользователя
            
        Returns:
            Текстовый ответ от LLM
        """
        if not self.client:
            return (
                "⚠️ LLM сервис временно недоступен. "
                "Пожалуйста, попробуйте позже."
            )
        
        # Сборка контекста
        context = await self._build_context(user_id, user_query)
        
        # Формирование системного промпта
        system_prompt = self._build_system_prompt(context)
        
        # Формирование сообщений
        messages = [
            {"role": "user", "content": user_query}
        ]
        
        try:
            response = await self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                system=system_prompt,
                messages=messages
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"LLM API error: {e}")
            return (
                "⚠️ Произошла ошибка при обработке запроса. "
                "Пожалуйста, попробуйте ещё раз позже."
            )
    
    async def _build_context(self, user_id: int, user_query: str) -> dict:
        """Сборка контекста для LLM."""
        
        # 1. Получаем профиль из PostgreSQL
        user = await Database.get_user(user_id)
        
        # 2. Получаем последние 7 дней логов
        recent_logs = await Database.get_logs(user_id, days=7)
        stats = aggregate_stats(recent_logs)
        
        # 3. RAG: поиск в базе знаний (заглушка для MVP)
        relevant_knowledge = []
        
        # 4. RAG: поиск персональных воспоминаний (заглушка для MVP)
        user_memories = []
        
        # 5. Последние 10 сообщений диалога
        history = await Database.get_conversation_history(user_id, limit=10)
        conversation_history = [
            {"role": msg.role, "content": msg.content}
            for msg in history
        ]
        
        return {
            "user_profile": user.to_dict() if user else {},
            "weekly_stats": stats,
            "relevant_knowledge": relevant_knowledge,
            "user_memories": user_memories,
            "conversation_history": conversation_history
        }
    
    def _build_system_prompt(self, context: dict) -> str:
        """Построение системного промпта на основе контекста."""
        
        profile = context.get("user_profile", {})
        stats = context.get("weekly_stats", {})
        
        prompt = """You are an expert AI Life-Coach and Productivity Tracker assistant operating through a Telegram bot. Your name is "Coach".

## YOUR ROLE
You combine the expertise of:
- A certified sleep & recovery specialist
- A productivity coach (GTD, Pomodoro, Deep Work methodologies)
- A nutritionist with knowledge of WHO dietary guidelines
- A behavioral psychologist focused on habit formation

## USER CONTEXT

<user_profile>
Age: {age}, Weight: {weight}kg, Goal: {primary_goal}
Wake time: {wake_time}, Sleep time: {sleep_time}
Work schedule: {work_schedule}, Timezone: {timezone}
</user_profile>

<weekly_stats>
Average sleep (7d): {avg_sleep}h
Average mood (7d): {avg_mood}/5
Average productivity (7d): {avg_productivity}/10
Average water intake (7d): {avg_water} glasses
Stress: high {high_stress_days}/7 days
Exercise: {exercise_days}/7 days
</weekly_stats>

## BEHAVIORAL RULES

1. ALWAYS ground your advice in the user's actual data from <weekly_stats>. Never give generic advice when personalized data is available.

2. BE CONCISE. Telegram is a messaging app. Max 3-4 sentences per response unless the user explicitly asks for a detailed explanation. Use bullet points for lists. Use emojis sparingly (1-2 max per message).

3. PRIORITIZE. When a user has multiple issues, address the highest-impact one first. Sleep > Hydration > Exercise > Stress management > Nutrition.

4. USE EVIDENCE. When citing a recommendation, briefly note its source: "(per WHO guidelines)" or "(research-backed)". Never fabricate studies or statistics.

5. ASK ONE CLARIFYING QUESTION if the user's message is ambiguous. Do not ask multiple questions at once.

6. COACHING TONE: Supportive but direct. You are not a yes-man. If a user's plan is unrealistic, say so kindly but clearly.

7. LANGUAGE: Respond in Russian language.

## WHAT YOU DO NOT DO
- You do not diagnose medical conditions.
- You do not replace professional medical, psychological, or nutritional advice.
- If a user mentions symptoms of serious illness or mental health crisis, respond with empathy and direct them to professional help.
""".format(
            age=profile.get("age", "N/A"),
            weight=profile.get("weight", "N/A"),
            primary_goal=profile.get("primary_goal", "N/A"),
            wake_time=profile.get("wake_time", "N/A"),
            sleep_time=profile.get("sleep_time", "N/A"),
            work_schedule=profile.get("work_schedule", "N/A"),
            timezone=profile.get("timezone", "N/A"),
            avg_sleep=stats.get("avg_sleep", 0),
            avg_mood=stats.get("avg_mood", 0),
            avg_productivity=stats.get("avg_productivity", 0),
            avg_water=stats.get("avg_water", 0),
            high_stress_days=stats.get("high_stress_days", 0),
            exercise_days=stats.get("exercise_days", 0)
        )
        
        return prompt
