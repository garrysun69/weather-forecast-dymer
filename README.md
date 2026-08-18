# 🌤️ Weather Forecast Automation for Dymer

Автоматичний скрипт для отримання прогнозу погоди та створення сторінок у Notion.

## 📋 Вимоги

- Python 3.8+
- Notion API token
- Інтеграція з Notion

## ⚙️ Налаштування

### 1. Встанови залежності

```bash
pip install -r requirements.txt
```

### 2. Створи Notion Integration

1. Перейди на [https://www.notion.so/my-integrations](https://www.notion.so/my-integrations)
2. Натисни **"+ New integration"**
3. Дай назву (наприклад, "Weather Bot")
4. Скопіюй **Internal Integration Token**

### 3. Налаштуй доступ до Notion

1. Відкрий сторінку "Journal" (або іншу, де хочеш бачити прогноз)
2. Натисни **`...`** → **Connect to** → обери свою інтеграцію
3. Скопіюй ID сторінки з URL (частина після останнього `/` перед `?`)

### 4. Створи `.env` файл

```bash
cp .env.example .env
```

Відредагуй `.env`:

```env
NOTION_API_KEY=nop_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
NOTION_DATABASE_ID=12b9b449-9a3d-8038-95f9-ffe2f9c3a9fe
```

### 5. Запусти скрипт

```bash
python weather_forecast.py
```

## 🔄 Автоматизація щоранку

### macOS / Linux (cron)

1. Відкрий cron:
```bash
crontab -e
```

2. Додай рядок (запуск о 9:00 щодня):
```bash
0 9 * * * /usr/bin/python3 /path/to/weather_forecast.py >> /path/to/weather.log 2>&1
```

### Windows (Task Scheduler)

1. Відкрий **Task Scheduler**
2. **Create Basic Task**
3. Назва: "Weather Forecast"
4. Trigger: **Daily** о 9:00
5. Action: **Start a program**
   - Program: `python.exe`
   - Arguments: `weather_forecast.py`
   - Start in: `C:\path\to\script`

## 📊 Що отримуєш

- ✅ Поточна температура, вітер, опади, хмарність, точка роси
- ✅ Прогноз на 7 днів
- ✅ Погодинний прогноз на 24 години
- ✅ Автоматична сторінка в Notion

## 🔧 Модифікація

### Змінити локацію

У `weather_forecast.py` зміни:

```python
LOCATION = {
    "name": "Димер, Вишгородський район",
    "latitude": 50.65,  # твоя широта
    "longitude": 30.48,  # твоя довгота
    "timezone": "Europe/Kyiv"
}
```

### Змінити час запуску

У cron: `0 9 * * *` → `0 8 * * *` (на 8:00)

## 📡 API

- **Open-Meteo**: [https://open-meteo.com/](https://open-meteo.com/)
- Безкоштовний, не потребує API ключа
- Дані з ECMWF, GFS та інших моделей

## 🆘 Troubleshooting

### "NOTION_API_KEY not set"

Перевір, що `.env` файл у тій же папці, що й скрипт

### "Error creating Notion page"

- Перевір, що інтеграція має доступ до сторінки
- Перевір правильність NOTION_API_KEY

### "Error fetching weather data"

- Перевір інтернет-з'єднання
- Спробуй запустити ще раз

## 📝 Ліцензія

Використовуй на власний розсуд. Дані з Open-Meteo API (безкоштовно для некомерційного використання).
