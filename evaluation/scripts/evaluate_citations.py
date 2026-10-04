import os
import sys
import json

base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, base_dir)

from backend.app.evaluation.benchmark_runner import BenchmarkRunner

def main():
    runner = BenchmarkRunner()
    print("Evaluating Legal Citation Accuracy and Grounding...")
    summary = runner.run_all_baselines()
    print("\n================== CITATION & UNSUPPORTED CLAIMS ==================")
    print(f"{'SYSTEM':<20} | {'CITATION ACC (%)':<18} | {'UNSUPPORTED CLAIMS (%)':<22}")
    print("-" * 65)
    for sys_name, data in summary.items():
        print(f"{sys_name:<20} | {data.get('citation_accuracy', 0):<18.1f} | {data.get('unsupported_claim_rate', 0):<22.1f}")

if __name__ == "__main__":
    main()
