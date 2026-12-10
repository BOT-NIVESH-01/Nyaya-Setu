import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple
import httpx

from backend.app.config import settings
from backend.app.models.schemas import LegalDocumentChunk, LegalStatus
from backend.app.retrieval.vector_engine import VectorEngine
from backend.app.utils.legal_parser import create_legal_chunk
from backend.app.utils.logger import get_logger
from backend.app.utils.text_cleaner import clean_legal_text

logger = get_logger("ingest_public_acts")

PUBLIC_ACTS_CATALOG: List[Dict[str, Any]] = [
    {
        "key": "BNS",
        "format": "hf_gsms",
        "url": "https://huggingface.co/datasets/GSMS-B/indian-legal-sections-bns-bnss-bsa-2023/resolve/main/bns_sections.json",
        "filename": "bns_sections.json",
        "act_name": "Bharatiya Nyaya Sanhita, 2023",
        "act_code": "BNS",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/20062",
        "version": "2023 Act No. 45 of 2023",
        "effective_from": "2024-07-01",
        "effective_to": None,
        "status": LegalStatus.IN_FORCE,
        "amendment_note": "Enacted to replace the Indian Penal Code, 1860 w.e.f. 1 July 2024.",
    },
    {
        "key": "BNSS",
        "format": "hf_gsms",
        "url": "https://huggingface.co/datasets/GSMS-B/indian-legal-sections-bns-bnss-bsa-2023/resolve/main/bnss_sections.json",
        "filename": "bnss_sections.json",
        "act_name": "Bharatiya Nagarik Suraksha Sanhita, 2023",
        "act_code": "BNSS",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/20063",
        "version": "2023 Act No. 46 of 2023",
        "effective_from": "2024-07-01",
        "effective_to": None,
        "status": LegalStatus.IN_FORCE,
        "amendment_note": "Enacted to replace the Code of Criminal Procedure, 1973 w.e.f. 1 July 2024.",
    },
    {
        "key": "BSA",
        "format": "hf_gsms",
        "url": "https://huggingface.co/datasets/GSMS-B/indian-legal-sections-bns-bnss-bsa-2023/resolve/main/bsa_sections.json",
        "filename": "bsa_sections.json",
        "act_name": "Bharatiya Sakshya Adhiniyam, 2023",
        "act_code": "BSA",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/20064",
        "version": "2023 Act No. 47 of 2023",
        "effective_from": "2024-07-01",
        "effective_to": None,
        "status": LegalStatus.IN_FORCE,
        "amendment_note": "Enacted to replace the Indian Evidence Act, 1872 w.e.f. 1 July 2024.",
    },
    {
        "key": "IPC",
        "format": "civictech",
        "url": "https://raw.githubusercontent.com/civictech-India/Indian-Law-Penal-Code-Json/master/ipc.json",
        "filename": "ipc.json",
        "act_name": "Indian Penal Code, 1860",
        "act_code": "IPC",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/2263",
        "version": "1860 Act No. 45 of 1860 (Pre-2024 Repeal)",
        "effective_from": "1862-01-01",
        "effective_to": "2024-06-30",
        "status": LegalStatus.SUPERSEDED,
        "amendment_note": "Repealed and replaced by Bharatiya Nyaya Sanhita, 2023 w.e.f. 1 July 2024.",
    },
    {
        "key": "CrPC",
        "format": "civictech",
        "url": "https://raw.githubusercontent.com/civictech-India/Indian-Law-Penal-Code-Json/master/crpc.json",
        "filename": "crpc.json",
        "act_name": "Code of Criminal Procedure, 1973",
        "act_code": "CrPC",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/1611",
        "version": "1973 Act No. 2 of 1974 (Pre-2024 Repeal)",
        "effective_from": "1974-04-01",
        "effective_to": "2024-06-30",
        "status": LegalStatus.SUPERSEDED,
        "amendment_note": "Repealed and replaced by Bharatiya Nagarik Suraksha Sanhita, 2023 w.e.f. 1 July 2024.",
    },
    {
        "key": "IEA",
        "format": "civictech",
        "url": "https://raw.githubusercontent.com/civictech-India/Indian-Law-Penal-Code-Json/master/iea.json",
        "filename": "iea.json",
        "act_name": "Indian Evidence Act, 1872",
        "act_code": "IEA",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/2188",
        "version": "1872 Act No. 1 of 1872 (Pre-2024 Repeal)",
        "effective_from": "1872-09-01",
        "effective_to": "2024-06-30",
        "status": LegalStatus.SUPERSEDED,
        "amendment_note": "Repealed and replaced by Bharatiya Sakshya Adhiniyam, 2023 w.e.f. 1 July 2024.",
    },
    {
        "key": "COI",
        "format": "constitution",
        "url": "https://raw.githubusercontent.com/civictech-India/constitution-of-india/master/constitution_of_india.json",
        "filename": "constitution_of_india.json",
        "act_name": "Constitution of India, 1950",
        "act_code": "COI",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/15240",
        "version": "Constitution of India (As Amended)",
        "effective_from": "1950-01-26",
        "effective_to": None,
        "status": LegalStatus.IN_FORCE,
        "amendment_note": "Supreme Law of India enacted on 26 January 1950.",
    },
    {
        "key": "CPC",
        "format": "civictech",
        "url": "https://raw.githubusercontent.com/civictech-India/Indian-Law-Penal-Code-Json/master/cpc.json",
        "filename": "cpc.json",
        "act_name": "Code of Civil Procedure, 1908",
        "act_code": "CPC",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/2191",
        "version": "1908 Act No. 5 of 1908",
        "effective_from": "1909-01-01",
        "effective_to": None,
        "status": LegalStatus.IN_FORCE,
        "amendment_note": "Governs civil court procedure in India.",
    },
    {
        "key": "NIA",
        "format": "civictech",
        "url": "https://raw.githubusercontent.com/civictech-India/Indian-Law-Penal-Code-Json/master/nia.json",
        "filename": "nia.json",
        "act_name": "Negotiable Instruments Act, 1881",
        "act_code": "NIA",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/2189",
        "version": "1881 Act No. 26 of 1881",
        "effective_from": "1882-03-01",
        "effective_to": None,
        "status": LegalStatus.IN_FORCE,
        "amendment_note": "Governs promissory notes, bills of exchange, and cheque bounce (Section 138).",
    },
    {
        "key": "MVA",
        "format": "civictech",
        "url": "https://raw.githubusercontent.com/civictech-India/Indian-Law-Penal-Code-Json/master/MVA.json",
        "filename": "MVA.json",
        "act_name": "Motor Vehicles Act, 1988",
        "act_code": "MVA",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/1798",
        "version": "1988 Act No. 59 of 1988 (Amended 2019)",
        "effective_from": "1989-07-01",
        "effective_to": None,
        "status": LegalStatus.IN_FORCE,
        "amendment_note": "Regulates road transport vehicles, driving licenses, traffic offenses, and accident claims.",
    },
    {
        "key": "IDA",
        "format": "civictech",
        "url": "https://raw.githubusercontent.com/civictech-India/Indian-Law-Penal-Code-Json/master/ida.json",
        "filename": "ida.json",
        "act_name": "Indian Divorce Act, 1869",
        "act_code": "IDA",
        "source": "India Code (Ministry of Law and Justice, Govt of India)",
        "source_url": "https://www.indiacode.nic.in/handle/123456789/2280",
        "version": "1869 Act No. 4 of 1869",
        "effective_from": "1869-04-01",
        "effective_to": None,
        "status": LegalStatus.IN_FORCE,
        "amendment_note": "Governs dissolution of Christian marriages and matrimonial relief.",
    },
]

REPEAL_STUB_PATTERN = re.compile(
    r"^\[?\s*(?:repealed|rep\.?\s*by|omitted\s*by|repeal\s*of\s*enactments)[^\w]*.*$",
    re.IGNORECASE,
)


def _strip_noise(raw_text: str) -> str:
    """Removes [Context: ...] prefixes, replacement chars, and formatting noise."""
    if not raw_text:
        return ""
    text = re.sub(r"^\[Context:[^\]]*\]\s*", "", raw_text.strip())
    text = text.replace("\ufffd", " - ")
    return clean_legal_text(text)


def _is_repealed_stub(text: str) -> bool:
    cleaned = text.strip()
    if len(cleaned) < 20:
        return True
    if len(cleaned) < 90 and REPEAL_STUB_PATTERN.match(cleaned):
        return True
    return False


def _extract_row_fields(row: Dict[str, Any], fmt: str, act_code: str) -> Optional[Tuple[str, str, str, Optional[str]]]:
    """Returns (section, title, text, chapter) or None if noisy/empty."""
    if fmt == "hf_gsms":
        section = str(row.get("section_number") or "").strip()
        title = clean_legal_text(str(row.get("section_title") or ""))
        text = _strip_noise(str(row.get("text") or ""))
        chapter = clean_legal_text(str(row.get("chapter") or "")) or None
    elif fmt == "constitution":
        art = row.get("article")
        section = "Preamble" if str(art) == "0" else f"Article {str(art).strip()}"
        title = clean_legal_text(str(row.get("title") or ""))
        text = _strip_noise(str(row.get("description") or ""))
        chapter = "Constitution of India"
    else:
        raw_sec = row.get("Section") if "Section" in row else row.get("section")
        section = str(raw_sec or "").strip()
        title = clean_legal_text(str(row.get("section_title") or row.get("title") or ""))
        text = _strip_noise(str(row.get("section_desc") or row.get("description") or ""))
        ch_num = row.get("chapter")
        ch_title = row.get("chapter_title")
        if ch_num and ch_title:
            chapter = f"Chapter {ch_num} - {clean_legal_text(str(ch_title)).title()}"
        elif ch_num:
            chapter = f"Chapter {ch_num}"
        else:
            chapter = None

    if not section or not title or _is_repealed_stub(text):
        return None

    return section, title, text, chapter


def download_or_load_raw(spec: Dict[str, Any], raw_acts_dir: str) -> List[Dict[str, Any]]:
    os.makedirs(raw_acts_dir, exist_ok=True)
    local_path = os.path.join(raw_acts_dir, spec["filename"])
    if os.path.exists(local_path):
        with open(local_path, "r", encoding="utf-8") as f:
            return json.load(f)

    logger.info(f"Downloading {spec['act_name']} from {spec['url']}...")
    res = httpx.get(spec["url"], follow_redirects=True, timeout=30.0)
    res.raise_for_status()
    data = res.json()
    with open(local_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    return data


def ingest_all_public_acts(warm_cache: bool = True) -> List[LegalDocumentChunk]:
    raw_acts_dir = os.path.join(settings.RAW_DATA_DIR, "public_acts")
    curated_backup_path = os.path.join(settings.DATA_DIR, "processed", "curated_statutes_seed.json")

    # Preserve curated seed (on first run, snapshot original legal_corpus.json so IT_ACT/COPRA/DPDP & overrides are never lost)
    if not os.path.exists(curated_backup_path) and os.path.exists(settings.PROCESSED_DATA_PATH):
        with open(settings.PROCESSED_DATA_PATH, "r", encoding="utf-8") as f:
            seed_data = json.load(f)
        with open(curated_backup_path, "w", encoding="utf-8") as f:
            json.dump(seed_data, f, indent=2, ensure_ascii=False)
    elif os.path.exists(curated_backup_path):
        with open(curated_backup_path, "r", encoding="utf-8") as f:
            seed_data = json.load(f)
    else:
        seed_data = []

    curated_by_key: Dict[Tuple[str, str], LegalDocumentChunk] = {}
    for item in seed_data:
        doc = LegalDocumentChunk(**item)
        curated_by_key[(doc.act_code.upper(), doc.section.upper())] = doc

    merged_chunks: List[LegalDocumentChunk] = []
    seen_keys = set()

    # Ingest all public acts cleanly
    for spec in PUBLIC_ACTS_CATALOG:
        raw_rows = download_or_load_raw(spec, raw_acts_dir)
        act_count = 0
        for row in raw_rows:
            parsed = _extract_row_fields(row, spec["format"], spec["act_code"])
            if not parsed:
                continue
            section, title, text, chapter = parsed
            key = (spec["act_code"].upper(), section.upper())
            if key in seen_keys:
                continue
            seen_keys.add(key)

            curated = curated_by_key.get(key)
            doc_id = curated.document_id if curated else f"{spec['act_code'].upper()}_SEC_{re.sub(r'[^A-Za-z0-9]+', '_', section).strip('_')}"
            # Preserve curated descriptive titles (e.g. "Anticipatory Bail", "e-FIR and Zero FIR") and cross-references
            final_title = curated.title if curated and len(curated.title) >= len(title) else title
            final_superseded_by = curated.superseded_by if curated else None
            final_amendment = curated.amendment_information if curated and curated.amendment_information else spec["amendment_note"]
            final_chapter = curated.chapter if curated and curated.chapter else chapter

            chunk = create_legal_chunk(
                document_id=doc_id,
                act_name=spec["act_name"],
                act_code=spec["act_code"],
                chapter=final_chapter,
                section=section,
                subsection=curated.subsection if curated else None,
                title=final_title,
                text=text,
                source=spec["source"],
                source_url=spec["source_url"],
                version=spec["version"],
                effective_from=spec["effective_from"],
                effective_to=spec["effective_to"],
                status=spec["status"],
                superseded_by=final_superseded_by,
                amendment_information=final_amendment,
            )
            merged_chunks.append(chunk)
            act_count += 1
        logger.info(f"Ingested {act_count} clean sections for {spec['act_name']} ({spec['act_code']}).")

    # Add curated acts not covered by the public JSON files (IT_ACT, COPRA_2019, COPRA_1986, DPDP_ACT, etc.)
    preserved_count = 0
    for key, doc in curated_by_key.items():
        if key not in seen_keys:
            seen_keys.add(key)
            merged_chunks.append(doc)
            preserved_count += 1
    logger.info(f"Preserved {preserved_count} curated provisions (IT Act, COPRA, DPDP Act).")

    with open(settings.PROCESSED_DATA_PATH, "w", encoding="utf-8") as f:
        json.dump([c.model_dump() for c in merged_chunks], f, indent=2, ensure_ascii=False)
    logger.info(f"Total clean statutory corpus saved: {len(merged_chunks)} provisions -> {settings.PROCESSED_DATA_PATH}")

    if warm_cache and merged_chunks:
        logger.info("Building & caching dense embeddings for expanded statutory corpus...")
        VectorEngine(merged_chunks, cache_name="statutes")

    return merged_chunks


if __name__ == "__main__":
    ingest_all_public_acts(warm_cache=True)
