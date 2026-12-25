import argparse
import json
import re
import sys

class SFTDataIntegrityValidator:
    """
    نواة خدمة Micro-SaaS لاكتشاف الفقد والقص الصامت في بيانات الضبط الدقيق (SFT).
    يقوم المحرك بمقارنة البيانات الخام بالبيانات المعالجة بواسطة نماذج الذكاء الاصطناعي.
    """
    def __init__(self, min_retention_ratio: float = 0.90):
        self.min_retention_ratio = min_retention_ratio

    def audit_pair(self, original_text: str, processed_text: str, sequence_pattern: str = None) -> dict:
        orig_len = len(original_text)
        proc_len = len(processed_text)
        
        retention_ratio = proc_len / orig_len if orig_len > 0 else 1.0
        pattern_audit = {}

        # الفحص المتقدم باستخدام النمط (مثل سلاسل البروتينات أو الأكواد)
        if sequence_pattern:
            orig_matches = set(re.findall(sequence_pattern, original_text))
            proc_matches = set(re.findall(sequence_pattern, processed_text))
            missing_sequences = orig_matches - proc_matches
            
            pattern_audit = {
                "original_sequences_count": len(orig_matches),
                "processed_sequences_count": len(proc_matches),
                "missing_sequences": list(missing_sequences),
                "silent_removal_detected": len(missing_sequences) > 0
            }

        # تحديد وجود فساد صامت للبيانات
        is_corrupted = (
            retention_ratio < self.min_retention_ratio or 
            pattern_audit.get("silent_removal_detected", False)
        )

        return {
            "status": "CORRUPTED" if is_corrupted else "HEALTHY",
            "metrics": {
                "original_length": orig_len,
                "processed_length": proc_len,
                "retention_ratio": round(retention_ratio, 4),
            },
            "pattern_audit": pattern_audit
        }

def run_self_test():
    """
    تنفيذ اختبار ذاتي شريطة عدم تعديل أي ملفات نظام وطباعة النتيجة بوضوح.
    """
    print("=== بدء الاختبار الذاتي لأداة التدقيق في سلامة البيانات (SFT Guard) ===")
    validator = SFTDataIntegrityValidator(min_retention_ratio=0.85)

    # نموذج نمط البروتينات (سلسلة أحرف كابيتال طويلة)
    protein_pattern = r'[A-Z]{8,}'

    # حالة 1: بيانات سليمة
    raw_1 = "Sample text with protein sequence MKTLLILAVVAAALA inside data."
    proc_1 = "Sample text with protein sequence MKTLLILAVVAAALA inside data."
    res_1 = validator.audit_pair(raw_1, proc_1, sequence_pattern=protein_pattern)

    # حالة 2: حذف صامت للبروتين (حالة شبيهة بخلل Opus)
    raw_2 = "Sequence: MKTLLILAVVAAALA should be preserved."
    proc_2 = "Sequence: [REMOVED] should be preserved."
    res_2 = validator.audit_pair(raw_2, proc_2, sequence_pattern=protein_pattern)

    # حالة 3: اقتطاع وحذف جزء كبير من النص
    raw_3 = "A" * 1000
    proc_3 = "A" * 400
    res_3 = validator.audit_pair(raw_3, proc_3)

    # التحقق من دقة كشف الأخطاء
    test_passed = (
        res_1["status"] == "HEALTHY" and
        res_2["status"] == "CORRUPTED" and res_2["pattern_audit"]["silent_removal_detected"] is True and
        res_3["status"] == "CORRUPTED"
    )

    output = {
        "self_test_passed": test_passed,
        "results": [
            {"test": "Valid Dataset", "status": res_1["status"]},
            {
                "test": "Silent Sequence Removal", 
                "status": res_2["status"], 
                "detected_missing": res_2["pattern_audit"]["missing_sequences"]
            },
            {"test": "Length Truncation", "status": res_3["status"], "retention": res_3["metrics"]["retention_ratio"]}
        ]
    }

    print(json.dumps(output, indent=2, ensure_ascii=False))

    if test_passed:
        print("\n>>> نجح الاختبار الذاتي: الأداة تعمل بكفاءة وتكشف الحذف الصامت بنجاح. <<<")
        sys.exit(0)
    else:
        print("\n>>> فشل الاختبار الذاتي! <<<")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Micro-SaaS Engine: SFT Dataset Silent Truncation Detector")
    parser.add_argument("--self-test", action="store_true", help="تشغيل الاختبار الذاتي للتحقق من عمل الأداة")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
    else:
        print("أداة فحص سلامة بيانات الضبط الدقيق (SFT Validator).")
        print("استخدم الخيار --self-test لتشغيل اختبار المحاكاة الذاتي.")

if __name__ == "__main__":
    main()
