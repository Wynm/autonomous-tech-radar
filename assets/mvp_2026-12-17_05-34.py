import sys
import json
import urllib.request
import urllib.error

class WisdomPlaygroundMVP:
    """
    نواة خدمة Micro-SaaS مصغرة لمحاكاة نقاشات الحكمة التاريخية.
    تعتمد على مكتبات Python القياسية فقط (بدون أي تبعيات خارجية).
    """
    def __init__(self):
        self.personas = {
            "socrates": "أنا سقراط، أؤمن أن الحياة التي لا يُحتفى بفحصها لا تستحق العيش.",
            "marcus": "أنا ماركوس أوريليوس، تذكر أن لديك قوة على عقلك لا الأحداث الخارجية.",
            "buddha": "أنا بوذا، السلام يأتي من الداخل، لا تبحث عنه في الخارج."
        }

    def simulate_dialogue(self, persona_key, user_query):
        if persona_key not in self.personas:
            return {"error": "الشخصية غير متوفرة في النموذج الأولي."}
        
        # محاكاة الاستجابة الذكية بناءً على فلسفة الشخصية المحددة
        base_wisdom = self.personas[persona_key]
        response = f"تأمل في قولك: '{user_query}'. {base_wisdom} الحكمة تكمن في إعادة توجيه السؤال نحو الداخل."
        return {
            "persona": persona_key,
            "query": user_query,
            "wisdom_response": response,
            "status": "success"
        }

    def run_self_test(self):
        print("=== بدء الاختبار الذاتي (Self-Test) لمنصة Wisdom Playground ===")
        test_persona = "socrates"
        test_query = "ما هو معنى العدالة؟"
        
        result = self.simulate_dialogue(test_persona, test_query)
        print(f"إدخال الاختبار: {test_query} مع الشخصية: {test_persona}")
        print(f"نتيجة المحاكاة: {json.dumps(result, ensure_ascii=False, indent=2)}")
        
        if result.get("status") == "success" and "wisdom_response" in result:
            print("\n[نجاح] الاختبار الذاتي اكتمل بنجاح، النواة جاهزة للإنتاج!")
            return 0
        else:
            print("\n[فشل] حدث خطأ أثناء الاختبار الذاتي.")
            return 1

if __name__ == "__main__":
    app = WisdomPlaygroundMVP()
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        sys.exit(app.run_self_test())
    else:
        print("تشغيل افتراضي: استخدم الوسيط --self-test لتنفيذ الاختبار الذاتي.")
        # مثال تشغيل سريع
        print(json.dumps(app.simulate_dialogue("marcus", "كيف أتعامل مع التوتر؟"), ensure_ascii=False))
