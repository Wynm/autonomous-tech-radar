#!/usr/bin/env python3
"""
Failover & High-Availability Drill Monitor (Micro-SaaS Core)
Standard Library Only - No external pip dependencies required.
"""

import argparse
import json
import sys
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class FailoverEngine:
    """Automated Failover Auditor and Health Drill Engine."""

    def __init__(self, primary_url: str, backup_url: str, timeout: float = 3.0):
        self.primary_url = primary_url
        self.backup_url = backup_url
        self.timeout = timeout

    def check_endpoint(self, url: str) -> dict:
        """Checks the health of a single endpoint."""
        start_time = time.time()
        try:
            req = Request(url, headers={'User-Agent': 'FailoverDrillEngine/1.0'})
            with urlopen(req, timeout=self.timeout) as response:
                latency = round((time.time() - start_time) * 1000, 2)
                return {
                    "status": "UP",
                    "code": response.status,
                    "latency_ms": latency
                }
        except (URLError, HTTPError) as e:
            latency = round((time.time() - start_time) * 1000, 2)
            code = getattr(e, 'code', 500)
            return {
                "status": "DOWN",
                "code": code,
                "latency_ms": latency,
                "error": str(e)
            }
        except Exception as e:
            return {
                "status": "DOWN",
                "code": 500,
                "latency_ms": 0.0,
                "error": str(e)
            }

    def run_drill(self) -> dict:
        """Executes a failover drill to verify active endpoint and recovery readiness."""
        primary_res = self.check_endpoint(self.primary_url)
        
        if primary_res["status"] == "UP":
            active_target = "PRIMARY"
            current_status = primary_res
            failover_triggered = False
        else:
            # Primary failed, trigger failover evaluation
            failover_start = time.time()
            backup_res = self.check_endpoint(self.backup_url)
            failover_time_ms = round((time.time() - failover_start) * 1000, 2)
            
            if backup_res["status"] == "UP":
                active_target = "BACKUP"
                current_status = backup_res
                failover_triggered = True
            else:
                active_target = "NONE (TOTAL FAILURE)"
                current_status = backup_res
                failover_triggered = True

            current_status["failover_switch_time_ms"] = failover_time_ms

        report = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime()),
            "active_target": active_target,
            "failover_triggered": failover_triggered,
            "primary": primary_res,
            "system_health": "OPTIMAL" if active_target != "NONE (TOTAL FAILURE)" else "CRITICAL"
        }
        return report


# --- Mock HTTP Server for Self-Test ---
class MockFailoverHandler(BaseHTTPRequestHandler):
    primary_online = False  # Simulate Primary being down to test failover logic

    def do_GET(self):
        if self.path == "/primary":
            if MockFailoverHandler.primary_online:
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"status": "ok", "service": "primary"}')
            else:
                self.send_response(503)
                self.end_headers()
                self.wfile.write(b'{"status": "error", "message": "Primary Service Down"}')
        elif self.path == "/backup":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"status": "ok", "service": "backup"}')
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass  # Suppress HTTP server output logs during self-test


def run_self_test():
    """Performs an isolated self-test using an in-memory local mock server."""
    print("=== STARTING FAILOVER ENGINE SELF-TEST ===")
    port = 8899
    server = HTTPServer(('127.0.0.1', port), MockFailoverHandler)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()

    try:
        primary_url = f"http://127.0.0.1:{port}/primary"
        backup_url = f"http://127.0.0.1:{port}/backup"
        engine = FailoverEngine(primary_url, backup_url, timeout=1.0)

        # Test 1: Primary Down -> Expect Failover to Backup
        MockFailoverHandler.primary_online = False
        report_failover = engine.run_drill()
        assert report_failover["active_target"] == "BACKUP", "Failed: Target should be BACKUP"
        assert report_failover["failover_triggered"] is True, "Failed: Failover should be triggered"
        print("[PASS] Test 1: Primary Failure -> Backup Auto-Switch Verified.")

        # Test 2: Primary Healthy -> Expect Active PRIMARY
        MockFailoverHandler.primary_online = True
        report_normal = engine.run_drill()
        assert report_normal["active_target"] == "PRIMARY", "Failed: Target should be PRIMARY"
        assert report_normal["failover_triggered"] is False, "Failed: Failover should not be triggered"
        print("[PASS] Test 2: Primary Healthy -> Normal Operation Verified.")

        print("\n--- TEST DRILL SAMPLE REPORT ---")
        print(json.dumps(report_failover, indent=2))
        print("==========================================")
        print("[SUCCESS] ALL SELF-TESTS PASSED PERFECTLY!")
        sys.exit(0)
    except Exception as e:
        print(f"[FAIL] Self-test failed with error: {e}")
        sys.exit(1)
    finally:
        server.shutdown()


def main():
    parser = argparse.ArgumentParser(description="Failover & High-Availability Drill Engine")
    parser.add_argument("--self-test", action="store_true", help="Run self-test suite and exit")
    parser.add_argument("--primary", type=str, help="Primary endpoint URL")
    parser.add_argument("--backup", type=str, help="Backup/Failover endpoint URL")

    args = parser.parse_args()

    if args.self_test:
        run_self_test()

    if not args.primary or not args.backup:
        print("Error: Both --primary and --backup URLs are required when not running --self-test.")
        print("Example Usage: python script.py --primary http://api.main.com/health --backup http://api.backup.com/health")
        print("Run with '--self-test' to execute automatic verification.")
        sys.exit(1)

    engine = FailoverEngine(args.primary, args.backup)
    result = engine.run_drill()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
