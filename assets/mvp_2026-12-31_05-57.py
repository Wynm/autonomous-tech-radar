import sys
import json
import unittest
from datetime import datetime

class ChangelogBot:
    """
    نواة خدمة Micro-SaaS لتحليل الالتزامات البرمجية (Commits) 
    وتوليد ملفات التغييرات (Changelogs) تلقائياً.
    """
    def __init__(self, project_name="MyProject"):
        self.project_name = project_name
        self.commits = []

    def add_commit(self, commit_hash, author, message, commit_type="feat"):
        """إضافة التزام جديد للمعالجة"""
        valid_types = {"feat": "Features", "fix": "Bug Fixes", "docs": "Documentation", "refactor": "Refactoring"}
        self.commits.append({
            "hash": commit_hash[:7],
            "author": author,
            "message": message,
            "type": commit_type if commit_type in valid_types else "feat",
            "category": valid_types.get(commit_type, "Features"),
            "date": datetime.now().strftime("%Y-%m-%d")
        })

    def generate_changelog(self, version="v1.0.0"):
        """توليد محتوى ملف التغييرات بصيغة Markdown"""
        changelog = [f"# Changelog - {self.project_name} ({version})", ""]
        
        categories = {}
        for c in self.commits:
            categories.setdefault(c["category"], []).append(c)

        for cat, items in categories.items():
            changelog.append(f"### {cat}")
            for item in items:
                changelog.append(f"- {item['message']} ({item['hash']}) by @{item['author']}")
            changelog.append("")
            
        return "\n".join(changelog)

    def export_json(self):
        """تصدير البيانات بصيغة JSON لدمجها مع واجهات الويب"""
        return json.dumps({"project": self.project_name, "commits_count": len(self.commits), "changelog": self.generate_changelog()}, ensure_ascii=False, indent=2)

class TestChangelogBot(unittest.TestCase):
    """اختبارات ذاتية للتأكد من سلامة عمل النواة"""
    def test_bot_functionality(self):
        bot = ChangelogBot("TestApp")
        bot.add_commit("abcdef123456", "dev_alice", "add login endpoint", "feat")
        bot.add_commit("123456abcdef", "dev_bob", "fix crash on startup", "fix")
        
        output = bot.generate_changelog("v1.0.1")
        self.assertIn("TestApp", output)
        self.assertIn("Features", output)
        self.assertIn("Bug Fixes", output)
        self.assertIn("add login endpoint", output)
        
        json_data = bot.export_json()
        self.assertIn("commits_count", json_data)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        print("Running ChangelogBot Self-Test...")
        suite = unittest.TestLoader().loadTestsFromTestCase(TestChangelogBot)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        if result.wasSuccessful():
            print("\n[SUCCESS] All tests passed successfully. MVP is robust and ready!")
            sys.exit(0)
        else:
            print("\n[FAILURE] Some tests failed.")
            sys.exit(1)
    else:
        # تشغيل تجريبي سريع عند الاستدعاء المباشر
        bot = ChangelogBot("SaaS-Engine")
        bot.add_commit("9f8e7d6c5b", "ahmed", "إضافة نظام الدفع الإلكتروني", "feat")
        bot.add_commit("1a2b3c4d5e", "sara", "إصلاح مشكلة تسجيل الدخول", "fix")
        print("--- Generated Changelog Preview ---")
        print(bot.generate_changelog("v1.0.0"))
        print("\nRun with '--self-test' to execute automated unit tests.")
