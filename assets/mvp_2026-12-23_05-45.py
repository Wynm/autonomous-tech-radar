import argparse
import difflib
import hashlib
import html.parser
import json
import re
import sys
import urllib.request


class SimpleHTMLExtractor(html.parser.HTMLParser):
    """استخراج النصوص الفعلية من صفحات HTML باستخدام المكتبات القياسية فقط."""

    def __init__(self):
        super().__init__()
        self.text_parts = []
        self.ignore_tags = {"script", "style", "head", "title", "meta", "noscript"}
        self.current_tag = ""

    def handle_starttag(self, tag, attrs):
        self.current_tag = tag.lower()

    def handle_data(self, data):
        if self.current_tag not in self.ignore_tags:
            cleaned = data.strip()
            if cleaned:
                self.text_parts.append(cleaned)

    def get_clean_text(self):
        full_text = " ".join(self.text_parts)
        return re.sub(r"\s+", " ", full_text)


def analyze_policy_diff(old_text, new_text, keywords=None):
    """تحليل الفروقات بين نسختين من السياسة والتقاط مؤشرات مخاطر الذكاء الاصطناعي."""
    if keywords is None:
        keywords = [
            "train",
            "llm",
            "ai",
            "model",
            "data",
            "privacy",
            "opt-out",
            "consent",
        ]

    old_lines = [line.strip() for line in old_text.split(".") if line.strip()]
    new_lines = [line.strip() for line in new_text.split(".") if line.strip()]

    diff = list(difflib.unified_diff(old_lines, new_lines, lineterm=""))

    old_hash = hashlib.sha256(old_text.encode("utf-8")).hexdigest()
    new_hash = hashlib.sha256(new_text.encode("utf-8")).hexdigest()
    is_changed = old_hash != new_hash

    risk_alerts = []
    if is_changed:
        for line in diff:
            if line.startswith("+ ") or line.startswith("- "):
                for kw in keywords:
                    if re.search(r"\b" + re.escape(kw) + r"\b", line, re.IGNORECASE):
                        risk_alerts.append(
                            {
                                "keyword": kw,
                                "change_type": (
                                    "ADDED" if line.startswith("+") else "REMOVED"
                                ),
                                "content": line[2:],
                            }
                        )

    return {
        "is_changed": is_changed,
        "old_hash": old_hash,
        "new_hash": new_hash,
        "risk_alerts_count": len(risk_alerts),
        "risk_alerts": risk_alerts,
        "raw_diff": diff,
    }


def run_self_test():
    """تنفيذ اختبار ذاتي حقيقي للتأكد من كفاءة الأداة دون التعديل على النظام."""
    print("=== STARTING SELF-TEST: AI POLICY CHANGE DETECTOR ===")

    # محاكاة سياسة القديمة (لا يتم استخدام البيانات للتدريب)
    v1_html = """
    <html>
        <body>
            <h1>Privacy Policy v1.0</h1>
            <p>We value your privacy. We do not train LLMs or AI models on your company data.</p>
            <p>Your content remains strictly confidential and secure.</p>
        </body>
    </html>
    """

    # محاكاة سياسة جديدة (تم فيها حذف القيد وتفعيل التدريب ضمنياً)
    v2_html = """
    <html>
        <body>
            <h1>Privacy Policy v2.0</h1>
            <p>We value your privacy. We may use system data to train generative AI models and improve services.</p>
            <p>Your content remains strictly confidential and secure.</p>
        </body>
    </html>
    """

    extractor1 = SimpleHTMLExtractor()
    extractor1.feed(v1_html)
    text_v1 = extractor1.get_clean_text()

    extractor2 = SimpleHTMLExtractor()
    extractor2.feed(v2_html)
    text_v2 = extractor2.get_clean_text()

    result = analyze_policy_diff(text_v1, text_v2)

    # التحقق البرمجي الصارم (Assertions)
    try:
        assert result["is_changed"] is True, "FAIL: Change was not detected."
        assert (
            result["risk_alerts_count"] > 0
        ), "FAIL: AI Policy keywords were not flagged."
        print("[SUCCESS] Policy Change Detection: PASSED")
        print(f"[SUCCESS] Change Hashes Validated: {result['old_hash'][:8]} -> {result['new_hash'][:8]}")
        print(f"[SUCCESS] Risk Alerts Found: {result['risk_alerts_count']}")
        for alert in result["risk_alerts"]:
            print(f"   └─ [{alert['change_type']}] Keyword '{alert['keyword']}': {alert['content']}")
        print("=== SELF-TEST PASSED SUCCESSFULLY ===")
        sys.exit(0)
    except AssertionError as e:
        print(f"[ERROR] Self-Test Failed: {str(e)}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="PolicyGuard MVP: AI & Privacy Policy Monitor"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run self-test suite and print diagnostics",
    )
    parser.add_argument("--url", type=str, help="URL of the privacy policy to scan")

    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    if args.url:
        try:
            req = urllib.request.Request(
                args.url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
            )
            with urllib.request.urlopen(req) as response:
                html_content = response.read().decode("utf-8")
                extractor = SimpleHTMLExtractor()
                extractor.feed(html_content)
                clean_text = extractor.get_clean_text()

                doc_hash = hashlib.sha256(clean_text.encode("utf-8")).hexdigest()
                output = {
                    "url": args.url,
                    "content_hash": doc_hash,
                    "text_preview": clean_text[:300] + "...",
                    "status": "Scanned successfully",
                }
                print(json.dumps(output, indent=2, ensure_ascii=False))
        except Exception as e:
            print(json.dumps({"error": str(e)}, indent=2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
