#!/usr/bin/env python3
"""
Domain Knowledge Augmentation & AI Output Validation Engine (Micro-SaaS Core)
Standard Library Only - No external dependencies (pip-free).
"""

import sys
import json
import argparse
import re
from typing import Dict, List, Any


class DomainKnowledgeEngine:
    """
    Engine to inject domain expertise rules into AI workflows and validate
    the resulting output against strict business constraints.
    """
    def __init__(self, domain_config: Dict[str, Any]):
        self.domain_name = domain_config.get("domain_name", "General Domain")
        self.version = domain_config.get("version", "1.0.0")
        self.required_rules = domain_config.get("required_rules", [])
        self.constraints = domain_config.get("constraints", [])
        self.required_keywords = domain_config.get("required_keywords", [])
        self.forbidden_terms = domain_config.get("forbidden_terms", [])
        self.min_passing_score = domain_config.get("min_passing_score", 70.0)

    def build_augmented_prompt(self, base_task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Injects domain rules and context into the prompt payload."""
        rules_str = "\n".join([f"- {r}" for r in self.required_rules])
        constraints_str = "\n".join([f"- {c}" for c in self.constraints])
        
        system_instruction = (
            f"You are an expert operating under the '{self.domain_name}' domain (v{self.version}).\n"
            f"MANDATORY DOMAIN RULES:\n{rules_str}\n"
            f"STRICT CONSTRAINTS:\n{constraints_str}"
        )
        
        return {
            "system_prompt": system_instruction,
            "user_payload": {
                "task": base_task,
                "domain_context": context
            },
            "status": "READY_FOR_LLM"
        }

    def validate_ai_output(self, ai_response: str) -> Dict[str, Any]:
        """Evaluates AI response against domain compliance standards."""
        matched_keywords = [
            kw for kw in self.required_keywords 
            if re.search(r'\b' + re.escape(kw) + r'\b', ai_response, re.IGNORECASE)
        ]
        found_forbidden = [
            ft for ft in self.forbidden_terms 
            if re.search(r'\b' + re.escape(ft) + r'\b', ai_response, re.IGNORECASE)
        ]
        
        kw_coverage = (len(matched_keywords) / len(self.required_keywords)) * 100.0 if self.required_keywords else 100.0
        penalty = len(found_forbidden) * 30.0
        final_score = max(0.0, min(100.0, kw_coverage - penalty))
        
        is_compliant = (final_score >= self.min_passing_score) and (len(found_forbidden) == 0)
        
        return {
            "is_compliant": is_compliant,
            "domain_score": round(final_score, 2),
            "matched_keywords": matched_keywords,
            "missing_keywords": [kw for kw in self.required_keywords if kw not in matched_keywords],
            "violations_detected": found_forbidden,
            "decision": "APPROVED" if is_compliant else "REJECTED_NEEDS_REVISION"
        }


def run_self_test() -> bool:
    """Executes deterministic self-tests without side effects."""
    print("=== Running Domain Knowledge Engine Self-Test ===")
    
    test_config = {
        "domain_name": "FinTech Compliance & Risk",
        "version": "2.1.0",
        "required_rules": ["Specify risk disclosures", "Maintain auditability"],
        "constraints": ["Never promise absolute financial gains"],
        "required_keywords": ["risk", "compliance", "audit"],
        "forbidden_terms": ["guaranteed", "risk-free", "100% profit"],
        "min_passing_score": 70.0
    }
    
    engine = DomainKnowledgeEngine(test_config)
    
    # 1. Test Prompt Augmentation
    prompt_pkg = engine.build_augmented_prompt("Generate quarterly advice", {"user_tier": "Accredited"})
    assert "FinTech Compliance & Risk" in prompt_pkg["system_prompt"], "Self-Test Failed: Prompt context injection"
    print("[PASS] Test 1: Prompt Augmentation Engine")
    
    # 2. Test Valid AI Output
    valid_text = "This report evaluates financial compliance, audit structures, and operational risk metrics."
    res_valid = engine.validate_ai_output(valid_text)
    assert res_valid["is_compliant"] is True, f"Self-Test Failed: Expected approval, got {res_valid}"
    assert res_valid["domain_score"] == 100.0, "Self-Test Failed: Score calculation"
    print("[PASS] Test 2: Valid Output Verification")
    
    # 3. Test Non-Compliant Output (Forbidden Term Penalty)
    invalid_text = "We provide a guaranteed risk-free strategy for maximizing compliance."
    res_invalid = engine.validate_ai_output(invalid_text)
    assert res_invalid["is_compliant"] is False, "Self-Test Failed: Should reject forbidden terms"
    assert "guaranteed" in res_invalid["violations_detected"], "Self-Test Failed: Violation tracking"
    print("[PASS] Test 3: Constraint Violation Detection")
    
    print("\nSUCCESS: All self-tests passed cleanly (0 system modifications).")
    return True


def main():
    parser = argparse.ArgumentParser(description="Domain Knowledge Engine & AI Context Validator MVP")
    parser.add_argument("--self-test", action="store_true", help="Run internal automated test suite and exit")
    parser.add_argument("--task", type=str, help="Base user task to augment with domain context")
    parser.add_argument("--validate", type=str, help="AI response string to validate against domain rules")
    
    args = parser.parse_args()
    
    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)
        
    default_config = {
        "domain_name": "Enterprise Security Audit",
        "version": "1.0.0",
        "required_rules": ["Reference ISO 27001", "Define SLA limits"],
        "constraints": ["No unverified claims"],
        "required_keywords": ["security", "audit", "compliance"],
        "forbidden_terms": ["unbreakable", "100% safe"],
        "min_passing_score": 75.0
    }
    
    engine = DomainKnowledgeEngine(default_config)
    
    if args.task:
        result = engine.build_augmented_prompt(args.task, {"environment": "Production"})
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.validate:
        result = engine.validate_ai_output(args.validate)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
