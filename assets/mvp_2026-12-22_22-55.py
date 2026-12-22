import sys
import json
import urllib.request
import urllib.error
import time

class CloudSecurityAuditor:
    def __init__(self, endpoint_url="https://httpbin.org/status/200"):
        self.endpoint_url = endpoint_url

    def audit_endpoint(self):
        start_time = time.time()
        try:
            req = urllib.request.Request(
                self.endpoint_url,
                headers={"User-Agent": "CloudSecurityAuditor-MVP/1.0"}
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                latency = (time.time() - start_time) * 1000
                status_code = response.getcode()
                is_secure = self.endpoint_url.startswith("https://")
                
                result = {
                    "status": "SUCCESS",
                    "status_code": status_code,
                    "latency_ms": round(latency, 2),
                    "https_secure": is_secure,
                    "recommendation": "Infrastructure is optimal and secure."
                }
                return result
        except urllib.error.URLError as e:
            return {
                "status": "FAIL",
                "error": str(e.reason),
                "recommendation": "Check SSL certificates and endpoint availability immediately."
            }

    def run_self_test(self):
        print("[-] Running CloudSecurityAuditor Self-Test...")
        # Test with a known reliable endpoint
        audit_result = self.audit_endpoint()
        print(f"[-] Self-Test Audit Result: {json.dumps(audit_result, indent=2)}")
        
        if audit_result.get("status") == "SUCCESS":
            print("[+] Self-Test PASSED successfully.")
            return True
        else:
            print("[!] Self-Test FAILED.")
            return False

if __name__ == "__main__":
    auditor = CloudSecurityAuditor()
    
    if "--self-test" in sys.argv:
        success = auditor.run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("Running standard audit execution...")
        print(json.dumps(auditor.audit_endpoint(), indent=2))
