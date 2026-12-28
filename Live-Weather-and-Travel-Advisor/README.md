# Live Weather and Travel Advisor

A beginner-friendly terminal application that finds a city, displays its
location, retrieves a three-day forecast, and gives weather-based travel
recommendations for each day.

## Features

- Searches for cities with the Open-Meteo Geocoding API.
- Displays the selected city, country, latitude, and longitude.
- Shows three days of maximum and minimum temperatures, precipitation
  probability, and readable weather conditions.
- Adapts travel suggestions to the selected city's forecast, including rain,
  heat, cold, fog, freezing rain, thunderstorms, and snowfall.
- Caches successful results in `cache/weather_cache.json` for 30 minutes.
  Separate normalized city names keep cache entries independent.
- Uses fresh cached results without making another API request and can show
  older cached data if an API request fails.
- Handles empty city names, unknown cities, timeouts, connection problems,
  unsuccessful HTTP responses, and malformed API or cache data.
- Lets the user search for another city or exit.

## Project structure

```text
Live-Weather-and-Travel-Advisor/
├── weather.py
├── requirements.txt
├── README.md
└── cache/                  # Created automatically when the app checks the cache
    └── weather_cache.json  # Created automatically after a successful request
```

## Requirements and installation

- Python 3
- `requests` (listed in `requirements.txt`)

Open the project folder in VS Code, open **Terminal > New Terminal**, and run:

```text
python -m pip install -r requirements.txt
```

## Run the application

```text
python weather.py
```

On Windows, `py weather.py` can be used if `python` is not the launcher
command. Enter a city name, review the forecast and recommendations, then
choose whether to search for another city.

## APIs and caching

The app uses the free Open-Meteo [Geocoding API](https://open-meteo.com/en/docs/geocoding-api)
to find the city and the [Forecast API](https://open-meteo.com/en/docs) to
retrieve weather data. No API key is required.

Successful results are stored locally with the city, country, forecast, and
retrieval time. Entries are considered fresh for less than 30 minutes. Cache
files are only written after a valid forecast is received; unreadable cache
files are ignored and the app attempts a fresh request.
