"""Strategy tests (docs/SPEC.md section 6, AC-1, AC-2, FR-8 to FR-12, NFR-1).

Implemented in task T5.1. The lambda values and weighting rules are final (O3).
"""

import csv
import itertools
import math
import random
import re
import statistics
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import pytest

from portfolio import analytics
from portfolio.models import RiskProfile, StockStats
from portfolio.strategies import (
    BalancedStrategy,
    ConservativeStrategy,
    GrowthStrategy,
    get_strategy,
    suggest_portfolio,
)

ALL_PROFILES = list(RiskProfile)
LAMBDA = {RiskProfile.CONSERVATIVE: 1.5, RiskProfile.BALANCED: 0.5, RiskProfile.GROWTH: 0.0}


def stock(ticker, sector, r, sigma, name=None):
    return StockStats(ticker, name or f"{ticker} Corp", sector, r, sigma)


# Hand-checkable universe (8 stocks, 4 sectors). Scores, ranks and picks:
#   Growth (lambda 0):   rank A1 .30, A2 .28, A3 .26, H1 .10, H2 .08, U1 .06, U2 .04, F1 .02
#     picks A1, A2, H1, then H2 and A3 are skipped; the 4th must be a new sector: U1.
#   Balanced (lambda .5): A1 .20, A2 .155, A3 .11, H1 .05, H2 .02, U1 .02, ...
#     picks A1, A2, H1, 4th forced to U1 (H2 skipped).
#   Conservative (lambda 1.5): A1 0, U2 -.035, F1 -.04, H1 -.05, U1 -.06, ...
#     picks A1, U2, F1, H1 (4 sectors, no forcing needed).
UNIVERSE = [
    stock("A1", "Technology", 0.30, 0.20, "Alpha One"),
    stock("A2", "Technology", 0.28, 0.25, "Alpha Two"),
    stock("A3", "Technology", 0.26, 0.30, "Alpha Three"),
    stock("H1", "Healthcare", 0.10, 0.10, "Health One"),
    stock("H2", "Healthcare", 0.08, 0.12, "Health Two"),
    stock("U1", "Utilities", 0.06, 0.08, "Util One"),
    stock("U2", "Utilities", 0.04, 0.05, "Util Two"),
    stock("F1", "Financials", 0.02, 0.04, "Fin One"),
]

# Every sigma is the same, so the ranking is the same under every lambda.
# First 3 picks (T1, T2, H1) cover 2 sectors; T3 is capped; H2 is higher
# ranked than U1 but not a new sector, so the 4th pick is forced to U1.
FORCING_UNIVERSE = [
    stock("T1", "Technology", 0.30, 0.2),
    stock("T2", "Technology", 0.29, 0.2),
    stock("T3", "Technology", 0.28, 0.2),
    stock("H1", "Healthcare", 0.20, 0.2),
    stock("H2", "Healthcare", 0.19, 0.2),
    stock("U1", "Utilities", 0.10, 0.2),
]

# Top 4 already cover 3 sectors, so nothing is forced; the 4th pick is T2, a
# second Technology stock, ranked above H2 and U2.
THREE_SECTOR_UNIVERSE = [
    stock("T1", "Technology", 0.30, 0.2),
    stock("H1", "Healthcare", 0.25, 0.2),
    stock("U1", "Utilities", 0.20, 0.2),
    stock("T2", "Technology", 0.15, 0.2),
    stock("H2", "Healthcare", 0.14, 0.2),
    stock("U2", "Utilities", 0.05, 0.2),
]


def tickers(stocks):
    return [s.ticker for s in stocks]


def shuffled(universe, seed):
    copy = list(universe)
    random.Random(seed).shuffle(copy)
    return copy


# ---------------------------------------------------------------- AC-1, AC-2


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_ac1_exactly_four_stocks_for_every_profile(profile):
    suggestion = suggest_portfolio(UNIVERSE, profile, 100_000)
    picked = [h.ticker for h in suggestion.holdings]
    assert len(picked) == 4
    assert len(set(picked)) == 4
    assert set(picked) <= set(tickers(UNIVERSE))
    assert len(get_strategy(profile).select(UNIVERSE)) == 4


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_ac2_at_least_three_sectors_for_every_profile(profile):
    sector_of = {s.ticker: s.sector for s in UNIVERSE}
    suggestion = suggest_portfolio(UNIVERSE, profile, 100_000)
    assert len({sector_of[h.ticker] for h in suggestion.holdings}) >= 3


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_ac1_ac2_hold_on_forcing_and_three_sector_universes(profile):
    for universe in (FORCING_UNIVERSE, THREE_SECTOR_UNIVERSE):
        picks = get_strategy(profile).select(universe)
        assert len({s.ticker for s in picks}) == 4
        assert len({s.sector for s in picks}) >= 3


def test_hand_checked_picks_per_profile():
    assert tickers(GrowthStrategy().select(UNIVERSE)) == ["A1", "A2", "H1", "U1"]
    assert tickers(BalancedStrategy().select(UNIVERSE)) == ["A1", "A2", "H1", "U1"]
    assert tickers(ConservativeStrategy().select(UNIVERSE)) == ["A1", "U2", "F1", "H1"]


# ------------------------------------------------------------------ scoring


def test_scores_are_hand_computed():
    a1 = UNIVERSE[0]  # r 0.30, sigma 0.20
    a3 = UNIVERSE[2]  # r 0.26, sigma 0.30
    assert GrowthStrategy().score(a1) == pytest.approx(0.30, abs=1e-12)
    assert BalancedStrategy().score(a1) == pytest.approx(0.20, abs=1e-12)
    assert ConservativeStrategy().score(a1) == pytest.approx(0.0, abs=1e-12)
    assert GrowthStrategy().score(a3) == pytest.approx(0.26, abs=1e-12)
    assert BalancedStrategy().score(a3) == pytest.approx(0.11, abs=1e-12)
    assert ConservativeStrategy().score(a3) == pytest.approx(-0.19, abs=1e-12)


def test_lambda_values_are_final():
    assert ConservativeStrategy.risk_aversion == 1.5
    assert BalancedStrategy.risk_aversion == 0.5
    assert GrowthStrategy.risk_aversion == 0.0


# ---------------------------------------------------------------- selection


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_selection_caps_two_per_sector(profile):
    # Five Technology stocks outrank everything under every lambda (same sigma).
    universe = [stock(f"T{i}", "Technology", 0.50 - 0.01 * i, 0.2) for i in range(5)] + [
        stock("H1", "Healthcare", 0.10, 0.2),
        stock("U1", "Utilities", 0.09, 0.2),
        stock("F1", "Financials", 0.08, 0.2),
    ]
    picks = get_strategy(profile).select(universe)
    assert tickers(picks) == ["T0", "T1", "H1", "U1"]
    sectors = [s.sector for s in picks]
    assert max(sectors.count(sec) for sec in set(sectors)) <= 2


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_fourth_pick_forces_new_sector(profile):
    strategy = get_strategy(profile)
    picks = strategy.select(FORCING_UNIVERSE)
    assert tickers(picks) == ["T1", "T2", "H1", "U1"]
    # H2 would have been the 4th pick by rank, but it adds no new sector.
    by_ticker = {s.ticker: s for s in FORCING_UNIVERSE}
    assert strategy.score(by_ticker["H2"]) > strategy.score(by_ticker["U1"])
    assert "H2" not in tickers(picks)
    assert {s.sector for s in picks} == {"Technology", "Healthcare", "Utilities"}


def test_fourth_pick_forced_in_hand_universe_skips_higher_scored_stock():
    for strategy in (GrowthStrategy(), BalancedStrategy()):
        picks = strategy.select(UNIVERSE)
        by_ticker = {s.ticker: s for s in UNIVERSE}
        assert "H2" not in tickers(picks)
        assert strategy.score(by_ticker["H2"]) > strategy.score(by_ticker["U1"])
        assert tickers(picks)[3] == "U1"


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_no_forcing_when_three_sectors_already_covered(profile):
    picks = get_strategy(profile).select(THREE_SECTOR_UNIVERSE)
    assert tickers(picks) == ["T1", "H1", "U1", "T2"]


def test_score_ties_broken_by_ticker():
    # Growth score is the return alone, so equal returns tie exactly.
    universe = [
        stock("D", "Financials", 0.10, 0.5),
        stock("C", "Utilities", 0.20, 0.9),
        stock("A", "Technology", 0.20, 0.1),
        stock("B", "Healthcare", 0.20, 0.3),
    ]
    assert tickers(GrowthStrategy().select(universe)) == ["A", "B", "C", "D"]
    # Conservative with identical return and volatility ties too.
    tied = [stock(t, s, 0.10, 0.2) for t, s in [("Z", "S1"), ("M", "S2"), ("K", "S3"), ("B", "S1"), ("A", "S2")]]
    assert tickers(ConservativeStrategy().select(tied)) == ["A", "B", "K", "M"]


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_selection_is_independent_of_input_order(profile):
    strategy = get_strategy(profile)
    for universe in (UNIVERSE, FORCING_UNIVERSE, THREE_SECTOR_UNIVERSE):
        expected = strategy.select(universe)
        for seed in range(20):
            assert strategy.select(shuffled(universe, seed)) == expected
        assert strategy.select(list(reversed(universe))) == expected


@pytest.mark.parametrize(
    "universe",
    [
        [],
        [stock("A", "S1", 0.1, 0.2), stock("B", "S2", 0.1, 0.2), stock("C", "S3", 0.1, 0.2)],  # 3 stocks
        [stock(f"T{i}", "S1" if i < 2 else "S2", 0.1, 0.2) for i in range(6)],  # 6 stocks, 2 sectors
        [stock(f"T{i}", "S1", 0.1, 0.2) for i in range(4)],  # 1 sector
    ],
)
@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_no_valid_set_raises_value_error(profile, universe):
    with pytest.raises(ValueError, match="portfolio"):
        get_strategy(profile).select(universe)


def test_minimal_valid_universe_is_accepted():
    universe = [
        stock("A", "S1", 0.1, 0.2),
        stock("B", "S1", 0.1, 0.2),
        stock("C", "S2", 0.1, 0.2),
        stock("D", "S3", 0.1, 0.2),
    ]
    for profile in ALL_PROFILES:
        assert sorted(tickers(get_strategy(profile).select(universe))) == ["A", "B", "C", "D"]


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_duplicate_tickers_raise_value_error(profile):
    universe = UNIVERSE + [stock("A1", "Technology", 0.5, 0.1)]
    with pytest.raises(ValueError, match="duplicate"):
        get_strategy(profile).select(universe)


def test_non_finite_values_raise_value_error():
    universe = UNIVERSE + [stock("BAD", "Energy", float("nan"), 0.1)]
    with pytest.raises(ValueError, match="BAD"):
        GrowthStrategy().select(universe)


def _oracle(universe, lam):
    """Independent restatement of SPEC 6.3: the best-ranked valid 4-stock set.

    Rank by (score desc, ticker asc), then take the first 4-subset in
    lexicographic rank order with at most 2 per sector and at least 3 sectors.
    """
    ranked = sorted(universe, key=lambda s: (-(s.historical_return - lam * s.annualized_volatility), s.ticker))
    for combo in itertools.combinations(ranked, 4):
        sectors = [s.sector for s in combo]
        if len(set(sectors)) >= 3 and max(sectors.count(x) for x in set(sectors)) <= 2:
            return [s.ticker for s in combo]
    return None


def test_random_universes_match_independent_oracle():
    rng = random.Random(165)
    found = raised = 0
    for _ in range(300):
        n = rng.randint(3, 12)
        sector_pool = [f"S{i}" for i in range(rng.randint(1, 5))]
        universe = [
            stock(
                f"T{i:02d}",
                rng.choice(sector_pool),
                round(rng.uniform(-0.3, 0.8), 2),  # 2 decimals so that ties happen
                round(rng.uniform(0.05, 0.6), 2),
            )
            for i in range(n)
        ]
        for profile in ALL_PROFILES:
            strategy = get_strategy(profile)
            expected = _oracle(universe, LAMBDA[profile])
            sectors = {s.sector for s in universe}
            if n >= 4 and len(sectors) >= 3:
                assert expected is not None  # SPEC 6.3: a valid set always exists
            if expected is None:
                raised += 1
                with pytest.raises(ValueError):
                    strategy.select(universe)
            else:
                found += 1
                assert tickers(strategy.select(universe)) == expected
                assert tickers(strategy.select(shuffled(universe, n))) == expected
    assert found > 300 and raised > 30  # the generator exercises both outcomes


# ------------------------------------------------------------------ weights


def test_conservative_inverse_volatility_weights():
    strategy = ConservativeStrategy()
    selected = strategy.select(UNIVERSE)  # A1, U2, F1, H1: sigma .20, .05, .04, .10
    weights = strategy.weights(selected)
    # 1/sigma = 5, 20, 25, 10 (sum 60)
    assert list(weights) == ["A1", "U2", "F1", "H1"]
    assert weights["A1"] == pytest.approx(1 / 12, abs=1e-12)
    assert weights["U2"] == pytest.approx(1 / 3, abs=1e-12)
    assert weights["F1"] == pytest.approx(5 / 12, abs=1e-12)
    assert weights["H1"] == pytest.approx(1 / 6, abs=1e-12)
    assert sum(weights.values()) == pytest.approx(1.0, abs=1e-12)


def test_conservative_lower_volatility_gets_larger_weight():
    weights = ConservativeStrategy().weights(
        [stock("A", "S1", 0.1, 0.4), stock("B", "S2", 0.1, 0.1), stock("C", "S3", 0.1, 0.2), stock("D", "S3", 0.1, 0.2)]
    )
    assert weights["B"] > weights["C"] == weights["D"] > weights["A"]
    # 1/sigma = 2.5, 10, 5, 5 -> sum 22.5 -> B = 10/22.5
    assert weights["B"] == pytest.approx(10 / 22.5, abs=1e-12)


@pytest.mark.parametrize("bad_sigma", [0.0, -0.1, float("nan"), float("inf")])
def test_conservative_rejects_zero_or_invalid_volatility(bad_sigma):
    selected = [
        stock("A", "S1", 0.1, 0.2),
        stock("B", "S2", 0.1, bad_sigma),
        stock("C", "S3", 0.1, 0.2),
        stock("D", "S3", 0.1, 0.2),
    ]
    with pytest.raises(ValueError, match="B"):
        ConservativeStrategy().weights(selected)


def test_conservative_zero_volatility_stock_reaches_error_through_suggest():
    # A zero-sigma stock with a high enough score gets picked, then weights raise.
    universe = [stock("Z", "S1", 0.5, 0.0)] + [stock(f"T{i}", f"S{i % 3 + 1}", 0.1, 0.2) for i in range(5)]
    with pytest.raises(ValueError, match="Z"):
        suggest_portfolio(universe, RiskProfile.CONSERVATIVE, 100_000)


def test_balanced_equal_weights():
    selected = BalancedStrategy().select(UNIVERSE)
    assert BalancedStrategy().weights(selected) == {"A1": 0.25, "A2": 0.25, "H1": 0.25, "U1": 0.25}


def test_growth_rank_weights():
    strategy = GrowthStrategy()
    selected = strategy.select(UNIVERSE)  # A1, A2, H1, U1
    assert strategy.weights(selected) == {"A1": 0.4, "A2": 0.3, "H1": 0.2, "U1": 0.1}


def test_growth_weights_follow_rank_not_input_or_ticker():
    strategy = GrowthStrategy()
    universe = [
        stock("W", "S1", 0.05, 0.1),
        stock("X", "S2", 0.09, 0.1),
        stock("Y", "S3", 0.07, 0.1),
        stock("Z", "S4", 0.20, 0.1),
    ]
    assert strategy.weights(strategy.select(universe)) == {"Z": 0.4, "X": 0.3, "Y": 0.2, "W": 0.1}


def test_growth_weights_need_four_stocks():
    with pytest.raises(ValueError):
        GrowthStrategy().weights(UNIVERSE[:3])


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_weights_sum_to_one(profile):
    strategy = get_strategy(profile)
    weights = strategy.weights(strategy.select(UNIVERSE))
    assert sum(weights.values()) == pytest.approx(1.0, abs=1e-12)
    assert all(w > 0 for w in weights.values())


# -------------------------------------------------------------- explanation


def _explain(profile, universe=UNIVERSE):
    strategy = get_strategy(profile)
    selected = strategy.select(universe)
    return strategy.explain(selected, strategy.weights(selected))


def test_explanation_is_deterministic():
    for profile in ALL_PROFILES:
        first = _explain(profile)
        assert first == _explain(profile)
        assert first == _explain(profile, shuffled(UNIVERSE, 7))
        assert first == _explain(profile, list(reversed(UNIVERSE)))


def test_explanation_exact_text_conservative():
    expected = (
        "1. A1 (Alpha One), Technology: historical return 30.00%, annualized volatility 20.00%, "
        "score 0.0000, weight 8.33%\n"
        "2. U2 (Util Two), Utilities: historical return 4.00%, annualized volatility 5.00%, "
        "score -0.0350, weight 33.33%\n"
        "3. F1 (Fin One), Financials: historical return 2.00%, annualized volatility 4.00%, "
        "score -0.0400, weight 41.67%\n"
        "4. H1 (Health One), Healthcare: historical return 10.00%, annualized volatility 10.00%, "
        "score -0.0500, weight 16.67%\n"
    )
    text = _explain(RiskProfile.CONSERVATIVE)
    assert text.startswith(expected)


def test_explanation_lines_in_rank_order_with_every_field():
    for profile in ALL_PROFILES:
        strategy = get_strategy(profile)
        selected = strategy.select(UNIVERSE)
        lines = _explain(profile).split("\n\n")[0].splitlines()
        assert len(lines) == 4
        for rank, (line, s) in enumerate(zip(lines, selected), start=1):
            assert line.startswith(f"{rank}. {s.ticker} ({s.company_name}), {s.sector}:")
            for label in ("historical return", "annualized volatility", "score", "weight"):
                assert label in line


def test_explanation_weights_match_basis_points_and_total_100():
    for profile in ALL_PROFILES:
        text = _explain(profile)
        percents = re.findall(r"weight (\d+\.\d\d)%", text)
        assert len(percents) == 4
        assert sum(Decimal(p) for p in percents) == Decimal("100.00")
    assert re.findall(r"weight (\d+\.\d\d)%", _explain(RiskProfile.GROWTH)) == ["40.00", "30.00", "20.00", "10.00"]
    assert re.findall(r"weight (\d+\.\d\d)%", _explain(RiskProfile.BALANCED)) == ["25.00"] * 4


def test_explanation_weights_add_to_100_for_awkward_weights():
    # Three equal-ish weights give 33.33 + 33.33 + 33.34-style splits; the text must still total 100.00.
    selected = [stock(f"T{i}", f"S{i}", 0.1, 0.1 + 0.03 * i) for i in range(4)]
    strategy = ConservativeStrategy()
    text = strategy.explain(selected, strategy.weights(selected))
    assert sum(Decimal(p) for p in re.findall(r"weight (\d+\.\d\d)%", text)) == Decimal("100.00")


def test_explanation_rounds_half_up_and_never_shows_negative_zero():
    selected = [
        stock("A", "S1", 0.12345, 0.2),  # 12.345% -> 12.35% (half-up)
        stock("B", "S2", -0.00001, 0.2),  # -0.001% -> 0.00%, not -0.00%
        stock("C", "S3", -0.12345, 0.2),  # -12.345% -> -12.35% (half-up, away from zero)
        stock("D", "S3", 0.0, 0.2),
    ]
    strategy = BalancedStrategy()
    text = strategy.explain(selected, strategy.weights(selected))
    assert "historical return 12.35%" in text
    assert "historical return 0.00%" in text
    assert "historical return -12.35%" in text
    assert "-0.00" not in text


def test_explanation_score_has_four_decimals_half_up():
    selected = [
        stock("A", "S1", 0.12345, 0.0),  # growth score 0.12345 -> 0.1235
        stock("B", "S2", 0.1, 0.0),
        stock("C", "S3", 0.1, 0.0),
        stock("D", "S3", 0.1, 0.0),
    ]
    strategy = GrowthStrategy()
    text = strategy.explain(selected, strategy.weights(selected))
    assert "score 0.1235," in text
    assert "score 0.1000," in text


def test_explanation_differs_per_profile_and_names_lambda_and_rule():
    texts = {p: _explain(p) for p in ALL_PROFILES}
    assert len(set(texts.values())) == 3
    c, b, g = (texts[p] for p in ALL_PROFILES)
    assert "Conservative profile" in c and "lambda = 1.5" in c and "inverse volatility" in c
    assert "Balanced profile" in b and "lambda = 0.5" in b and "25%" in b
    assert "Growth profile" in g and "lambda = 0.0" in g and "40%" in g and "10%" in g
    for text in texts.values():
        assert "at most 2 stocks from any one sector" in text
        assert "at least 3 different sectors" in text


def test_explanation_lists_the_sectors_of_the_actual_picks():
    # Conservative picks A1, U2, F1, H1: four sectors. Growth picks A1, A2, H1, U1: three.
    assert "cover 4 sectors (Financials, Healthcare, Technology, Utilities)" in _explain(RiskProfile.CONSERVATIVE)
    assert "cover 3 sectors (Healthcare, Technology, Utilities)" in _explain(RiskProfile.GROWTH)


# ------------------------------------------------------------ get_strategy


def test_get_strategy_matches_profile():
    expected = {
        RiskProfile.CONSERVATIVE: ConservativeStrategy,
        RiskProfile.BALANCED: BalancedStrategy,
        RiskProfile.GROWTH: GrowthStrategy,
    }
    for profile in RiskProfile:
        strategy = get_strategy(profile)
        assert strategy.profile is profile
        assert type(strategy) is expected[profile]
        assert strategy.risk_aversion == LAMBDA[profile]


# ----------------------------------------------------------- suggest_portfolio


def test_suggest_portfolio_growth_end_to_end():
    suggestion = suggest_portfolio(UNIVERSE, RiskProfile.GROWTH, 100_000)  # $1,000.00
    assert suggestion.profile is RiskProfile.GROWTH
    assert [h.ticker for h in suggestion.holdings] == ["A1", "A2", "H1", "U1"]
    assert [h.percent_bp for h in suggestion.holdings] == [4000, 3000, 2000, 1000]
    assert [h.amount_cents for h in suggestion.holdings] == [40_000, 30_000, 20_000, 10_000]
    assert [h.weight for h in suggestion.holdings] == [0.4, 0.3, 0.2, 0.1]
    # 0.4*0.30 + 0.3*0.28 + 0.2*0.10 + 0.1*0.06 = 0.12 + 0.084 + 0.02 + 0.006 = 0.23
    assert suggestion.portfolio_return == pytest.approx(0.23, abs=1e-12)
    assert suggestion.est_final_value_cents == 123_000
    assert suggestion.explanation == _explain(RiskProfile.GROWTH)


def test_suggest_portfolio_conservative_end_to_end():
    suggestion = suggest_portfolio(UNIVERSE, RiskProfile.CONSERVATIVE, 100_001)
    assert [h.ticker for h in suggestion.holdings] == ["A1", "U2", "F1", "H1"]
    assert [h.percent_bp for h in suggestion.holdings] == [833, 3333, 4167, 1667]
    # 100,001 cents x (1/12, 1/3, 5/12, 1/6) = 8333.4, 33333.67, 41667.08, 16666.83
    # floors 8333, 33333, 41667, 16666 (sum 99,999); 2 leftover go to the
    # largest remainders, H1 (.83) and U2 (.67).
    assert [h.amount_cents for h in suggestion.holdings] == [8333, 33334, 41667, 16667]
    assert sum(h.amount_cents for h in suggestion.holdings) == 100_001
    # R = 0.30/12 + 0.04/3 + 0.02*5/12 + 0.10/6
    assert suggestion.portfolio_return == pytest.approx(0.30 / 12 + 0.04 / 3 + 0.02 * 5 / 12 + 0.10 / 6, abs=1e-12)


def test_suggest_portfolio_balanced_totals():
    suggestion = suggest_portfolio(UNIVERSE, RiskProfile.BALANCED, 100_003)
    assert [h.ticker for h in suggestion.holdings] == ["A1", "A2", "H1", "U1"]
    assert sum(h.percent_bp for h in suggestion.holdings) == 10_000
    assert sum(h.amount_cents for h in suggestion.holdings) == 100_003
    assert all(h.weight == 0.25 for h in suggestion.holdings)
    # R = (0.30 + 0.28 + 0.10 + 0.06) / 4 = 0.185; final = round_half_up(100003 * 1.185) = 118503.555 -> 118504
    assert suggestion.portfolio_return == pytest.approx(0.185, abs=1e-12)
    assert suggestion.est_final_value_cents == 118_504


def test_suggest_portfolio_uses_the_analytics_module_functions(monkeypatch):
    calls = {}

    def fake_return(weights, returns):
        calls["return"] = (dict(weights), dict(returns))
        return 0.5

    def fake_final(investment_cents, r):
        calls["final"] = (investment_cents, r)
        return 12345

    monkeypatch.setattr(analytics, "portfolio_return", fake_return)
    monkeypatch.setattr(analytics, "estimated_final_value_cents", fake_final)
    suggestion = suggest_portfolio(UNIVERSE, RiskProfile.BALANCED, 50_000)
    assert suggestion.portfolio_return == 0.5
    assert suggestion.est_final_value_cents == 12345
    assert calls["return"][0] == {"A1": 0.25, "A2": 0.25, "H1": 0.25, "U1": 0.25}
    assert calls["return"][1] == {"A1": 0.30, "A2": 0.28, "H1": 0.10, "U1": 0.06}
    assert calls["final"] == (50_000, 0.5)


def test_suggest_portfolio_is_independent_of_input_order():
    for profile in ALL_PROFILES:
        expected = suggest_portfolio(UNIVERSE, profile, 123_457)
        for seed in range(5):
            assert suggest_portfolio(shuffled(UNIVERSE, seed), profile, 123_457) == expected


def test_suggest_portfolio_raises_without_a_valid_set():
    with pytest.raises(ValueError):
        suggest_portfolio(UNIVERSE[:3], RiskProfile.GROWTH, 100_000)


# ------------------------------------------------- numpy floats in the text


def test_formatting_accepts_numpy_floats():
    import pandas as pd

    series = pd.Series([0.12345, -0.00001, 0.1])
    assert type(series.iloc[0]).__module__ == "numpy"
    plain = [stock("A", "S1", 0.12345, 0.1), stock("B", "S2", -0.00001, 0.2),
             stock("C", "S3", 0.1, 0.2), stock("D", "S3", 0.1, 0.2)]
    numpy_based = [stock("A", "S1", series.iloc[0], series.iloc[2]), stock("B", "S2", series.iloc[1], 0.2),
                   stock("C", "S3", series.iloc[2], 0.2), stock("D", "S3", 0.1, 0.2)]
    strategy = GrowthStrategy()
    text_plain = strategy.explain(plain, strategy.weights(plain))
    text_numpy = strategy.explain(numpy_based, strategy.weights(numpy_based))
    assert text_numpy == text_plain
    assert "historical return 12.35%" in text_numpy


def test_growth_explanation_says_volatility_does_not_affect_ranking():
    note = "Because lambda is 0.0, volatility does not affect the ranking."
    assert note in _explain(RiskProfile.GROWTH)
    assert "does not affect the ranking" not in _explain(RiskProfile.CONSERVATIVE)
    assert "does not affect the ranking" not in _explain(RiskProfile.BALANCED)


# ------------------------------------------------------ committed snapshot
# Expected values come from an independent reader (csv, statistics, math,
# fractions only) plus _oracle above, not from portfolio code.

DATA = Path(__file__).resolve().parent.parent / "data"
INVESTMENT = 100_000  # $1,000.00

# Picks in rank order on the committed snapshot, written after running the
# independent recomputation below.
SNAPSHOT_PICKS = {
    RiskProfile.CONSERVATIVE: ["KO", "JNJ", "MRK", "AAPL"],
    RiskProfile.BALANCED: ["AMD", "KO", "JNJ", "MRK"],
    RiskProfile.GROWTH: ["AMD", "MRK", "KO", "JNJ"],
}


def _independent_universe():
    """csv/statistics/math recomputation of every stock's stats."""
    prices = {}
    with open(DATA / "prices.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            prices.setdefault(row["ticker"], []).append((row["date"], float(row["adj_close"])))
    meta = {}
    with open(DATA / "metadata.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            meta[row["ticker"]] = (row["company_name"], row["sector"])
    out = []
    for ticker, rows in prices.items():
        p = [price for _, price in sorted(rows)]
        daily = [p[i] / p[i - 1] - 1 for i in range(1, len(p))]
        out.append(
            StockStats(
                ticker, meta[ticker][0], meta[ticker][1],
                (p[-1] - p[0]) / p[0], statistics.stdev(daily) * math.sqrt(252),
            )
        )
    return sorted(out, key=lambda s: s.ticker)


def _independent_weights(profile, picks):
    """Exact Fraction weights from the SPEC section 6.2 rules."""
    if profile is RiskProfile.CONSERVATIVE:
        inv = [1 / Fraction(s.annualized_volatility) for s in picks]
        return [x / sum(inv) for x in inv]
    if profile is RiskProfile.BALANCED:
        return [Fraction(1, 4)] * 4
    return [Fraction(2, 5), Fraction(3, 10), Fraction(1, 5), Fraction(1, 10)]


@pytest.fixture(scope="module")
def snapshot_universe():
    from portfolio.data_loader import load_metadata, load_prices

    return analytics.analyze_universe(load_prices(), load_metadata())


def test_snapshot_independent_stats_match_universe(snapshot_universe):
    independent = _independent_universe()
    assert tickers(snapshot_universe) == tickers(independent)
    for a, b in zip(snapshot_universe, independent):
        assert (a.sector, a.company_name) == (b.sector, b.company_name)
        assert a.historical_return == pytest.approx(b.historical_return, abs=1e-12)
        assert a.annualized_volatility == pytest.approx(b.annualized_volatility, abs=1e-12)


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_snapshot_ac1_ac2_every_profile(profile, snapshot_universe):
    with open(DATA / "metadata.csv", newline="", encoding="utf-8") as f:
        sector_of = {row["ticker"]: row["sector"] for row in csv.DictReader(f)}
    suggestion = suggest_portfolio(snapshot_universe, profile, INVESTMENT)
    picked = [h.ticker for h in suggestion.holdings]
    assert len(picked) == 4 and len(set(picked)) == 4
    sectors = [sector_of[t] for t in picked]
    assert len(set(sectors)) >= 3
    assert max(sectors.count(s) for s in set(sectors)) <= 2


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_snapshot_picks_match_independent_recomputation_and_literals(profile, snapshot_universe):
    expected = _oracle(_independent_universe(), LAMBDA[profile])
    assert expected is not None
    picks = tickers(get_strategy(profile).select(snapshot_universe))
    assert picks == expected
    assert picks == SNAPSHOT_PICKS[profile]


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_snapshot_return_and_final_value_match_fractions(profile, snapshot_universe):
    independent = {s.ticker: s for s in _independent_universe()}
    suggestion = suggest_portfolio(snapshot_universe, profile, INVESTMENT)
    picks = [independent[h.ticker] for h in suggestion.holdings]
    weights = _independent_weights(profile, picks)
    exact_return = sum(w * Fraction(s.historical_return) for w, s in zip(weights, picks))
    assert suggestion.portfolio_return == pytest.approx(float(exact_return), abs=1e-12)
    expected_cents = math.floor(INVESTMENT * (1 + exact_return) + Fraction(1, 2))  # round half up
    assert suggestion.est_final_value_cents == expected_cents
    for h, w in zip(suggestion.holdings, weights):
        assert h.weight == pytest.approx(float(w), abs=1e-12)
    assert sum(h.amount_cents for h in suggestion.holdings) == INVESTMENT
    assert sum(h.percent_bp for h in suggestion.holdings) == 10_000


@pytest.mark.parametrize("profile", ALL_PROFILES)
def test_snapshot_suggestion_is_deterministic(profile, snapshot_universe):
    expected = suggest_portfolio(snapshot_universe, profile, INVESTMENT)
    assert suggest_portfolio(snapshot_universe, profile, INVESTMENT) == expected
    for seed in range(10):
        assert suggest_portfolio(shuffled(snapshot_universe, seed), profile, INVESTMENT) == expected
    assert suggest_portfolio(list(reversed(snapshot_universe)), profile, INVESTMENT) == expected
