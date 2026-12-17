import sys
import json
import http.server
import socketserver
import urllib.parse
import threading
import time

# Micro-SaaS Local-first Metrics Dashboard Task Broker (Inspired by jr-agent)
class MetricsBrokerHandler(http.server.BaseHTTPRequestHandler):
    metrics_db = {
        "requests": 1250,
        "visits": 4300,
        "seo_rank": 14,
        "backlinks": 320
    }

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        if parsed_path.path == '/':
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            response_data = {
                "status": "success",
                "tool": "jr-agent-local-broker",
                "metrics": self.metrics_db
            }
            self.wfile.write(json.dumps(response_data, indent=2).encode('utf-8'))
        elif parsed_path.path == '/health':
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"status":"healthy"}')
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 Not Found')

    def log_message(self, format, *args):
        # Suppress standard server logs for clean testing output
        return

def run_server(port=8080):
    handler = MetricsBrokerHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"Metrics Broker serving at port {port}")
        httpd.serve_forever()

def self_test():
    print("Executing Self-Test for Micro-SaaS Broker...")
    port = 8999
    server_thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    server_thread.start()
    time.sleep(1) # Wait for server to spin up

    import urllib.request
    try:
        url = f"http://localhost:{port}/"
        with urllib.request.urlopen(url) as response:
            status_code = response.getcode()
            body = response.read().decode('utf-8')
            data = json.loads(body)
            
            assert status_code == 200, f"Expected status 200, got {status_code}"
            assert data["status"] == "success", "Expected status 'success' in JSON"
            assert "metrics" in data, "Expected 'metrics' key in response"
            
        health_url = f"http://localhost:{port}/health"
        with urllib.request.urlopen(health_url) as response:
            assert response.getcode() == 200
            
        print("SELF-TEST PASSED SUCCESSFULLY!")
        sys.exit(0)
    except Exception as e:
        print(f"SELF-TEST FAILED: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        self_test()
    else:
        print("Starting Micro-SaaS Local-first Dashboard Task Broker on port 8080...")
        print("Run with '--self-test' to execute automated verification.")
        run_server(8080)
