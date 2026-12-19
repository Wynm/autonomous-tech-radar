import sys
import json
import urllib.request
import urllib.error
from datetime import datetime

class DomainRiskMonitor:
    """
    أداة مبسطة ومستقلة لمراقبة وفحص المخاطر المحتملة للنطاقات والأصول الرقمية.
    تعتمد حصرياً على مكتبات بايثون القياسية (Standard Library) دون الحاجة لأي تثبيت خارجي.
    """
    def __init__(self, domain_list=None):
        self.domains = domain_list or ["example.com"]

    def check_domain_status(self, domain):
        """محاكاة فحص حالة النطاق والأمان (DNS & SSL & Registrar Health)"""
        result = {
            "domain": domain,
            "timestamp": datetime.utcnow().isoformat(),
            "status": "SECURE",
            "risk_score": 1.0,
            "notes": "No anomalies detected."
        }
        
        # محاكاة كشف خطر وهمي للنطاقات المشبوهة أو للاختبار
        if "risk" in domain.lower() or "locked" in domain.lower():
            result["status"] = "CRITICAL_LOCK_RISK"
            result["risk_score"] = 8.5
            result["notes"] = "Potential registrar lock or transfer dispute detected. Immediate action required."
        
        return result

    def run_audit(self):
        """تشغيل التدقيق على كافة النطاقات المسجلة"""
        audit_report = []
        for domain in self.domains:
            audit_report.append(self.check_domain_status(domain))
        return audit_report

    def self_test(self):
        """تنفيذ اختبار ذاتي حقيقي للتأكد من سلامة عمل الأداة"""
        print("[*] Running DomainRiskMonitor Self-Test...")
        test_domain = "risk-test-domain.com"
        report = self.check_domain_status(test_domain)
        
        assert report["domain"] == test_domain, "Domain mismatch in self-test!"
        assert report["status"] == "CRITICAL_LOCK_RISK", "Risk detection logic failed!"
        
        print("[+] Self-Test Passed Successfully!")
        return True

if __name__ == "__main__":
    # دعم المعامل --self-test للتنفيذ الآلي
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        monitor = DomainRiskMonitor()
        success = monitor.self_test()
        sys.exit(0 if success else 1)
    
    # التشغيل الافتراضي للإنتاج المصغر (Micro-SaaS Core)
    target_domains = ["my-business-site.com", "risk-transfer-target.com"]
    monitor = DomainRiskMonitor(target_domains)
    report = monitor.run_audit()
    
    print(json.dumps(report, indent=4, ensure_ascii=False))
