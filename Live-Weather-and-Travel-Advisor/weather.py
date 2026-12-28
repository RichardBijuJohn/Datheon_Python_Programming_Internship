import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
CACHE_FILE = Path(__file__).parent / "cache" / "weather_cache.json"
CACHE_DURATION = timedelta(minutes=30)

WEATHER_DESCRIPTIONS = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing Rime Fog",
    51: "Light Drizzle",
    53: "Moderate Drizzle",
    55: "Dense Drizzle",
    56: "Light Freezing Drizzle",
    57: "Dense Freezing Drizzle",
    61: "Slight Rain",
    63: "Moderate Rain",
    65: "Heavy Rain",
    66: "Light Freezing Rain",
    67: "Heavy Freezing Rain",
    71: "Slight Snowfall",
    73: "Moderate Snowfall",
    75: "Heavy Snowfall",
    77: "Snow Grains",
    80: "Slight Rain Showers",
    81: "Moderate Rain Showers",
    82: "Violent Rain Showers",
    85: "Slight Snow Showers",
    86: "Heavy Snow Showers",
    95: "Thunderstorm",
    96: "Thunderstorm with Slight Hail",
    97: "Heavy Thunderstorm",
    99: "Thunderstorm with Heavy Hail",
}


def display_header():
    """Show the project title and welcome message."""
    print("=" * 54)
    print("LIVE WEATHER AND TRAVEL ADVISOR".center(54))
    print("=" * 54)
    print("Welcome! Search for a city to view its location details.")


def get_city_name():
    """Ask the user for a city name and return the cleaned input."""
    return input("\nEnter a city name: ").strip()


def normalize_city_name(city_name):
    """Make a stable cache key from the entered city name."""
    return " ".join(city_name.strip().lower().split())


def load_cache():
    """Read the saved city entries, or return an empty dictionary."""
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with CACHE_FILE.open("r", encoding="utf-8") as cache_file:
            cache_data = json.load(cache_file)
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError, json.JSONDecodeError):
        print("The weather cache could not be read; fresh data will be requested.")
        return {}

    if not isinstance(cache_data, dict):
        print("The weather cache has an unexpected format; fresh data will be requested.")
        return {}
    return cache_data


def _is_number(value):
    """Return whether a value is a finite number, excluding booleans."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _is_valid_cached_entry(entry):
    """Check that saved location and forecast values can be displayed safely."""
    if not isinstance(entry, dict):
        return False

    location = entry.get("location")
    if not isinstance(location, dict):
        return False
    if (
        not isinstance(location.get("name"), str)
        or not isinstance(location.get("country"), str)
        or not _is_number(location.get("latitude"))
        or not _is_number(location.get("longitude"))
    ):
        return False
    return (
        _is_valid_forecast(entry.get("forecast"))
        and isinstance(entry.get("retrieved_at"), str)
    )


def get_cached_entry(city_name):
    """Return the matching saved entry and whether it is less than 30 minutes old."""
    cache_data = load_cache()
    entry = cache_data.get(normalize_city_name(city_name))
    if entry is None:
        return None, False
    if not _is_valid_cached_entry(entry):
        print("The saved data for this city is invalid; fresh data will be requested.")
        return None, False

    try:
        retrieved_at = datetime.fromisoformat(entry["retrieved_at"])
    except ValueError:
        print("The saved data has an invalid timestamp; fresh data will be requested.")
        return None, False

    if retrieved_at.tzinfo is None:
        retrieved_at = retrieved_at.replace(tzinfo=timezone.utc)
    age = datetime.now(timezone.utc) - retrieved_at.astimezone(timezone.utc)
    if age < timedelta(0):
        print("The saved data has a future timestamp; fresh data will be requested.")
        return None, False
    return entry, age < CACHE_DURATION


def save_cached_entry(city_name, location, forecast):
    """Save a successful forecast while preserving entries for other cities."""
    country = location.get("country")
    if not isinstance(country, str) or not country.strip():
        country = "Country information unavailable"

    entry = {
        "location": {
            "name": location["name"],
            "country": country,
            "latitude": location["latitude"],
            "longitude": location["longitude"],
        },
        "forecast": forecast,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }

    cache_data = load_cache()
    cache_data[normalize_city_name(city_name)] = entry
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with CACHE_FILE.open("w", encoding="utf-8") as cache_file:
            json.dump(cache_data, cache_file, indent=2)
    except (OSError, TypeError, ValueError) as error:
        print(f"Weather data was retrieved, but could not be cached: {error}")


def search_city(city_name):
    """Search the Open-Meteo geocoding service and return its first match."""
    parameters = {
        "name": city_name,
        "count": 1,
        "language": "en",
        "format": "json",
    }

    response = requests.get(GEOCODING_URL, params=parameters, timeout=10)
    response.raise_for_status()
    try:
        data = response.json()
    except ValueError as error:
        raise ValueError("The city search service returned invalid JSON.") from error

    if not isinstance(data, dict):
        raise ValueError("The city search service returned unexpected data.")
    results = data.get("results", [])
    if not isinstance(results, list):
        raise ValueError("The city search service returned unexpected results.")
    if not results:
        return None

    location = results[0]
    if (
        not isinstance(location, dict)
        or not isinstance(location.get("name"), str)
        or not _is_number(location.get("latitude"))
        or not _is_number(location.get("longitude"))
    ):
        raise ValueError("The city search service returned incomplete location data.")
    return location


def display_location(location):
    """Display the selected city's name, country, and coordinates."""
    print("\n" + "-" * 54)
    print("LOCATION DETAILS".center(54))
    print("-" * 54)
    print(f"City:      {location['name']}")
    country = location.get("country") or "Country information unavailable"
    print(f"Country:   {country}")
    print(f"Latitude:  {location['latitude']}")
    print(f"Longitude: {location['longitude']}")
    print("-" * 54)


def fetch_weather(latitude, longitude):
    """Request daily weather details for the next three days."""
    parameters = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": (
            "temperature_2m_max,temperature_2m_min,"
            "precipitation_probability_max,weather_code"
        ),
        "forecast_days": 3,
        "timezone": "auto",
    }

    response = requests.get(FORECAST_URL, params=parameters, timeout=10)
    response.raise_for_status()
    try:
        weather_data = response.json()
    except ValueError as error:
        raise ValueError("The weather service returned invalid JSON.") from error

    if not isinstance(weather_data, dict):
        raise ValueError("The weather service returned unexpected data.")
    daily_data = weather_data.get("daily")
    if not isinstance(daily_data, dict):
        raise ValueError("The weather service did not provide daily forecast data.")

    # Keep one dictionary per day and use None when an API value is missing.
    forecast = []
    for day_index in range(3):
        forecast.append(
            {
                "date": _daily_value(daily_data, "time", day_index),
                "temperature_max": _daily_value(
                    daily_data, "temperature_2m_max", day_index
                ),
                "temperature_min": _daily_value(
                    daily_data, "temperature_2m_min", day_index
                ),
                "precipitation_probability": _daily_value(
                    daily_data, "precipitation_probability_max", day_index
                ),
                "weather_code": _daily_value(
                    daily_data, "weather_code", day_index
                ),
            }
        )

    if not _is_valid_forecast(forecast):
        raise ValueError("The weather service returned an invalid forecast.")
    return forecast


def _daily_value(daily_data, field_name, day_index):
    """Return one daily API value, or None if the field is missing."""
    values = daily_data.get(field_name)
    if isinstance(values, list) and day_index < len(values):
        return values[day_index]
    return None


def _is_valid_forecast(forecast):
    """Check that a forecast has three days of safely displayable values."""
    if not isinstance(forecast, list) or len(forecast) != 3:
        return False

    for day in forecast:
        if not isinstance(day, dict):
            return False
        if not isinstance(day.get("date"), (str, type(None))):
            return False
        if not all(
            _is_number(day.get(field)) or day.get(field) is None
            for field in (
                "temperature_max",
                "temperature_min",
                "precipitation_probability",
            )
        ):
            return False
        weather_code = day.get("weather_code")
        if weather_code is not None and (
            not isinstance(weather_code, int) or isinstance(weather_code, bool)
        ):
            return False
    return True


def weather_code_description(weather_code):
    """Convert a WMO weather code into a readable description."""
    if weather_code is None:
        return "Not available"
    return WEATHER_DESCRIPTIONS.get(
        weather_code, f"Unknown weather condition (code {weather_code})"
    )


def _format_temperature(temperature):
    """Format a temperature in Celsius, or show that it is unavailable."""
    if temperature is None:
        return "Not available"
    return f"{temperature:.1f} C"


def _format_probability(probability):
    """Format a precipitation probability, or show that it is unavailable."""
    if probability is None:
        return "Not available"
    return f"{probability}%"


def generate_travel_advice(day):
    """Create travel suggestions from one day's forecast values."""
    advice = []
    rain_probability = day["precipitation_probability"]
    maximum_temperature = day["temperature_max"]
    minimum_temperature = day["temperature_min"]
    weather_code = day["weather_code"]

    if rain_probability is None:
        advice.append("Rain probability is unavailable; check for updates.")
    elif rain_probability >= 60:
        advice.append("Carry an umbrella; rain is likely.")
    elif rain_probability >= 30:
        advice.append("Be prepared for possible rain.")
    else:
        if maximum_temperature is not None and maximum_temperature > 35:
            advice.append("Hot, mostly dry weather is expected.")
        elif (
            maximum_temperature is not None
            and maximum_temperature <= 35
            and minimum_temperature is not None
            and minimum_temperature >= 15
        ):
            advice.append("Mostly normal weather is expected, with little chance of rain.")
        elif minimum_temperature is not None and minimum_temperature < 15:
            advice.append("Cool weather is expected, with little chance of rain.")
        else:
            advice.append("Rain is unlikely.")

    if maximum_temperature is not None and maximum_temperature > 35:
        advice.append(
            "Carry water and avoid prolonged exposure to the heat."
        )
    if minimum_temperature is not None and minimum_temperature < 15:
        advice.append("Carry a light jacket.")

    if maximum_temperature is None or minimum_temperature is None:
        advice.append("Temperature information is incomplete.")
    elif maximum_temperature <= 35 and minimum_temperature >= 15:
        advice.append("Temperatures are expected to be comfortable.")

    if weather_code in {95, 96, 97, 99}:
        advice.append(
            "Check local weather updates before outdoor activities."
        )
    if weather_code in {71, 73, 75, 77, 85, 86}:
        advice.append("Snowfall may affect travel conditions.")
    if weather_code in {45, 48}:
        advice.append(
            "Fog may reduce visibility; allow extra time and use caution while driving."
        )
    if weather_code in {56, 57, 66, 67}:
        advice.append(
            "Freezing rain may make roads slippery; check local travel conditions."
        )
    if weather_code in {65, 82}:
        advice.append(
            "Heavy rain may reduce visibility and make roads slippery."
        )

    if not advice:
        advice.append("No special travel advice for this day.")
    return advice


def display_travel_advice(day, city_name):
    """Display advice relevant to a single forecast day."""
    print(f"  Travel Advice for {city_name}:")
    for recommendation in generate_travel_advice(day):
        print(f"    - {recommendation}")


def display_forecast(forecast, location):
    """Display the daily forecast in a clear terminal layout."""
    city_name = location["name"]
    print("\n" + "=" * 54)
    print("3-DAY WEATHER FORECAST".center(54))
    print("=" * 54)
    print(f"Forecast for: {city_name}, {location['country']}")
    print("Temperatures are shown in Celsius (C).")

    for day in forecast:
        print(f"\nDate: {day['date'] or 'Not available'}")
        print(f"  Maximum temperature: {_format_temperature(day['temperature_max'])}")
        print(f"  Minimum temperature: {_format_temperature(day['temperature_min'])}")
        print(
            "  Probability of precipitation: "
            f"{_format_probability(day['precipitation_probability'])}"
        )
        print(
            "  Condition: "
            f"{weather_code_description(day['weather_code'])}"
        )
        display_travel_advice(day, city_name)
        print("-" * 54)


def display_request_error(error):
    """Show a short explanation for expected API and response errors."""
    if isinstance(error, requests.Timeout):
        print("The API request timed out. Please try again.")
    elif isinstance(error, requests.ConnectionError):
        print("No internet connection is available; weather data could not be retrieved.")
    elif isinstance(error, requests.HTTPError):
        status_code = getattr(error.response, "status_code", None)
        if status_code is None:
            print("The weather service returned an unsuccessful response.")
        else:
            print(f"The weather service returned an HTTP error ({status_code}).")
    elif isinstance(error, requests.RequestException):
        print(f"The weather service request failed: {error}")
    else:
        print(f"The weather service returned unusable data: {error}")


def display_weather_result(location, forecast, source_message):
    """Display location and forecast information with its source."""
    print(f"\n{source_message}")
    display_location(location)
    display_forecast(forecast, location)


def ask_search_again():
    """Ask whether another city should be searched, validating the response."""
    while True:
        try:
            answer = input("\nSearch for another city? (y/n): ").strip().lower()
        except EOFError:
            return False

        if answer in {"y", "yes"}:
            return True
        if answer in {"n", "no"}:
            return False
        print("Please enter y or n.")


def main():
    """Run the city search, cache lookup, and three-day forecast application."""
    display_header()

    while True:
        try:
            city_name = get_city_name()
        except EOFError:
            print("\nInput ended. Goodbye.")
            return

        if not city_name:
            print("City name cannot be empty. Please try again.")
            continue

        print(f"\nSearching for: {city_name}")
        cached_entry, is_fresh = get_cached_entry(city_name)
        if cached_entry is not None and is_fresh:
            display_weather_result(
                cached_entry["location"],
                cached_entry["forecast"],
                "Using cached weather data (retrieved within the last 30 minutes).",
            )
        else:
            try:
                location = search_city(city_name)
                if location is None:
                    print(f"No matching city was found for '{city_name}'.")
                else:
                    forecast = fetch_weather(
                        location["latitude"], location["longitude"]
                    )
                    save_cached_entry(city_name, location, forecast)
                    display_weather_result(
                        location, forecast, "Weather data retrieved from Open-Meteo."
                    )
            except (
                requests.RequestException,
                ValueError,
                TypeError,
            ) as error:
                display_request_error(error)
                if cached_entry is not None:
                    display_weather_result(
                        cached_entry["location"],
                        cached_entry["forecast"],
                        "Fresh data unavailable; using older cached weather data.",
                    )

        if not ask_search_again():
            print("Goodbye!")
            return


if __name__ == "__main__":
    main()
