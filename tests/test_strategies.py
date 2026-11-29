"""Strategy tests (docs/SPEC.md section 6, AC-1, AC-2, FR-8, FR-9, FR-12).

Implemented in task T5.1. The strategy is a candidate pending group approval (O3).
"""

import pytest


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac1_exactly_four_stocks_for_every_profile():
    """A valid amount and each of the three profiles gives exactly 4 holdings with 4 distinct tickers."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac2_at_least_three_sectors_for_every_profile():
    """Each profile's suggestion spans at least 3 distinct sectors."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_selection_caps_two_per_sector():
    """select never picks more than 2 stocks from one sector."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_fourth_pick_forces_new_sector():
    """If the first 3 picks cover only 2 sectors, the 4th comes from a new sector."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_score_ties_broken_by_ticker():
    """Stocks with equal scores are ordered alphabetically by ticker."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_no_valid_set_raises_value_error():
    """A universe with fewer than 3 sectors or fewer than 4 stocks raises ValueError with a clear message."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_conservative_inverse_volatility_weights():
    """Conservative weights are proportional to 1 / sigma and sum to 1."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_balanced_equal_weights():
    """Balanced weights are 0.25 each."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_growth_rank_weights():
    """Growth weights are 0.40, 0.30, 0.20, 0.10 in selection order."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_explanation_is_deterministic():
    """explain returns the identical string for identical inputs and names every pick and the profile rule."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_get_strategy_matches_profile():
    """get_strategy returns a strategy whose profile equals the requested RiskProfile, for all three."""
