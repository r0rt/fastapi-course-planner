"""0/1 knapsack for course selection under a credit budget."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class KnapsackItem:
    """Single selectable item."""

    item_id: int
    weight: int
    value: int


def knapsack_01(items: list[KnapsackItem], capacity: int) -> tuple[list[int], int, int]:
    """
    Classic 0/1 knapsack via dynamic programming.

    Returns (selected_ids, total_weight, total_value).
    """
    if capacity <= 0 or not items:
        return [], 0, 0

    n = len(items)
    weights = [it.weight for it in items]
    values = [it.value for it in items]

    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = weights[i - 1], values[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if wi <= w:
                cand = dp[i - 1][w - wi] + vi
                if cand > dp[i][w]:
                    dp[i][w] = cand

    w = capacity
    chosen: list[int] = []
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(items[i - 1].item_id)
            w -= weights[i - 1]

    chosen.reverse()
    by_id = {it.item_id: it for it in items}
    total_weight = sum(by_id[i].weight for i in chosen)
    total_value = sum(by_id[i].value for i in chosen)
    return chosen, total_weight, total_value
