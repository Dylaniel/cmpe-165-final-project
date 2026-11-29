"""Parse and validate user input (docs/SPEC.md section 9).

Serves FR-1, FR-2, FR-3 and AC-6. Pure functions: no UI, no I/O.
"""

from __future__ import annotations

from portfolio.models import InvalidInputError, RiskProfile  # noqa: F401  (used by the implementation)

# Amount bounds in integer cents.
# O7: TBD (group decision). Candidate, pending group approval:
# minimum $1.00, maximum $1,000,000,000.00.
MIN_AMOUNT_CENTS: int = 100
MAX_AMOUNT_CENTS: int = 100_000_000_000

# User-facing messages. The exact text is part of SPEC section 9.1.
# MSG_BELOW_MIN and MSG_ABOVE_MAX follow the O7 candidate bounds.
MSG_BLANK = "Please enter an investment amount."
MSG_NOT_POSITIVE = "The investment amount must be greater than zero."
MSG_TOO_MANY_DECIMALS = "Use at most 2 decimal places."
MSG_BAD_FORMAT = (
    "Enter a plain number such as 1000 or 1000.50, without $, commas, spaces, or signs."
)
MSG_BELOW_MIN = "The minimum investment is $1.00."
MSG_ABOVE_MAX = "The maximum investment is $1,000,000,000.00."
MSG_BAD_PROFILE = "Choose a risk profile: Conservative, Balanced, or Growth."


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

    Serves: FR-1, FR-3, AC-6. Bounds: O7 (candidate values above).
    """
    raise NotImplementedError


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
    raise NotImplementedError
