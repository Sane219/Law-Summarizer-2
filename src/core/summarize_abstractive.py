from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
import torch

def load_abstractive_summarizer(model_id: str):
    tok = AutoTokenizer.from_pretrained(model_id, use_fast=True)
    # Use Accelerate for automatic device placement when available
    model = AutoModelForSeq2SeqLM.from_pretrained(
        model_id,
        torch_dtype=torch.float16 if torch.cuda.is_available() else None,
        device_map="auto"  # Accelerate decides placement
    )
    # IMPORTANT: do not pass `device=` here when using Accelerate
    pipe = pipeline("summarization", model=model, tokenizer=tok)
    return {"tokenizer": tok, "pipe": pipe}

def _tok_len(tok, s: str) -> int:
    return len(tok(s, truncation=False, add_special_tokens=False)["input_ids"])

def _chunk(text: str, tok, max_tokens: int, overlap_tokens: int = 64):
    words = text.split()
    chunks, buf = [], []
    for w in words:
        cand = (" ".join(buf + [w])).strip()
        if _tok_len(tok, cand) <= max_tokens:
            buf.append(w)
        else:
            if buf:
                chunks.append(" ".join(buf))
                # overlap tail
                tail_ids = tok(" ".join(buf[-150:]), truncation=True, add_special_tokens=False, max_length=overlap_tokens)["input_ids"]
                tail = tok.decode(tail_ids, skip_special_tokens=True)
                buf = tail.split()
                buf.append(w)
            else:
                chunks.append(w)
                buf = []
    if buf:
        chunks.append(" ".join(buf))
    return chunks

def summarize_hierarchical(
    text: str,
    summarizer: dict,
    chunk_tokens: int = 900,
    min_length: int = 64,
    max_length: int = 256,
    overlap_tokens: int = 64,
    jurisdiction: str = ""
):
    tok = summarizer["tokenizer"]
    pipe = summarizer["pipe"]
    prefix = f"Jurisdiction: {jurisdiction}. " if jurisdiction.strip() else ""
    chunks = _chunk(text, tok, max_tokens=chunk_tokens, overlap_tokens=overlap_tokens)
    partial = []
    for ch in chunks:
        out = pipe(prefix + ch, min_length=min_length, max_length=max_length)
        partial.append(out["summary_text"])
    joined = "\n".join(partial)
    final = pipe(prefix + joined, min_length=min_length, max_length=max_length)["summary_text"]
    return final, partial, chunks
