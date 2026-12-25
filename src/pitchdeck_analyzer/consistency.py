
from itertools import combinations
import re


def _normalize(value):
    if not value:
        return ""

    return " ".join(
        str(value).lower().replace("_", " ").split()
    )


def _amount(metric):
    if metric.value is None:
        return None

    value = float(metric.value)
    unit = _normalize(metric.unit)

    if unit in {"k", "thousand", "thousands"}:
        value *= 1_000
    elif unit in {"m", "million", "millions"}:
        value *= 1_000_000
    elif unit in {"b", "billion", "billions"}:
        value *= 1_000_000_000

    return value


def _metric_status(metric):
    status = _normalize(
        getattr(metric, "metric_status", None)
    )

    if status in {"actual", "projected", "target"}:
        return status

    text = " ".join([
        _normalize(metric.metric_label),
        _normalize(metric.period),
        _normalize(metric.evidence),
    ])

    if re.search(
        r"\b(projected|projection|forecast|expected|estimated)\b",
        text,
    ):
        return "projected"

    if re.search(
        r"\b(target|goal|aim|objective)\b",
        text,
    ):
        return "target"

    return "unknown"


def _currency(metric):
    return _normalize(
        getattr(metric, "currency", None)
    ).upper()


def _metric_details(metric):
    return {
        "value": metric.value,
        "unit": metric.unit,
        "currency": getattr(metric, "currency", None),
        "period": metric.period,
        "metric_status": _metric_status(metric),
        "population_type": getattr(
            metric, "population_type", None
        ),
        "page": metric.page,
        "evidence": metric.evidence,
        "confidence": getattr(
            metric, "confidence", "medium"
        ),
    }


def _spread(first, second):
    if first <= 0 or second <= 0:
        return 0

    return abs(first - second) / max(first, second)


def _funding_context(metric):
    context = (
        getattr(metric, "funding_round", None)
        or metric.period
    )

    normalized = _normalize(context)

    if normalized in {
        "", "n/a", "na", "none",
        "unknown", "not specified", "not available"
    }:
        return ""

    return normalized


def check_consistency(extraction, tolerance: float = 0.05):

    issues = []

    # RULE 1: Repeated revenue and user metrics

    groups = [
        ("revenue", extraction.revenue_metrics),
        ("users", extraction.user_metrics),
    ]

    for category, metrics in groups:

        grouped_metrics = {}

        for metric in metrics:

            if metric.value is None:
                continue

            label = _normalize(metric.metric_label)
            period = _normalize(metric.period)
            status = _metric_status(metric)

            # Don't compare metrics without a known period.
            if not label or not period:
                continue

            population = ""

            if category == "users":
                population = _normalize(
                    getattr(metric, "population_type", None)
                )

                # Don't compare user metrics when their
                # population type is unknown.
                if not population:
                    continue

            key = (
                label,
                period,
                status,
                population,
            )

            grouped_metrics.setdefault(key, []).append(metric)

        for key, entries in grouped_metrics.items():

            if len(entries) < 2:
                continue

            amounts = [
                _amount(metric)
                for metric in entries
            ]

            if any(
                amount is None or amount <= 0
                for amount in amounts
            ):
                continue

            difference = (
                max(amounts) - min(amounts)
            ) / max(amounts)

            if difference > tolerance:

                issues.append({
                    "type": "conflicting_repeated_metric",
                    "severity": "high",
                    "category": category,
                    "metric": key[0],
                    "values": [
                        _metric_details(metric)
                        for metric in entries
                    ],
                    "explanation": (
                        f"The deck reports different values for "
                        f"'{key[0]}' within the same reporting "
                        f"period and metric context. "
                        f"The relative difference is "
                        f"{difference:.1%}. Verify the original slides."
                    ),
                })

    # RULE 2: Funding ask comparison

    funding = [
        metric
        for metric in extraction.funding_asks
        if metric.value is not None
        and _amount(metric) is not None
        and _amount(metric) > 0
    ]

    for first, second in combinations(funding, 2):

        first_currency = _currency(first)
        second_currency = _currency(second)

        # Both currencies must be known and identical.
        if (
            not first_currency
            or first_currency != second_currency
        ):
            continue

        first_context = _funding_context(first)
        second_context = _funding_context(second)

        # Skip if both known contexts are different.
        if (
            first_context
            and second_context
            and first_context != second_context
        ):
            continue

        # Skip if both contexts are unknown.
        if not first_context and not second_context:
            continue

        first_amount = _amount(first)
        second_amount = _amount(second)

        difference = _spread(
            first_amount,
            second_amount,
        )

        if difference > tolerance:

            issues.append({
                "type": "conflicting_funding_asks",
                "severity": "high",
                "category": "funding",
                "metric": "funding ask",
                "values": [
                    _metric_details(first),
                    _metric_details(second),
                ],
                "explanation": (
                    f"The deck states different funding amounts "
                    f"that may relate to the same funding context: "
                    f"{first_currency} {first_amount:,.0f} and "
                    f"{second_currency} {second_amount:,.0f}. "
                    f"The relative difference is {difference:.1%}. "
                    f"At least one funding context is missing or "
                    f"unspecified. Manually verify the original slides."
                ),
            })

    # RULE 3: Monthly revenue vs ARR / annualized revenue

    monthly_metrics = [
        metric
        for metric in extraction.revenue_metrics
        if metric.value is not None
        and "month" in _normalize(metric.period)
        and _metric_status(metric) == "actual"
    ]

    annualized_metrics = [
        metric
        for metric in extraction.revenue_metrics
        if metric.value is not None
        and (
            "arr" in _normalize(metric.metric_label)
            or "annualized" in _normalize(metric.period)
            or "run rate" in _normalize(metric.metric_label)
            or "run rate" in _normalize(metric.period)
        )
        and _metric_status(metric) == "actual"
    ]

    for monthly in monthly_metrics:

        monthly_amount = _amount(monthly)

        if monthly_amount is None or monthly_amount <= 0:
            continue

        annualized_amount = monthly_amount * 12

        for annual in annualized_metrics:

            annual_amount = _amount(annual)

            if annual_amount is None or annual_amount <= 0:
                continue

            monthly_currency = _currency(monthly)
            annual_currency = _currency(annual)

            if (
                not monthly_currency
                or monthly_currency != annual_currency
            ):
                continue

            difference = _spread(
                annualized_amount,
                annual_amount,
            )

            if difference > tolerance:

                issues.append({
                    "type": "revenue_run_rate_mismatch",
                    "severity": "medium",
                    "category": "revenue",
                    "metric": "monthly revenue vs annualized revenue",
                    "values": [
                        _metric_details(monthly),
                        _metric_details(annual),
                    ],
                    "explanation": (
                        f"Monthly revenue of "
                        f"{monthly_amount:,.0f} annualizes to "
                        f"{annualized_amount:,.0f}, while the deck "
                        f"states {annual_amount:,.0f} for "
                        f"'{annual.metric_label}'. "
                        f"The relative difference is {difference:.1%}. "
                        f"Verify whether both figures represent "
                        f"the same reporting context."
                    ),
                })

    return issues
