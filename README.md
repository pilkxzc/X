# Twitter Farm Manager

Система для ферми Twitter акаунтів з керуванням через Telegram бота.

## 📁 Структура проекту

```
bot kripto legens/
├─ profiles/           # Профілі акаунтів
│  ├─ prof_1/
│  │  ├─ session.json  # Дані сесії
│  │  ├─ config.json   # Конфігурація профілю
│  │  └─ log.json      # Логи профілю
│  └─ prof_2/
├─ tasks/              # Завдання
│  └─ tasks.json
├─ telegram_bot/       # Telegram бот
│  ├─ bot.py
│  └─ utils.py
├─ core/               # Ядро системи
│  ├─ worker.py
│  └─ twitter_api.py
├─ main.py             # Головний файл
├─ config.json         # Конфігурація
└─ requirements.txt    # Залежності
```

## 🚀 Встановлення

1. **Встановіть Python 3.8+**

2. **Встановіть залежності:**
```bash
pip install -r requirements.txt
```

3. **Встановіть Playwright браузери:**
```bash
playwright install chromium
```

4. **Налаштуйте config.json:**
```json
{
  "telegram_token": "YOUR_BOT_TOKEN",
  "owner_id": YOUR_TELEGRAM_ID,
  "max_threads": 5,
  "headless": true
}
```

## 📱 Використання Telegram бота

### Команди бота:

- **📋 Tasks** - Переглянути всі завдання
- **👥 Profiles** - Переглянути профілі
- **➕ Add Task** - Додати нове завдання
- **➕ Add Profile** - Додати новий профіль
- **🚀 Run** - Запустити виконання завдань
- **⏹ Stop** - Зупинити поточне завдання
- **📊 Stats** - Статистика
- **🎲 Управління рандомізатором** - Налаштування профілів для рандомної накрутки
- **📊 Статистика рандомізатора** - Статистика по рандомізатору
- **ℹ️ Допомога** - Список всіх команд та кнопок

### Типи завдань:

- **❤️ Like** - Лайк твіта
- **👥 Follow** - Підписка на користувача
- **🔄 Retweet** - Ретвіт
- **👁️ Visit Profile** - Перегляд профілю

## 👤 Додавання профілів

### Через Telegram бота:
1. Натисніть "➕ Add Profile"
2. Відправте інформацію у форматі:
```
Username: @your_username
Proxy: http://user:pass@ip:port
User-Agent: Mozilla/5.0...
```

### Вручну:
1. Створіть папку `prof_N` в `profiles/`
2. Створіть `config.json`:
```json
{
  "username": "@your_username",
  "proxy": "http://user:pass@ip:port",
  "user_agent": "Mozilla/5.0...",
  "active": true
}
```

## 🌐 Налаштування проксі

### 1. Формат файлу proxies.txt:
```
IP:PORT:USERNAME:PASSWORD
141.11.206.5:45002:9DJ7XO79:0AV59FWJ
5.253.67.107:46782:9DJ7XO79:0AV59FWJ
```

### 2. Автоматичне призначення проксі:
- Система автоматично призначає проксі з файлу `proxies.txt` до профілів
- Кожен профіль отримує свій унікальний проксі
- Проксі тестується автоматично

### 3. Команди Telegram бота для роботи з проксі:
- **🌐 Призначити проксі** - автоматично призначити проксі до всіх профілів
- **🧪 Тест проксі** - перевірити роботу всіх проксі
- **📊 Статистика проксі** - показати статистику по проксі

## 🔧 Конфігурація

### config.json (корінь проекту):
```json
{
  "telegram_token": "YOUR_BOT_TOKEN",
  "owner_id": 123456789,
  "max_threads": 5,
  "headless": true
}
```

### config.json (профіль):
```json
{
  "username": "@legend123",
  "proxy": "http://user:pass@ip:port",
  "user_agent": "Mozilla/5.0...",
  "active": true
}
```

## 📊 Логування

Кожен профіль має свій `log.json` з:
- Історією виконаних завдань
- Статистикою успішності
- Помилками та їх описом

## 🚀 Запуск

### 1. Автоматичне налаштування проксі та авторизації:

```bash
# Налаштувати всі профілі (призначити проксі + відкрити браузери)
python setup_profiles.py setup

# Перевірити статус авторизації
python setup_profiles.py auth

# Тестувати проксі
python setup_profiles.py proxy
```

### 2. Запуск основного бота:

```bash
python main.py
```

### 3. Запуск randomizer бота:

```bash
python telegram_bot/randomizer_bot.py
```

## ⚠️ Важливі зауваження

1. **Проксі**: Використовуйте якісні проксі для уникнення блокування
2. **User-Agent**: Використовуйте реальні User-Agent браузерів
3. **Сесії**: Система автоматично зберігає сесії після успішних операцій
4. **Обмеження**: Налаштуйте `max_threads` відповідно до ваших ресурсів

## 🔒 Безпека

- Доступ до бота тільки для власника (`owner_id`)
- Всі дані зберігаються локально в JSON
- Проксі для анонімності
- Логування всіх дій для відстеження

## 📝 Приклади завдань

### Лайк твіта:
```json
{
  "task_id": 1,
  "type": "like",
  "target_url": "https://twitter.com/user/status/123456",
  "status": "pending"
}
```

### Підписка на користувача:
```json
{
  "task_id": 2,
  "type": "follow",
  "target_url": "https://twitter.com/target_user",
  "status": "pending"
}
```

## 🛠️ Технології

- **Python 3.8+**
- **Playwright** - автоматизація браузера
- **aiogram** - Telegram бот API
- **asyncio** - асинхронне виконання
- **JSON** - зберігання даних 
