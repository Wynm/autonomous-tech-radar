#!/usr/bin/env python3
import sys
import os
import json
import argparse
from datetime import datetime

class SyntheticScarsManager:
    """أداة إدارة الهيكل التنظيمي الديناميكي لتعليمات الذكاء الاصطناعي (Micro-SaaS MVP)"""
    def __init__(self, project_name="AI-Agent-Context"):
        self.project_name = project_name
        self.timestamp = datetime.now().isoformat()
        
    def generate_dynamic_context(self, task_type="general", constraints=None):
        constraints = constraints or ["No hardcoded secrets", "Modular code", "Strict error handling"]
        context = {
            "version": "2.0-dynamic",
            "project": self.project_name,
            "generated_at": self.timestamp,
            "task_profile": task_type,
            "dynamic_constraints": constraints,
            "execution_policy": "Adaptive learning from previous failures (Synthetic Scars)"
        }
        return context

    def export_rules_file(self, output_path, task_type, constraints=None):
        data = self.generate_dynamic_context(task_type, constraints)
        content = f"""# Dynamic AI Instructions ({data['project']})
---\nGenerated: {data['generated_at']}\nTask Profile: {data['task_profile']}\n---
## Constraints:
"""
        for c in data['dynamic_constraints']:
            content += f"- [REQUIRED] {c}\n"
            
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return output_path

def run_self_test():
    print("[*] بدء الاختبار الذاتي لنظام Synthetic Scars Sourdough Starter Kit...")
    test_file = "TEST_CLAUDE.md"
    try:
        manager = SyntheticScarsManager("Test-SaaS-Project")
        
        # اختبار توليد البيانات
        constraints_list = ["Zero downtime", "Python 3 standard library only"]
        ctx = manager.generate_dynamic_context("code_refactor", constraints_list)
        assert ctx["project"] == "Test-SaaS-Project"
        assert ctx["task_profile"] == "code_refactor"
        print("[قسيمة 1/2] نجح اختبار توليد السياق الديناميكي بنجاح.")
        
        # اختبار تصدير الملفات
        path = manager.export_rules_file(test_file, "code_refactor", constraints_list)
        assert os.path.exists(path)
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "Zero downtime" in content
        print("[قسيمة 2/2] نجح اختبار تصدير ملف التعليمات الديناميكي بنجاح.")
        
        print("\n[نتيجة الاختبار الذاتي]: جميع الاختبارات تمت بنجاح تام! النظام جاهز للإنتاج.")
        return 0
    except Exception as e:
        print(f"\n[فشل الاختبار الذاتي]: الخطأ: {e}")
        return 1
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)

def main():
    parser = argparse.ArgumentParser(description="Synthetic Scars Dynamic Context Manager")
    parser.add_argument("--self-test", action="store_true", help="تنفيذ الاختبار الذاتي للنظام")
    parser.add_argument("--task", default="general", help="نوع المهمة السياقية للوكيل")
    parser.add_argument("--output", default="DYNAMIC_RULES.md", help="ملف الإخراج النهائي")
    
    args = parser.parse_args()
    
    if args.self_test:
        sys.exit(run_self_test())
        
    manager = SyntheticScarsManager()
    out = manager.export_rules_file(args.output, args.task)
    print(f"[نجاح] تم إنشاء ملف التعليمات الديناميكي بنجاح في: {out}")

if __name__ == "__main__":
    main()
