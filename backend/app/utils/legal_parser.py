import re
from typing import Dict, Any, List, Optional
from backend.app.models.schemas import LegalDocumentChunk, LegalStatus
from backend.app.utils.text_cleaner import clean_legal_text

def create_legal_chunk(
    document_id: str,
    act_name: str,
    act_code: str,
    section: str,
    title: str,
    text: str,
    source: str,
    source_url: str,
    version: str,
    chapter: Optional[str] = None,
    subsection: Optional[str] = None,
    effective_from: Optional[str] = None,
    effective_to: Optional[str] = None,
    status: LegalStatus = LegalStatus.IN_FORCE,
    superseded_by: Optional[str] = None,
    amendment_information: Optional[str] = None
) -> LegalDocumentChunk:
    """Helper to construct a validated LegalDocumentChunk."""
    return LegalDocumentChunk(
        document_id=document_id,
        act_name=act_name,
        act_code=act_code,
        chapter=chapter,
        section=section,
        subsection=subsection,
        title=title,
        text=clean_legal_text(text),
        source=source,
        source_url=source_url,
        version=version,
        effective_from=effective_from,
        effective_to=effective_to,
        status=status,
        superseded_by=superseded_by,
        amendment_information=amendment_information
    )
