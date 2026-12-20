"""Unit tests for the Stock Portfolio Performance Tracker."""

import csv
import tempfile
import unittest
from pathlib import Path

from market_data import get_current_price, load_constituents, load_sample_prices
from portfolio import (
    add_or_update_position,
    evaluate_portfolio,
    format_summary_table,
    write_summary_csv,
)


class TestMarketData(unittest.TestCase):
    def test_load_constituents_contains_core_tickers(self):
        data = load_constituents()
        self.assertGreater(len(data), 400)
        self.assertIn("AAPL", data)
        self.assertIn("MSFT", data)
        self.assertIn("GICS", "".join(["G", "I", "C", "S"]))  # sanity check
        self.assertTrue(bool(data["AAPL"]["sector"]))

    def test_load_sample_prices(self):
        prices = load_sample_prices()
        self.assertIn("AAPL", prices)
        self.assertGreater(prices["AAPL"], 0)

    def test_get_current_price_fallback_order(self):
        prices = {"AAPL": 200.0}
        p, src = get_current_price("aapl", sample_prices=prices, use_live=False)
        self.assertEqual((p, src), (200.0, "sample_csv"))

        p2, src2 = get_current_price("UNKNOWN", sample_prices=prices, use_live=False, fallback_price=50.0)
        self.assertEqual((p2, src2), (50.0, "manual"))

        p3, src3 = get_current_price("UNKNOWN", sample_prices=prices, use_live=False)
        self.assertEqual((p3, src3), (None, "unavailable"))


class TestPortfolioCalculations(unittest.TestCase):
    def test_add_and_weighted_average_position(self):
        portfolio = {}
        add_or_update_position(portfolio, "aapl", 100.0, 2)
        add_or_update_position(portfolio, "AAPL", 200.0, 2)
        self.assertEqual(portfolio["AAPL"]["quantity"], 4.0)
        self.assertEqual(portfolio["AAPL"]["buy_price"], 150.0)

    def test_invalid_position_raises(self):
        portfolio = {}
        with self.assertRaises(ValueError):
            add_or_update_position(portfolio, "", 100.0, 1)
        with self.assertRaises(ValueError):
            add_or_update_position(portfolio, "AAPL", -10.0, 1)
        with self.assertRaises(ValueError):
            add_or_update_position(portfolio, "AAPL", 100.0, 0)

    def test_evaluate_portfolio_metrics_and_totals(self):
        portfolio = {
            "AAPL": {"buy_price": 100.0, "quantity": 10},  # invested 1000, value 1500 (+50%)
            "MSFT": {"buy_price": 200.0, "quantity": 5},   # invested 1000, value 900 (-10%)
        }
        constituents = {
            "AAPL": {"security": "Apple Inc.", "sector": "Information Technology"},
            "MSFT": {"security": "Microsoft", "sector": "Information Technology"},
        }
        sample_prices = {"AAPL": 150.0, "MSFT": 180.0}

        rows, totals = evaluate_portfolio(
            portfolio,
            constituents=constituents,
            sample_prices=sample_prices,
            use_live=False,
            timestamp="2026-12-17 11:00:00",
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(totals["total_invested"], 2000.0)
        self.assertEqual(totals["total_market_value"], 2400.0)
        self.assertEqual(totals["total_gain_loss"], 400.0)
        self.assertEqual(totals["total_gain_loss_pct"], 20.0)

        aapl_row = next(r for r in rows if r["Symbol"] == "AAPL")
        self.assertEqual(aapl_row["Gain_Loss_Pct"], 50.0)

        table = format_summary_table(rows, totals)
        self.assertIn("TOTAL", table)
        self.assertIn("+400.00", table)

    def test_write_summary_csv(self):
        portfolio = {"AAPL": {"buy_price": 100.0, "quantity": 2}}
        rows, totals = evaluate_portfolio(
            portfolio,
            constituents={"AAPL": {"security": "Apple Inc.", "sector": "IT"}},
            sample_prices={"AAPL": 125.0},
            timestamp="2026-12-17 11:00:00",
        )
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "portfolio_summary.csv"
            write_summary_csv(rows, totals, output_path=out_path)
            self.assertTrue(out_path.exists())
            with out_path.open("r", encoding="utf-8", newline="") as f:
                saved = list(csv.DictReader(f))
            self.assertEqual(len(saved), 2)  # 1 holding + TOTAL row
            self.assertEqual(saved[0]["Symbol"], "AAPL")
            self.assertEqual(saved[0]["Gain_Loss"], "50.0")
            self.assertEqual(saved[1]["Symbol"], "TOTAL")


if __name__ == "__main__":
    unittest.main()
