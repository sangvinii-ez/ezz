# AI Life-Coach & Productivity Tracker Bot

Личный коуч в Telegram, который знает твою историю и приходит сам.

## 🚀 Возможности

- **Ежедневные check-in**: утренняя, дневная и вечерняя отчётность за 60 секунд
- **Персонализированная аналитика**: корреляция между сном, питанием, нагрузкой и продуктивностью
- **Умный коучинг**: RAG + профиль пользователя = гиперперсонализированные советы
- **Еженедельные отчёты**: инсайты на основе твоих данных

## 📋 Требования

- Python 3.11+
- PostgreSQL 16+
- Redis 7+
- Qdrant (векторная БД)
- Telegram Bot API Token
- Anthropic API Key (Claude) или OpenAI API Key

## 🏗️ Архитектура

```
bot/
├── handlers/       # Обработчики Telegram сообщений
├── services/       # LLM, RAG, DB сервисы
├── models/         # SQLAlchemy модели
├── prompts/        # Системные промпты
├── scheduler/      # APScheduler задачи
└── config.py       # Настройки через Pydantic
```

## 🚀 Быстрый старт

### 1. Клонирование и настройка окружения

```bash
git clone <repository_url>
cd ai-life-coach-bot
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
# Telegram
TELEGRAM_BOT_TOKEN=your_bot_token_here

# База данных
DATABASE_URL=postgresql://user:password@localhost:5432/lifecoach_db

# Redis
REDIS_URL=redis://localhost:6379/0

# Qdrant (векторная база)
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=your_qdrant_api_key

# LLM Provider (Anthropic Claude)
ANTHROPIC_API_KEY=your_anthropic_key

# OpenAI (для эмбеддингов)
OPENAI_API_KEY=your_openai_key

# Timezone по умолчанию
DEFAULT_TIMEZONE=Europe/Moscow
```

### 3. Запуск через Docker Compose

```bash
docker-compose up -d
```

Это запустит:
- PostgreSQL
- Redis
- Qdrant
- Приложение бота

### 4. Применение миграций БД

```bash
alembic upgrade head
```

### 5. Заполнение базы знаний

```bash
python -m bot.services.knowledge_base_loader
```

## 📱 Использование

### Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Запуск бота и онбординг |
| `/profile` | Просмотр профиля |
| `/settings` | Настройки расписания |
| `/stats` | Статистика за неделю |
| `/coach` | Режим персонального коучинга |
| `/help` | Справка |
| `/pause` | Пауза check-in уведомлений |
| `/reset` | Сброс всех данных |

### Онбординг

При первом запуске бот задаст 8 вопросов за ~3 минуты:
1. Возраст
2. Вес
3. Главная цель
4. Тип графика работы
5. Время подъёма
6. Время отхода ко сну
7. Удовлетворённость продуктивностью (1-10)

После завершения онбординга бот автоматически настроит расписание check-in под ваш часовой пояс.

## 🔧 Конфигурация

### Настройка расписания check-in

По умолчанию:
- **Утренний**: через 5 минут после времени подъёма
- **Дневной**: 13:00
- **Вечерний**: за 1 час до времени сна

Изменить можно через `/settings`.

### Лимиты

- Максимум 20 LLM-запросов на пользователя в день
- Хранение последних 10 сообщений диалога в контексте
- Еженедельный отчёт: воскресенье, 19:00

## 📊 Мониторинг

### Логи

Логи пишутся в `logs/bot.log` с уровнями INFO, WARNING, ERROR.

### Sentry

Для отслеживания ошибок подключите Sentry:

```env
SENTRY_DSN=https://your_sentry_dsn@sentry.io/123456
```

### Метрики Prometheus

Метрики доступны на `/metrics`:
- `llm_request_duration` — время ответа LLM
- `db_query_duration` — время запросов к БД
- `checkin_completion_rate` — процент завершённых check-in

## 🧪 Тестирование

```bash
# Unit-тесты
pytest tests/unit

# Интеграционные тесты
pytest tests/integration

# Load-тесты (100 concurrent users)
locust -f tests/load/locustfile.py --users 100 --spawn-rate 10
```

## 🛡️ Безопасность

- Все секреты хранятся в переменных окружения
- SQL-инъекции предотвращены через параметризованные запросы SQLAlchemy
- Rate limiting через Redis
- Валидация всего пользовательского ввода

## 📈 Roadmap

- [x] Sprint 0: Инфраструктура и скелет
- [ ] Sprint 1: Онбординг + Профиль
- [ ] Sprint 2: Check-in система + аналитика
- [ ] Sprint 3: LLM + RAG (коучинг)
- [ ] Sprint 4: Полировка, тестирование, релиз

## 🤝 Вклад в проект

1. Fork репозитория
2. Создайте ветку (`git checkout -b feature/amazing-feature`)
3. Commit изменений (`git commit -m 'Add amazing feature'`)
4. Push (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## 📄 Лицензия

MIT License

## 📞 Поддержка

Вопросы и предложения: support@lifecoach.bot

---

**Ценностное предложение:** *«Личный коуч, который знает твою историю и приходит сам — прямо в Telegram».*
