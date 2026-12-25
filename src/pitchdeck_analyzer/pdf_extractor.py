
from pathlib import Path

import pymupdf


def extract_pages(pdf_path: str) -> list[dict]:
    """
    Extract selectable text page-by-page.

    Each page is returned with its 1-based page number
    so extracted metrics can be traced to their source.
    """

    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(
            f"PDF not found: {path}"
        )

    if not path.is_file():
        raise ValueError(
            f"The supplied path is not a file: {path}"
        )

    pages = []

    with pymupdf.open(path) as document:

        if document.page_count == 0:
            raise ValueError(
                "The supplied PDF contains no pages."
            )

        for index, page in enumerate(document, start=1):

            page_text = page.get_text("text").strip()

            pages.append({
                "page": index,
                "text": page_text,
            })

    if not any(page["text"] for page in pages):
        raise ValueError(
            "No selectable text was found. "
            "This PDF may be scanned; add OCR support "
            "before analyzing scanned decks."
        )

    return pages
