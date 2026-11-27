# Dhaka Pathfinding Visualizer

A Django + Google Maps academic project demonstrating BFS, DFS, Dijkstra and A* on a manually defined 16-node graph of Dhaka landmarks.

## Important project scope

This is a **teaching graph**, not a live road-routing engine. The nodes are real Dhaka landmarks, but edges are manually selected for graph-algorithm demonstration. Edge weights are great-circle (straight-line) distances calculated with the Haversine formula. Google Maps is used to display the geographical nodes and the algorithm's returned path. The Google Directions API is not used to calculate paths.

## Features

- 16 predefined Dhaka landmark nodes and an undirected weighted graph.
- Source and destination selection.
- BFS, DFS, Dijkstra and A* implemented in Python.
- Django JSON endpoints for nodes, path calculation and algorithm comparison.
- Google Maps markers, graph-edge overlay and calculated route polyline.
- Distance, visited-node count, path-node count and backend execution-time metrics.
- Django tests for graph, algorithms and API endpoints.

## Requirements

- Python 3.10+
- Google Maps JavaScript API key (for the live map)
- Google Cloud billing enabled as required by Google's current Maps Platform terms

## Setup (Windows PowerShell)

```powershell
# 1. Create and enter a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 3. Create local environment configuration
Copy-Item .env.example .env

# 4. Open .env and set GOOGLE_MAPS_API_KEY
# GOOGLE_MAPS_API_KEY=your_actual_key

# 5. Initialize the local Django database
python manage.py migrate

# 6. Run tests
python manage.py test

# 7. Start development server
python manage.py runserver
```

Open http://127.0.0.1:8000/

### If PowerShell blocks virtual environment activation

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Google Maps API key

1. Open https://console.cloud.google.com/
2. Create or select a Google Cloud project.
3. Enable **Maps JavaScript API**.
4. Configure billing according to Google Maps Platform requirements.
5. Create an API key.
6. Restrict the key to the Maps JavaScript API and HTTP referrers such as:
   - `http://127.0.0.1:8000/*`
   - `http://localhost:8000/*`
7. Put the key in `.env` as `GOOGLE_MAPS_API_KEY=...`.
8. Restart the Django server.

The Maps JavaScript key is necessarily sent to the browser. Do not treat it as a server-side secret; protect it with API and HTTP-referrer restrictions. Never commit `.env`.

Without a key, Django APIs and algorithm tests still work, but the interactive Google Map cannot load.

## API

### `GET /api/nodes/`

Returns all graph nodes and undirected edges.

### `POST /api/find-path/`

Request:

```json
{
  "source": "A",
  "destination": "P",
  "algorithm": "dijkstra"
}
```

Supported algorithm values: `bfs`, `dfs`, `dijkstra`, `astar`.

Returns a result containing `path`, `distance_km`, `visited_nodes`, `visited_count`, `path_node_count`, and `execution_time_ms`.

### `POST /api/compare/`

Request:

```json
{
  "source": "A",
  "destination": "P"
}
```

Returns the result from all four algorithms.

Django CSRF middleware is enabled. The frontend obtains the CSRF cookie from Django's rendered page and sends it in the `X-CSRFToken` header.

## Graph and algorithms

- **BFS:** queue-based traversal; returns a path with the fewest edges, not necessarily the lowest total weight.
- **DFS:** stack-based traversal; returns a valid traversal path but does not guarantee optimality.
- **Dijkstra:** priority-queue shortest path for non-negative edge weights.
- **A\*:** uses `f(n) = g(n) + h(n)`, where `g(n)` is travelled graph cost and `h(n)` is Haversine distance to the target. Because each edge weight is the Haversine distance between its endpoints, the heuristic is admissible and consistent.

For a graph with `V` vertices and `E` edges:
- BFS: `O(V + E)`
- DFS: `O(V + E)`
- Dijkstra with a binary heap: `O((V + E) log V)`
- A*: worst-case exponential in search depth depending on heuristic; practical performance depends on graph and heuristic.

## Testing

```powershell
python manage.py test
```

The test suite checks the Haversine calculation, graph node count and undirected weights, path validity, Dijkstra/A* optimal-distance agreement, same-node and invalid-node cases, unreachable paths, and API endpoints.

## Interpretation and limitations

1. This project is not a navigation app and does not model real roads, traffic, turn restrictions or travel time.
2. A straight line between two connected graph nodes is a schematic edge, not a road geometry.
3. Execution times for a small graph can be extremely small and fluctuate with machine load. Compare several runs or larger graphs for meaningful benchmarking.
4. BFS and DFS are not weighted shortest-path algorithms.
5. Google Maps API availability and billing depend on the Google Cloud project configuration.

## Possible future improvements

- Add a road-network dataset and road-distance edge weights.
- Add repeated benchmark runs and average execution time.
- Animate visited nodes and frontier expansion.
- Add a graph editor and allow users to create custom edges.
- Add server-side environment-specific deployment settings.
