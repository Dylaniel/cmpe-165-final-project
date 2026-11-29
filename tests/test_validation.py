"""Input validation tests (docs/SPEC.md section 9, AC-6, FR-1 to FR-3).

One test per row of the SPEC section 9.2 table, plus the risk-profile cases.
Implemented in task T3.1.
"""

import pytest


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_accepts_whole_number():
    """"1000" is accepted as 100000 cents."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_accepts_one_decimal_place():
    """"1000.5" is accepted as 100050 cents."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_accepts_two_decimal_places():
    """"1000.50" is accepted as 100050 cents."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_one_cent_against_minimum():
    """"0.01" is rejected with MSG_BELOW_MIN under the candidate minimum of $1.00 (O7)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_blank():
    """"" is rejected with MSG_BLANK (step 1)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_whitespace_only():
    """"   " is rejected with MSG_BLANK (step 1)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_negative():
    """"-5" is rejected with MSG_NOT_POSITIVE (step 2)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_zero():
    """"0" and "0.00" are rejected with MSG_NOT_POSITIVE (step 5)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_non_numeric():
    """"abc" is rejected with MSG_BAD_FORMAT (step 4)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_dollar_sign():
    """"$1000" is rejected with MSG_BAD_FORMAT (step 4)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_commas():
    """"1,000" is rejected with MSG_BAD_FORMAT (step 4)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_inner_space():
    """"1 000" is rejected with MSG_BAD_FORMAT (step 4)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_plus_sign():
    """"+5" is rejected with MSG_BAD_FORMAT (step 4)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_scientific_notation():
    """"1e3" is rejected with MSG_BAD_FORMAT (step 4)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_more_than_two_decimals():
    """"10.555" is rejected with MSG_TOO_MANY_DECIMALS (step 3)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_rejects_trailing_or_leading_point():
    """"1000." and ".50" are rejected with MSG_BAD_FORMAT (step 4)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_strips_surrounding_whitespace():
    """" 250 " is accepted as 25000 cents."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_maximum_boundary():
    """"1000000000.00" is accepted; "1000000000.01" is rejected with MSG_ABOVE_MAX (O7 candidate)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac6_every_invalid_input_has_a_message():
    """Every rejected row of the SPEC 9.2 table raises InvalidInputError with its exact message."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_parse_risk_profile_accepts_three_profiles():
    """"Conservative", "balanced" and " GROWTH " map to the matching RiskProfile members."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_parse_risk_profile_rejects_unknown():
    """Any other value raises InvalidInputError with MSG_BAD_PROFILE."""
