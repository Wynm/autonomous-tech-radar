#!/usr/bin/env python3
"""
TensorFlow Migration Debt & Readiness Auditor
نواة أداة تدقيق مؤتمتة لكود بايثون لاكتشاف اعتمادات TensorFlow وحساب مخاطر الترحيل.
تعتمد كلياً على المكتبة القياسية لبايثون وتدعم خيار الفحص الذاتي (--self-test).
"""

import ast
import json
import sys
import argparse
from typing import Dict, List, Any


class TensorFlowMigrationAuditor(ast.NodeVisitor):
    """محلل شجري مجرد (AST) لفحص استخدامات واجهات برمجة تطبيقات TensorFlow"""

    HIGH_RISK_PATTERNS = {
        "tf.compat.v1": "استخدام مباشر لواجهات TF1 المتوافقة القديمة - يتطلب إعادة كتابة كاملة.",
        "tf.contrib": "حزم غير مستقرة وحذفت كلياً؛ حرج جداً للترحيل.",
        "tf.Session": "نمط التنفيذ القديم المستند للرسوم البيانية الثابتة (Session/Graph).",
        "tf.placeholder": "محددات مواضع بيانات قديمة منعدمة الدعم في الأطر الحديثة.",
        "tf.train.Optimizer": "فئات التحسين القديمة، يفضل استبدالها بـ PyTorch optimizers.",
        "tf.keras.experimental": "واجهات تجريبية لم تعد مدعومة ومحذوفة في إصدارات الصيانة.",
    }

    MEDIUM_RISK_PATTERNS = {
        "tf.keras.layers": "طبقات Keras - يمكن ترحيلها إلى Keras 3 المستقلة أو Torch.nn بسهولة متوسطة.",
        "tf.data.Dataset": "أنابيب معالجة بيانات TF Data - تحتاج استبدال بـ PyTorch DataLoader.",
        "tf.function": "استدعاءات تسريع التنفيذ - تستبدل بـ torch.compile في PyTorch الحديث.",
    }

    def __init__(self, filename: str = "<unknown>"):
        self.filename = filename
        self.issues: List[Dict[str, Any]] = []
        self.tf_imported = False
        self.import_aliases: Dict[str, str] = {}

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            if alias.name == "tensorflow":
                self.tf_imported = True
                self.import_aliases[alias.asname or alias.name] = "tf"
            elif alias.name.startswith("tensorflow."):
                self.tf_imported = True
                mod_name = alias.name.replace("tensorflow.", "tf.")
                self.import_aliases[alias.asname or alias.name] = mod_name
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        if node.module and ("tensorflow" in node.module):
            self.tf_imported = True
            norm_mod = node.module.replace("tensorflow", "tf")
            for alias in node.names:
                full_qual = f"{norm_mod}.{alias.name}"
                self.import_aliases[alias.asname or alias.name] = full_qual
                self._check_risk_match(full_qual, node.lineno)
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute):
        full_attr = self._resolve_attribute_chain(node)
        if full_attr:
            self._check_risk_match(full_attr, node.lineno)
        self.generic_visit(node)

    def _resolve_attribute_chain(self, node: ast.AST) -> str:
        parts = []
        curr = node
        while isinstance(curr, ast.Attribute):
            parts.append(curr.attr)
            curr = curr.value
        if isinstance(curr, ast.Name):
            root_name = self.import_aliases.get(curr.id, curr.id)
            parts.append(root_name)
            return ".".join(reversed(parts))
        return ""

    def _check_risk_match(self, full_qual: str, lineno: int):
        for pattern, desc in self.HIGH_RISK_PATTERNS.items():
            if full_qual.startswith(pattern):
                self.issues.append({
                    "severity": "CRITICAL",
                    "lineno": lineno,
                    "target": full_qual,
                    "message": desc,
                    "weight": 10
                })
                return

        for pattern, desc in self.MEDIUM_RISK_PATTERNS.items():
            if full_qual.startswith(pattern):
                self.issues.append({
                    "severity": "MODERATE",
                    "lineno": lineno,
                    "target": full_qual,
                    "message": desc,
                    "weight": 3
                })
                return


def audit_source_code(source: str, filename: str = "<source>") -> Dict[str, Any]:
    """تحليل كود بايثون وحساب نقاط الدين التقني ومؤشرات الجاهزية للترحيل"""
    try:
        tree = ast.parse(source, filename=filename)
    except SyntaxError as e:
        return {
            "status": "error",
            "message": f"فشل التحليل النحوي للكود: {str(e)}",
            "filename": filename
        }

    auditor = TensorFlowMigrationAuditor(filename=filename)
    auditor.visit(tree)

    total_weight = sum(item["weight"] for item in auditor.issues)
    critical_count = sum(1 for item in auditor.issues if item["severity"] == "CRITICAL")
    moderate_count = sum(1 for item in auditor.issues if item["severity"] == "MODERATE")

    # تقييم مؤشر الجاهزية للترحيل (من 100)
    readiness_score = max(0, 100 - (critical_count * 15 + moderate_count * 4))

    return {
        "status": "success",
        "filename": filename,
        "is_tensorflow_detected": auditor.tf_imported or len(auditor.issues) > 0,
        "metrics": {
            "critical_risk_issues": critical_count,
            "moderate_risk_issues": moderate_count,
            "migration_debt_weight": total_weight,
            "migration_readiness_score": readiness_score,
            "target_ecosystem_recommendation": "PyTorch 2.x + HuggingFace" if total_weight > 15 else "Standalone Keras 3 / ONNX"
        },
        "findings": auditor.issues
    }


def run_self_test() -> bool:
    """تنفيذ اختبار ذاتي عملي بدون الحاجة لملفات خارجية أو إنترنت"""
    sample_legacy_tf_code = '''
import tensorflow as tf
from tensorflow.compat.v1 import Session, placeholder
import tensorflow.keras.layers as layers

def build_model():
    # كود قديم شديد الخطورة
    x = placeholder(tf.float32, shape=(None, 784))
    sess = Session()
    dense = layers.Dense(128)
    exp = tf.keras.experimental.LinearModel()
    return x
'''
    print("[*] بدء الفحص الذاتي: جاري فحص عينة كود قديمة لـ TensorFlow...")
    result = audit_source_code(sample_legacy_tf_code, filename="mock_legacy_pipeline.py")

    assert result["status"] == "success", "فشل تحليل الكود البرمجي في الاختبار الذاتي!"
    assert result["is_tensorflow_detected"] is True, "لم يتم رصد استدعاء TensorFlow!"
    
    findings = result["findings"]
    criticals = [f for f in findings if f["severity"] == "CRITICAL"]
    moderates = [f for f in findings if f["severity"] == "MODERATE"]

    print(f"[*] النتائج المرصودة: {len(criticals)} خطيرة (Critical)، {len(moderates)} متوسطة (Moderate).")
    print(f"[*] تقييم الجاهزية للترحيل: {result['metrics']['migration_readiness_score']}/100")
    print(f"[*] التوصية المعمارية: {result['metrics']['target_ecosystem_recommendation']}")

    # التحقق من دقة رصد واجهات tf.compat.v1 و tf.placeholder
    detected_targets = {f["target"] for f in findings}
    expected_targets = {"tf.compat.v1.Session", "tf.compat.v1.placeholder", "tf.keras.layers.Dense", "tf.keras.experimental.LinearModel"}
    assert expected_targets.issubset(detected_targets), f"نقص في رصد الدوال المستهدفة: {expected_targets - detected_targets}"

    print("[✔] الاختبار الذاتي اكتمل بنجاح تام: المحلل جاهز لتدقيق قواعد الأكواد المؤسسية فوراً.")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="TensorFlow Migration Debt & Readiness Auditor (Micro-SaaS Engine)"
    )
    parser.add_argument("--self-test", action="store_true", help="تشغيل الفحص الذاتي للتحقق من سلامة الأداة")
    parser.add_argument("--file", type=str, help="مسار ملف بايثون المراد تدقيقه")
    parser.add_argument("--json", action="store_true", help="إخراج التقرير بصيغة JSON مهيكلة")

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    if not args.file:
        parser.print_help()
        print("\n[!] تلميح: شغّل الأداة بالمعامل --self-test لإجراء فحص سريع وتأكيد العمل.")
        sys.exit(1)

    try:
        with open(args.file, "r", encoding="utf-8") as f:
            code = f.read()
    except Exception as e:
        print(f"خطأ في قراءة الملف {args.file}: {e}", file=sys.stderr)
        sys.exit(1)

    report = audit_source_code(code, filename=args.file)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print("=" * 60)
        print(f"تقرير تدقيق مخاطر TensorFlow: {report['filename']}")
        print("=" * 60)
        metrics = report["metrics"]
        print(f"درجة الجاهزية للترحيل: {metrics['migration_readiness_score']}/100")
        print(f"المشاكل الحرجة (Critical): {metrics['critical_risk_issues']}")
        print(f"المشاكل المتوسطة (Moderate): {metrics['moderate_risk_issues']}")
        print(f"وزن الدين التقني الكلي: {metrics['migration_debt_weight']}")
        print(f"البيئة البديلة الموصى بها: {metrics['target_ecosystem_recommendation']}")
        print("-" * 60)
        print("التفاصيل المكتشفة:")
        for idx, finding in enumerate(report["findings"], 1):
            print(f" [{idx}] السطر {finding['lineno']}: [{finding['severity']}] {finding['target']}")
            print(f"     التوجيه: {finding['message']}")
        print("=" * 60)


if __name__ == "__main__":
    main()
