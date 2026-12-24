
from collections import defaultdict


def _amount(metric):
    if metric.value is None:
        return None

    value = float(metric.value)
    unit = (metric.unit or "").lower()

    if unit in {"k", "thousand", "thousands"}:
        value *= 1_000
    elif unit in {"m", "million", "millions"}:
        value *= 1_000_000

    return value


def check_consistency(extraction, tolerance: float = 0.05) -> list[dict]:
    """
    Detect:
    1. Repeated metrics with different values.
    2. Conflicting funding asks, even when labels differ.
    3. Potential monthly revenue vs annualized revenue mismatches.

    Different user populations are never compared.
    """

    issues = []

    groups = [
        ("revenue", extraction.revenue_metrics),
        ("users", extraction.user_metrics),
        ("funding", extraction.funding_asks),
    ]

    # Rule 1: Compare repeated metrics with matching labels.
    for category, metrics in groups:
        by_label = defaultdict(list)

        for metric in metrics:
            if metric.value is not None:
                key = " ".join(
                    metric.metric_label.lower().replace("_", " ").split()
                )
                by_label[key].append(metric)

        for label, entries in by_label.items():
            values = [_amount(m) for m in entries]
            values = [v for v in values if v is not None]

            if len(values) > 1 and max(values) > 0:
                spread = (max(values) - min(values)) / max(values)

                if spread > tolerance:
                    issues.append({
                        "type": "conflicting_repeated_metric",
                        "severity": "high",
                        "category": category,
                        "metric": label,
                        "values": [
                            {
                                "value": m.value,
                                "unit": m.unit,
                                "page": m.page,
                                "evidence": m.evidence,
                            }
                            for m in entries
                        ],
                        "explanation": (
                            f"The deck gives different values for '{label}'. "
                            f"The relative difference is {spread:.1%}."
                        ),
                    })

    # Rule 2: Compare all funding asks, even when their labels differ.
    funding = [
        m for m in extraction.funding_asks
        if m.value is not None
    ]

    for i, first in enumerate(funding):
        for second in funding[i + 1:]:
            first_amount = _amount(first)
            second_amount = _amount(second)

            if (
                first_amount is None
                or second_amount is None
                or first_amount <= 0
                or second_amount <= 0
            ):
                continue

          # Do not compare different currencies.
            first_currency = (getattr(first, "currency", None) or "").upper()
            second_currency = (getattr(second, "currency", None) or "").upper()

            if first_currency != second_currency:
                  continue

            spread = abs(first_amount - second_amount) / max(
                first_amount, second_amount
            )

            if spread > tolerance:
                issues.append({
                    "type": "conflicting_funding_asks",
                    "severity": "high",
                    "category": "funding",
                    "metric": "funding ask",
                    "values": [
                        {
                            "value": first.value,
                            "currency": getattr(first, "currency", None),
                            "page": first.page,
                            "evidence": first.evidence,
                        },
                        {
                            "value": second.value,
                            "currency": getattr(second, "currency", None),
                            "page": second.page,
                            "evidence": second.evidence,
                        },
                    ],
                    "explanation": (
                        f"The deck states different funding asks: "
                        f"{first_amount:,.0f} and {second_amount:,.0f}. "
                        f"The relative difference is {spread:.1%}. "
                        "Verify which funding amount is correct."
                    ),
                })

    # Rule 3: Compare monthly revenue annualized with ARR/annual revenue.
    monthly = [
        m for m in extraction.revenue_metrics
        if m.value is not None
        and "month" in (m.period or "").lower()
    ]

    annual = [
        m for m in extraction.revenue_metrics
        if m.value is not None and (
            "arr" in m.metric_label.lower()
            or "annual" in (m.period or "").lower()
            or "year" in (m.period or "").lower()
        )
    ]

    for m in monthly:
        monthly_annualized = _amount(m) * 12

        for a in annual:
            annual_value = _amount(a)

            if annual_value and max(monthly_annualized, annual_value) > 0:
                spread = abs(
                    monthly_annualized - annual_value
                ) / max(monthly_annualized, annual_value)

                if spread > tolerance:
                    issues.append({
                        "type": "revenue_run_rate_mismatch",
                        "severity": "medium",
                        "category": "revenue",
                        "metric": "monthly revenue vs annualized revenue",
                        "values": [
                            {
                                "value": m.value,
                                "unit": m.unit,
                                "period": m.period,
                                "page": m.page,
                                "evidence": m.evidence,
                            },
                            {
                                "value": a.value,
                                "unit": a.unit,
                                "period": a.period,
                                "page": a.page,
                                "evidence": a.evidence,
                            },
                        ],
                        "explanation": (
                            f"Monthly revenue annualizes to "
                            f"{monthly_annualized:,.0f}, but the deck "
                            f"also states {annual_value:,.0f} for "
                            f"{a.metric_label}. Check whether these refer "
                            "to the same reporting period and definition."
                        ),
                    })

    return issues
