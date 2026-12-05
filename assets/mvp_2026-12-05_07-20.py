import sys
import json
import urllib.request
import argparse
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class GridLevel:
    price: float
    order_type: str  # 'BUY' or 'SELL'
    status: str = 'PENDING'

class CryptoGridEngine:
    """محرك تداول الشبكات واختبار الإستراتيجيات دون مكتبات خارجية."""
    def __init__(self, lower_price: float, upper_price: float, num_grids: int, investment: float):
        self.lower_price = lower_price
        self.upper_price = upper_price
        self.num_grids = num_grids
        self.investment = investment
        self.grid_step = (upper_price - lower_price) / num_grids
        self.grids: List[GridLevel] = []
        self._build_grid()

    def _build_grid(self):
        for i in range(self.num_grids + 1):
            price = round(self.lower_price + (i * self.grid_step), 2)
            # النصف الأقل للشراء، والنصف الأعلى للبيع
            order_type = 'BUY' if i <= self.num_grids // 2 else 'SELL'
            self.grids.append(GridLevel(price=price, order_type=order_type))

    def evaluate_price(self, current_price: float) -> Dict[str, Any]:
        """محاكاة تنفيذ الأوامر بناءً على السعر الحالي."""
        executed_orders = []
        for grid in self.grids:
            if grid.status == 'PENDING':
                if grid.order_type == 'BUY' and current_price <= grid.price:
                    grid.status = 'EXECUTED'
                    executed_orders.append({'type': 'BUY', 'price': grid.price})
                elif grid.order_type == 'SELL' and current_price >= grid.price:
                    grid.status = 'EXECUTED'
                    executed_orders.append({'type': 'SELL', 'price': grid.price})
        return {'current_price': current_price, 'executed': executed_orders}

def fetch_live_btc_price() -> float:
    """جلب سعر البيتكوين المباشر من Binance API باستخدام urllib فقط."""
    url = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
    req = urllib.request.Request(url, headers={'User-Agent': 'Python Standard Library'})
    with urllib.request.urlopen(req, timeout=5) as response:
        data = json.loads(response.read().decode('utf-8'))
        return float(data['price'])

def run_self_test() -> int:
    """اختبار ذاتي شامل للمحرك والاتصال بالبيانات المباشرة."""
    print("=== بدء الاختبار الذاتي لمحرك Grid Trading ===")
    try:
        # 1. اختبار بناء الشبكة
        engine = CryptoGridEngine(lower_price=60000.0, upper_price=70000.0, num_grids=10, investment=1000.0)
        assert len(engine.grids) == 11, "فشل: عدد مستويات الشبكة غير صحيح"
        assert engine.grid_step == 1000.0, "فشل: حساب خطوة الشبكة غير صحيح"
        print("[نجاح] اختبار بناء المستويات والحسابات الرياضية.")

        # 2. اختبار تنفيذ الأوامر الشبيه بالمحاكاة
        res = engine.evaluate_price(59500.0)
        assert len(res['executed']) > 0, "فشل: عدم رصد تنفيذ أمر الشراء عند انخفاض السعر"
        print("[نجاح] اختبار منطق التنفيذ والمحاكاة.")

        # 3. اختبار الاتصال بالشبكة العامة (Fetch Real API Data)
        try:
            live_price = fetch_live_btc_price()
            assert live_price > 0, "فشل: قيمة السعر المباشر غير صحيحة"
            print(f"[نجاح] الاتصال بـ Binance API (سعر BTC الحالي: ${live_price:,.2f}).")
        except Exception as e:
            print(f"[تحذير] تعذر الاتصال بـ API المباشر (تأكد من الاتصال بالإنترنت): {e}")

        print("\n>>> اكتمل الاختبار الذاتي بنجاح: المحرك جاهز للتشغيل والتطوير <<<")
        return 0
    except Exception as err:
        print(f"\n[فشل] خطأ أثناء الاختبار الذاتي: {err}")
        return 1

def main():
    parser = argparse.ArgumentParser(description="Crypto Grid Bot Core Engine (MVP)")
    parser.add_argument("--self-test", action="store_true", help="تشغيل الاختبار الذاتي للتحقق من سلامة الكود")
    args = parser.parse_args()

    if args.self_test:
        sys.exit(run_self_test())

    print("تشغيل أداة Crypto Grid Bot (النواة)...")
    bot = CryptoGridEngine(lower_price=60000.0, upper_price=70000.0, num_grids=5, investment=500.0)
    print(f"تم إعداد الشبكة بنجاح ({len(bot.grids)} مستويات):")
    for g in bot.grids:
        print(f"  - مستوى: ${g.price:<10.2f} | النوع: {g.order_type:<4} | الحالة: {g.status}")
    
    print("\nملاحظة: لتنفيذ اختبار ذاتي تلقائي، أضف المعامل: --self-test")

if __name__ == "__main__":
    main()
