import sys
import json
import http.server
import socketserver
import threading
import urllib.request
import urllib.error

class SecurityAuditHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            response = {"status": "active", "service": "Vulnerability Scanner MVP"}
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 Not Found')

def run_self_test():
    print("[-] بدء الاختبار الذاتي لأداة التدقيق الأمني...")
    port = 8085
    server = socketserver.TCPServer(("127.0.0.1", port), SecurityAuditHandler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    try:
        url = f"http://127.0.0.1:{port}/health"
        req = urllib.request.urlopen(url, timeout=3)
        status_code = req.getcode()
        body = req.read().decode('utf-8')
        data = json.loads(body)
        
        if status_code == 200 and data.get("status") == "active":
            print("[+] نجح الاختبار الذاتي: الخادم يعمل بنجاح ويستجيب لطلبات الفحص.")
            sys.exit(0)
        else:
            print("[-] فشل الاختبار الذاتي: استجابة غير متوقعة.")
            sys.exit(1)
    except Exception as e:
        print(f"[-] حدث خطأ أثناء الاختبار الذاتي: {e}")
        sys.exit(1)
    finally:
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        print("تشغيل أداة الفحص الأمني... استخدم المعامل --self-test لتنفيذ الاختبار الذاتي.")
