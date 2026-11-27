"""Geographical utility functions used by the graph and A* search."""
from math import radians, sin, cos, asin, sqrt

EARTH_RADIUS_KM = 6371.0088

def haversine_km(point_a, point_b):
    """Return great-circle distance in kilometres between (lat, lng) pairs."""
    lat1, lon1 = point_a
    lat2, lon2 = point_b
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    value = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(value))
