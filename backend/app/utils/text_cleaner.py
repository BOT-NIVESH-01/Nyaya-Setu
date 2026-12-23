import re

def clean_legal_text(text: str) -> str:
    """Cleans legal formatting noise, extra whitespaces, line breaks, and artifacts."""
    if not text:
        return ""
    # Normalize unicode quotes and dashes
    text = text.replace('“', '"').replace('”', '"').replace('’', "'").replace('‘', "'")
    text = text.replace('—', '-').replace('–', '-')
    # Remove multiple linebreaks
    text = re.sub(r'\r\n|\r|\n', ' ', text)
    # Collapse multiple spaces
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_section_numbers(query: str) -> list[str]:
    """Extracts explicit mentions of section numbers like 'Section 378', 'Sec 66D', 's. 420'."""
    pattern = r'(?:section|sec\.?|s\.?)\s*([0-9]+[A-Z]*)'
    matches = re.findall(pattern, query, re.IGNORECASE)
    return [m.upper() for m in matches]


STATUTORY_CROSSWALK = {
    ("IPC", "302"): "Bharatiya Nyaya Sanhita BNS Section 103 Murder",
    ("BNS", "103"): "Indian Penal Code IPC Section 302 Murder",
    ("IPC", "378"): "Bharatiya Nyaya Sanhita BNS Section 303 Theft",
    ("IPC", "379"): "Bharatiya Nyaya Sanhita BNS Section 303 Theft",
    ("BNS", "303"): "Indian Penal Code IPC Section 378 Section 379 Theft",
    ("IPC", "415"): "Bharatiya Nyaya Sanhita BNS Section 318 Cheating",
    ("IPC", "420"): "Bharatiya Nyaya Sanhita BNS Section 318 Cheating",
    ("BNS", "318"): "Indian Penal Code IPC Section 415 Section 420 Cheating",
    ("IPC", "441"): "Bharatiya Nyaya Sanhita BNS Section 329 Criminal Trespass",
    ("BNS", "329"): "Indian Penal Code IPC Section 441 Criminal Trespass",
    ("CRPC", "154"): "Bharatiya Nagarik Suraksha Sanhita BNSS Section 173 FIR cognizable",
    ("BNSS", "173"): "Code of Criminal Procedure CrPC Section 154 FIR cognizable",
    ("CRPC", "438"): "Bharatiya Nagarik Suraksha Sanhita BNSS Section 482 Anticipatory Bail",
    ("BNSS", "482"): "Code of Criminal Procedure CrPC Section 438 Anticipatory Bail",
    ("IEA", "65B"): "Bharatiya Sakshya Adhiniyam BSA Section 63 electronic records",
    ("BSA", "63"): "Indian Evidence Act IEA Section 65B electronic records",
}


def expand_statutory_crosswalk(query: str) -> str:
    """Appends equivalent legacy/modern Act-Section terms when a known Indian law citation is present."""
    q_upper = query.upper()
    secs = extract_section_numbers(query)
    if not secs:
        return query
    expansions = []
    for (act_code, sec), target in STATUTORY_CROSSWALK.items():
        if act_code in q_upper and sec in secs and target not in query:
            expansions.append(target)
    if not expansions:
        return query
    return f"{query} {' '.join(dict.fromkeys(expansions))}"
