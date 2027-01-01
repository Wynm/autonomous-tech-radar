import sys
import json
import time
import argparse
import threading
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler

class MultiTenantRouterHandler(BaseHTTPRequestHandler):
    """
    HTTP Handler utilizing automatic *.localhost subdomain resolution
    to route requests based on tenant subdomains dynamically.
    """
    tenants_db = {
        "acme": {"name": "Acme Corp", "plan": "Enterprise", "status": "Active"},
        "startup": {"name": "Tech Startup", "plan": "Pro", "status": "Active"},
        "demo": {"name": "Demo Account", "plan": "Free", "status": "Trial"},
    }

    def log_message(self, format, *args):
        # Suppress standard http server stdout logs for clean CLI output
        pass

    def do_GET(self):
        host_header = self.headers.get("Host", "localhost")
        hostname = host_header.split(":")[0]
        host_parts = hostname.split(".")

        subdomain = None
        if len(host_parts) > 1 and host_parts[-1].lower() == "localhost":
            subdomain = host_parts[0].lower()
        elif hostname.lower() == "localhost":
            subdomain = "root"

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()

        if subdomain in self.tenants_db:
            tenant_info = self.tenants_db[subdomain]
            response = {
                "success": True,
                "tenant_id": subdomain,
                "data": tenant_info,
                "requested_path": self.path
            }
        elif subdomain == "root":
            response = {
                "success": True,
                "message": "Multi-Tenant Local SaaS Router Gateway",
                "available_tenants": list(self.tenants_db.keys())
            }
        else:
            response = {
                "success": False,
                "error": f"Tenant '{subdomain}' not recognized.",
                "code": 404
            }

        self.wfile.write(json.dumps(response, indent=2).encode("utf-8"))


def run_server(port=8080):
    server = HTTPServer(('127.0.0.1', port), MultiTenantRouterHandler)
    print(f"[+] Multi-Tenant SaaS Router running at http://localhost:{port}")
    print(f"[+] Try visiting http://acme.localhost:{port} or http://startup.localhost:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[-] Server stopped.")


def run_self_test():
    print("[*] Starting Self-Test: Testing automatic localhost subdomains routing...")
    test_port = 8889
    server = HTTPServer(('127.0.0.1', test_port), MultiTenantRouterHandler)
    
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    time.sleep(0.5)

    try:
        # Test 1: Root localhost request
        req1 = urllib.request.Request(f"http://127.0.0.1:{test_port}/")
        req1.add_header("Host", "localhost")
        with urllib.request.urlopen(req1) as res:
            data1 = json.loads(res.read().decode())
            assert data1.get("success") is True
            assert "available_tenants" in data1
            print("  [✓] Root domain routing (localhost) passed.")

        # Test 2: Subdomain acme.localhost request
        req2 = urllib.request.Request(f"http://127.0.0.1:{test_port}/dashboard")
        req2.add_header("Host", "acme.localhost")
        with urllib.request.urlopen(req2) as res:
            data2 = json.loads(res.read().decode())
            assert data2.get("success") is True
            assert data2.get("tenant_id") == "acme"
            assert data2["data"]["plan"] == "Enterprise"
            print("  [✓] Tenant subdomain routing (acme.localhost) passed.")

        # Test 3: Unknown Subdomain request
        req3 = urllib.request.Request(f"http://127.0.0.1:{test_port}/")
        req3.add_header("Host", "unknown.localhost")
        with urllib.request.urlopen(req3) as res:
            data3 = json.loads(res.read().decode())
            assert data3.get("success") is False
            print("  [✓] Unknown tenant handling passed.")

        print("[SUCCESS] All self-tests passed successfully!")
        return True

    except Exception as e:
        print(f"[FAILURE] Self-test failed: {str(e)}")
        sys.exit(1)
    finally:
        server.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Localhost Automatic Subdomain Multi-Tenant Router MVP")
    parser.add_argument("--self-test", action="store_true", help="Run automated internal validation test")
    parser.add_argument("--port", type=int, default=8080, help="Port to run the server on")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
    else:
        run_server(args.port)
