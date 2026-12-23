import re
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
from enum import Enum

_ISO_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_VALID_RETRIEVAL_MODES = {"proposed", "hybrid_reranked", "hybrid_rag", "standard_rag", "llm_only"}
_VALID_SEARCH_MODES = {"bm25", "vector", "hybrid", "reranked"}
_VALID_SEARCH_SCOPES = {"all", "statutes", "case_law"}
_VALID_CHAT_ROLES = {"user", "assistant", "system"}


def _clean_text(value: str, min_len: int, field_name: str) -> str:
    """Strip surrounding whitespace and enforce minimum length on text inputs."""
    cleaned = value.strip()
    if len(cleaned) < min_len:
        raise ValueError(f"{field_name} must contain at least {min_len} non-whitespace characters.")
    return cleaned


def _validate_iso_date(value: Optional[str]) -> Optional[str]:
    """Validate optional YYYY-MM-DD calendar date string; treat blank string as None."""
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if not _ISO_DATE_PATTERN.match(cleaned):
        raise ValueError("query_date must use strict YYYY-MM-DD format.")
    try:
        datetime.strptime(cleaned, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(f"query_date is not a valid calendar date: {cleaned}") from exc
    return cleaned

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
    query: str = Field(..., min_length=3, max_length=2000)
    query_date: Optional[str] = None
    retrieval_mode: Optional[str] = "proposed"
    top_k: Optional[int] = Field(default=5, ge=1, le=25)
    llm_provider: Optional[str] = None # ollama | groq | fallback
    model_name: Optional[str] = None

    @field_validator("query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        return _clean_text(v, 3, "query")

    @field_validator("query_date")
    @classmethod
    def validate_query_date(cls, v: Optional[str]) -> Optional[str]:
        return _validate_iso_date(v)

    @field_validator("retrieval_mode")
    @classmethod
    def validate_retrieval_mode(cls, v: Optional[str]) -> str:
        mode = (v or "proposed").strip().lower()
        if mode not in _VALID_RETRIEVAL_MODES:
            raise ValueError(f"retrieval_mode must be one of {sorted(_VALID_RETRIEVAL_MODES)}.")
        return mode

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
    query: str = Field(..., min_length=2, max_length=1000)
    top_k: Optional[int] = Field(default=10, ge=1, le=25)
    mode: Optional[str] = "hybrid"
    scope: Optional[str] = "all"  # "all" | "statutes" | "case_law"

    @field_validator("query")
    @classmethod
    def validate_search_query(cls, v: str) -> str:
        return _clean_text(v, 2, "query")

    @field_validator("mode")
    @classmethod
    def validate_mode(cls, v: Optional[str]) -> str:
        mode = (v or "hybrid").strip().lower()
        if mode not in _VALID_SEARCH_MODES:
            raise ValueError(f"mode must be one of {sorted(_VALID_SEARCH_MODES)}.")
        return mode

    @field_validator("scope")
    @classmethod
    def validate_scope(cls, v: Optional[str]) -> str:
        scope = (v or "all").strip().lower()
        if scope not in _VALID_SEARCH_SCOPES:
            raise ValueError(f"scope must be one of {sorted(_VALID_SEARCH_SCOPES)}.")
        return scope

class SearchResponse(BaseModel):
    query: str
    total_results: int
    results: List[ScoredEvidence]
    latency_ms: float

class VerificationRequest(BaseModel):
    claims: List[str] = Field(..., min_length=1)
    evidence_texts: List[str] = Field(..., min_length=1)

    @field_validator("claims", "evidence_texts")
    @classmethod
    def validate_non_empty_items(cls, items: List[str]) -> List[str]:
        cleaned = [item.strip() for item in items if item and item.strip()]
        if not cleaned:
            raise ValueError("List must contain at least one non-empty string.")
        return cleaned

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
    content: str = Field(..., min_length=1, max_length=4000)
    timestamp: Optional[str] = None

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        role = v.strip().lower()
        if role not in _VALID_CHAT_ROLES:
            raise ValueError(f"role must be one of {sorted(_VALID_CHAT_ROLES)}.")
        return role

    @field_validator("content")
    @classmethod
    def validate_content(cls, v: str) -> str:
        return _clean_text(v, 1, "content")

class ChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(..., min_length=1)
    top_k: Optional[int] = Field(default=4, ge=1, le=25)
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
