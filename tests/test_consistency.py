from types import SimpleNamespace
from src.pitchdeck_analyzer.consistency import check_consistency


def metric(value, label, period=None, page=1, unit=None):
    return SimpleNamespace(value=value, metric_label=label, period=period,
                           page=page, evidence=f"slide says {value}", unit=unit)


def test_flags_funding_conflict_and_revenue_run_rate():
    extraction = SimpleNamespace(
        revenue_metrics=[
            metric(100000, "monthly revenue", "monthly", 3),
            metric(1500000, "annual revenue", "FY annual", 4),
            metric(1200000, "ARR", "annualized", 4),
        ],
        user_metrics=[],
        funding_asks=[
            metric(2000000, "funding ask", "seed", 5),
            metric(1500000, "funding ask", "seed", 6),
        ],
    )
    issues = check_consistency(extraction)
    assert any(i["type"] == "conflicting_repeated_metric" for i in issues)
    assert any(i["type"] == "revenue_run_rate_mismatch" for i in issues)
