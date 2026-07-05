"""
Unit tests for the matching engine.
    python -m pytest test_matching_engine.py -v
"""

import pytest
from matching_engine import Spot, haversine_km, estimate_eta_minutes, find_best_matches


def test_haversine_zero_distance():
    assert haversine_km(12.93, 77.61, 12.93, 77.61) == pytest.approx(0.0, abs=1e-6)


def test_haversine_known_distance():
    # Bangalore MG Road to Koramangala Forum, roughly ~5-6 km
    d = haversine_km(12.9756, 77.6068, 12.9345, 77.6101)
    assert 4.0 < d < 7.0


def test_eta_scales_with_distance():
    eta_short = estimate_eta_minutes(1.0)
    eta_long = estimate_eta_minutes(10.0)
    assert eta_long > eta_short


def test_eta_rejects_invalid_speed():
    with pytest.raises(ValueError):
        estimate_eta_minutes(5.0, avg_speed_kmph=0)


def test_full_spots_excluded():
    spots = [
        Spot("a", "Full Lot", 12.93, 77.61, 50, available_slots=0, total_slots=10),
        Spot("b", "Open Lot", 12.94, 77.62, 50, available_slots=2, total_slots=10),
    ]
    matches = find_best_matches(12.93, 77.61, spots, top_n=5)
    assert len(matches) == 1
    assert matches[0]["spot"].id == "b"


def test_closer_spot_ranks_higher_when_price_equal():
    spots = [
        Spot("near", "Near Lot", 12.9346, 77.6102, price_per_hour=50, available_slots=5, total_slots=10),
        Spot("far", "Far Lot", 12.99, 77.70, price_per_hour=50, available_slots=5, total_slots=10),
    ]
    matches = find_best_matches(12.9345, 77.6101, spots, top_n=2)
    assert matches[0]["spot"].id == "near"
