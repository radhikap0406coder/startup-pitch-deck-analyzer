
import argparse
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from .pdf_extractor import extract_pages
from .llm_extractor import extract_metrics
from .consistency import check_consistency
from .report import build_report, save_report, save_markdown


def main():

    load_dotenv()

    parser = argparse.ArgumentParser(
        description=(
            "Extract startup metrics from a pitch deck "
            "and flag potential inconsistencies."
        )
    )

    parser.add_argument(
        "pdf",
        help="Path to the pitch deck PDF",
    )

    parser.add_argument(
        "--out",
        help="Custom JSON output path",
    )

    parser.add_argument(
        "--markdown",
        help="Custom Markdown output path",
    )

    args = parser.parse_args()

    pdf_path = Path(args.pdf)

    if not pdf_path.exists():
        parser.error(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        parser.error("The input file must be a PDF.")

    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Create unique filenames for every run.
    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    file_name = pdf_path.stem

    json_path = (
        Path(args.out)
        if args.out
        else output_dir / f"{file_name}_{timestamp}_analysis.json"
    )

    markdown_path = (
        Path(args.markdown)
        if args.markdown
        else output_dir / f"{file_name}_{timestamp}_analysis.md"
    )

    print(f"\nAnalyzing: {pdf_path.name}")

    # Step 1: Extract PDF text.
    pages = extract_pages(str(pdf_path))

    print(
        f"Extracted selectable text from "
        f"{len(pages)} PDF pages."
    )

    empty_pages = [
        page["page"]
        for page in pages
        if not page["text"]
    ]

    if empty_pages:
        print(
            "Warning: No selectable text found on page(s): "
            + ", ".join(map(str, empty_pages))
        )

    # Step 2: Extract metrics using Gemini.
    print("\nExtracting business and financial metrics...")

    extraction = extract_metrics(pages)

    # Step 3: Apply Python validation rules.
    print("Checking potential inconsistencies...")

    issues = check_consistency(extraction)

    # Step 4: Build the report.
    report = build_report(
        extraction,
        issues,
        str(pdf_path),
    )

    # Step 5: Save JSON and Markdown reports.
    save_report(report, str(json_path))
    save_markdown(report, str(markdown_path))

    print("\nAnalysis complete.")

    print(
        f"Metrics extracted: "
        f"{report['summary']['total_metrics_extracted']}"
    )

    print(
        f"Potential issues flagged: "
        f"{report['summary']['issues_found']}"
    )

    print(
        f"Status: {report['summary']['status']}"
    )

    print(f"\nJSON report: {json_path}")
    print(f"Markdown report: {markdown_path}")


if __name__ == "__main__":
    main()
