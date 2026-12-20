#!/usr/bin/env python3
"""Stock Portfolio Performance Tracker.

Allows users to track stock holdings (ticker, buy price, share quantity),
looks up current prices from local S&P 500 reference data (or optionally
live via yfinance), computes portfolio valuation and gain/loss metrics,
prints a formatted console table, and persists results to portfolio_summary.csv.
"""

import argparse
import csv
from datetime import datetime
from pathlib import Path

from market_data import (
    get_current_price,
    load_constituents,
    load_sample_prices,
)

DEFAULT_OUTPUT_CSV = Path(__file__).resolve().parent / "portfolio_summary.csv"

SAMPLE_PORTFOLIO = {
    "AAPL": {"buy_price": 185.00, "quantity": 10},
    "MSFT": {"buy_price": 380.00, "quantity": 5},
    "GOOGL": {"buy_price": 152.50, "quantity": 12},
    "NVDA": {"buy_price": 98.00, "quantity": 15},
    "AMZN": {"buy_price": 175.00, "quantity": 8},
    "JPM": {"buy_price": 210.00, "quantity": 6},
    "INTC": {"buy_price": 31.50, "quantity": 20},
}

CSV_FIELDNAMES = [
    "Symbol",
    "Security",
    "Sector",
    "Quantity",
    "Buy_Price",
    "Current_Price",
    "Price_Source",
    "Invested_Capital",
    "Market_Value",
    "Gain_Loss",
    "Gain_Loss_Pct",
    "Timestamp",
]


def add_or_update_position(portfolio, symbol, buy_price, quantity):
    """Add a new position or update an existing ticker using weighted-average buy price."""
    sym = symbol.strip().upper()
    if not sym:
        raise ValueError("Ticker symbol cannot be empty.")
    if buy_price <= 0:
        raise ValueError("Buy price must be greater than zero.")
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    if sym in portfolio:
        existing = portfolio[sym]
        old_qty = existing["quantity"]
        old_cost = existing["buy_price"] * old_qty
        new_qty = old_qty + quantity
        new_cost = old_cost + (buy_price * quantity)
        portfolio[sym] = {
            "buy_price": round(new_cost / new_qty, 4),
            "quantity": new_qty,
        }
    else:
        portfolio[sym] = {
            "buy_price": round(float(buy_price), 4),
            "quantity": float(quantity),
        }

    return portfolio


def evaluate_portfolio(
    portfolio,
    constituents=None,
    sample_prices=None,
    use_live=False,
    manual_prices=None,
    timestamp=None,
):
    """Calculate valuation and gain/loss metrics for every position and portfolio totals.

    Returns (rows, totals) where rows is a list of dicts ready for display/CSV export.
    """
    constituents = constituents if constituents is not None else load_constituents()
    sample_prices = sample_prices if sample_prices is not None else load_sample_prices()
    manual_prices = manual_prices or {}
    ts = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    rows = []
    total_invested = 0.0
    total_market_value = 0.0

    for symbol, pos in sorted(portfolio.items()):
        sym = symbol.strip().upper()
        qty = float(pos["quantity"])
        buy_price = float(pos["buy_price"])
        meta = constituents.get(sym, {})

        current_price, source = get_current_price(
            sym,
            sample_prices=sample_prices,
            use_live=use_live,
            fallback_price=manual_prices.get(sym, buy_price),
        )
        if current_price is None:
            current_price = buy_price
            source = "fallback_buy_price"

        invested = qty * buy_price
        market_value = qty * current_price
        gain_loss = market_value - invested
        gain_loss_pct = (gain_loss / invested * 100.0) if invested > 0 else 0.0

        total_invested += invested
        total_market_value += market_value

        rows.append(
            {
                "Symbol": sym,
                "Security": meta.get("security") or sym,
                "Sector": meta.get("sector") or "Unknown",
                "Quantity": int(qty) if qty.is_integer() else round(qty, 4),
                "Buy_Price": round(buy_price, 2),
                "Current_Price": round(current_price, 2),
                "Price_Source": source,
                "Invested_Capital": round(invested, 2),
                "Market_Value": round(market_value, 2),
                "Gain_Loss": round(gain_loss, 2),
                "Gain_Loss_Pct": round(gain_loss_pct, 2),
                "Timestamp": ts,
            }
        )

    total_gain_loss = total_market_value - total_invested
    total_gain_loss_pct = (
        (total_gain_loss / total_invested * 100.0) if total_invested > 0 else 0.0
    )

    totals = {
        "total_invested": round(total_invested, 2),
        "total_market_value": round(total_market_value, 2),
        "total_gain_loss": round(total_gain_loss, 2),
        "total_gain_loss_pct": round(total_gain_loss_pct, 2),
        "holdings_count": len(rows),
    }

    return rows, totals


def format_summary_table(rows, totals):
    """Return a clean, aligned console summary table string."""
    header = (
        f"{'Ticker':<8} {'Qty':>6} {'Buy ($)':>10} {'Curr ($)':>10} "
        f"{'Invested ($)':>13} {'Value ($)':>13} {'P/L ($)':>12} {'P/L (%)':>9}"
    )
    divider = "-" * len(header)
    lines = ["", "=" * len(header), "STOCK PORTFOLIO PERFORMANCE SUMMARY", "=" * len(header), header, divider]

    for r in rows:
        pl_str = f"{r['Gain_Loss']:+,.2f}"
        pct_str = f"{r['Gain_Loss_Pct']:+.2f}%"
        lines.append(
            f"{r['Symbol']:<8} {r['Quantity']:>6} {r['Buy_Price']:>10,.2f} "
            f"{r['Current_Price']:>10,.2f} {r['Invested_Capital']:>13,.2f} "
            f"{r['Market_Value']:>13,.2f} {pl_str:>12} {pct_str:>9}"
        )

    lines.append(divider)
    total_pl_str = f"{totals['total_gain_loss']:+,.2f}"
    total_pct_str = f"{totals['total_gain_loss_pct']:+.2f}%"
    lines.append(
        f"{'TOTAL':<8} {totals['holdings_count']:>6} {'':>10} {'':>10} "
        f"{totals['total_invested']:>13,.2f} {totals['total_market_value']:>13,.2f} "
        f"{total_pl_str:>12} {total_pct_str:>9}"
    )
    lines.append("=" * len(header))
    return "\n".join(lines)


def write_summary_csv(rows, totals, output_path=None):
    """Write portfolio holdings and a TOTAL summary row to portfolio_summary.csv."""
    path = Path(output_path) if output_path else DEFAULT_OUTPUT_CSV
    ts = rows[0]["Timestamp"] if rows else datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
        writer.writerow(
            {
                "Symbol": "TOTAL",
                "Security": f"{totals['holdings_count']} Holdings",
                "Sector": "All Sectors",
                "Quantity": "",
                "Buy_Price": "",
                "Current_Price": "",
                "Price_Source": "",
                "Invested_Capital": totals["total_invested"],
                "Market_Value": totals["total_market_value"],
                "Gain_Loss": totals["total_gain_loss"],
                "Gain_Loss_Pct": totals["total_gain_loss_pct"],
                "Timestamp": ts,
            }
        )

    return path


def interactive_input(constituents, sample_prices, input_fn=input, output_fn=print):
    """Collect portfolio holdings interactively from the terminal."""
    portfolio = {}
    manual_prices = {}

    output_fn("Enter your stock holdings (type 'done' as the ticker to finish):")
    while True:
        raw_symbol = input_fn("  Ticker symbol (e.g., AAPL): ").strip().upper()
        if raw_symbol in ("DONE", "EXIT", "QUIT", ""):
            break

        if constituents and raw_symbol not in constituents:
            output_fn(f"    Note: '{raw_symbol}' was not found in the S&P 500 constituents list.")

        try:
            buy_price = float(input_fn(f"  Buy price for {raw_symbol} ($): ").strip())
            quantity = float(input_fn(f"  Share quantity for {raw_symbol}: ").strip())
            add_or_update_position(portfolio, raw_symbol, buy_price, quantity)
        except ValueError as exc:
            output_fn(f"    Invalid entry: {exc}. Please try again.")
            continue

        if raw_symbol not in sample_prices:
            raw_curr = input_fn(
                f"  Current price for {raw_symbol} ($) [Enter to use buy price]: "
            ).strip()
            if raw_curr:
                try:
                    manual_prices[raw_symbol] = float(raw_curr)
                except ValueError:
                    output_fn("    Invalid current price; using buy price as fallback.")

        output_fn(f"    Added {raw_symbol}.\n")

    return portfolio, manual_prices


def parse_args(argv=None):
    """Parse CLI flags."""
    parser = argparse.ArgumentParser(
        description="Track stock portfolio valuation and export summary to CSV."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run with the built-in sample S&P 500 portfolio instead of interactive prompts.",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Attempt to fetch live prices using yfinance (falls back to sample CSV).",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=str(DEFAULT_OUTPUT_CSV),
        help="Path for the output summary CSV (default: portfolio_summary.csv).",
    )
    return parser.parse_args(argv)


def main(argv=None):
    """Main entry point."""
    args = parse_args(argv)
    constituents = load_constituents()
    sample_prices = load_sample_prices()

    print("=" * 64)
    print("  Stock Portfolio Performance Tracker")
    print("=" * 64)
    print(f"Loaded {len(constituents)} S&P 500 tickers and {len(sample_prices)} reference prices.\n")

    manual_prices = {}
    if args.demo:
        portfolio = dict(SAMPLE_PORTFOLIO)
        print("Running in --demo mode with sample portfolio positions...")
    else:
        portfolio, manual_prices = interactive_input(constituents, sample_prices)
        if not portfolio:
            print("No positions entered. Exiting without modifying CSV.")
            return

    rows, totals = evaluate_portfolio(
        portfolio,
        constituents=constituents,
        sample_prices=sample_prices,
        use_live=args.live,
        manual_prices=manual_prices,
    )

    print(format_summary_table(rows, totals))
    csv_path = write_summary_csv(rows, totals, output_path=args.output)
    print(f"\nSaved portfolio summary to: {csv_path}")


if __name__ == "__main__":
    main()
