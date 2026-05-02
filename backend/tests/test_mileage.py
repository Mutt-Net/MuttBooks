from backend.mileage import calculate_allowance


def test_all_miles_at_lower_rate():
    assert calculate_allowance(100.0, 0.0) == 45.00


def test_all_miles_at_upper_rate():
    assert calculate_allowance(100.0, 10000.0) == 25.00


def test_miles_spanning_tier_boundary():
    assert calculate_allowance(200.0, 9900.0) == 70.00


def test_exactly_at_tier_boundary_before():
    assert calculate_allowance(1.0, 9999.0) == 0.45


def test_exactly_at_tier_boundary_after():
    assert calculate_allowance(1.0, 10000.0) == 0.25


def test_zero_miles():
    assert calculate_allowance(0.0, 0.0) == 0.00


def test_result_rounded_to_pence():
    assert calculate_allowance(3.0, 0.0) == 1.35
