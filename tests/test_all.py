"""Correctness tests. Run:  python -m unittest discover -s tests -v"""
import itertools
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from dataset import generate_dataset, load_dataset  # noqa: E402
from graph import Graph  # noqa: E402
from knapsack import knapsack_dp, knapsack_greedy  # noqa: E402
from models import Parcel  # noqa: E402
from planner import plan_delivery  # noqa: E402
from sorting import merge_sort, parcel_key, quick_sort  # noqa: E402
from tsp import distance_matrix, nearest_neighbour_route, route_length, two_opt  # noqa: E402

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "small_dataset.json")


def parcels_from(ds):
    return [Parcel(**p) for p in ds["parcels"]]


class TestSorting(unittest.TestCase):
    def test_matches_builtin(self):
        ps = parcels_from(generate_dataset(200, 40, 50, seed=1))
        expected = sorted(ps, key=parcel_key)
        self.assertEqual(merge_sort(ps, parcel_key), expected)
        self.assertEqual([parcel_key(p) for p in quick_sort(ps, parcel_key)],
                         [parcel_key(p) for p in expected])

    def test_edge_cases(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([5]), [5])
        self.assertEqual(quick_sort([3, 1, 2]), [1, 2, 3])
        self.assertEqual(merge_sort([2, 2, 1]), [1, 2, 2])

    def test_stability(self):
        data = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        self.assertEqual(merge_sort(data, key=lambda x: x[0]), [(0, "b"), (0, "d"), (1, "a"), (1, "c")])


class TestKnapsack(unittest.TestCase):
    def brute_force(self, ps, cap):
        best = 0
        for r in range(len(ps) + 1):
            for combo in itertools.combinations(ps, r):
                if sum(p.weight for p in combo) <= cap:
                    best = max(best, sum(p.value for p in combo))
        return best

    def test_optimal_vs_brute_force(self):
        rng = random.Random(3)
        for _ in range(30):
            ds = generate_dataset(10, 8, 20, seed=rng.randint(0, 9999))
            ps = parcels_from(ds)
            cap = rng.randint(5, 40)
            val, sel, _ = knapsack_dp(ps, cap)
            self.assertEqual(val, self.brute_force(ps, cap))
            self.assertLessEqual(sum(p.weight for p in sel), cap)
            self.assertEqual(sum(p.value for p in sel), val)

    def test_dp_beats_or_equals_greedy(self):
        ps = parcels_from(generate_dataset(25, 10, 30, seed=11))
        self.assertGreaterEqual(knapsack_dp(ps, 30)[0], knapsack_greedy(ps, 30)[0])

    def test_zero_capacity(self):
        ps = parcels_from(generate_dataset(5, 5, 10, seed=2))
        self.assertEqual(knapsack_dp(ps, 0)[0], 0)


class TestGraph(unittest.TestCase):
    def test_dijkstra_known_graph(self):
        g = Graph()
        for u, v, w in [("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 5), ("C", "D", 8)]:
            g.add_edge(u, v, w)
        d, path = g.shortest_path("A", "D")
        self.assertEqual(d, 8)
        self.assertEqual(path, ["A", "C", "B", "D"])

    def test_unreachable(self):
        g = Graph()
        g.add_edge("A", "B", 1)
        g.add_edge("C", "D", 1)
        with self.assertRaises(ValueError):
            g.shortest_path("A", "D")

    def test_negative_weight_rejected(self):
        with self.assertRaises(ValueError):
            Graph().add_edge("A", "B", -1)


class TestRoute(unittest.TestCase):
    def test_route_visits_all_stops_and_returns(self):
        g, ps, depot, cap = load_dataset(DATA)
        r = plan_delivery(g, ps, depot, cap)
        self.assertEqual(r.route[0], depot)
        self.assertEqual(r.route[-1], depot)
        self.assertEqual(sorted(set(r.route[:-1])), sorted(r.stops))
        self.assertLessEqual(r.total_weight, cap)

    def test_two_opt_never_worse(self):
        ds = generate_dataset(60, 30, 60, seed=5)
        g = Graph()
        for u, v, w in ds["edges"]:
            g.add_edge(u, v, w)
        stops = ["Depot"] + sorted({p["dest"] for p in ds["parcels"]})[:15]
        dist, _ = distance_matrix(g, stops)
        route, km = nearest_neighbour_route(dist, "Depot", stops)
        _, km2 = two_opt(dist, route)
        self.assertLessEqual(km2, km + 1e-9)
        self.assertAlmostEqual(route_length(dist, route), km)


if __name__ == "__main__":
    unittest.main()
