import sys
import os
import re
import hashlib
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

class SecurityScannerCore:
    """نواة محللة وأمنية لفحص الروابط والنصوص واكتشاف البرمجيات الخبيثة والتصيد."""
    
    SUSPICIOUS_DOMAINS = ["malware-drop.com", "phishing-hyper.net", "fake-bot-download.xyz"]
    SUSPICIOUS_EXTENSIONS = [".exe", ".scr", ".bat", ".pif", ".vbs"]

    @classmethod
    def scan_url(cls, target_url: str) -> dict:
        parsed = urlparse(target_url)
        domain = parsed.netloc.lower()
        is_suspicious = any(d in domain for d in cls.SUSPICIOUS_DOMAINS)
        
        # فحص الامتدادات الخطرة
        path = parsed.path.lower()
        has_bad_ext = any(path.endswith(ext) for ext in cls.SUSPICIOUS_EXTENSIONS)
        
        risk_score = 0
        if is_suspicious:
            risk_score += 8
        if has_bad_ext:
            risk_score += 6
        if parsed.scheme != "https":
            risk_score += 2

        return {
            "target": target_url,
            "risk_score": min(risk_score, 10),
            "threat_detected": is_suspicious or has_bad_ext,
            "recommendation": "Block and Report" if (is_suspicious or has_bad_ext) else "Safe"
        }

    @classmethod
    def scan_content(cls, content: str) -> dict:
        # البحث عن روابط وهمية أو كلمات مفتاحية للتصيد
        phishing_keywords = ["download trading bot exe", "connect wallet instantly", "claim free tokens"]
        found_keywords = [kw for kw in phishing_keywords if kw in content.lower()]
        
        return {
            "content_length": len(content),
            "matched_phishing_keywords": found_keywords,
            "threat_level": "High" if found_keywords else "Low"
        }

class SimpleHTTPServerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query = parse_qs(parsed_path.query)

        if path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "running", "service": "CryptoBot Security MVP"}).encode("utf-8"))
            
        elif path == "/scan":
            target = query.get("url", [""])[0]
            if not target:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Missing 'url' query parameter"}).encode("utf-8"))
                return
                
            result = SecurityScannerCore.scan_url(target)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(result, indent=2).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Endpoint not found. Use /health or /scan?url=...")

    def log_message(self, format, *args):
        # تعطيل طباعة سجلات الخادم الافتراضية للحفاظ على نظافة المخرجات
        return

def run_self_test():
    print("[*] بدء الاختبار الذاتي (Self-Test) لأنظمة الأمان والتحليل...")
    
    # اختبار 1: رابط خبيث
    res1 = SecurityScannerCore.scan_url("https://malware-drop.com/bot_setup.exe")
    print(f"[Test 1 - Malicious URL]: {res1}")
    assert res1["threat_detected"] == True, "فشل اختبار اكتشاف الرابط الخبيث!"

    # اختبار 2: رابط آمن
    res2 = SecurityScannerCore.scan_url("https://hyperliquid.xyz/trade")
    print(f"[Test 2 - Safe URL]: {res2}")
    assert res2["threat_detected"] == False, "فشل اختبار الرابط الآمن!"

    # اختبار 3: فحص محتوى نصي للتصيد
    res3 = SecurityScannerCore.scan_content("Please download trading bot exe and connect wallet instantly.")
    print(f"[Test 3 - Content Scan]: {res3}")
    assert len(res3["matched_phishing_keywords"]) > 0, "فشل اختبار اكتشاف كلمات التصيد!"

    print("[SUCCESS] اجتاز الكود جميع اختبارات الأمان الذاتية بنجاح تام!")

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        run_self_test()
    else:
        port = 8080
        print(f"[*] تشغيل خادم الحماية وتحليل التداول المحلي على المنفذ {port}...")
        server = HTTPServer(("0.0.0.0", port), SimpleHTTPServerHandler)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n[*] إيقاف الخادم بأمان.")
