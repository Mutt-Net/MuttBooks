RATE_LOWER = 0.45
RATE_UPPER = 0.25
TIER_THRESHOLD = 10_000


def calculate_allowance(miles: float, ytd_miles_before: float) -> float:
    total_after = ytd_miles_before + miles
    if ytd_miles_before >= TIER_THRESHOLD:
        return round(miles * RATE_UPPER, 2)
    if total_after <= TIER_THRESHOLD:
        return round(miles * RATE_LOWER, 2)
    lower_miles = TIER_THRESHOLD - ytd_miles_before
    upper_miles = miles - lower_miles
    return round(lower_miles * RATE_LOWER + upper_miles * RATE_UPPER, 2)
