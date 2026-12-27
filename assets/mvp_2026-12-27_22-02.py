import sys
import json
import urllib.request
import statistics

def fetch_market_data():
    # محاكاة لجلب بيانات استهلاك تقنيات EUV وسوق الرقائق بناءً على تقارير Epoch AI
    # في النسخة الإنتاجية، يمكن ربطها بمصادر بيانات حية عبر الإنترنت
    data = {
        "year_2023_euv_share": 1.0,
        "current_euv_share": 7.5,
        "growth_rate_pct": 650.0,
        "market_status": "High Demand / Supply Constraint",
        "nvidia_impact_score": 9.2
    }
    return data

def analyze_supply_chain(data):
    shares = [data["year_2023_euv_share"], data["current_euv_share"]]
    avg_share = statistics.mean(shares)
    
    recommendation = "BUY_HOLD" if data["current_euv_share"] > 5.0 else "WATCH"
    
    report = {
        "analysis": "Nvidia EUV Capacity Consumption Analysis",
        "average_share": avg_share,
        "recommendation": recommendation,
        "alert": "Critical supply threshold reached!" if data["current_euv_share"] > 6.0 else "Stable"
    }
    return report

def run_self_test():
    print("Running self-test for Nvidia EUV Market Intelligence MVP...")
    sample_data = fetch_market_data()
    assert sample_data["current_euv_share"] > 0, "Invalid EUV share data"
    
    result = analyze_supply_chain(sample_data)
    assert "recommendation" in result, "Analysis failed to produce recommendation"
    
    print("SELF-TEST PASSED SUCCESSFULLY!")
    print(json.dumps(result, indent=2))
    return 0

def main():
    if "--self-test" in sys.argv:
        sys.exit(run_self_test())
    
    data = fetch_market_data()
    report = analyze_supply_chain(data)
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
