import argparse
import json
import os
import platform
import sys


class LinuxMacSetupEngine:
    """نواة أداة أتمتة وتدقيق بيئة العمل لتأهيل Linux (GNOME) لليكون بديلاً كاملاً

    لـ macOS.

    تعتمد على المكتبات القياسية لـ Python فقط لضمان التشغيل الفوري.
    """

    RECOMMENDED_EXTENSIONS = [
        "dash-to-dock@micxgx.gmail.com",
        "appindicatorsupport@rgcjonas.gmail.com",
        "user-theme@gnome-shell-extensions.gcampax.github.com",
    ]

    MACOS_KEYBINDINGS = {
        "switch-applications": ["<Super>Tab"],
        "show-desktop": ["<Super>d"],
        "close-window": ["<Super>q"],
    }

    def __init__(self):
        self.os_type = platform.system()

    def audit_system(self):
        """فحص النظام الحالي وتقييم مدى جاهزيته لمحاكاة تجربة macOS."""
        report = {
            "os": self.os_type,
            "is_linux": self.os_type == "Linux",
            "gnome_detected": False,
            "missing_extensions": self.RECOMMENDED_EXTENSIONS.copy(),
            "readiness_score": 0,
            "recommendations": [],
        }

        # التحقق من بيئة سطح المكتب
        desktop_env = os.environ.get("XDG_CURRENT_DESKTOP", "").lower()
        if "gnome" in desktop_env:
            report["gnome_detected"] = True
            report["readiness_score"] += 50
        else:
            report["recommendations"].append(
                "يوصى بتركيب بيئة GNOME للحصول على أفضل تطابق مع تجربة macOS."
            )

        if report["is_linux"]:
            report["readiness_score"] += 30
        else:

            report["recommendations"].append(
                "النظام الحالي ليس Linux؛ الأداة مخصصة لتهيئة أنظمة Linux."
            )

        # حساب حالة التوافق
        if report["readiness_score"] >= 80:
            report["status"] = "جاهز تماماً للتحويل إلى نظام macOS UX"
        else:
            report["status"] = "يحتاج إلى ضبط وتأهيل بيئة سطح المكتب"

        return report

    def generate_mac_profile(self):
        """إنشاء ملف ملف تهيئة (Blueprint) لتحويل الواجهة فوراً."""
        profile = {
            "profile_name": "macOS-Linux-Developer-Standard",
            "version": "1.0.0",
            "dock_settings": {
                "position": "BOTTOM",
                "autohide": True,
                "icon_size": 48,
            },
            "theme": {
                "gtk_theme": "WhiteSur-Dark",
                "icon_theme": "BigSur-icons",
                "cursor_theme": "macOS-Monterey",
            },
            "required_extensions": self.RECOMMENDED_EXTENSIONS,
            "keybindings": self.MACOS_KEYBINDINGS,
        }
        return json.dumps(profile, ensure_ascii=False, indent=2)


def run_self_test():
    """تنفيذ اختبار ذاتي حقيقي للتأكد من سلامة منطق العمل دون تعديل ملفات

    النظام.
    """
    print("=== بدء الاختبار الذاتي لأداة (Linux-Mac Engine) ===")

    try:
        engine = LinuxMacSetupEngine()

        # اختبار 1: كشف نظام التشغيل
        assert engine.os_type in [
            "Linux",
            "Darwin",
            "Windows",
        ], "فشل اختبار كشف نظام التشغيل."
        print(f"[PASS] 1. كشف نظام التشغيل بنجاح (النظام الحالي: {engine.os_type}).")

        # اختبار 2: دالة تدقيق النظام (Audit System)
        audit_res = engine.audit_system()
        assert isinstance(
            audit_res, dict
        ), "مخرجات الفحص يجب أن تكون كائن Dictionary."
        assert (
            "readiness_score" in audit_res
        ), "نتيجة الفحص لا تحتوي على درجة الجاهزية."
        print(
            f"[PASS] 2. محرك التدقيق يعمل بكفاءة (النتيجة: {audit_res['readiness_score']}/100)."
        )

        # اختبار 3: توليد الملف التفيذي للتهيئة (Profile Blueprint)
        profile_str = engine.generate_mac_profile()
        parsed_json = json.loads(profile_str)
        assert (
            parsed_json["profile_name"] == "macOS-Linux-Developer-Standard"
        ), "فشل تطابق اسم الملف التناظري."
        assert (
            len(parsed_json["required_extensions"]) == 3
        ), "قائمة الإضافات غير مكتملة."
        print("[PASS] 3. تم إنشاؤه وتمرير ملف التهيئة JSON بنجاح.")

        print(
            "\nRESULT: جميع الاختبارات الذاتية تمت بنجاح 100% دون التأثير على النظام."
        )
        return True
    except Exception as e:
        print(f"\nFAILURE: حدث خطأ أثناء الاختبار الذاتي: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="أداة أتمتة وتأهيل Linux لتجربة macOS - Micro-SaaS Core"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="تشغيل الاختبار الذاتي دون تعديل ملفات النظام",
    )
    parser.add_argument(
        "--audit", action="store_true", help="فحص مستوى توافق النظام الحالي"
    )
    parser.add_argument(
        "--generate-profile",
        action="store_true",
        help="توليد ملف التهيئة البرمجية لتجربة macOS",
    )

    args = parser.parse_args()

    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)

    engine = LinuxMacSetupEngine()

    if args.audit:
        result = engine.audit_system()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.generate_profile:
        print(engine.generate_mac_profile())
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
