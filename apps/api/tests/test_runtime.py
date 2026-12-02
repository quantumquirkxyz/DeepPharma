from app.risk import calculate_coverage


def test_adr057_coverage_uses_valid_days():
    assert calculate_coverage(20, 10, 5) == 10.0


def test_adr057_missing_consumption_is_indeterminate():
    assert calculate_coverage(20, None, None) is None
    assert calculate_coverage(20, 0, 30) is None


def test_adr057_rejects_data_outside_window():
    assert calculate_coverage(20, 10, 31) is None
