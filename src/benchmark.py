"""Phase 4 - Performance testing: runtime of sorting, knapsack, Dijkstra, TSP.

Run:  python src/benchmark.py
Writes results/benchmark.csv and results/*.png charts.
"""
import csv
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from dataset import generate_dataset  # noqa: E402
from graph import Graph  # noqa: E402
from knapsack import knapsack_dp  # noqa: E402
from models import Parcel  # noqa: E402
from sorting import merge_sort, parcel_key, quick_sort  # noqa: E402
from tsp import distance_matrix, nearest_neighbour_route, two_opt  # noqa: E402

RESULTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")


def timeit(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        s = time.perf_counter()
        out = fn()
        best = min(best, time.perf_counter() - s)
    return best, out


def build(data):
    g = Graph()
    for u, v, w in data["edges"]:
        g.add_edge(u, v, w)
    return g, [Parcel(**p) for p in data["parcels"]]


def main():
    os.makedirs(RESULTS, exist_ok=True)
    sizes = [50, 100, 200, 400, 800]
    rows = []
    for n in sizes:
        data = generate_dataset(n_parcels=n, n_nodes=max(30, n // 2), capacity=100, seed=7)
        g, parcels = build(data)

        t_merge, ordered = timeit(lambda: merge_sort(parcels, parcel_key))
        t_quick, _ = timeit(lambda: quick_sort(parcels, parcel_key))
        t_builtin, _ = timeit(lambda: sorted(parcels, key=parcel_key))
        t_dp, (val, sel, _) = timeit(lambda: knapsack_dp(ordered, 100), repeat=1)

        stops = ["Depot"] + sorted({p.dest for p in sel})
        t_dij, (dist, _) = timeit(lambda: distance_matrix(g, stops), repeat=1)
        t_nn, (route, km) = timeit(lambda: nearest_neighbour_route(dist, "Depot", stops))
        t_2opt, (_, km2) = timeit(lambda: two_opt(dist, route), repeat=1)

        rows.append({
            "parcels": n, "nodes": len(g.nodes), "selected": len(sel), "stops": len(stops),
            "merge_sort_ms": t_merge * 1e3, "quick_sort_ms": t_quick * 1e3,
            "builtin_sort_ms": t_builtin * 1e3, "knapsack_ms": t_dp * 1e3,
            "dijkstra_ms": t_dij * 1e3, "nn_tsp_ms": t_nn * 1e3, "two_opt_ms": t_2opt * 1e3,
            "nn_km": km, "two_opt_km": km2,
        })
        print(f"n={n:<4} sort(m/q/b)={t_merge*1e3:7.2f}/{t_quick*1e3:7.2f}/{t_builtin*1e3:6.3f} ms  "
              f"dp={t_dp*1e3:8.2f} ms  dijkstra={t_dij*1e3:8.2f} ms  nn={t_nn*1e3:6.3f} ms  "
              f"2opt={t_2opt*1e3:8.2f} ms  NN={km:.1f}km -> 2opt={km2:.1f}km")

    with open(os.path.join(RESULTS, "benchmark.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    xs = [r["parcels"] for r in rows]

    # Chart 1: sorting algorithms
    plt.figure(figsize=(6.5, 4))
    for k, lab in [("merge_sort_ms", "Merge sort"), ("quick_sort_ms", "Quick sort"), ("builtin_sort_ms", "Built-in (Timsort)")]:
        plt.plot(xs, [r[k] for r in rows], marker="o", label=lab)
    plt.xlabel("Number of parcels"); plt.ylabel("Runtime (ms)")
    plt.title("Sorting runtime vs input size"); plt.grid(alpha=.3); plt.legend()
    plt.tight_layout(); plt.savefig(os.path.join(RESULTS, "sorting_runtime.png"), dpi=150); plt.close()

    # Chart 2: all major steps (log scale because magnitudes differ widely)
    plt.figure(figsize=(6.5, 4))
    for k, lab in [("merge_sort_ms", "Merge sort"), ("knapsack_ms", "Knapsack DP"),
                   ("dijkstra_ms", "Dijkstra matrix"), ("nn_tsp_ms", "Nearest-neighbour"),
                   ("two_opt_ms", "2-opt")]:
        plt.plot(xs, [max(r[k], 1e-4) for r in rows], marker="o", label=lab)
    plt.yscale("log"); plt.xlabel("Number of parcels"); plt.ylabel("Runtime (ms, log scale)")
    plt.title("Runtime of major pipeline steps"); plt.grid(alpha=.3, which="both"); plt.legend(fontsize=8, loc="upper left")
    plt.tight_layout(); plt.savefig(os.path.join(RESULTS, "pipeline_runtime.png"), dpi=150); plt.close()

    # Chart 3: route quality NN vs 2-opt
    plt.figure(figsize=(6.5, 4))
    plt.bar([str(x) for x in xs], [r["nn_km"] for r in rows], width=.4, label="Nearest-neighbour", align="edge")
    plt.bar([str(x) for x in xs], [r["two_opt_km"] for r in rows], width=-.4, label="NN + 2-opt", align="edge")
    plt.xlabel("Number of parcels"); plt.ylabel("Route length (km)")
    plt.title("Route length: NN vs NN + 2-opt"); plt.legend(); plt.grid(axis="y", alpha=.3)
    plt.tight_layout(); plt.savefig(os.path.join(RESULTS, "route_quality.png"), dpi=150); plt.close()
    print("\nSaved results/benchmark.csv and 3 charts.")


if __name__ == "__main__":
    main()
