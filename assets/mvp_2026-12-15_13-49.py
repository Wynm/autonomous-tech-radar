import sys
import json
import argparse
import time
from dataclasses import dataclass, asdict
from typing import List, Dict, Any

@dataclass
class TaskStep:
    step_id: int
    action: str
    params: Dict[str, Any]
    status: str = "PENDING"
    result: Any = None

class GeminiAgentEngine:
    """
    نواة محرك الوكيل الذكي الاستباقي (Proactive Agent Engine)
    تقوم بتفكيك المهام المطلوبة وتنفيذ سلسلة العمليات المركبة تلقائياً.
    """
    def __init__(self, api_key: str = "DEFAULT_AGENT_KEY"):
        self.api_key = api_key
        self.history: List[Dict[str, Any]] = []

    def decompose_task(self, prompt: str) -> List[TaskStep]:
        """تحليل النص وتحويله إلى خطوات تنفيذية استباقية"""
        steps = []
        prompt_lower = prompt.lower()
        
        if "analyze" in prompt_lower or "تحليل" in prompt:
            steps.append(TaskStep(1, "FETCH_DATA", {"metric": "user_growth", "range": "30d"}))
            steps.append(TaskStep(2, "RUN_ANALYTICS", {"algorithm": "trend_detection"}))
            steps.append(TaskStep(3, "GENERATE_REPORT", {"format": "summary"}))
        else:
            steps.append(TaskStep(1, "PARSE_INTENT", {"input_text": prompt}))
            steps.append(TaskStep(2, "EXECUTE_WORKFLOW", {"target_system": "automation_node"}))
            
        return steps

    def execute_step(self, step: TaskStep) -> TaskStep:
        """تنفيذ خطوة محددة محاكاة لربط الـ APIs"""
        step.status = "RUNNING"
        try:
            if step.action == "FETCH_DATA":
                step.result = {"status": 200, "records": 1250, "data_point": "positive_growth"}
            elif step.action == "RUN_ANALYTICS":
                step.result = {"score": 94.2, "insight": "نمو مستمر في الأداء التشغيلي"}
            elif step.action == "GENERATE_REPORT":
                step.result = "تم إنشاء التقرير التنفيذي بنجاح وجاهز للتصدير."
            else:
                step.result = f"تمت معالجة الإجراء {step.action} بنجاح."
            step.status = "COMPLETED"
        except Exception as e:
            step.status = "FAILED"
            step.result = str(e)
        return step

    def run_agent(self, prompt: str) -> Dict[str, Any]:
        """تشغيل الوكيل الذكي على المهمة الكاملة"""
        steps = self.decompose_task(prompt)
        executed_chain = []
        
        for step in steps:
            completed_step = self.execute_step(step)
            executed_chain.append(asdict(completed_step))
            
        output = {
            "prompt": prompt,
            "status": "SUCCESS",
            "execution_chain": executed_chain,
            "timestamp": time.time()
        }
        self.history.append(output)
        return output

def run_self_test():
    """اختبار ذاتي شامل للتحقق من سلامة المحرك دون التعديل على النظام"""
    print("بدء الاختبار الذاتي لوكيل الذكاء الاصطناعي...")
    agent = GeminiAgentEngine(api_key="TEST_ENV")
    
    # 1. اختبار تفكيك المهام
    steps = agent.decompose_task("تحليل أداء النظام")
    assert len(steps) == 3, f"فشل تفكيك المهام: المتوقع 3 خطوات، المحقق {len(steps)}"
    print("  [✓] اختبار تفكيك المهام: ناجح")
    
    # 2. اختبار تنفيذ السلسلة البرمجية
    result = agent.run_agent("تحليل أداء النظام")
    assert result["status"] == "SUCCESS", "فشل تنفيذ السلسلة البرمجية"
    assert len(result["execution_chain"]) == 3, "خطأ في طول سلسلة التنفيذ"
    assert result["execution_chain"][0]["status"] == "COMPLETED", "فشل حالة الخطوة"
    print("  [✓] اختبار دورة التنفيذ كاملة: ناجح")
    
    # 3. اختبار الاحتفاظ بالسجل
    assert len(agent.history) == 1, "فشل تسجيل تاريخ العمليات"
    print("  [✓] اختبار سجل العمليات: ناجح")
    
    print("\n[SUCCESS] Self-test passed cleanly.")
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description="محرك الوكيل الذكي الاستباقي (Micro-SaaS Core)")
    parser.add_argument("--self-test", action="store_true", help="تشغيل الاختبار الذاتي والخروج")
    parser.add_argument("--task", type=str, default="تحليل الأداء المالي", help="الوصف النصي للمهمة المراد تنفيذها")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()

    agent = GeminiAgentEngine()
    result = agent.run_agent(args.task)
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
