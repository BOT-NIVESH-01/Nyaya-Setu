import os
import sys
import json

base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, base_dir)

from backend.app.evaluation.benchmark_runner import BenchmarkRunner

def main():
    runner = BenchmarkRunner()
    print("Running Full Comparative Empirical Evaluation of 5 Systems...")
    summary = runner.run_all_baselines()
    
    print("\n=========================================================================================")
    print("                       5-WAY LEGAL RETRIEVAL BENCHMARK COMPARISON                       ")
    print("=========================================================================================")
    header = f"{'SYSTEM':<18} | {'REC@5':<8} | {'MRR':<8} | {'CIT.ACC':<9} | {'TEMP.ACC':<9} | {'UNSUPP%':<8} | {'ABS.F1':<8} | {'LATENCY':<10}"
    print(header)
    print("-" * len(header))
    for s, d in summary.items():
        print(f"{s:<18} | {d.get('recall_at_k',0):<8.2f} | {d.get('mrr',0):<8.2f} | {d.get('citation_accuracy',0):<8.1f}% | {d.get('temporal_accuracy',0):<8.1f}% | {d.get('unsupported_claim_rate',0):<7.1f}% | {d.get('abstention_f1',0):<8.2f} | {d.get('avg_latency_ms',0):<7.1f}ms")
    print("=========================================================================================\n")

if __name__ == "__main__":
    main()
