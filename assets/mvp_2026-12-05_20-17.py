#!/usr/bin/env python3
"""
Crypto Portfolio Tracker & Local Tax Estimator Engine (MVP)
Fully standalone using standard Python libraries only.
"""

import sys
import json
import argparse
from datetime import datetime


class PortfolioTaxEngine:
    def __init__(self):
        self.transactions = []

    def add_transaction(self, tx_type: str, asset: str, amount: float, price_usd: float, timestamp: str = None):
        """Adds a buy or sell transaction."""
        if timestamp is None:
            timestamp = datetime.utcnow().isoformat()
        
        tx_type = tx_type.upper()
        if tx_type not in ["BUY", "SELL"]:
            raise ValueError("Transaction type must be 'BUY' or 'SELL'")
            
        self.transactions.append({
            "type": tx_type,
            "asset": asset.upper(),
            "amount": float(amount),
            "price_usd": float(price_usd),
            "timestamp": timestamp
        })

    def get_holdings(self) -> dict:
        """Calculates current asset balances based on transaction history."""
        holdings = {}
        for tx in self.transactions:
            asset = tx["asset"]
            if asset not in holdings:
                holdings[asset] = 0.0
            
            if tx["type"] == "BUY":
                holdings[asset] += tx["amount"]
            elif tx["type"] == "SELL":
                holdings[asset] -= tx["amount"]
        return holdings

    def calculate_valuation(self, current_market_prices: dict) -> dict:
        """Calculates total portfolio value in USD based on provided market prices."""
        holdings = self.get_holdings()
        total_usd = 0.0
        breakdown = {}

        for asset, qty in holdings.items():
            price = current_market_prices.get(asset, 0.0)
            val = qty * price
            total_usd += val
            breakdown[asset] = {
                "quantity": round(qty, 6),
                "unit_price_usd": price,
                "total_value_usd": round(val, 2)
            }

        return {
            "total_portfolio_usd": round(total_usd, 2),
            "assets": breakdown
        }

    def estimate_realized_capital_gains_fifo(self) -> dict:
        """
        Calculates realized capital gains/losses using FIFO (First-In, First-Out) method.
        Returns total realized gain/loss and details per asset.
        """
        asset_pools = {}
        realized_gains_by_asset = {}

        for tx in self.transactions:
            asset = tx["asset"]
            if asset not in asset_pools:
                asset_pools[asset] = []
                realized_gains_by_asset[asset] = 0.0

            if tx["type"] == "BUY":
                asset_pools[asset].append({
                    "amount": tx["amount"],
                    "cost_basis": tx["price_usd"]
                })
            elif tx["type"] == "SELL":
                sell_qty = tx["amount"]
                sell_price = tx["price_usd"]
                
                while sell_qty > 0 and asset_pools[asset]:
                    batch = asset_pools[asset][0]
                    if batch["amount"] <= sell_qty:
                        gain = batch["amount"] * (sell_price - batch["cost_basis"])
                        realized_gains_by_asset[asset] += gain
                        sell_qty -= batch["amount"]
                        asset_pools[asset].pop(0)
                    else:
                        gain = sell_qty * (sell_price - batch["cost_basis"])
                        realized_gains_by_asset[asset] += gain
                        batch["amount"] -= sell_qty
                        sell_qty = 0

        total_realized_gain = sum(realized_gains_by_asset.values())
        return {
            "total_realized_capital_gains_usd": round(total_realized_gain, 2),
            "breakdown_by_asset": {k: round(v, 2) for k, v in realized_gains_by_asset.items()}
        }


def run_self_test():
    """Executes non-destructive self-test suite to verify functionality."""
    print("==========================================")
    print("  RUNNING SYSTEM SELF-TEST DIAGNOSTICS   ")
    print("==========================================")

    engine = PortfolioTaxEngine()

    # 1. Add Test Transactions
    print("\n[TEST 1] Ingesting Mock Transactions...")
    engine.add_transaction("BUY", "BTC", 1.0, 30000.0, "2023-01-01T10:00:00")
    engine.add_transaction("BUY", "BTC", 0.5, 40000.0, "2023-02-01T10:00:00")
    engine.add_transaction("BUY", "ETH", 2.0, 2000.0, "2023-02-15T10:00:00")
    print("  -> Ingested 3 BUY transactions successfully.")

    # 2. Test Holdings & Valuation
    print("\n[TEST 2] Testing Valuation Calculator...")
    market_prices = {"BTC": 50000.0, "ETH": 3000.0}
    val_report = engine.calculate_valuation(market_prices)
    
    expected_btc_val = 1.5 * 50000.0  # 75000
    expected_eth_val = 2.0 * 3000.0   # 6000
    expected_total = expected_btc_val + expected_eth_val # 81000

    assert val_report["total_portfolio_usd"] == expected_total, \
        f"Valuation Mismatch: Expected {expected_total}, got {val_report['total_portfolio_usd']}"
    print(f"  [PASS] Portfolio Valuation matches expected sum: ${val_report['total_portfolio_usd']:,.2f}")

    # 3. Test FIFO Tax Capital Gains Calculation
    print("\n[TEST 3] Testing FIFO Capital Gains Tax Estimator...")
    # Sell 1.2 BTC at 60,000 USD
    # First batch: 1.0 BTC bought at 30,000 -> gain = 1.0 * (60,000 - 30,000) = 30,000
    # Second batch: 0.2 BTC bought at 40,000 -> gain = 0.2 * (60,000 - 40,000) = 4,000
    # Total expected gain = 34,000
    engine.add_transaction("SELL", "BTC", 1.2, 60000.0, "2023-05-01T10:00:00")
    
    tax_report = engine.estimate_realized_capital_gains_fifo()
    expected_gain = 34000.0

    assert tax_report["total_realized_capital_gains_usd"] == expected_gain, \
        f"Tax Calculation Mismatch: Expected {expected_gain}, got {tax_report['total_realized_capital_gains_usd']}"
    print(f"  [PASS] FIFO Capital Gains match expected gain: ${tax_report['total_realized_capital_gains_usd']:,.2f}")

    print("\n------------------------------------------")
    print("  ALL SELF-TESTS PASSED SUCCESSFULLY! (3/3)")
    print("------------------------------------------\n")


def main():
    parser = argparse.ArgumentParser(description="Crypto Portfolio & Tax Estimator MVP Engine")
    parser.add_argument("--self-test", action="store_true", help="Execute automated self-test diagnostics")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        sys.exit(0)

    print("Crypto Portfolio & Local Tax Engine")
    print("Run with '--self-test' parameter to verify local execution.")


if __name__ == "__main__":
    main()
