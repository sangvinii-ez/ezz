"""
Модуль подключения и управления базой данных PostgreSQL.
"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import NullPool

from bot.config import settings
from bot.models import User, DailyLog, Conversation


class Database:
    """Управление подключением к базе данных."""
    
    engine = None
    async_session_maker = None
    
    @classmethod
    async def init(cls):
        """Инициализация подключения к БД."""
        cls.engine = create_async_engine(
            settings.database_url,
            echo=False,  # Включить для отладки SQL-запросов
            poolclass=NullPool,
            future=True
        )
        
        cls.async_session_maker = async_sessionmaker(
            cls.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
        
        # Создание таблиц (в production использовать Alembic миграции)
        async with cls.engine.begin() as conn:
            from bot.models.user import Base
            await conn.run_sync(Base.metadata.create_all)
    
    @classmethod
    async def close(cls):
        """Закрытие подключения к БД."""
        if cls.engine:
            await cls.engine.dispose()
    
    @classmethod
    def get_session(cls) -> AsyncSession:
        """Получение сессии для работы с БД."""
        return cls.async_session_maker()
    
    @classmethod
    async def get_user(cls, user_id: int) -> User | None:
        """Получение пользователя по ID."""
        async with cls.get_session() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(User).where(User.id == user_id)
            )
            return result.scalar_one_or_none()
    
    @classmethod
    async def create_user(cls, user_id: int, username: str = None) -> User:
        """Создание нового пользователя."""
        async with cls.get_session() as session:
            user = User(id=user_id, username=username)
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user
    
    @classmethod
    async def update_user(cls, user_id: int, **kwargs) -> User | None:
        """Обновление данных пользователя."""
        async with cls.get_session() as session:
            from sqlalchemy import select, update
            user = await session.get(User, user_id)
            if user:
                for key, value in kwargs.items():
                    setattr(user, key, value)
                await session.commit()
                await session.refresh(user)
            return user
    
    @classmethod
    async def create_log(cls, user_id: int, checkin_type: str, **kwargs) -> DailyLog:
        """Создание записи лога check-in."""
        async with cls.get_session() as session:
            log = DailyLog(user_id=user_id, checkin_type=checkin_type, **kwargs)
            session.add(log)
            await session.commit()
            await session.refresh(log)
            return log
    
    @classmethod
    async def get_logs(cls, user_id: int, days: int = 7) -> list[DailyLog]:
        """Получение логов пользователя за последние N дней."""
        async with cls.get_session() as session:
            from sqlalchemy import select, func
            from datetime import datetime, timedelta
            
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            result = await session.execute(
                select(DailyLog)
                .where(DailyLog.user_id == user_id)
                .where(DailyLog.logged_at >= cutoff_date)
                .order_by(DailyLog.logged_at.desc())
            )
            return result.scalars().all()
    
    @classmethod
    async def add_conversation_message(
        cls, user_id: int, role: str, content: str
    ) -> Conversation:
        """Добавление сообщения в историю диалога."""
        async with cls.get_session() as session:
            message = Conversation(user_id=user_id, role=role, content=content)
            session.add(message)
            await session.commit()
            await session.refresh(message)
            return message
    
    @classmethod
    async def get_conversation_history(
        cls, user_id: int, limit: int = 10
    ) -> list[Conversation]:
        """Получение последних сообщений диалога."""
        async with cls.get_session() as session:
            from sqlalchemy import select
            
            result = await session.execute(
                select(Conversation)
                .where(Conversation.user_id == user_id)
                .order_by(Conversation.created_at.desc())
                .limit(limit)
            )
            return list(reversed(result.scalars().all()))


# Глобальный экземпляр
db = Database()
