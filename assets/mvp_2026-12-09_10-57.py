#!/usr/bin/env python3
"""
TallyForge Mini-Arbitrage & ROI Engine (MVP)
Author: AI Assistant
Description: Calculates trade arbitrage margins and crafting ROI for virtual/digital economies.
Usage: python script.py [--self-test]
"""

import sys
import json

class TallyForgeEngine:
    def __init__(self):
        # Sample market data: Item name -> {City A Price, City B Price, Crafting Cost, Market Tax Rate}
        self.market_data = {
            "T8_ORE": {"buy_city": 12500, "sell_city": 14200, "craft_cost": 10000, "tax": 0.06},
            "T7_CLOTH": {"buy_city": 8300, "sell_city": 9600, "craft_cost": 7000, "tax": 0.06},
            "T6_WOOD": {"buy_city": 4500, "sell_city": 5100, "craft_cost": 3800, "tax": 0.06}
        }

    def calculate_arbitrage(self, item_name, data):
        """Calculates profit and ROI for moving items between markets."""
        buy_price = data["buy_city"]
        sell_price = data["sell_city"]
        tax_amount = sell_price * data["tax"]
        net_return = sell_price - tax_amount
        net_profit = net_return - buy_price
        roi = (net_profit / buy_price) * 100 if buy_price > 0 else 0
        return {
            "item": item_name,
            "net_profit": round(net_profit, 2),
            "roi_percent": round(roi, 2),
            "viable": net_profit > 0
        }

    def run_analysis(self):
        results = {}
        for item, data in self.market_data.items():
            results[item] = self.calculate_arbitrage(item, data)
        return results

    def self_test(self):
        """Executes self-test to verify mathematical accuracy and execution flow."""
        print("[*] Running TallyForge Engine Self-Test...")
        test_item = "TEST_ITEM"
        test_data = {"buy_city": 100, "sell_city": 200, "craft_cost": 50, "tax": 0.10}
        
        # Calculation: Sell(200) - Tax(20) = 180. Net Profit = 180 - 100 = 80. ROI = 80%.
        res = self.calculate_arbitrage(test_item, test_data)
        
        expected_profit = 80.0
        expected_roi = 80.0
        
        assert res["net_profit"] == expected_profit, f"Profit mismatch: got {res['net_profit']}"
        assert res["roi_percent"] == expected_roi, f"ROI mismatch: got {res['roi_percent']}"
        assert res["viable"] is True, "Viability check failed."
        
        print("[+] Self-Test Passed Successfully! Core engine is operational.")
        return True

def main():
    engine = TallyForgeEngine()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        success = engine.self_test()
        sys.exit(0 if success else 1)
    
    print("=== TallyForge Market Analysis Engine ===")
    analysis = engine.run_analysis()
    print(json.dumps(analysis, indent=4))

if __name__ == "__main__":
    main()
