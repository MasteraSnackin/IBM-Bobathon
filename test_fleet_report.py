"""Tests for the nightly fleet report."""

from fleet_report import fleet_summary

SAMPLE = [
    {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
    {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
]


def test_summary_counts_due_cars():
    # Only VOS-4471 is nearly worn, so exactly one car is due.
    assert fleet_summary(SAMPLE)["due"] == 1


def test_summary_survives_car_without_reading():
    # VOS-7788 has no "last_service_km" (see fleet_sample.json): no crash, not flagged,
    # and it is left out of the average instead of being counted as 0.
    fleet = SAMPLE + [{"id": "VOS-7788", "odometer": 92000}]
    summary = fleet_summary(fleet)
    assert summary["count"] == 3
    assert summary["due"] == 1
    assert abs(summary["average_wear"] - (14900 / 15000 * 100 + 3400 / 15000 * 100) / 2) < 1e-9
