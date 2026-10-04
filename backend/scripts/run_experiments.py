from backend.app.evaluation.benchmark_runner import BenchmarkRunner

if __name__ == "__main__":
    runner = BenchmarkRunner()
    print("Starting benchmark execution for all 5 baseline configurations...")
    summary = runner.run_all_baselines()
    print("\nBenchmark Execution Complete!")
    print(f"Systems evaluated: {list(summary.keys())}")
    for sys_name, res in summary.items():
        print(f"\n--- {sys_name.upper()} ---")
        print(f"Recall@5: {res.get('recall_at_k')}")
        print(f"Citation Accuracy: {res.get('citation_accuracy')}%")
        print(f"Temporal Accuracy: {res.get('temporal_accuracy')}%")
        print(f"Unsupported Claim Rate: {res.get('unsupported_claim_rate')}%")
        print(f"Abstention F1: {res.get('abstention_f1')}")
        print(f"Avg Latency: {res.get('avg_latency_ms')} ms")
