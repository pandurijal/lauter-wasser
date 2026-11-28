"""Build web/data/stops.json and web/data/summary.json from GTFS + LfU flood model.

Owner: A (Data)
Tasks: D2, D4, D5, D6, D7, D8 (see BUILD.md)
"""

# TODO
#   - D2 city stops: stop_id starts with de:07312:, group by de:07312:NNNN
#   - D4 depth for every platform x 3 scenarios, group = max
#   - D5 lines and departures per hour (reference day Wed 2026-12-02)
#   - D7 nearest dry stop within config.dry_search_radius_m
#   - D6 write web/data/stops.json and web/data/summary.json (format: BUILD.md section 3)
