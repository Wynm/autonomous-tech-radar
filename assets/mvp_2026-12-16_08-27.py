#!/usr/bin/env python3
"""
TechDebt Margin-Call Exposure Auditor (Micro-SaaS Engine)
A zero-dependency security & technical debt scanner that detects vulnerabilities
and architectural decay exploited by autonomous AI attack tools.
"""

import os
import sys
import re
import json
import argparse
import tempfile
from typing import Dict, List, Any


class TechDebtAuditor:
    # Security & Debt heuristic patterns commonly targeted by automated attack agents
    PATTERNS = {
        "hardcoded_secret": {
            "regex": re.compile(
                r'(?i)(api[_-]?key|secret[_-]?key|aws[_-]?secret|password|private[_-]?key)\s*[:=]\s*["\']([a-zA-Z0-9_\-\.]{12,})["\']'
            ),
            "severity": "CRITICAL",
            "weight": 25,
            "description": "Hardcoded credential or token detected."
        },
        "insecure_execution": {
            "regex": re.compile(
                r'(eval\s*\(|exec\s*\(|subprocess\.Popen\(.*shell\s*=\s*True|os\.system\()'
            ),
            "severity": "HIGH",
            "weight": 15,
            "description": "Dynamic/arbitrary code execution vector found."
        },
        "disabled_security": {
            "regex": re.compile(
                r'(verify\s*=\s*False|CORS\s*=\s*["\']\*["\']|DEBUG\s*=\s*True|allow_origins\s*=\s*\[["\']\*["\']\])'
            ),
            "severity": "HIGH",
            "weight": 12,
            "description": "Disabled SSL verification, wild-card CORS, or active DEBUG mode in code."
        },
        "unpinned_dependencies": {
            "regex": re.compile(
                r'^[a-zA-Z0-9_\-]+(?:\s*)$', re.MULTILINE
            ),
            "severity": "MEDIUM",
            "weight": 5,
            "description": "Unpinned package dependency (supply-chain vulnerability)."
        },
        "abandoned_tech_debt": {
            "regex": re.compile(
                r'(?i)#\s*(todo|fixme|hack|xxx|workaround)\s*[:\-].*(secur|vuln|exploit|bypass|leak|auth)'
            ),
            "severity": "HIGH",
            "weight": 10,
            "description": "Unresolved security debt tagged in source comments."
        }
    }

    IGNORE_DIRS = {".git", ".svn", "node_modules", "venv", ".env", "__pycache__", "dist", "build"}
    SCAN_EXTENSIONS = {".py", ".js", ".ts", ".json", ".env", ".yaml", ".yml", ".txt", ".conf", ".ini", ".sh"}

    def __init__(self, target_path: str):
        self.target_path = os.path.abspath(target_path)
        self.results = {
            "scanned_files": 0,
            "findings_count": 0,
            "findings": [],
            "risk_score": 0.0,
            "risk_tier": "LOW",
            "remediation_summary": {}
        }

    def scan(self) -> Dict[str, Any]:
        if not os.path.exists(self.target_path):
            raise FileNotFoundError(f"Target path '{self.target_path}' does not exist.")

        raw_score = 0

        if os.path.isfile(self.target_path):
            self._scan_file(self.target_path)
        else:
            for root, dirs, files in os.walk(self.target_path):
                dirs[:] = [d for d in dirs if d not in self.IGNORE_DIRS]
                for file in files:
                    ext = os.path.splitext(file)[1].lower()
                    if ext in self.SCAN_EXTENSIONS or file in {"Dockerfile", "requirements.txt", ".env"}:
                        file_path = os.path.join(root, file)
                        self._scan_file(file_path)

        # Calculate final risk score (0-100 normalized index)
        total_weight = sum(item["weight"] for item in self.results["findings"])
        self.results["risk_score"] = min(100.0, float(total_weight))
        
        if self.results["risk_score"] >= 60:
            self.results["risk_tier"] = "MARGIN_CALL (URGENT)"
        elif self.results["risk_score"] >= 30:
            self.results["risk_tier"] = "HIGH"
        elif self.results["risk_score"] >= 10:
            self.results["risk_tier"] = "MODERATE"
        else:
            self.results["risk_tier"] = "HEALTHY"

        self.results["findings_count"] = len(self.results["findings"])
        self._summarize_remediations()
        return self.results

    def _scan_file(self, file_path: str):
        self.results["scanned_files"] += 1
        rel_path = os.path.relpath(file_path, self.target_path)

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except Exception:
            return

        is_req_file = os.path.basename(file_path) == "requirements.txt"

        for p_id, p_info in self.PATTERNS.items():
            if p_id == "unpinned_dependencies":
                if not is_req_file:
                    continue
                for line_no, line in enumerate(content.splitlines(), start=1):
                    line_clean = line.strip()
                    if line_clean and not line_clean.startswith("#") and "==" not in line_clean and ">=" not in line_clean:
                        self.results["findings"].append({
                            "type": p_id,
                            "severity": p_info["severity"],
                            "weight": p_info["weight"],
                            "file": rel_path,
                            "line": line_no,
                            "snippet": line_clean[:80],
                            "recommendation": "Pin dependency versions to prevent automated supply-chain exploits."
                        })
            else:
                for match in p_info["regex"].finditer(content):
                    # compute line number
                    line_no = content[:match.start()].count("\n") + 1
                    snippet = match.group(0).strip()
                    if len(snippet) > 80:
                        snippet = snippet[:77] + "..."
                    
                    self.results["findings"].append({
                        "type": p_id,
                        "severity": p_info["severity"],
                        "weight": p_info["weight"],
                        "file": rel_path,
                        "line": line_no,
                        "snippet": snippet,
                        "recommendation": p_info["description"]
                    })

    def _summarize_remediations(self):
        summary = {}
        for f in self.results["findings"]:
            sev = f["severity"]
            summary[sev] = summary.get(sev, 0) + 1
        self.results["remediation_summary"] = summary


def run_self_test() -> bool:
    """Runs a complete, non-destructive self-test with simulated debt fixtures."""
    print("=== STARTING SELF-TEST ===")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create test mock legacy repository
        app_code = """
import os
import subprocess

DEBUG = True
api_key = "AIzaSyD-TEST_KEY_EXPOSURE_12345678"

def execute_task(command):
    # FIXME: security flaw allows remote shell injection!
    eval(command)
    subprocess.Popen(command, shell=True)
"""
        reqs = "flask\nrequests\nurllib3==2.0.0\n"
        
        app_file = os.path.join(temp_dir, "legacy_app.py")
        req_file = os.path.join(temp_dir, "requirements.txt")
        
        with open(app_file, "w", encoding="utf-8") as f:
            f.write(app_code)
        with open(req_file, "w", encoding="utf-8") as f:
            f.write(reqs)

        auditor = TechDebtAuditor(temp_dir)
        report = auditor.scan()

        # Validations
        assert report["scanned_files"] == 2, f"Expected 2 scanned files, got {report['scanned_files']}"
        assert report["findings_count"] >= 5, f"Expected >= 5 findings, got {report['findings_count']}"
        assert report["risk_tier"] == "MARGIN_CALL (URGENT)", f"Expected MARGIN_CALL tier, got {report['risk_tier']}"
        assert report["risk_score"] >= 60.0, f"Expected high risk score, got {report['risk_score']}"
        
        # Verify specific detections
        detected_types = {item["type"] for item in report["findings"]}
        expected_types = {"hardcoded_secret", "insecure_execution", "disabled_security", "unpinned_dependencies", "abandoned_tech_debt"}
        assert expected_types.issubset(detected_types), f"Missing detection types: {expected_types - detected_types}"

    print("[SUCCESS] All self-test assertions passed flawlessly.")
    print("Summary:")
    print(f" - Scanned Test Artifacts: {report['scanned_files']} files")
    print(f" - Detected Vectors: {report['findings_count']}")
    print(f" - Calculated Risk Score: {report['risk_score']} / 100")
    print(f" - Posture Status: {report['risk_tier']}")
    print("=== SELF-TEST PASSED ===")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="TechDebt Margin-Call Exposure Auditor: Detect tech-debt vulnerabilities targetable by AI attackers."
    )
    parser.add_argument("--path", type=str, default=".", help="Target directory or file to audit (default: current directory)")
    parser.add_argument("--json", action="store_true", help="Output audit report in raw JSON format")
    parser.add_argument("--self-test", action="store_true", help="Execute built-in self-test verification")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    try:
        auditor = TechDebtAuditor(args.path)
        report = auditor.scan()

        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print("=" * 65)
            print(" TECH DEBT & AI ATTACK EXPOSURE AUDIT REPORT")
            print("=" * 65)
            print(f" Target Path       : {report['scanned_files']} files scanned in '{args.path}'")
            print(f" Total Debt Items  : {report['findings_count']}")
            print(f" Risk Score (0-100): {report['risk_score']}")
            print(f" Posture Tier      : {report['risk_tier']}")
            print("-" * 65)
            print(" Breakdown by Severity:")
            for sev, count in report["remediation_summary"].items():
                print(f"   [{sev}] {count} issues")
            print("-" * 65)
            print(" Key Findings & Immediate Remediation Priorities:")
            for idx, item in enumerate(report["findings"][:10], start=1):
                print(f"{idx}. [{item['severity']}] {item['file']}:{item['line']}")
                print(f"   Code   : {item['snippet']}")
                print(f"   Action : {item['recommendation']}")
            if len(report["findings"]) > 10:
                print(f"... and {len(report['findings']) - 10} additional findings (run with --json to see all).")
            print("=" * 65)

    except Exception as e:
        sys.stderr.write(f"Error during scan: {str(e)}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
