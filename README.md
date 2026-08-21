# 🌤️ Weather Forecast Automation for Dymer (macOS)

Прогноз погоди для Димера (Вишгородський район) з Open-Meteo: вивід у термінал,
нотифікація в Центр повідомлень macOS, збереження у `weather_forecast.txt` і
опційно сторінка в Notion.

## 📋 Вимоги

- macOS (перевірено на Apple Silicon)
- Python 3.8+ (`xcode-select --install` або `brew install python@3.12`)
- Notion API token — тільки якщо потрібні сторінки в Notion

## ⚡ Швидка установка (одна команда)

```bash
git clone https://github.com/garrysun69/weather-forecast-dymer.git
cd weather-forecast-dymer
./setup_macos.sh
```

Скрипт створює virtualenv, ставить залежності, робить `.env`, виконує тестовий
запуск і реєструє щоденний запуск о 09:00 через `launchd`.

Опції:

```bash
./setup_macos.sh --time 07:30    # інший час запуску
./setup_macos.sh --no-schedule   # тільки venv + залежності
./setup_macos.sh --uninstall     # прибрати автозапуск
```

## 🔧 Установка вручну

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python weather_forecast.py
```

Простіша версія без Notion і без нотифікацій:

```bash
python weather_simple.py
```

## 🔐 Notion (опційно)

1. Створи інтеграцію на [notion.so/my-integrations](https://www.notion.so/my-integrations)
2. Скопіюй **Internal Integration Token**
3. На сторінці-батьку: `...` → **Connect to** → обери інтеграцію
4. Впиши в `.env`:

```env
NOTION_API_KEY=ntn_XXXXXXXXXXXXXXXXXXXX
NOTION_PARENT_PAGE_ID=12b9b449-9a3d-8038-95f9-ffe2f9c3a9fe
```

Без `NOTION_API_KEY` скрипт працює нормально — просто не створює сторінку.

## ⏰ Автозапуск (launchd)

`launchd` надійніший за `cron` на macOS: пропущений через сон запуск виконується
після пробудження.

```bash
launchctl list | grep weather        # статус (0 у другому стовпці = ОК)
launchctl start com.garrysun.weather # форс-запуск
tail -20 ~/Library/Logs/weather-forecast-dymer/weather.log
cat ~/Library/Logs/weather-forecast-dymer/weather.err
```

## 🔔 Нотифікації

Надсилаються через `osascript`. Якщо не з'являються — System Settings →
Notifications → Script Editor (або Terminal) → увімкнути дозвіл.
Вимкнути: `NOTIFY=off` у `.env`.

## 📊 Що отримуєш

- Поточні умови: температура, відчувається як, вітер + пориви + напрямок,
  опади, хмарність, точка роси, вологість, тиск
- Прогноз на 7 днів: мін/макс температура, максимальний вітер і пориви, опади
- Погодинний прогноз на 12 годин уперед від поточної години
- Нотифікація macOS зі зведенням
- `weather_forecast.txt` і сторінка в Notion

## 🛩️ Одиниці

Вітер запитується в **м/с** (`wind_speed_unit=ms`). За замовчуванням Open-Meteo
віддає км/год — саме через це раніше цифри виглядали завищеними.

## 🔧 Змінити локацію

У `weather_forecast.py`:

```python
LOCATION = {
    "name": "Димер, Вишгородський район",
    "latitude": 50.65,
    "longitude": 30.48,
    "timezone": "Europe/Kyiv",
}
```

## 🆘 Troubleshooting

| Симптом | Причина / рішення |
|---|---|
| `NOTION_API_KEY not set` | `.env` не в папці зі скриптом або порожній ключ |
| Notion 401 | Невірний токен |
| Notion 404 | Інтеграція не підключена до сторінки-батька |
| `429 Too Many Requests` | Ліміт Open-Meteo; скрипт робить 3 спроби з паузами |
| Автозапуск не працює | `cat ~/Library/Logs/weather-forecast-dymer/weather.err` |
| Немає нотифікацій | Дозвіл у System Settings → Notifications |

## 📡 API

[Open-Meteo](https://open-meteo.com/) — безкоштовно, без API-ключа, дані ECMWF/GFS.

## 📝 Ліцензія

Використовуй на власний розсуд. Дані Open-Meteo — безкоштовно для некомерційного використання.
