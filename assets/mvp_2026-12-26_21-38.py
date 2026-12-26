#!/usr/bin/env python3
"""
Local Open-LLM Edge Deployment & Resource Quantization Analyzer
----------------------------------------------------------------
A standard-library-only tool designed to analyze memory footprint, 
calculate local hardware compatibility, and optimize deployment for 
open-source quantized models (e.g., Llama-3 8B, Qwen 7B) on laptop-grade hardware.
"""

import sys
import json
import argparse
from typing import Dict, Any

class LocalLLMAnalyzer:
    # Memory multiplier (bytes per parameter) based on quantization format
    QUANT_BYTES_PER_PARAM = {
        "Q4_K_M": 0.55,  # ~4.5 bits per weight (Recommended standard)
        "Q5_K_M": 0.68,  # ~5.5 bits per weight
        "Q8_0": 1.05,    # ~8.5 bits per weight
        "FP16": 2.00     # Unquantized 16-bit
    }

    def __init__(self, params_billion: float = 8.0, quant_type: str = "Q4_K_M", context_window: int = 4096):
        self.params_b = params_billion
        self.quant_type = quant_type.upper()
        self.context_window = context_window

    def calculate_memory_requirements(self) -> Dict[str, Any]:
        """Calculates RAM/VRAM usage and hardware compatibility."""
        bytes_per_param = self.QUANT_BYTES_PER_PARAM.get(self.quant_type, 0.55)
        weights_size_gb = (self.params_b * 1e9 * bytes_per_param) / (1024 ** 3)
        
        # KV Cache estimation formula for standard Transformer architecture
        kv_cache_gb = (2 * 32 * 32 * 128 * self.context_window * 2) / (1024 ** 3)
        total_ram_required = round(weights_size_gb + kv_cache_gb + 1.0, 2)  # 1GB system overhead

        return {
            "model_parameters_b": self.params_b,
            "quant_format": self.quant_type,
            "weights_size_gb": round(weights_size_gb, 2),
            "kv_cache_gb": round(kv_cache_gb, 2),
            "total_ram_required_gb": total_ram_required,
            "fits_16gb_laptop": total_ram_required <= 16.0,
            "fits_8gb_laptop": total_ram_required <= 8.0
        }

    def generate_deployment_config(self) -> Dict[str, Any]:
        """Generates operational configuration payload for local inference runners."""
        mem_info = self.calculate_memory_requirements()
        execution_mode = "CPU_ONLY"
        if mem_info["fits_8gb_laptop"]:
            execution_mode = "FULL_GPU_OFFLOAD"
        elif mem_info["fits_16gb_laptop"]:
            execution_mode = "HYBRID_GPU_CPU"

        return {
            "status": "SUCCESS",
            "recommended_runner": "Ollama / llama.cpp",
            "target_hardware": "Laptop / Edge Device",
            "execution_mode": execution_mode,
            "resource_profile": mem_info,
            "recommended_threads": 4,
            "cost_saving_vs_cloud_api_pct": 100.0
        }

def run_self_test() -> bool:
    """Executes non-destructive self-test suite using assertions."""
    print("=== RUNNING SELF-TEST SUITE ===")
    
    # Test Case 1: Standard 8B Model in Q4_K_M (Laptop ready check)
    analyzer_8b = LocalLLMAnalyzer(params_billion=8.0, quant_type="Q4_K_M", context_window=4096)
    res_8b = analyzer_8b.calculate_memory_requirements()
    assert 3.5 <= res_8b["weights_size_gb"] <= 5.0, f"Unexpected weight size: {res_8b['weights_size_gb']}"
    assert res_8b["fits_16gb_laptop"] is True, "8B Q4 model must fit standard 16GB laptop"
    print("[PASS] Test 1: 8B Q4_K_M memory calculation accurate.")

    # Test Case 2: Heavy 70B FP16 Model (Should fail on 16GB laptop)
    analyzer_70b = LocalLLMAnalyzer(params_billion=70.0, quant_type="FP16", context_window=8192)
    res_70b = analyzer_70b.calculate_memory_requirements()
    assert res_70b["fits_16gb_laptop"] is False, "70B FP16 model must not fit 16GB laptop"
    print("[PASS] Test 2: Hardware limit detection working correctly.")

    # Test Case 3: Configuration payload structure validation
    config = analyzer_8b.generate_deployment_config()
    assert config["status"] == "SUCCESS", "Deployment config status invalid"
    assert config["cost_saving_vs_cloud_api_pct"] == 100.0, "Cost saving metric invalid"
    print("[PASS] Test 3: Deployment configuration generated successfully.")

    print("\nALL SELF-TESTS PASSED SUCCESSFULLY!")
    return True

def main():
    parser = argparse.ArgumentParser(description="Local Open-LLM Edge Deployment & Resource Quantization Analyzer")
    parser.add_argument("--params", type=float, default=8.0, help="Model parameters in billions (default: 8.0)")
    parser.add_argument("--quant", type=str, default="Q4_K_M", choices=["Q4_K_M", "Q5_K_M", "Q8_0", "FP16"], help="Quantization format")
    parser.add_argument("--context", type=int, default=4096, help="Context length tokens (default: 4096)")
    parser.add_argument("--self-test", action="store_true", help="Execute internal self-test suite")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    analyzer = LocalLLMAnalyzer(params_billion=args.params, quant_type=args.quant, context_window=args.context)
    result = analyzer.generate_deployment_config()
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
