"""Strategy pattern for the three risk profiles (docs/SPEC.md sections 6 and 10.5).

The whole strategy is a Candidate, pending group approval (O3,
TBD (group decision)). The lambda values below are candidates and are tuned
after the data exists.

Serves FR-8, FR-9, FR-10, FR-11 and FR-12. Explanations come from
deterministic templates; no AI API is called (NFR-5).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence

from portfolio.models import PortfolioSuggestion, RiskProfile, StockStats

PORTFOLIO_SIZE = 4  # FR-8: exactly four stocks
MIN_SECTORS = 3  # FR-9: at least three sectors
MAX_PER_SECTOR = 2  # Candidate, pending group approval (O3)

GROWTH_RANK_WEIGHTS = (0.40, 0.30, 0.20, 0.10)  # Candidate, pending group approval (O3)


class RiskStrategy(ABC):
    """Interface shared by all risk profiles.

    Score: score = r - risk_aversion * sigma (SPEC section 6.2). Scoring,
    selection and the explanation template are shared; each profile sets its
    own risk_aversion (lambda) and weighting rule.

    Attributes:
        profile: The RiskProfile this strategy serves.
        risk_aversion: Lambda in the score formula.
    """

    profile: RiskProfile
    risk_aversion: float

    def score(self, stock: StockStats) -> float:
        """Score one stock: historical_return - risk_aversion * annualized_volatility.

        Args:
            stock: The stock's stats (decimal fractions).

        Returns:
            The score as a float. Higher is better.

        Serves: FR-8, FR-12.
        """
        raise NotImplementedError

    def select(self, universe: Sequence[StockStats]) -> list[StockStats]:
        """Pick PORTFOLIO_SIZE stocks with the greedy rules in SPEC section 6.3.

        Sort by score descending (ties by ticker), at most MAX_PER_SECTOR per
        sector, and a new sector for the 4th pick if the first 3 cover only 2.

        Args:
            universe: Every analyzed stock.

        Returns:
            Exactly 4 stocks in selection (score rank) order, spanning at least
            MIN_SECTORS sectors.

        Raises:
            ValueError: if no valid 4-stock set exists.

        Serves: FR-8, FR-9, AC-1, AC-2.
        """
        raise NotImplementedError

    @abstractmethod
    def weights(self, selected: Sequence[StockStats]) -> dict[str, float]:
        """Weights for the selected stocks under this profile's rule.

        Args:
            selected: The output of select, in rank order.

        Returns:
            Ticker -> weight. The weights sum to 1.

        Serves: FR-10, FR-12.
        """
        raise NotImplementedError

    def explain(self, selected: Sequence[StockStats], weights: Mapping[str, float]) -> str:
        """Deterministic explanation of the picks (SPEC section 6.4).

        Args:
            selected: The output of select, in rank order.
            weights: The output of weights.

        Returns:
            One line per pick (ticker, company, sector, return, volatility,
            score, weight) and one paragraph on how this profile's lambda and
            weighting rule shaped the result. Same inputs give the same string.

        Serves: FR-12, FR-15.
        """
        raise NotImplementedError


class ConservativeStrategy(RiskStrategy):
    """Penalizes volatility heavily and prefers steadier stocks.

    Weights: inverse volatility, w_i proportional to 1 / sigma_i.
    """

    profile = RiskProfile.CONSERVATIVE
    risk_aversion = 1.5  # Candidate, pending group approval (O3)

    def weights(self, selected: Sequence[StockStats]) -> dict[str, float]:
        """Inverse-volatility weights. Raises ValueError if any sigma is 0."""
        raise NotImplementedError


class BalancedStrategy(RiskStrategy):
    """Trades return against volatility.

    Weights: equal, 25% each.
    """

    profile = RiskProfile.BALANCED
    risk_aversion = 0.5  # Candidate, pending group approval (O3)

    def weights(self, selected: Sequence[StockStats]) -> dict[str, float]:
        """Equal weights, 0.25 each."""
        raise NotImplementedError


class GrowthStrategy(RiskStrategy):
    """Ranks on return alone and accepts higher volatility.

    Weights: by score rank, GROWTH_RANK_WEIGHTS (40% / 30% / 20% / 10%).
    """

    profile = RiskProfile.GROWTH
    risk_aversion = 0.0  # Candidate, pending group approval (O3)

    def weights(self, selected: Sequence[StockStats]) -> dict[str, float]:
        """Rank weights 0.40, 0.30, 0.20, 0.10 in selection order."""
        raise NotImplementedError


def get_strategy(profile: RiskProfile) -> RiskStrategy:
    """Factory: return the strategy for a risk profile.

    Args:
        profile: The chosen RiskProfile.

    Returns:
        A RiskStrategy whose profile attribute equals profile.

    Serves: FR-2, FR-8.
    """
    raise NotImplementedError


def suggest_portfolio(
    universe: Sequence[StockStats], profile: RiskProfile, investment_cents: int
) -> PortfolioSuggestion:
    """Build the full suggestion for one profile and amount (SPEC section 10.4, step 4).

    Calls get_strategy, select, weights, allocation.allocate_cents,
    allocation.weights_to_basis_points, analytics.portfolio_return,
    analytics.estimated_final_value_cents and explain.

    Args:
        universe: Every analyzed stock.
        profile: The chosen RiskProfile.
        investment_cents: The validated investment in integer cents.

    Returns:
        A PortfolioSuggestion with 4 holdings whose amount_cents sum to
        investment_cents and whose percent_bp sum to 10000.

    Serves: FR-8 to FR-12, AC-1, AC-2, AC-3.
    """
    raise NotImplementedError
