"""Tests for the service rule."""

from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT, needs_service, wear_percent


def test_almost_due_car_is_flagged():
    # A car at 14,900 of its 15,000 km window is about 99% worn and MUST be flagged.
    assert needs_service({"id": "VOS-4471", "odometer": 14900, "last_service_km": 0}) is True


def test_missing_reading_is_not_treated_as_zero():
    # A car with NO last-service reading must not be treated as fully worn.
    assert needs_service({"id": "VOS-7788", "odometer": 92000}) is False


def test_wear_at_14900_km_is_99_33_percent():
    assert round(wear_percent(14900, 15000), 2) == 99.33


def test_rules_are_unchanged():
    assert SERVICE_INTERVAL_KM == 15000
    assert WARN_AT_PERCENT == 80
