#!/usr me/env python3
"""
Thermal & Mechanical Engineering Calculation Engine (Micro-SaaS Core)
Uses standard Python library only.
"""

import sys
import json
import argparse


class ThermalEngineeringEngine:
    """
    Core solver for heat transfer and thermal management calculations,
    replacing complex isolated MATLAB scripts with clean Micro-SaaS logic.
    """

    @staticmethod
    def calculate_conduction(k: float, area: float, t_hot: float, t_cold: float, thickness: float) -> dict:
        """
        Calculates heat transfer rate using Fourier's Law of Thermal Conduction: Q = k * A * (Thot - Tcold) / d
        """
        if thickness <= 0:
            raise ValueError("Thickness must be greater than zero.")
        if k <= 0 or area <= 0:
            raise ValueError("Thermal conductivity and area must be positive numbers.")

        delta_t = t_hot - t_cold
        q_watts = (k * area * delta_t) / thickness
        thermal_resistance = thickness / (k * area)

        return {
            "heat_transfer_watts": round(q_watts, 4),
            "delta_t_celsius": round(delta_t, 4),
            "thermal_resistance_k_per_w": round(thermal_resistance, 6)
        }

    @staticmethod
    def calculate_heatsink_requirement(power_dissipation_w: float, t_junction_max: float,
                                         t_ambient: float, r_jc: float, r_cs: float) -> dict:
        """
        Calculates maximum required Heat Sink Thermal Resistance (R_sa) to prevent overheating.
        Formula: R_sa = ((T_junction_max - T_ambient) / Power) - R_jc - R_cs
        """
        if power_dissipation_w <= 0:
            raise ValueError("Power dissipation must be greater than zero.")

        total_allowed_resistance = (t_junction_max - t_ambient) / power_dissipation_w
        r_sa_required = total_allowed_resistance - (r_jc + r_cs)

        is_feasible_passive = r_sa_required > 0

        return {
            "power_dissipation_w": power_dissipation_w,
            "max_allowed_total_resistance_k_w": round(total_allowed_resistance, 4),
            "required_heatsink_resistance_k_w": round(r_sa_required, 4) if is_feasible_passive else 0.0,
            "is_passive_cooling_feasible": is_feasible_passive,
            "recommended_cooling": "Passive Heat Sink" if is_feasible_passive else "Active Cooling (Fan/Liquid Required)"
        }


def run_self_test():
    """
    Executes automated unit verification tests without modifying system state.
    """
    print("=== RUNNING SELF-TEST: Thermal Engineering Engine ===")
    test_passed = True

    # Test 1: Conduction Calculation (Aluminum Block)
    try:
        res = ThermalEngineeringEngine.calculate_conduction(
            k=205.0, area=0.01, t_hot=80.0, t_cold=25.0, thickness=0.005
        )
        assert abs(res["heat_transfer_watts"] - 22550.0) < 0.1, "Conduction W math error"
        print("[PASS] Test 1: Thermal Conduction Physics Solver (Fourier Law)")
    except Exception as e:
        print(f"[FAIL] Test 1: Thermal Conduction Solver - {e}")
        test_passed = False

    # Test 2: Heatsink Sizing (Feasible Passive Cooling)
    try:
        res = ThermalEngineeringEngine.calculate_heatsink_requirement(
            power_dissipation_w=50.0, t_junction_max=100.0, t_ambient=30.0, r_jc=0.5, r_cs=0.1
        )
        assert res["is_passive_cooling_feasible"] is True, "Feasibility check error"
        assert abs(res["required_heatsink_resistance_k_w"] - 0.8) < 0.01, "Thermal resistance calculation error"
        print("[PASS] Test 2: Heatsink Resistance & Feasibility Analysis")
    except Exception as e:
        print(f"[FAIL] Test 2: Heatsink Sizing - {e}")
        test_passed = False

    # Test 3: Thermal Overload / Active Cooling Trigger
    try:
        res = ThermalEngineeringEngine.calculate_heatsink_requirement(
            power_dissipation_w=200.0, t_junction_max=80.0, t_ambient=40.0, r_jc=0.3, r_cs=0.1
        )
        assert res["is_passive_cooling_feasible"] is False, "Thermal overload failure detection error"
        print("[PASS] Test 3: Active Cooling System Trigger Warning")
    except Exception as e:
        print(f"[FAIL] Test 3: Thermal Overload Trigger - {e}")
        test_passed = False

    if test_passed:
        print("\n>>> RESULT: ALL SELF-TESTS PASSED SUCCESSFULLY (100% OK) <<<")
        sys.exit(0)
    else:
        print("\n>>> RESULT: SELF-TEST FAILED <<<")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Micro-SaaS Engineering Solver: Thermal & Physics Calculation API Engine"
    )
    parser.add_argument("--self-test", action="store_true", help="Run automated self-test and exit")
    parser.add_argument("--mode", choices=["conduction", "heatsink"], help="Calculation mode")
    parser.add_argument("--data", type=str, help="JSON string containing parameter inputs")

    args = parser.parse_args()

    if args.self_test:
        run_self_test()

    if not args.mode or not args.data:
        # Default interactive output demonstration
        print("DrawSolve Thermal Engine Demo Execution (Pass --self-test for test execution):\n")
        demo_conduction = ThermalEngineeringEngine.calculate_conduction(
            k=205.0, area=0.005, t_hot=90.0, t_cold=25.0, thickness=0.004
        )
        demo_heatsink = ThermalEngineeringEngine.calculate_heatsink_requirement(
            power_dissipation_w=40.0, t_junction_max=95.0, t_ambient=35.0, r_jc=0.6, r_cs=0.2
        )
        print(json.dumps({
            "status": "ENGINE_ONLINE",
            "conduction_analysis_demo": demo_conduction,
            "heatsink_analysis_demo": demo_heatsink
        }, indent=2))
        return

    try:
        input_params = json.loads(args.data)
        if args.mode == "conduction":
            result = ThermalEngineeringEngine.calculate_conduction(**input_params)
        elif args.mode == "heatsink":
            result = ThermalEngineeringEngine.calculate_heatsink_requirement(**input_params)
        
        print(json.dumps({"status": "success", "result": result}, indent=2))
    except Exception as err:
        print(json.dumps({"status": "error", "message": str(err)}, indent=2), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
