"""
Backtest v1 (loop-based)
Buys on a bullish MA20/MA50 crossover, sells on a bearish crossover,
and compares the result against Buy & Hold.

See backtest_v2.py for the improved vectorized version with Sharpe ratio,
max drawdown, and win rate.
"""

import pandas as pd
import yfinance as yf


def backtest(ticker, period="1y"):
    stock = yf.download(ticker, period=period, progress=False)
    if isinstance(stock.columns, pd.MultiIndex):
        stock.columns = stock.columns.get_level_values(0)

    if stock.empty:
        print(f"No data found for '{ticker}'.")
        return

    stock["MA20"] = stock["Close"].rolling(20).mean()
    stock["MA50"] = stock["Close"].rolling(50).mean()

    position = False
    buy_price = 0
    total_return = 1  # growth of $1

    print(f"\n{ticker} Backtest Results:")

    for i in range(50, len(stock)):
        ma20_today = float(stock["MA20"].iloc[i])
        ma50_today = float(stock["MA50"].iloc[i])
        ma20_yesterday = float(stock["MA20"].iloc[i - 1])
        ma50_yesterday = float(stock["MA50"].iloc[i - 1])
        close_price = float(stock["Close"].iloc[i])

        # Bullish crossover -> BUY
        if ma20_yesterday < ma50_yesterday and ma20_today > ma50_today and not position:
            buy_price = close_price
            position = True
            print(f"BUY  | {stock.index[i].date()} | ${buy_price:.2f}")

        # Bearish crossover -> SELL
        elif ma20_yesterday > ma50_yesterday and ma20_today < ma50_today and position:
            sell_price = close_price
            profit_pct = ((sell_price - buy_price) / buy_price) * 100
            total_return *= sell_price / buy_price
            print(
                f"SELL | {stock.index[i].date()} | ${sell_price:.2f} | Return: {profit_pct:.2f}%"
            )
            position = False

    strategy_return = (total_return - 1) * 100

    start_price = float(stock["Close"].iloc[0])
    end_price = float(stock["Close"].iloc[-1])
    buy_hold_return = ((end_price - start_price) / start_price) * 100

    print("\n----------------------")
    print(f"Strategy Return: {strategy_return:.2f}%")
    print(f"Buy & Hold Return: {buy_hold_return:.2f}%")


if __name__ == "__main__":
    tickers = ["AAPL", "MSFT", "NVDA", "META", "GOOGL"]
    for ticker in tickers:
        backtest(ticker)
