# Stock Portfolio Performance Tracker

A terminal-based investment portfolio tracker built in Python 3 using the standard library (`csv`, `argparse`, `datetime`, `pathlib`). Enter your stock holdings (ticker, buy price, share quantity) to calculate invested capital, current market value, and gain/loss percentages, then automatically export the summary to `portfolio_summary.csv`.

## Features

- **S&P 500 Ticker Dataset:** Loads 500+ tickers, company names, and GICS sectors from `data/constituents.csv`.
- **Flexible Price Lookups:** Uses `data/sample_prices.csv` out of the box (zero dependencies), supports manual current prices for unlisted tickers, and optionally fetches live quotes via `yfinance` with `--live`.
- **Portfolio Calculations:** Tracks positions in a dictionary (with weighted-average buy price when adding duplicate tickers), computing invested capital, market value, absolute P/L, and percentage gain/loss per holding plus portfolio totals.
- **CSV Persistence:** Automatically writes formatted results and a `TOTAL` row to `portfolio_summary.csv`.
- **CLI Modes:** Run interactively or pass `--demo` to run with a built-in sample portfolio.

## Project Structure

```text
Stock-Portfolio-Tracker/
├── portfolio.py                 # Main tracker CLI & CSV exporter
├── market_data.py               # S&P 500 metadata & price lookup helpers
├── portfolio_summary.csv        # Generated sample output CSV
├── data/
│   ├── constituents.csv         # S&P 500 constituent dataset
│   └── sample_prices.csv        # Reference ticker prices for offline/demo mode
├── tests/
│   └── test_portfolio.py        # Unit tests (unittest)
├── docs/
│   └── sample_output.txt        # Example console output from --demo
├── requirements-optional.txt    # Optional yfinance dependency for --live
├── LICENSE                      # MIT License
├── .gitignore
└── README.md
```

## How to Run

Requires **Python 3.8+**.

```bash
git clone https://github.com/<your-username>/Stock-Portfolio-Tracker.git
cd Stock-Portfolio-Tracker

# Run interactively
python3 portfolio.py

# Run with the built-in sample portfolio and generate portfolio_summary.csv
python3 portfolio.py --demo

# Optional: attempt live price lookups (requires yfinance)
pip install -r requirements-optional.txt
python3 portfolio.py --demo --live
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
