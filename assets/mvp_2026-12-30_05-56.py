import argparse
import json
import sys
from typing import Dict, List, Any

class SpotifyAITrendAnalyzer:
    """
    مُحرك استخبارات السوق لرصد وتدقيق معدلات تراجع وتماسك جمهور فناني الذكاء الاصطناعي.
    """
    def __init__(self):
        pass

    def calculate_decay_metrics(self, initial_listeners: int, current_listeners: int, period_months: float = 6.0) -> Dict[str, Any]:
        if initial_listeners <= 0:
            raise ValueError("عدد المستمعين الأولي يجب أن يكون أكبر من الصفر.")
            
        drop = initial_listeners - current_listeners
        retention_rate = (current_listeners / initial_listeners) * 100.0
        drop_rate = (drop / initial_listeners) * 100.0
        monthly_churn_rate = drop_rate / period_months if period_months > 0 else 0.0
        
        # تقييم مخاطر المحتوى والجدوى الاستثمارية
        if drop_rate >= 60.0:
            risk_level = "CRITICAL_HYPE_COLLAPSE"
            recommendation = "تجنب الاستثمار أو الترخيص طويل الأجل. انخفاض حاد في تماسك الجمهور."
        elif drop_rate >= 30.0:
            risk_level = "MODERATE_DECAY"
            recommendation = "مراقبة الاستقرار. يُنصح بالاعتماد على التنوع في القوائم التشغيلية."
        else:
            risk_level = "STABLE_ENGAGEMENT"
            recommendation = "محتوى مستقر ومناسب للاستثمار والإدراج طويل الأجل في الكتالوجات."
            
        return {
            "initial_listeners": initial_listeners,
            "current_listeners": current_listeners,
            "net_listener_change": -drop if drop > 0 else abs(drop),
            "retention_rate_pct": round(retention_rate, 2),
            "drop_rate_pct": round(drop_rate, 2),
            "monthly_churn_rate_pct": round(monthly_churn_rate, 2),
            "risk_level": risk_level,
            "recommendation": recommendation
        }

    def analyze_batch(self, artists_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        total_initial = 0
        total_current = 0
        analyzed_artists = []
        
        for item in artists_data:
            metrics = self.calculate_decay_metrics(
                initial_listeners=item["peak_listeners"],
                current_listeners=item["current_listeners"],
                period_months=item.get("period_months", 6.0)
            )
            analyzed_artists.append({
                "artist_name": item["artist_name"],
                "genre": item.get("genre", "AI-Generated Ambient/Lo-Fi"),
                "metrics": metrics
            })
            total_initial += item["peak_listeners"]
            total_current += item["current_listeners"]
            
        overall_drop_rate = ((total_initial - total_current) / total_initial * 100.0) if total_initial > 0 else 0.0
        
        return {
            "summary": {
                "total_artists_analyzed": len(artists_data),
                "aggregate_peak_listeners": total_initial,
                "aggregate_current_listeners": total_current,
                "overall_audience_loss_pct": round(overall_drop_rate, 2)
            },
            "artists": analyzed_artists
        }

def run_self_test():
    print("[TEST] تشغيل حزمة الاختبار الذاتي لـ Spotify AI Trend Analyzer...")
    analyzer = SpotifyAITrendAnalyzer()
    
    # اختبار 1: التحقق من التراجع بنسبة 68% المطابق للاكتشاف
    result = analyzer.calculate_decay_metrics(initial_listeners=1000000, current_listeners=320000, period_months=6.0)
    assert result["drop_rate_pct"] == 68.0, f"Expected 68.0%, got {result['drop_rate_pct']}"
    assert result["retention_rate_pct"] == 32.0, f"Expected 32.0%, got {result['retention_rate_pct']}"
    assert result["risk_level"] == "CRITICAL_HYPE_COLLAPSE", f"Unexpected risk level: {result['risk_level']}"
    
    # اختبار 2: تحليل الدُفعات (Batch Analysis)
    mock_data = [
        {"artist_name": "SynthBeat AI", "peak_listeners": 500000, "current_listeners": 160000, "period_months": 6.0},
        {"artist_name": "ChillBot Wave", "peak_listeners": 300000, "current_listeners": 210000, "period_months": 6.0}
    ]
    batch_res = analyzer.analyze_batch(mock_data)
    assert batch_res["summary"]["total_artists_analyzed"] == 2
    assert batch_res["summary"]["aggregate_peak_listeners"] == 800000
    assert batch_res["summary"]["aggregate_current_listeners"] == 370000
    
    print("[SUCCESS] جميع الاختبارات الذاتية تمت بنجاح وبدون أخطاء!")
    sys.exit(0)

def main():
    parser = argparse.ArgumentParser(description="أداة تحليلات واستخبارات تراجع جمهور فناني الذكاء الاصطناعي")
    parser.add_argument("--self-test", action="store_true", help="تشغيل الاختبار الذاتي للمحرك والتحقق من صحة النتائج")
    parser.add_argument("--initial", type=int, help="عدد المستمعين الشهري في الذروة")
    parser.add_argument("--current", type=int, help="عدد المستمعين الشهري الحالي")
    parser.add_argument("--months", type=float, default=6.0, help="الفترة الزمنية بالأشهر (الافتراضي: 6)")
    
    args = parser.parse_args()
    
    if args.self_test:
        run_self_test()
        
    if args.initial and args.current:
        analyzer = SpotifyAITrendAnalyzer()
        res = analyzer.calculate_decay_metrics(args.initial, args.current, args.months)
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        # عرض تقرير توضيحي عيني عند التشغيل المباشر
        analyzer = SpotifyAITrendAnalyzer()
        sample_batch = [
            {"artist_name": "Lofi AI Beats", "peak_listeners": 1200000, "current_listeners": 384000, "period_months": 6.0},
            {"artist_name": "Ambient Bot One", "peak_listeners": 800000, "current_listeners": 560000, "period_months": 6.0}
        ]
        res = analyzer.analyze_batch(sample_batch)
        print("=== تقرير تحليلي عيني لبيانات السوق ===")
        print(json.dumps(res, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
