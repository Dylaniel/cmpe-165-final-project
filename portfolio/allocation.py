"""Turn weights into integer cents and basis points (docs/SPEC.md section 7).

Serves FR-10, FR-13 and NFR-3. Uses the largest-remainder method (D6), so
amounts always sum exactly to the total and percentages to exactly 10000 bp.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from fractions import Fraction

BASIS_POINTS_TOTAL = 10_000  # 10000 bp == 100.00%


def _check_weights(weights: Mapping[str, float]) -> None:
    """Raise ValueError for empty, negative, non-finite or all-zero weights."""
    if len(weights) == 0:
        raise ValueError("weights must not be empty")
    for ticker, w in weights.items():
        if not math.isfinite(w):
            raise ValueError(f"weight for {ticker} is not finite: {w!r}")
        if w < 0:
            raise ValueError(f"weight for {ticker} is negative: {w!r}")
    if sum(Fraction(w) for w in weights.values()) == 0:
        raise ValueError("weights must not all be zero")


def _check_total(total_cents: int) -> None:
    if isinstance(total_cents, bool) or not isinstance(total_cents, int):
        raise ValueError(f"total must be an integer, got {total_cents!r}")
    if total_cents < 0:
        raise ValueError(f"total must not be negative, got {total_cents}")


def _largest_remainder(total: int, weights: Mapping[str, float]) -> dict[str, int]:
    """Largest-remainder split of an integer total (SPEC section 7)."""
    exact = {t: Fraction(w) for t, w in weights.items()}
    weight_sum = sum(exact.values())
    shares = {t: total * w / weight_sum for t, w in exact.items()}  # exact
    base = {t: s.numerator // s.denominator for t, s in shares.items()}
    leftover = total - sum(base.values())
    assert 0 <= leftover < len(weights), "largest-remainder invariant broken"
    # Largest remainder first; ties by ticker, alphabetical.
    order = sorted(shares, key=lambda t: (-(shares[t] - base[t]), t))
    result = dict(base)
    for ticker in order[:leftover]:
        result[ticker] += 1
    return result


def normalize_weights(weights: Mapping[str, float]) -> dict[str, float]:
    """Scale weights so they sum to 1.

    Args:
        weights: Ticker -> raw non-negative weight.

    Returns:
        Ticker -> weight / sum(weights), same keys.

    Raises:
        ValueError: if weights is empty, has a negative or non-finite value,
            or sums to zero.

    Serves: FR-10 (D6: normalize before any money math).
    """
    _check_weights(weights)
    total = sum(Fraction(w) for w in weights.values())
    return {t: float(Fraction(w) / total) for t, w in weights.items()}


def allocate_cents(total_cents: int, weights: Mapping[str, float]) -> dict[str, int]:
    """Split total_cents across tickers by the largest-remainder method.

    Steps (SPEC section 7): normalize, take each exact Fraction share, floor it,
    then give the leftover cents one each to the largest remainders, breaking
    ties by ticker, alphabetical.

    Args:
        total_cents: The amount to split, in integer cents.
        weights: Ticker -> weight. Normalized first.

    Returns:
        Ticker -> integer cents. The values sum exactly to total_cents.

    Serves: FR-10, AC-3.
    """
    _check_total(total_cents)
    _check_weights(weights)
    return _largest_remainder(total_cents, weights)


def weights_to_basis_points(weights: Mapping[str, float]) -> dict[str, int]:
    """Convert weights to basis points by the largest-remainder method.

    Same method as allocate_cents with a total of BASIS_POINTS_TOTAL.

    Args:
        weights: Ticker -> weight. Normalized first.

    Returns:
        Ticker -> integer basis points. The values sum exactly to 10000.

    Serves: FR-10, AC-3.
    """
    _check_weights(weights)
    return _largest_remainder(BASIS_POINTS_TOTAL, weights)


def equal_weights(tickers: Sequence[str]) -> dict[str, float]:
    """Equal weight 1/N on each of N tickers (D8).

    Args:
        tickers: Any non-empty list of distinct tickers.

    Returns:
        Ticker -> 1/N.

    Raises:
        ValueError: if tickers is empty or has duplicates.

    Serves: FR-13, AC-7.
    """
    if len(tickers) == 0:
        raise ValueError("tickers must not be empty")
    if len(set(tickers)) != len(tickers):
        raise ValueError("tickers must be distinct")
    return {t: 1 / len(tickers) for t in tickers}
