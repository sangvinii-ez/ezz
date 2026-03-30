"""
Конфигурация приложения через Pydantic Settings.
Все секреты читаются из переменных окружения.
"""

from pydantic_settings import BaseSettings
from pydantic import Field, HttpUrl


class Settings(BaseSettings):
    """Настройки приложения."""
    
    # Telegram
    telegram_bot_token: str = Field(..., description="Telegram Bot API Token")
    
    # База данных PostgreSQL
    database_url: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/lifecoach_db",
        description="PostgreSQL connection URL"
    )
    
    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL"
    )
    
    # Qdrant (векторная БД)
    qdrant_url: str = Field(
        default="http://localhost:6333",
        description="Qdrant vector database URL"
    )
    qdrant_api_key: str | None = Field(
        default=None,
        description="Qdrant API key (optional for self-hosted)"
    )
    
    # LLM Provider (Anthropic Claude)
    anthropic_api_key: str = Field(..., description="Anthropic API Key")
    
    # OpenAI (для эмбеддингов)
    openai_api_key: str = Field(..., description="OpenAI API Key")
    
    # Timezone по умолчанию
    default_timezone: str = Field(
        default="Europe/Moscow",
        description="Default timezone for users"
    )
    
    # Sentry (опционально)
    sentry_dsn: str | None = Field(
        default=None,
        description="Sentry DSN for error tracking"
    )
    
    # Лимиты
    max_llm_requests_per_day: int = Field(
        default=20,
        description="Maximum LLM requests per user per day"
    )
    conversation_history_limit: int = Field(
        default=10,
        description="Number of messages to keep in conversation history"
    )
    
    # Коллекции Qdrant
    qdrant_knowledge_collection: str = "knowledge_base"
    qdrant_memories_collection: str = "user_memories"
    
    # Embedding модель
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536
    
    class Config:
        env_file = ".env"
        env_prefix = ""
        case_sensitive = False


# Глобальный экземпляр настроек
settings = Settings()
