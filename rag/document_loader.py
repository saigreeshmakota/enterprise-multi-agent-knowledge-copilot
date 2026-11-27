
import pymupdf
from pathlib import Path


def load_pdf(file_path: str) -> list[dict]:
    """
    Extract text from a PDF while preserving page numbers.
    """

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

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
