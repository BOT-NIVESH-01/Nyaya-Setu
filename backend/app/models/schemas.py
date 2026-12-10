from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class LegalStatus(str, Enum):
    IN_FORCE = "IN_FORCE"
    SUPERSEDED = "SUPERSEDED"
    REPEALED = "REPEALED"
    AMENDED = "AMENDED"

class TemporalValidity(str, Enum):
    VALID = "VALID"
    SUPERSEDED = "SUPERSEDED"
    PRE_ENACTMENT = "PRE_ENACTMENT"
    POST_REPEAL = "POST_REPEAL"
    UNDETERMINED = "UNDETERMINED"

class ClaimStatus(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    UNKNOWN = "UNKNOWN"

class SupportDecision(str, Enum):
    SUPPORTED = "SUPPORTED"
    PARTIALLY_SUPPORTED = "PARTIALLY_SUPPORTED"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    CONFLICTING_EVIDENCE = "CONFLICTING_EVIDENCE"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"

class LegalDocumentChunk(BaseModel):
    document_id: str
    act_name: str
    act_code: str
    chapter: Optional[str] = None
    section: str
    subsection: Optional[str] = None
    title: str
    text: str
    source: str
    source_url: str
    version: str
    effective_from: Optional[str] = None
    effective_to: Optional[str] = None
    status: LegalStatus = LegalStatus.IN_FORCE
    superseded_by: Optional[str] = None
    amendment_information: Optional[str] = None

class ScoredEvidence(BaseModel):
    document: LegalDocumentChunk
    bm25_score: Optional[float] = 0.0
    vector_score: Optional[float] = 0.0
    hybrid_score: Optional[float] = 0.0
    rerank_score: Optional[float] = 0.0
    temporal_validity: TemporalValidity = TemporalValidity.UNDETERMINED
    temporal_note: Optional[str] = None

class QueryRequest(BaseModel):
    query: str
    query_date: Optional[str] = None
    retrieval_mode: Optional[str] = "proposed"
    top_k: Optional[int] = 5
    llm_provider: Optional[str] = None # ollama | groq | fallback
    model_name: Optional[str] = None

class AtomicClaim(BaseModel):
    claim: str
    evidence_ids: List[str] = []
    status: ClaimStatus = ClaimStatus.UNKNOWN
    score: float = 0.0
    explanation: Optional[str] = None

class QueryResponse(BaseModel):
    query_id: str
    query: str
    query_date: Optional[str] = None
    answer: str
    support_decision: SupportDecision
    confidence_score: float
    abstention_reason: Optional[str] = None
    relevant_provisions: List[Dict[str, Any]] = []
    evidence: List[ScoredEvidence] = []
    case_precedents: List[ScoredEvidence] = []
    verified_claims: List[AtomicClaim] = []
    system_mode: str
    latency_ms: float
    active_provider: Optional[str] = "ollama"
    active_model: Optional[str] = "nyaya-3b-v3"
    disclaimer: str = "This system provides legal information and research assistance and does not replace qualified legal advice."

class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 10
    mode: Optional[str] = "hybrid"
    scope: Optional[str] = "all"  # "all" | "statutes" | "case_law"

class SearchResponse(BaseModel):
    query: str
    total_results: int
    results: List[ScoredEvidence]
    latency_ms: float

class VerificationRequest(BaseModel):
    claims: List[str]
    evidence_texts: List[str]

class VerificationResponse(BaseModel):
    verified_claims: List[AtomicClaim]
    overall_support_score: float
    support_decision: SupportDecision

class LLMStatusResponse(BaseModel):
    ollama_online: bool
    ollama_url: str
    available_models: List[str] = []
    has_nyaya: bool
    active_provider: str
    active_model: str
    groq_available: bool
    recommended_pull_command: str

class EvaluationItem(BaseModel):
    id: str
    query: str
    category: str
    query_date: Optional[str] = None
    expected_act: Optional[str] = None
    expected_sections: List[str] = []
    supporting_evidence: List[str] = []
    answerable: bool = True
    difficulty: str = "MEDIUM"
    notes: Optional[str] = None

class EvaluationMetrics(BaseModel):
    system_name: str
    total_queries: int
    precision_at_k: float
    recall_at_k: float
    mrr: float
    citation_accuracy: float
    temporal_accuracy: float
    unsupported_claim_rate: float
    abstention_precision: float
    abstention_recall: float
    abstention_f1: float
    avg_latency_ms: float


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant" | "system"
    content: str
    timestamp: Optional[str] = None

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    top_k: Optional[int] = 4
    model_name: Optional[str] = None

class ChatResponse(BaseModel):
    reply: str
    citations: List[Dict[str, Any]] = []
    evidence: List[ScoredEvidence] = []
    case_precedents: List[ScoredEvidence] = []
    provider: str = "groq"
    model: str = "qwen/qwen3.8-27b"
    latency_ms: float
    disclaimer: str = "This response is generated using official Indian statutory data for educational and research purposes and does not substitute qualified legal counsel."
