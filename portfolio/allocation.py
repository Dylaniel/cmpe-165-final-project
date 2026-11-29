"""Turn weights into integer cents and basis points (docs/SPEC.md section 7).

Serves FR-10, FR-13 and NFR-3. Uses the largest-remainder method (D6), so
amounts always sum exactly to the total and percentages to exactly 10000 bp.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

BASIS_POINTS_TOTAL = 10_000  # 10000 bp == 100.00%
DECIMAL_PRECISION = 50  # significant digits for the exact-share step (SPEC section 7)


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
    raise NotImplementedError


def allocate_cents(total_cents: int, weights: Mapping[str, float]) -> dict[str, int]:
    """Split total_cents across tickers by the largest-remainder method.

    Steps (SPEC section 7): normalize, take each exact Decimal share, floor it,
    then give the leftover cents one each to the largest remainders, breaking
    ties by ticker, alphabetical.

    Args:
        total_cents: The amount to split, in integer cents.
        weights: Ticker -> weight. Normalized first.

    Returns:
        Ticker -> integer cents. The values sum exactly to total_cents.

    Serves: FR-10, AC-3.
    """
    raise NotImplementedError


def weights_to_basis_points(weights: Mapping[str, float]) -> dict[str, int]:
    """Convert weights to basis points by the largest-remainder method.

    Same method as allocate_cents with a total of BASIS_POINTS_TOTAL.

    Args:
        weights: Ticker -> weight. Normalized first.

    Returns:
        Ticker -> integer basis points. The values sum exactly to 10000.

    Serves: FR-10, AC-3.
    """
    raise NotImplementedError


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
    raise NotImplementedError
