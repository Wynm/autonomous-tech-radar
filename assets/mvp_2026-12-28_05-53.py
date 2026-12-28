import sys
import math

class MuonAngleSchedulerSimulator:
    """
    محاكاة خوارزمية لتحسين زوايا التحديث (Angle-Scheduled Muon) 
    لتقييم كفاءة التحديثات في النماذج العصبية دون الحاجة لمكتبات خارجية.
    """
    def __init__(self, total_steps=100, initial_angle=math.pi / 4):
        self.total_steps = total_steps
        self.initial_angle = initial_angle

    def compute_schedule(self):
        schedule = []
        for step in range(self.total_steps):
            # محاكاة جدولة الزاوية بمرور الخطوات الزمنية لتجنب ضمور التحديث الضمني
            decay_factor = 1.0 - (step / self.total_steps)
            current_angle = self.initial_angle * decay_factor
            effective_update = math.cos(current_angle)
            schedule.append((step, round(current_angle, 4), round(effective_update, 4)))
        return schedule

    def run_self_test(self):
        try:
            results = self.compute_schedule()
            assert len(results) == self.total_steps, "خطأ في عدد خطوات الجدولة"
            assert results[0][2] < results[-1][2], "خطأ في اتجاه اضمحلال التحديث"
            print("SELF_TEST_PASSED: Muon Angle Scheduler Simulator is working correctly.")
            return True
        except Exception as e:
            print(f"SELF_TEST_FAILED: {e}")
            return False

if __name__ == "__main__":
    simulator = MuonAngleSchedulerSimulator(total_steps=10)
    
    if "--self-test" in sys.argv:
        success = simulator.run_self_test()
        sys.exit(0 if success else 1)
    else:
        print("Running default simulation steps:")
        for step, angle, update in simulator.compute_schedule():
            print(f"Step {step}: Angle={angle}, Effective Update={update}")
