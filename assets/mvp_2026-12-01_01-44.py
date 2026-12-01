import argparse
import json
import sys
from datetime import datetime


class PhysicalMediaArbitrageEngine:
    """محرك حساب فارق السعر والربحية للوسائط المادية الفاخرة (Steelbooks / 4K / Collector Editions)"""

    def __init__(self, platform_fee_pct: float = 0.13, avg_shipping: float = 4.50):
        self.platform_fee_pct = platform_fee_pct
        self.avg_shipping = avg_shipping

    def calculate_deal(self, buy_price: float, target_resale_price: float) -> dict:
        """حساب صافي الربح ونسبة العائد على الاستثمار بناءً على الرسوم والشحن"""
        platform_fee = target_resale_price * self.platform_fee_pct
        total_cost = buy_price + self.avg_shipping
        net_profit = target_resale_price - (total_cost + platform_fee)
        roi = (net_profit / total_cost) * 100 if total_cost > 0 else 0.0

        # تحديد إشارة الصفقة
        if net_profit >= 15.0 and roi >= 40.0:
            signal = "HIGH_PROFIT_GOLDEN_DEAL"
        elif net_profit > 5.0 and roi >= 20.0:
            signal = "MODERATE_DEAL"
        else:
            signal = "SKIP_LOW_MARGIN"

        return {
            "buy_price": round(buy_price, 2),
            "target_resale_price": round(target_resale_price, 2),
            "estimated_platform_fee": round(platform_fee, 2),
            "total_cost": round(total_cost, 2),
            "net_profit": round(net_profit, 2),
            "roi_percentage": round(roi, 2),
            "signal": signal,
        }

    def analyze_batch(self, items: list) -> list:
        """تحليل قائمة من المنتجات المادية لفرز الفرص الأكثر ربحية"""
        results = []
        for item in items:
            metrics = self.calculate_deal(
                item["retail_price"], item["resale_price"]
            )
            results.append(
                {
                    "item_id": item.get("id"),
                    "title": item.get("title"),
                    "category": item.get("category", "Steelbook/4K"),
                    **metrics,
                }
            )
        return results


def run_self_test():
    """تشغيل اختبار ذاتي قياسي والتأكد من صحة الحسابات دون تعديل نظام الملفات"""
    print("=== RUNNING SELF-TEST: PHYSICAL MEDIA ARBITRAGE ENGINE ===")

    engine = PhysicalMediaArbitrageEngine(
        platform_fee_pct=0.13, avg_shipping=4.50
    )

    test_inventory = [
        {
            "id": "MEDIA-001",
            "title": "Oppenheimer 4K Ultra HD Steelbook (Limited Edition)",
            "retail_price": 29.99,
            "resale_price": 75.00,
        },
        {
            "id": "MEDIA-002",
            "title": "Standard Blu-ray Movie (Mass Market)",
            "retail_price": 14.99,
            "resale_price": 18.00,
        },
        {
            "id": "MEDIA-003",
            "title": "The Dark Knight Trilogy 4K Collector Boxset",
            "retail_price": 49.99,
            "resale_price": 115.00,
        },
    ]

    analysis = engine.analyze_batch(test_inventory)

    # التحقق البرمجي من النتائج المتوقعة
    assert len(analysis) == 3, "Test Failed: Item count mismatch."
    assert (
        analysis[0]["signal"] == "HIGH_PROFIT_GOLDEN_DEAL"
    ), "Test Failed: ITEM-001 should be GOLDEN_DEAL."
    assert (
        analysis[1]["signal"] == "SKIP_LOW_MARGIN"
    ), "Test Failed: ITEM-002 should be SKIP."
    assert analysis[0]["net_profit"] > 30.0, "Test Failed: Profit math error."

    output = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "test_status": "SUCCESS",
        "processed_items": len(analysis),
        "golden_opportunities_found": sum(
            1 for x in analysis if x["signal"] == "HIGH_PROFIT_GOLDEN_DEAL"
        ),
        "sample_output": analysis[0],
    }

    print(json.dumps(output, indent=2, ensure_ascii=False))
    print("=== SELF-TEST PASSED SUCCESSFULLY ===")
    sys.exit(0)


def main():
    parser = argparse.ArgumentParser(
        description="Physical Media Arbitrage & Profitability Analyzer"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run self-diagnostic test and exit.",
    )
    parser.add_argument(
        "--buy", type=float, help="Retail buy price of the physical item."
    )
    parser.add_argument(
        "--sell", type=float, help="Estimated resale price on secondary market."
    )

    args = parser.parse_args()

    if args.self_test:
        run_self_test()

    if args.buy is not None and args.sell is not None:
        engine = PhysicalMediaArbitrageEngine()
        result = engine.calculate_deal(args.buy, args.sell)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(
            "Physical Media Arbitrage Calculator.\n"
            "Use --self-test to verify functionality, or pass --buy <PRICE> and --sell <PRICE>."
        )


if __name__ == "__main__":
    main()
