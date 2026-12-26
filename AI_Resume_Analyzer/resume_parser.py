import fitz  # PyMuPDF

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract selectable text from a PDF supplied as bytes."""
    text_parts = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
        for page in document:
            text_parts.append(page.get_text("text"))
    return "\n".join(text_parts).strip()
