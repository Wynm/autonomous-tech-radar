#!/usr/bin/env python3
"""
LowB Price Aggregator & Comparator MVP
A lightweight, dependency-free core for aggregating and comparing AI/API relay prices.
Supports --self-test mode for instant verification.
"""

import sys
import json
import unittest
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Sample database of AI services and API relays
DATABASE = [
    {"id": 1, "name": "ChatGPT Plus / Team", "provider": "OpenAI", "type": "Subscription", "price_usd": 20.00, "reliability": 0.99},
    {"id": 2, "name": "Claude 3.5 Sonnet API Relay", "provider": "Anthropic Partner", "type": "API Relay", "price_usd": 15.00, "reliability": 0.98},
    {"id": 3, "name": "Gemini Advanced", "provider": "Google", "type": "Subscription", "price_usd": 19.99, "reliability": 0.97},
    {"id": 4, "name": "Cursor Pro", "provider": "Cursor", "type": "Subscription", "price_usd": 20.00, "reliability": 0.99},
    {"id": 5, "name": "DeepSeek V3 API Relay", "provider": "DeepSeek Partner", "type": "API Relay", "price_usd": 2.50, "reliability": 0.95},
]

class PriceComparatorCore:
    """Core logic for filtering and comparing low-cost AI tiers."""
    
    @staticmethod
    def get_all_offers():
        return DATABASE

    @staticmethod
    def find_best_value(max_price=25.0, service_type=None):
        results = [
            item for item in DATABASE 
            if item["price_usd"] <= max_price and (not service_type or item["type"].lower() == service_type.lower())
        ]
        # Sort by best value: reliability / price ratio (higher is better)
        results.sort(key=lambda x: x["reliability"] / x["price_usd"], reverse=True)
        return results

class SimpleAPIHandler(BaseHTTPRequestHandler):
    """HTTP Handler to serve the LowB aggregation data."""
    
    def do_GET(self):
        parsed_path = urlparse(self.path)
        query_params = parse_qs(parsed_path.query)
        
        if parsed_path.path == "/api/compare":
            max_p = float(query_params.get("max_price", [25.0])[0])
            stype = query_params.get("type", [None])[0]
            
            data = PriceComparatorCore.find_best_value(max_price=max_p, service_type=stype)
            
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "count": len(data), "data": data}, indent=2).encode("utf-8"))
        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Endpoint not found. Use /api/compare?max_price=20"}).encode("utf-8"))
            
    def log_message(self, format, *args):
        # Suppress server logs during normal test runs
        return

class TestPriceComparator(unittest.TestCase):
    """Self-test suite for the MVP."""
    
    def test_database_not_empty(self):
        offers = PriceComparatorCore.get_all_offers()
        self.assertGreater(len(offers), 0, "Database should contain offers.")

    def test_filtering_logic(self):
        cheaps = PriceComparatorCore.find_best_value(max_price=5.0)
        self.assertEqual(len(cheaps), 1)
        self.assertEqual(cheaps[0]["name"], "DeepSeek V3 API Relay")

    def test_type_filtering(self):
        relays = PriceComparatorCore.find_best_value(service_type="API Relay")
        for r in relays:
            self.assertEqual(r["type"], "API Relay")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        print("Running LowB Aggregator Self-Test...")
        # Run unit tests silently/cleanly
        suite = unittest.TestLoader().loadTestsFromTestCase(TestPriceComparator)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        if result.wasSuccessful():
            print("\n[SUCCESS] All self-tests passed successfully. MVP is Production-Ready!")
            sys.exit(0)
        else:
            print("\n[FAILURE] Self-tests failed.", file=sys.stderr)
            sys.exit(1)
    else:
        port = 8080
        server = HTTPServer(("0.0.0.0", port), SimpleAPIHandler)
        print(f"LowB Price Aggregator running on http://localhost:{port}/api/compare")
        print("Run with '--self-test' argument to execute automated tests.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")
            server.server_close()
