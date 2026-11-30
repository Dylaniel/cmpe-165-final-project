"""Parse and validate user input (docs/SPEC.md section 9).

Serves FR-1, FR-2, FR-3 and AC-6. Pure functions: no UI, no I/O.
"""

from __future__ import annotations

import re
from decimal import Decimal

from portfolio.models import InvalidInputError, RiskProfile

# Amount bounds in integer cents.
# O7 (decided), inclusive: minimum $1.00, maximum $1,000,000,000.00.
MIN_AMOUNT_CENTS: int = 100
MAX_AMOUNT_CENTS: int = 100_000_000_000

# User-facing messages. The exact text is part of SPEC section 9.1.
# MSG_BELOW_MIN and MSG_ABOVE_MAX follow the O7 bounds (decided).
MSG_BLANK = "Please enter an investment amount."
MSG_NOT_POSITIVE = "The investment amount must be greater than zero."
MSG_TOO_MANY_DECIMALS = "Use at most 2 decimal places."
MSG_BAD_FORMAT = (
    "Enter a plain number such as 1000 or 1000.50, without $, commas, spaces, or signs."
)
MSG_BELOW_MIN = "The minimum investment is $1.00."
MSG_ABOVE_MAX = "The maximum investment is $1,000,000,000.00."
MSG_BAD_PROFILE = "Choose a risk profile: Conservative, Balanced, or Growth."

# ASCII digits only. Python's \d and $ accept more (other Unicode digits, a
# trailing newline), so use [0-9] with fullmatch.
_ACCEPTED = re.compile(r"[0-9]+(\.[0-9]{1,2})?")
_NEGATIVE = re.compile(r"-[0-9]+(\.[0-9]+)?")
_TOO_MANY_DECIMALS = re.compile(r"[0-9]+\.[0-9]{3,}")
# The maximum has 10 digits before the point, so any longer whole part is
# above the maximum. Checking the length first keeps very long digit strings
# away from int() and Decimal precision limits.
_MAX_WHOLE_DIGITS = len(str(MAX_AMOUNT_CENTS // 100))

_PROFILES = {p.name.lower(): p for p in RiskProfile}


def parse_amount(raw: str) -> int:
    """Convert the user's amount text to integer cents.

    Args:
        raw: The text as typed. Leading and trailing whitespace is stripped
            before validation.

    Returns:
        The amount in integer cents, for example "1000.50" -> 100050.

    Raises:
        InvalidInputError: with one of the MSG_* messages above. The checks run
            in the order given in SPEC section 9.1.

    Serves: FR-1, FR-3, AC-6. Bounds: O7 (decided, inclusive).
    """
    text = raw.strip()
    if text == "":
        raise InvalidInputError(MSG_BLANK)
    if _NEGATIVE.fullmatch(text):
        raise InvalidInputError(MSG_NOT_POSITIVE)
    if _TOO_MANY_DECIMALS.fullmatch(text):
        raise InvalidInputError(MSG_TOO_MANY_DECIMALS)
    if not _ACCEPTED.fullmatch(text):
        raise InvalidInputError(MSG_BAD_FORMAT)

    whole = text.split(".")[0].lstrip("0")
    if len(whole) > _MAX_WHOLE_DIGITS:
        raise InvalidInputError(MSG_ABOVE_MAX)
    cents = int(Decimal(text) * 100)  # at most 2 decimals, so exact
    if cents == 0:
        raise InvalidInputError(MSG_NOT_POSITIVE)
    if cents < MIN_AMOUNT_CENTS:
        raise InvalidInputError(MSG_BELOW_MIN)
    if cents > MAX_AMOUNT_CENTS:
        raise InvalidInputError(MSG_ABOVE_MAX)
    return cents


def parse_risk_profile(raw: str) -> RiskProfile:
    """Convert the selected profile name to a RiskProfile.

    Args:
        raw: "Conservative", "Balanced" or "Growth". Case is ignored and
            surrounding whitespace is stripped.

    Returns:
        The matching RiskProfile member.

    Raises:
        InvalidInputError: with MSG_BAD_PROFILE for any other value.

    Serves: FR-2, FR-3 (SPEC section 9.3).
    """
    profile = _PROFILES.get(raw.strip().lower())
    if profile is None:
        raise InvalidInputError(MSG_BAD_PROFILE)
    return profile
