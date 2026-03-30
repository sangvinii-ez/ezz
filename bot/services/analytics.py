"""
Сервис аналитики и агрегации данных пользователя.
"""

from typing import List
from bot.models.daily_log import DailyLog


def aggregate_stats(logs: List[DailyLog]) -> dict:
    """
    Агрегация статистики за период из логов.
    
    Args:
        logs: Список DailyLog записей
        
    Returns:
        Словарь с агрегированными метриками
    """
    if not logs:
        return {
            "avg_sleep": 0,
            "avg_mood": 0,
            "avg_productivity": 0,
            "avg_water": 0,
            "high_stress_days": 0,
            "exercise_days": 0,
            "total_logs": 0
        }
    
    # Фильтрация по типам check-in
    morning_logs = [l for l in logs if l.checkin_type == "morning"]
    afternoon_logs = [l for l in logs if l.checkin_type == "afternoon"]
    evening_logs = [l for l in logs if l.checkin_type == "evening"]
    
    # Средний сон
    sleep_values = [float(l.sleep_hours) for l in morning_logs if l.sleep_hours]
    avg_sleep = sum(sleep_values) / len(sleep_values) if sleep_values else 0
    
    # Среднее настроение (из утренних логов)
    mood_values = [l.mood_score for l in morning_logs if l.mood_score]
    avg_mood = sum(mood_values) / len(mood_values) if mood_values else 0
    
    # Средняя продуктивность (из дневных логов)
    productivity_values = [l.productivity for l in afternoon_logs if l.productivity]
    avg_productivity = sum(productivity_values) / len(productivity_values) if productivity_values else 0
    
    # Средняя вода (из дневных логов)
    water_values = [l.water_glasses for l in afternoon_logs if l.water_glasses]
    avg_water = sum(water_values) / len(water_values) if water_values else 0
    
    # Дни с высоким стрессом (из вечерних логов)
    high_stress_days = sum(1 for l in evening_logs if l.stress_level == "high")
    
    # Дни с тренировками (из вечерних логов)
    exercise_days = sum(1 for l in evening_logs if l.exercise_done)
    
    return {
        "avg_sleep": avg_sleep,
        "avg_mood": avg_mood,
        "avg_productivity": avg_productivity,
        "avg_water": avg_water,
        "high_stress_days": high_stress_days,
        "exercise_days": exercise_days,
        "total_logs": len(logs)
    }


def calculate_correlation(logs: List[DailyLog], x_field: str, y_field: str) -> float:
    """
    Расчёт коэффициента корреляции Пирсона между двумя полями.
    
    Args:
        logs: Список DailyLog записей
        x_field: Название поля для X
        y_field: Название поля для Y
        
    Returns:
        Коэффициент корреляции от -1 до 1
    """
    # Извлечение пар значений
    pairs = []
    for log in logs:
        x_val = getattr(log, x_field, None)
        y_val = getattr(log, y_field, None)
        
        if x_val is not None and y_val is not None:
            try:
                pairs.append((float(x_val), float(y_val)))
            except (TypeError, ValueError):
                continue
    
    if len(pairs) < 3:
        return 0.0
    
    n = len(pairs)
    sum_x = sum(p[0] for p in pairs)
    sum_y = sum(p[1] for p in pairs)
    sum_xy = sum(p[0] * p[1] for p in pairs)
    sum_x2 = sum(p[0] ** 2 for p in pairs)
    sum_y2 = sum(p[1] ** 2 for p in pairs)
    
    numerator = n * sum_xy - sum_x * sum_y
    denominator = ((n * sum_x2 - sum_x ** 2) * (n * sum_y2 - sum_y ** 2)) ** 0.5
    
    if denominator == 0:
        return 0.0
    
    return numerator / denominator
