"""Stock and portfolio calculations (docs/SPEC.md section 4).

Serves FR-5, FR-6, FR-11, FR-13, FR-14 and FR-16. Returns and volatility are
decimal fractions (0.12 means 12%). Money is integer cents; any cent value
derived from a multiplication uses decimal.Decimal with ROUND_HALF_UP (D5).
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping
from decimal import ROUND_HALF_UP, Decimal, localcontext

import pandas as pd

from portfolio.models import ScenarioResult, StockStats

TRADING_DAYS_PER_YEAR = 252  # used to annualize volatility (D4)
DEFAULT_DECLINE = Decimal("0.10")  # the 10% scenario (FR-14)
_DECIMAL_PRECISION = 50  # enough that the final rounding is the only rounding


def _clean_prices(prices, minimum: int) -> list[float]:
    """Return prices as a list of floats, or raise ValueError."""
    try:
        values = list(prices)
    except TypeError as exc:
        raise ValueError("prices must be a sequence of numbers") from exc
    if len(values) < minimum:
        raise ValueError(f"at least {minimum} prices are required, got {len(values)}")
    out: list[float] = []
    for v in values:
        try:
            f = float(v)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"price {v!r} is missing or not a number") from exc
        if not math.isfinite(f):
            raise ValueError(f"price {v!r} is not finite")
        if f <= 0:
            raise ValueError(f"price {v!r} is not positive")
        out.append(f)
    return out


def _check_cents(investment_cents) -> None:
    if isinstance(investment_cents, bool) or not isinstance(investment_cents, int):
        raise ValueError("investment_cents must be an int (integer cents)")
    if investment_cents < 0:
        raise ValueError("investment_cents must not be negative")


def _round_half_up_cents(value: Decimal) -> int:
    """Round a Decimal number of cents to a whole cent, half up."""
    return int(value.to_integral_value(rounding=ROUND_HALF_UP))


def historical_return(prices: pd.Series) -> float:
    """Historical return of one stock over the snapshot period.

    Formula (A§3): (final adjusted close - initial adjusted close) / initial adjusted close.

    Args:
        prices: Adjusted closing prices of one ticker in USD, ordered by date.

    Returns:
        The return as a decimal fraction.

    Serves: FR-5, AC-4.
    """
    values = _clean_prices(prices, 2)
    return float((values[-1] - values[0]) / values[0])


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
    values = _clean_prices(prices, 3)
    daily = [values[i] / values[i - 1] - 1 for i in range(1, len(values))]
    return float(statistics.stdev(daily) * math.sqrt(TRADING_DAYS_PER_YEAR))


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
    price_tickers = set(prices["ticker"])
    meta_tickers = set(metadata["ticker"])
    if price_tickers != meta_tickers:
        only_p = sorted(price_tickers - meta_tickers)
        only_m = sorted(meta_tickers - price_tickers)
        raise ValueError(
            f"tickers differ between prices and metadata: only in prices {only_p}, "
            f"only in metadata {only_m}"
        )
    meta = metadata.set_index("ticker")
    result: list[StockStats] = []
    for ticker in sorted(price_tickers):
        rows = prices[prices["ticker"] == ticker].sort_values("date")
        series = rows["adj_close"]
        try:
            ret = historical_return(series)
            vol = annualized_volatility(series)
        except ValueError as exc:
            raise ValueError(f"{ticker}: {exc}") from exc
        result.append(
            StockStats(
                ticker=str(ticker),
                company_name=str(meta.at[ticker, "company_name"]),
                sector=str(meta.at[ticker, "sector"]),
                historical_return=ret,
                annualized_volatility=vol,
            )
        )
    return result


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
    if len(weights) == 0:
        raise ValueError("weights must not be empty")
    terms = []
    for ticker, w in weights.items():
        if ticker not in returns:
            raise ValueError(f"no return for weighted ticker {ticker!r}")
        terms.append(w * returns[ticker])
    return float(math.fsum(terms))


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
    _check_cents(investment_cents)
    if isinstance(portfolio_return, bool) or not math.isfinite(portfolio_return):
        raise ValueError("portfolio_return must be a finite number")
    with localcontext() as ctx:
        ctx.prec = _DECIMAL_PRECISION
        value = Decimal(investment_cents) * (1 + Decimal(str(portfolio_return)))
        return _round_half_up_cents(value)


def uniform_decline_scenario(
    investment_cents: int, decline: Decimal = DEFAULT_DECLINE
) -> ScenarioResult:
    """Every selected stock declines by the same fraction (default 10%).

    Formula: loss_cents = round_half_up(investment_cents * decline) and
    remaining_cents = investment_cents - loss_cents. Applies to the initial
    investment (assumption O10, decided).

    Args:
        investment_cents: The investment in integer cents.
        decline: The decline as a Decimal fraction, for example Decimal("0.10").

    Returns:
        ScenarioResult whose loss and remaining values sum to investment_cents.

    Serves: FR-14, AC-8.
    """
    _check_cents(investment_cents)
    if not isinstance(decline, Decimal):
        raise ValueError("decline must be a Decimal")
    if not decline.is_finite() or decline < 0 or decline > 1:
        raise ValueError("decline must be between 0 and 1")
    with localcontext() as ctx:
        ctx.prec = _DECIMAL_PRECISION
        loss = _round_half_up_cents(Decimal(investment_cents) * decline)
    return ScenarioResult(loss_cents=loss, remaining_cents=investment_cents - loss)
