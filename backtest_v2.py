"""
Backtest v2 - vectorized, with Sharpe ratio, max drawdown, and win rate.

Upgrades over backtest.py:
1. Vectorized signal/return math (no row-by-row loop for the calculations)
2. Sharpe ratio (risk-adjusted return)
3. Max drawdown (worst peak-to-trough loss)
4. Win rate (% of trades that were profitable)
5. Strategy and Buy & Hold are measured over the SAME window (fair comparison)
"""

import numpy as np
import pandas as pd
import yfinance as yf


def backtest(ticker, period="1y"):
    # --- 1. Download data ---
    stock = yf.download(ticker, period=period, progress=False)

    # yfinance can return MultiIndex columns (field, ticker) - flatten them
    if isinstance(stock.columns, pd.MultiIndex):
        stock.columns = stock.columns.get_level_values(0)

    if stock.empty:
        raise ValueError(f"No data found for {ticker}")

    # --- 2. Moving averages ---
    stock["MA20"] = stock["Close"].rolling(20).mean()
    stock["MA50"] = stock["Close"].rolling(50).mean()

    # --- 3. VECTORIZED signal: 1 = we want to hold the stock, 0 = cash ---
    stock["Signal"] = (stock["MA20"] > stock["MA50"]).astype(int)

    # --- 4. Daily returns ---
    stock["Return"] = stock["Close"].pct_change()

    # --- 5. Position actually held each day ---
    # shift(1): today's position is decided by YESTERDAY's signal.
    # This avoids look-ahead bias - you can't trade on information you don't have yet.
    stock["Position"] = stock["Signal"].shift(1)
    stock["Prev_Close"] = stock["Close"].shift(1)
    stock["Strategy_Return"] = stock["Position"] * stock["Return"]

    # --- 6. Keep only days where MA50 exists ---
    # Both strategy and Buy & Hold are measured over this same window.
    stock = stock.dropna(subset=["MA50", "Position", "Return"])

    if len(stock) < 2:
        raise ValueError(f"Not enough data for {ticker}")

    daily_returns = stock["Strategy_Return"]

    # --- 7. Sharpe ratio: avg daily return / std of daily returns, annualized ---
    if daily_returns.std() != 0:
        sharpe_ratio = (daily_returns.mean() / daily_returns.std()) * np.sqrt(252)
    else:
        sharpe_ratio = 0.0

    # --- 8. Max drawdown ---
    cumulative = (1 + daily_returns).cumprod()  # growth of $1
    rolling_max = cumulative.cummax()
    drawdown = (cumulative - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100

    # --- 9. Total returns ---
    strategy_total_return = (cumulative.iloc[-1] - 1) * 100
    buy_hold_return = ((1 + stock["Return"]).cumprod().iloc[-1] - 1) * 100

    # --- 10. Win rate - needs individual trades, so a small loop is fine here ---
    # Entry/exit happen at the close of the day the signal fired
    # (the previous day's close relative to the day we start/stop earning returns).
    trades = []
    in_trade = False
    entry_price = 0.0

    for i in range(len(stock)):
        pos = stock["Position"].iloc[i]
        prev_close = float(stock["Prev_Close"].iloc[i])

        if pos == 1 and not in_trade:
            entry_price = prev_close
            in_trade = True
        elif pos == 0 and in_trade:
            trades.append(prev_close / entry_price - 1)
            in_trade = False

    # A trade still open at the end is marked to the last close
    if in_trade:
        trades.append(float(stock["Close"].iloc[-1]) / entry_price - 1)

    win_rate = (sum(t > 0 for t in trades) / len(trades) * 100) if trades else 0.0

    # --- Results ---
    print(f"\n{ticker} Backtest Results ({period})")
    print("-" * 40)
    print(f"Strategy Return:     {strategy_total_return:.2f}%")
    print(f"Buy & Hold Return:   {buy_hold_return:.2f}%")
    print(f"Sharpe Ratio:        {sharpe_ratio:.2f}")
    print(f"Max Drawdown:        {max_drawdown:.2f}%")
    print(f"Number of Trades:    {len(trades)}")
    print(f"Win Rate:            {win_rate:.2f}%")

    return {
        "ticker": ticker,
        "strategy_return": strategy_total_return,
        "buy_hold_return": buy_hold_return,
        "sharpe_ratio": sharpe_ratio,
        "max_drawdown": max_drawdown,
        "num_trades": len(trades),
        "win_rate": win_rate,
    }


if __name__ == "__main__":
    # Include average/struggling stocks too, not just mega-cap winners
    tickers = ["AAPL", "MSFT", "NVDA", "META", "GOOGL", "T", "F", "INTC"]

    results = []
    for ticker in tickers:
        try:
            results.append(backtest(ticker))
        except Exception as e:
            print(f"Error backtesting {ticker}: {e}")

    if results:
        print("\n" + "=" * 60)
        print("SUMMARY ACROSS ALL TICKERS")
        print("=" * 60)
        df_results = pd.DataFrame(results).round(2)
        print(df_results.to_string(index=False))
        print(f"\nAverage Sharpe Ratio:      {df_results['sharpe_ratio'].mean():.2f}")
        print(f"Average Strategy Return:   {df_results['strategy_return'].mean():.2f}%")
        print(f"Average Buy & Hold Return: {df_results['buy_hold_return'].mean():.2f}%")
