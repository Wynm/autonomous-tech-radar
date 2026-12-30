import argparse
import hashlib
import json
import math
import sys


class PalmFeatureExtractor:
    """محرك محاكاة وتجهيز المتجهات البيومترية لبصمة الكف اعتماداً على المكتبات القياسية."""

    @staticmethod
    def extract_vector(data: bytes, vector_dim: int = 128) -> list:
        """استخراج متجه ميزات بيومتري موحد (Normalized Vector) من البيانات الخام للصور/المستشعرات."""
        vector = []
        for i in range(vector_dim):
            # توليد قيم رياضية محددة للمتجه عبر عمليات التشفير لتشابه المخرجات البيومترية
            h = hashlib.sha256(data + i.to_bytes(4, byteorder="big")).digest()
            val = int.from_bytes(h[:4], byteorder="big") / (2**32 - 1)
            vector.append(val)

        # تطبيع المتجه (Normalize to Unit Length)
        magnitude = math.sqrt(sum(x * x for x in vector))
        if magnitude == 0:
            return vector
        return [x / magnitude for x in vector]

    @staticmethod
    def cosine_similarity(v1: list, v2: list) -> float:
        """حساب نسبة التشابه (1:1 Verification) باستخدام جيب تمام الزاوية Cosine Similarity."""
        if len(v1) != len(v2):
            return 0.0
        dot_product = sum(a * b for a, b in zip(v1, v2))
        return float(dot_product)


class PalmAuthMicroSaaS:
    """نواة خدمة Micro-SaaS لإدارة تسجيل والتحقق من بصمات الكف للمؤسسات."""

    def __init__(self, threshold: float = 0.85):
        self.threshold = threshold
        self.registered_users = {}  # قاعدة بيانات محلية في الذاكرة

    def register_user(self, user_id: str, raw_palm_bytes: bytes) -> dict:
        """تسجيل بصمة كف مستخدم جديد."""
        vector = PalmFeatureExtractor.extract_vector(raw_palm_bytes)
        self.registered_users[user_id] = vector
        return {
            "status": "success",
            "user_id": user_id,
            "message": "Palm biometric profile enrolled successfully.",
        }

    def verify_identity(self, user_id: str, raw_palm_bytes: bytes) -> dict:
        """التحقق بنسبة 1:1 من هُوية المستخدم بناءً على بصمة الكف."""
        if user_id not in self.registered_users:
            return {
                "status": "error",
                "authenticated": False,
                "message": f"User '{user_id}' not found in registry.",
            }

        enrolled_vector = self.registered_users[user_id]
        input_vector = PalmFeatureExtractor.extract_vector(raw_palm_bytes)
        similarity = PalmFeatureExtractor.cosine_similarity(
            enrolled_vector, input_vector
        )

        is_authorized = similarity >= self.threshold
        return {
            "status": "success",
            "user_id": user_id,
            "authenticated": is_authorized,
            "match_score": round(similarity, 4),
            "threshold": self.threshold,
        }


def run_self_test() -> bool:
    """تنفيذ اختبار ذاتي شامل للتأكد من سلامة منطق المحرك دون تعديل ملفات النظام."""
    print("=== [START] PalmSDK Micro-SaaS Engine Self-Test ===")
    try:
        saas_engine = PalmAuthMicroSaaS(threshold=0.85)

        # عينات بيانات اختبار بيومترية
        palm_user_a_sample1 = b"RAW_PALM_IMAGE_DATA_ALICE_TRY_1"
        palm_user_a_sample2 = (
            b"RAW_PALM_IMAGE_DATA_ALICE_TRY_1"  # مطابقة تامّة
        )
        palm_user_b_sample1 = (
            b"RAW_PALM_IMAGE_DATA_BOB_TRY_1"  # مستخدم مختلف
        )

        # 1. اختبار التسجيل
        enroll_res = saas_engine.register_user(
            "emp_101", palm_user_a_sample1
        )
        assert enroll_res["status"] == "success"
        print("[PASS] Test 1: User Biometric Enrollment")

        # 2. اختبار التحقق الناجح (1:1 Match)
        auth_pass = saas_engine.verify_identity(
            "emp_101", palm_user_a_sample2
        )
        assert auth_pass["authenticated"] is True
        assert auth_pass["match_score"] >= 0.99
        print(
            f"[PASS] Test 2: Successful 1:1 Authentication (Score: {auth_pass['match_score']})"
        )

        # 3. اختبار رفض بصمة غير مطابقة (False Acceptance Prevention)
        auth_fail = saas_engine.verify_identity(
            "emp_101", palm_user_b_sample1
        )
        assert auth_fail["authenticated"] is False
        print(
            f"[PASS] Test 3: Unmatched Palm Rejection (Score: {auth_fail['match_score']})"
        )

        # 4. اختبار مستخدم غير موجود
        unknown_res = saas_engine.verify_identity(
            "emp_999", palm_user_a_sample1
        )
        assert unknown_res["status"] == "error"
        print("[PASS] Test 4: Unknown User Handling")

        print("================================================")
        print("SELF-TEST STATUS: ALL TESTS PASSED SUCCESSFULLY!")
        print("================================================")
        return True

    except Exception as e:
        print(f"[FAIL] Self-test failed with error: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="PalmSDK Micro-SaaS Core Biometric Engine"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run non-destructive internal test suite",
    )
    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    print("PalmSDK Micro-SaaS Biometric Authentication Core v1.0")
    print(
        "Run with '--self-test' flag to execute internal system verification."
    )


if __name__ == "__main__":
    main()
