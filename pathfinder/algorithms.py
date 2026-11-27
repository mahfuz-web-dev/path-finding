"""Four graph pathfinding algorithms with comparable result metadata."""
from collections import deque
from heapq import heappush, heappop
from itertools import count
from time import perf_counter

from .graph import GRAPH, NODES
from .utils import haversine_km

SUPPORTED_ALGORITHMS = {"bfs", "dfs", "dijkstra", "astar"}

def _validate(graph, source, destination):
    if source not in graph:
        raise ValueError(f"Unknown source node: {source}")
    if destination not in graph:
        raise ValueError(f"Unknown destination node: {destination}")

def _reconstruct_path(parent, source, destination):
    if source == destination:
        return [source]
    if destination not in parent:
        return []
    path = []
    current = destination
    while current is not None:
        path.append(current)
        if current == source:
            break
        current = parent.get(current)
    if path[-1] != source:
        return []
    return list(reversed(path))

def _path_distance(path, graph):
    return sum(graph[a][b] for a, b in zip(path, path[1:]))

def _result(algorithm, path, visited, elapsed_ms, graph):
    return {
        "algorithm": algorithm,
        "path": path,
        "distance_km": round(_path_distance(path, graph), 3) if path else None,
        "visited_nodes": visited,
        "visited_count": len(visited),
        "path_node_count": len(path),
        "execution_time_ms": round(elapsed_ms, 4),
        "success": bool(path),
    }

def bfs(source, destination, graph=GRAPH):
    _validate(graph, source, destination)
    started = perf_counter()
    queue = deque([source])
    parent = {source: None}
    visited = []
    while queue:
        current = queue.popleft()
        visited.append(current)
        if current == destination:
            break
        for neighbor in graph[current]:
            if neighbor not in parent:
                parent[neighbor] = current
                queue.append(neighbor)
    path = _reconstruct_path(parent, source, destination)
    return _result("bfs", path, visited, (perf_counter() - started) * 1000, graph)

def dfs(source, destination, graph=GRAPH):
    _validate(graph, source, destination)
    started = perf_counter()
    stack = [source]
    parent = {source: None}
    visited = []
    while stack:
        current = stack.pop()
        if current in visited:
            continue
        visited.append(current)
        if current == destination:
            break
        # Reverse insertion gives deterministic traversal order.
        for neighbor in reversed(list(graph[current].keys())):
            if neighbor not in parent:
                parent[neighbor] = current
                stack.append(neighbor)
    path = _reconstruct_path(parent, source, destination)
    return _result("dfs", path, visited, (perf_counter() - started) * 1000, graph)

def dijkstra(source, destination, graph=GRAPH):
    _validate(graph, source, destination)
    started = perf_counter()
    distances = {node: float("inf") for node in graph}
    distances[source] = 0.0
    parent = {source: None}
    visited = []
    tie = count()
    heap = [(0.0, next(tie), source)]
    settled = set()
    while heap:
        distance, _, current = heappop(heap)
        if current in settled:
            continue
        settled.add(current)
        visited.append(current)
        if current == destination:
            break
        for neighbor, weight in graph[current].items():
            candidate = distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                parent[neighbor] = current
                heappush(heap, (candidate, next(tie), neighbor))
    path = _reconstruct_path(parent, source, destination)
    return _result("dijkstra", path, visited, (perf_counter() - started) * 1000, graph)

def astar(source, destination, graph=GRAPH):
    _validate(graph, source, destination)
    started = perf_counter()
    target = NODES[destination]
    def heuristic(node_id):
        node = NODES[node_id]
        return haversine_km((node["lat"], node["lng"]), (target["lat"], target["lng"]))

    g_score = {node: float("inf") for node in graph}
    g_score[source] = 0.0
    parent = {source: None}
    visited = []
    closed = set()
    tie = count()
    heap = [(heuristic(source), next(tie), source)]
    while heap:
        _, _, current = heappop(heap)
        if current in closed:
            continue
        closed.add(current)
        visited.append(current)
        if current == destination:
            break
        for neighbor, weight in graph[current].items():
            tentative = g_score[current] + weight
            if tentative < g_score[neighbor]:
                g_score[neighbor] = tentative
                parent[neighbor] = current
                heappush(heap, (tentative + heuristic(neighbor), next(tie), neighbor))
    path = _reconstruct_path(parent, source, destination)
    return _result("astar", path, visited, (perf_counter() - started) * 1000, graph)

ALGORITHMS = {
    "bfs": bfs,
    "dfs": dfs,
    "dijkstra": dijkstra,
    "astar": astar,
}

def find_path(source, destination, algorithm):
    algorithm = (algorithm or "").lower()
    if algorithm not in ALGORITHMS:
        raise ValueError("Unsupported algorithm. Choose bfs, dfs, dijkstra, or astar.")
    return ALGORITHMS[algorithm](source, destination)

def compare_algorithms(source, destination):
    return {
        name: function(source, destination)
        for name, function in ALGORITHMS.items()
    }
