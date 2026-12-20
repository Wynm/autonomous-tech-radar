import sys
import json
import unittest

class LegacyCodeAuditor:
    def __init__(self, source_code: str):
        self.source_code = source_code

    def analyze(self) -> dict:
        lines = self.source_code.splitlines()
        total_lines = len(lines)
        comment_lines = sum(1 for line in lines if line.strip().startswith(("%", "//", "#")))
        
        # تقييم بسيط بناء على معايير التوثيق التاريخية
        readability_score = min(10, max(1, int((comment_lines / max(1, total_lines)) * 20 + 5)))
        
        return {
            "total_lines": total_lines,
            "comment_lines": comment_lines,
            "readability_score": readability_score,
            "status": "Archival Ready" if readability_score >= 6 else "Needs Refactoring"
        }

class TestLegacyCodeAuditor(unittest.TestCase):
    def test_analyzer(self):
        sample_code = "% Simula 1986 style comment\nBegin\n  OutText(\"Hello, World!\");\n  OutImage;\nEnd."
        auditor = LegacyCodeAuditor(sample_code)
        result = auditor.analyze()
        self.assertEqual(result["total_lines"], 5)
        self.assertGreaterEqual(result["readability_score"], 1)
        print("\n[Self-Test Passed]: LegacyCodeAuditor executed successfully.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        # تشغيل الاختبار الذاتي المدمج
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestLegacyCodeAuditor)
        runner = unittest.TextTestRunner()
        test_result = runner.run(suite)
        sys.exit(0 if test_result.wasSuccessful() else 1)
    else:
        # تشغيل تجريبي افتراضي للأداة
        sample = "% Historical Reference Code\nClass Demo;\nBegin\nEnd;"
        auditor = LegacyCodeAuditor(sample)
        print(json.dumps(auditor.analyze(), indent=2))
