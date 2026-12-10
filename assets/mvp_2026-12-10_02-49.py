import argparse
import datetime
import json
import re
import sys
from typing import Dict, List, Any

class DisputeAnalyzer:
    """
    نواة محرك تقييم النزاعات القضائية الصغرى وتحليل قوة الأدلة.
    يعتمد على قواعد الاستدلال لحساب نسبة نجاح القضية وإنشاء وثيقة المطالبة.
    """
    
    EVIDENCE_WEIGHTS = {
        "written_contract": 35,
        "receipt_or_invoice": 25,
        "bank_statement": 20,
        "written_communication": 15,  # إيميلات أو محادثات نصية
        "photo_proof": 10,
        "verbal_witness": 5
    }

    def __init__(self, case_data: Dict[str, Any]):
        self.case_data = case_data

    def evaluate_case(self) -> Dict[str, Any]:
        claim_amount = float(self.case_data.get("claim_amount", 0.0))
        evidences = self.case_data.get("evidences", [])
        arguments = self.case_data.get("arguments", [])
        
        total_score = 0.0
        found_types = set()
        
        for item in evidences:
            e_type = item.get("type", "").lower()
            if e_type in self.EVIDENCE_WEIGHTS:
                if e_type not in found_types:
                    total_score += self.EVIDENCE_WEIGHTS[e_type]
                    found_types.add(e_type)
                else:
                    total_score += self.EVIDENCE_WEIGHTS[e_type] * 0.2

        arg_bonus = min(len(arguments) * 5, 15)
        total_score += arg_bonus
        
        deductions = []
        if "written_contract" not in found_types and "receipt_or_invoice" not in found_types:
            total_score -= 20
            deductions.append("غياب اتفاقية مكتوبة أو إثبات دفع رسمي (إيصال/فاتورة).")
        
        if claim_amount > 10000:
            deductions.append("مبلغ المطالبة قد يتجاوز الحد الأقصى للمحاكم الصغرى في بعض القوانين.")
            
        final_score = max(5.0, min(95.0, total_score))
        
        if final_score >= 70:
            rating = "قضية قوية جداً (Strong Case)"
            recommendation = "إرسال خطاب مطالبة رسمي فوراً، احتمال التسوية المباشرة مرتفع."
        elif final_score >= 45:
            rating = "قضية متوسطة (Moderate Case)"
            recommendation = "جمع المزيد من أدلة التواصل المكتوب أو الفواتير قبل البدء بالإجراءات."
        else:
            rating = "قضية ضعيفة (Weak Case)"
            recommendation = "مخاطرة عالية. يفضل الحصول على إقرار مباشر أو إعادة استكمال المستندات."

        return {
            "case_id": self.case_data.get("case_id", "N/A"),
            "claimant": self.case_data.get("claimant", "المشتكي"),
            "respondent": self.case_data.get("respondent", "المدعى عليه"),
            "claim_amount": claim_amount,
            "win_probability_percent": round(final_score, 1),
            "rating": rating,
            "recommendation": recommendation,
            "identified_risks": deductions,
            "evidence_count": len(evidences)
        }

    def generate_demand_letter(self) -> str:
        res = self.evaluate_case()
        date_str = datetime.date.today().strftime("%Y-%m-%d")
        
        letter = f"""
================================================================================
                           إخطار ومطالبة رسمية بالسداد
================================================================================
التاريخ: {date_str}
من: {res['claimant']}
إلى: {res['respondent']}

الموضوع: إخطار سداد مستحقات مالية بقيمة ${res['claim_amount']:,.2f}

نحيطكم علماً بأنه قد ترتب ذمتكم المالية بمبلغ قدره (${res['claim_amount']:,.2f}) لصالح {res['claimant']}.

لقد تم حصر وتمحيص عدد ({res['evidence_count']}) أدلة ومستندات مؤيدة لهذه المطالبة، تشمل الوثائق
والسجلات المالية والتواصل المباشر.

يرجى التواصل لإنهاء السداد خلال (14) يوماً من تاريخ هذا الإخطار، وتفادي الانتقال إلى 
المحاكم المختصة وما يترتب على ذلك من رسوم ومصاريف إضافية.

التوقيع:
{res['claimant']}
(تم إنشاؤه آلياً بواسطة محرك SmallClaims AI Engine)
================================================================================
"""
        return letter.strip()


def run_self_test() -> bool:
    print("[SELF-TEST MODE] جاري تشغيل اختبارات التحقق الذاتي...")
    
    mock_case = {
        "case_id": "TEST-CLAIM-99",
        "claimant": "شركة الأمل للتوريدات",
        "respondent": "مؤسسة البناء الحديث",
        "claim_amount": 4500.00,
        "evidences": [
            {"type": "written_contract", "description": "عقد توريد مواد بناء"},
            {"type": "receipt_or_invoice", "description": "فاتورة رقم 8821"},
            {"type": "written_communication", "description": "محادثات بريد إلكتروني تفيد بالاستلام"}
        ],
        "arguments": [
            "تأخر المدعى عليه عن السداد لمدة تتجاوز 90 يوماً من تاريخ الاستلام.",
            "عدم تقديم أي اعتراض رسمي على جودة البضائع الموردة."
        ]
    }
    
    try:
        analyzer = DisputeAnalyzer(mock_case)
        result = analyzer.evaluate_case()
        letter = analyzer.generate_demand_letter()
        
        assert result["case_id"] == "TEST-CLAIM-99", "فشل: رقم القضية غير مطابق"
        assert result["win_probability_percent"] > 60.0, "فشل: خطأ في حساب نسبة النجاح"
        assert "شركة الأمل للتوريدات" in letter, "فشل: توليد خطابات المطالبة"
        
        print("\n--- مخرجات تحليل القضية ---")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        print("\n--- معاينة خطاب المطالبة الرسمية ---")
        print(letter[:350] + "\n... [تم الاقتصاص لغرض الاختبار]")
        print("\n[SUCCESS] اكتمل الاختبار الذاتي بنجاح دون أي خطأ.")
        return True
    except Exception as e:
        print(f"\n[FAILURE] فشل الاختبار الذاتي: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(description="محرك تقييم النزاعات والمطالبات المالية (MVP)")
    parser.add_argument("--self-test", action="store_true", help="تشغيل الاختبار الذاتي المستقل")
    parser.add_argument("--input", type=str, help="مسار ملف JSON يحتوي على بيانات القضية")
    
    args = parser.parse_args()
    
    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)
        
    if args.input:
        try:
            with open(args.input, 'r', encoding='utf-8') as f:
                data = json.load(f)
            engine = DisputeAnalyzer(data)
            print(json.dumps(engine.evaluate_case(), indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"حدث خطأ أثناء معالجة الملف: {e}")
            sys.exit(1)
    else:
        print("لم يتم تقديم مدخلات. استخدم المعامل --self-test للاختبار الفوري، أو --input <file.json> لتحليل قضية.")


if __name__ == "__main__":
    main()
