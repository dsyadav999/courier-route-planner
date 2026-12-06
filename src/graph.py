"""Phase 3a - Weighted graph and Dijkstra's shortest path algorithm."""
import heapq
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

INF = float("inf")


class Graph:
    """Undirected weighted graph stored as an adjacency list.

    Nodes are location names (depot + customers + junctions).
    Edge weights are road distances in km.
    """

    def __init__(self) -> None:
        self.adj: Dict[str, List[Tuple[str, float]]] = defaultdict(list)

    def add_edge(self, u: str, v: str, w: float) -> None:
        if w < 0:
            raise ValueError("Dijkstra requires non-negative edge weights")
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))

    @property
    def nodes(self) -> List[str]:
        return sorted(self.adj)

    def dijkstra(self, source: str) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
        """Single-source shortest paths with a binary heap.

        Time O((V + E) log V). Returns (dist, prev) where prev lets us
        rebuild the actual path.
        """
        dist = {n: INF for n in self.adj}
        prev: Dict[str, Optional[str]] = {n: None for n in self.adj}
        dist[source] = 0.0
        heap = [(0.0, source)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue  # stale heap entry
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
        return dist, prev

    @staticmethod
    def build_path(prev: Dict[str, Optional[str]], target: str) -> List[str]:
        path, node = [], target
        while node is not None:
            path.append(node)
            node = prev[node]
        return path[::-1]

    def shortest_path(self, source: str, target: str) -> Tuple[float, List[str]]:
        dist, prev = self.dijkstra(source)
        if dist[target] == INF:
            raise ValueError(f"{target} is not reachable from {source}")
        return dist[target], self.build_path(prev, target)
