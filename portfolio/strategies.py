"""Strategy pattern for the three risk profiles (docs/SPEC.md sections 6 and 10.5).

The strategy and its parameters are final (O3, approved by the group):
lambda is 1.5, 0.5 and 0.0, and the weighting rules are inverse volatility,
equal weight and 40/30/20/10 by rank. Do not tune them after seeing the data.

Serves FR-8, FR-9, FR-10, FR-11 and FR-12. Explanations come from
deterministic templates; no AI API is called (NFR-5).
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from decimal import ROUND_HALF_UP, Decimal

from portfolio import allocation, analytics
from portfolio.models import Holding, PortfolioSuggestion, RiskProfile, StockStats

PORTFOLIO_SIZE = 4  # FR-8: exactly four stocks
MIN_SECTORS = 3  # FR-9: at least three sectors
MAX_PER_SECTOR = 2  # SPEC section 6.3: at most two picks per sector

GROWTH_RANK_WEIGHTS = (0.40, 0.30, 0.20, 0.10)  # SPEC section 6.2, in rank order

_PERCENT_STEP = Decimal("0.01")
_SCORE_STEP = Decimal("0.0001")


def _round_half_up(value: Decimal, step: Decimal) -> Decimal:
    """Round to the step with ROUND_HALF_UP, never returning a negative zero."""
    rounded = value.quantize(step, rounding=ROUND_HALF_UP)
    return abs(rounded) if rounded == 0 else rounded


def _fraction_as_percent(value: float) -> str:
    """Format a decimal fraction as a percentage: 2 decimals, half-up (SPEC section 4)."""
    return f"{_round_half_up(Decimal(str(value)) * 100, _PERCENT_STEP):f}%"


def _score_text(value: float) -> str:
    """Format a score with 4 decimals, half-up."""
    return f"{_round_half_up(Decimal(str(value)), _SCORE_STEP):f}"


def _basis_points_as_percent(bp: int) -> str:
    """Format basis points as a percentage from the integer (SPEC section 4)."""
    return f"{bp // 100}.{bp % 100:02d}%"


class RiskStrategy(ABC):
    """Interface shared by all risk profiles.

    Score: score = r - risk_aversion * sigma (SPEC section 6.2). Scoring,
    selection and the explanation template are shared; each profile sets its
    own risk_aversion (lambda), weighting rule and profile paragraph.

    Attributes:
        profile: The RiskProfile this strategy serves.
        risk_aversion: Lambda in the score formula.
    """

    profile: RiskProfile
    risk_aversion: float

    # Profile-specific wording for the explanation paragraph.
    _meaning: str
    _weighting_text: str
    _lambda_note: str = ""  # optional extra clause about lambda (Growth only)

    def score(self, stock: StockStats) -> float:
        """Score one stock: historical_return - risk_aversion * annualized_volatility.

        Args:
            stock: The stock's stats (decimal fractions).

        Returns:
            The score as a float. Higher is better.

        Serves: FR-8, FR-12.
        """
        return stock.historical_return - self.risk_aversion * stock.annualized_volatility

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
            ValueError: if no valid 4-stock set exists, if a ticker appears
                twice, or if a stock has a non-finite return or volatility.

        Serves: FR-8, FR-9, AC-1, AC-2.
        """
        tickers = [stock.ticker for stock in universe]
        if len(set(tickers)) != len(tickers):
            duplicates = sorted({t for t in tickers if tickers.count(t) > 1})
            raise ValueError(f"The stock universe has duplicate tickers: {', '.join(duplicates)}.")
        for stock in universe:
            if not (
                math.isfinite(stock.historical_return)
                and math.isfinite(stock.annualized_volatility)
            ):
                raise ValueError(
                    f"{stock.ticker} has a non-finite return or volatility and cannot be scored."
                )
        sectors_available = {stock.sector for stock in universe}
        if len(universe) < PORTFOLIO_SIZE or len(sectors_available) < MIN_SECTORS:
            raise ValueError(
                f"Cannot build a {PORTFOLIO_SIZE}-stock portfolio spanning at least "
                f"{MIN_SECTORS} sectors: the universe has {len(universe)} stocks "
                f"in {len(sectors_available)} sectors."
            )

        ranked = sorted(universe, key=lambda s: (-self.score(s), s.ticker))
        picks: list[StockStats] = []
        per_sector: dict[str, int] = {}
        for stock in ranked:
            if per_sector.get(stock.sector, 0) >= MAX_PER_SECTOR:
                continue
            if len(picks) == PORTFOLIO_SIZE - 1:
                covered = {p.sector for p in picks}
                if len(covered) < MIN_SECTORS and stock.sector in covered:
                    continue
            picks.append(stock)
            per_sector[stock.sector] = per_sector.get(stock.sector, 0) + 1
            if len(picks) == PORTFOLIO_SIZE:
                break
        if len(picks) != PORTFOLIO_SIZE:
            raise ValueError(
                f"No valid {PORTFOLIO_SIZE}-stock portfolio with at most {MAX_PER_SECTOR} "
                f"stocks per sector and at least {MIN_SECTORS} sectors exists in this universe."
            )
        return picks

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
            The weight percentages come from allocation.weights_to_basis_points,
            so they match the holdings table and add up to exactly 100.00%.

        Serves: FR-12, FR-15.
        """
        basis_points = allocation.weights_to_basis_points({s.ticker: weights[s.ticker] for s in selected})
        lines = []
        for rank, stock in enumerate(selected, start=1):
            lines.append(
                f"{rank}. {stock.ticker} ({stock.company_name}), {stock.sector}: "
                f"historical return {_fraction_as_percent(stock.historical_return)}, "
                f"annualized volatility {_fraction_as_percent(stock.annualized_volatility)}, "
                f"score {_score_text(self.score(stock))}, "
                f"weight {_basis_points_as_percent(basis_points[stock.ticker])}"
            )
        sectors = sorted({s.sector for s in selected})
        paragraph = (
            f"{self.profile.value} profile: {self._meaning} Each stock's score is its "
            f"historical return minus {self.risk_aversion:.1f} times its annualized "
            f"volatility (lambda = {self.risk_aversion:.1f}), so the stocks are ranked "
            f"from the highest score to the lowest.{self._lambda_note} A stock is chosen because of its rank "
            f"and these sector rules: at most {MAX_PER_SECTOR} stocks from any one sector, "
            f"and at least {MIN_SECTORS} different sectors in the portfolio. Candidates "
            f"that would break a rule are skipped, and the next-ranked stock is considered. "
            f"The {PORTFOLIO_SIZE} picks above cover {len(sectors)} sectors "
            f"({', '.join(sectors)}). {self._weighting_text} "
            f"Historical return describes only the past year of data and does not "
            f"predict future results."
        )
        return "\n".join(lines) + "\n\n" + paragraph


class ConservativeStrategy(RiskStrategy):
    """Penalizes volatility heavily and prefers steadier stocks.

    Weights: inverse volatility, w_i proportional to 1 / sigma_i.
    """

    profile = RiskProfile.CONSERVATIVE
    risk_aversion = 1.5  # SPEC section 6.2, final (O3)

    _meaning = "it penalizes volatility heavily and prefers steadier stocks."
    _weighting_text = (
        "Money is split by inverse volatility: each stock's share is proportional to "
        "1 divided by its volatility, so calmer stocks get a larger share and "
        "more volatile stocks get a smaller one."
    )

    def weights(self, selected: Sequence[StockStats]) -> dict[str, float]:
        """Inverse-volatility weights. Raises ValueError if any sigma is 0."""
        for stock in selected:
            sigma = stock.annualized_volatility
            if not math.isfinite(sigma) or sigma <= 0:
                raise ValueError(
                    f"Cannot compute inverse-volatility weights: {stock.ticker} has "
                    f"volatility {sigma!r}, which is not a positive number."
                )
        return allocation.normalize_weights({s.ticker: 1 / s.annualized_volatility for s in selected})


class BalancedStrategy(RiskStrategy):
    """Trades return against volatility.

    Weights: equal, 25% each.
    """

    profile = RiskProfile.BALANCED
    risk_aversion = 0.5  # SPEC section 6.2, final (O3)

    _meaning = "it trades return against volatility."
    _weighting_text = "Money is split equally: each of the four stocks gets 25%."

    def weights(self, selected: Sequence[StockStats]) -> dict[str, float]:
        """Equal weights, 0.25 each."""
        return allocation.equal_weights([s.ticker for s in selected])


class GrowthStrategy(RiskStrategy):
    """Ranks on return alone and accepts higher volatility.

    Weights: by score rank, GROWTH_RANK_WEIGHTS (40% / 30% / 20% / 10%).
    """

    profile = RiskProfile.GROWTH
    risk_aversion = 0.0  # SPEC section 6.2, final (O3)

    _meaning = "it ranks on return alone and accepts higher volatility."
    _lambda_note = " Because lambda is 0.0, volatility does not affect the ranking."
    _weighting_text = (
        "Money is split by rank: the top-ranked stock gets 40%, the second 30%, "
        "the third 20% and the fourth 10%."
    )

    def weights(self, selected: Sequence[StockStats]) -> dict[str, float]:
        """Rank weights 0.40, 0.30, 0.20, 0.10 in selection order."""
        if len(selected) != len(GROWTH_RANK_WEIGHTS):
            raise ValueError(
                f"Growth weights need exactly {len(GROWTH_RANK_WEIGHTS)} stocks, "
                f"got {len(selected)}."
            )
        return allocation.normalize_weights(
            {s.ticker: w for s, w in zip(selected, GROWTH_RANK_WEIGHTS)}
        )


_STRATEGIES: dict[RiskProfile, type[RiskStrategy]] = {
    RiskProfile.CONSERVATIVE: ConservativeStrategy,
    RiskProfile.BALANCED: BalancedStrategy,
    RiskProfile.GROWTH: GrowthStrategy,
}


def get_strategy(profile: RiskProfile) -> RiskStrategy:
    """Factory: return the strategy for a risk profile.

    Args:
        profile: The chosen RiskProfile.

    Returns:
        A RiskStrategy whose profile attribute equals profile.

    Serves: FR-2, FR-8.
    """
    return _STRATEGIES[profile]()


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
    strategy = get_strategy(profile)
    selected = strategy.select(universe)
    weights = allocation.normalize_weights(strategy.weights(selected))
    amounts = allocation.allocate_cents(investment_cents, weights)
    basis_points = allocation.weights_to_basis_points(weights)
    returns = {s.ticker: s.historical_return for s in selected}
    portfolio_return = analytics.portfolio_return(weights, returns)
    final_cents = analytics.estimated_final_value_cents(investment_cents, portfolio_return)
    holdings = tuple(
        Holding(
            ticker=s.ticker,
            weight=weights[s.ticker],
            percent_bp=basis_points[s.ticker],
            amount_cents=amounts[s.ticker],
        )
        for s in selected
    )
    return PortfolioSuggestion(
        profile=profile,
        holdings=holdings,
        portfolio_return=portfolio_return,
        est_final_value_cents=final_cents,
        explanation=strategy.explain(selected, weights),
    )
