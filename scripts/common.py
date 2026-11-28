"""Shared helpers for the data scripts.

Owner: A (Data)
Tasks: D3 (see BUILD.md)
"""

# TODO
#   - load_config(): read ../web/config.json
#   - open_gtfs(name): read a file from data/jadwal/vrn-rnn-gtfs-20261119.zip without extracting
#   - depth(lat, lon, layer) -> int cm via WMS GetFeatureInfo (-9999 -> 0), with JSON cache in scripts/cache/
#   - haversine_m(lat1, lon1, lat2, lon2)
#   - classify(depth_cm) -> 'wet' | 'edge' | 'dry' using config thresholds
