"""Stock and portfolio calculations (docs/SPEC.md section 4).

Serves FR-5, FR-6, FR-11, FR-13, FR-14 and FR-16. Returns and volatility are
decimal fractions (0.12 means 12%). Money is integer cents; any cent value
derived from a multiplication uses decimal.Decimal with ROUND_HALF_UP (D5).
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal

import pandas as pd

from portfolio.models import ScenarioResult, StockStats

TRADING_DAYS_PER_YEAR = 252  # used to annualize volatility (D4)
DEFAULT_DECLINE = Decimal("0.10")  # the 10% scenario (FR-14)


def historical_return(prices: pd.Series) -> float:
    """Historical return of one stock over the snapshot period.

    Formula (A§3): (final adjusted close - initial adjusted close) / initial adjusted close.

    Args:
        prices: Adjusted closing prices of one ticker in USD, ordered by date.

    Returns:
        The return as a decimal fraction.

    Serves: FR-5, AC-4.
    """
    raise NotImplementedError


def annualized_volatility(prices: pd.Series) -> float:
    """Annualized volatility of one stock (D4).

    Formula: sample standard deviation (n - 1) of daily simple returns
    p_t / p_{t-1} - 1, multiplied by sqrt(TRADING_DAYS_PER_YEAR).

    Args:
        prices: Adjusted closing prices of one ticker in USD, ordered by date.

    Returns:
        The volatility as a decimal fraction.

    Serves: FR-16.
    """
    raise NotImplementedError


def analyze_universe(prices: pd.DataFrame, metadata: pd.DataFrame) -> list[StockStats]:
    """Compute StockStats for every ticker in the snapshot.

    Args:
        prices: Output of data_loader.load_prices.
        metadata: Output of data_loader.load_metadata.

    Returns:
        One StockStats per ticker, sorted by ticker. The sector comes from
        metadata (FR-6).

    Serves: FR-5, FR-6, FR-7, FR-16.
    """
    raise NotImplementedError


def portfolio_return(weights: Mapping[str, float], returns: Mapping[str, float]) -> float:
    """Portfolio return as the weighted sum of stock returns (A§3).

    Formula: R = sum(w_i * r_i).

    Args:
        weights: Ticker -> normalized nominal weight (sums to 1).
        returns: Ticker -> historical return (decimal fraction). Must contain
            every ticker in weights.

    Returns:
        The portfolio return as a decimal fraction.

    Serves: FR-11, FR-13, AC-5, AC-7.
    """
    raise NotImplementedError


def estimated_final_value_cents(investment_cents: int, portfolio_return: float) -> int:
    """Estimated final value of the investment.

    Formula: round_half_up(investment_cents * (1 + R)), computed with Decimal,
    with R converted as Decimal(str(R)) (SPEC section 4).

    Args:
        investment_cents: The investment in integer cents.
        portfolio_return: R as a decimal fraction.

    Returns:
        The estimated final value in integer cents.

    Serves: FR-13, AC-7.
    """
    raise NotImplementedError


def uniform_decline_scenario(
    investment_cents: int, decline: Decimal = DEFAULT_DECLINE
) -> ScenarioResult:
    """Every selected stock declines by the same fraction (default 10%).

    Formula: loss_cents = round_half_up(investment_cents * decline) and
    remaining_cents = investment_cents - loss_cents. Applies to the initial
    investment (assumption O10, TBD (group decision)).

    Args:
        investment_cents: The investment in integer cents.
        decline: The decline as a Decimal fraction, for example Decimal("0.10").

    Returns:
        ScenarioResult whose loss and remaining values sum to investment_cents.

    Serves: FR-14, AC-8.
    """
    raise NotImplementedError
