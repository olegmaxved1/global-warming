import openmeteo_requests, requests
import pandas as pd
import requests_cache
from retry_requests import retry
from datetime import datetime, timezone

# Настройка клиента с кешем и повторами
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

# 1. Функция для получения координат по названию города
def get_coordinates(city_name):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo_params = {
        "name": city_name,
        "count": 1,
        "language": "ru",
        "format": "json"
    }
    
    res = requests.get(geo_url, params=geo_params, timeout=10)
    res.raise_for_status() 
    
    data = res.json()
    if not data.get("results"):
        raise ValueError(f"Город '{city_name}' не найден")
        
    location = data["results"][0]
    return location["latitude"], location["longitude"]

def weather(city):
    
    # 2. Получаем координаты для нужного города
    # city = "Ульяновск"
    lat, lon = get_coordinates(city)

    # 3. Подставляем координаты в словарь params
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m",
        "timezone": "auto"
    }

    responses = openmeteo.weather_api(url, params=params)
    response = responses[0]

    print(f"Город: {city} ({response.Latitude():.2f}°N, {response.Longitude():.2f}°E)")

    # Обработка почасовых данных
    hourly = response.Hourly()
    hourly_temperature_2m = hourly.Variables(0).ValuesAsNumpy()

    hourly_data = {
        "date": pd.date_range(
            start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
            end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
            freq=pd.Timedelta(seconds=hourly.Interval()),
            inclusive="left"
        ),
        "temperature_2m": hourly_temperature_2m
    }

    hourly_dataframe = pd.DataFrame(data=hourly_data)
    now = datetime.now(timezone.utc)
    hourly_dataframe = hourly_dataframe[hourly_dataframe["date"] >= now].reset_index(drop=True)
    # print("\nHourly data\n", hourly_dataframe.head(6))
    print(hourly_dataframe["date"].is_monotonic_increasing)   # True — порядок не нарушен
    print(hourly_dataframe.head(6))                            # сейчас, +1ч, +2ч, … +5ч
    return hourly_dataframe.head()
weather("Ульяновск")
