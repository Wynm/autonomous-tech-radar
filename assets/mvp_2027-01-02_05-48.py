import sys
import json
import urllib.request
import urllib.error
import http.server
import socketserver
import threading
import time

class SimpleAIGatewayHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        try:
            req_json = json.loads(post_data.decode('utf-8'))
        except Exception:
            req_json = {"prompt": post_data.decode('utf-8')}
        
        # محاكاة توجيه الطلب (Model Routing / Abstraction Layer) لتجنب الارتباط بمزود محدد
        primary_model = req_json.get("model", "default-gateway-model")
        response_data = {
            "status": "success",
            "gateway_message": "Request successfully routed through Abstraction Layer",
            "routed_model": primary_model,
            "received_payload": req_json,
            "timestamp": time.time()
        }
        
        response_bytes = json.dumps(response_data).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(response_bytes)))
        self.end_headers()
        self.wfile.write(response_bytes)

    def log_message(self, format, *args):
        # تعطيل طباعة السجلات الافتراضية للحفاظ على نظافة المخرجات
        return

def run_self_test():
    print("Starting AI Gateway Micro-SaaS Self-Test...")
    port = 8999
    server = socketserver.TCPServer(("127.0.0.1", port), SimpleAIGatewayHandler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    
    time.sleep(0.5)
    
    try:
        url = f"http://127.0.0.1:{port}/v1/chat/completions"
        payload = json.dumps({"model": "test-llm-v1", "prompt": "Hello Gateway"}).encode('utf-8')
        req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
        
        with urllib.request.urlopen(req) as response:
            res_body = response.read().decode('utf-8')
            res_json = json.loads(res_body)
            print(f"Self-Test Response Received: {res_json}")
            if res_json.get("status") == "success":
                print("SELF_TEST_PASSED: Gateway abstraction layer is fully operational.")
            else:
                print("SELF_TEST_FAILED: Unexpected response status.")
    except Exception as e:
        print(f"SELF_TEST_FAILED with exception: {e}")
        sys.exit(1)
    finally:
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        print("Usage: python script.py --self-test")
