"""Comparison and scenario tests (docs/SPEC.md sections 4 and 8, AC-7, AC-8, FR-13, FR-14).

Expected values are literals or independent calculations (csv module, Fraction,
integer arithmetic), never taken from the code under test.
"""

import csv
import math
import random
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import pytest

from portfolio.allocation import equal_weights
from portfolio.analytics import (
    estimated_final_value_cents,
    portfolio_return,
    uniform_decline_scenario,
)

DATA = Path(__file__).resolve().parent.parent / "data"
MIN_CENTS = 100  # $1.00
MAX_CENTS = 100_000_000_000  # $1,000,000,000.00


def _snapshot_returns():
    """Independent: ticker -> exact Fraction return from data/prices.csv."""
    rows = {}
    with open(DATA / "prices.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.setdefault(row["ticker"], []).append((row["date"], row["adj_close"]))
    out = {}
    for ticker, items in rows.items():
        items.sort()
        first, last = Fraction(float(items[0][1])), Fraction(float(items[-1][1]))
        out[ticker] = (last - first) / first
    return out


RETURNS_EXACT = _snapshot_returns()
RETURNS = {t: float(r) for t, r in RETURNS_EXACT.items()}
SORTED_TICKERS = sorted(RETURNS)


def _half_up(fr: Fraction) -> int:
    return math.floor(fr + Fraction(1, 2))


# ---------------------------------------------------------------- AC-7

def test_ac7_equal_weight_hand_worked_dollar_result():
    # four stocks at 25% each: 0.25 * (0.10 + 0.20 - 0.10 + 0.00) = 0.25 * 0.20 = 0.05
    # $1,000.00 * 1.05 = $1,050.00
    returns = {"A": 0.10, "B": 0.20, "C": -0.10, "D": 0.00}
    r_eq = portfolio_return(equal_weights(list(returns)), returns)
    assert r_eq == pytest.approx(0.05, abs=1e-12)
    assert estimated_final_value_cents(100000, r_eq) == 105000


def test_ac7_equal_weight_return_and_final_value():
    picks = ["AAPL", "KO", "NVDA", "MSFT"]
    picks = [t for t in picks if t in RETURNS] or SORTED_TICKERS[:4]
    assert len(picks) == 4
    for amount in (100000, 1234567, 999999999):
        r_eq = portfolio_return(equal_weights(picks), RETURNS)
        exact_r = sum(RETURNS_EXACT[t] for t in picks) / 4
        assert r_eq == pytest.approx(float(exact_r), abs=1e-12)
        expected = _half_up(Fraction(amount) * (1 + exact_r))
        assert estimated_final_value_cents(amount, r_eq) == expected


def test_ac7_equal_weight_nvda_ko_literal_pair():
    # two stocks, 50% each, using the verifier's literal returns:
    # 0.5 * 0.3674681224528838 + 0.5 * (-0.1477369756882625)
    #   = 0.5 * 0.2197311467646213 = 0.10986557338231065
    # 100000 cents * 1.10986557... = 110986.557 cents -> 110987 cents = $1,109.87
    r_eq = portfolio_return(equal_weights(["KO", "NVDA"]), RETURNS)
    assert r_eq == pytest.approx(0.10986557338231065, abs=1e-12)
    assert estimated_final_value_cents(100000, r_eq) == 110987


@pytest.mark.parametrize("n", [1, 3, 7, 20])
def test_ac7_equal_weight_accepts_any_ticker_list(n):
    picks = SORTED_TICKERS[:n]
    weights = equal_weights(picks)
    assert len(weights) == n
    r_eq = portfolio_return(weights, RETURNS)
    exact_r = sum(RETURNS_EXACT[t] for t in picks) / n
    assert r_eq == pytest.approx(float(exact_r), abs=1e-12)
    amount = 5_000_000
    assert estimated_final_value_cents(amount, r_eq) == _half_up(
        Fraction(amount) * (1 + exact_r)
    )


def test_ac7_single_ticker_equal_weight_is_that_stocks_return():
    r_eq = portfolio_return(equal_weights(["AAPL"]), RETURNS)
    assert r_eq == pytest.approx(0.2902604036138505, abs=1e-12)


# ---------------------------------------------------------------- AC-8

def test_ac8_loss_is_ten_percent_rounded_half_up():
    # 5 cents * 0.10 = 0.5 -> 1 (half up); remaining 4
    result = uniform_decline_scenario(5)
    assert (result.loss_cents, result.remaining_cents) == (1, 4)
    # $1,000.00: 10000 / 90000
    result = uniform_decline_scenario(100000)
    assert (result.loss_cents, result.remaining_cents) == (10000, 90000)
    # 100005 * 0.10 = 10000.5 -> 10001; remaining 90004
    result = uniform_decline_scenario(100005)
    assert (result.loss_cents, result.remaining_cents) == (10001, 90004)
    # 100004 * 0.10 = 10000.4 -> 10000
    result = uniform_decline_scenario(100004)
    assert (result.loss_cents, result.remaining_cents) == (10000, 90004)


def test_ac8_minimum_and_maximum_amounts():
    result = uniform_decline_scenario(MIN_CENTS)  # $1.00 -> 10 cents
    assert (result.loss_cents, result.remaining_cents) == (10, 90)
    result = uniform_decline_scenario(MAX_CENTS)  # $1B -> $100M lost
    assert (result.loss_cents, result.remaining_cents) == (10_000_000_000, 90_000_000_000)


def test_ac8_loss_and_remaining_sum_to_investment():
    rng = random.Random(8)
    amounts = [rng.randint(1, MAX_CENTS) for _ in range(5000)]
    amounts += [rng.randint(1, 10_000) for _ in range(5000)]
    amounts += [1, 2, 5, 15, 25, MIN_CENTS, MAX_CENTS]
    assert len(amounts) >= 10_000
    for cents in amounts:
        result = uniform_decline_scenario(cents)
        assert result.loss_cents + result.remaining_cents == cents
        assert type(result.loss_cents) is int and type(result.remaining_cents) is int


def test_ac8_half_up_matches_integer_arithmetic():
    rng = random.Random(80)
    amounts = list(range(1, 2001)) + [rng.randint(1, MAX_CENTS) for _ in range(2000)]
    for cents in amounts:
        assert uniform_decline_scenario(cents).loss_cents == (cents + 5) // 10


def test_ac8_other_decline_fractions():
    # 25% of 1001 cents = 250.25 -> 250; 50% of 5 = 2.5 -> 3
    assert uniform_decline_scenario(1001, Decimal("0.25")).loss_cents == 250
    assert uniform_decline_scenario(5, Decimal("0.5")).loss_cents == 3
    full = uniform_decline_scenario(777, Decimal("1"))
    assert (full.loss_cents, full.remaining_cents) == (777, 0)
    none = uniform_decline_scenario(777, Decimal("0"))
    assert (none.loss_cents, none.remaining_cents) == (0, 777)


@pytest.mark.parametrize("bad", [0.1, 0.10, 1, "0.1", None])
def test_ac8_decline_must_be_decimal(bad):
    with pytest.raises(ValueError):
        uniform_decline_scenario(100000, bad)


@pytest.mark.parametrize("bad", [Decimal("-0.01"), Decimal("1.01"), Decimal("NaN"), Decimal("Infinity")])
def test_ac8_decline_must_be_between_0_and_1(bad):
    with pytest.raises(ValueError):
        uniform_decline_scenario(100000, bad)


@pytest.mark.parametrize("bad", [1000.0, "1000", None, True, -5])
def test_ac8_investment_must_be_non_negative_int(bad):
    with pytest.raises(ValueError):
        uniform_decline_scenario(bad)
