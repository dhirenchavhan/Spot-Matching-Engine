"""
Demo script — run to see the matching engine rank sample spots for a driver in Koramangala, Bangalore.

    python demo.py
"""

from matching_engine import Spot, find_best_matches

# Driver location: Koramangala Forum Mall (approx)
DRIVER_LAT, DRIVER_LON = 12.9345, 77.6101

SAMPLE_SPOTS = [
    Spot("s1", "Krishna Parking Lot", 12.9352, 77.6118, price_per_hour=60, available_slots=3, total_slots=10),
    Spot("s2", "Silver Oak Complex", 12.9280, 77.6250, price_per_hour=40, available_slots=1, total_slots=8),
    Spot("s3", "Sarjapur Junction Lot", 12.9010, 77.6850, price_per_hour=35, available_slots=6, total_slots=20),
    Spot("s4", "Forum Basement", 12.9346, 77.6109, price_per_hour=80, available_slots=0, total_slots=15),
    Spot("s5", "Jyoti Nivas Lot", 12.9370, 77.6135, price_per_hour=45, available_slots=4, total_slots=12),
]

if __name__ == "__main__":
    matches = find_best_matches(DRIVER_LAT, DRIVER_LON, SAMPLE_SPOTS, top_n=3)
    print("Top matches for driver near Koramangala Forum Mall:\n")
    for i, m in enumerate(matches, 1):
        s = m["spot"]
        print(
            f"{i}. {s.name} — {m['distance_km']} km ({m['eta_min']} min ETA), "
            f"₹{s.price_per_hour}/hr, {s.available_slots}/{s.total_slots} free "
            f"[score={m['score']}]"
        )
