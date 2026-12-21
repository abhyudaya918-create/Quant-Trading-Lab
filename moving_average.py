"""
Moving Average Signal Tool
Calculates MA20 and MA50, shows the current BUY/SELL signal,
and detects fresh bullish/bearish crossovers.
"""

import pandas as pd
import yfinance as yf


def load_data(ticker, period="6mo"):
    stock = yf.download(ticker, period=period, progress=False)
    if isinstance(stock.columns, pd.MultiIndex):
        stock.columns = stock.columns.get_level_values(0)
    return stock


def main(ticker="AAPL"):
    stock = load_data(ticker)

    if stock.empty:
        print(f"No data found for '{ticker}'.")
        return

    stock["MA20"] = stock["Close"].rolling(20).mean()
    stock["MA50"] = stock["Close"].rolling(50).mean()

    print(f"\n{ticker} - most recent data")
    print(stock[["Close", "MA20", "MA50"]].tail())

    ma20_today = float(stock["MA20"].iloc[-1])
    ma50_today = float(stock["MA50"].iloc[-1])
    ma20_yesterday = float(stock["MA20"].iloc[-2])
    ma50_yesterday = float(stock["MA50"].iloc[-2])

    # Current trend signal
    if ma20_today > ma50_today:
        print("\nSIGNAL: BUY")
    else:
        print("\nSIGNAL: SELL")

    # Crossover detection: did the lines cross between yesterday and today?
    if ma20_yesterday < ma50_yesterday and ma20_today > ma50_today:
        print("NEW BULLISH CROSSOVER")
    elif ma20_yesterday > ma50_yesterday and ma20_today < ma50_today:
        print("NEW BEARISH CROSSOVER")
    else:
        print("NO NEW CROSSOVER")


if __name__ == "__main__":
    main("AAPL")
