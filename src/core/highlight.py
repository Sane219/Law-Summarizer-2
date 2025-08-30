from typing import List, Tuple

KEY_TERMS = [
    ("indemnity", "CLAUSE"),
    ("termination", "CLAUSE"),
    ("confidentiality", "CLAUSE"),
    ("liability", "CLAUSE"),
    ("governing law", "CLAUSE"),
    ("jurisdiction", "CLAUSE"),
    ("arbitration", "CLAUSE"),
    ("effective date", "DATE"),
    ("payment", "CLAUSE"),
    ("warranty", "CLAUSE")
]

def make_highlights(text: str, ents: List[Tuple[str, str]]):
    # Prepare naive span list: raw text plus annotated tuples
    spans = []
    lower = text.lower()
    # Simple keyword highlighting (non-overlapping, naive)
    idx = 0
    hits = []
    for kw, tag in KEY_TERMS:
        start = 0
        while True:
            pos = lower.find(kw, start)
            if pos == -1:
                break
            hits.append((pos, pos+len(kw), tag))
            start = pos + len(kw)
    hits.sort()
    # Merge adjacent text with annotations
    for (s, e, tag) in hits:
        if s > idx:
            spans.append(text[idx:s])
        spans.append((text[s:e], tag, "#FFF3CD", "#000000"))
        idx = e
    if idx < len(text):
        spans.append(text[idx:])

    # Append entity legend as tags at end
    # ents: list of (text,label)
    if ents:
        spans.append("\n")
        for ent_text, ent_label in ents[:20]:
            spans.append((" "+ent_text+" ", ent_label, "#D1E7DD", "#000000"))
    return spans
