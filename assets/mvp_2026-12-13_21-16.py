import argparse
import datetime
import json
import math
import sys
from dataclasses import asdict, dataclass
from typing import Dict, List


@dataclass
class AssetPosition:
    symbol: str
    weight: float  # النسبة المئوية من المحفظة (0 - 100)
    leverage: float  # الرافعة المالية (مثل 1.0, 5.0)
    stop_loss_pct: float  # نسبة أوقف الخسارة (0 تعني عدم وجود وقف خسارة)
    volatility: float  # التقلب السنوي كنسبة عشرية (مثلاً 0.25)


class TradingRiskEngine:
    """محرك تدقيق مخاطر التداول مؤتمت يعتمد على قواعد استراتيجية AI Trading Desk."""

    MAX_CONCENTRATION_LIMIT = 30.0  # الحد الأقصى لتركيز أصل واحد %
    MAX_SAFE_LEVERAGE = 3.0  # أقصى رافعة مالية مرجحة آمنة
    MAX_PORTFOLIO_VOLATILITY = 0.35  # حد تقلب المحفظة الأعلى

    def audit_portfolio(self, portfolio: List[AssetPosition]) -> Dict[str, any]:
        total_weight = sum(p.weight for p in portfolio)
        if not math.isclose(total_weight, 100.0, abs_tol=0.1):
            return {
                "status": "ERROR",
                "message": f"مجموع أوزان المحفظة يجب أن يساوي 100%. المجموع الحالي: {total_weight}%",
            }

        risk_score = 100.0
        flags = []

        # 1. فحص مخاطر التركيز (Concentration Risk)
        for asset in portfolio:
            if asset.weight > self.MAX_CONCENTRATION_LIMIT:
                penalty = (asset.weight - self.MAX_CONCENTRATION_LIMIT) * 0.75
                risk_score -= penalty
                flags.append(
                    f"HIGH_CONCENTRATION: الأصل {asset.symbol} يشكل {asset.weight}% من المحفظة (الحد الآمن: {self.MAX_CONCENTRATION_LIMIT}%)"
                )

        # 2. فحص الرافعة المالية المرجحة (Weighted Leverage)
        weighted_leverage = (
            sum(p.weight * p.leverage for p in portfolio) / 100.0
        )
        if weighted_leverage > self.MAX_SAFE_LEVERAGE:
            penalty = (weighted_leverage - self.MAX_SAFE_LEVERAGE) * 15.0
            risk_score -= penalty
            flags.append(
                f"EXCESSIVE_LEVERAGE: الرافعة المرجحة {weighted_leverage:.2f}x تتجاوز الحد الآمن ({self.MAX_SAFE_LEVERAGE}x)"
            )

        # 3. فحص غياب وقف الخسارة (Stop-Loss Coverage)
        unprotected = [p for p in portfolio if p.stop_loss_pct <= 0]
        if unprotected:
            penalty = len(unprotected) * 12.0
            risk_score -= penalty
            symbols = ", ".join([p.symbol for p in unprotected])
            flags.append(
                f"NO_STOP_LOSS: الأصول التالية تفتقر لأوامر وقف الخسارة: {symbols}"
            )

        # 4. فحص تقلب المحفظة المرجح (Weighted Volatility)
        weighted_vol = sum(p.weight * p.volatility for p in portfolio) / 100.0
        if weighted_vol > self.MAX_PORTFOLIO_VOLATILITY:
            risk_score -= 10.0
            flags.append(
                f"HIGH_VOLATILITY: تقلب المحفظة المتوقع {weighted_vol*100:.1f}% مرتفع جداً"
            )

        final_score = max(0.0, round(risk_score, 2))

        if final_score >= 80:
            rating = "LOW_RISK (PASS)"
        elif final_score >= 55:
            rating = "MEDIUM_RISK (WARNING)"
        else:
            rating = "HIGH_RISK (REJECT)"

        return {
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "risk_score": final_score,
            "risk_rating": rating,
            "weighted_leverage": round(weighted_leverage, 2),
            "portfolio_volatility_pct": round(weighted_vol * 100, 2),
            "detected_violations": flags,
            "decision": (
                "APPROVED"
                if final_score >= 70
                else "NEEDS_REBALANCING"
                if final_score >= 50
                else "REJECTED"
            ),
        }


def run_self_test() -> bool:
    """تنفيذ اختبار ذاتي تلقائي للخدمة دون تعديل أي ملفات نظام."""
    print("=== بدء الاختبار الذاتي لمحرك مخاطر التداول (Self-Test) ===")

    engine = TradingRiskEngine()

    # محفظة عالية المخاطر
    high_risk_data = [
        AssetPosition(
            symbol="BTC",
            weight=70.0,
            leverage=5.0,
            stop_loss_pct=0.0,
            volatility=0.60,
        ),
        AssetPosition(
            symbol="ETH",
            weight=30.0,
            leverage=3.0,
            stop_loss_pct=2.0,
            volatility=0.70,
        ),
    ]

    # محفظة متوازنة وآمنة
    balanced_data = [
        AssetPosition(
            symbol="AAPL",
            weight=25.0,
            leverage=1.0,
            stop_loss_pct=4.0,
            volatility=0.18,
        ),
        AssetPosition(
            symbol="MSFT",
            weight=25.0,
            leverage=1.0,
            stop_loss_pct=5.0,
            volatility=0.20,
        ),
        AssetPosition(
            symbol="BTC",
            weight=15.0,
            leverage=1.0,
            stop_loss_pct=5.0,
            volatility=0.55,
        ),
        AssetPosition(
            symbol="CASH",
            weight=35.0,
            leverage=1.0,
            stop_loss_pct=0.0,
            volatility=0.00,
        ),
    ]

    # اختبار المحفظة عالية المخاطر
    res_high = engine.audit_portfolio(high_risk_data)
    print("\n[1/2] نتيجة اختبار محفظة عالية المخاطر:")
    print(json.dumps(res_high, ensure_ascii=False, indent=2))
    assert res_high["decision"] == "REJECTED", "فشل اختبار المحفظة الخطرة"
    assert (
        len(res_high["detected_violations"]) >= 3
    ), "لم يتم اكتشاف جميع المخالفات"

    # اختبار المحفظة المتوازنة
    res_bal = engine.audit_portfolio(balanced_data)
    print("\n[2/2] نتيجة اختبار محفظة آمنة وموزونة:")
    print(json.dumps(res_bal, ensure_ascii=False, indent=2))
    assert res_bal["decision"] == "APPROVED", "فشل اختبار المحفظة المتوازنة"
    assert res_bal["risk_score"] >= 80.0, "النتيجة اقل من المتوقع للمحفظة الآمنة"

    print("\n>>> اكتمل الاختبار الذاتي بنجاح: جميع الأنظمة تعمل بدقة! <<<")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="AI Trading Desk - Micro-SaaS Risk Engine MVP"
    )
    parser.add_argument(
        "--self-test", action="store_true", help="تشغيل الاختبار الذاتي للخدمة"
    )
    parser.add_argument(
        "--audit-json",
        type=str,
        help="إدخال كود JSON للمحفظة المراد تحليلها",
    )

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    if args.audit_json:
        try:
            raw_data = json.loads(args.audit_json)
            positions = [AssetPosition(**item) for item in raw_data]
            engine = TradingRiskEngine()
            result = engine.audit_portfolio(positions)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        except Exception as e:
            print(
                json.dumps(
                    {"status": "ERROR", "message": f"خطأ في تحليل البيانات: {str(e)}"},
                    ensure_ascii=False,
                )
            )
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
