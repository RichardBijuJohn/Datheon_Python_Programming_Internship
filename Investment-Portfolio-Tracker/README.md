# Investment Portfolio Tracker

## Phase 1: Inspect and load the stock dataset

The supplied dataset is saved as `stocks.csv`. Its columns are:

1. `Symbol` — stock ticker
2. `Security` — company name
3. `GICS Sector` — company sector
4. `GICS Sub-Industry`
5. `Headquarters Location`
6. `Date added`
7. `CIK`
8. `Founded`

The file contains 503 company records. It contains company information, not stock prices. `load_stock_data()` uses Python's built-in `csv.DictReader` to load each record as a dictionary.

## Phase 2: Ticker validation and company lookup

`validate_ticker()` removes surrounding spaces and matches ticker symbols without case sensitivity. A recognized ticker displays its company name and sector; an unknown ticker is rejected with a message.

## Phase 3: Enter holding details

Enter ticker symbols one at a time; type `done` when you have finished. The program validates each symbol against `stocks.csv`, then asks for purchase price, share quantity, and current price. Numeric inputs must be positive finite numbers. This phase stores each distinct ticker in a portfolio dictionary; repeated tickers are not silently allowed to overwrite an existing entry.

## Phase 4: Portfolio calculations

`calculate_holding()` adds total investment, current value, profit or loss, and percentage gain or loss for one holding. `calculate_portfolio()` calculates those values for every holding and returns the combined investment, current value, profit or loss, and percentage return. Calculations keep their numeric precision; `display_portfolio()` formats amounts to two decimal places.

## Phase 5: Dynamic portfolio report

`display_portfolio()` creates a table from the entered holdings, followed by portfolio totals. It calculates the number of unique tickers, shares held, overall return, and PROFIT, LOSS, or NO CHANGE status for each holding and for the portfolio. Monetary values and percentages are formatted to two decimal places.

## Phase 6: CSV export

After displaying a non-empty portfolio, the program appends one CSV row per holding plus a portfolio summary row to `portfolio_summary.csv`. It writes the column header if the file is missing or empty, preserves records from previous runs, and checks that an existing header matches the current CSV format. Numeric monetary values and percentages are saved to two decimal places.

## Verification

The input-to-report-to-CSV flow was tested with user-entered holdings. Tests covered invalid tickers and prices, gain/loss/no-change statuses, overall totals, CSV consistency and append behavior, and protection of files with a different existing CSV header.

## Project files

```text
Investment-Portfolio-Tracker/
├── portfolio.py
├── stocks.csv
├── portfolio_summary.csv
└── README.md
```

`portfolio_summary.csv` starts with columns for the holding details, per-stock status, and overall portfolio totals. Each completed run appends rows calculated from the user's entered holdings.

## Run the application in VS Code

1. Open the `Investment-Portfolio-Tracker` folder in VS Code.
2. Open **Terminal > New Terminal**.
3. Run `python portfolio.py` (or `py portfolio.py` on Windows).
4. Enter a ticker such as `AAPL` or `mmm`, then provide the requested values.
5. Enter another ticker or type `done` to finish.

The terminal report uses a compact holdings table and a separate portfolio overview. Status colors are used when the terminal supports ANSI colors; otherwise, statuses are displayed as plain text.
