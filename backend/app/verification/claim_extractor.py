import re
from typing import List


def _clean_markdown(text: str) -> str:
    text = re.sub(r"^#{1,6}\s+.*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*•]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+\.\s+", "", text, flags=re.MULTILINE)
    text = text.replace("**", "").replace("__", "").replace("`", "")
    return re.sub(r"\s+", " ", text).strip()


def extract_claims_from_text(text: str) -> List[str]:
    """Splits an answer into atomic sentences / propositions for verification.
    When formatted in the 4-part ChatGPT structure, prioritizes legal/statutory sections
    for strict statutory entailment checking while skipping action/caution checklists.
    """
    if not text:
        return []

    target_text = text
    if "### ⚖️" in text or "### 💡" in text:
        # Extract substantive legal sections before Step-by-Step Action Plan / Rights Cautions
        legal_parts = []
        sections = re.split(r"(?=###\s+)", text)
        for sec in sections:
            s_strip = sec.strip()
            if s_strip.startswith("### 💡") or s_strip.startswith("### ⚖️"):
                legal_parts.append(s_strip)
        if legal_parts:
            target_text = "\n".join(legal_parts)

    cleaned = _clean_markdown(target_text)
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    claims = []
    for s in sentences:
        s_clean = s.strip()
        if (
            len(s_clean) > 20
            and not s_clean.lower().startswith("this system provides legal information")
            and not s_clean.lower().startswith("this information is for educational")
        ):
            claims.append(s_clean)
    return claims if claims else ([cleaned] if cleaned else [text.strip()])
