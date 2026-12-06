"""Phase 2a - Parcel prioritisation using sorting algorithms.

Merge sort is the primary algorithm: it is stable, O(n log n) in every case
and therefore predictable for large parcel lists. Quick sort and Python's
built-in Timsort are included so the benchmark can compare them.
"""
from typing import Callable, List, Sequence, TypeVar

T = TypeVar("T")


def parcel_key(p):
    """Sort key: earliest deadline first, then highest priority, then lightest."""
    return (p.deadline, -p.priority, p.weight)


def merge_sort(items: Sequence[T], key: Callable[[T], object] = lambda x: x) -> List[T]:
    """Stable top-down merge sort. Time O(n log n), space O(n)."""
    n = len(items)
    if n <= 1:
        return list(items)
    mid = n // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    merged: List[T] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):  # <= keeps the sort stable
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort(items: Sequence[T], key: Callable[[T], object] = lambda x: x) -> List[T]:
    """Quick sort (median-of-three pivot). Average O(n log n), worst O(n^2)."""
    arr = list(items)

    def _sort(lo: int, hi: int) -> None:
        while lo < hi:
            mid = (lo + hi) // 2
            # median of three pivot selection avoids worst case on sorted input
            trio = sorted([(key(arr[lo]), lo), (key(arr[mid]), mid), (key(arr[hi]), hi)])
            pivot_idx = trio[1][1]
            arr[pivot_idx], arr[hi] = arr[hi], arr[pivot_idx]
            pivot = key(arr[hi])
            i = lo
            for j in range(lo, hi):
                if key(arr[j]) < pivot:
                    arr[i], arr[j] = arr[j], arr[i]
                    i += 1
            arr[i], arr[hi] = arr[hi], arr[i]
            # recurse into the smaller half, loop on the larger (bounded stack)
            if i - lo < hi - i:
                _sort(lo, i - 1)
                lo = i + 1
            else:
                _sort(i + 1, hi)
                hi = i - 1

    _sort(0, len(arr) - 1)
    return arr


def prioritise_parcels(parcels, algorithm: str = "merge"):
    """Return parcels ordered by delivery urgency."""
    if algorithm == "merge":
        return merge_sort(parcels, parcel_key)
    if algorithm == "quick":
        return quick_sort(parcels, parcel_key)
    if algorithm == "builtin":
        return sorted(parcels, key=parcel_key)
    raise ValueError(f"unknown sorting algorithm: {algorithm}")
