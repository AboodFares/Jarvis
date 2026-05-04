import requests
from config import DEFAULT_CITY, DEFAULT_LAT, DEFAULT_LON

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WMO_CODES = {
    0: "clear sky",
    1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "icy fog",
    51: "light drizzle", 53: "moderate drizzle", 55: "heavy drizzle",
    61: "light rain", 63: "moderate rain", 65: "heavy rain",
    71: "light snow", 73: "moderate snow", 75: "heavy snow",
    80: "light showers", 81: "moderate showers", 82: "violent showers",
    95: "thunderstorm", 96: "thunderstorm with hail", 99: "severe thunderstorm",
}


def _geocode(city: str) -> tuple[float, float, str]:
    resp = requests.get(GEOCODE_URL, params={"name": city, "count": 1}, timeout=5)
    resp.raise_for_status()
    results = resp.json().get("results")
    if not results:
        raise ValueError(f"City '{city}' not found.")
    r = results[0]
    return r["latitude"], r["longitude"], r["name"]


def get_weather(location: str = "") -> str:
    try:
        if location:
            lat, lon, city = _geocode(location)
        else:
            lat, lon, city = DEFAULT_LAT, DEFAULT_LON, DEFAULT_CITY

        resp = requests.get(
            WEATHER_URL,
            params={
                "latitude": lat,
                "longitude": lon,
                "current_weather": "true",
                "hourly": "relative_humidity_2m",
                "forecast_days": 1,
            },
            timeout=5,
        )
        resp.raise_for_status()
        data = resp.json()
        cw = data["current_weather"]

        temp = cw["temperature"]
        wind = cw["windspeed"]
        code = cw["weathercode"]
        condition = WMO_CODES.get(code, "unknown conditions")

        return (
            f"Current weather in {city}: {condition}, "
            f"{temp}°C, wind {wind} km/h."
        )
    except Exception as e:
        return f"Could not fetch weather: {e}"
