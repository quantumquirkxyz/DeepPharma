from app.domain.risk import calculate_coverage


def test_calculate_coverage_is_pure_domain_logic() -> None:
    assert calculate_coverage(20, 10, 5) == 10.0


def test_calculate_coverage_returns_indeterminate_for_missing_or_invalid_data() -> None:
    assert calculate_coverage(20, None, None) is None
    assert calculate_coverage(20, 0, 30) is None
    assert calculate_coverage(20, 10, 31) is None
