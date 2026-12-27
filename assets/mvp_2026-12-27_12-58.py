import argparse
import json
import os
import platform
import sys
import time


class AppleSiliconLinuxAuditor:
    """أداة تدقيق وتطوير جاهزية عتاد Apple Silicon للعمل كسيرفرات Linux وحساب الجدوى الاقتصادية"""

    def __init__(self):
        self.system_info = {
            "os": platform.system(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "python_version": sys.version.split()[0],
        }

    def assess_compatibility(self):
        arch = self.system_info["architecture"].lower()
        system = self.system_info["os"].lower()

        is_arm = "arm" in arch or "aarch64" in arch
        is_linux = "linux" in system

        if is_arm and is_linux:
            readiness_score = 95
            tier = "Optimal (Native ARM Linux / Asahi Ready)"
        elif "darwin" in system:
            readiness_score = 85
            tier = "Ready for Asahi Linux Migration"
        else:
            readiness_score = 40
            tier = "Non-ARM Hardware (Baseline Comparison Only)"

        return {
            "readiness_score": readiness_score,
            "hardware_tier": tier,
            "recommended_use": (
                "High-Efficiency CI/CD Node / Micro-SaaS Host"
                if readiness_score >= 80
                else "General Dev Environment"
            ),
        }

    def calculate_roi_savings(self, num_nodes=5, avg_cloud_cost_monthly=150.0):
        """حساب التوفير المالي عند الانتقال من السحاب (AWS Graviton) إلى Mac Mini Linux Fleets"""
        annual_cloud_cost = num_nodes * avg_cloud_cost_monthly * 12
        power_cost_per_node_monthly = 2.50  # متوسط استهلاك الطاقة لمعالج Apple Silicon
        hardware_cost_one_time = num_nodes * 600.0  # تكلفة Mac Mini مستعمل

        annual_local_power = num_nodes * power_cost_per_node_monthly * 12
        savings_year_1 = annual_cloud_cost - (
            hardware_cost_one_time + annual_local_power
        )
        savings_subsequent_years = annual_cloud_cost - annual_local_power

        roi_months = round(
            (
                hardware_cost_one_time
                / (
                    (annual_cloud_cost / 12)
                    - (num_nodes * power_cost_per_node_monthly)
                )
            ),
            1,
        )

        return {
            "nodes_analyzed": num_nodes,
            "annual_cloud_expense_usd": annual_cloud_cost,
            "year_1_net_savings_usd": round(savings_year_1, 2),
            "recurring_annual_savings_usd": round(savings_subsequent_years, 2),
            "payback_period_months": roi_months,
        }

    def run_benchmark(self):
        """اختبار أداء ضغط قياسي مصغر لتقييم كفاءة المعالجة"""
        start_time = time.time()
        accumulator = 0
        for i in range(1_000_000):
            accumulator += i * i
        elapsed = time.time() - start_time
        return {
            "ops_per_second": round(1_000_000 / elapsed, 2),
            "execution_time_sec": round(elapsed, 4),
        }

    def generate_report(self):
        return {
            "system": self.system_info,
            "compatibility": self.assess_compatibility(),
            "performance": self.run_benchmark(),
            "financial_roi": self.calculate_roi_savings(),
        }


def main():
    parser = argparse.ArgumentParser(
        description="Apple Silicon Linux Migration & ROI Auditor"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run non-destructive internal tests",
    )
    parser.add_argument(
        "--nodes",
        type=int,
        default=5,
        help="Number of Mac Mini nodes to project ROI for",
    )
    args = parser.parse_args()

    auditor = AppleSiliconLinuxAuditor()

    if args.self_test:
        print("=== SELF-TEST MODE ===")
        test_report = auditor.generate_report()

        # التحقق من سلامة البيانات والمخرجات
        assert (
            "system" in test_report
        ), "Test Failed: System data missing"
        assert (
            "compatibility" in test_report
        ), "Test Failed: Compatibility score missing"
        assert (
            test_report["performance"]["ops_per_second"] > 0
        ), "Test Failed: Benchmark failed"
        assert (
            test_report["financial_roi"]["payback_period_months"] > 0
        ), "Test Failed: ROI calculation invalid"

        print("Self-Test Status: PASSED")
        print(
            json.dumps(
                {
                    "status": "SUCCESS",
                    "checks_passed": 4,
                    "sample_readiness_score": test_report["compatibility"][
                        "readiness_score"
                    ],
                },
                indent=2,
            )
        )
        sys.exit(0)

    # تشغيل العرض التقديمي الافتراضي الأسلوبي
    report = auditor.generate_report()
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
