#!/usr/bin/env python3
"""
Zero-Dependency Algorithmic Trading Backtester & Risk Analyzer MVP
Focus: Quantitative strategy validation, dynamic position sizing, and look-ahead bias prevention.
"""

import argparse
import datetime
import json
import math
import random
import sys


class QuantitativeBacktester:
    """Core engine for backtesting trading strategies without look-ahead bias."""

    def __init__(self, initial_capital: float = 10000.0, commission_rate: float = 0.001):
        self.initial_capital = initial_capital
        self.commission_rate = commission_rate

    def evaluate_sma_crossover(self, price_data: list, short_window: int = 5, long_window: int = 15) -> dict:
        """
        Executes Moving Average Crossover strategy over price dataset.
        Prevents look-ahead bias by using only historical data up to step t-1 for signals.
        """
        if len(price_data) <= long_window:
            raise ValueError(f"Dataset must contain more than {long_window} data points.")

        capital = self.initial_capital
        position = 0.0  # Shares held
        trade_history = []
        equity_curve = []

        for t in range(len(price_data)):
            current_price = price_data[t]["price"]

            # Hold until sufficient lookback window exists
            if t < long_window:
                equity_curve.append(capital)
                continue

            # Strict past window slicing to eliminate look-ahead bias
            past_prices = [p["price"] for p in price_data[:t]]
            short_ma = sum(past_prices[-short_window:]) / float(short_window)
            long_ma = sum(past_prices[-long_window:]) / float(long_window)

            # Signal Generation & Execution
            if short_ma > long_ma and position == 0:
                # Buy Signal: Allocate 95% of available cash
                allocation = capital * 0.95
                shares = (allocation * (1.0 - self.commission_rate)) / current_price
                cost = shares * current_price
                fee = cost * self.commission_rate
                capital -= (cost + fee)
                position = shares

                trade_history.append({
                    "timestamp": price_data[t]["timestamp"],
                    "action": "BUY",
                    "price": round(current_price, 2),
                    "shares": round(shares, 4),
                    "fee": round(fee, 2),
                    "capital_remaining": round(capital, 2)
                })

            elif short_ma < long_ma and position > 0:
                # Sell Signal: Liquidation
                revenue = position * current_price
                fee = revenue * self.commission_rate
                capital += (revenue - fee)

                trade_history.append({
                    "timestamp": price_data[t]["timestamp"],
                    "action": "SELL",
                    "price": round(current_price, 2),
                    "shares": round(position, 4),
                    "fee": round(fee, 2),
                    "capital_remaining": round(capital, 2)
                })
                position = 0.0

            # Calculate Mark-to-Market Equity
            current_val = capital + (position * current_price)
            equity_curve.append(current_val)

        # Performance Metrics Calculation
        final_equity = equity_curve[-1]
        total_return_pct = ((final_equity - self.initial_capital) / self.initial_capital) * 100.0

        # Peak-to-Trough Max Drawdown
        peak = equity_curve[0]
        max_drawdown = 0.0
        for val in equity_curve:
            if val > peak:
                peak = val
            dd = (peak - val) / peak if peak > 0 else 0.0
            if dd > max_drawdown:
                max_drawdown = dd

        return {
            "initial_capital": round(self.initial_capital, 2),
            "final_equity": round(final_equity, 2),
            "total_return_pct": round(total_return_pct, 2),
            "max_drawdown_pct": round(max_drawdown * 100.0, 2),
            "total_trades": len(trade_history),
            "trade_log": trade_history
        }


def run_self_test():
    """Executes verification tests without altering external system state."""
    print("=== RUNNING ENGINE SELF-TEST ===")
    random.seed(42)

    # Generate synthetic price series with trend + noise
    start_date = datetime.datetime(2025, 1, 1)
    synthetic_prices = []
    base_price = 100.0

    for i in range(120):
        trend = 0.4 if i < 60 else -0.3
        noise = random.uniform(-1.5, 1.5)
        base_price = max(10.0, base_price + trend + noise)
        synthetic_prices.append({
            "timestamp": (start_date + datetime.timedelta(days=i)).strftime("%Y-%m-%d"),
            "price": base_price
        })

    backtester = QuantitativeBacktester(initial_capital=10000.0, commission_rate=0.001)
    results = backtester.evaluate_sma_crossover(synthetic_prices, short_window=5, long_window=15)

    # Verification Assertions
    assert results["total_trades"] > 0, "Self-test Failed: Zero trades executed."
    assert results["final_equity"] > 0, "Self-test Failed: Invalid equity result."
    assert 0 <= results["max_drawdown_pct"] <= 100, "Self-test Failed: Drawdown percentage out of bounds."

    print(json.dumps({
        "status": "PASSED",
        "test_results": {
            "initial_capital": results["initial_capital"],
            "final_equity": results["final_equity"],
            "total_return_pct": f"{results['total_return_pct']}%",
            "max_drawdown_pct": f"{results['max_drawdown_pct']}%",
            "total_trades": results["total_trades"]
        }
    }, indent=2))
    print("=== SELF-TEST COMPLETED SUCCESSFULLY ===")
    sys.exit(0)


def main():
    parser = argparse.ArgumentParser(description="Algorithmic Strategy Backtesting Engine")
    parser.add_argument("--self-test", action="store_true", help="Run automated self-test and verification")
    parser.add_argument("--capital", type=float, default=10000.0, help="Initial trading capital")

    args = parser.parse_args()

    if args.self_test:
        run_self_test()
    else:
        print("Usage: Run with '--self-test' parameter to execute self-contained verification.")
        print("Example: python script.py --self-test")


if __name__ == "__main__":
    main()
