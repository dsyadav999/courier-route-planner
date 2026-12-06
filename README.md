# Intelligent Courier Route Planner (Capstone)

A Python prototype that, given a list of parcels and a road network, produces

1. a **priority-ordered parcel list** (merge sort),
2. an **optimal packing plan** for one delivery trip (0/1 knapsack dynamic programming),
3. the **shortest road distances** between delivery points (Dijkstra), and
4. an **ordered delivery route** (nearest-neighbour TSP approximation, optional 2-opt improvement),

and benchmarks the runtime of each step.

## Pipeline

```
parcels.json ──► Merge sort ──► Knapsack DP ──► Dijkstra (all stops) ──► Nearest-neighbour TSP ──► route + km
 (deadline,        (urgent        (best set       (distance matrix        (stop order,              (+ optional
  priority)         first)         for van)        + real road paths)      returns to depot)          2-opt)
```

## Project structure

```
courier-route-planner/
├── src/
│   ├── models.py         Parcel dataclass (weight, priority, deadline, knapsack value)
│   ├── sorting.py        merge sort, quick sort, parcel ordering key
│   ├── knapsack.py       0/1 knapsack DP (+ table, reconstruction, greedy baseline)
│   ├── graph.py          weighted graph + Dijkstra (binary heap)
│   ├── tsp.py            distance matrix, nearest-neighbour, 2-opt, path expansion
│   ├── planner.py        integrates all steps and times each one
│   ├── dataset.py        JSON loader and random dataset generator
│   ├── make_datasets.py  writes data/small_dataset.json and data/large_dataset.json
│   ├── main.py           command-line application
│   ├── benchmark.py      runtime experiments + charts
│   └── visualize.py      draws the sample route map
├── data/                 small (10 parcels) and large (200 parcels) sample datasets
├── tests/test_all.py     11 unit tests (brute-force check of DP, Dijkstra, routes ...)
├── results/              benchmark.csv, charts, saved program output, route map
├── docs/screenshots/     terminal screenshots used in the report
└── docs/Capstone_Report.pdf
```

## Requirements

* Python 3.9+
* `matplotlib` (only for `benchmark.py` and `visualize.py`) — `pip install -r requirements.txt`

The core algorithms use only the Python standard library.

## How to run

```bash
# 1. (optional) regenerate sample datasets
python src/make_datasets.py

# 2. run the planner on the small dataset, with the DP table and 2-opt improvement
python src/main.py --data data/small_dataset.json --show-dp --two-opt

# 3. run on the larger dataset, choosing the sorting algorithm
python src/main.py --data data/large_dataset.json --sort quick --two-opt

# 4. run the unit tests
python -m unittest discover -s tests -v

# 5. performance benchmark (writes results/benchmark.csv and charts)
python src/benchmark.py

# 6. route map image
python src/visualize.py
```

## Dataset format (JSON)

```json
{
  "depot": "Depot",
  "capacity": 20,
  "edges":   [["Depot", "A", 4], ["A", "B", 5]],
  "parcels": [{"pid": "P01", "dest": "A", "weight": 5, "priority": 8, "deadline": 2.0}]
}
```

* `weight` – integer kg, used as the knapsack weight
* `priority` – 1–10, higher is more important
* `deadline` – hours from start of day, smaller is more urgent
* Knapsack **value** = `priority + round(12 / deadline)`, so urgent parcels are favoured.

## Algorithms and complexity

| Step | Algorithm | Time | Space |
|------|-----------|------|-------|
| Parcel sorting | Merge sort (stable) | O(n log n) | O(n) |
| Box filling | 0/1 knapsack DP | O(n·W) | O(n·W) |
| Shortest paths | Dijkstra with binary heap | O((V+E) log V) per source | O(V) |
| Route | Nearest-neighbour TSP | O(k²) for k stops | O(k²) |
| Improvement (optional) | 2-opt local search | O(k²) per pass | O(k) |

## Sample result (small dataset)

```
Selected parcels : P08, P01, P02, P04, P07   (20 / 20 kg, value 53)
Stop order       : Depot -> B -> A -> D -> G -> H -> Depot   (43.0 km)
After 2-opt      : Depot -> A -> B -> D -> G -> H -> Depot   (40.0 km)
```

## Assumptions and limitations

* One vehicle, one trip; parcels that do not fit are reported as "left for next trip".
* The road network is undirected with non-negative distances (km); travel time is not modelled.
* Nearest-neighbour is a heuristic and is not guaranteed to be optimal; 2-opt improves it but is also a heuristic.
* Deadlines influence which parcels are loaded and in what order they are considered, but the route is optimised for distance, not for meeting each deadline.

## Possible future work

Multiple vehicles / multiple trips, time windows, directed edges and traffic, A* search, Christofides or Held–Karp for the TSP step, and a web or map front-end.
