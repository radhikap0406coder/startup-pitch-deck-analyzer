
from types import SimpleNamespace

from src.pitchdeck_analyzer.consistency import check_consistency


def metric(
    value,
    label,
    period=None,
    page=1,
    unit=None,
    currency="USD",
    status="actual",
    population_type=None,
    funding_round=None,
):
    return SimpleNamespace(
        value=value,
        metric_label=label,
        period=period,
        page=page,
        evidence=f"Slide says {value}",
        unit=unit,
        currency=currency,
        metric_status=status,
        population_type=population_type,
        funding_round=funding_round,
        confidence="high",
    )


def extraction(
    revenue=None,
    users=None,
    funding=None,
):
    return SimpleNamespace(
        revenue_metrics=revenue or [],
        user_metrics=users or [],
        funding_asks=funding or [],
    )


def test_flags_conflicting_funding_asks():

    data = extraction(
        funding=[
            metric(2_000_000, "funding ask", "seed", page=5),
            metric(1_500_000, "funding ask", "seed", page=6),
        ]
    )

    issues = check_consistency(data)

    assert any(
        issue["type"] == "conflicting_funding_asks"
        for issue in issues
    )


def test_flags_funding_conflict_when_one_round_is_missing():

    data = extraction(
        funding=[
            metric(
                2_000_000,
                "funding amount",
                page=5,
                funding_round="Seed",
            ),
            metric(
                1_500_000,
                "funding ask",
                page=6,
            ),
        ]
    )

    issues = check_consistency(data)

    assert any(
        issue["type"] == "conflicting_funding_asks"
        for issue in issues
    )


def test_does_not_compare_different_funding_rounds():

    data = extraction(
        funding=[
            metric(
                2_000_000,
                "funding ask",
                page=5,
                funding_round="Seed",
            ),
            metric(
                1_500_000,
                "funding ask",
                page=6,
                funding_round="Series A",
            ),
        ]
    )

    issues = check_consistency(data)

    assert not any(
        issue["type"] == "conflicting_funding_asks"
        for issue in issues
    )


def test_flags_monthly_revenue_vs_arr_mismatch():

    data = extraction(
        revenue=[
            metric(
                100_000,
                "monthly revenue",
                "monthly",
                page=3,
            ),
            metric(
                1_500_000,
                "ARR",
                "annualized",
                page=4,
            ),
        ]
    )

    issues = check_consistency(data)

    assert any(
        issue["type"] == "revenue_run_rate_mismatch"
        for issue in issues
    )


def test_does_not_compare_different_reporting_periods():

    data = extraction(
        revenue=[
            metric(
                150_000,
                "revenue",
                "October 2011",
                page=5,
            ),
            metric(
                288_000,
                "revenue",
                "January 2012",
                page=6,
            ),
        ]
    )

    issues = check_consistency(data)

    assert not any(
        issue["type"] == "conflicting_repeated_metric"
        for issue in issues
    )


def test_does_not_compare_actual_and_projected_metrics():

    data = extraction(
        revenue=[
            metric(
                150_000,
                "revenue",
                "January 2012",
                page=5,
                status="actual",
            ),
            metric(
                300_000,
                "revenue",
                "January 2012",
                page=6,
                status="projected",
            ),
        ]
    )

    issues = check_consistency(data)

    assert not any(
        issue["type"] == "conflicting_repeated_metric"
        for issue in issues
    )


def test_does_not_compare_different_user_populations():

    data = extraction(
        users=[
            metric(
                50_000,
                "users",
                "January 2026",
                page=4,
                population_type="registered users",
            ),
            metric(
                10_000,
                "users",
                "January 2026",
                page=5,
                population_type="paying users",
            ),
        ]
    )

    issues = check_consistency(data)

    assert not any(
        issue["type"] == "conflicting_repeated_metric"
        for issue in issues
    )


def test_does_not_compare_funding_asks_in_different_currencies():

    data = extraction(
        funding=[
            metric(
                2_000_000,
                "funding ask",
                "seed",
                currency="USD",
            ),
            metric(
                1_500_000,
                "funding ask",
                "seed",
                currency="INR",
            ),
        ]
    )

    issues = check_consistency(data)

    assert not any(
        issue["type"] == "conflicting_funding_asks"
        for issue in issues
    )


def test_does_not_compare_funding_without_currency():

    data = extraction(
        funding=[
            metric(
                2_000_000,
                "funding ask",
                "seed",
                currency=None,
            ),
            metric(
                1_500_000,
                "funding ask",
                "seed",
                currency=None,
            ),
        ]
    )

    issues = check_consistency(data)

    assert not any(
        issue["type"] == "conflicting_funding_asks"
        for issue in issues
    )


def test_flags_repeated_metric_in_same_context():

    data = extraction(
        revenue=[
            metric(
                100_000,
                "monthly revenue",
                "January 2026",
                page=3,
            ),
            metric(
                150_000,
                "monthly revenue",
                "January 2026",
                page=5,
            ),
        ]
    )

    issues = check_consistency(data)

    assert any(
        issue["type"] == "conflicting_repeated_metric"
        for issue in issues
    )
