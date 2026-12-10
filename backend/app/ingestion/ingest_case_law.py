import argparse
import csv
import json
import os
import zipfile
from typing import List, Optional

from backend.app.config import settings
from backend.app.models.schemas import LegalDocumentChunk, LegalStatus
from backend.app.retrieval.vector_engine import VectorEngine
from backend.app.utils.legal_parser import create_legal_chunk
from backend.app.utils.logger import get_logger
from backend.app.utils.text_cleaner import extract_section_numbers

logger = get_logger("ingest_case_law")


def extract_zip_to_raw(zip_path: str, raw_dir: str) -> str:
    """Extracts archive files into data/raw and returns path to legal_qa.csv."""
    os.makedirs(raw_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(raw_dir)
    csv_path = os.path.join(raw_dir, "legal_qa.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Expected legal_qa.csv inside {zip_path}")
    logger.info(f"Extracted dataset into {raw_dir}")
    return csv_path


def _parse_effective_date(raw_date: str, raw_year: str) -> Optional[str]:
    raw_date = (raw_date or "").strip()
    if len(raw_date) == 10 and raw_date[4] == "-" and raw_date[7] == "-":
        return raw_date
    raw_year = (raw_year or "").strip()
    if raw_year.isdigit() and int(raw_year) >= 1900:
        return f"{raw_year}-01-01"
    return None


def ingest_case_law_csv(
    csv_path: str,
    output_path: str,
    warm_cache: bool = True
) -> List[LegalDocumentChunk]:
    """Transforms legal_qa.csv rows into validated LegalDocumentChunk records."""
    chunks: List[LegalDocumentChunk] = []

    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            case_name = (row.get("case_name") or "Supreme Court Judgment").strip()
            question = (row.get("question") or "").strip()
            answer = (row.get("answer") or "").strip()
            if not question or not answer:
                continue

            judgement_date = (row.get("judgement_date") or "").strip()
            judgement_year = (row.get("judgement_year") or "").strip()
            eff_from = _parse_effective_date(judgement_date, judgement_year)

            combined_text = f"Case: {case_name}. Question: {question} Answer: {answer}"
            sec_refs = list(dict.fromkeys(extract_section_numbers(f"{question} {answer}")))
            section_label = f"Sec {', '.join(sec_refs[:3])}" if sec_refs else "Case Precedent"

            version_label = (
                f"SC Judgment ({judgement_year})"
                if judgement_year.isdigit() and int(judgement_year) > 0
                else "Supreme Court Judgment"
            )
            date_note = judgement_date or (judgement_year if judgement_year != "0" else "Unspecified")

            chunk = create_legal_chunk(
                document_id=f"SC_CASE_{idx:05d}",
                act_name="Supreme Court of India — Case Law & Precedent QA",
                act_code="SC_CASE_LAW",
                chapter=case_name,
                section=section_label,
                subsection=f"QA-{idx}",
                title=f"{case_name}: {question}",
                text=combined_text,
                source="Supreme Court of India Case Law QA Corpus",
                source_url="https://main.sci.gov.in/judgments",
                version=version_label,
                effective_from=eff_from,
                effective_to=None,
                status=LegalStatus.IN_FORCE,
                superseded_by=None,
                amendment_information=f"Judicial precedent from {case_name} (Judgment Date: {date_note}).",
            )
            chunks.append(chunk)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as out_f:
        json.dump([c.model_dump() for c in chunks], out_f, indent=2, ensure_ascii=False)

    logger.info(f"Wrote {len(chunks)} case-law chunks to {output_path}")

    if warm_cache and chunks:
        logger.info("Building and caching dense embeddings for case-law corpus...")
        VectorEngine(chunks, cache_name="case_law")

    return chunks


def main():
    parser = argparse.ArgumentParser(description="Ingest Indian Supreme Court legal QA dataset into processed corpus.")
    parser.add_argument("--zip-path", type=str, default=None, help="Optional path to uploaded zip archive")
    parser.add_argument("--csv-path", type=str, default=os.path.join(settings.RAW_DATA_DIR, "legal_qa.csv"))
    parser.add_argument("--output-path", type=str, default=settings.CASE_LAW_DATA_PATH)
    parser.add_argument("--no-cache", action="store_true", help="Skip precomputing embedding cache")
    args = parser.parse_args()

    csv_path = args.csv_path
    if args.zip_path:
        csv_path = extract_zip_to_raw(args.zip_path, settings.RAW_DATA_DIR)

    ingest_case_law_csv(csv_path, args.output_path, warm_cache=not args.no_cache)


if __name__ == "__main__":
    main()
