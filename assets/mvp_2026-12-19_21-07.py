import sys
import json
import hashlib

class TokenOptimizationEngine:
    """
    محاكي أداة Google لتقليل استهلاك الرموز (Tokens) لوكلاء البرمجة عبر تحليل بنية الكود.
    يقلل التكرارات ويزيل التعليقات الزائدة قبل إرسال الكود لنماذج الذكاء الاصطناعي.
    """
    def __init__(self, aggressiveness: float = 0.3):
        self.aggressiveness = max(0.0, min(aggressiveness, 0.8))

    def optimize_code(self, source_code: str) -> dict:
        lines = source_code.splitlines()
        optimized_lines = []
        original_tokens = sum(len(line.split()) for line in lines)
        
        for line in lines:
            stripped = line.strip()
            # إزالة التعليقات والمسافات الزائدة لتقليل الرموز
            if stripped.startswith("#") or stripped.startswith("//"):
                continue
            if not stripped and self.aggressiveness > 0.4:
                continue
            optimized_lines.append(line)
            
        optimized_code = "\n".join(optimized_lines)
        new_tokens = sum(len(line.split()) for line in optimized_lines)
        saved_tokens = max(0, original_tokens - new_tokens)
        
        return {
            "original_tokens": original_tokens,
            "optimized_tokens": new_tokens,
            "tokens_saved": saved_tokens,
            "savings_percentage": round((saved_tokens / original_tokens * 100) if original_tokens > 0 else 0, 2),
            "optimized_code": optimized_code
        }

def run_self_test():
    print("[*] بدء الاختبار الذاتي (Self-Test) لمحرك تحسين رموز وكلاء البرمجة...")
    sample_code = """
    # هذا تعليق تجريبي يجب إزالته لتقليل استهلاك الرموز
    def calculate_sum(a, b):
        # حساب المجموع
        result = a + b
        return result
    
    # تعليق آخر
    print(calculate_sum(5, 10))
    """
    
    engine = TokenOptimizationEngine(aggressiveness=0.5)
    result = engine.optimize_code(sample_code)
    
    print("[*] نتيجة التحليل:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    assert result["tokens_saved"] > 0, "فشل الاختبار: لم يتم توفير أي رموز!"
    assert "calculate_sum" in result["optimized_code"], "فشل الاختبار: الكود الأساسي تضرر!"
    print("[+] نجح الاختبار الذاتي بنجاح تام!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        sample = "\n".join(sys.stdin.readlines()) if not sys.stdin.isatty() else "print('Hello World') # test"
        engine = TokenOptimizationEngine()
        print(json.dumps(engine.optimize_code(sample), indent=2))
