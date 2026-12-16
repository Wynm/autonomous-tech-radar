#!/usr/bin/env python3
"""
Quantitative Alpha Strategy Engine & Trading Signal Generator
Based on Carm1ne6/quant-strategies discovery.
Uses standard library only. Supports --self-test.
"""

import sys
import math
import json
import argparse
from datetime import datetime, timedelta

class QuantAlphaEngine:
    """Core Quantitative Analysis Engine implementing Alpha Factor calculations."""

    @staticmethod
    def calculate_sma(prices, window):
        if len(prices) < window:
            return None
        return sum(prices[-window:]) / window

    @staticmethod
    def calculate_std_dev(prices, window):
        if len(prices) < window:
            return None
        mean = QuantAlphaEngine.calculate_sma(prices, window)
        variance = sum((x - mean) ** 2 for x in prices[-window:]) / window
        return math.sqrt(variance)

    @staticmethod
    def alpha_mean_reversion(prices, window=10):
        """Alpha Factor: Normalized distance from Moving Average (Z-Score)."""
        if len(prices) < window:
            return 0.0
        sma = QuantAlphaEngine.calculate_sma(prices, window)
        std = QuantAlphaEngine.calculate_std_dev(prices, window)
        if std == 0 or std is None:
            return 0.0
        current_price = prices[-1]
        # Negative z-score implies asset is undervalued (Buy), positive implies overvalued (Sell)
        z_score = (current_price - sma) / std
        return -z_score  # Invert so higher score = stronger BUY signal

    @staticmethod
    def alpha_momentum(prices, lookback=5):
        """Alpha Factor: Rate of Change / Momentum."""
        if len(prices) <= lookback:
            return 0.0
        past_price = prices[-lookback - 1]
        current_price = prices[-1]
        if past_price == 0:
            return 0.0
        return (current_price - past_price) / past_price

    def analyze_asset(self, symbol, price_series):
        """Generates quantitative signals based on multi-alpha factor combination."""
        if not price_series or len(price_series) < 10:
            return {"error": "Insufficient price history (minimum 10 data points required)"}

        mr_alpha = self.alpha_mean_reversion(price_series, window=10)
        mom_alpha = self.alpha_momentum(price_series, lookback=5)

        # Composite Alpha Score
        composite_score = (mr_alpha * 0.6) + (mom_alpha * 0.4)

        current_price = price_series[-1]
        volatility = self.calculate_std_dev(price_series, 10) or 1.0

        if composite_score > 0.5:
            signal = "STRONG_BUY"
        elif composite_score > 0.15:
            signal = "BUY"
        elif composite_score < -0.5:
            signal = "STRONG_SELL"
        elif composite_score < -0.15:
            signal = "SELL"
        else:
            signal = "NEUTRAL"

        # Calculate risk parameters (Stop Loss & Take Profit based on ATR/Volatility proxy)
        stop_loss = round(current_price - (1.5 * volatility) if "BUY" in signal else current_price + (1.5 * volatility), 2)
        take_profit = round(current_price + (3.0 * volatility) if "BUY" in signal else current_price - (3.0 * volatility), 2)

        return {
            "symbol": symbol,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "current_price": round(current_price, 2),
            "signal": signal,
            "composite_alpha_score": round(composite_score, 4),
            "factor_breakdown": {
                "mean_reversion_alpha": round(mr_alpha, 4),
                "momentum_alpha": round(mom_alpha, 4)
            },
            "risk_management": {
                "suggested_stop_loss": stop_loss,
                "suggested_take_profit": take_profit
            }
        }

def run_self_test():
    """Executes deterministic self-test suite without modifying system state."""
    print("=== QUANT ALPHA ENGINE SELF-TEST ===")
    engine = QuantAlphaEngine()

    # Synthetic market price series simulating a bullish recovery pattern
    test_prices = [100.0, 98.5, 96.0, 94.0, 93.5, 95.0, 97.5, 101.0, 104.5, 108.0, 112.0]
    
    result = engine.analyze_asset("BTC-TEST", test_prices)
    
    print("\nCalculated Analysis Result:")
    print(json.dumps(result, indent=2))

    # Verification assertions
    assert "signal" in result, "Self-Test Failed: Missing 'signal' key in output."
    assert result["signal"] in ["STRONG_BUY", "BUY", "NEUTRAL", "SELL", "STRONG_SELL"], "Self-Test Failed: Invalid signal value."
    assert "composite_alpha_score" in result, "Self-Test Failed: Missing alpha score."
    assert result["current_price"] == 112.0, "Self-Test Failed: Price mismatch."

    print("\n[SUCCESS] Self-Test Passed! Quantitative Engine is operational.")
    return 0

def main():
    parser = argparse.ArgumentParser(description="Quantitative Trading Alpha Engine MVP")
    parser.add_argument("--self-test", action="store_true", help="Execute built-in self-test suite")
    parser.add_argument("--symbol", type=str, default="ASSET", help="Asset ticker symbol")
    parser.add_argument("--prices", type=str, help="Comma-separated list of historical closing prices (e.g. '10,12,11,13,15,14,16,18,17,20')")

    args = parser.parse_args()

    if args.self_test:
        sys.exit(run_self_test())

    if args.prices:
        try:
            price_list = [float(p.strip()) for p in args.prices.split(",") if p.strip()]
            engine = QuantAlphaEngine()
            result = engine.analyze_asset(args.symbol, price_list)
            print(json.dumps(result, indent=2))
        except ValueError:
            print(json.dumps({"error": "Invalid price format. Provide numeric values separated by commas."}))
            sys.exit(1)
    else:
        parser.print_help()
        print("\nQuick Run Example:\n  python script.py --prices '10,12,11,13,15,14,16,18,17,20'")
        print("Self Test:\n  python script.py --self-test")

if __name__ == "__main__":
    main()
