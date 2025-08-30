import streamlit as st
from annotated_text import annotated_text
from src.core.doc_loader import load_document_text
from src.core.clause_segmenter import segment_clauses
from src.core.ner import load_ner, run_legal_ner
from src.core.summarize_abstractive import load_abstractive_summarizer, summarize_hierarchical
from src.core.summarize_extractive import load_extractive_summarizer, summarize_extractive
from src.core.highlight import make_highlights

st.set_page_config(page_title="AI Legal Summarizer", page_icon="⚖️", layout="wide")

st.title("⚖️ AI‑Powered Legal Document Summarization")

with st.sidebar:
    st.subheader("Settings")
    model_options = [
        "whyredfire/legal-bart-summarizer",
        "sanatann/legal-summarizer-bart",
        "facebook/bart-large-cnn"
    ]
    model_id = st.selectbox("Abstractive model (LegalBART)", model_options, index=0)
    mode = st.radio("Summarization mode", ["Abstractive (LegalBART)", "Extractive (BERT)", "Both"])
    level = st.selectbox("Summary level", ["Brief", "Standard", "Detailed"], index=1)
    do_ner = st.checkbox("Highlight parties, dates, clauses (NER)", value=True)
    do_clauses = st.checkbox("Clause-by-clause breakdown", value=True)
    jurisdiction = st.text_input("Jurisdiction hint (optional)", value="")

col1, col2 = st.columns(2)
with col1:
    uploaded = st.file_uploader("Upload PDF / DOCX / TXT", type=["pdf", "docx", "txt"])
with col2:
    text_input = st.text_area("Or paste text", height=260)

source_text = ""
if uploaded is not None:
    source_text = load_document_text(uploaded)
elif text_input:
    source_text = text_input

go = st.button("Summarize")

if go:
    if not source_text.strip():
        st.warning("Please upload a file or paste text.")
        st.stop()

    with st.spinner("Loading components..."):
        # NER (optional)
        nlp = load_ner() if do_ner else None
        # Abstractive
        abs_sum = load_abstractive_summarizer(model_id=model_id)
        # Extractive
        ext_sum = load_extractive_summarizer() if mode in ["Extractive (BERT)", "Both"] else None

    # Clause segmentation (optional)
    sections = segment_clauses(source_text) if do_clauses else {"Document": source_text}

    # TOC with anchor links
    st.subheader("Sections", anchor="sections")
    for name in sections.keys():
        st.markdown(f"- [{name}](#{name.lower().replace(' ', '-')})")

    # Run NER for highlights
    entities_by_section = {}
    if do_ner and nlp is not None:
        for name, text in sections.items():
            entities_by_section[name] = run_legal_ner(nlp, text)
    else:
        entities_by_section = {name: [] for name in sections.keys()}

    # Summarization presets by level
    presets = {
        "Brief":  {"chunk_tokens": 800, "min_len": 48,  "max_len": 160, "ratio": 0.08},
        "Standard":{"chunk_tokens": 900, "min_len": 64,  "max_len": 256, "ratio": 0.15},
        "Detailed":{"chunk_tokens": 950, "min_len": 96,  "max_len": 360, "ratio": 0.25},
    }
    p = presets[level]

    # Abstractive overall summary
    overall_abs = None
    if mode in ["Abstractive (LegalBART)", "Both"]:
        overall_abs, _, _ = summarize_hierarchical(
            source_text,
            abs_sum,
            chunk_tokens=p["chunk_tokens"],
            min_length=p["min_len"],
            max_length=p["max_len"],
            jurisdiction=jurisdiction
        )

    # Extractive overall summary
    overall_ext = None
    if mode in ["Extractive (BERT)", "Both"]:
        overall_ext = summarize_extractive(source_text, ratio=p["ratio"])

    st.subheader("Overall summary", anchor="overall-summary")
    if overall_abs:
        st.markdown("#### Abstractive")
        st.write(overall_abs)
    if overall_ext:
        st.markdown("#### Extractive")
        st.info(overall_ext)

    # Clause-by-clause
    if do_clauses:
        st.subheader("Clause-by-clause", anchor="clause-by-clause")
        for name, text in sections.items():
            st.markdown(f"### {name}", unsafe_allow_html=True, help=name, anchor=name.lower().replace(" ", "-"))
            # Per-clause summaries
            if mode in ["Abstractive (LegalBART)", "Both"]:
                c_abs, _, _ = summarize_hierarchical(
                    text, abs_sum,
                    chunk_tokens=min(p["chunk_tokens"], 900),
                    min_length=max(32, p["min_len"]//2),
                    max_length=max(96, p["max_len"]//2),
                    jurisdiction=jurisdiction
                )
                st.markdown("**Abstractive:**")
                st.write(c_abs)
            if mode in ["Extractive (BERT)", "Both"]:
                c_ext = summarize_extractive(text, ratio=min(0.3, p["ratio"]+0.05))
                st.markdown("**Extractive:**")
                st.info(c_ext)

            # Highlights (NER + heuristics)
            if do_ner:
                spans = make_highlights(text, entities_by_section.get(name, []))
                st.markdown("**Highlights:**")
                try:
                    annotated_text(*spans)
                except Exception:
                    st.write(text)

    # Download overall abstractive if present, else extractive
    final_text = overall_abs or overall_ext or ""
    if final_text:
        st.download_button("Download summary", data=final_text, file_name="legal_summary.txt", mime="text/plain")
