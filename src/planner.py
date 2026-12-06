"""Integration layer: sort -> knapsack -> Dijkstra -> nearest-neighbour TSP."""
import time
from dataclasses import dataclass, field
from typing import Dict, List

from graph import Graph
from knapsack import knapsack_dp
from sorting import prioritise_parcels
from tsp import distance_matrix, expand_route, nearest_neighbour_route, two_opt


@dataclass
class PlanResult:
    sorted_parcels: list
    selected: list
    left_over: list
    best_value: int
    total_weight: int
    stops: List[str]
    route: List[str]
    full_path: List[str]
    route_km: float
    optimised_route: List[str] = field(default_factory=list)
    optimised_km: float = 0.0
    dp_table: list = field(default_factory=list)
    timings: Dict[str, float] = field(default_factory=dict)


def plan_delivery(graph: Graph, parcels: list, depot: str, capacity: int,
                  sort_algo: str = "merge", use_two_opt: bool = False) -> PlanResult:
    """Run the full pipeline for ONE delivery trip and time each step."""
    t = {}

    s = time.perf_counter()
    ordered = prioritise_parcels(parcels, sort_algo)
    t["sorting"] = time.perf_counter() - s

    s = time.perf_counter()
    best_value, selected, dp = knapsack_dp(ordered, capacity)
    t["knapsack_dp"] = time.perf_counter() - s
    chosen_ids = {p.pid for p in selected}
    left_over = [p for p in ordered if p.pid not in chosen_ids]

    # unique delivery points of the selected parcels, depot first
    stops = [depot] + sorted({p.dest for p in selected if p.dest != depot})

    s = time.perf_counter()
    dist, prev = distance_matrix(graph, stops)
    t["dijkstra_matrix"] = time.perf_counter() - s

    s = time.perf_counter()
    route, km = nearest_neighbour_route(dist, depot, stops)
    t["nearest_neighbour"] = time.perf_counter() - s

    result = PlanResult(
        sorted_parcels=ordered, selected=selected, left_over=left_over,
        best_value=best_value, total_weight=sum(p.weight for p in selected),
        stops=stops, route=route, full_path=expand_route(prev, route),
        route_km=km, dp_table=dp, timings=t,
    )
    if use_two_opt:
        s = time.perf_counter()
        result.optimised_route, result.optimised_km = two_opt(dist, route)
        t["two_opt"] = time.perf_counter() - s
    return result
