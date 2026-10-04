# Legal Evidence AI Benchmark Dataset Specification

## Dataset Structure
Each evaluation benchmark item adheres to the JSON schema:
- id: string
- query: string
- category: CURRENT | HISTORICAL | MULTI_SECTION | AMBIGUOUS | ADVERSARIAL | UNANSWERABLE
- query_date: ISO date or null
- expected_act: string
- expected_sections: list of strings
- supporting_evidence: list of text excerpts
- answerable: boolean
- difficulty: EASY | MEDIUM | HARD
- notes: string\n