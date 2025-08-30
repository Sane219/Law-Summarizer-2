from typing import List, Tuple, Any

def load_ner():
    try:
        import spacy
        return spacy.load("en_blackstone_proto")
    except Exception:
        try:
            import spacy
            # fallback general model if available
            return spacy.load("en_core_web_sm")
        except Exception:
            return None

def run_legal_ner(nlp: Any, text: str) -> List[Tuple[str, str]]:
    if nlp is None:
        return []
    doc = nlp(text)
    return [(ent.text, ent.label_) for ent in doc.ents]