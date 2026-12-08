"""Figures about intervals quoted in the decks and lab pages (Lab 4.3, Lab 4.4, Day 4 deck).

    python labs/_tools/wilson_figures.py

Prints the Wilson 95% interval for all-correct runs of 10 and 60 questions, and the smallest
number of all-correct questions whose interval keeps the wrong-answer rate under 5%, 10% and
20%. Uses the same formula as tools/nlq_eval.py.
"""
from __future__ import annotations

import math

Z = 1.96


def wilson(k: int, n: int, z: float = Z) -> tuple[float, float]:
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def needed(tolerance: float) -> int:
    n = 1
    while 1 - wilson(n, n)[0] > tolerance:
        n += 1
    return n


if __name__ == "__main__":
    for k, n in ((10, 10), (9, 10), (7, 10), (60, 60), (50, 60)):
        lo, hi = wilson(k, n)
        print(f"{k} of {n} correct: {lo:.1%} to {hi:.1%}; wrong-answer rate up to {1 - lo:.1%}")
    for t in (0.05, 0.10, 0.20):
        print(f"all correct, wrong-answer rate under {t:.0%}: {needed(t)} questions")
