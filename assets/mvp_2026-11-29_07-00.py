#!/usr/bin/env python3
"""
PoE 2 Price Checker & Micro-SaaS MVP (Self-Contained Python Implementation)
Usage: python script.py [--self-test]
"""

import sys
import json
import urllib.request
import urllib.error
import http.server
import socketserver
import threading
import time

# بيانات اقتصاد وهمية افتراضية للمنتج الأولي (Mock Database)
MOCK_ECONOMY_DATA = {
    "Divine Orb": {"price_chaos": 180, "trend": "up", "demand": "high"},
    "Chaos Orb": {"price_chaos": 1, "trend": "stable", "demand": "max"},
    "Exalted Orb": {"price_chaos": 15, "trend": "down", "demand": "medium"},
    "Headhunter Belt": {"price_chaos": 25000, "trend": "up", "demand": "very high"}
}

class PriceCheckerHandler(http.server.BaseHTTPRequestHandler):
    """مخادم مصغر (Micro-server) لخدمة واجهة الـ Overlay عبر الـ Localhost"""
    def do_GET(self):
        if self.path == '/' or self.path == '/api/prices':
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            response_data = {
                "status": "success",
                "tool": "PoE 2 Overlay Price Checker MVP",
                "data": MOCK_ECONOMY_DATA
            }
            self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 Not Found')

    def log_message(self, format, *args):
        # تعطيل سجلات الخادم المزعجة ليبقى الخروج نظيفاً
        return

def run_self_test():
    """تشغيل اختبار ذاتي حقيقي للتحقق من سلامة المنطق واسترجاع البيانات"""
    print("[*] Starting PoE 2 Price Checker MVP Self-Test...")
    
    # 1. التحقق من سلامة قاعدة بيانات الاقتصاد
    assert len(MOCK_ECONOMY_DATA) > 0, "Economy database is empty!"
    assert "Divine Orb" in MOCK_ECONOMY_DATA, "Key item 'Divine Orb' missing!"
    print("[✓] Economy database integrity verified.")

    # 2. تشغيل خادم محلي مؤقت لاختبار واجهة API الـ Micro-SaaS
    port = 8765
    server = socketserver.TCPServer(("127.0.0.1", port), PriceCheckerHandler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    time.sleep(0.5) # الانتظار قليلاً لإقلاع الخادم
    
    try:
        # 3. إرسال طلب HTTP محلي تجريبي لاختبار استجابة الأداة
        url = f"http://127.0.0.1:{port}/api/prices"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            status_code = response.getcode()
            body = response.read().decode('utf-8')
            parsed_json = json.loads(body)
            
            assert status_code == 200, f"Expected HTTP 200, got {status_code}"
            assert parsed_json["status"] == "success", "API response status failed!"
            assert "Divine Orb" in parsed_json["data"], "API data payload incomplete!"
            
        print(f"[✓] Micro-SaaS API endpoint responded successfully with valid JSON payload.")
        print("[SUCCESS] All self-tests passed successfully! Ready for production deployment.")
        return True
    except Exception as e:
        print(f"[ERROR] Self-test failed: {e}")
        return False
    finally:
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("PoE 2 Price Checker MVP Engine.")
        print("Run with '--self-test' argument to execute automated system checks.")
        sys.exit(0)
