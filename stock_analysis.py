"""
Stock Analysis Tool
Enter a ticker and get key statistics for the last year:
highest/lowest price, average close, total return, and volatility.
"""

import numpy as np
import pandas as pd
import yfinance as yf


def load_data(ticker, period="1y"):
    """Download price data and flatten yfinance's MultiIndex columns if present."""
    stock = yf.download(ticker, period=period, progress=False)
    if isinstance(stock.columns, pd.MultiIndex):
        stock.columns = stock.columns.get_level_values(0)
    return stock


def main():
    ticker = input("Enter ticker: ").upper().strip()
    stock = load_data(ticker)

    if stock.empty:
        print(f"No data found for '{ticker}'. Check the ticker symbol.")
        return

    highest_price = float(stock["High"].max())
    lowest_price = float(stock["Low"].min())
    average_close = float(stock["Close"].mean())

    start_price = float(stock["Close"].iloc[0])
    end_price = float(stock["Close"].iloc[-1])
    total_return = ((end_price - start_price) / start_price) * 100

    # Standard deviation of closing price (price volatility)
    volatility = float(stock["Close"].std())

    # Annualized volatility of daily returns (the more standard measure in finance)
    daily_returns = stock["Close"].pct_change().dropna()
    annual_volatility = float(daily_returns.std() * np.sqrt(252) * 100)

    print(f"\nStock Analysis: {ticker}")
    print("-" * 30)
    print(f"Highest Price: {highest_price:.2f}")
    print(f"Lowest Price: {lowest_price:.2f}")
    print(f"Average Close: {average_close:.2f}")
    print(f"Total Return (%): {total_return:.2f}")
    print(f"Volatility (price std dev): {volatility:.2f}")
    print(f"Annualized Volatility (%): {annual_volatility:.2f}")


if __name__ == "__main__":
    main()
