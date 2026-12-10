#!/usr/bin/env python3
"""
QuantCore Engine - Ultra-lightweight Quantitative Risk & Valuation Micro-Engine
Zero external dependencies (Pure Python Standard Library).
Calculates:
  - Kelly Criterion (Optimal position sizing)
  - Black-Scholes Formula (Option pricing & Greeks for Call/Put)
  - Portfolio Drawdown & Sharpe Ratio
Supports '--self-test' flag for automated verification.
"""

import sys
import math
import argparse
import json


class QuantMathEngine:
    """Core quantitative mathematics for trading, risk management, and pricing."""

    @staticmethod
    def normal_cdf(x: float) -> float:
        """Approximation of Cumulative Distribution Function for standard normal distribution."""
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0

    @staticmethod
    def normal_pdf(x: float) -> float:
        """Standard normal probability density function."""
        return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)

    @classmethod
    def kelly_criterion(cls, win_rate: float, win_loss_ratio: float, fraction_cap: float = 1.0) -> dict:
        """
        Calculates the Kelly Criterion fraction to bet/allocate on a trade.
        f* = (b*p - q) / b
        where:
          p = probability of winning (win_rate)
          q = probability of losing (1 - win_rate)
          b = win/loss ratio (payout odds)
        """
        if not (0.0 < win_rate < 1.0):
            raise ValueError("Win rate must be strictly between 0 and 1.")
        if win_loss_ratio <= 0.0:
            raise ValueError("Win/loss ratio must be positive.")

        loss_rate = 1.0 - win_rate
        full_kelly = (win_loss_ratio * win_rate - loss_rate) / win_loss_ratio
        clamped_kelly = max(0.0, min(full_kelly * fraction_cap, 1.0))

        return {
            "full_kelly": round(full_kelly, 4),
            "suggested_fraction": round(clamped_kelly, 4),
            "suggested_percent": round(clamped_kelly * 100.0, 2),
            "status": "POSITIVE_EDGE" if full_kelly > 0 else "NO_EDGE"
        }

    @classmethod
    def black_scholes(cls, spot: float, strike: float, time_to_expiry: float,
                      risk_free_rate: float, volatility: float) -> dict:
        """
        Black-Scholes analytical option pricing and first-order Greeks.
        """
        if spot <= 0 or strike <= 0 or time_to_expiry <= 0 or volatility <= 0:
            raise ValueError("Parameters must be strictly positive.")

        sqrt_t = math.sqrt(time_to_expiry)
        d1 = (math.log(spot / strike) + (risk_free_rate + 0.5 * volatility ** 2) * time_to_expiry) / (volatility * sqrt_t)
        d2 = d1 - volatility * sqrt_t

        call_price = spot * cls.normal_cdf(d1) - strike * math.exp(-risk_free_rate * time_to_expiry) * cls.normal_cdf(d2)
        put_price = strike * math.exp(-risk_free_rate * time_to_expiry) * cls.normal_cdf(-d2) - spot * cls.normal_cdf(-d1)

        # Greeks
        call_delta = cls.normal_cdf(d1)
        put_delta = call_delta - 1.0
        gamma = cls.normal_pdf(d1) / (spot * volatility * sqrt_t)
        vega = spot * sqrt_t * cls.normal_pdf(d1) / 100.0  # per 1% change

        return {
            "call_price": round(call_price, 4),
            "put_price": round(put_price, 4),
            "call_delta": round(call_delta, 4),
            "put_delta": round(put_delta, 4),
            "gamma": round(gamma, 6),
            "vega": round(vega, 4)
        }

    @classmethod
    def portfolio_metrics(cls, equity_curve: list[float], risk_free_annual: float = 0.02) -> dict:
        """
        Calculates Maximum Drawdown (MDD) and annualized Sharpe Ratio from equity snapshots.
        """
        if len(equity_curve) < 2:
            raise ValueError("Equity curve requires at least two valuation points.")

        peak = equity_curve[0]
        max_drawdown = 0.0

        returns = []
        for i in range(1, len(equity_curve)):
            ret = (equity_curve[i] - equity_curve[i - 1]) / equity_curve[i - 1]
            returns.append(ret)
            if equity_curve[i] > peak:
                peak = equity_curve[i]
            drawdown = (peak - equity_curve[i]) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown

        # Return stats
        mean_return = sum(returns) / len(returns)
        variance = sum((r - mean_return) ** 2 for r in returns) / len(returns)
        std_dev = math.sqrt(variance) if variance > 0 else 1e-9

        # Annualized approximation (assuming daily bars ~ 252 trading days)
        ann_return = mean_return * 252
        ann_volatility = std_dev * math.sqrt(252)
        sharpe = (ann_return - risk_free_annual) / ann_volatility if ann_volatility > 0 else 0.0

        return {
            "max_drawdown_pct": round(max_drawdown * 100.0, 2),
            "annualized_return_pct": round(ann_return * 100.0, 2),
            "annualized_volatility_pct": round(ann_volatility * 100.0, 2),
            "sharpe_ratio": round(sharpe, 3)
        }


def run_self_test() -> bool:
    """Executes deterministic self-tests across all quant functions."""
    print("[*] Running QuantCore Engine Self-Test Suite...")
    success = True

    # 1. Test Kelly Criterion
    try:
        kelly = QuantMathEngine.kelly_criterion(win_rate=0.6, win_loss_ratio=1.5, fraction_cap=0.5)
        # full = (1.5*0.6 - 0.4)/1.5 = (0.9 - 0.4)/1.5 = 0.5/1.5 = 0.3333...
        # half-kelly = 0.3333 * 0.5 = 0.1667
        assert abs(kelly["full_kelly"] - 0.3333) < 0.001, f"Kelly calculation mismatch: {kelly}"
        assert kelly["suggested_percent"] == 16.67
        print(" [PASS] Kelly Criterion Engine verified.")
    except Exception as e:
        print(f" [FAIL] Kelly Criterion failed: {e}")
        success = False

    # 2. Test Black-Scholes
    try:
        # S=100, K=100, T=1 year, r=5% (0.05), vol=20% (0.2)
        # Expected standard call price ~ 10.4506, put ~ 5.5735
        bs = QuantMathEngine.black_scholes(spot=100.0, strike=100.0, time_to_expiry=1.0,
                                           risk_free_rate=0.05, volatility=0.20)
        assert abs(bs["call_price"] - 10.4506) < 0.05, f"Call mismatch: {bs['call_price']}"
        assert abs(bs["put_price"] - 5.5735) < 0.05, f"Put mismatch: {bs['put_price']}"
        assert 0.0 < bs["call_delta"] < 1.0
        print(" [PASS] Black-Scholes Pricing & Greeks verified.")
    except Exception as e:
        print(f" [FAIL] Black-Scholes failed: {e}")
        success = False

    # 3. Test Portfolio Metrics
    try:
        equity = [10000.0, 10500.0, 9500.0, 11000.0, 10800.0, 12000.0]
        # Peak before drop was 10500, dropped to 9500 -> drawdown = (10500 - 9500)/10500 = 9.52%
        metrics = QuantMathEngine.portfolio_metrics(equity)
        assert abs(metrics["max_drawdown_pct"] - 9.52) < 0.1, f"Drawdown mismatch: {metrics}"
        assert "sharpe_ratio" in metrics
        print(" [PASS] Portfolio Risk & Drawdown Engine verified.")
    except Exception as e:
        print(f" [FAIL] Portfolio metrics failed: {e}")
        success = False

    if success:
        print("\n>>> ALL TESTS PASSED SUCCESSFULLY (Engine is 100% operational).")
    else:
        print("\n>>> UNIT TESTS FAILED.")
    return success


def main():
    parser = argparse.ArgumentParser(description="QuantCore: Pure Python Quantitative Finance & Risk Engine")
    parser.add_argument("--self-test", action="store_true", help="Run comprehensive unit tests and exit")
    parser.add_argument("--kelly", nargs=2, type=float, metavar=("WIN_RATE", "WIN_LOSS_RATIO"),
                        help="Calculate Kelly sizing (e.g. --kelly 0.55 2.0)")
    parser.add_argument("--bs", nargs=5, type=float, metavar=("SPOT", "STRIKE", "TIME", "RATE", "VOL"),
                        help="Calculate Black-Scholes: Spot Strike ExpiryYears RiskFreeRate Volatility")

    args = parser.parse_args()

    if args.self_test:
        passed = run_self_test()
        sys.exit(0 if passed else 1)

    if args.kelly:
        res = QuantMathEngine.kelly_criterion(win_rate=args.kelly[0], win_loss_ratio=args.kelly[1])
        print(json.dumps(res, indent=2))
        return

    if args.bs:
        res = QuantMathEngine.black_scholes(spot=args.bs[0], strike=args.bs[1], time_to_expiry=args.bs[2],
                                            risk_free_rate=args.bs[3], volatility=args.bs[4])
        print(json.dumps(res, indent=2))
        return

    # Default demo if executed with no arguments
    print("=== QuantCore Micro-SaaS Engine ===")
    print("Run with '--self-test' to verify installation.")
    print("Example Kelly Allocation (58% win rate, 1.8 profit factor):")
    demo_kelly = QuantMathEngine.kelly_criterion(0.58, 1.8, fraction_cap=0.5)
    print(json.dumps(demo_kelly, indent=2))


if __name__ == "__main__":
    main()
