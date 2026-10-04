import os
import sys
import json

base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, base_dir)

from backend.app.evaluation.benchmark_runner import BenchmarkRunner

def main():
    runner = BenchmarkRunner()
    print("Evaluating Controlled Abstention on Adversarial/Unanswerable Queries...")
    summary = runner.run_all_baselines()
    print("\n================== CONTROLLED ABSTENTION METRICS ==================")
    print(f"{'SYSTEM':<20} | {'PRECISION':<12} | {'RECALL':<12} | {'F1-SCORE':<12}")
    print("-" * 60)
    for sys_name, data in summary.items():
        print(f"{sys_name:<20} | {data.get('abstention_precision', 0):<12.3f} | {data.get('abstention_recall', 0):<12.3f} | {data.get('abstention_f1', 0):<12.3f}")

if __name__ == "__main__":
    main()
