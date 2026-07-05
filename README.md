# ParkHive Real-Time Spot Matching Engine

A standalone geospatial ranking algorithm: given a driver's location and a list of candidate
parking spots with live availability, it returns the best-matched spots ranked by a weighted
combination of distance, price, and occupancy risk.

## Why this exists
This is the algorithmic core behind ParkHive's "2 spots at Krishna, 2 min away" responses —
decoupled from the WhatsApp bot and operator dashboard so it can be tested, tuned, and reasoned
about independently.

## How it works
1. **Distance** — Haversine formula computes real-world great-circle distance between driver and
   each spot's lat/lon.
2. **ETA** — estimated from distance and an assumed average urban driving speed (default 20 km/h,
   reflecting typical Bangalore traffic conditions).
3. **Scoring** — a weighted sum of normalized distance, price, and occupancy-risk components
   (fewer free slots = higher risk of the spot filling up before arrival). Weights default to
   favoring distance most heavily, based on customer discovery findings that users value time
   saved far above small price differences.
4. Fully-occupied spots are excluded automatically.

## Run it
```bash
pip install -r requirements.txt
python demo.py                          # see ranked output for a sample scenario
python -m pytest test_matching_engine.py -v   # run the unit test suite
```

## Tech stack
Python (dataclasses, math), pytest for testing. No external dependencies beyond the standard
library for the core algorithm — deliberately kept dependency-light so it's easy to port into
any backend (Flask, FastAPI, Node via a REST wrapper, etc.).

## Possible extensions
- Swap the naive weighted-sum scoring for a learned ranking model trained on booking-conversion data
- Add real road-network routing (e.g., OSRM) instead of straight-line distance for more accurate ETA
- Expose as a REST endpoint for the operator dashboard / WhatsApp bot to call directly
