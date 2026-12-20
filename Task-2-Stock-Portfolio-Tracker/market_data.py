"""S&P 500 constituent metadata and stock price lookup utilities."""

import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
DEFAULT_CONSTITUENTS_FILE = DATA_DIR / "constituents.csv"
DEFAULT_PRICES_FILE = DATA_DIR / "sample_prices.csv"


def load_constituents(file_path=None):
    """Load S&P 500 constituent metadata keyed by uppercase ticker symbol."""
    path = Path(file_path) if file_path else DEFAULT_CONSTITUENTS_FILE
    constituents = {}

    if not path.exists():
        return constituents

    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            symbol = (row.get("Symbol") or "").strip().upper()
            if not symbol:
                continue
            constituents[symbol] = {
                "symbol": symbol,
                "security": (row.get("Security") or "").strip(),
                "sector": (row.get("GICS Sector") or "").strip(),
                "sub_industry": (row.get("GICS Sub-Industry") or "").strip(),
            }

    return constituents


def load_sample_prices(file_path=None):
    """Load reference ticker prices from the local CSV file."""
    path = Path(file_path) if file_path else DEFAULT_PRICES_FILE
    prices = {}

    if not path.exists():
        return prices

    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            symbol = (row.get("Symbol") or "").strip().upper()
            raw_price = (row.get("Current_Price") or "").strip()
            if not symbol or not raw_price:
                continue
            try:
                prices[symbol] = float(raw_price)
            except ValueError:
                continue

    return prices


def fetch_live_price(symbol):
    """Optionally fetch a live price using yfinance if installed and reachable.

    Returns float price on success, or None if unavailable.
    """
    try:
        import yfinance as yf  # type: ignore
    except ImportError:
        return None

    try:
        ticker = yf.Ticker(symbol)
        fast = getattr(ticker, "fast_info", None)
        if fast and getattr(fast, "last_price", None):
            return round(float(fast.last_price), 2)
        hist = ticker.history(period="1d")
        if not hist.empty:
            return round(float(hist["Close"].iloc[-1]), 2)
    except Exception:
        return None

    return None


def get_current_price(symbol, sample_prices=None, use_live=False, fallback_price=None):
    """Resolve the current price for a ticker symbol.

    Lookup order:
      1. Live price via yfinance (only when use_live=True)
      2. Local sample_prices dictionary
      3. Explicit fallback_price argument (if provided)
    Returns a (price, source) tuple where source is 'live', 'sample_csv', 'manual', or 'unavailable'.
    """
    sym = symbol.strip().upper()

    if use_live:
        live = fetch_live_price(sym)
        if live is not None:
            return live, "live"

    if sample_prices and sym in sample_prices:
        return sample_prices[sym], "sample_csv"

    if fallback_price is not None:
        return round(float(fallback_price), 2), "manual"

    return None, "unavailable"
