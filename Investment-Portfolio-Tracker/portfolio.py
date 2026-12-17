import csv
import math
from pathlib import Path


STOCKS_FILE = Path(__file__).parent / "stocks.csv"
REQUIRED_COLUMNS = ["Symbol", "Security", "GICS Sector"]


def load_stock_data():
    """Load company information from stocks.csv into a list of dictionaries."""
    try:
        with STOCKS_FILE.open("r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)

            if reader.fieldnames is None:
                print("The stock dataset is empty or has no header row.")
                return []

            missing_columns = [
                column for column in REQUIRED_COLUMNS
                if column not in reader.fieldnames
            ]
            if missing_columns:
                raise ValueError(
                    "stocks.csv is missing required columns: "
                    + ", ".join(missing_columns)
                )

            stock_data = list(reader)
    except OSError as error:
        print(f"Could not read {STOCKS_FILE.name}: {error}")
        return []

    if not stock_data:
        print("No company records were found in stocks.csv.")

    return stock_data


def validate_ticker(ticker, stock_data):
    """Return the matching company record, or None for an unknown ticker."""
    normalized_ticker = ticker.strip().upper()
    for stock in stock_data:
        if stock["Symbol"].strip().upper() == normalized_ticker:
            return stock
    return None


def get_positive_number(prompt):
    """Keep prompting until the user enters a positive finite number."""
    while True:
        value_text = input(prompt).strip()
        try:
            value = float(value_text)
        except ValueError:
            print("Please enter a valid number.")
            continue

        if not math.isfinite(value) or value <= 0:
            print("The value must be a positive number.")
            continue

        return value


def get_stock_details(stock_data):
    """Collect and return one holding, or None when the user is finished."""
    while True:
        ticker = input(
            "Enter a ticker symbol, or type 'done' to finish: "
        ).strip().upper()
        if ticker == "DONE":
            return None

        stock = validate_ticker(ticker, stock_data)
        if stock is None:
            print(f"Ticker '{ticker}' was not found. Please try again.")
            continue

        print(f"Company: {stock['Security']}")
        print(f"Sector: {stock['GICS Sector']}")
        purchase_price = get_positive_number("Purchase price per share: $")
        quantity = get_positive_number("Number of shares: ")
        current_price = get_positive_number("Current market price per share: $")

        return {
            "Ticker": stock["Symbol"].strip().upper(),
            "Company Name": stock["Security"],
            "Sector": stock["GICS Sector"],
            "Purchase Price": purchase_price,
            "Quantity": quantity,
            "Current Price": current_price,
        }


def add_holding(portfolio, holding):
    """Add a holding by ticker, without silently replacing an existing entry."""
    ticker = holding["Ticker"]
    if ticker in portfolio:
        print(
            f"{ticker} is already in this portfolio. "
            "Combine those shares in one entry."
        )
        return False

    portfolio[ticker] = holding
    return True


def calculate_holding(holding):
    """Return a holding with its investment value and profit/loss fields."""
    calculated_holding = holding.copy()
    total_investment = holding["Purchase Price"] * holding["Quantity"]
    current_value = holding["Current Price"] * holding["Quantity"]
    profit_or_loss = current_value - total_investment

    calculated_holding["Total Investment"] = total_investment
    calculated_holding["Current Value"] = current_value
    calculated_holding["Profit/Loss"] = profit_or_loss
    calculated_holding["Percentage Gain/Loss"] = (
        profit_or_loss / total_investment
    ) * 100
    return calculated_holding


def calculate_portfolio(portfolio):
    """Calculate each holding and return overall portfolio totals."""
    calculated_holdings = {}
    for ticker, holding in portfolio.items():
        calculated_holdings[ticker] = calculate_holding(holding)

    total_investment = sum(
        holding["Total Investment"] for holding in calculated_holdings.values()
    )
    total_current_value = sum(
        holding["Current Value"] for holding in calculated_holdings.values()
    )
    overall_profit_or_loss = total_current_value - total_investment
    if total_investment:
        overall_percentage_gain_loss = (
            overall_profit_or_loss / total_investment
        ) * 100
    else:
        overall_percentage_gain_loss = 0

    return {
        "Holdings": calculated_holdings,
        "Total Investment": total_investment,
        "Current Value": total_current_value,
        "Profit/Loss": overall_profit_or_loss,
        "Percentage Gain/Loss": overall_percentage_gain_loss,
    }


def format_signed_money(amount):
    """Format money with an explicit plus or minus sign."""
    if amount < 0:
        return f"-${abs(amount):,.2f}"
    return f"+${amount:,.2f}"


def display_portfolio(calculated_portfolio):
    """Display each calculated holding and the overall portfolio summary."""
    print("\n" + "=" * 48)
    print("INVESTMENT PORTFOLIO")
    print("=" * 48)

    for holding in calculated_portfolio["Holdings"].values():
        print(f"\nTicker: {holding['Ticker']}")
        print(f"Company: {holding['Company Name']}")
        print(f"Sector: {holding['Sector']}")
        print(f"Purchase Price: ${holding['Purchase Price']:,.2f}")
        print(f"Quantity: {holding['Quantity']:g}")
        print(f"Current Price: ${holding['Current Price']:,.2f}")
        print(f"Total Investment: ${holding['Total Investment']:,.2f}")
        print(f"Current Value: ${holding['Current Value']:,.2f}")
        print(f"Profit/Loss: {format_signed_money(holding['Profit/Loss'])}")
        print(
            "Gain/Loss: "
            f"{holding['Percentage Gain/Loss']:+.2f}%"
        )
        print("-" * 48)

    print("\nPORTFOLIO SUMMARY")
    print(f"Total Investment: ${calculated_portfolio['Total Investment']:,.2f}")
    print(f"Current Portfolio Value: ${calculated_portfolio['Current Value']:,.2f}")
    print(f"Overall Profit/Loss: {format_signed_money(calculated_portfolio['Profit/Loss'])}")
    print(
        "Overall Return: "
        f"{calculated_portfolio['Percentage Gain/Loss']:+.2f}%"
    )
    print("=" * 48)


def main():
    """Load company data and collect holding details."""
    stock_data = load_stock_data()
    if not stock_data:
        return

    portfolio = {}
    print(f"Loaded {len(stock_data)} company records from {STOCKS_FILE.name}.")
    print("Enter holding details. Type 'done' when you have finished.")

    while True:
        holding = get_stock_details(stock_data)
        if holding is None:
            break
        if add_holding(portfolio, holding):
            print(f"Added {holding['Ticker']} to the portfolio.")

    print(f"Collected {len(portfolio)} holding(s).")
    if portfolio:
        calculated_portfolio = calculate_portfolio(portfolio)
        display_portfolio(calculated_portfolio)


if __name__ == "__main__":
    main()
