import json
from django.test import TestCase, Client

from .algorithms import bfs, dfs, dijkstra, astar
from .graph import GRAPH, NODES
from .utils import haversine_km

class GeographyTests(TestCase):
    def test_same_coordinate_distance_is_zero(self):
        self.assertAlmostEqual(haversine_km((23.7, 90.4), (23.7, 90.4)), 0)

    def test_graph_contains_sixteen_nodes(self):
        self.assertEqual(len(NODES), 16)

    def test_graph_is_undirected(self):
        for node, neighbors in GRAPH.items():
            for neighbor, weight in neighbors.items():
                self.assertAlmostEqual(weight, GRAPH[neighbor][node])

class AlgorithmTests(TestCase):
    def test_bfs_finds_route(self):
        result = bfs("A", "P")
        self.assertTrue(result["success"])
        self.assertEqual(result["path"][0], "A")
        self.assertEqual(result["path"][-1], "P")

    def test_dfs_finds_route(self):
        result = dfs("A", "P")
        self.assertTrue(result["success"])

    def test_dijkstra_and_astar_have_same_optimal_distance(self):
        dijkstra_result = dijkstra("A", "P")
        astar_result = astar("A", "P")
        self.assertAlmostEqual(dijkstra_result["distance_km"], astar_result["distance_km"], places=6)

    def test_same_source_and_destination(self):
        for algorithm in (bfs, dfs, dijkstra, astar):
            result = algorithm("A", "A")
            self.assertEqual(result["path"], ["A"])
            self.assertEqual(result["distance_km"], 0)

    def test_invalid_node_raises_value_error(self):
        with self.assertRaises(ValueError):
            dijkstra("UNKNOWN", "A")

    def test_unreachable_node_returns_empty_path(self):
        graph = {"A": {"B": 1}, "B": {"A": 1}, "C": {}}
        result = dijkstra("A", "C", graph)
        self.assertFalse(result["success"])
        self.assertEqual(result["path"], [])

class ApiTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_nodes_endpoint(self):
        response = self.client.get("/api/nodes/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["nodes"]), 16)

    def test_find_path_endpoint(self):
        response = self.client.post(
            "/api/find-path/",
            data=json.dumps({"source": "A", "destination": "P", "algorithm": "astar"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])

    def test_compare_endpoint(self):
        response = self.client.post(
            "/api/compare/",
            data=json.dumps({"source": "A", "destination": "P"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()["results"].keys()), {"bfs", "dfs", "dijkstra", "astar"})
