"""Allocation tests (docs/SPEC.md section 7, AC-3, FR-10, NFR-3).

Implemented in task T3.2 (allocation part). The every-profile part of AC-3
is added in task T5.1.
"""

import math
import random
from fractions import Fraction

import pytest

from portfolio.allocation import (
    allocate_cents,
    equal_weights,
    normalize_weights,
    weights_to_basis_points,
)

MIN_CENTS = 100
MAX_CENTS = 100_000_000_000
SEED = 165
RANDOM_AMOUNTS = 10_000

WORKED = {"A": 1 / 3, "B": 1 / 3, "C": 1 / 6, "D": 1 / 6}
GROWTH = {"W": 0.4, "X": 0.3, "Y": 0.2, "Z": 0.1}


def random_amounts(rng):
    return [MIN_CENTS, MAX_CENTS] + [rng.randint(MIN_CENTS, MAX_CENTS) for _ in range(RANDOM_AMOUNTS)]


def random_weights(rng, n=4):
    return {f"T{i}": rng.random() + 0.001 for i in range(n)}


def test_worked_example_thirds_and_sixths():
    assert allocate_cents(100_000, WORKED) == {"A": 33333, "B": 33333, "C": 16667, "D": 16667}
    assert weights_to_basis_points(WORKED) == {"A": 3333, "B": 3333, "C": 1667, "D": 1667}


def test_worked_example_exact_shares_with_integer_weights():
    # Same ratios as the SPEC example, given as unnormalized integers.
    assert allocate_cents(100_000, {"A": 2, "B": 2, "C": 1, "D": 1}) == {
        "A": 33333, "B": 33333, "C": 16667, "D": 16667,
    }


def test_largest_remainder_single_leftover_goes_to_alphabetical_first():
    # 100 cents over three equal tickers: 33 each, 1 cent left over.
    assert allocate_cents(100, {"A": 1, "B": 1, "C": 1}) == {"A": 34, "B": 33, "C": 33}


def test_largest_remainder_ties_broken_by_ticker_regardless_of_dict_order():
    expected = {"A": 34, "B": 34, "C": 33}  # 101 cents, 2 left over
    for order in (["A", "B", "C"], ["C", "B", "A"], ["B", "C", "A"]):
        result = allocate_cents(101, {t: 1 for t in order})
        assert result == expected
        assert list(result) == order  # keys keep the input order


def test_largest_remainder_larger_remainder_beats_alphabet():
    # 7 cents at 0.5 / 0.3 / 0.2: shares 3.5, 2.1, 1.4; floors 3, 2, 1; 1 left
    # over. A has the largest remainder (0.5), so A gets it.
    assert allocate_cents(7, {"A": 0.5, "B": 0.3, "C": 0.2}) == {"A": 4, "B": 2, "C": 1}
    # 10 cents at 0.04 / 0.96 (shares 0.4 and 9.6): B has the larger remainder
    # although A comes first alphabetically.
    assert allocate_cents(10, {"A": 0.04, "B": 0.96}) == {"A": 0, "B": 10}


def test_ties_in_basis_points_by_ticker():
    # 10,000 bp over three equal tickers: 3333 each, 1 bp left over.
    assert weights_to_basis_points({"C": 1, "B": 1, "A": 1}) == {"A": 3334, "B": 3333, "C": 3333}


def test_ac3_equal_weights_whole_cent_shares_for_n_2_to_20():
    # total = n * k cents splits into exactly k each, with no leftover cent
    # handed out wrongly (an earlier rounding approach broke 0 <= L < n here).
    for n in range(2, 21):
        tickers = [f"T{i:02d}" for i in range(n)]
        weights = equal_weights(tickers)
        for k in (1, 3, 33, 1234, 5_000_000_000 // n):
            assert allocate_cents(n * k, weights) == {t: k for t in tickers}, (n, k)
        assert allocate_cents(n * 7, {t: 1 for t in tickers}) == {t: 7 for t in tickers}


def test_ac3_three_cents_three_ways():
    assert allocate_cents(3, equal_weights(["A", "B", "C"])) == {"A": 1, "B": 1, "C": 1}


def test_ac3_each_amount_within_one_cent_of_exact_share():
    rng = random.Random(SEED)
    for _ in range(500):
        weights = random_weights(rng, rng.randint(1, 8))
        total = rng.randint(0, MAX_CENTS)
        result = allocate_cents(total, weights)
        weight_sum = sum(Fraction(w) for w in weights.values())
        for ticker, cents in result.items():
            exact = total * Fraction(weights[ticker]) / weight_sum
            assert abs(cents - exact) < 1


def test_ac3_each_percentage_within_one_basis_point_of_exact_weight():
    rng = random.Random(SEED + 1)
    for _ in range(500):
        weights = random_weights(rng, rng.randint(1, 8))
        result = weights_to_basis_points(weights)
        weight_sum = sum(Fraction(w) for w in weights.values())
        for ticker, bp in result.items():
            exact = 10_000 * Fraction(weights[ticker]) / weight_sum
            assert abs(bp - exact) < 1


def test_ac3_allocations_sum_to_input_cents_random_weights():
    rng = random.Random(SEED)
    amounts = random_amounts(rng)
    assert len(amounts) >= 10_000 + 2
    for total in amounts:
        weights = random_weights(rng, rng.randint(1, 6))
        result = allocate_cents(total, weights)
        assert sum(result.values()) == total
        assert set(result) == set(weights)
        assert all(isinstance(v, int) and v >= 0 for v in result.values())


def test_ac3_allocations_sum_to_input_cents_equal_and_growth_weights():
    rng = random.Random(SEED + 2)
    amounts = random_amounts(rng)
    equal4 = equal_weights(["A", "B", "C", "D"])
    for total in amounts:
        assert sum(allocate_cents(total, equal4).values()) == total
        assert sum(allocate_cents(total, GROWTH).values()) == total


def test_ac3_allocations_sum_at_both_bounds():
    for total in (MIN_CENTS, MAX_CENTS):
        for weights in (WORKED, GROWTH, equal_weights(["A", "B", "C", "D"])):
            assert sum(allocate_cents(total, weights).values()) == total


def test_ac3_basis_points_sum_to_10000():
    rng = random.Random(SEED + 3)
    for _ in range(RANDOM_AMOUNTS):
        weights = random_weights(rng, rng.randint(1, 6))
        result = weights_to_basis_points(weights)
        assert sum(result.values()) == 10_000
        assert all(isinstance(v, int) and v >= 0 for v in result.values())


def test_ac3_basis_points_sum_to_10000_equal_and_growth_weights():
    assert sum(weights_to_basis_points(equal_weights(["A", "B", "C", "D"])).values()) == 10_000
    assert weights_to_basis_points(GROWTH) == {"W": 4000, "X": 3000, "Y": 2000, "Z": 1000}
    for n in range(1, 21):
        weights = equal_weights([f"T{i:02d}" for i in range(n)])
        assert sum(weights_to_basis_points(weights).values()) == 10_000


def test_allocate_cents_zero_weight_gets_nothing():
    assert allocate_cents(1000, {"A": 0, "B": 1}) == {"A": 0, "B": 1000}


def test_allocate_cents_zero_total():
    assert allocate_cents(0, WORKED) == {"A": 0, "B": 0, "C": 0, "D": 0}


def test_allocate_cents_single_ticker():
    assert allocate_cents(12345, {"X": 0.37}) == {"X": 12345}


def test_allocate_cents_rejects_invalid_total():
    with pytest.raises(ValueError):
        allocate_cents(-1, WORKED)
    with pytest.raises(ValueError):
        allocate_cents(100.5, WORKED)  # type: ignore[arg-type]


def test_allocate_cents_rejects_invalid_weights():
    for bad in ({}, {"A": -1, "B": 2}, {"A": 0, "B": 0}, {"A": math.nan}, {"A": math.inf, "B": 1}):
        with pytest.raises(ValueError):
            allocate_cents(1000, bad)
        with pytest.raises(ValueError):
            weights_to_basis_points(bad)


def test_normalize_weights_sums_to_one():
    assert normalize_weights({"A": 2, "B": 1, "C": 1}) == {"A": 0.5, "B": 0.25, "C": 0.25}
    rng = random.Random(SEED + 4)
    for _ in range(200):
        weights = random_weights(rng, rng.randint(1, 10))
        normalized = normalize_weights(weights)
        assert list(normalized) == list(weights)
        assert math.isclose(sum(normalized.values()), 1.0, abs_tol=1e-12)


def test_normalize_weights_rejects_invalid():
    bad_inputs = [
        {},
        {"A": -0.1, "B": 1.1},
        {"A": 0.0, "B": 0.0},
        {"A": math.nan, "B": 1.0},
        {"A": math.inf, "B": 1.0},
        {"A": -math.inf, "B": 1.0},
    ]
    for bad in bad_inputs:
        with pytest.raises(ValueError):
            normalize_weights(bad)


def test_equal_weights_any_list_of_tickers():
    assert equal_weights(["A"]) == {"A": 1.0}
    assert equal_weights(["A", "B", "C", "D"]) == {"A": 0.25, "B": 0.25, "C": 0.25, "D": 0.25}
    five = equal_weights(["V", "W", "X", "Y", "Z"])
    assert list(five) == ["V", "W", "X", "Y", "Z"]
    assert all(w == 0.2 for w in five.values())


def test_equal_weights_rejects_empty_and_duplicates():
    with pytest.raises(ValueError):
        equal_weights([])
    with pytest.raises(ValueError):
        equal_weights(["A", "B", "A"])


def test_ac3_every_profile_random_amounts_on_snapshot():
    from portfolio.analytics import analyze_universe
    from portfolio.data_loader import load_metadata, load_prices
    from portfolio.models import RiskProfile
    from portfolio.strategies import get_strategy

    universe = analyze_universe(load_prices(), load_metadata())
    amounts = random_amounts(random.Random(SEED))
    assert len(amounts) >= 10_000 + 2
    for profile in RiskProfile:
        strategy = get_strategy(profile)
        weights = strategy.weights(strategy.select(universe))
        assert sum(weights_to_basis_points(weights).values()) == 10_000
        for amount in amounts:
            assert sum(allocate_cents(amount, weights).values()) == amount


def test_ac3_every_profile_random_amounts():
    # Real weights from every profile's strategy on a synthetic universe.
    from portfolio.models import RiskProfile, StockStats
    from portfolio.strategies import get_strategy

    universe = [
        StockStats("AAA", "AAA Corp", "Technology", 0.31, 0.27),
        StockStats("BBB", "BBB Corp", "Technology", 0.22, 0.19),
        StockStats("CCC", "CCC Corp", "Healthcare", 0.12, 0.13),
        StockStats("DDD", "DDD Corp", "Utilities", 0.07, 0.09),
        StockStats("EEE", "EEE Corp", "Financials", 0.05, 0.17),
        StockStats("FFF", "FFF Corp", "Healthcare", 0.16, 0.41),
    ]
    amounts = random_amounts(random.Random(SEED))
    assert len(amounts) >= 10_000 + 2  # 10,000 random plus the minimum and maximum
    assert amounts[:2] == [MIN_CENTS, MAX_CENTS]
    for profile in RiskProfile:
        strategy = get_strategy(profile)
        weights = strategy.weights(strategy.select(universe))
        assert len(weights) == 4
        assert sum(weights_to_basis_points(weights).values()) == 10_000
        for amount in amounts:
            cents = allocate_cents(amount, weights)
            assert sum(cents.values()) == amount
            assert all(c >= 0 for c in cents.values())
