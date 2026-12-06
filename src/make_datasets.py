"""Create the sample datasets in data/.  Run once:  python src/make_datasets.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dataset import generate_dataset, save_dataset  # noqa: E402

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

SMALL = {
    "depot": "Depot",
    "capacity": 20,
    "edges": [
        ["Depot", "A", 4], ["Depot", "B", 2], ["A", "B", 5], ["A", "C", 10],
        ["B", "D", 8], ["B", "J1", 3], ["J1", "E", 2], ["C", "F", 3],
        ["D", "E", 2], ["D", "F", 6], ["E", "G", 7], ["F", "G", 2],
        ["G", "H", 4], ["H", "Depot", 12], ["C", "J1", 6],
    ],
    "parcels": [
        {"pid": "P01", "dest": "A", "weight": 5, "priority": 8, "deadline": 2.0},
        {"pid": "P02", "dest": "B", "weight": 3, "priority": 4, "deadline": 3.0},
        {"pid": "P03", "dest": "C", "weight": 7, "priority": 9, "deadline": 2.0},
        {"pid": "P04", "dest": "D", "weight": 4, "priority": 5, "deadline": 4.5},
        {"pid": "P05", "dest": "E", "weight": 6, "priority": 7, "deadline": 3.0},
        {"pid": "P06", "dest": "F", "weight": 7, "priority": 6, "deadline": 5.0},
        {"pid": "P07", "dest": "G", "weight": 2, "priority": 3, "deadline": 6.0},
        {"pid": "P08", "dest": "H", "weight": 6, "priority": 10, "deadline": 1.5},
        {"pid": "P09", "dest": "A", "weight": 3, "priority": 2, "deadline": 8.0},
        {"pid": "P10", "dest": "D", "weight": 5, "priority": 6, "deadline": 4.5},
    ],
}

if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    save_dataset(SMALL, os.path.join(DATA, "small_dataset.json"))
    save_dataset(generate_dataset(200, 60, 100, seed=2026), os.path.join(DATA, "large_dataset.json"))
    print("datasets written to", DATA)
