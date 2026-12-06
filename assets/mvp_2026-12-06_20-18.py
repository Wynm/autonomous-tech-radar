import sys
import json
import unittest

class LLMUISmellDetector:
    """أداة تحليل وتقييم عيوب واجهات المستخدم لنماذج اللغة الكبيرة (LLM UI Smells Detector)."""
    
    def __init__(self, ui_config):
        self.ui_config = ui_config

    def audit_smells(self):
        smells_found = []
        
        # فحص غياب مؤشر الكتابة (Streaming/Loading Indicator)
        if not self.ui_config.get("has_streaming_indicator", False):
            smells_found.append("Missing Streaming/Typing Indicator (يسبب قلق للمستخدم أثناء الانتظار)")
            
        # فحص عدم توفر زر إيقاف التوليد (Abort/Stop Button)
        if not self.ui_config.get("has_abort_button", False):
            smells_found.append("Missing Abort Generation Button (يمنع المستخدم من التحكم في النماذج الطويلة)")
            
        # فحص عدم وجود إدارة لسياق المحادثة أو حوكمة الـ Token
        if not self.ui_config.get("token_budget_warning", False):
            smells_found.append("Lack of Token Budget/Context Limit Warning (يؤدي لقطع المفاجآت وفقدان السياق)")
            
        return smells_found

def run_self_test():
    """تنفيذ اختبار ذاتي شامل للتحقق من سلامة عمل الأداة."""
    print("Running LLM UI Smells Detector Self-Test...")
    sample_ui = {
        "has_streaming_indicator": False,
        "has_abort_button": True,
        "token_budget_warning": False
    }
    
    detector = LLMUISmellDetector(sample_ui)
    results = detector.audit_smells()
    
    expected_smells_count = 2
    if len(results) == expected_smells_count:
        print(f"Self-Test Passed Successfully! Detected smells: {json.dumps(results, ensure_ascii=False)}")
        return True
    else:
        print(f"Self-Test Failed. Expected {expected_smells_count}, got {len(results)}")
        return False

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        success = run_self_test()
        sys.exit(0 if success else 1)
    else:
        # تشغيل افتراضي تجريبي
        demo_config = {"has_streaming_indicator": False, "has_abort_button": False, "token_budget_warning": False}
        detector = LLMUISmellDetector(demo_config)
        print(json.dumps({"smells_detected": detector.audit_smells()}, ensure_ascii=False, indent=2))
