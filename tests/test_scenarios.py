"""Comparison and scenario tests (docs/SPEC.md sections 4 and 8, AC-7, AC-8, FR-13, FR-14).

Implemented in task T4.2.
"""

import pytest


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac7_equal_weight_return_and_final_value():
    """The equal-weight baseline gives a historical return and estimated final value matching an independent calculation."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac7_equal_weight_accepts_any_ticker_list():
    """The baseline works for any non-empty list of tickers, not only four (D8)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac8_loss_and_remaining_sum_to_investment():
    """For many amounts, loss_cents + remaining_cents equals investment_cents."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac8_loss_is_ten_percent_rounded_half_up():
    """loss_cents is round_half_up(investment_cents * 0.10); for example 5 cents gives a loss of 1 cent (0.5 rounds up)."""
