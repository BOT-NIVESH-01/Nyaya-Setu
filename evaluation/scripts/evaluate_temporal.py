import os
import sys
import json

base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, base_dir)

from backend.app.evaluation.benchmark_runner import BenchmarkRunner

def main():
    runner = BenchmarkRunner()
    print("Evaluating Temporal Validity Auditing...")
    summary = runner.run_all_baselines()
    print("\n================== TEMPORAL ACCURACY SUMMARY ==================")
    print(f"{'SYSTEM':<20} | {'TEMPORAL ACCURACY (%)':<25}")
    print("-" * 50)
    for sys_name, data in summary.items():
        print(f"{sys_name:<20} | {data.get('temporal_accuracy', 0):<25.1f}")

if __name__ == "__main__":
    main()
