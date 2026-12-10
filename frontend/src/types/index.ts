export type LegalStatus = 'IN_FORCE' | 'SUPERSEDED' | 'REPEALED' | 'AMENDED';
export type TemporalValidity = 'VALID' | 'SUPERSEDED' | 'PRE_ENACTMENT' | 'POST_REPEAL' | 'UNDETERMINED';
export type ClaimStatus = 'SUPPORTED' | 'CONTRADICTED' | 'UNKNOWN';
export type SupportDecision = 'SUPPORTED' | 'PARTIALLY_SUPPORTED' | 'INSUFFICIENT_EVIDENCE' | 'CONFLICTING_EVIDENCE' | 'OUT_OF_SCOPE';

export interface LegalDocumentChunk {
  document_id: string;
  act_name: string;
  act_code: string;
  chapter?: string;
  section: string;
  subsection?: string;
  title: string;
  text: string;
  source: string;
  source_url: string;
  version: string;
  effective_from?: string;
  effective_to?: string;
  status: LegalStatus;
  superseded_by?: string;
  amendment_information?: string;
}

export interface ScoredEvidence {
  document: LegalDocumentChunk;
  bm25_score?: number;
  vector_score?: number;
  hybrid_score?: number;
  rerank_score?: number;
  temporal_validity: TemporalValidity;
  temporal_note?: string;
}

export interface AtomicClaim {
  claim: string;
  evidence_ids: string[];
  status: ClaimStatus;
  score: number;
  explanation?: string;
}

export interface RelevantProvision {
  act: string;
  act_code?: string;
  section: string;
  title?: string;
  temporal_validity?: string;
  temporal_note?: string;
  source_url?: string;
}

export interface QueryResponse {
  query_id: string;
  query: string;
  query_date?: string;
  answer: string;
  support_decision: SupportDecision;
  confidence_score: number;
  abstention_reason?: string;
  relevant_provisions: RelevantProvision[];
  evidence: ScoredEvidence[];
  case_precedents?: ScoredEvidence[];
  verified_claims: AtomicClaim[];
  system_mode: string;
  latency_ms: number;
  active_provider?: string;
  active_model?: string;
  disclaimer: string;
}

export interface SearchResponse {
  query: string;
  total_results: number;
  results: ScoredEvidence[];
  latency_ms: number;
}

export interface ActSource {
  act_code: string;
  sections_count: number;
  status: string;
  version: string;
  effective_from?: string;
  effective_to?: string;
  source: string;
  source_url: string;
}

export interface SourcesResponse {
  total_documents: number;
  acts: ActSource[];
}

export interface LLMStatus {
  ollama_online: boolean;
  ollama_url: string;
  available_models: string[];
  has_nyaya: boolean;
  active_provider: string;
  active_model: string;
  groq_available: boolean;
  recommended_pull_command: string;
}

export interface SystemEvaluationMetrics {
  system_name: string;
  total_queries: number;
  precision_at_k: number;
  recall_at_k: number;
  mrr: number;
  citation_accuracy: number;
  temporal_accuracy: number;
  unsupported_claim_rate: number;
  abstention_precision: number;
  abstention_recall: number;
  abstention_f1: number;
  avg_latency_ms: number;
  detailed_results?: any[];
}


export interface ChatMessage {
  id?: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp?: string;
  citations?: RelevantProvision[];
  evidence?: ScoredEvidence[];
  case_precedents?: ScoredEvidence[];
  provider?: string;
  model?: string;
  latency_ms?: number;
}

export interface ChatRequest {
  messages: { role: string; content: string }[];
  top_k?: number;
  model_name?: string;
}

export interface ChatResponse {
  reply: string;
  citations: RelevantProvision[];
  evidence: ScoredEvidence[];
  case_precedents?: ScoredEvidence[];
  provider: string;
  model: string;
  latency_ms: number;
  disclaimer: string;
}
