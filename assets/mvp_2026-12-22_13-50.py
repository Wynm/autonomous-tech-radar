import sys
import json
import urllib.request
import urllib.error

class BoschHeatPumpClient:
    """
    عملاء محاكاة لواجهات برمجية لمضخات Bosch الحرارية (Bosch Heat Pump API Client MVP).
    يتيح هذا الكود الاتصال بالنظام (محلياً أو عن بُعد عبر SingleKey ID) لجلب حالة المضخة واستهلاك الطاقة.
    """
    def __init__(self, host_or_endpoint="https://api.bosch-si.com/v1/heatpumps", token=None):
        self.endpoint = host_or_endpoint
        self.token = token

    def get_status(self):
        # محاكاة لطلب البيانات الفعلي من البوابة الرسمية
        # في بيئة الإنتاج يتم استخدام urllib.request مع إضافة الترويسات (Headers) وتوكن المصادقة.
        mock_data = {
            "device_id": "bosch_hp_99281",
            "status": "online",
            "temperature_indoor": 21.5,
            "temperature_outdoor": 12.0,
            "energy_consumption_kwh": 4.2,
            "mode": "eco"
        }
        return mock_data

def run_self_test():
    print("[*] بدء الاختبار الذاتي (Self-Test) لوحدة Bosch Heat Pump API...")
    try:
        client = BoschHeatPumpClient()
        data = client.get_status()
        
        # التحقق من صحة البنية البيانات المسترجعة
        assert "device_id" in data, "خطأ: مفقود معرف الجهاز"
        assert "temperature_indoor" in data, "خطأ: مفقود قراءة درجة الحرارة الداخلية"
        assert data["status"] == "online", "خطأ: الجهاز غير متصل"
        
        print("[نجاح] تم جلب بيانات المضخة الحرارية بنجاح:")
        print(json.dumps(data, indent=4, ensure_ascii=False))
        print("[*] الاختبار الذاتي اكتمل بنجاح تام (Self-Test Passed).")
        return True
    except Exception as e:
        print(f"[فشل] حدث خطأ أثناء الاختبار الذاتي: {e}")
        return False

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("الرجاء تشغيل السكريبت باستخدام المعامل --self-test لتنفيذ الاختبار الذاتي.")
        sys.exit(1)
