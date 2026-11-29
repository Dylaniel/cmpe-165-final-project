"""Allocation tests (docs/SPEC.md section 7, AC-3, FR-10, NFR-3).

Implemented in task T3.2 (allocation part) and task T5.1 (every-profile part).
"""

import pytest


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac3_allocations_sum_to_input_cents():
    """allocate_cents results sum exactly to total_cents for many seeded random amounts and weights."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac3_basis_points_sum_to_10000():
    """weights_to_basis_points results sum exactly to 10000 for many seeded random weights."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac3_every_profile_random_amounts():
    """For every profile and at least 10,000 seeded random amounts (plus min and max), cents and bp sums are exact."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_worked_example_thirds_and_sixths():
    """$1,000.00 at 1/3, 1/3, 1/6, 1/6 gives 33333, 33333, 16667, 16667 cents and 3333, 3333, 1667, 1667 bp."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_largest_remainder_ties_broken_by_ticker():
    """When remainders tie and there are fewer leftover cents than tied holdings, alphabetical tickers win."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_normalize_weights_sums_to_one():
    """normalize_weights returns the same keys with values summing to 1."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_normalize_weights_rejects_invalid():
    """Empty, negative, non-finite, or all-zero weights raise ValueError."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_equal_weights_any_list_of_tickers():
    """equal_weights gives 1/N for any non-empty list of distinct tickers and rejects empty or duplicate lists."""
