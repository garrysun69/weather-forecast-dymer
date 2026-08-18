#!/usr/bin/env python3
"""
Weather Forecast Script for Dymer, Ukraine
Gets forecast from Open-Meteo API and creates Notion page

Requirements:
    pip install requests python-dotenv

Setup:
    1. Create .env file with NOTION_API_KEY and NOTION_DATABASE_ID
    2. Run: python weather_forecast.py
"""

import requests
import json
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
LOCATION = {
    "name": "Димер, Вишгородський район",
    "latitude": 50.65,
    "longitude": 30.48,
    "timezone": "Europe/Kyiv"
}

# Open-Meteo API endpoint
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

# Notion configuration
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")  # Optional: if using database
NOTION_PARENT_PAGE_ID = "12b9b449-9a3d-8038-95f9-ffe2f9c3a9fe"  # Journal page as parent


def get_weather_forecast():
    """Get weather forecast from Open-Meteo API"""
    
    params = {
        "latitude": LOCATION["latitude"],
        "longitude": LOCATION["longitude"],
        "timezone": LOCATION["timezone"],
        "forecast_days": 7,
        
        # Temperature
        "temperature_2m": True,
        "apparent_temperature": True,
        
        # Wind
        "wind_speed_10m": True,
        "wind_direction_10m": True,
        "wind_gusts_10m": True,
        
        # Precipitation
        "precipitation": True,
        "rain": True,
        "showers": True,
        "snowfall": True,
        
        # Cloud cover
        "cloud_cover": True,
        "cloud_cover_low": True,
        "cloud_cover_mid": True,
        "cloud_cover_high": True,
        
        # Dew point
        "dew_point_2m": True,
        
        # Additional useful params
        "relative_humidity_2m": True,
        "pressure_msl": True,
        "visibility": True,
        
        # Hourly data for detailed forecast
        "hourly": [
            "temperature_2m",
            "apparent_temperature",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
            "precipitation",
            "rain",
            "cloud_cover",
            "cloud_cover_low",
            "dew_point_2m",
            "relative_humidity_2m"
        ]
    }
    
    try:
        response = requests.get(WEATHER_API_URL, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching weather data: {e}")
        return None


def format_weather_data(data):
    """Format weather data into readable text"""
    
    if not data:
        return "❌ Не вдалося отримати дані про погоду"
    
    current = data.get("current", {})
    daily = data.get("daily", {})
    hourly = data.get("hourly", {})
    
    # Current conditions
    current_time = data.get("current_time", "")
    temp = current.get("temperature_2m", "N/A")
    apparent_temp = current.get("apparent_temperature", "N/A")
    wind_speed = current.get("wind_speed_10m", "N/A")
    wind_dir = current.get("wind_direction_10m", "N/A")
    wind_gusts = current.get("wind_gusts_10m", "N/A")
    precip = current.get("precipitation", "N/A")
    cloud_cover = current.get("cloud_cover", "N/A")
    dew_point = current.get("dew_point_2m", "N/A")
    humidity = current.get("relative_humidity_2m", "N/A")
    
    # Wind direction conversion
    wind_dir_text = get_wind_direction(wind_dir)
    
    # Daily summary
    daily_lines = []
    if daily:
        dates = daily.get("time", [])
        temp_max = daily.get("temperature_2m_max", [])
        temp_min = daily.get("temperature_2m_min", [])
        precip_sum = daily.get("precipitation_sum", [])
        wind_max = daily.get("wind_speed_10m_max", [])
        
        for i in range(min(7, len(dates))):
            date = dates[i] if i < len(dates) else "N/A"
            date_obj = datetime.fromisoformat(date.replace("Z", "+00:00")) if date != "N/A" else None
            date_str = date_obj.strftime("%d.%m") if date_obj else date
            
            t_max = temp_max[i] if i < len(temp_max) else "N/A"
            t_min = temp_min[i] if i < len(temp_min) else "N/A"
            p_sum = precip_sum[i] if i < len(precip_sum) else "N/A"
            w_max = wind_max[i] if i < len(wind_max) else "N/A"
            
            daily_lines.append(
                f"- **{date_str}**: {t_min}…{t_max} °C, вітер {w_max} м/с, опади {p_sum} мм"
            )
    
    # Hourly forecast for today (next 24 hours)
    hourly_lines = []
    if hourly:
        times = hourly.get("time", [])
        temps = hourly.get("temperature_2m", [])
        winds = hourly.get("wind_speed_10m", [])
        precs = hourly.get("precipitation", [])
        clouds = hourly.get("cloud_cover", [])
        
        now = datetime.now()
        current_hour = now.hour
        
        # Get next 24 hours
        for i in range(current_hour, min(current_hour + 24, len(times))):
            if i >= len(times):
                break
            time_str = times[i]
            if time_str:
                time_obj = datetime.fromisoformat(time_str.replace("Z", "+00:00"))
                hour_str = time_obj.strftime("%H:00")
                t = temps[i] if i < len(temps) else "N/A"
                w = winds[i] if i < len(winds) else "N/A"
                p = precs[i] if i < len(precs) else "N/A"
                c = clouds[i] if i < len(clouds) else "N/A"
                
                hourly_lines.append(
                    f"- **{hour_str}**: {t} °C, вітер {w} м/с, опади {p} мм, хмари {c} %"
                )
    
    # Format Notion page content
    content = f"""# 🌤️ Прогноз погоди: {LOCATION["name"]}

**Оновлено:** {datetime.now().strftime("%d.%m.%Y %H:%M")} | **Джерело:** Open-Meteo API

---

## 📍 Поточні умови

| Параметр | Значення |
|----------|----------|
| Температура | {temp} °C (відчувається як {apparent_temp} °C) |
| Вітер | {wind_speed} м/с, {wind_dir_text} ({wind_dir} °), пориви {wind_gusts} м/с |
| Опади | {precip} мм |
| Хмарність | {cloud_cover} % |
| Точка роси | {dew_point} °C |
| Вологість | {humidity} % |

---

## 📅 Прогноз на 7 днів

{chr(10).join(daily_lines) if daily_lines else "Дані недоступні"}

---

## ⏰ Погодинний прогноз (24 години)

{chr(10).join(hourly_lines[:12]) if hourly_lines else "Дані недоступні"}

---

*Автоматично згенеровано скриптом weather_forecast.py*
"""
    
    return content


def get_wind_direction(degrees):
    """Convert wind direction in degrees to text"""
    if degrees == "N/A":
        return "N/A"
    
    directions = [
        "Пн", "Пн-ПнСх", "ПнСх", "Сх-ПнСх",
        "Сх", "Сх-ПдСх", "ПдСх", "Пд-ПдСх",
        "Пд", "Пд-ПдЗх", "ПдЗх", "Зх-ПдЗх",
        "Зх", "Зх-ПнЗх", "ПнЗх", "Пн-ПнЗх"
    ]
    
    index = int((degrees + 11.25) / 22.5) % 16
    return directions[index]


def create_notion_page(content):
    """Create a new page in Notion with the weather forecast"""
    
    if not NOTION_API_KEY:
        print("❌ NOTION_API_KEY not set in .env file")
        return None
    
    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }
    
    # Create page content
    page_data = {
        "parent": {
            "type": "page_id",
            "page_id": NOTION_PARENT_PAGE_ID
        },
        "properties": {
            "title": [
                {
                    "type": "text",
                    "text": {
                        "content": f"🌤️ Погода {datetime.now().strftime('%d.%m.%Y')}"
                    }
                }
            ]
        },
        "children": []
    }
    
    # Convert markdown-style content to Notion blocks
    blocks = []
    
    # Title
    blocks.append({
        "object": "block",
        "type": "heading_1",
        "heading_1": {
            "rich_text": [{
                "type": "text",
                "text": {"content": "🌤️ Прогноз погоди: Димер, Вишгородський район"}
            }]
        }
    })
    
    # Timestamp
    blocks.append({
        "object": "block",
        "type": "paragraph",
        "paragraph": {
            "rich_text": [{
                "type": "text",
                "text": {"content": f"Оновлено: {datetime.now().strftime('%d.%m.%Y %H:%M')} | Джерело: Open-Meteo API"}
            }]
        }
    })
    
    # Divider
    blocks.append({
        "object": "block",
        "type": "divider",
        "divider": {}
    })
    
    # Current conditions section
    blocks.append({
        "object": "block",
        "type": "heading_2",
        "heading_2": {
            "rich_text": [{
                "type": "text",
                "text": {"content": "📍 Поточні умови"}
            }]
        }
    })
    
    # Add current weather data as bullet points
    weather_data = get_weather_forecast()
    if weather_data and "current" in weather_data:
        current = weather_data["current"]
        temp = current.get("temperature_2m", "N/A")
        apparent_temp = current.get("apparent_temperature", "N/A")
        wind_speed = current.get("wind_speed_10m", "N/A")
        wind_dir = current.get("wind_direction_10m", "N/A")
        wind_dir_text = get_wind_direction(wind_dir)
        wind_gusts = current.get("wind_gusts_10m", "N/A")
        precip = current.get("precipitation", "N/A")
        cloud_cover = current.get("cloud_cover", "N/A")
        dew_point = current.get("dew_point_2m", "N/A")
        humidity = current.get("relative_humidity_2m", "N/A")
        
        current_lines = [
            f"Температура: {temp} °C (відчувається як {apparent_temp} °C)",
            f"Вітер: {wind_speed} м/с, {wind_dir_text} ({wind_dir} °), пориви {wind_gusts} м/с",
            f"Опади: {precip} мм",
            f"Хмарність: {cloud_cover} %",
            f"Точка роси: {dew_point} °C",
            f"Вологість: {humidity} %"
        ]
        
        for line in current_lines:
            blocks.append({
                "object": "block",
                "type": "bulleted_list_item",
                "bulleted_list_item": {
                    "rich_text": [{
                        "type": "text",
                        "text": {"content": line}
                    }]
                }
            })
    
    # 7-day forecast section
    blocks.append({
        "object": "block",
        "type": "heading_2",
        "heading_2": {
            "rich_text": [{
                "type": "text",
                "text": {"content": "📅 Прогноз на 7 днів"}
            }]
        }
    })
    
    if weather_data and "daily" in weather_data:
        daily = weather_data["daily"]
        dates = daily.get("time", [])
        temp_max = daily.get("temperature_2m_max", [])
        temp_min = daily.get("temperature_2m_min", [])
        precip_sum = daily.get("precipitation_sum", [])
        wind_max = daily.get("wind_speed_10m_max", [])
        
        for i in range(min(7, len(dates))):
            date = dates[i] if i < len(dates) else "N/A"
            date_obj = datetime.fromisoformat(date.replace("Z", "+00:00")) if date != "N/A" else None
            date_str = date_obj.strftime("%d.%m") if date_obj else date
            
            t_max = temp_max[i] if i < len(temp_max) else "N/A"
            t_min = temp_min[i] if i < len(temp_min) else "N/A"
            p_sum = precip_sum[i] if i < len(precip_sum) else "N/A"
            w_max = wind_max[i] if i < len(wind_max) else "N/A"
            
            blocks.append({
                "object": "block",
                "type": "bulleted_list_item",
                "bulleted_list_item": {
                    "rich_text": [{
                        "type": "text",
                        "text": {"content": f"{date_str}: {t_min}…{t_max} °C, вітер {w_max} м/с, опади {p_sum} мм"}
                    }]
                }
            })
    
    try:
        response = requests.post(
            "https://api.notion.com/v1/pages",
            headers=headers,
            json=page_data,
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        print(f"✅ Сторінку створено: {result.get('url', 'N/A')}")
        return result
    except requests.RequestException as e:
        print(f"❌ Error creating Notion page: {e}")
        print(f"Response: {e.response.text if hasattr(e, 'response') else 'N/A'}")
        return None


def main():
    """Main function"""
    print("🌤️ Отримання прогнозу погоди для Димера...")
    
    # Get weather data
    weather_data = get_weather_forecast()
    
    if not weather_data:
        print("❌ Не вдалося отримати дані про погоду")
        return
    
    print("✅ Дані отримано")
    
    # Format content
    content = format_weather_data(weather_data)
    
    # Print to console
    print("\n" + "="*60)
    print(content)
    print("="*60 + "\n")
    
    # Create Notion page
    if NOTION_API_KEY:
        print("📝 Створення сторінки в Notion...")
        create_notion_page(content)
    else:
        print("⚠️ NOTION_API_KEY не встановлено - сторінку в Notion не створено")
        print("💡 Додай NOTION_API_KEY у .env файл для автоматичного створення сторінок")


if __name__ == "__main__":
    main()
