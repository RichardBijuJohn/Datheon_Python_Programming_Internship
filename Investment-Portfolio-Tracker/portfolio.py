import csv
import math
import os
import shutil
import sys
from pathlib import Path


STOCKS_FILE = Path(__file__).parent / "stocks.csv"
SUMMARY_FILE = Path(__file__).parent / "portfolio_summary.csv"
REQUIRED_COLUMNS = ["Symbol", "Security", "GICS Sector"]
SUMMARY_COLUMNS = [
    "Ticker",
    "Company Name",
    "Sector",
    "Purchase Price",
    "Quantity",
    "Current Price",
    "Total Investment",
    "Current Value",
    "Profit/Loss",
    "Percentage Gain/Loss",
    "Performance Status",
    "Record Type",
    "Total Different Stocks",
    "Total Shares Held",
    "Total Invested Capital",
    "Total Current Market Value",
    "Overall Profit/Loss",
    "Overall Percentage Return",
    "Overall Status",
]

STATUS_COLORS = {
    "PROFIT": "32",
    "LOSS": "31",
    "NO CHANGE": "33",
}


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


def color_text(text, color_code):
    """Color text in interactive terminals, and return plain text otherwise."""
    supports_color = (
        sys.stdout.isatty()
        and "NO_COLOR" not in os.environ
        and os.environ.get("TERM") != "dumb"
    )
    if os.name == "nt":
        supports_color = supports_color and (
            os.environ.get("WT_SESSION")
            or os.environ.get("ANSICON")
            or os.environ.get("TERM_PROGRAM") == "vscode"
            or os.environ.get("ConEmuANSI", "").upper() == "ON"
        )

    if supports_color:
        return f"\033[{color_code}m{text}\033[0m"
    return text


def display_startup():
    """Show a centered application title."""
    width = min(shutil.get_terminal_size((80, 20)).columns, 72)
    title = "Welcome to your portfolio management system!"
    print()
    print(color_text("=" * width, "33"))
    print(color_text(title.center(width), "33"))
    print(color_text("=" * width, "33"))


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
        print("\n" + "-" * 56)
        ticker = input("Stock symbol (or type 'done' to finish): ").strip().upper()
        if ticker == "DONE":
            return None

        stock = validate_ticker(ticker, stock_data)
        if stock is None:
            print(f"Stock symbol '{ticker}' was not found. Please try again.")
            continue

        print("\nStock details")
        print(f"  Company name: {stock['Security']}")
        print(f"  Sector: {stock['GICS Sector']}")
        purchase_price = get_positive_number("  Purchase price per share ($): ")
        quantity = get_positive_number("  Number of shares: ")
        current_price = get_positive_number("  Current market price per share ($): ")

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
    calculated_holding["Performance Status"] = get_performance_status(
        profit_or_loss
    )
    return calculated_holding


def get_performance_status(profit_or_loss):
    """Return a readable status for a positive, negative, or zero result."""
    if profit_or_loss > 0:
        return "PROFIT"
    elif profit_or_loss < 0:
        return "LOSS"
    else:
        return "NO CHANGE"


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
        "Total Different Stocks": len(calculated_holdings),
        "Total Shares Held": sum(
            holding["Quantity"] for holding in calculated_holdings.values()
        ),
        "Total Investment": total_investment,
        "Current Value": total_current_value,
        "Profit/Loss": overall_profit_or_loss,
        "Percentage Gain/Loss": overall_percentage_gain_loss,
        "Overall Status": get_performance_status(overall_profit_or_loss),
    }


def format_money(amount):
    """Format a monetary amount with two decimal places."""
    return f"${amount:,.2f}"


def format_signed_money(amount):
    """Format money with an explicit plus or minus sign."""
    if amount < 0:
        return f"-{format_money(abs(amount))}"
    return f"+{format_money(amount)}"


def display_portfolio(calculated_portfolio):
    """Display the calculated holdings table and overall portfolio totals."""
    table_width = 73
    print()
    print(color_text("=" * table_width, "33"))
    print(color_text("PORTFOLIO HOLDINGS".center(table_width), "33"))
    print(color_text("=" * table_width, "33"))
    print(
        f"{'STOCK':<6} {'SHARES':>7} {'BUY/SHARE':>10} {'NOW/SHARE':>10} "
        f"{'INVESTED':>11} {'MARKET VALUE':>12} {'P/L':>11}"
    )
    print("-" * table_width)

    for holding in calculated_portfolio["Holdings"].values():
        profit_or_loss = holding["Profit/Loss"]
        row = (
            f"{holding['Ticker']:<6} "
            f"{holding['Quantity']:>7g} "
            f"{format_money(holding['Purchase Price']):>10} "
            f"{format_money(holding['Current Price']):>10} "
            f"{format_money(holding['Total Investment']):>11} "
            f"{format_money(holding['Current Value']):>12} "
            f"{format_signed_money(profit_or_loss):>11}"
        )
        print(row)

    print("\n" + "-" * table_width)
    print(color_text("RETURNS & PERFORMANCE", "33"))
    for holding in calculated_portfolio["Holdings"].values():
        status = holding["Performance Status"]
        colored_status = color_text(status, STATUS_COLORS[status])
        print(
            f"{holding['Ticker']:<6} "
            f"Return: {holding['Percentage Gain/Loss']:+.2f}%  "
            f"Status: {colored_status}"
        )

    print("\n" + "=" * table_width)
    print(color_text("PORTFOLIO OVERVIEW", "33"))
    print("=" * table_width)
    print(
        f"{'TOTAL INVESTMENT':<27}"
        f"{format_money(calculated_portfolio['Total Investment'])}"
    )
    print(
        f"{'CURRENT MARKET VALUE':<27}"
        f"{format_money(calculated_portfolio['Current Value'])}"
    )
    print(
        f"{'TOTAL PROFIT / LOSS':<27}"
        f"{format_signed_money(calculated_portfolio['Profit/Loss'])}"
    )
    print(
        f"{'OVERALL RETURN':<27}"
        f"{calculated_portfolio['Percentage Gain/Loss']:+.2f}%"
    )
    print(
        f"{'NUMBER OF STOCKS':<27}"
        f"{calculated_portfolio['Total Different Stocks']}"
    )
    print(
        f"{'TOTAL SHARES':<27}"
        f"{calculated_portfolio['Total Shares Held']:g}"
    )
    overall_status = calculated_portfolio["Overall Status"]
    print(
        f"{'OVERALL STATUS':<27}"
        f"{color_text(overall_status, STATUS_COLORS[overall_status])}"
    )
    print("=" * table_width)


def export_to_csv(calculated_portfolio, output_file=None):
    """Append calculated holdings to a CSV file, adding headers when needed."""
    if output_file is None:
        output_file = SUMMARY_FILE
    output_file = Path(output_file)

    try:
        write_header = not output_file.exists() or output_file.stat().st_size == 0
        if not write_header:
            with output_file.open("r", encoding="utf-8-sig", newline="") as csv_file:
                existing_columns = next(csv.reader(csv_file), [])
            if existing_columns != SUMMARY_COLUMNS:
                raise ValueError(
                    f"{output_file.name} has an unexpected header. "
                    "Preserve or migrate existing data before exporting."
                )

        with output_file.open("a", encoding="utf-8", newline="") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=SUMMARY_COLUMNS)
            if write_header:
                writer.writeheader()

            for holding in calculated_portfolio["Holdings"].values():
                writer.writerow(
                    {
                        "Record Type": "Holding",
                        "Ticker": holding["Ticker"],
                        "Company Name": holding["Company Name"],
                        "Sector": holding["Sector"],
                        "Purchase Price": f"{holding['Purchase Price']:.2f}",
                        "Quantity": f"{holding['Quantity']:g}",
                        "Current Price": f"{holding['Current Price']:.2f}",
                        "Total Investment": f"{holding['Total Investment']:.2f}",
                        "Current Value": f"{holding['Current Value']:.2f}",
                        "Profit/Loss": f"{holding['Profit/Loss']:.2f}",
                        "Percentage Gain/Loss": (
                            f"{holding['Percentage Gain/Loss']:.2f}"
                        ),
                        "Performance Status": holding["Performance Status"],
                    }
                )

            writer.writerow(
                {
                    "Record Type": "Portfolio Summary",
                    "Total Different Stocks": (
                        calculated_portfolio["Total Different Stocks"]
                    ),
                    "Total Shares Held": (
                        f"{calculated_portfolio['Total Shares Held']:g}"
                    ),
                    "Total Invested Capital": (
                        f"{calculated_portfolio['Total Investment']:.2f}"
                    ),
                    "Total Current Market Value": (
                        f"{calculated_portfolio['Current Value']:.2f}"
                    ),
                    "Overall Profit/Loss": (
                        f"{calculated_portfolio['Profit/Loss']:.2f}"
                    ),
                    "Overall Percentage Return": (
                        f"{calculated_portfolio['Percentage Gain/Loss']:.2f}"
                    ),
                    "Overall Status": calculated_portfolio["Overall Status"],
                }
            )
    except (OSError, csv.Error, ValueError) as error:
        print(f"Could not write portfolio summary to {output_file}: {error}")
        return False

    return True


def main():
    """Load company data and collect holding details."""
    display_startup()
    stock_data = load_stock_data()
    if not stock_data:
        return

    portfolio = {}
    print(f"\nCompany reference loaded: {len(stock_data)} records.")
    print("Enter stock details below. Type 'done' when you have finished.")

    while True:
        holding = get_stock_details(stock_data)
        if holding is None:
            break
        if add_holding(portfolio, holding):
            print(
                color_text(
                    f"[OK] {holding['Ticker']} added to your portfolio.",
                    "32",
                )
            )

    if portfolio:
        calculated_portfolio = calculate_portfolio(portfolio)
        display_portfolio(calculated_portfolio)
        if export_to_csv(calculated_portfolio):
            print("\nPortfolio report successfully saved!")
            print(f"File: {SUMMARY_FILE.name}")
    else:
        print("\nNo stock holdings were entered. No report was exported.")


if __name__ == "__main__":
    main()
