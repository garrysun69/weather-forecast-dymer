#!/usr/bin/env python3
"""
Weather Forecast Script for Dymer, Ukraine (macOS)

Gets forecast from Open-Meteo API, prints it, sends a macOS notification
and optionally creates a Notion page.

Requirements:
    pip install -r requirements.txt

Setup:
    1. cp .env.example .env  and fill NOTION_API_KEY / NOTION_PARENT_PAGE_ID
    2. python weather_forecast.py
"""

import os
import subprocess
import sys
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

load_dotenv()

# --- Configuration ---------------------------------------------------------

LOCATION = {
    "name": "Димер, Вишгородський район",
    "latitude": 50.65,
    "longitude": 30.48,
    "timezone": "Europe/Kyiv",
}

WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_PARENT_PAGE_ID = os.getenv(
    "NOTION_PARENT_PAGE_ID", "12b9b449-9a3d-8038-95f9-ffe2f9c3a9fe"
)

# macOS notification: on|off
NOTIFY = os.getenv("NOTIFY", "on").lower() not in ("off", "0", "false", "no")

CURRENT_VARS = [
    "temperature_2m",
    "apparent_temperature",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
    "precipitation",
    "cloud_cover",
    "dew_point_2m",
    "relative_humidity_2m",
    "pressure_msl",
]

DAILY_VARS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "wind_speed_10m_max",
    "wind_gusts_10m_max",
]

HOURLY_VARS = [
    "temperature_2m",
    "wind_speed_10m",
    "wind_gusts_10m",
    "wind_direction_10m",
    "precipitation",
    "cloud_cover",
    "cloud_cover_low",
    "dew_point_2m",
    "relative_humidity_2m",
    "visibility",
]


# --- Weather ---------------------------------------------------------------

def get_weather_forecast(attempts=3, backoff=20):
    """Fetch forecast from Open-Meteo. Wind is requested in m/s.

    Retries on transient errors so the scheduled run does not fail because of
    a brief network hiccup or an API rate limit.
    """
    params = {
        "latitude": LOCATION["latitude"],
        "longitude": LOCATION["longitude"],
        "timezone": LOCATION["timezone"],
        "forecast_days": 7,
        "wind_speed_unit": "ms",   # important: default would be km/h
        "current": CURRENT_VARS,
        "daily": DAILY_VARS,
        "hourly": HOURLY_VARS,
    }

    for attempt in range(1, attempts + 1):
        try:
            response = requests.get(WEATHER_API_URL, params=params, timeout=15)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(
                f"⚠️  Спроба {attempt}/{attempts} не вдалася: {e}",
                file=sys.stderr,
            )
            if attempt < attempts:
                time.sleep(backoff * attempt)

    print("❌ Error fetching weather data: усі спроби невдалі", file=sys.stderr)
    return None


def get_wind_direction(degrees):
    """Convert wind direction in degrees to Ukrainian text."""
    if not isinstance(degrees, (int, float)):
        return "N/A"

    directions = [
        "Пн", "Пн-ПнСх", "ПнСх", "Сх-ПнСх",
        "Сх", "Сх-ПдСх", "ПдСх", "Пд-ПдСх",
        "Пд", "Пд-ПдЗх", "ПдЗх", "Зх-ПдЗх",
        "Зх", "Зх-ПнЗх", "ПнЗх", "Пн-ПнЗх",
    ]
    return directions[int((degrees + 11.25) / 22.5) % 16]


def _day_label(iso_date):
    weekdays = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"]
    d = datetime.fromisoformat(iso_date)
    return f"{d.strftime('%d.%m')} ({weekdays[d.weekday()]})"


def format_weather_data(data):
    """Format weather data into a readable markdown-ish report."""
    if not data:
        return "❌ Не вдалося отримати дані про погоду"

    current = data.get("current", {})
    daily = data.get("daily", {})
    hourly = data.get("hourly", {})

    wind_dir = current.get("wind_direction_10m", "N/A")

    lines = [
        f"# 🌤️ Прогноз погоди: {LOCATION['name']}",
        "",
        f"**Оновлено:** {datetime.now().strftime('%d.%m.%Y %H:%M')} | "
        "**Джерело:** Open-Meteo API",
        "",
        "## 📍 Поточні умови",
        "",
        f"- Температура: {current.get('temperature_2m', 'N/A')} °C "
        f"(відчувається як {current.get('apparent_temperature', 'N/A')} °C)",
        f"- Вітер: {current.get('wind_speed_10m', 'N/A')} м/с, "
        f"{get_wind_direction(wind_dir)} ({wind_dir} °), "
        f"пориви {current.get('wind_gusts_10m', 'N/A')} м/с",
        f"- Опади: {current.get('precipitation', 'N/A')} мм",
        f"- Хмарність: {current.get('cloud_cover', 'N/A')} %",
        f"- Точка роси: {current.get('dew_point_2m', 'N/A')} °C",
        f"- Вологість: {current.get('relative_humidity_2m', 'N/A')} %",
        f"- Тиск: {current.get('pressure_msl', 'N/A')} гПа",
        "",
        "## 📅 Прогноз на 7 днів",
        "",
    ]

    dates = daily.get("time", [])
    for i in range(min(7, len(dates))):
        lines.append(
            f"- **{_day_label(dates[i])}**: "
            f"{daily['temperature_2m_min'][i]}…{daily['temperature_2m_max'][i]} °C, "
            f"вітер до {daily['wind_speed_10m_max'][i]} м/с "
            f"(пориви {daily['wind_gusts_10m_max'][i]} м/с), "
            f"опади {daily['precipitation_sum'][i]} мм"
        )

    lines += ["", "## ⏰ Погодинний прогноз (наступні 12 годин)", ""]

    times = hourly.get("time", [])
    start = _next_hour_index(times)
    for i in range(start, min(start + 12, len(times))):
        hour = datetime.fromisoformat(times[i]).strftime("%H:00")
        lines.append(
            f"- **{hour}**: {hourly['temperature_2m'][i]} °C, "
            f"вітер {hourly['wind_speed_10m'][i]} м/с "
            f"(пориви {hourly['wind_gusts_10m'][i]} м/с), "
            f"опади {hourly['precipitation'][i]} мм, "
            f"хмари {hourly['cloud_cover'][i]} %"
        )

    lines += ["", "*Автоматично згенеровано скриптом weather_forecast.py*"]
    return "\n".join(lines)


def _next_hour_index(times):
    """Index of the first hourly slot at or after now (local time)."""
    now = datetime.now()
    for i, t in enumerate(times):
        if datetime.fromisoformat(t) >= now.replace(minute=0, second=0, microsecond=0):
            return i
    return 0


# --- macOS notification ----------------------------------------------------

def notify_macos(data):
    """Send a summary to macOS Notification Center via osascript."""
    if not NOTIFY or sys.platform != "darwin":
        return

    current = data.get("current", {})
    daily = data.get("daily", {})

    temp = current.get("temperature_2m", "?")
    wind = current.get("wind_speed_10m", "?")
    gusts = current.get("wind_gusts_10m", "?")
    direction = get_wind_direction(current.get("wind_direction_10m", "N/A"))

    subtitle = f"Зараз {temp} °C · вітер {wind} м/с {direction} · пориви {gusts} м/с"

    if daily.get("time"):
        body = (
            f"Сьогодні {daily['temperature_2m_min'][0]}…"
            f"{daily['temperature_2m_max'][0]} °C, "
            f"опади {daily['precipitation_sum'][0]} мм, "
            f"вітер до {daily['wind_speed_10m_max'][0]} м/с"
        )
    else:
        body = "Дані по днях недоступні"

    script = (
        f'display notification {_osa(body)} '
        f'with title {_osa("🌤️ Погода: Димер")} '
        f'subtitle {_osa(subtitle)} '
        f'sound name "Glass"'
    )

    try:
        subprocess.run(["osascript", "-e", script], check=True, timeout=10)
    except (subprocess.SubprocessError, FileNotFoundError) as e:
        print(f"⚠️ Не вдалося надіслати нотифікацію: {e}", file=sys.stderr)


def _osa(text):
    """Quote a Python string for AppleScript."""
    return '"' + str(text).replace("\\", "\\\\").replace('"', '\\"') + '"'


# --- Notion ----------------------------------------------------------------

def _bullet(text):
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {
            "rich_text": [{"type": "text", "text": {"content": text}}]
        },
    }


def _heading(text, level=2):
    key = f"heading_{level}"
    return {
        "object": "block",
        "type": key,
        key: {"rich_text": [{"type": "text", "text": {"content": text}}]},
    }


def create_notion_page(data):
    """Create a Notion page with the forecast. Uses already-fetched data."""
    if not NOTION_API_KEY:
        print("❌ NOTION_API_KEY not set in .env file", file=sys.stderr)
        return None

    current = data.get("current", {})
    daily = data.get("daily", {})
    wind_dir = current.get("wind_direction_10m", "N/A")

    blocks = [
        {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{
                    "type": "text",
                    "text": {
                        "content": (
                            f"Оновлено: {datetime.now().strftime('%d.%m.%Y %H:%M')} "
                            "| Джерело: Open-Meteo API"
                        )
                    },
                }]
            },
        },
        {"object": "block", "type": "divider", "divider": {}},
        _heading("📍 Поточні умови"),
        _bullet(
            f"Температура: {current.get('temperature_2m', 'N/A')} °C "
            f"(відчувається як {current.get('apparent_temperature', 'N/A')} °C)"
        ),
        _bullet(
            f"Вітер: {current.get('wind_speed_10m', 'N/A')} м/с, "
            f"{get_wind_direction(wind_dir)} ({wind_dir} °), "
            f"пориви {current.get('wind_gusts_10m', 'N/A')} м/с"
        ),
        _bullet(f"Опади: {current.get('precipitation', 'N/A')} мм"),
        _bullet(f"Хмарність: {current.get('cloud_cover', 'N/A')} %"),
        _bullet(f"Точка роси: {current.get('dew_point_2m', 'N/A')} °C"),
        _bullet(f"Вологість: {current.get('relative_humidity_2m', 'N/A')} %"),
        _heading("📅 Прогноз на 7 днів"),
    ]

    dates = daily.get("time", [])
    for i in range(min(7, len(dates))):
        blocks.append(_bullet(
            f"{_day_label(dates[i])}: "
            f"{daily['temperature_2m_min'][i]}…{daily['temperature_2m_max'][i]} °C, "
            f"вітер до {daily['wind_speed_10m_max'][i]} м/с "
            f"(пориви {daily['wind_gusts_10m_max'][i]} м/с), "
            f"опади {daily['precipitation_sum'][i]} мм"
        ))

    page_data = {
        "parent": {"type": "page_id", "page_id": NOTION_PARENT_PAGE_ID},
        "properties": {
            "title": [{
                "type": "text",
                "text": {"content": f"🌤️ Погода {datetime.now().strftime('%d.%m.%Y')}"},
            }]
        },
        "children": blocks,
    }

    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28",
    }

    try:
        response = requests.post(
            "https://api.notion.com/v1/pages",
            headers=headers,
            json=page_data,
            timeout=15,
        )
        response.raise_for_status()
        result = response.json()
        print(f"✅ Сторінку створено: {result.get('url', 'N/A')}")
        return result
    except requests.RequestException as e:
        print(f"❌ Error creating Notion page: {e}", file=sys.stderr)
        if getattr(e, "response", None) is not None:
            print(f"Response: {e.response.text}", file=sys.stderr)
        return None


# --- Main ------------------------------------------------------------------

def main():
    print("🌤️ Отримання прогнозу погоди для Димера...")

    data = get_weather_forecast()
    if not data:
        print("❌ Не вдалося отримати дані про погоду", file=sys.stderr)
        sys.exit(1)

    print("✅ Дані отримано\n")

    report = format_weather_data(data)
    print(report)

    with open("weather_forecast.txt", "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print("\n💾 Збережено: weather_forecast.txt")

    notify_macos(data)

    if NOTION_API_KEY:
        print("📝 Створення сторінки в Notion...")
        create_notion_page(data)
    else:
        print("⚠️ NOTION_API_KEY не встановлено — сторінку в Notion не створено")


if __name__ == "__main__":
    main()
