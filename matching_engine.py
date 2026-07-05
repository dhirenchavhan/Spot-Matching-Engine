"""
ParkHive Real-Time Spot Matching Engine
-----------------------------------------
Given a driver's coordinates and a list of candidate parking spots (with live availability),
this engine ranks spots by a weighted score of distance, price, and availability confidence —
demonstrating geospatial computation and a scoring algorithm, independent of any UI/bot layer.

Core techniques:
  - Haversine distance for real-world lat/lon distance
  - Simple ETA estimate from distance + average urban driving speed
  - Weighted multi-factor ranking (distance, price, slot availability)
"""

import math
from dataclasses import dataclass


@dataclass
class Spot:
    id: str
    name: str
    lat: float
    lon: float
    price_per_hour: float
    available_slots: int
    total_slots: int


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    """Great-circle distance between two lat/lon points, in kilometers."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def estimate_eta_minutes(distance_km: float, avg_speed_kmph: float = 20.0) -> float:
    """Rough ETA using an average urban driving speed (default: 20 km/h, typical for Bangalore traffic)."""
    if avg_speed_kmph <= 0:
        raise ValueError("avg_speed_kmph must be positive")
    return round((distance_km / avg_speed_kmph) * 60, 1)


def score_spot(spot: Spot, distance_km: float, weights=None) -> float:
    """
    Lower score = better match. Combines:
      - distance (closer is better)
      - price (cheaper is better)
      - occupancy risk (more free slots = more reliable)
    Weights are tunable; defaults favor distance most heavily, matching user research
    showing time-saved is valued far above small price differences.
    """
    weights = weights or {"distance": 0.6, "price": 0.25, "occupancy": 0.15}

    distance_component = distance_km  # km, smaller is better
    price_component = spot.price_per_hour / 100.0  # normalize roughly to 0-1 range
    occupancy_ratio = spot.available_slots / max(spot.total_slots, 1)
    occupancy_component = 1 - occupancy_ratio  # fewer free slots -> higher (worse) score

    return (
        weights["distance"] * distance_component
        + weights["price"] * price_component
        + weights["occupancy"] * occupancy_component
    )


def find_best_matches(driver_lat, driver_lon, spots, top_n=3, weights=None):
    """
    Returns the top_n spots sorted by match score (best first), each annotated with
    distance_km and eta_min, excluding fully-occupied spots.
    """
    candidates = []
    for spot in spots:
        if spot.available_slots <= 0:
            continue
        dist = haversine_km(driver_lat, driver_lon, spot.lat, spot.lon)
        eta = estimate_eta_minutes(dist)
        score = score_spot(spot, dist, weights)
        candidates.append({
            "spot": spot,
            "distance_km": round(dist, 2),
            "eta_min": eta,
            "score": round(score, 4),
        })

    candidates.sort(key=lambda c: c["score"])
    return candidates[:top_n]
