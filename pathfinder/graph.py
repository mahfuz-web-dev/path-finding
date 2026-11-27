"""A manually designed, connected 16-node graph around central Dhaka.

Edge weights are straight-line great-circle distances, not live road distances.
The graph topology is intentionally predefined for demonstrating algorithms.
"""
from .utils import haversine_km

NODES = {
    "A": {"name": "Lalbagh Fort", "lat": 23.7188, "lng": 90.3880},
    "B": {"name": "Dhakeshwari Temple", "lat": 23.7207, "lng": 90.3830},
    "C": {"name": "New Market", "lat": 23.7330, "lng": 90.3842},
    "D": {"name": "Azimpur", "lat": 23.7270, "lng": 90.3850},
    "E": {"name": "Dhaka University (TSC)", "lat": 23.7336, "lng": 90.3953},
    "F": {"name": "Shahbagh", "lat": 23.7389, "lng": 90.3957},
    "G": {"name": "Ramna Park", "lat": 23.7365, "lng": 90.4020},
    "H": {"name": "Bangladesh Secretariat", "lat": 23.7305, "lng": 90.4070},
    "I": {"name": "High Court", "lat": 23.7255, "lng": 90.3990},
    "J": {"name": "Motijheel", "lat": 23.7330, "lng": 90.4170},
    "K": {"name": "Paltan", "lat": 23.7360, "lng": 90.4120},
    "L": {"name": "Kakrail", "lat": 23.7390, "lng": 90.4100},
    "M": {"name": "Karwan Bazar", "lat": 23.7500, "lng": 90.3910},
    "N": {"name": "Farmgate", "lat": 23.7570, "lng": 90.3890},
    "O": {"name": "Tejgaon", "lat": 23.7620, "lng": 90.3990},
    "P": {"name": "Banglamotor", "lat": 23.7460, "lng": 90.4030},
}

# Undirected connections. These are a teaching graph, not a road-network dataset.
CONNECTIONS = [
    ("A", "B"), ("A", "D"), ("B", "C"), ("B", "D"),
    ("C", "D"), ("C", "E"), ("D", "E"),
    ("E", "F"), ("E", "I"), ("F", "G"), ("F", "M"),
    ("G", "H"), ("G", "L"), ("H", "I"), ("H", "J"),
    ("I", "K"), ("J", "K"), ("K", "L"),
    ("L", "P"), ("M", "N"), ("M", "P"), ("N", "O"),
    ("O", "P"), ("F", "P"), ("P", "K"),
]

def build_graph():
    graph = {node_id: {} for node_id in NODES}
    for left, right in CONNECTIONS:
        a = NODES[left]
        b = NODES[right]
        weight = haversine_km((a["lat"], a["lng"]), (b["lat"], b["lng"]))
        graph[left][right] = weight
        graph[right][left] = weight
    return graph

GRAPH = build_graph()

def serialize_nodes():
    return [
        {"id": node_id, **details}
        for node_id, details in NODES.items()
    ]

def serialize_edges():
    return [
        {"from": left, "to": right, "distance_km": round(GRAPH[left][right], 3)}
        for left, right in CONNECTIONS
    ]
