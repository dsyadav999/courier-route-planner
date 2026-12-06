"""Phase 3b - Nearest-neighbour TSP approximation on top of Dijkstra distances.

TSP is NP-hard, so we use the nearest-neighbour heuristic: from the current
stop always drive to the closest unvisited stop, then return to the depot.
Complexity O(k^2) for k stops (after k Dijkstra runs to build the distance
matrix). It is not optimal but is typically 15-25% above optimal, which is an
acceptable trade-off for a real-time planner.
"""
from typing import Dict, List, Tuple

from graph import Graph


def distance_matrix(graph: Graph, stops: List[str]) -> Tuple[Dict[str, Dict[str, float]], Dict[str, Dict]]:
    """Run Dijkstra from every stop; return pairwise distances and prev maps."""
    dist_all, prev_all = {}, {}
    for s in stops:
        d, p = graph.dijkstra(s)
        dist_all[s] = {t: d[t] for t in stops}
        prev_all[s] = p
    return dist_all, prev_all


def nearest_neighbour_route(dist: Dict[str, Dict[str, float]], depot: str, stops: List[str]) -> Tuple[List[str], float]:
    """Return (ordered stop list starting & ending at depot, total length)."""
    unvisited = set(s for s in stops if s != depot)
    route, total, current = [depot], 0.0, depot
    while unvisited:
        # tie-break on name so results are deterministic
        nxt = min(unvisited, key=lambda s: (dist[current][s], s))
        total += dist[current][nxt]
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    total += dist[current][depot]
    route.append(depot)
    return route, total


def route_length(dist: Dict[str, Dict[str, float]], route: List[str]) -> float:
    return sum(dist[a][b] for a, b in zip(route, route[1:]))


def two_opt(dist: Dict[str, Dict[str, float]], route: List[str]) -> Tuple[List[str], float]:
    """Optional improvement: 2-opt local search (used in Phase 4 optimisation)."""
    best = route[:]
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 2):
            for j in range(i + 1, len(best) - 1):
                cand = best[:i] + best[i:j + 1][::-1] + best[j + 1:]
                if route_length(dist, cand) < route_length(dist, best) - 1e-9:
                    best, improved = cand, True
    return best, route_length(dist, best)


def expand_route(prev_all: Dict[str, Dict], route: List[str]) -> List[str]:
    """Expand the stop-to-stop route into the full road path (with junctions)."""
    full = [route[0]]
    for a, b in zip(route, route[1:]):
        path = Graph.build_path(prev_all[a], b)
        full.extend(path[1:])
    return full
