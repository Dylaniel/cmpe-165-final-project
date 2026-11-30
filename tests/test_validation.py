"""Input validation tests (docs/SPEC.md section 9, AC-6, FR-1 to FR-3).

One test per row of the SPEC section 9.2 table, plus boundaries, hostile
input and the risk-profile cases. Implemented in task T3.1.
"""

import pytest

from portfolio.models import InvalidInputError, RiskProfile
from portfolio.validation import parse_amount, parse_risk_profile

# Expected messages written as literals (SPEC section 9.1), not imported.
BLANK = "Please enter an investment amount."
NOT_POSITIVE = "The investment amount must be greater than zero."
TOO_MANY_DECIMALS = "Use at most 2 decimal places."
BAD_FORMAT = "Enter a plain number such as 1000 or 1000.50, without $, commas, spaces, or signs."
BELOW_MIN = "The minimum investment is $1.00."
ABOVE_MAX = "The maximum investment is $1,000,000,000.00."
BAD_PROFILE = "Choose a risk profile: Conservative, Balanced, or Growth."


def assert_rejected(raw, message):
    with pytest.raises(InvalidInputError) as info:
        parse_amount(raw)
    assert str(info.value) == message


def test_accepts_whole_number():
    assert parse_amount("1000") == 100000


def test_accepts_one_decimal_place():
    assert parse_amount("1000.5") == 100050


def test_accepts_two_decimal_places():
    assert parse_amount("1000.50") == 100050


def test_accepts_leading_zeros():
    assert parse_amount("0001.05") == 105


def test_returns_int():
    assert type(parse_amount("12.34")) is int
    assert parse_amount("12.34") == 1234


def test_one_cent_against_minimum():
    assert_rejected("0.01", BELOW_MIN)


def test_ac6_rejects_blank():
    assert_rejected("", BLANK)


def test_ac6_rejects_whitespace_only():
    assert_rejected("   ", BLANK)


def test_ac6_rejects_tab_newline_whitespace_only():
    assert_rejected("\t\n \r\n", BLANK)


def test_ac6_rejects_negative():
    assert_rejected("-5", NOT_POSITIVE)


def test_ac6_rejects_negative_with_decimals():
    assert_rejected("-5.5", NOT_POSITIVE)
    assert_rejected("-5.555", NOT_POSITIVE)  # step 2 wins over step 3


def test_ac6_rejects_zero():
    assert_rejected("0", NOT_POSITIVE)
    assert_rejected("0.00", NOT_POSITIVE)
    assert_rejected("000", NOT_POSITIVE)


def test_ac6_rejects_non_numeric():
    assert_rejected("abc", BAD_FORMAT)


def test_ac6_rejects_dollar_sign():
    assert_rejected("$1000", BAD_FORMAT)


def test_ac6_rejects_commas():
    assert_rejected("1,000", BAD_FORMAT)


def test_ac6_rejects_inner_space():
    assert_rejected("1 000", BAD_FORMAT)


def test_ac6_rejects_plus_sign():
    assert_rejected("+5", BAD_FORMAT)


def test_ac6_rejects_scientific_notation():
    assert_rejected("1e3", BAD_FORMAT)


def test_ac6_rejects_more_than_two_decimals():
    assert_rejected("10.555", TOO_MANY_DECIMALS)
    assert_rejected("1.000", TOO_MANY_DECIMALS)


def test_ac6_rejects_trailing_or_leading_point():
    assert_rejected("1000.", BAD_FORMAT)
    assert_rejected(".50", BAD_FORMAT)


def test_ac6_rejects_other_malformed_numbers():
    for raw in ["--5", "-", "-.5", "1.2.3", "1..5", "NaN", "inf", "0x10", "1_000", "-abc"]:
        assert_rejected(raw, BAD_FORMAT)


def test_ac6_rejects_non_ascii_digits():
    # Arabic-Indic, fullwidth and superscript digits must not pass as digits.
    for raw in ["١٢٣", "１００", "10²", "1٠.50"]:
        assert_rejected(raw, BAD_FORMAT)


def test_ac6_rejects_non_ascii_negative_and_decimals():
    assert_rejected("-٥", BAD_FORMAT)
    assert_rejected("1.٥٥٥", BAD_FORMAT)


def test_ac6_rejects_inner_newline_and_tab():
    assert_rejected("10\n00", BAD_FORMAT)
    assert_rejected("10\t00", BAD_FORMAT)
    assert_rejected("1000\n5", BAD_FORMAT)


def test_strips_surrounding_whitespace():
    assert parse_amount(" 250 ") == 25000


def test_strips_tab_and_newline_whitespace():
    assert parse_amount("\t250\n") == 25000
    assert parse_amount("\r\n 250.5 \t") == 25050


def test_minimum_boundary():
    assert_rejected("0.99", BELOW_MIN)
    assert parse_amount("1.00") == 100
    assert parse_amount("1") == 100
    assert parse_amount("1.01") == 101


def test_maximum_boundary():
    assert parse_amount("1000000000.00") == 100_000_000_000
    assert parse_amount("999999999.99") == 99_999_999_999
    assert_rejected("1000000000.01", ABOVE_MAX)
    assert_rejected("1000000001", ABOVE_MAX)


def test_very_long_digit_strings():
    assert_rejected("9" * 5000, ABOVE_MAX)
    assert_rejected("1" + "0" * 5000 + ".00", ABOVE_MAX)
    assert_rejected("1." + "5" * 5000, TOO_MANY_DECIMALS)
    assert_rejected("-" + "7" * 5000, NOT_POSITIVE)
    assert_rejected("7" * 5000 + "x", BAD_FORMAT)
    # Leading zeros do not make a small amount look big.
    assert parse_amount("0" * 5000 + "5") == 500
    assert_rejected("0" * 5000, NOT_POSITIVE)
    assert_rejected("0" * 5000 + ".50", BELOW_MIN)


def test_ac6_every_invalid_input_has_a_message():
    rows = [
        ("", BLANK),
        ("   ", BLANK),
        ("-5", NOT_POSITIVE),
        ("0", NOT_POSITIVE),
        ("0.00", NOT_POSITIVE),
        ("abc", BAD_FORMAT),
        ("$1000", BAD_FORMAT),
        ("1,000", BAD_FORMAT),
        ("1 000", BAD_FORMAT),
        ("+5", BAD_FORMAT),
        ("1e3", BAD_FORMAT),
        ("10.555", TOO_MANY_DECIMALS),
        ("1000.", BAD_FORMAT),
        (".50", BAD_FORMAT),
        ("0.01", BELOW_MIN),
        ("1000000000.01", ABOVE_MAX),
    ]
    for raw, message in rows:
        assert_rejected(raw, message)


def test_invalid_input_error_is_a_value_error():
    with pytest.raises(ValueError):
        parse_amount("abc")


def test_parse_risk_profile_accepts_three_profiles():
    assert parse_risk_profile("Conservative") is RiskProfile.CONSERVATIVE
    assert parse_risk_profile("balanced") is RiskProfile.BALANCED
    assert parse_risk_profile(" GROWTH ") is RiskProfile.GROWTH
    assert parse_risk_profile("\tgrowth\n") is RiskProfile.GROWTH


def test_parse_risk_profile_rejects_unknown():
    for raw in ["", "   ", "Aggressive", "Conservativ", "Growth Plus", "CONSERVATIVE1", "Bal anced"]:
        with pytest.raises(InvalidInputError) as info:
            parse_risk_profile(raw)
        assert str(info.value) == BAD_PROFILE
