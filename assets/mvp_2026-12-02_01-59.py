import sys
import os
import ast
import re
import json
import argparse

class AICodeSlopAuditor:
    """
    محلل ومرشح برمجيات مصمم لكشف أنماط الكود الرديء (Slop) والأخطاء الشائعة 
    الناتجة عن النماذج اللغوية الكبيرة (LLM Code Generation).
    """

    SLOP_PATTERNS = [
        (r"#\s*Here is the (code|updated|fixed)", "AI Boilerplate Comment", "MEDIUM", 15),
        (r"#\s*Note: Make sure to replace", "Unfinished Template Instruction", "HIGH", 20),
        (r"print\(f?[\"'](Debug|TEST|Here)", "Leftover AI Debug Print", "LOW", 10),
        (r"#\s*TODO:\s*implement", "Generic AI Unimplemented Placeholder", "LOW", 10),
        (r"pass\s*#\s*auto-generated", "Automated Empty Stub", "MEDIUM", 15),
    ]

    def analyze_code(self, source_code: str, filename: str = "snippet.py") -> dict:
        issues = []
        slop_score = 0

        # 1. مطابقة الأنماط النصية عبر Regex
        for pattern, issue_type, severity, score_weight in self.SLOP_PATTERNS:
            matches = re.findall(pattern, source_code, re.IGNORECASE)
            if matches:
                count = len(matches)
                issues.append({
                    "type": issue_type,
                    "severity": severity,
                    "count": count,
                    "description": f"Found {count} occurrence(s) matching AI pattern: '{pattern}'"
                })
                slop_score += count * score_weight

        # 2. التحليل الهيكلي العميق عبر شجرة الإعراب المجردة (AST)
        try:
            tree = ast.parse(source_code)
            
            empty_excepts = 0
            stub_functions = 0

            for node in ast.walk(tree):
                # كشف معالجة الاستثناءات فارغة الأثر (Silent Try-Except Slop)
                if isinstance(node, ast.ExceptHandler):
                    if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                        empty_excepts += 1
                
                # كشف الدوال الهيكلية التي لا تحتوي سوى على pass
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    non_doc_body = [
                        n for n in node.body 
                        if not (isinstance(n, ast.Expr) and isinstance(n.value, (ast.Str, ast.Constant)))
                    ]
                    if len(non_doc_body) == 1 and isinstance(non_doc_body[0], ast.Pass):
                        stub_functions += 1

            if empty_excepts > 0:
                issues.append({
                    "type": "Silent Exception Swallowing",
                    "severity": "CRITICAL",
                    "count": empty_excepts,
                    "description": f"Detected {empty_excepts} dangerous empty 'except: pass' block(s)."
                })
                slop_score += empty_excepts * 25

            if stub_functions > 0:
                issues.append({
                    "type": "Unimplemented Stub Functions",
                    "severity": "MEDIUM",
                    "count": stub_functions,
                    "description": f"Detected {stub_functions} stub function(s) with no implementation."
                })
                slop_score += stub_functions * 15

        except SyntaxError as e:
            issues.append({
                "type": "Syntax Error",
                "severity": "CRITICAL",
                "count": 1,
                "description": f"Invalid Python syntax: {str(e)}"
            })
            slop_score += 50

        # حساب تقييم رداءة الكود (Slop Index)
        final_score = min(100, slop_score)
        if final_score < 20:
            status = "PASSED (Clean Code)"
        elif final_score < 50:
            status = "WARNING (Moderate Slop)"
        else:
            status = "REJECTED (High Slop Content)"

        return {
            "filename": filename,
            "slop_score": final_score,
            "status": status,
            "issues_count": len(issues),
            "issues": issues
        }

def run_self_test():
    """تشغيل الاختبار الذاتي للتأكد من عمل المحرك بدقة دون تعديل ملفات النظام"""
    print("=== RUNNING SELF-TEST: AI CODE SLOP AUDITOR ===")
    auditor = AICodeSlopAuditor()

    # عينة كود رديء مولد بالذكاء الاصطناعي
    dirty_ai_code = '''
# Here is the code requested:
def process_user_data(user_id):
    # TODO: implement real logic
    pass

try:
    process_user_data(123)
except Exception:
    pass # auto-generated
'''

    # عينة كود نظيف وبشري
    clean_code = '''
def calculate_total(price: float, tax_rate: float) -> float:
    """Calculates final price including tax."""
    if price < 0 or tax_rate < 0:
        raise ValueError("Inputs must be non-negative")
    return price * (1 + tax_rate)
'''

    report_dirty = auditor.analyze_code(dirty_ai_code, "test_dirty.py")
    report_clean = auditor.analyze_code(clean_code, "test_clean.py")

    # التحقق من النتائج
    assert report_dirty["slop_score"] >= 50, f"Expected high slop score, got {report_dirty['slop_score']}"
    assert report_dirty["status"] == "REJECTED (High Slop Content)", "Expected code rejection"
    assert report_clean["slop_score"] == 0, f"Expected zero slop score, got {report_clean['slop_score']}"
    assert report_clean["status"] == "PASSED (Clean Code)", "Expected clean code pass"

    print("[SUCCESS] Self-test completed successfully. All assertions passed!")
    print("\n--- SAMPLE REPORT FOR AI-GENERATED CODE ---")
    print(json.dumps(report_dirty, indent=2))
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description="AI Code Slop Auditor - Audit code quality against AI anti-patterns.")
    parser.add_argument("--self-test", action="store_true", help="Run automated self-test and verification suite.")
    parser.add_argument("--file", type=str, help="Path to Python file to analyze.")

    args = parser.parse_args()

    if args.self_test:
        run_self_test()
    elif args.file:
        if not os.path.exists(args.file):
            print(f"Error: File '{args.file}' not found.", file=sys.stderr)
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8") as f:
            code = f.read()
        auditor = AICodeSlopAuditor()
        result = auditor.analyze_code(code, filename=args.file)
        print(json.dumps(result, indent=2))
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
