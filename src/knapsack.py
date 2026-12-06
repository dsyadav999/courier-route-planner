"""Phase 2b - Package box filling using 0/1 Knapsack dynamic programming.

The courier van can carry `capacity` kg on one trip. Each parcel has an integer
weight and a value (its priority). We choose the subset that maximises total
priority without exceeding the capacity.
"""
from typing import List, Tuple


def knapsack_dp(parcels: list, capacity: int) -> Tuple[int, list, List[List[int]]]:
    """Bottom-up 0/1 knapsack.

    Returns (best_value, selected_parcels, dp_table).
    dp[i][w] = best value using the first i parcels with weight limit w.
    Time O(n * W), space O(n * W) (full table kept so it can be shown as evidence
    and so the chosen items can be reconstructed).
    """
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        p = parcels[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                      # skip parcel i
            if p.weight <= w:
                take = dp[i - 1][w - p.weight] + p.value  # take parcel i
                if take > dp[i][w]:
                    dp[i][w] = take

    # Reconstruct which parcels were chosen by walking the table backwards.
    selected = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    selected.reverse()
    return dp[n][capacity], selected, dp


def knapsack_greedy(parcels: list, capacity: int) -> Tuple[int, list]:
    """Greedy baseline (value/weight ratio). Fast but not always optimal.

    Used only to demonstrate why dynamic programming is needed.
    """
    chosen, total_w, total_v = [], 0, 0
    for p in sorted(parcels, key=lambda p: p.value / p.weight, reverse=True):
        if total_w + p.weight <= capacity:
            chosen.append(p)
            total_w += p.weight
            total_v += p.value
    return total_v, chosen


def format_dp_table(parcels: list, dp: List[List[int]], max_cols: int = 21) -> str:
    """Pretty-print (a slice of) the DP table for the report."""
    cols = min(len(dp[0]), max_cols)
    header = "parcel\\cap " + " ".join(f"{w:>3}" for w in range(cols))
    lines = [header]
    for i, row in enumerate(dp):
        label = "none" if i == 0 else parcels[i - 1].pid
        lines.append(f"{label:<10} " + " ".join(f"{v:>3}" for v in row[:cols]))
    return "\n".join(lines)
