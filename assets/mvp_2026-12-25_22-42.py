import sys
import argparse
import json
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from typing import List, Dict, Any

@dataclass
class ReceiptItem:
    id: str
    name: str
    price: float
    purchase_date: str  # صيغة التاريخ: YYYY-MM-DD
    return_window_days: int = 14
    warranty_months: int = 12

    def parse_date(self) -> datetime:
        return datetime.strptime(self.purchase_date, "%Y-%m-%d")

    def return_deadline(self) -> datetime:
        return self.parse_date() + timedelta(days=self.return_window_days)

    def warranty_deadline(self) -> datetime:
        # تقريب الشهر إلى 30 يوماً
        return self.parse_date() + timedelta(days=self.warranty_months * 30)

    def analyze(self, current_date: datetime = None) -> Dict[str, Any]:
        if current_date is None:
            current_date = datetime.now()

        ret_deadline = self.return_deadline()
        war_deadline = self.warranty_deadline()

        days_left_return = (ret_deadline - current_date).days
        days_left_warranty = (war_deadline - current_date).days

        # تحديد حالة مهلة الإرجاع
        if days_left_return < 0:
            return_status = "EXPIRED"
        elif days_left_return <= 3:
            return_status = "CRITICAL_EXPIRING_SOON"
        else:
            return_status = "ACTIVE"

        # تحديد حالة الضمان
        warranty_status = "ACTIVE" if days_left_warranty >= 0 else "EXPIRED"

        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "purchase_date": self.purchase_date,
            "return_deadline": ret_deadline.strftime("%Y-%m-%d"),
            "days_left_for_return": days_left_return,
            "return_status": return_status,
            "warranty_deadline": war_deadline.strftime("%Y-%m-%d"),
            "days_left_for_warranty": days_left_warranty,
            "warranty_status": warranty_status,
        }

class ReceiptTrackerEngine:
    """نواة محرك متتبع الفواتير والإرجاعات لتوليد التقرير المالي والتنبيهات"""
    def __init__(self):
        self.items: List[ReceiptItem] = []

    def add_item(self, item: ReceiptItem):
        self.items.append(item)

    def generate_report(self, reference_date: datetime = None) -> Dict[str, Any]:
        ref_date = reference_date or datetime.now()
        analyzed_items = [item.analyze(ref_date) for item in self.items]
        
        total_value = sum(i["price"] for i in analyzed_items)
        returnable_value = sum(
            i["price"] for i in analyzed_items if i["return_status"] in ["ACTIVE", "CRITICAL_EXPIRING_SOON"]
        )
        critical_returns = [i for i in analyzed_items if i["return_status"] == "CRITICAL_EXPIRING_SOON"]

        return {
            "summary": {
                "total_tracked_items": len(analyzed_items),
                "total_purchases_value": round(total_value, 2),
                "returnable_value_at_risk": round(returnable_value, 2),
                "critical_action_needed_count": len(critical_returns)
            },
            "items": analyzed_items
        }

def run_self_test() -> bool:
    print("=== بدء الاختبار الذاتي لمحرك متتبع الفواتير والضمان ===")
    test_date = datetime(2023, 10, 15)
    
    # حالة 1: أداة مهلة إرجاعها تنتهي قريباً (تبقى يوم واحد)
    item1 = ReceiptItem(
        id="REC-001",
        name="سماعات لاسلكية",
        price=150.00,
        purchase_date="2023-10-02",
        return_window_days=14,
        warranty_months=24
    )
    
    # حالة 2: أداة انتهت مهلة إرجاعها والضمان لا يزال سارياً
    item2 = ReceiptItem(
        id="REC-002",
        name="ساعة ذكية",
        price=300.00,
        purchase_date="2023-09-01",
        return_window_days=14,
        warranty_months=12
    )

    engine = ReceiptTrackerEngine()
    engine.add_item(item1)
    engine.add_item(item2)

    report = engine.generate_report(reference_date=test_date)
    
    try:
        assert report["summary"]["total_tracked_items"] == 2, "خطأ في عدد العناصر"
        assert report["summary"]["total_purchases_value"] == 450.00, "خطأ في إجمالي القيمة"
        assert report["summary"]["critical_action_needed_count"] == 1, "خطأ في عدد التنبيهات الحرجة"
        assert report["items"][0]["return_status"] == "CRITICAL_EXPIRING_SOON", "خطأ في حالة الإرجاع للحالة 1"
        assert report["items"][1]["return_status"] == "EXPIRED", "خطأ في حالة الإرجاع للحالة 2"
        assert report["items"][1]["warranty_status"] == "ACTIVE", "خطأ في حالة الضمان للحالة 2"
        
        print("[نجاح] اجتاز المحرك جميع اختبارات المنطق المالي والتواريخ.")
        print("\nمعاينة التقرير الناتج (JSON):")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return True
    except AssertionError as e:
        print(f"[فشل] فشل الاختبار الذاتي: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Receipt & Return Tracker Micro-SaaS Engine")
    parser.add_argument("--self-test", action="store_true", help="تشغيل الاختبار الذاتي للمحرك")
    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("محرك متتبع الفواتير جاهز للعمل.")
        print("استخدم المعامل --self-test لتشغيل الفحص الذاتي.")

if __name__ == "__main__":
    main()
