import argparse
import datetime
import hashlib
import json
import sqlite3
import sys


class AIAuditEngine:
    """نواة نظام تدقيق قرارات الذكاء الاصطناعي الموثوقة وبدون مكتبات خارجية."""

    def __init__(self, db_path=":memory:"):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self._init_db()

    def _init_db(self):
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    model_name TEXT NOT NULL,
                    prompt TEXT NOT NULL,
                    response TEXT NOT NULL,
                    metadata TEXT,
                    auditor_comments TEXT,
                    record_hash TEXT NOT NULL
                )
            """
            )

    def _compute_hash(
        self, timestamp: str, model_name: str, prompt: str, response: str
    ) -> str:
        """إنشاء توقيع مشفر للسجل لضمان عدم التلاعب (Immutability Check)."""
        raw_payload = f"{timestamp}|{model_name}|{prompt}|{response}"
        return hashlib.sha256(raw_payload.encode("utf-8")).hexdigest()

    def log_decision(
        self, model_name: str, prompt: str, response: str, metadata: dict = None
    ) -> tuple:
        """تسجيل قرار الذكاء الاصطناعي وتوليد التوقيع الرقمي."""
        timestamp = datetime.datetime.utcnow().isoformat()
        record_hash = self._compute_hash(
            timestamp, model_name, prompt, response
        )
        meta_json = json.dumps(metadata if metadata else {})

        with self.conn:
            cursor = self.conn.execute(
                """
                INSERT INTO audit_records (timestamp, model_name, prompt, response, metadata, auditor_comments, record_hash)
                VALUES (?, ?, ?, ?, ?, '[]', ?)
            """,
                (
                    timestamp,
                    model_name,
                    prompt,
                    response,
                    meta_json,
                    record_hash,
                ),
            )
            return cursor.lastrowid, record_hash

    def add_auditor_comment(
        self, record_id: int, auditor_name: str, comment: str
    ):
        """إضافة مراجعة أو تعليق بشري على قرار الذكاء الاصطناعي."""
        with self.conn:
            cursor = self.conn.execute(
                "SELECT auditor_comments FROM audit_records WHERE id = ?",
                (record_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"Record with ID {record_id} does not exist.")

            comments = json.loads(row[0])
            comments.append(
                {
                    "auditor": auditor_name,
                    "comment": comment,
                    "timestamp": datetime.datetime.utcnow().isoformat(),
                }
            )

            self.conn.execute(
                "UPDATE audit_records SET auditor_comments = ? WHERE id = ?",
                (json.dumps(comments), record_id),
            )

    def verify_record_integrity(self, record_id: int) -> bool:
        """التحقق من صحة السجل وعدم تعرضه للتعديل."""
        cursor = self.conn.execute(
            "SELECT timestamp, model_name, prompt, response, record_hash FROM audit_records WHERE id = ?",
            (record_id,),
        )
        row = cursor.fetchone()
        if not row:
            return False

        ts, model, prompt, resp, expected_hash = row
        actual_hash = self._compute_hash(ts, model, prompt, resp)
        return actual_hash == expected_hash

    def export_audit_log(self) -> str:
        """تصدير التقرير الكامل بصيغة JSON للجلسات والامتثال."""
        cursor = self.conn.execute(
            "SELECT id, timestamp, model_name, prompt, response, metadata, auditor_comments, record_hash FROM audit_records"
        )
        records = []
        for row in cursor.fetchall():
            records.append(
                {
                    "id": row[0],
                    "timestamp": row[1],
                    "model_name": row[2],
                    "prompt": row[3],
                    "response": row[4],
                    "metadata": json.loads(row[5]),
                    "auditor_comments": json.loads(row[6]),
                    "record_hash": row[7],
                }
            )
        return json.dumps(records, indent=2, ensure_ascii=False)


def run_self_test():
    """تنفيذ الاختبار الذاتي للنظام دون تعديل ملفات النظام."""
    print("=== STARTING SELF-TEST: AI AUDIT ENGINE ===")
    engine = AIAuditEngine(db_path=":memory:")

    # 1. اختبار تسجيل القرار
    rec_id, rec_hash = engine.log_decision(
        model_name="GPT-4o",
        prompt="هل يتم إقرار القرض للعميل رقم 9081؟",
        response="نعم، تم الإقرار بنسبة مخاطرة 0.12",
        metadata={"user_id": 9081, "risk_score": 0.12},
    )
    assert rec_id == 1, "فشل: إنشاء رقم السجل"
    assert len(rec_hash) == 64, "فشل: إنشاء التوقيع المشفر SHA-256"
    print(f"[PASS] Log decision created successfully. ID: {rec_id}")

    # 2. اختبار التحقق من السلامة المشفرة
    is_valid = engine.verify_record_integrity(rec_id)
    assert is_valid is True, "فشل: التحقق من سلامة البيانات"
    print("[PASS] Record integrity verified successfully.")

    # 3. اختبار إضافة ملاحظة مراجع بشري
    engine.add_auditor_comment(
        record_id=rec_id,
        auditor_name="مدقق_الائتمان_علي",
        comment="تمت مراجعة الهامش وتأكيد قرار النظام.",
    )
    print("[PASS] Human audit comment appended successfully.")

    # 4. اختبار التصدير والتثبت النهائي
    exported_data = engine.export_audit_log()
    parsed_json = json.loads(exported_data)
    assert len(parsed_json) == 1, "فشل: عدد السجلات الملاحظة في التقرير"
    assert (
        parsed_json[0]["auditor_comments"][0]["auditor"]
        == "مدقق_الائتمان_علي"
    )
    print("[PASS] JSON Audit trail report generated successfully.")

    print("=== ALL SELF-TESTS PASSED SUCCESSFULLY ===")


def main():
    parser = argparse.ArgumentParser(
        description="AI Audit Engine - Governance & Traceability Tool"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run non-destructive internal self-tests",
    )
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        sys.exit(0)
    else:
        print("AI Audit Engine running.")
        print("Usage: Run with '--self-test' to verify engine functionality.")


if __name__ == "__main__":
    main()
