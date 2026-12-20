# Quant Trading Lab

A learning-focused collection of Python projects exploring algorithmic trading: stock data analysis, technical indicators, and strategy backtesting. The long-term goal is to build, validate, and paper-trade an automated trading bot and write up the findings as a research paper.

> **Disclaimer:** This project is for educational purposes only. Nothing here is financial advice. Backtested results do not guarantee future performance, and trading involves risk of loss.

---

## Projects

| File | What it does |
|------|--------------|
| `src/stock_analysis.py` | CLI tool: enter a ticker and get highest/lowest price, average close, total return, and volatility over 1 year |
| `src/moving_average.py` | Calculates MA20 / MA50, shows the current BUY/SELL signal, and detects fresh bullish/bearish crossovers |
| `src/backtest.py` | First backtester (loop-based): simulates trades on MA crossovers and compares against Buy & Hold |
| `src/backtest_v2.py` | Improved backtester: vectorized with pandas, plus Sharpe ratio, max drawdown, and win rate across multiple tickers |

## Concepts Covered

- Downloading and cleaning market data with `yfinance`
- OHLCV data (Open, High, Low, Close, Volume)
- Daily returns, volatility, and annualization
- Moving averages and crossover signals (golden / death cross)
- Backtesting methodology and avoiding **look-ahead bias** (`.shift(1)`)
- Performance metrics: total return, **Sharpe ratio**, **max drawdown**, **win rate**
- Vectorized pandas operations vs. loops

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/quant-trading-lab.git
cd quant-trading-lab

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Analyze a single stock
python src/stock_analysis.py

# Check the current moving-average signal
python src/moving_average.py

# Run the backtest across multiple tickers
python src/backtest_v2.py
```

Example output of `backtest_v2.py`:

```
============================================================
SUMMARY ACROSS ALL TICKERS
============================================================
ticker  strategy_return  buy_hold_return  sharpe_ratio  max_drawdown  num_trades  win_rate
  AAPL            10.54            28.39          0.66        -12.71           4     50.00
  MSFT           -11.50            12.61         -0.58        -21.43           2     50.00
  NVDA            -4.36           -21.26         -0.06        -20.94           3     33.33
  META           -26.24             9.12         -1.26        -26.24           3      0.00
 GOOGL            -6.74            -6.69         -0.38        -23.03           3     33.33
     T            -7.38           -14.68         -0.44        -16.05           3     33.33
     F            12.43            -3.25          0.63        -25.34           4     50.00
  INTC            39.31            36.43          0.97        -47.48           3     33.33
```

## Known Limitations

- **No transaction costs or slippage** are modeled yet
- **Small trade counts**: MA crossovers trade infrequently, so win rate is statistically weak on 1 year of data
- **No out-of-sample testing yet**: strategy rules are evaluated on the same data they were designed on
- **Ticker selection bias**: large-cap tech stocks have performed unusually well, which flatters most long-biased strategies
- **Single strategy**: MA crossover is a well-known signal and is not expected to have a strong edge in efficient large-cap markets


## Tech Stack

Python 3 · pandas · NumPy · yfinance · matplotlib

## License

MIT, see [LICENSE](LICENSE).
