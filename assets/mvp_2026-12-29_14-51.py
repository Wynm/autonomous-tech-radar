import sys
import json
import unittest
from datetime import datetime

class LinuxManPagesMVP:
    """
    نواة خدمة بديلة لتوثيق وأرشفة أوامر لينكس وتحليلها (Linux Man-Pages Alternative MVP).
    """
    def __init__(self):
        self.database = {
            "ls": {
                "description": "List directory contents.",
                "syntax": "ls [OPTION]... [FILE]...",
                "category": "File Operations",
                "updated_at": str(datetime.now())
            },
            "grep": {
                "description": "Print lines matching a pattern.",
                "syntax": "grep [OPTIONS] PATTERN [FILE...]",
                "category": "Text Search",
                "updated_at": str(datetime.now())
            }
        }

    def search_command(self, query: str) -> dict:
        """البحث عن أمر في قاعدة البيانات المحلية."""
        results = {k: v for k, v in self.database.items() if query.lower() in k.lower()}
        return results

    def add_command(self, name: str, description: str, syntax: str, category: str) -> bool:
        """إضافة أمر جديد لقاعدة المعرفة."""
        if not name or not description:
            return False
        self.database[name.lower()] = {
            "description": description,
            "syntax": syntax,
            "category": category,
            "updated_at": str(datetime.now())
        }
        return True

    def export_json(self) -> str:
        """تصدير قاعدة البيانات لتوفيرها كخدمة API للمطورين."""
        return json.dumps(self.database, indent=2, ensure_ascii=False)


class TestLinuxManPagesMVP(unittest.TestCase):
    """اختبارات ذاتية للتحقق من سلامة وعمل النواة البرمجية."""
    
    def setUp(self):
        self.mvp = LinuxManPagesMVP()

    def test_search_command(self):
        result = self.mvp.search_command("grep")
        self.assertIn("grep", result)
        self.assertEqual(result["grep"]["category"], "Text Search")

    def test_add_command(self):
        success = self.mvp.add_command("awk", "Pattern scanning and processing language", "awk 'script' var=value file", "Text Processing")
        self.assertTrue(success)
        result = self.mvp.search_command("awk")
        self.assertIn("awk", result)

    def test_export_json(self):
        output = self.mvp.export_json()
        self.assertIsInstance(output, str)
        self.assertIn("ls", output)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        print("[-] بدء الاختبار الذاتي لأداة بديل Linux Man-Pages...")
        suite = unittest.TestLoader().loadTestsFromTestCase(TestLinuxManPagesMVP)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        if result.wasSuccessful():
            print("\n[✓] نجح الاختبار الذاتي بنجاح تام! النواة جاهزة للإنتاج.")
            sys.exit(0)
        else:
            print("\n[✗] فشل الاختبار الذاتي.")
            sys.exit(1)
    else:
        print("تشغيل افتراضي: استخدم المعامل --self-test لتنفيذ الاختبارات الذاتية.")
        app = LinuxManPagesMVP()
        print(f"الأوامر المتاحة حالياً: {list(app.database.keys())}")
