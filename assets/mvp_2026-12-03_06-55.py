import sys
import os
import hashlib
import hmac
import time

class QuantumSafeConfigAuditor:
    """
    أداة أتمتة لتدقيق إعدادات الأمان والتحقق من دعم التشفير المقاوم للكم (Post-Quantum Readiness)
    وتفعيل خيارات المفاتيح المشتركة مسبقاً (PSK) توصيةً لتوجيهات NSA و WireGuard v2.
    """
    def __init__(self, config_path=None):
        self.config_path = config_path
        self.audit_results = {}

    def analyze_config(self, sample_content=None):
        """تحليل ملف الإعدادات والبحث عن ثغرات التشفير التقليدي أو غياب PSK."""
        if sample_content is None:
            if self.config_path and os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    content = f.read()
            else:
                # إعداد افتراضي تجريبي للفحص
                content = "[Peer]\nPublicKey = dummy_key\n# PresharedKey missing\nAllowedIPs = 0.0.0.0/0"
        else:
            content = sample_content

        has_psk = "PresharedKey" in content
        uses_modern_crypto = "ChaCha20Poly1305" in content or "ML-KEM" in content or "PostQuantum" in content
        
        score = 100
        recommendations = []

        if not has_psk:
            score -= 40
            recommendations.append("تحذير حرج: غياب المفتاح المشترك مسبقاً (PresharedKey)، يوصى بتفعيله فوراً كمقاومة أولية للكم.")
        
        if not uses_modern_crypto:
            score -= 30
            recommendations.append("تنبيه: التشفير الحالي قد يكون عرضة لهجمات الحواسيب الكمومية المستقبلية، يجب التخطيط للانتقال إلى خوارزميات PQC.")

        if score < 0:
            score = 0

        self.audit_results = {
            "score": score,
            "status": "SECURE" if score >= 80 else "VULNERABLE",
            "recommendations": recommendations,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        return self.audit_results

    def run_self_test(self):
        """تنفيذ اختبار ذاتي حقيقي للتأكد من سلامة عمل الأداة وطباعة النتائج."""
        print("[-] بدء الاختبار الذاتي (Self-Test) لأداة التدقيق الأمني...")
        test_payload = "[Interface]\nPrivateKey = test\n[Peer]\nPublicKey = test\n# PresharedKey = missing_intentionally"
        res = self.analyze_config(sample_content=test_payload)
        
        print(f"[+] حالة الفحص: {res['status']}")
        print(f"[+] نقاط الأمان: {res['score']}/100")
        print(f"[+] التوصيات المكتشفة: {len(res['recommendations'])}")
        for idx, rec in enumerate(res['recommendations'], 1):
            print(f"    {idx}. {rec}")
        
        assert res['score'] == 30, "خطأ في حساب نقاط التدقيق!"
        print("[✔] نجح الاختبار الذاتي للأداة بكفاءة ودون أخطاء!")
        return True

if __name__ == "__main__":
    auditor = QuantumSafeConfigAuditor()
    if "--self-test" in sys.argv:
        success = auditor.run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("تشغيل افتراضي: استخدم الوسيط --self-test لتنفيذ الاختبار الذاتي.")
        auditor.run_self_test()
