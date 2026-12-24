
from pathlib import Path
import pymupdf


def extract_pages(pdf_path: str) -> list[dict]:
    """Extract text page-by-page so evidence can be traced to a PDF page."""
    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    pages = []

    with pymupdf.open(path) as doc:
        for index, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            pages.append({"page": index, "text": text})

    if not any(item["text"] for item in pages):
        raise ValueError(
            "No selectable text was found. This PDF may be scanned; add OCR support "
            "before analyzing scanned decks."
        )

    return pages
