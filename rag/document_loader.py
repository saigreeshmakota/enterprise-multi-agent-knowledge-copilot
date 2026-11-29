
from pathlib import Path
import pymupdf


def load_pdf(file_path: str) -> list[dict]:
    """Extract text from a PDF while preserving page numbers."""

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Expected a PDF file.")

    extracted_pages = []

    with pymupdf.open(pdf_path) as document:
        for page_number, page in enumerate(document, start=1):
            page_text = page.get_text()

            if page_text.strip():
                extracted_pages.append({
                    "content": page_text,
                    "page": page_number
                })

    if not extracted_pages:
        raise ValueError(
            "No extractable text found. The PDF may contain scanned images."
        )

    return extracted_pages


def load_txt(file_path: str) -> list[dict]:
    """Read a TXT document."""

    text_path = Path(file_path)

    if not text_path.exists():
        raise FileNotFoundError(f"Text file not found: {file_path}")

    if text_path.suffix.lower() != ".txt":
        raise ValueError("Expected a TXT file.")

    content = text_path.read_text(encoding="utf-8")

    if not content.strip():
        raise ValueError("The text file is empty.")

    return [{
        "content": content,
        "page": 1
    }]
