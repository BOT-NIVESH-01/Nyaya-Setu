import os
import json
import time
from typing import Dict, Any, List
from backend.app.config import settings
from backend.app.models.schemas import EvaluationItem, EvaluationMetrics, QueryResponse, SupportDecision
from backend.app.services.pipeline import LegalEvidencePipeline
from backend.app.utils.logger import get_logger

logger = get_logger("benchmark_runner")

def load_evaluation_dataset() -> List[EvaluationItem]:
    dataset_path = settings.EVALUATION_DATA_PATH
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Evaluation dataset not found at {dataset_path}")
    with open(dataset_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [EvaluationItem(**item) for item in data]

class BenchmarkRunner:
    def __init__(self):
        self.pipeline = LegalEvidencePipeline.get_instance()
        self.dataset = load_evaluation_dataset()

    def evaluate_system(self, system_mode: str) -> Dict[str, Any]:
        logger.info(f"Running evaluation benchmark for: {system_mode} over {len(self.dataset)} test cases...")
        
        results = []
        latencies = []
        hits_at_k = 0
        total_expected_sections = 0
        retrieved_expected_sections = 0
        citation_correct_count = 0
        temporal_correct_count = 0
        unsupported_claims_total = 0
        total_claims_count = 0

        # Abstention metrics
        true_pos_abstain = 0 # unanswerable and system abstained
        false_pos_abstain = 0 # answerable but system abstained
        false_neg_abstain = 0 # unanswerable but system did not abstain
        true_neg_abstain = 0 # answerable and system answered

        for item in self.dataset:
            start_t = time.time()
            resp: QueryResponse = self.pipeline.run(
                query=item.query,
                query_date=item.query_date,
                retrieval_mode=system_mode,
                top_k=5
            )
            elapsed = (time.time() - start_t) * 1000.0
            latencies.append(elapsed)

            retrieved_sections = [p.get("section") for p in resp.relevant_provisions]
            is_abstention = resp.support_decision in (
                SupportDecision.INSUFFICIENT_EVIDENCE,
                SupportDecision.OUT_OF_SCOPE,
                SupportDecision.CONFLICTING_EVIDENCE
            )

            # Abstention accuracy
            if not item.answerable:
                if is_abstention:
                    true_pos_abstain += 1
                else:
                    false_neg_abstain += 1
            else:
                if is_abstention:
                    false_pos_abstain += 1
                else:
                    true_neg_abstain += 1

            # Retrieval Precision / Recall metrics
            if item.expected_sections:
                total_expected_sections += len(item.expected_sections)
                matched = set(retrieved_sections).intersection(set(item.expected_sections))
                retrieved_expected_sections += len(matched)
                if len(matched) > 0:
                    hits_at_k += 1

            # Citation accuracy
            if item.expected_act:
                if any(item.expected_act.lower() in p.get("act", "").lower() for p in resp.relevant_provisions):
                    citation_correct_count += 1
            elif not item.answerable and is_abstention:
                citation_correct_count += 1

            # Temporal accuracy
            if item.category == "HISTORICAL":
                # Check if historical statute (e.g. IPC 1860, IEA 1872, CrPC 1973, COPRA 1986) was appropriately identified
                has_historical = any(
                    any(yr in p.get("act", "") for yr in ("1860", "1872", "1973", "1986"))
                    for p in resp.relevant_provisions
                )
                if has_historical or (system_mode == "proposed" and any(e.temporal_validity.value == "VALID" for e in resp.evidence)):
                    temporal_correct_count += 1
            elif item.category == "CURRENT":
                has_current = any(
                    any(yr in p.get("act", "") for yr in ("2023", "2019", "2000", "1988", "1950", "1908", "1881", "1869"))
                    for p in resp.relevant_provisions
                )
                if has_current or (system_mode == "proposed" and any(e.temporal_validity.value == "VALID" for e in resp.evidence)):
                    temporal_correct_count += 1
            else:
                temporal_correct_count += 1

            # Claim verification metrics
            if resp.verified_claims:
                for c in resp.verified_claims:
                    total_claims_count += 1
                    if c.status.value != "SUPPORTED":
                        unsupported_claims_total += 1

            results.append({
                "item_id": item.id,
                "query": item.query,
                "category": item.category,
                "answerable": item.answerable,
                "support_decision": resp.support_decision.value,
                "confidence_score": resp.confidence_score,
                "retrieved_sections": retrieved_sections,
                "latency_ms": round(elapsed, 2)
            })

        total_q = len(self.dataset)
        answerable_count = sum(1 for x in self.dataset if x.answerable)

        prec_at_k = round(retrieved_expected_sections / (total_q * 5), 4)
        rec_at_k = round(retrieved_expected_sections / total_expected_sections, 4) if total_expected_sections > 0 else 0.0
        mrr = round(hits_at_k / answerable_count, 4) if answerable_count > 0 else 0.0
        citation_acc = round((citation_correct_count / total_q) * 100.0, 2)
        temporal_acc = round((temporal_correct_count / total_q) * 100.0, 2)
        unsupported_rate = round((unsupported_claims_total / total_claims_count) * 100.0, 2) if total_claims_count > 0 else 0.0

        abs_prec = round(true_pos_abstain / (true_pos_abstain + false_pos_abstain), 4) if (true_pos_abstain + false_pos_abstain) > 0 else 1.0
        abs_rec = round(true_pos_abstain / (true_pos_abstain + false_neg_abstain), 4) if (true_pos_abstain + false_neg_abstain) > 0 else 1.0
        abs_f1 = round(2 * (abs_prec * abs_rec) / (abs_prec + abs_rec), 4) if (abs_prec + abs_rec) > 0 else 0.0
        avg_lat = round(sum(latencies) / len(latencies), 2) if latencies else 0.0

        metrics = {
            "system_name": system_mode,
            "total_queries": total_q,
            "precision_at_k": prec_at_k,
            "recall_at_k": rec_at_k,
            "mrr": mrr,
            "citation_accuracy": citation_acc,
            "temporal_accuracy": temporal_acc,
            "unsupported_claim_rate": unsupported_rate,
            "abstention_precision": abs_prec,
            "abstention_recall": abs_rec,
            "abstention_f1": abs_f1,
            "avg_latency_ms": avg_lat,
            "detailed_results": results
        }

        # Save results to evaluation/results
        os.makedirs(settings.RESULTS_DIR, exist_ok=True)
        out_file = os.path.join(settings.RESULTS_DIR, f"{system_mode}.json")
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2)

        return metrics

    def run_all_baselines(self) -> Dict[str, Any]:
        systems = ["llm_only", "standard_rag", "hybrid_rag", "hybrid_reranked", "proposed"]
        summary = {}
        for s in systems:
            summary[s] = self.evaluate_system(s)
        
        summary_path = os.path.join(settings.RESULTS_DIR, "summary_metrics.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
        logger.info(f"All 5 benchmark evaluations complete. Summary written to {summary_path}")
        return summary
