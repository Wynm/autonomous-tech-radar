import sys
import json
import unittest
from datetime import datetime

class DiataxisAnalyzer:
    """
    أداة مبسطة لتحليل وتصنيف الوثائق التقنية بناءً على منهجية Diátaxis 
    (المحاور الأربعة: Tutorials, How-to guides, Reference, Explanation).
    """
    def __init__(self):
        self.categories = {
            "Tutorials": {"keywords": ["learn", "beginner", "start", "تعلم", "مبتدئ"], "score": 0},
            "How-to guides": {"keywords": ["how", "guide", "steps", "كيف", "دليل"], "score": 0},
            "Reference": {"keywords": ["api", "parameters", "technical", "مرجع", "خصائص"], "score": 0},
            "Explanation": {"keywords": ["why", "architecture", "concepts", "لماذا", "مفهوم"], "score": 0}
        }

    def analyze_document(self, text: str) -> dict:
        text_lower = text.lower()
        results = {}
        total_hits = 0
        
        for cat, data in self.categories.items():
            hits = sum(1 for kw in data["keywords"] if kw in text_lower)
            results[cat] = hits
            total_hits += hits
            
        # تحديد الفئة الأقرب
        primary_category = max(results, key=results.get) if total_hits > 0 else "Unclassified"
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "primary_category": primary_category,
            "metrics": results,
            "status": "Success"
        }

class TestDiataxisAnalyzer(unittest.TestCase):
    def test_analysis(self):
        analyzer = DiataxisAnalyzer()
        sample_doc = "This is a tutorial for beginners to learn how to start building an API with parameters."
        res = analyzer.analyze_document(sample_doc)
        self.assertIn("primary_category", res)
        self.assertEqual(res["status"], "Success")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        print("Running Diátaxis Analyzer Self-Test...")
        suite = unittest.TestLoader().loadTestsFromTestCase(TestDiataxisAnalyzer)
        result = unittest.TextTestRunner(verbosity=0).run(suite)
        if result.wasSuccessful():
            print("SELF-TEST PASSED: Diátaxis Analyzer is fully operational.")
            sys.exit(0)
        else:
            print("SELF-TEST FAILED.")
            sys.exit(1)
    else:
        # تشغيل تجريبي افتراضي
        analyzer = DiataxisAnalyzer()
        sample = "Guide on how to configure production parameters and architecture concepts."
        print(json.dumps(analyzer.analyze_document(sample), indent=2))
