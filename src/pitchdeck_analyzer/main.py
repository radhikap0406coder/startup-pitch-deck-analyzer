import argparse
from dotenv import load_dotenv
from .pdf_extractor import extract_pages
from .llm_extractor import extract_metrics
from .consistency import check_consistency
from .report import build_report, save_report, save_markdown


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(
        description="Extract startup metrics from a pitch deck and flag inconsistencies."
    )
    parser.add_argument("pdf", help="Path to the pitch deck PDF")
    parser.add_argument("--out", default="outputs/analysis.json", help="JSON report path")
    parser.add_argument("--markdown", default="outputs/analysis.md", help="Markdown report path")
    args = parser.parse_args()

    pages = extract_pages(args.pdf)
    print(f"Extracted selectable text from {len(pages)} PDF pages.")
    extraction = extract_metrics(pages)
    issues = check_consistency(extraction)
    report = build_report(extraction, issues, args.pdf)
    save_report(report, args.out)
    save_markdown(report, args.markdown)
    print(f"Analysis complete: {report['summary']['issues_found']} potential issue(s) flagged.")
    print(f"JSON report: {args.out}")
    print(f"Markdown report: {args.markdown}")


if __name__ == "__main__":
    main()
