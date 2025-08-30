from summarizer import Summarizer

_model = None

def load_extractive_summarizer():
    global _model
    if _model is None:
        _model = Summarizer()
    return _model

def summarize_extractive(text: str, ratio: float = 0.15, min_length: int = 40) -> str:
    model = load_extractive_summarizer()
    return model(text, ratio=ratio, min_length=min_length)
