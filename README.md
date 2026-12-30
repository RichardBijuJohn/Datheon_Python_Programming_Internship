# Datheon Python Programming Internship

This repository contains small, beginner-friendly Python projects created
during the Datheon Python Programming Internship. Each project is kept in its
own folder and demonstrates practical programming concepts through a
terminal-based application.

## Projects

| Project | Overview |
| --- | --- |
| [Hangman Game](./Hangman-Game/README.md) | A word-guessing game with a supplied word list, six incorrect attempts, hints, and a menu. |
| [Investment Portfolio Tracker](./Investment-Portfolio-Tracker/README.md) | Validates stock tickers against the supplied company dataset, calculates portfolio performance from user entries, and exports a CSV report. |
| [Automated File Organizer](./Automated-File-Organizer/README.md) | Previews or organizes files in a directory selected by the user, with dry-run support and safe handling of name conflicts. |
| [Live Weather and Travel Advisor](./Live-Weather-and-Travel-Advisor/README.md) | Looks up a city, displays a three-day Open-Meteo forecast, and gives weather-based travel suggestions with 30-minute caching. |

## Repository structure

```text
Datheon_Python_Programming_Internship/
├── Hangman-Game/
├── Investment-Portfolio-Tracker/
├── Automated-File-Organizer/
├── Live-Weather-and-Travel-Advisor/
└── README.md
```

Each project folder has its own README with project details and instructions.
Data files and generated reports belong to their respective project folders;
for example, Hangman reads its words from `words.txt`, the portfolio tracker
uses `stocks.csv` and writes `portfolio_summary.csv`, and the weather app
creates its cache folder when needed.

## Python concepts covered

Across the projects, you can explore functions and modular program structure,
strings and input validation, loops and conditionals, lists, sets and
dictionaries, file handling, CSV and JSON data, exception handling, and
working with a public web API.

## Requirements and running a project

Install and run projects individually from the repository root:

```text
python Hangman-Game/hangman.py
python Investment-Portfolio-Tracker/portfolio.py
python Automated-File-Organizer/organizer.py
```

The weather advisor uses the `requests` package. Install its requirement, then
run the app:

```text
python -m pip install -r Live-Weather-and-Travel-Advisor/requirements.txt
python Live-Weather-and-Travel-Advisor/weather.py
```

Python 3 is required. On Windows, use `py` instead of `python` if that is the
Python launcher available on your system. Refer to each project's README for
its input instructions and safe testing guidance.
