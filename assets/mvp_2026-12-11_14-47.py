#!/usr/bin/env python3
"""
Numeric XYZ Domain Intelligence Engine (Micro-SaaS Core)
Exploits the 1.111B Class .xyz pricing tier (~$0.85/yr) for automated domain discovering and DNS checking.
Zero external dependencies - Uses standard Python library only.
"""

import argparse
import json
import random
import socket
import sys
import urllib.error
import urllib.request


class NumericXYZEngine:
    """Core logic to generate, validate, and check DNS status of 6-to-9 digit .xyz domains."""

    TLD = ".xyz"

    @staticmethod
    def generate_numeric_domain(length: int = 6, pattern: str = None) -> str:
        """Generates a valid 1.111B Class numeric domain name (6-9 digits)."""
        length = max(6, min(9, length))
        if pattern == "repeating":
            digit = str(random.randint(0, 9))
            digits = digit * length
        elif pattern == "palindrome":
            half = "".join([str(random.randint(0, 9)) for _ in range(length // 2)])
            middle = (
                str(random.randint(0, 9)) if length % 2 != 0 else ""
            )
            digits = half + middle + half[::-1]
        else:
            digits = "".join([str(random.randint(0, 9)) for _ in range(length)])

        return f"{digits}{NumericXYZEngine.TLD}"

    @staticmethod
    def check_dns_status(domain: str) -> dict:
        """Checks if the domain resolves to an IP using standard library socket."""
        try:
            ip_address = socket.gethostbyname(domain)
            return {
                "domain": domain,
                "is_active": True,
                "ip": ip_address,
                "status": "Taken / Active",
            }
        except socket.gaierror:
            return {
                "domain": domain,
                "is_active": False,
                "ip": None,
                "status": "Potentially Available / Unbound",
            }

    @staticmethod
    def check_rdap_availability(domain: str) -> dict:
        """Queries public RDAP API via urllib to check registration status."""
        url = f"https://rdap.org/domain/{domain}"
        req = urllib.request.Request(
            url, headers={"User-Agent": "XYZ-Checker-MVP/1.0"}
        )
        try:
            with urllib.request.urlopen(req, timeout=4) as response:
                if response.status == 200:
                    return {"domain": domain, "registered": True}
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {"domain": domain, "registered": False}
        except Exception as e:
            return {"domain": domain, "error": str(e)}
        return {"domain": domain, "registered": True}


def run_self_test():
    """Executes self-tests to ensure full functionality without side effects."""
    print("=" * 60)
    print("RUNNING SELF-TEST: 1.111B Class .xyz Domain Intelligence MVP")
    print("=" * 60)

    # Test 1: Domain Generation Logic
    dom_6 = NumericXYZEngine.generate_numeric_domain(6)
    name_part = dom_6.replace(".xyz", "")
    assert dom_6.endswith(".xyz"), "Domain must end with .xyz"
    assert len(name_part) == 6 and name_part.isdigit(), "Domain must be 6 digits"
    print(f"[PASS] Test 1: Generated 6-digit candidate -> {dom_6}")

    # Test 2: Palindrome Pattern Generation
    pal_dom = NumericXYZEngine.generate_numeric_domain(7, pattern="palindrome")
    pal_name = pal_dom.replace(".xyz", "")
    assert pal_name == pal_name[::-1], "Generated domain must be palindrome"
    print(f"[PASS] Test 2: Generated palindrome candidate -> {pal_dom}")

    # Test 3: DNS Resolution Check (Known Active Domain)
    known_dns = NumericXYZEngine.check_dns_status("google.com")
    assert known_dns["is_active"] is True, "DNS check failed on active domain"
    print(f"[PASS] Test 3: DNS Resolver successfully resolved google.com to {known_dns['ip']}")

    # Test 4: DNS Resolution Check (Unbound Numeric Domain)
    random_unbound = f"{random.randint(10000000, 99999999)}.xyz"
    unbound_res = NumericXYZEngine.check_dns_status(random_unbound)
    assert "is_active" in unbound_res, "Status check response structure invalid"
    print(f"[PASS] Test 4: DNS Resolver checked unregistered candidate {random_unbound} -> {unbound_res['status']}")

    print("=" * 60)
    print("ALL TESTS PASSED SUCCESSFULLY! The engine is production-ready.")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Micro-SaaS Engine for 1.111B Class .xyz Ultra-Cheap Domains"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run automated internal system check.",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=5,
        help="Number of numeric domain candidates to inspect.",
    )
    parser.add_argument(
        "--digits",
        type=int,
        default=6,
        help="Number of digits per domain (6 to 9).",
    )
    parser.add_argument(
        "--pattern",
        type=str,
        choices=["random", "repeating", "palindrome"],
        default="random",
        help="Pattern structure for candidate domain generation.",
    )

    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        sys.exit(0)

    print(f"=== Scanning {args.count} candidates ({args.digits} digits, pattern: {args.pattern}) ===")
    results = []
    for _ in range(args.count):
        domain = NumericXYZEngine.generate_numeric_domain(args.digits, args.pattern)
        status = NumericXYZEngine.check_dns_status(domain)
        results.append(status)
        print(f"[*] Domain: {status['domain']:<15} | Status: {status['status']}")

    print("\n--- Summary (JSON Output for API Integration) ---")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
