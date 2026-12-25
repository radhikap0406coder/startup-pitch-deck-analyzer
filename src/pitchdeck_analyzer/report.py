
import json
from pathlib import Path


def build_report(extraction, issues, pdf_path: str) -> dict:

    return {
        "source_pdf": Path(pdf_path).name,

        "company_name": extraction.company_name,

        "extracted_metrics": {
            "revenue": [
                metric.model_dump()
                for metric in extraction.revenue_metrics
            ],

            "users": [
                metric.model_dump()
                for metric in extraction.user_metrics
            ],

            "funding_ask": [
                metric.model_dump()
                for metric in extraction.funding_asks
            ],
        },

        "extraction_notes": extraction.notes,

        "inconsistencies": issues,

        "summary": {
            "total_metrics_extracted": (
                len(extraction.revenue_metrics)
                + len(extraction.user_metrics)
                + len(extraction.funding_asks)
            ),

            "issues_found": len(issues),

            "status": (
                "REVIEW_REQUIRED"
                if issues
                else "NO_FLAGS_FOUND"
            ),
        },

        "limitations": [
            "This tool flags potential inconsistencies; it does not prove fraud or misrepresentation.",
            "LLM extraction can miss or misread content. Verify each finding against the cited slide.",
            "Scanned or image-only PDFs require OCR, which is not included in this version.",
            "The validation rules are heuristic and may miss issues or produce false positives.",
            "Absence of flagged issues does not guarantee that the pitch deck is accurate.",
        ],
    }


def save_report(report: dict, output_path: str) -> None:

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _clean_table_text(value):
    """Prevent Markdown table formatting from breaking."""
    return (
        str(value if value is not None else "N/A")
        .replace("|", "\\|")
        .replace("\n", " ")
        .replace("\r", " ")
    )


def _format_value(metric):

    value = metric.get("value")

    if value is None:
        return "N/A"

    currency = metric.get("currency") or ""
    unit = metric.get("unit") or ""

    return " ".join(
        str(part)
        for part in [currency, value, unit]
        if part != ""
    )


def save_markdown(report: dict, output_path: str) -> None:

    summary = report["summary"]

    lines = [
        "# Startup Pitch Deck Analysis",
        "",
        f"**Company:** {report.get('company_name') or 'Unknown'}",
        f"**Source file:** {report['source_pdf']}",
        "",
        "---",
        "",
        "## Analysis Summary",
        "",
        "| Item | Result |",
        "|---|---:|",
        f"| Total metrics extracted | {summary['total_metrics_extracted']} |",
        f"| Potential inconsistencies | {summary['issues_found']} |",
        f"| Analysis status | {summary['status']} |",
        "",
        "> A report with no flags does not guarantee that all figures are correct.",
        "",
        "---",
        "",
        "## Extracted Metrics",
        "",
    ]

    for category, metrics in report["extracted_metrics"].items():

        lines.extend([
            f"### {category.replace('_', ' ').title()}",
            "",
        ])

        if not metrics:
            lines.extend([
                "No metrics found.",
                "",
            ])
            continue

        lines.extend([
            "| Metric | Value | Period | Status | Category / Round | Page | Confidence |",
            "|---|---:|---|---|---|---:|---|",
        ])

        for metric in metrics:

            category_detail = (
                metric.get("population_type")
                or metric.get("funding_round")
                or "N/A"
            )

            lines.append(
                "| "
                + " | ".join([
                    _clean_table_text(metric.get("metric_label")),
                    _clean_table_text(_format_value(metric)),
                    _clean_table_text(metric.get("period")),
                    _clean_table_text(metric.get("metric_status")),
                    _clean_table_text(category_detail),
                    _clean_table_text(metric.get("page")),
                    _clean_table_text(metric.get("confidence")),
                ])
                + " |"
            )

        lines.extend([
            "",
            "**Supporting evidence:**",
            "",
        ])

        for metric in metrics:

            page = metric.get("page") or "N/A"
            evidence = _clean_table_text(
                metric.get("evidence") or "No evidence available"
            )

            lines.append(
                f"- **Page {page}:** {evidence}"
            )

        lines.append("")

    # Extraction notes
    lines.extend([
        "---",
        "",
        "## Extraction Notes",
        "",
    ])

    notes = report.get("extraction_notes", [])

    if notes:
        lines.extend([
            f"- {_clean_table_text(note)}"
            for note in notes
        ])
    else:
        lines.append("No additional extraction notes.")

    lines.append("")

    # Potential inconsistencies
    lines.extend([
        "---",
        "",
        "## Potential Inconsistencies",
        "",
    ])

    if not report["inconsistencies"]:

        lines.extend([
            "No rule-based inconsistencies were flagged.",
            "",
        ])

    else:

        for index, issue in enumerate(
            report["inconsistencies"],
            start=1
        ):

            lines.extend([
                f"### {index}. {issue['metric']}",
                "",
                f"**Category:** {issue['category']}",
                "",
                f"**Severity:** {issue['severity'].upper()}",
                "",
                issue["explanation"],
                "",
                "**Reported values:**",
                "",
                "| Page | Value | Period | Evidence |",
                "|---:|---:|---|---|",
            ])

            for item in issue["values"]:

                lines.append(
                    "| "
                    + " | ".join([
                        _clean_table_text(item.get("page")),
                        _clean_table_text(_format_value(item)),
                        _clean_table_text(item.get("period")),
                        _clean_table_text(item.get("evidence")),
                    ])
                    + " |"
                )

            lines.append("")

    # Limitations
    lines.extend([
        "---",
        "",
        "## Limitations",
        "",
    ])

    lines.extend([
        f"- {limitation}"
        for limitation in report["limitations"]
    ])

    lines.extend([
        "",
        "---",
        "",
        "*Generated by Startup Pitch Deck Analyzer.*",
    ])

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )
