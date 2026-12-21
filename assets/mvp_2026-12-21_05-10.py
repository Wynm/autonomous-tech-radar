#!/usr/bin/env python3
"""
Micro-SaaS Core MVP: Lightweight Data Serialization & Integrity Validator
Inspired by C23 Attributes & Cryptographic Verification concepts.
Runs with Python Standard Library ONLY (No pip required).
"""

import sys
import json
import hashlib
import time
from typing import Dict, Any, List

class DataNode:
    """Represents a validated data node with cryptographic-like hashing."""
    def __init__(self, payload: Dict[str, Any]):
        self.payload = payload
        self.timestamp = time.time()
        self.checksum = self._generate_checksum()

    def _generate_checksum(self) -> str:
        serialized = json.dumps(self.payload, sort_keys=True)
        return hashlib.sha256(f"{self.timestamp}:{serialized}".encode()).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "payload": self.payload,
            "checksum": self.checksum
        }

class MicroSaaSProcessor:
    """Core processor for handling data streams and generating business insights."""
    def __init__(self):
        self.records: List[DataNode] = []

    def ingest(self, raw_data: Dict[str, Any]) -> DataNode:
        node = DataNode(raw_data)
        self.records.append(node)
        return node

    def generate_report(self) -> Dict[str, Any]:
        valid_count = len(self.records)
        signatures = [r.checksum for r in self.records]
        master_hash = hashlib.sha256("".join(signatures).encode()).hexdigest() if signatures else "N/A"
        
        return {
            "total_records": valid_count,
            "master_integrity_hash": master_hash,
            "status": "Operational",
            "engine": "Standard-Library-Only Protobuf Alternative"
        }

def run_self_test() -> bool:
    """Executes a strict self-test to verify core functionality."""
    print("[*] Running Micro-SaaS Core Self-Test...")
    try:
        processor = MicroSaaSProcessor()
        
        # Test Ingestion
        node1 = processor.ingest({"client": "AlphaCorp", "metric": 95.5})
        node2 = processor.ingest({"client": "BetaLLC", "metric": 88.2})
        
        assert len(processor.records) == 2, "Ingestion failed: Record count mismatch."
        assert node1.checksum != node2.checksum, "Integrity failure: Checksums must be unique."
        
        # Test Report Generation
        report = processor.generate_report()
        assert report["total_records"] == 2, "Report failure: Total records mismatch."
        assert report["master_integrity_hash"] != "N/A", "Report failure: Master hash missing."
        
        print("[+] SELF-TEST PASSED SUCCESSFULLY!")
        print(f"[+] Diagnostic Report: {json.dumps(report, indent=2)}")
        return True
    except Exception as e:
        print(f"[-] SELF-TEST FAILED: {str(e)}", file=sys.stderr)
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("Usage: python script.py --self-test")
        sys.exit(1)
