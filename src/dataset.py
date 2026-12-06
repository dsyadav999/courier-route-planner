"""Dataset loading / generation (JSON format).

JSON schema:
{
  "depot": "Depot",
  "capacity": 20,
  "edges":   [["Depot", "A", 4.0], ...],      # undirected road segments in km
  "parcels": [{"pid": "P01", "dest": "A", "weight": 5, "priority": 8, "deadline": 2.0}, ...]
}
"""
import json
import random
from typing import List, Tuple

from graph import Graph
from models import Parcel


def load_dataset(path: str) -> Tuple[Graph, List[Parcel], str, int]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    g = Graph()
    for u, v, w in data["edges"]:
        g.add_edge(u, v, float(w))
    parcels = [Parcel(**p) for p in data["parcels"]]
    return g, parcels, data["depot"], int(data["capacity"])


def generate_dataset(n_parcels: int, n_nodes: int, capacity: int, seed: int = 42) -> dict:
    """Create a random connected road network and a list of parcels.

    A random spanning chain guarantees connectivity; extra random edges add
    alternative routes so that Dijkstra has real choices to make.
    """
    rng = random.Random(seed)
    nodes = ["Depot"] + [f"N{i:03d}" for i in range(1, n_nodes + 1)]
    edges, seen = [], set()

    def add(u, v):
        key = tuple(sorted((u, v)))
        if u != v and key not in seen:
            seen.add(key)
            edges.append([u, v, round(rng.uniform(1.0, 15.0), 1)])

    order = nodes[:]
    rng.shuffle(order)
    for a, b in zip(order, order[1:]):          # spanning chain
        add(a, b)
    for _ in range(n_nodes * 2):                # extra shortcuts
        add(rng.choice(nodes), rng.choice(nodes))

    parcels = []
    for i in range(1, n_parcels + 1):
        parcels.append({
            "pid": f"P{i:04d}",
            "dest": rng.choice(nodes[1:]),
            "weight": rng.randint(1, 12),
            "priority": rng.randint(1, 10),
            "deadline": round(rng.uniform(1.0, 10.0), 1),
        })
    return {"depot": "Depot", "capacity": capacity, "edges": edges, "parcels": parcels}


def save_dataset(data: dict, path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
