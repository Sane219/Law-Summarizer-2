import fitz  # PyMuPDF
from docx import Document

def load_document_text(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        return _read_pdf(uploaded_file)
    if name.endswith(".docx"):
        return _read_docx(uploaded_file)
    return uploaded_file.read().decode("utf-8", errors="ignore")

def _read_pdf(file) -> str:
    data = file.read()
    doc = fitz.open(stream=data, filetype="pdf")
    text = []
    for page in doc:
        text.append(page.get_text())
    return "\n".join(text)

def _read_docx(file) -> str:
    # python-docx requires a filesystem or file-like object
    doc = Document(file)
    paras = [p.text for p in doc.paragraphs]
    return "\n".join(paras)
