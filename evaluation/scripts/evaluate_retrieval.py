import os
import sys
import json

base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, base_dir)

from backend.app.evaluation.benchmark_runner import BenchmarkRunner

def main():
    runner = BenchmarkRunner()
    print("Evaluating Retrieval Across All Baselines...")
    summary = runner.run_all_baselines()
    print("\n================== RETRIEVAL PERFORMANCE SUMMARY ==================")
    print(f"{'SYSTEM':<20} | {'RECALL@5':<10} | {'MRR':<10} | {'LATENCY (ms)':<12}")
    print("-" * 60)
    for sys_name, data in summary.items():
        print(f"{sys_name:<20} | {data.get('recall_at_k', 0):<10.3f} | {data.get('mrr', 0):<10.3f} | {data.get('avg_latency_ms', 0):<12.2f}")

if __name__ == "__main__":
    main()
