import re
from datetime import datetime
from typing import Optional, Tuple, List
from backend.app.models.schemas import LegalDocumentChunk, TemporalValidity, ScoredEvidence
from backend.app.utils.logger import get_logger

logger = get_logger("temporal_validator")

class TemporalValidator:
    @staticmethod
    def extract_query_date(query: str, explicit_date: Optional[str] = None) -> Optional[datetime]:
        if explicit_date:
            try:
                return datetime.strptime(explicit_date.strip(), "%Y-%m-%d")
            except ValueError:
                pass
        
        iso_match = re.search(r'\b(19\d\d|20\d\d)-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])\b', query)
        if iso_match:
            try:
                return datetime.strptime(iso_match.group(0), "%Y-%m-%d")
            except ValueError:
                pass
        
        dmy_match = re.search(r'\b([0-3]?\d)\s+(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(19\d\d|20\d\d)\b', query, re.IGNORECASE)
        if dmy_match:
            day, month_str, year = dmy_match.group(1), dmy_match.group(2).lower()[:3], dmy_match.group(3)
            months = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
            try:
                return datetime(int(year), months[month_str], int(day))
            except Exception:
                pass

        year_match = re.search(r'\b(?:in|year|during|circa)?\s*(19\d\d|20\d\d)\b', query, re.IGNORECASE)
        if year_match:
            try:
                return datetime(int(year_match.group(1)), 7, 1)
            except Exception:
                pass
                
        return None

    @classmethod
    def validate_provision(
        cls,
        document: LegalDocumentChunk,
        query_date: Optional[datetime]
    ) -> Tuple[TemporalValidity, str]:
        if not query_date:
            if document.status == "IN_FORCE":
                return (
                    TemporalValidity.VALID,
                    "Currently applicable law (no historical query date specified)."
                )
            else:
                return (
                    TemporalValidity.SUPERSEDED,
                    f"Warning: Provision is {document.status}. Contemporary applicable law should be consulted."
                )

        if not document.effective_from and not document.effective_to:
            return (
                TemporalValidity.UNDETERMINED,
                "Temporal applicability could not be verified from the available source metadata."
            )

        eff_from = datetime.strptime(document.effective_from, "%Y-%m-%d") if document.effective_from else datetime.min
        eff_to = datetime.strptime(document.effective_to, "%Y-%m-%d") if document.effective_to else datetime.max

        q_str = query_date.strftime("%Y-%m-%d")

        if query_date < eff_from:
            return (
                TemporalValidity.PRE_ENACTMENT,
                f"Incident date ({q_str}) precedes statute enactment ({document.effective_from})."
            )
        elif query_date > eff_to:
            return (
                TemporalValidity.SUPERSEDED,
                f"Incident date ({q_str}) occurred after repeal/amendment ({document.effective_to}). {document.amendment_information or ''}"
            )
        else:
            return (
                TemporalValidity.VALID,
                f"Legally valid and in force on incident date ({q_str})."
            )

    @classmethod
    def filter_and_rank_evidence(
        cls,
        evidence: List[ScoredEvidence],
        query: str,
        explicit_date: Optional[str] = None
    ) -> Tuple[List[ScoredEvidence], Optional[str]]:
        q_date = cls.extract_query_date(query, explicit_date)
        date_str = q_date.strftime("%Y-%m-%d") if q_date else None
        
        for item in evidence:
            val_status, note = cls.validate_provision(item.document, q_date)
            item.temporal_validity = val_status
            item.temporal_note = note

        if q_date:
            evidence.sort(
                key=lambda x: (
                    1 if x.temporal_validity == TemporalValidity.VALID else 0,
                    x.rerank_score or x.hybrid_score or 0.0
                ),
                reverse=True
            )
        return evidence, date_str
