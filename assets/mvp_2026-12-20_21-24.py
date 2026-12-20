import sys
import json
import time

class RiskManagerRuntime:
    """
    بيئة تشغيل محلية مصغرة تفصل بين حتمية إدارة المخاطر وقرارات الذكاء الاصطناعي.
    تطبق قواعد صارمة لرفض أي أمر تداول يتجاوز الحد الآمن للخسارة.
    """
    def __init__(self, max_loss_limit=50.0):
        self.max_loss_limit = max_loss_limit
        self.trade_log = []

    def evaluate_ai_decision(self, decision_json):
        try:
            data = json.loads(decision_json)
            amount = float(data.get("amount", 0))
            potential_loss = float(data.get("potential_loss", 0))
            
            # قاعدة صارمة حتمية (Hard-coded safety rule)
            if potential_loss > self.max_loss_limit:
                return {
                    "status": "REJECTED",
                    "reason": f"Potential loss {potential_loss} exceeds hard limit {self.max_loss_limit}"
                }
            
            if amount <= 0:
                return {"status": "REJECTED", "reason": "Invalid trade amount"}

            # قبول الأمر إذا اجتاز حدود المخاطر
            self.trade_log.append(data)
            return {"status": "APPROVED", "executed_at": time.time()}
            
        except Exception as e:
            return {"status": "ERROR", "reason": str(e)}

    def run_self_test(self):
        print("Running RiskManagerRuntime self-test...")
        
        # اختبار أمر آمن
        safe_decision = json.dumps({"amount": 100, "potential_loss": 20.0})
        res1 = self.evaluate_ai_decision(safe_decision)
        assert res1["status"] == "APPROVED", f"Safe trade failed: {res1}"
        
        # اختبار أمر خطير يجب رفضه تلقائياً
        risky_decision = json.dumps({"amount": 1000, "potential_loss": 150.0})
        res2 = self.evaluate_ai_decision(risky_decision)
        assert res2["status"] == "REJECTED", f"Risky trade was not rejected: {res2}"
        
        print("SELF-TEST PASSED SUCCESSFULLY!")
        return True

if __name__ == "__main__":
    runtime = RiskManagerRuntime(max_loss_limit=50.0)
    
    # التحقق من تشغيل الاختبار الذاتي عبر المعامل --self-test
    if "--self-test" in sys.argv:
        success = runtime.run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("Naton1/printer Runtime Core initialized. Use --self-test to execute tests.")
