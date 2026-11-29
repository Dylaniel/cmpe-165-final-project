"""Shared types used by every module (docs/SPEC.md section 10.3).

Units used throughout the project:
    - Money is integer cents (NFR-3). $1,000.00 is 100000.
    - Returns and volatility are decimal fractions. 0.12 means 12%.
    - Percent allocations are integer basis points. 10000 bp is 100.00%.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RiskProfile(Enum):
    """The three risk profiles the user can choose (FR-2, SPEC section 6)."""

    CONSERVATIVE = "Conservative"
    BALANCED = "Balanced"
    GROWTH = "Growth"


class InvalidInputError(ValueError):
    """Raised when user input is invalid (FR-3).

    ``str(error)`` is a user-facing message from SPEC section 9, which the UI
    shows as-is.
    """


@dataclass(frozen=True)
class StockStats:
    """Analysis results for one stock over the snapshot period (FR-5, FR-6, FR-16).

    Attributes:
        ticker: Stock symbol, uppercase.
        company_name: Company name from the data source.
        sector: Sector label from the data source.
        historical_return: Decimal fraction (SPEC section 4).
        annualized_volatility: Decimal fraction (SPEC section 4, D4).
    """

    ticker: str
    company_name: str
    sector: str
    historical_return: float
    annualized_volatility: float


@dataclass(frozen=True)
class Holding:
    """One stock in a suggested portfolio (FR-10).

    Attributes:
        ticker: Stock symbol.
        weight: Normalized nominal weight. Weights across holdings sum to 1.
        percent_bp: Allocation in basis points. Sums to 10000 across holdings.
        amount_cents: Allocation in integer cents. Sums to the investment.
    """

    ticker: str
    weight: float
    percent_bp: int
    amount_cents: int


@dataclass(frozen=True)
class PortfolioSuggestion:
    """A complete suggestion for one profile and amount (FR-8 to FR-12).

    Attributes:
        profile: The risk profile used.
        holdings: Exactly four holdings, in selection (score rank) order.
        portfolio_return: Weighted sum of the stock returns, decimal fraction.
        est_final_value_cents: Estimated final value in integer cents.
        explanation: Deterministic explanation text (SPEC section 6.4).
    """

    profile: RiskProfile
    holdings: tuple[Holding, ...]
    portfolio_return: float
    est_final_value_cents: int
    explanation: str


@dataclass(frozen=True)
class ScenarioResult:
    """Result of the uniform decline scenario (FR-14).

    Attributes:
        loss_cents: Estimated loss in integer cents.
        remaining_cents: Remaining value in integer cents.
            loss_cents + remaining_cents equals the investment.
    """

    loss_cents: int
    remaining_cents: int
