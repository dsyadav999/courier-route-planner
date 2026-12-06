"""Command-line entry point for the Intelligent Courier Planning System.

Usage:
    python src/main.py --data data/small_dataset.json
    python src/main.py --data data/small_dataset.json --two-opt --show-dp
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dataset import load_dataset          # noqa: E402
from knapsack import format_dp_table, knapsack_greedy  # noqa: E402
from planner import plan_delivery         # noqa: E402


def banner(title: str) -> None:
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def main() -> None:
    ap = argparse.ArgumentParser(description="Intelligent courier planning system")
    ap.add_argument("--data", default="data/small_dataset.json")
    ap.add_argument("--sort", choices=["merge", "quick", "builtin"], default="merge")
    ap.add_argument("--two-opt", action="store_true", help="also run 2-opt improvement")
    ap.add_argument("--show-dp", action="store_true", help="print the DP table")
    args = ap.parse_args()

    graph, parcels, depot, capacity = load_dataset(args.data)
    r = plan_delivery(graph, parcels, depot, capacity, args.sort, args.two_opt)

    banner(f"INPUT: {len(parcels)} parcels | {len(graph.nodes)} locations | capacity {capacity} kg")

    banner("PHASE 2a  Parcels sorted by deadline, then priority (merge sort)"
           if args.sort == "merge" else f"PHASE 2a  Parcels sorted ({args.sort})")
    print(f"{'ID':<7}{'Dest':<8}{'Wt(kg)':>7}{'Prio':>6}{'Deadline(h)':>13}")
    for p in r.sorted_parcels:
        print(f"{p.pid:<7}{p.dest:<8}{p.weight:>7}{p.priority:>6}{p.deadline:>13.1f}")

    banner("PHASE 2b  Knapsack DP - parcels loaded for this trip")
    if args.show_dp:
        print(format_dp_table(r.sorted_parcels, r.dp_table))
        print()
    print(f"Selected parcels : {', '.join(p.pid for p in r.selected)}")
    print(f"Total weight     : {r.total_weight} / {capacity} kg")
    print(f"Total value      : {r.best_value}")
    gv, _ = knapsack_greedy(r.sorted_parcels, capacity)
    print(f"(Greedy baseline value: {gv} -> DP gain: {r.best_value - gv:+d})")
    print(f"Left for next trip: {', '.join(p.pid for p in r.left_over) or '-'}")

    banner("PHASE 3  Route (Dijkstra distances + nearest-neighbour TSP)")
    print(f"Delivery stops   : {', '.join(r.stops[1:])}")
    print(f"Stop order       : {' -> '.join(r.route)}")
    print(f"Road path        : {' -> '.join(r.full_path)}")
    print(f"Route length     : {r.route_km:.1f} km")
    if args.two_opt:
        print(f"After 2-opt      : {' -> '.join(r.optimised_route)}  ({r.optimised_km:.1f} km)")

    banner("RUNTIME of major steps")
    for step, sec in r.timings.items():
        print(f"{step:<20}{sec * 1000:>10.4f} ms")


if __name__ == "__main__":
    main()
