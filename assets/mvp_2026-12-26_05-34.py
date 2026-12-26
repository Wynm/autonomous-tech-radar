#!/usr/bin/env python3
import sys
import json
import argparse
from datetime import datetime

class OpenHardwareBOMEngine:
    """محرك أساسي لتوليد قوائم المواد (BOM) للعتاد مفتوح المصدر وتحليل التكاليف."""
    
    COMPONENT_DATABASE = {
        "ESP32": {"category": "Microcontroller", "price_usd": 3.50, "supplier": "Taobao/Amazon"},
        "Raspberry Pi 4": {"category": "SBC", "price_usd": 45.00, "supplier": "Authorized Distributor"},
        "DHT22": {"category": "Sensor", "price_usd": 2.80, "supplier": "AliExpress"},
        "OLED 0.96": {"category": "Display", "price_usd": 2.20, "supplier": "Taobao"},
        "Relay 5V": {"category": "Actuator", "price_usd": 1.50, "supplier": "Generic"}
    }

    def __init__(self, project_name: str):
        self.project_name = project_name
        self.items = []

    def add_component(self, name: str, quantity: int = 1):
        if name in self.COMPONENT_DATABASE:
            comp = self.COMPONENT_DATABASE[name].copy()
            comp["name"] = name
            comp["quantity"] = quantity
            comp["total_price"] = comp["price_usd"] * quantity
            self.items.append(comp)
        else:
            raise ValueError(f"Component '{name}' not found in hardware database.")

    def generate_bom_report(self) -> dict:
        total_cost = sum(item["total_price"] for item in self.items)
        report = {
            "project": self.project_name,
            "timestamp": datetime.utcnow().isoformat(),
            "total_items": len(self.items),
            "estimated_cost_usd": round(total_cost, 2),
            "components": self.items,
            "status": "Ready for 3D/STL Generation & Simulation"
        }
        return report

def run_self_test():
    print("[*] Starting OpenHardwareBOMEngine Self-Test...")
    try:
        engine = OpenHardwareBOMEngine(project_name="Smart Weather Station IoT")
        engine.add_component("ESP32", quantity=1)
        engine.add_component("DHT22", quantity=2)
        engine.add_component("OLED 0.96", quantity=1)
        
        report = engine.generate_bom_report()
        
        assert report["project"] == "Smart Weather Station IoT", "Project name mismatch"
        assert report["total_items"] == 3, "Item count mismatch"
        assert report["estimated_cost_usd"] == 11.30, f"Cost calculation error: {report['estimated_cost_usd']}"
        
        print("[+] Self-Test Passed Successfully!")
        print(json.dumps(report, indent=2))
        return 0
    except Exception as e:
        print(f"[-] Self-Test Failed: {e}", file=sys.stderr)
        return 1

def main():
    parser = argparse.ArgumentParser(description="Open Hardware BOM Automation Engine")
    parser.add_argument("--self-test", action="store_true", help="Run internal validation tests")
    args = parser.parse_args()

    if args.self_test:
        sys.exit(run_self_test())
    else:
        print("Use --self-test to run automated engine validation.")

if __name__ == "__main__":
    main()
