"""Draw the small sample road network with the planned route highlighted.

Run:  python src/visualize.py      ->  results/route_map.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from dataset import load_dataset  # noqa: E402
from planner import plan_delivery  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Hand-placed coordinates for the 10-node sample map (layout only, not to scale).
POS = {
    "Depot": (0, 0), "A": (-2, 1.5), "B": (1.5, 1), "J1": (3, 2), "E": (5, 2),
    "D": (3.5, 3.5), "C": (-1, 4), "F": (1.5, 5), "G": (5.5, 4.5), "H": (6.5, 0),
}


def main():
    graph, parcels, depot, cap = load_dataset(os.path.join(ROOT, "data", "small_dataset.json"))
    r = plan_delivery(graph, parcels, depot, cap, use_two_opt=True)
    used = {frozenset(e) for e in zip(r.full_path, r.full_path[1:])}

    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    seen = set()
    for u, nbrs in graph.adj.items():
        for v, w in nbrs:
            key = frozenset((u, v))
            if key in seen:
                continue
            seen.add(key)
            (x1, y1), (x2, y2) = POS[u], POS[v]
            hot = key in used
            ax.plot([x1, x2], [y1, y2], color="#d62728" if hot else "#b0b0b0",
                    lw=2.6 if hot else 1.2, zorder=1)
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{w:g}", fontsize=8, ha="center", va="center",
                    bbox=dict(fc="white", ec="none", pad=0.8), zorder=2)

    stop_order = {s: i for i, s in enumerate(r.route[:-1])}
    for n, (x, y) in POS.items():
        if n == depot:
            c = "#1f77b4"
        elif n in r.stops:
            c = "#2ca02c"
        else:
            c = "#e0e0e0"
        ax.scatter([x], [y], s=620, color=c, zorder=3, edgecolor="black", linewidth=.8)
        label = n if n not in stop_order or n == depot else f"{n}\n#{stop_order[n]}"
        ax.text(x, y, label, ha="center", va="center", fontsize=8, zorder=4,
                color="white" if n in r.stops else "black", fontweight="bold")

    ax.set_title(f"Planned route (nearest-neighbour): {r.route_km:.0f} km  -  red = roads driven, "
                 "numbers = km, #k = visit order", fontsize=9)
    ax.axis("off")
    plt.tight_layout()
    out = os.path.join(ROOT, "results", "route_map.png")
    plt.savefig(out, dpi=150)
    print("saved", out)


if __name__ == "__main__":
    main()
