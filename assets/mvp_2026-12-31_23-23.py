#!/usr/bin/env python3
"""
AI Leak Sentinel - Local Source Code Sanitizer & Pre-AI Privacy Guard.
Zero-dependency CLI tool to audit code directories for secrets, credentials,
and sensitive intellectual property before ingestion by local AI desktop agents.
"""

import sys
import os
import re
import json
import argparse
from typing import Dict, List, Any

# Regular expressions for detecting sensitive tokens, secrets, and credentials
DETECTION_RULES = {
    "OpenAI API Key": r"sk-[a-zA-Z0-9]{32,64}",
    "AWS Access Key": r"(?:A3T[A-Z0-9]|AKIA|AGPA|AIDA|AROA|AIPA|ANPA|ANVA|ASIA)[A-Z0-9]{16}",
    "AWS Secret Key": r"(?i)aws_secret_access_key\s*=\s*['\"][A-Za-z0-9/+=]{40}['\"]",
    "Generic Private Key": r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----",
    "GitHub Personal Access Token": r"gh[pous]_[A-Za-z0-9_]{36,255}",
    "Database Connection String": r"(?i)(?:postgres|mysql|mongodb|redis):\/\/[a-zA-Z0-9_]+:[^@\s]+@[a-zA-Z0-9.-]+",
    "JWT / Bearer Token": r"Bearer\s+ey[A-Za-z0-9_-]{10,}\.[A-Za-z0-9._-]{10,}",
    "Hardcoded Password Assignment": r"(?i)(?:password|passwd|secret)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
}

IGNORED_DIRECTORIES = {".git", ".svn", "__pycache__", "node_modules", ".venv", "venv", ".idea", ".vscode"}
SCANNABLE_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".env", ".json", ".yaml", ".yml",
    ".sql", ".sh", ".bash", ".go", ".rs", ".java", ".cpp", ".c", ".h", ".conf", ".ini"
}

class CodeSecurityAuditor:
    def __init__(self, target_dir: str):
        self.target_dir = os.path.abspath(target_dir)
        self.rules = {name: re.compile(pattern) for name, pattern in DETECTION_RULES.items()}

    def scan_content(self, content: str, file_path: str) -> List[Dict[str, Any]]:
        findings = []
        lines = content.splitlines()
        for line_idx, line in enumerate(lines, start=1):
            for rule_name, pattern in self.rules.items():
                if pattern.search(line):
                    findings.append({
                        "file": file_path,
                        "line": line_idx,
                        "type": rule_name,
                        "snippet": line.strip()[:100]  # truncate snippet
                    })
        return findings

    def run_scan(self) -> Dict[str, Any]:
        report = {
            "target_directory": self.target_dir,
            "total_scanned_files": 0,
            "vulnerabilities_detected": 0,
            "risk_level": "SECURE",
            "findings": []
        }

        if not os.path.exists(self.target_dir):
            return report

        for root, dirs, files in os.walk(self.target_dir):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRECTORIES]
            for file_name in files:
                ext = os.path.splitext(file_name)[1].lower()
                if ext in SCANNABLE_EXTENSIONS or file_name.startswith(".env"):
                    file_path = os.path.join(root, file_name)
                    report["total_scanned_files"] += 1
                    try:
                        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                            content = f.read()
                            findings = self.scan_content(content, os.path.relpath(file_path, self.target_dir))
                            report["findings"].extend(findings)
                    except Exception:
                        continue

        total_issues = len(report["findings"])
        report["vulnerabilities_detected"] = total_issues
        if total_issues > 5:
            report["risk_level"] = "CRITICAL"
        elif total_issues > 0:
            report["risk_level"] = "HIGH"

        return report

def run_self_test() -> bool:
    """Performs in-memory test suite without altering system files."""
    print("=" * 60)
    print("[AI-SENTINEL] Running Real Self-Test...")
    print("=" * 60)

    mock_samples = {
        "safe_script.py": "def add(a, b):\n    return a + b\nprint('Clean code')",
        "config.env": "APP_ENV=production\nOPENAI_API_KEY=sk-abcdef1234567890abcdef1234567890ab\nPORT=8080",
        "db_connect.js": "const uri = 'postgres://admin:SuperSecretPass123!@db.internal:5432/main';\nconnect(uri);",
        "auth.py": "API_SECRET = 'aws_secret_access_key = \"wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY\"'"
    }

    auditor = CodeSecurityAuditor(".")
    all_passed = True
    test_cases_run = 0

    # Test 1: Verify clean file has 0 findings
    findings_safe = auditor.scan_content(mock_samples["safe_script.py"], "safe_script.py")
    test_cases_run += 1
    if len(findings_safe) == 0:
        print("[PASS] Clean Code Test: Zero false positives.")
    else:
        print(f"[FAIL] Clean Code Test: Found {len(findings_safe)} false positives.")
        all_passed = False

    # Test 2: Verify OpenAI Key detection
    findings_env = auditor.scan_content(mock_samples["config.env"], "config.env")
    test_cases_run += 1
    detected_types = [f["type"] for f in findings_env]
    if "OpenAI API Key" in detected_types:
        print("[PASS] Secret Detection Test: OpenAI API Key detected accurately.")
    else:
        print("[FAIL] Secret Detection Test: OpenAI API Key was missed.")
        all_passed = False

    # Test 3: Verify Database String detection
    findings_db = auditor.scan_content(mock_samples["db_connect.js"], "db_connect.js")
    test_cases_run += 1
    detected_db = [f["type"] for f in findings_db]
    if "Database Connection String" in detected_db:
        print("[PASS] Secret Detection Test: Database URI detected accurately.")
    else:
        print("[FAIL] Secret Detection Test: Database URI was missed.")
        all_passed = False

    # Test 4: Verify AWS Secret Key detection
    findings_aws = auditor.scan_content(mock_samples["auth.py"], "auth.py")
    test_cases_run += 1
    detected_aws = [f["type"] for f in findings_aws]
    if "AWS Secret Key" in detected_aws:
        print("[PASS] Secret Detection Test: AWS Secret Key detected accurately.")
    else:
        print("[FAIL] Secret Detection Test: AWS Secret Key was missed.")
        all_passed = False

    print("-" * 60)
    if all_passed:
        print(f"Self-Test Result: SUCCESS ({test_cases_run}/{test_cases_run} checks passed). Engine is operational.")
        return True
    else:
        print(f"Self-Test Result: FAILED. Check regex patterns.")
        return False

def main():
    parser = argparse.ArgumentParser(
        description="Audit local directories for credentials to prevent AI desktop data leakage."
    )
    parser.add_argument("--path", type=str, default=".", help="Directory to scan (default: current directory)")
    parser.add_argument("--json", action="store_true", help="Output audit results in JSON format")
    parser.add_argument("--self-test", action="store_true", help="Run comprehensive in-memory self-test")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    auditor = CodeSecurityAuditor(args.path)
    report = auditor.run_scan()

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("\n" + "=" * 60)
        print(f" AI Leak Sentinel - Audit Report")
        print("=" * 60)
        print(f" Target Directory : {report['target_directory']}")
        print(f" Scanned Files    : {report['total_scanned_files']}")
        print(f" Leaks Detected   : {report['vulnerabilities_detected']}")
        print(f" Threat Level     : {report['risk_level']}")
        print("-" * 60)

        if report["findings"]:
            print("\nCRITICAL EXPOSURES FOUND (Quarantine before AI Ingestion):")
            for item in report["findings"]:
                print(f" [!] {item['file']}:{item['line']} -> [{item['type']}]")
                print(f"     Preview: {item['snippet']}")
            print("\nAction Required: Move secrets to system environment or add to .gitignore/.aiignore.")
        else:
            print("\n[OK] No sensitive credentials found. Project ready for secure development.")
        print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
