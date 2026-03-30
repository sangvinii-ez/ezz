"""
Модель ежедневных логов (check-in данных).
"""

from datetime import datetime
from sqlalchemy import Column, BigInteger, String, SmallInteger, Boolean, DateTime, Text, Numeric
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class DailyLog(Base):
    """Ежедневный лог check-in."""
    
    __tablename__ = "daily_logs"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)  # Ссылка на users.id
    logged_at = Column(DateTime(timezone=True), server_default=func.now())
    checkin_type = Column(String(16), nullable=False)  # 'morning', 'afternoon', 'evening'
    
    # Утренний check-in
    sleep_hours = Column(Numeric(3, 1), nullable=True)
    mood_score = Column(SmallInteger, nullable=True)  # 1-5
    energy_score = Column(SmallInteger, nullable=True)  # 1-5
    main_task = Column(Text, nullable=True)
    
    # Дневной check-in
    water_glasses = Column(SmallInteger, nullable=True)
    productivity = Column(SmallInteger, nullable=True)  # 1-10
    task_completed = Column(String(16), nullable=True)  # 'yes', 'in_progress', 'no'
    
    # Вечерний check-in
    stress_level = Column(String(8), nullable=True)  # 'low', 'medium', 'high'
    exercise_done = Column(Boolean, default=False)
    exercise_type = Column(String(32), nullable=True)
    day_word = Column(String(64), nullable=True)  # "одно слово о дне"
    
    # Свободный текст
    raw_text = Column(Text, nullable=True)
    
    def to_dict(self) -> dict:
        """Конвертация в словарь."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "logged_at": self.logged_at.isoformat() if self.logged_at else None,
            "checkin_type": self.checkin_type,
            "sleep_hours": float(self.sleep_hours) if self.sleep_hours else None,
            "mood_score": self.mood_score,
            "energy_score": self.energy_score,
            "water_glasses": self.water_glasses,
            "productivity": self.productivity,
            "stress_level": self.stress_level,
            "exercise_done": self.exercise_done,
            "exercise_type": self.exercise_type,
            "main_task": self.main_task,
            "task_completed": self.task_completed,
            "day_word": self.day_word,
            "raw_text": self.raw_text
        }
    
    def __repr__(self) -> str:
        return f"<DailyLog(id={self.id}, user_id={self.user_id}, type={self.checkin_type})>"
