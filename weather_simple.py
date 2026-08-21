#!/usr/bin/env python3
"""
Simple Weather Forecast Script - Console Output Only
No Notion integration needed
"""

import requests
from datetime import datetime

# Configuration
LOCATION = {
    "name": "Димер, Вишгородський район",
    "latitude": 50.65,
    "longitude": 30.48,
    "timezone": "Europe/Kyiv"
}

WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"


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


def main():
    print("🌤️  Прогноз погоди: Димер, Вишгородський район")
    print(f"📅 {datetime.now().strftime('%d.%m.%Y %H:%M')}")
    print("=" * 60)
    
    # Get weather data
    params = {
        "latitude": LOCATION["latitude"],
        "longitude": LOCATION["longitude"],
        "timezone": LOCATION["timezone"],
        "forecast_days": 7,
        "wind_speed_unit": "ms",  # default would be km/h
        "current": [
            "temperature_2m",
            "apparent_temperature",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
            "precipitation",
            "cloud_cover",
            "dew_point_2m",
            "relative_humidity_2m"
        ],
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max",
            "wind_gusts_10m_max"
        ],
        "hourly": [
            "temperature_2m",
            "wind_speed_10m",
            "precipitation",
            "cloud_cover"
        ]
    }
    
    try:
        response = requests.get(WEATHER_API_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        print(f"❌ Помилка: {e}")
        return
    
    # Current conditions
    current = data.get("current", {})
    print("\n📍 ПОТОЧНІ УМОВИ")
    print("-" * 60)
    print(f"Температура:      {current.get('temperature_2m', 'N/A')} °C (відчувається як {current.get('apparent_temperature', 'N/A')} °C)")
    
    wind_speed = current.get('wind_speed_10m', 'N/A')
    wind_dir = current.get('wind_direction_10m', 'N/A')
    wind_dir_text = get_wind_direction(wind_dir)
    print(f"Вітер:            {wind_speed} м/с, {wind_dir_text} ({wind_dir} °)")
    print(f"Пориви вітру:     {current.get('wind_gusts_10m', 'N/A')} м/с")
    print(f"Опади:            {current.get('precipitation', 'N/A')} мм")
    print(f"Хмарність:        {current.get('cloud_cover', 'N/A')} %")
    print(f"Точка роси:       {current.get('dew_point_2m', 'N/A')} °C")
    print(f"Вологість:        {current.get('relative_humidity_2m', 'N/A')} %")
    
    # 7-day forecast
    daily = data.get("daily", {})
    print("\n📅 ПРОГНОЗ НА 7 ДНІВ")
    print("-" * 60)
    
    dates = daily.get("time", [])
    temp_max = daily.get("temperature_2m_max", [])
    temp_min = daily.get("temperature_2m_min", [])
    precip_sum = daily.get("precipitation_sum", [])
    wind_max = daily.get("wind_speed_10m_max", [])
    
    for i in range(min(7, len(dates))):
        date = dates[i]
        date_obj = datetime.fromisoformat(date.replace("Z", "+00:00"))
        date_str = date_obj.strftime("%d.%m (%a)")
        
        t_max = temp_max[i]
        t_min = temp_min[i]
        p_sum = precip_sum[i]
        w_max = wind_max[i]
        
        print(f"{date_str}: {t_min:4.0f}…{t_max:4.0f} °C  |  вітер {w_max:4.0f} м/с  |  опади {p_sum:5.1f} мм")
    
    # Hourly forecast (next 12 hours)
    hourly = data.get("hourly", {})
    print("\n⏰ ПОГОДИННИЙ ПРОГНОЗ (наступні 12 годин)")
    print("-" * 60)
    
    times = hourly.get("time", [])
    temps = hourly.get("temperature_2m", [])
    winds = hourly.get("wind_speed_10m", [])
    precs = hourly.get("precipitation", [])
    clouds = hourly.get("cloud_cover", [])
    
    now = datetime.now()
    current_hour = now.hour
    
    print(f"{'Час':<8} | {'Темп':<6} | {'Вітер':<8} | {'Опади':<8} | {'Хмари':<6}")
    print("-" * 60)
    
    for i in range(current_hour, min(current_hour + 12, len(times))):
        if i >= len(times):
            break
        time_obj = datetime.fromisoformat(times[i].replace("Z", "+00:00"))
        hour_str = time_obj.strftime("%H:00")
        
        t = temps[i]
        w = winds[i]
        p = precs[i]
        c = clouds[i]
        
        print(f"{hour_str:<8} | {t:>5.0f} °C | {w:>6.0f} м/с  | {p:>6.1f} мм  | {c:>5.0f} %")
    
    print("\n" + "=" * 60)
    print("💡 Збережено: weather_forecast.txt")
    
    # Save to file
    with open("weather_forecast.txt", "w", encoding="utf-8") as f:
        f.write(f"Прогноз погоди: Димер, Вишгородський район\n")
        f.write(f"{datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
        f.write("=" * 60 + "\n\n")
        
        f.write("ПОТОЧНІ УМОВИ\n")
        f.write(f"Температура: {current.get('temperature_2m', 'N/A')} °C\n")
        f.write(f"Вітер: {wind_speed} м/с, {wind_dir_text}\n")
        f.write(f"Опади: {current.get('precipitation', 'N/A')} мм\n")
        f.write(f"Хмарність: {current.get('cloud_cover', 'N/A')} %\n")
        f.write(f"Точка роси: {current.get('dew_point_2m', 'N/A')} °C\n\n")
        
        f.write("ПРОГНОЗ НА 7 ДНІВ\n")
        for i in range(min(7, len(dates))):
            date_obj = datetime.fromisoformat(dates[i].replace("Z", "+00:00"))
            date_str = date_obj.strftime("%d.%m")
            f.write(f"{date_str}: {temp_min[i]}…{temp_max[i]} °C, вітер {wind_max[i]} м/с, опади {precip_sum[i]} мм\n")


if __name__ == "__main__":
    main()