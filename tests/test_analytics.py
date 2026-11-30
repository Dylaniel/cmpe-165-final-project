"""Analytics tests (docs/SPEC.md section 4, AC-4, AC-5, FR-5, FR-6, FR-11, FR-16).

Expected values are hand-worked literals or independent recomputations that use
only the csv, statistics, math, fractions and random modules.
"""

import csv
import math
import random
import statistics
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import pandas as pd
import pytest

from portfolio import analytics
from portfolio.analytics import (
    analyze_universe,
    annualized_volatility,
    estimated_final_value_cents,
    historical_return,
    portfolio_return,
)
from portfolio.data_loader import load_metadata, load_prices

DATA = Path(__file__).resolve().parent.parent / "data"


def _read_snapshot_csv():
    """Independent reader: ticker -> list of (date, price), sorted by date."""
    out = {}
    with open(DATA / "prices.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out.setdefault(row["ticker"], []).append((row["date"], float(row["adj_close"])))
    return {t: sorted(rows) for t, rows in out.items()}


SNAPSHOT = _read_snapshot_csv()


def _ref_vol(prices):
    daily = [prices[i] / prices[i - 1] - 1 for i in range(1, len(prices))]
    return statistics.stdev(daily) * math.sqrt(252)


@pytest.fixture(scope="module")
def universe():
    return analyze_universe(load_prices(), load_metadata())


# ---------------------------------------------------------------- AC-4

def test_ac4_historical_return_hand_values():
    # (110 - 100) / 100 = 0.10
    assert historical_return(pd.Series([100.0, 105.0, 110.0])) == pytest.approx(0.10, abs=1e-12)
    # (50 - 80) / 80 = -0.375
    assert historical_return(pd.Series([80.0, 90.0, 50.0])) == pytest.approx(-0.375, abs=1e-12)
    # only first and last matter; zero return
    assert historical_return(pd.Series([10.0, 1000.0, 10.0])) == 0.0
    # two prices are enough
    assert historical_return(pd.Series([4.0, 5.0])) == 0.25


def test_ac4_historical_return_matches_csv_for_all_20_tickers(universe):
    assert len(SNAPSHOT) == 20
    assert [s.ticker for s in universe] == sorted(SNAPSHOT)
    for stats in universe:
        rows = SNAPSHOT[stats.ticker]
        first, last = rows[0][1], rows[-1][1]
        assert stats.historical_return == pytest.approx((last - first) / first, abs=1e-12)


@pytest.mark.parametrize(
    "ticker,expected",
    [("AAPL", 0.2902604036138505), ("KO", 0.3674681224528838), ("NVDA", -0.1477369756882625)],
)
def test_ac4_historical_return_verifier_literals(universe, ticker, expected):
    by_ticker = {s.ticker: s for s in universe}
    assert by_ticker[ticker].historical_return == pytest.approx(expected, abs=1e-12)


# ---------------------------------------------------------------- FR-16 volatility

def test_annualized_volatility_hand_value():
    # prices 100, 110, 99 -> daily returns +0.10 and -0.10 (99/110 = 0.9)
    # mean 0; sample variance = (0.1^2 + 0.1^2) / (2 - 1) = 0.02
    # sigma = sqrt(0.02) * sqrt(252) = sqrt(5.04) = 2.244994432064365
    assert annualized_volatility(pd.Series([100.0, 110.0, 99.0])) == pytest.approx(
        2.244994432064365, abs=1e-12
    )


def test_annualized_volatility_uses_sample_std_not_population():
    # returns 0.1, -0.1, 0.1: mean 0.1/3; deviations: 0.2/3, -0.4/3, 0.2/3
    # sum sq = (0.04 + 0.16 + 0.04)/9 = 0.24/9; sample var = 0.12/9 = 0.013333...
    # population var would be 0.24/27 = 0.008888...
    prices = [100.0, 110.0, 99.0, 108.9]
    expected = math.sqrt(0.12 / 9) * math.sqrt(252)
    assert annualized_volatility(pd.Series(prices)) == pytest.approx(expected, abs=1e-12)
    wrong_population = math.sqrt(0.24 / 27) * math.sqrt(252)
    assert abs(annualized_volatility(pd.Series(prices)) - wrong_population) > 0.1


def test_annualized_volatility_constant_prices_is_zero():
    assert annualized_volatility(pd.Series([5.0, 5.0, 5.0, 5.0])) == 0.0


@pytest.mark.parametrize("ticker", ["AAPL", "KO", "NVDA", "AEP"])
def test_annualized_volatility_matches_independent_recomputation(universe, ticker):
    by_ticker = {s.ticker: s for s in universe}
    expected = _ref_vol([p for _, p in SNAPSHOT[ticker]])
    assert by_ticker[ticker].annualized_volatility == pytest.approx(expected, abs=1e-12)


def test_annualized_volatility_all_tickers_match(universe):
    for s in universe:
        expected = _ref_vol([p for _, p in SNAPSHOT[s.ticker]])
        assert s.annualized_volatility == pytest.approx(expected, abs=1e-12)


# ---------------------------------------------------------------- price errors

@pytest.mark.parametrize("bad", [[], [1.0]])
def test_historical_return_too_few_prices(bad):
    with pytest.raises(ValueError, match="at least 2"):
        historical_return(pd.Series(bad, dtype=float))


@pytest.mark.parametrize("bad", [[], [1.0], [1.0, 2.0]])
def test_volatility_too_few_prices(bad):
    with pytest.raises(ValueError, match="at least 3"):
        annualized_volatility(pd.Series(bad, dtype=float))


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf"), 0.0, -1.0, None])
@pytest.mark.parametrize("func", [historical_return, annualized_volatility])
def test_bad_prices_rejected(func, bad):
    series = pd.Series([10.0, bad, 12.0, 11.0], dtype=object)
    with pytest.raises(ValueError):
        func(series)


# ---------------------------------------------------------------- analyze_universe

def _mini_tables():
    prices = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-01", "2025-01-02", "2025-01-03"] * 2),
            "ticker": ["ZZZ"] * 3 + ["AAA"] * 3,
            "adj_close": [100.0, 110.0, 99.0, 10.0, 12.0, 15.0],
        }
    )
    meta = pd.DataFrame(
        {
            "ticker": ["AAA", "ZZZ"],
            "company_name": ["Alpha Co", "Zed Corp"],
            "sector": ["Energy", "Utilities"],
            "sector_source": ["x", "x"],
        }
    )
    return prices, meta


def test_analyze_universe_takes_sector_from_metadata():
    prices, meta = _mini_tables()
    result = analyze_universe(prices, meta)
    assert [s.ticker for s in result] == ["AAA", "ZZZ"]
    assert [s.sector for s in result] == ["Energy", "Utilities"]
    assert [s.company_name for s in result] == ["Alpha Co", "Zed Corp"]
    assert result[0].historical_return == pytest.approx(0.5, abs=1e-12)
    assert result[1].historical_return == pytest.approx(-0.01, abs=1e-12)
    assert result[1].annualized_volatility == pytest.approx(2.244994432064365, abs=1e-12)


def test_analyze_universe_sector_from_snapshot_metadata(universe):
    with open(DATA / "metadata.csv", newline="", encoding="utf-8") as f:
        expected = {r["ticker"]: (r["company_name"], r["sector"]) for r in csv.DictReader(f)}
    for s in universe:
        assert (s.company_name, s.sector) == expected[s.ticker]


def test_analyze_universe_is_independent_of_row_order():
    prices, meta = _mini_tables()
    shuffled = prices.iloc[[4, 2, 0, 5, 1, 3]].reset_index(drop=True)
    assert analyze_universe(shuffled, meta.iloc[::-1]) == analyze_universe(prices, meta)


def test_analyze_universe_value_types_are_plain_python(universe):
    for s in universe:
        assert type(s.historical_return) is float
        assert type(s.annualized_volatility) is float
        assert type(s.ticker) is str
        assert type(s.company_name) is str
        assert type(s.sector) is str


def test_analyze_universe_ticker_only_in_prices():
    prices, meta = _mini_tables()
    with pytest.raises(ValueError, match="ZZZ"):
        analyze_universe(prices, meta[meta["ticker"] != "ZZZ"])


def test_analyze_universe_ticker_only_in_metadata():
    prices, meta = _mini_tables()
    with pytest.raises(ValueError, match="AAA"):
        analyze_universe(prices[prices["ticker"] != "AAA"], meta)


# ---------------------------------------------------------------- AC-5

def _exact_weighted_sum(weights, returns):
    return float(sum(Fraction(w) * Fraction(returns[t]) for t, w in weights.items()))


def test_ac5_portfolio_return_is_weighted_sum():
    # 0.4*0.10 + 0.3*0.20 + 0.2*(-0.10) + 0.1*0.50 = 0.04 + 0.06 - 0.02 + 0.05 = 0.13
    weights = {"A": 0.4, "B": 0.3, "C": 0.2, "D": 0.1}
    returns = {"A": 0.10, "B": 0.20, "C": -0.10, "D": 0.50}
    assert portfolio_return(weights, returns) == pytest.approx(0.13, abs=1e-12)
    assert portfolio_return(weights, returns) == pytest.approx(
        _exact_weighted_sum(weights, returns), abs=1e-12
    )


def test_ac5_portfolio_return_matches_exact_reference_on_snapshot(universe):
    rets = {s.ticker: s.historical_return for s in universe}
    rng = random.Random(165)
    for _ in range(50):
        picks = rng.sample(sorted(rets), 4)
        raw = [rng.random() + 0.01 for _ in picks]
        weights = {t: x / sum(raw) for t, x in zip(picks, raw)}
        assert portfolio_return(weights, rets) == pytest.approx(
            _exact_weighted_sum(weights, rets), abs=1e-12
        )


def test_ac5_portfolio_return_is_independent_of_dict_order():
    rng = random.Random(7)
    tickers = [f"T{i}" for i in range(12)]
    weights = {t: rng.random() for t in tickers}
    returns = {t: rng.uniform(-0.5, 0.9) for t in tickers}
    expected = portfolio_return(weights, returns)
    for _ in range(20):
        order = tickers[:]
        rng.shuffle(order)
        assert portfolio_return({t: weights[t] for t in order}, returns) == expected


def test_portfolio_return_ignores_extra_returns_and_returns_float():
    result = portfolio_return({"A": 1.0}, {"A": 0.25, "B": 9.0})
    assert result == 0.25
    assert type(result) is float


def test_portfolio_return_missing_return_raises():
    with pytest.raises(ValueError, match="B"):
        portfolio_return({"A": 0.5, "B": 0.5}, {"A": 0.1})


def test_portfolio_return_empty_weights_raises():
    with pytest.raises(ValueError):
        portfolio_return({}, {"A": 0.1})


# ---------------------------------------------------------------- estimated final value

def _ref_final(cents, r):
    """Exact Fraction reference of round_half_up(cents * (1 + Decimal(str(r))))."""
    exact = Fraction(cents) * (1 + Fraction(Decimal(str(r))))
    return math.floor(exact + Fraction(1, 2))


def test_estimated_final_value_hand_values():
    assert estimated_final_value_cents(100000, 0.05) == 105000
    assert estimated_final_value_cents(100000, -0.25) == 75000
    assert estimated_final_value_cents(100000, 0.0) == 100000
    assert estimated_final_value_cents(12345, 0.1) == 13580  # 13579.5 rounds up


def test_estimated_final_value_rounds_half_up():
    # 5 cents * 1.1 = 5.5 -> 6 (half up); 5 * 1.3 = 6.5 -> 7
    assert estimated_final_value_cents(5, 0.1) == 6
    assert estimated_final_value_cents(5, 0.3) == 7
    # just below a half rounds down: 1 * 1.49 = 1.49 -> 1
    assert estimated_final_value_cents(1, 0.49) == 1
    # 1 * 1.5 = 1.5 -> 2
    assert estimated_final_value_cents(1, 0.5) == 2


def test_estimated_final_value_half_cent_with_negative_return_rounds_up():
    # 5 * (1 - 0.5) = 2.5 -> 3 (half up, toward positive infinity)
    assert estimated_final_value_cents(5, -0.5) == 3
    # 3 * (1 - 0.5) = 1.5 -> 2
    assert estimated_final_value_cents(3, -0.5) == 2
    # 7 * (1 - 0.25) = 5.25 -> 5
    assert estimated_final_value_cents(7, -0.25) == 5


def test_estimated_final_value_maximum_amount_matches_exact_reference():
    max_cents = 100_000_000_000  # $1,000,000,000.00
    for r in (0.0, 0.2902604036138505, -0.1477369756882625, 1.2345678901234567, -0.9999999999999999):
        assert estimated_final_value_cents(max_cents, r) == _ref_final(max_cents, r)


def test_estimated_final_value_random_cases_match_exact_reference():
    rng = random.Random(2024)
    for _ in range(3000):
        cents = rng.choice([rng.randint(1, 1000), rng.randint(1, 100_000_000_000)])
        r = rng.uniform(-0.99, 2.0)
        assert estimated_final_value_cents(cents, r) == _ref_final(cents, r)


def test_estimated_final_value_returns_int():
    assert type(estimated_final_value_cents(100000, 0.123)) is int


@pytest.mark.parametrize("bad", [100000.0, "100000", None, True, Decimal("5")])
def test_estimated_final_value_requires_int_investment(bad):
    with pytest.raises(ValueError):
        estimated_final_value_cents(bad, 0.1)


def test_estimated_final_value_rejects_non_finite_return():
    with pytest.raises(ValueError):
        estimated_final_value_cents(100, float("nan"))
    with pytest.raises(ValueError):
        estimated_final_value_cents(100, float("inf"))


def test_trading_days_constant_is_252():
    assert analytics.TRADING_DAYS_PER_YEAR == 252
