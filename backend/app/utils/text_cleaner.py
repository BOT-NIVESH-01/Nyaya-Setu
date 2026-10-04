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
