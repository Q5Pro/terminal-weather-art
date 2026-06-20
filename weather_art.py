"""
Terminal Weather Art
=====================
Verilen bir şehrin güncel hava durumunu ücretsiz Open-Meteo API'sinden çeker
ve terminalde renkli ASCII art ile görselleştirir. API anahtarı gerekmez.

Kullanım:
    python weather_art.py Istanbul
    python weather_art.py "New York" --units imperial
    python weather_art.py Ankara --forecast   # 5 günlük tahmin de göster

Gereksinimler:
    pip install requests
"""

import argparse
import sys

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

COLORS = {
    "blue": "\033[94m",
    "cyan": "\033[96m",
    "yellow": "\033[93m",
    "gray": "\033[90m",
    "white": "\033[97m",
    "red": "\033[91m",
    "reset": "\033[0m",
    "bold": "\033[1m",
}

# WMO hava durumu kodlarına göre ASCII art ve açıklama eşlemesi
# https://open-meteo.com/en/docs adresindeki WMO kod tablosuna dayanır
WEATHER_ART = {
    "clear": {
        "art": r"""
    \   /
     .-.
  ― (   ) ―
     `-'
    /   \
""",
        "color": "yellow",
        "label": "Açık",
    },
    "partly_cloudy": {
        "art": r"""
   \  /
 _ /"".-.
   \_(   ).
   /(___(__)
""",
        "color": "white",
        "label": "Parçalı Bulutlu",
    },
    "cloudy": {
        "art": r"""
     .--.
  .-(    ).
 (___.__)__)
""",
        "color": "gray",
        "label": "Bulutlu",
    },
    "fog": {
        "art": r"""
 _ - _ - _ -
  _ - _ - _
 _ - _ - _ -
""",
        "color": "gray",
        "label": "Sisli",
    },
    "rain": {
        "art": r"""
     .--.
  .-(    ).
 (___.__)__)
  ‘ ‘ ‘ ‘
 ‘ ‘ ‘ ‘
""",
        "color": "blue",
        "label": "Yağmurlu",
    },
    "snow": {
        "art": r"""
     .--.
  .-(    ).
 (___.__)__)
  *  *  *
 *  *  *
""",
        "color": "white",
        "label": "Karlı",
    },
    "thunderstorm": {
        "art": r"""
     .--.
  .-(    ).
 (___.__)__)
    ⚡‘ ⚡
  ‘  ⚡  ‘
""",
        "color": "yellow",
        "label": "Fırtınalı",
    },
}


def wmo_code_to_category(code: int) -> str:
    if code == 0:
        return "clear"
    elif code in (1, 2):
        return "partly_cloudy"
    elif code == 3:
        return "cloudy"
    elif code in (45, 48):
        return "fog"
    elif code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "rain"
    elif code in (71, 73, 75, 77, 85, 86):
        return "snow"
    elif code in (95, 96, 99):
        return "thunderstorm"
    return "cloudy"


def geocode_city(city: str) -> dict:
    response = requests.get(GEOCODING_URL, params={"name": city, "count": 1, "language": "tr"}, timeout=10)
    response.raise_for_status()
    data = response.json()

    results = data.get("results")
    if not results:
        raise ValueError(f"'{city}' için konum bulunamadı.")

    place = results[0]
    return {
        "name": place["name"],
        "country": place.get("country", ""),
        "latitude": place["latitude"],
        "longitude": place["longitude"],
    }


def fetch_weather(lat: float, lon: float, units: str, forecast: bool) -> dict:
    temp_unit = "fahrenheit" if units == "imperial" else "celsius"
    wind_unit = "mph" if units == "imperial" else "kmh"

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,apparent_temperature",
        "temperature_unit": temp_unit,
        "wind_speed_unit": wind_unit,
        "timezone": "auto",
    }
    if forecast:
        params["daily"] = "temperature_2m_max,temperature_2m_min,weather_code"
        params["forecast_days"] = 5

    response = requests.get(WEATHER_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def render_current(location: dict, weather: dict, units: str):
    current = weather["current"]
    code = current["weather_code"]
    category = wmo_code_to_category(code)
    art_data = WEATHER_ART[category]
    color = COLORS[art_data["color"]]
    temp_symbol = "°F" if units == "imperial" else "°C"
    speed_unit = "mph" if units == "imperial" else "km/sa"

    print(f"\n{COLORS['bold']}{location['name']}, {location['country']}{COLORS['reset']}")
    print(f"{color}{art_data['art']}{COLORS['reset']}")
    print(f"{COLORS['bold']}{art_data['label']}{COLORS['reset']}")
    print(f"Sıcaklık:      {current['temperature_2m']}{temp_symbol}  (hissedilen: {current['apparent_temperature']}{temp_symbol})")
    print(f"Nem:           %{current['relative_humidity_2m']}")
    print(f"Rüzgar:        {current['wind_speed_10m']} {speed_unit}")


def render_forecast(weather: dict, units: str):
    if "daily" not in weather:
        return

    daily = weather["daily"]
    temp_symbol = "°F" if units == "imperial" else "°C"

    print(f"\n{COLORS['bold']}5 Günlük Tahmin{COLORS['reset']}")
    print("-" * 50)
    for i, date in enumerate(daily["time"]):
        code = daily["weather_code"][i]
        category = wmo_code_to_category(code)
        label = WEATHER_ART[category]["label"]
        color = COLORS[WEATHER_ART[category]["color"]]
        tmax = daily["temperature_2m_max"][i]
        tmin = daily["temperature_2m_min"][i]
        print(f"{date}  {color}{label:<18}{COLORS['reset']}  {tmin}{temp_symbol} / {tmax}{temp_symbol}")


def main():
    parser = argparse.ArgumentParser(description="Hava durumunu terminalde ASCII art ile gösterir")
    parser.add_argument("city", type=str, help="Şehir adı (örn. Istanbul, 'New York')")
    parser.add_argument("--units", choices=["metric", "imperial"], default="metric", help="Birim sistemi")
    parser.add_argument("--forecast", action="store_true", help="5 günlük tahmini de göster")
    args = parser.parse_args()

    try:
        location = geocode_city(args.city)
        weather = fetch_weather(location["latitude"], location["longitude"], args.units, args.forecast)
    except requests.exceptions.RequestException as e:
        print(f"Ağ hatası: {e}")
        sys.exit(1)
    except ValueError as e:
        print(str(e))
        sys.exit(1)

    render_current(location, weather, args.units)
    if args.forecast:
        render_forecast(weather, args.units)
    print()


if __name__ == "__main__":
    main()
