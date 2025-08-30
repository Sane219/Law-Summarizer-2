import re
from typing import Dict

CLAUSE_KEYWORDS = [
    "Indemnity", "Indemnification", "Limitation of Liability", "Liability",
    "Termination", "Confidentiality", "Non-Disclosure", "Governing Law",
    "Jurisdiction", "Force Majeure", "Assignment", "Payment", "Warranties",
    "Intellectual Property", "IP", "Dispute Resolution", "Arbitration",
    "Notices", "Definitions", "Scope", "Services", "Fees", "Effective Date"
]

HEADING_RE = re.compile(r"^\s*((Section|Clause)\s+\d+(\.\d+)*|[A-Z][A-Z0-9\s,&\-]{3,})\s*$")

def segment_clauses(text: str) -> Dict[str, str]:
    lines = text.splitlines()
    sections = {}
    current_title = "Document"
    buf = []

    def flush():
        nonlocal buf, current_title
        if buf:
            sections[current_title] = "\n".join(buf).strip()
            buf = []

    for line in lines:
        is_heading = bool(HEADING_RE.match(line.strip()))
        is_keyword = any(kw.lower() in line.lower() for kw in CLAUSE_KEYWORDS)
        if is_heading or is_keyword:
            flush()
            title = line.strip()
            # Normalize short keyword-only lines as titles
            if any(kw.lower() == title.lower() for kw in CLAUSE_KEYWORDS):
                current_title = title
            else:
                # Prefer concise title
                current_title = title[:120]
        else:
            buf.append(line)
    flush()

    # Fallback if segmentation failed
    if not sections:
        sections["Document"] = text
    return sections
