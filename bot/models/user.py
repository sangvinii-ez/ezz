"""
Модель пользователя PostgreSQL.
"""

from datetime import datetime
from sqlalchemy import Column, BigInteger, String, SmallInteger, Time, Boolean, DateTime, Numeric
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class User(Base):
    """Профиль пользователя."""
    
    __tablename__ = "users"
    
    id = Column(BigInteger, primary_key=True)  # Telegram user_id
    username = Column(String(64), nullable=True)
    age = Column(SmallInteger, nullable=True)
    weight_kg = Column(Numeric(5, 1), nullable=True)
    wake_time = Column(Time, nullable=True)
    sleep_time = Column(Time, nullable=True)
    work_schedule = Column(String(32), nullable=True)  # 'office', 'remote', 'shifts', 'student'
    primary_goal = Column(String(32), nullable=True)  # 'energy', 'weight', 'productivity', 'stress'
    timezone = Column(String(64), default="UTC")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    onboarding_done = Column(Boolean, default=False)
    
    def to_dict(self) -> dict:
        """Конвертация в словарь для LLM контекста."""
        return {
            "id": self.id,
            "username": self.username,
            "age": self.age,
            "weight": float(self.weight_kg) if self.weight_kg else None,
            "wake_time": str(self.wake_time) if self.wake_time else None,
            "sleep_time": str(self.sleep_time) if self.sleep_time else None,
            "work_schedule": self.work_schedule,
            "primary_goal": self.primary_goal,
            "timezone": self.timezone,
            "onboarding_done": self.onboarding_done
        }
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, username={self.username})>"
