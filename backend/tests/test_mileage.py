from backend.mileage import calculate_allowance


def test_all_miles_at_lower_rate():
    # 100 miles, no prior miles → 100 × £0.45 = £45.00
    assert calculate_allowance(100.0, 0.0) == 45.00


def test_all_miles_at_upper_rate():
    # Already over 10,000 miles → all at £0.25
    assert calculate_allowance(100.0, 10000.0) == 25.00


def test_miles_spanning_tier_boundary():
    # 9,900 prior; 200 new → 100 at £0.45 + 100 at £0.25 = £45 + £25 = £70.00
    assert calculate_allowance(200.0, 9900.0) == 70.00


def test_exactly_at_tier_boundary_before():
    # 9,999 prior; 1 new → 1 at £0.45 = £0.45
    assert calculate_allowance(1.0, 9999.0) == 0.45


def test_exactly_at_tier_boundary_after():
    # 10,000 prior; 1 new → 1 at £0.25 = £0.25
    assert calculate_allowance(1.0, 10000.0) == 0.25


def test_zero_miles():
    assert calculate_allowance(0.0, 0.0) == 0.00


def test_result_rounded_to_pence():
    # 3 miles at lower rate = £1.35 (exact, no rounding needed — but checks float safety)
    assert calculate_allowance(3.0, 0.0) == 1.35
