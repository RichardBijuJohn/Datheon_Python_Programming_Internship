import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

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


def search_city(city_name):
    """Search the Open-Meteo geocoding service and return its first match."""
    parameters = {
        "name": city_name,
        "count": 1,
        "language": "en",
        "format": "json",
    }

    try:
        response = requests.get(GEOCODING_URL, params=parameters, timeout=10)
        response.raise_for_status()
    except requests.RequestException as error:
        print(f"Could not contact the city search service: {error}")
        return None

    results = response.json().get("results", [])
    if not results:
        return None

    return results[0]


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

    try:
        response = requests.get(FORECAST_URL, params=parameters, timeout=10)
        response.raise_for_status()
        weather_data = response.json()
    except requests.RequestException as error:
        print(f"Could not retrieve the weather forecast: {error}")
        return None
    except ValueError:
        print("The weather service returned an unreadable response.")
        return None

    daily_data = weather_data.get("daily")
    if not isinstance(daily_data, dict):
        print("The weather service did not provide daily forecast information.")
        return None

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

    return forecast


def _daily_value(daily_data, field_name, day_index):
    """Return one daily API value, or None if the field is missing."""
    values = daily_data.get(field_name)
    if isinstance(values, list) and day_index < len(values):
        return values[day_index]
    return None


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

    if not advice:
        advice.append("No special travel advice for this day.")
    return advice


def display_travel_advice(day):
    """Display advice relevant to a single forecast day."""
    print("  Travel Advice:")
    for recommendation in generate_travel_advice(day):
        print(f"    - {recommendation}")


def display_forecast(forecast):
    """Display the daily forecast in a clear terminal layout."""
    print("\n" + "=" * 54)
    print("3-DAY WEATHER FORECAST".center(54))
    print("=" * 54)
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
        display_travel_advice(day)
        print("-" * 54)


def main():
    """Run the city search and three-day forecast application."""
    display_header()
    city_name = get_city_name()

    if not city_name:
        print("City name cannot be empty.")
        return

    print(f"\nSearching for: {city_name}")
    location = search_city(city_name)
    if location is None:
        print(f"No matching city was found for '{city_name}'.")
        return

    display_location(location)
    forecast = fetch_weather(location["latitude"], location["longitude"])
    if forecast is not None:
        display_forecast(forecast)


if __name__ == "__main__":
    main()
