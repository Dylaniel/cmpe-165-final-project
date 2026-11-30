# SPEC: Stock Portfolio Suggestion Engine

This file is the single source of truth for the design. The requirements come from [ASSIGNMENT.md](ASSIGNMENT.md). If the two disagree, the assignment wins and a human updates this file.

- IDs (FR-, NFR-, AC-, R-, D-, O-) are stable. Cite them in commits, PRs, tests and docs. Never renumber an ID; retire it instead.
- "A§n" means section n of the assignment.
- Items marked `TBD (group decision)` are open. Do not resolve them in code or docs without a human decision.
- Text marked "Candidate, pending group approval" is a proposal, not a final decision.

## 1. Purpose and target users

A financial-literacy organization wants to help first-time investors understand basic portfolio construction (A§2). The user enters an investment amount and picks a risk profile. The app suggests four stocks from a fixed historical dataset and explains the choice, so a beginner can see how return, risk and diversification relate (A§1).

The app is educational only. It does not execute trades, does not guarantee returns, and has no login or user accounts (A§1, A§2).

## 2. Functional requirements

| ID | Requirement | Source |
|---|---|---|
| FR-1 | The user can enter an investment amount. | A§4A, A§9 |
| FR-2 | The user can select one risk profile: Conservative, Balanced or Growth. | A§2, A§4A, A§9 |
| FR-3 | Invalid inputs (at least blank, negative and non-numeric, plus every case in section 9) are rejected with a clear message, and the app keeps running. | A§4A, A§9 |
| FR-4 | The app runs on one consistent, documented dataset: up to 20 stocks, at least 3 sectors, about one year of daily adjusted closing prices. The data source, stocks, period and cleaning steps are documented. | A§1, A§3, A§9 |
| FR-5 | The app calculates each stock's historical return with the definition in section 4. | A§3, A§9 |
| FR-6 | Each stock has a sector classification taken from the data source. The source of the sector label is documented. | A§3, A§9 |
| FR-7 | For every stock in the dataset, the app displays the ticker, company name, sector and historical return. | A§4B, A§9 |
| FR-8 | For a valid amount and profile, the app suggests exactly four stocks chosen by the profile's strategy (section 6). | A§2, A§4C, A§9 |
| FR-9 | The four suggested stocks span at least three sectors. | A§4C, A§9 |
| FR-10 | The suggestion allocates 100% of the investment and shows each holding's percentage and dollar allocation (section 7). | A§4C, A§9 |
| FR-11 | The app calculates the portfolio return as the weighted sum of the stock returns (section 4). | A§3, A§9 |
| FR-12 | The app explains why each stock was selected and how the chosen risk profile affected the suggestion. | A§4C |
| FR-13 | The app compares the suggestion with an equal-weight portfolio by historical return and estimated final investment value (section 8). | A§4D, A§9 |
| FR-14 | The app shows the hypothetical scenario "all selected stocks decline by 10%" with the estimated loss and the remaining portfolio value (section 4). | A§4D, A§9 |
| FR-15 | The app explains the selected strategy and its limitations, and shows an educational-only disclaimer. | A§1, A§9 |
| FR-16 | Extra beyond the required calculations (D4): the app calculates each stock's annualized volatility (section 4) and shows it in the stock analysis and in the explanation. The strategy's score uses it (section 6). | D4, A§4C (a scoring system is allowed) |

## 3. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-1 | Deterministic output: the same input and the same dataset always give the same output, including ordering, tie-breaks and explanation text. |
| NFR-2 | No network calls at runtime. The app reads only the committed snapshot in `data/`. Only `scripts/fetch_data.py`, run once for task T2.3, uses the network. |
| NFR-3 | Money is integer cents in all code. No floats for money. Rounding follows sections 4 and 7. |
| NFR-4 | The app runs from the documented setup (README.md, pinned `requirements.txt`) on Windows and macOS. |
| NFR-5 | No AI API calls in application code. Explanations come from deterministic templates (A§1). |

## 4. Definitions and formulas

Required definitions, copied exactly from the assignment (A§3):

> Historical return = (Final adjusted closing price − Initial adjusted closing price) / Initial adjusted closing price
>
> Sector classification = The sector label provided by the selected data source. Students must document the source of the sector information.
>
> Portfolio return = The weighted sum of the individual stock returns.

Additional definitions for this project:

- **Initial and final adjusted closing price**: the `adj_close` on the first and last date of the snapshot period. Under the cleaning rules (section 5.4), every ticker has both dates.
- **Units**: returns and volatility are decimal fractions in code (`0.12` means 12%). They become percentages only for display, rounded half-up to 2 decimal places.
- **Daily simple return**: `d_t = p_t / p_{t-1} - 1`, for consecutive trading dates in the snapshot.
- **Annualized volatility** (D4): `σ = stdev(d) × √252`, where `stdev` is the sample standard deviation (divisor n − 1) of the daily simple returns and 252 is the usual number of trading days in a year.
- **Portfolio return**: `R = Σ w_i × r_i`, where `w_i` are the normalized nominal weights (they sum to 1, section 7) and `r_i` are the historical returns. Use the nominal weights, not weights implied by the rounded cents.
- **Estimated final value**: `final_cents = round_half_up(investment_cents × (1 + R))`. Compute it with `decimal.Decimal`, converting `R` with `Decimal(str(R))`, and round to a whole cent with `ROUND_HALF_UP`.
- **10% decline scenario**: `loss_cents = round_half_up(investment_cents × 0.10)` with `Decimal("0.10")`, and `remaining_cents = investment_cents − loss_cents`. The two always sum to the investment.
  - The decline applies to the initial investment amount (an immediate hypothetical drop), not to the estimated final value (O10, decided).
  - Every stock falls by the same 10%, so the result does not depend on the weights.
- **Display formats**: dollars from cents as `$1,234.56`, formatted from the integer (`cents // 100` and `cents % 100`), never through a float. Percent allocations from basis points as `12.34%` (`bp // 100` and `bp % 100`).

## 5. Data specification

`scripts/fetch_data.py` writes these files once. They are committed, and the app reads nothing else (D3, NFR-2).

### 5.1 `data/prices.csv` (long format)

| Column | Type | Meaning |
|---|---|---|
| `date` | ISO date `YYYY-MM-DD` | Trading date |
| `ticker` | string, uppercase | Stock symbol |
| `adj_close` | float, USD, > 0 | Adjusted closing price |

Rules: no duplicate `(date, ticker)` pairs; rows sorted by `ticker`, then `date`; every ticker has a row for every date in the period. The last rule follows from the cleaning rules in section 5.4. If the group changes those rules, update this rule and `validate_dataset` to match.

### 5.2 `data/metadata.csv`

| Column | Type | Meaning |
|---|---|---|
| `ticker` | string, uppercase | Stock symbol (same set as `prices.csv`) |
| `company_name` | string | Company name from the data source (yfinance long name, falling back to the short name) |
| `sector` | string, non-empty | Sector label from the data source (FR-6), never relabeled |
| `sector_source` | string | The yfinance field the label came from |

Rules: one row per ticker; at most 20 tickers; at least 3 distinct sectors.

### 5.3 `data/DATA_SOURCE.md` (written at fetch time)

- Data source and library version.
- Fetch date.
- The exact period. Rule (O6, decided): the end date is the most recent completed trading day before the fetch, and the start date is the same calendar date one year earlier. Explicit dates are passed to yfinance, whose `end` is exclusive. Record the requested dates and the exact first and last trading dates returned.
- Ticker list with company names and sectors (section 5.7), and any sector label that differs from the one expected there.
- Which price column was used, and why (see the note below).
- Source of the sector labels.
- Data-cleaning steps, and every exclusion with its reason.
- How to re-run the fetch.

### 5.4 Cleaning rules

Approved by the group:

1. Align all tickers to the common trading dates in the period.
2. Exclude any ticker missing the first or last date of the period.
3. No forward-filling across more than one missing day. A longer gap is recorded and brought to the group.
4. Record every exclusion in `data/DATA_SOURCE.md`.

### 5.5 Note for the implementation run

Recent yfinance versions may return adjusted prices in the `Close` column by default (auto-adjust) instead of a separate `Adj Close` column. Check this against the installed version (`requirements.txt`) and document in `data/DATA_SOURCE.md` which column is used and why.

### 5.6 Load-time checks

On load, `data_loader.validate_dataset` checks the rules above. If a check fails, the app shows a clear error message instead of crashing.

### 5.7 Stock universe (O5, decided)

20 stocks in 5 sectors.

| Expected yfinance sector | Tickers |
|---|---|
| Technology | AAPL (Apple), MSFT (Microsoft), NVDA (NVIDIA), AMD (Advanced Micro Devices) |
| Consumer Cyclical | AMZN (Amazon), TSLA (Tesla), HD (Home Depot), MCD (McDonald's) |
| Healthcare | JNJ (Johnson & Johnson), LLY (Eli Lilly), UNH (UnitedHealth Group), MRK (Merck) |
| Consumer Defensive | PG (Procter & Gamble), KO (Coca-Cola), WMT (Walmart), COST (Costco) |
| Utilities | NEE (NextEra Energy), DUK (Duke Energy), SO (Southern Company), AEP (American Electric Power) |

The sector label in the snapshot is the one yfinance returns. If it differs from this table, keep the yfinance label and flag the difference in `data/DATA_SOURCE.md`. If cleaning excludes a ticker, the snapshot must still have at least 3 sectors with enough stocks for every profile to meet section 6.3. If it does not, stop and report.

## 6. Risk profiles and strategy

**Approved by the group as written (O3, decided).**

### 6.1 Inputs per stock

Historical return `r` and annualized volatility `σ` over the snapshot period (section 4).

### 6.2 Score and profiles

`score = r − λ × σ`

| Profile | λ | What the profile means | Weighting rule |
|---|---|---|---|
| Conservative | 1.5 | Penalizes volatility heavily and prefers steadier stocks. | Inverse volatility: `w_i = (1/σ_i) / Σ_j (1/σ_j)` |
| Balanced | 0.5 | Trades return against volatility. | Equal: 25% each |
| Growth | 0.0 | Ranks on return alone and accepts higher volatility. | By score rank: 40% / 30% / 20% / 10% |

The λ values and the weighting rules are final. Do not tune them after seeing the data. If a profile's result looks wrong, or the profiles become indistinguishable on the real data, record the observation for a human instead.

### 6.3 Selection (all profiles)

1. Sort the universe by score, descending. Break ties by ticker, alphabetical.
2. Walk the sorted list and pick greedily, with at most 2 stocks per sector.
3. When picking the 4th stock, if the 3 picks so far cover only 2 sectors, the 4th must come from a new sector. Skip candidates that don't.
4. Stop at 4 picks. If no valid 4-stock set exists, raise `ValueError` with a clear message. With at least 4 stocks across at least 3 sectors, the walk always finds a set.

The picks keep their selection order (score rank). Growth weights follow that order: the 1st pick gets 40%, the 4th gets 10%.

Conservative weights need `σ_i > 0` for every pick. If a pick has `σ_i = 0`, raise `ValueError`. This should not happen with a year of real prices.

### 6.4 Explanation

A deterministic template (NFR-1, NFR-5). No AI generation. It contains:

- One line per pick, in rank order: ticker, company name, sector, historical return, annualized volatility, score, weight.
- One paragraph on how the profile's λ and weighting rule shaped the result, including the sector rules from 6.3.

The same inputs always produce the identical string.

## 7. Allocation and rounding

Rules (D5, D6):

- Money is integer cents. `$1,000.00` is `100000`.
- Weights are normalized to sum to 1 before any money math: `w_i = raw_i / Σ raw`. `normalize_weights` rejects empty input, negative or non-finite weights, and an all-zero total with `ValueError`.
- A single cent value derived from a multiplication (estimated final value, scenario loss) uses `Decimal` with `ROUND_HALF_UP` (section 4).
- Allocations use the largest-remainder method instead of rounding each holding:
  1. Exact share: `share_i = total × w_i / Σ_j w_j`, computed with exact rational arithmetic (`fractions.Fraction`). Convert each float weight exactly with `Fraction(w_i)`. Dividing by the sum again removes float drift, so the shares add up to the total exactly. (The skeleton said `Decimal` with 50 digits. Rounding there could push a whole-cent share just below its value and break step 3, for example 3 cents split three ways. The final amounts are the same.)
  2. Floor: `base_i = floor(share_i)`. Remainder: `rem_i = share_i − base_i`. Both are exact.
  3. Leftover: `L = total − Σ base_i`, an integer with `0 ≤ L < n`. The implementation asserts this.
  4. Give one extra cent each to the `L` holdings with the largest `rem_i`. Break ties by ticker, alphabetical.
  5. The amounts sum to `total` exactly.
- Percentages use the same method on basis points, with `total = 10000` (10,000 bp = 100.00%). The percentage column always shows exactly 100.00%.
- Amounts and basis points are computed separately from the same weights. Each amount is within 1 cent of its exact share, and each percentage is within 0.01 percentage point of its exact weight.

### Worked example

$1,000.00 (100,000 cents) at weights 1/3, 1/3, 1/6, 1/6 on hypothetical tickers A, B, C, D:

| Ticker | Weight | Exact share (cents) | Floor | Remainder | Extra cent | Final cents |
|---|---|---|---|---|---|---|
| A | 1/3 | 33,333.333… | 33,333 | 0.333… | no | 33,333 |
| B | 1/3 | 33,333.333… | 33,333 | 0.333… | no | 33,333 |
| C | 1/6 | 16,666.666… | 16,666 | 0.666… | yes | 16,667 |
| D | 1/6 | 16,666.666… | 16,666 | 0.666… | yes | 16,667 |
| **Sum** | 1 | 100,000 | 99,998 | | 2 | **100,000** |

- Floor step: the floors sum to 99,998 cents.
- Leftover: 100,000 − 99,998 = 2 cents.
- C and D have the largest remainders (0.666…), so each gets one extra cent. If only 1 cent were left over, C would get it, because C comes before D alphabetically.
- Final: $333.33 + $333.33 + $166.67 + $166.67 = $1,000.00.
- Percentages, same method on 10,000 bp: 3,333 + 3,333 + 1,667 + 1,667 = 10,000 bp, shown as 33.33%, 33.33%, 16.67%, 16.67% = 100.00%.

## 8. Equal-weight baseline

- Defined generally as an equal distribution of weight across N stocks: each gets `1/N` (D8). `allocation.equal_weights(tickers)` takes any non-empty list of distinct tickers.
- Baseline return: `R_eq = Σ (1/N) × r_i`. Baseline estimated final value: the section 4 formula with `R_eq`.
- The app shows the suggestion's return and estimated final value next to the baseline's return and estimated final value (FR-13).
- Default shown in the app (O4, decided): the same 4 suggested stocks at 25% each (N = 4).

## 9. Input validation

### 9.1 Amount (D7, O7)

- Strip leading and trailing whitespace first.
- Accepted pattern after stripping: `^[0-9]+(\.[0-9]{1,2})?$` (ASCII digits only; at least one digit before the decimal point; one or two digits after it if a point is present).
- Convert exactly with `Decimal` to integer cents, then check the bounds.
- Bounds (O7, decided), inclusive: minimum $1.00 (100 cents), maximum $1,000,000,000.00 (100,000,000,000 cents).

Checks run in this order. The first failing check decides the message. Messages are exact text, kept as constants in `portfolio/validation.py`.

| Step | Condition (after stripping) | Message |
|---|---|---|
| 1 | Empty | `Please enter an investment amount.` |
| 2 | A minus sign followed by a number, matching `^-[0-9]+(\.[0-9]+)?$` | `The investment amount must be greater than zero.` |
| 3 | Digits, a point, and 3 or more digits, matching `^[0-9]+\.[0-9]{3,}$` | `Use at most 2 decimal places.` |
| 4 | Anything else that does not match the accepted pattern | `Enter a plain number such as 1000 or 1000.50, without $, commas, spaces, or signs.` |
| 5 | Value is zero | `The investment amount must be greater than zero.` |
| 6 | Below the minimum (O7) | `The minimum investment is $1.00.` |
| 7 | Above the maximum (O7) | `The maximum investment is $1,000,000,000.00.` |

The messages in steps 6 and 7 follow the bounds.

### 9.2 Examples

| Input (Python string) | Expected result | Message |
|---|---|---|
| `"1000"` | Accepted: 100000 cents | |
| `"1000.5"` | Accepted: 100050 cents | |
| `"1000.50"` | Accepted: 100050 cents | |
| `"0.01"` | Rejected, step 6 (below the $1.00 minimum, O7) | `The minimum investment is $1.00.` |
| `""` | Rejected, step 1 | `Please enter an investment amount.` |
| `"   "` | Rejected, step 1 | `Please enter an investment amount.` |
| `"-5"` | Rejected, step 2 | `The investment amount must be greater than zero.` |
| `"0"` | Rejected, step 5 | `The investment amount must be greater than zero.` |
| `"0.00"` | Rejected, step 5 | `The investment amount must be greater than zero.` |
| `"abc"` | Rejected, step 4 | `Enter a plain number such as 1000 or 1000.50, without $, commas, spaces, or signs.` |
| `"$1000"` | Rejected, step 4 | same as `"abc"` |
| `"1,000"` | Rejected, step 4 | same as `"abc"` |
| `"1 000"` | Rejected, step 4 | same as `"abc"` |
| `"+5"` | Rejected, step 4 | same as `"abc"` |
| `"1e3"` | Rejected, step 4 | same as `"abc"` |
| `"10.555"` | Rejected, step 3 | `Use at most 2 decimal places.` |
| `" 250 "` | Accepted: 25000 cents | |
| `"1000."` | Rejected, step 4 (see the note below) | same as `"abc"` |
| `".50"` | Rejected, step 4 (see the note below) | same as `"abc"` |
| `"1000000000.00"` | Accepted: 100000000000 cents (the maximum) | |
| `"1000000000.01"` | Rejected, step 7 (above the maximum, O7) | `The maximum investment is $1,000,000,000.00.` |

Note on `"1000."` and `".50"`: the pattern rejects both, because it needs a digit before the point and at least one digit after it. D7 does not settle these two cases. The skeleton run proposed this reading, and it became final when the group accepted every proposed default.

### 9.3 Risk profile

`parse_risk_profile(raw)` strips whitespace and matches `Conservative`, `Balanced` or `Growth`, ignoring case. Anything else raises `InvalidInputError` with the message `Choose a risk profile: Conservative, Balanced, or Growth.` The UI offers a fixed list, so this is a safety net.

### 9.4 UI behavior

The UI catches `InvalidInputError`, shows `str(error)`, and shows no suggestion. No traceback reaches the user (AC-6).

## 10. Architecture

### 10.1 Diagram

```mermaid
flowchart TD
    FETCH["scripts/fetch_data.py<br/>(run once, uses the network)"] --> CSV[("data/prices.csv<br/>data/metadata.csv")]
    USER(["User"]) -->|"amount text, risk profile"| UI["app.py<br/>Streamlit UI"]
    UI -->|"raw input"| VAL["portfolio/validation.py"]
    VAL -->|"cents, RiskProfile"| UI
    CSV --> LOAD["portfolio/data_loader.py"]
    LOAD -->|"DataFrames"| ANA["portfolio/analytics.py"]
    ANA -->|"list of StockStats"| STRAT["portfolio/strategies.py"]
    STRAT -->|"weights"| ALLOC["portfolio/allocation.py"]
    ALLOC -->|"cents, basis points"| STRAT
    ALLOC -->|"equal weights (baseline)"| ANA
    STRAT -->|"PortfolioSuggestion"| UI
    ANA -->|"baseline return and final value, 10% scenario"| UI
    UI -->|"tables and explanation"| USER
```

`portfolio/models.py` defines the shared types that every module uses. It is not drawn, to keep the diagram readable. Arrows show data flow. `app.py` makes the calls (section 10.4); for example, it passes the equal weights from `allocation` to `analytics`.

### 10.2 Chosen architecture

A layered, single-process Streamlit app with pure-function core modules:

- **UI layer** (`app.py`): input widgets, tables, text. No business logic beyond formatting.
- **Core layer** (`portfolio/`): validation, data loading, analytics, allocation and strategies, as pure functions over plain types. No Streamlit and no network.
- **Data layer** (`data/`): a committed CSV snapshot.

Why: it is simple, the core can be tested without the UI, and it fits a one-semester scope. There is no server, database or account system, because the assignment needs none (A§2).

### 10.3 Modules and interfaces

The assignment asks for four to six application modules (A§6). This design has six: the five core modules below plus `app.py`. `models.py` holds shared types only.

| Module | Responsibility | Interface (units in brackets) | Serves |
|---|---|---|---|
| `portfolio/models.py` | Shared types | `RiskProfile` enum (`CONSERVATIVE`, `BALANCED`, `GROWTH`); frozen dataclasses `StockStats(ticker, company_name, sector, historical_return, annualized_volatility)`, `Holding(ticker, weight, percent_bp, amount_cents)`, `PortfolioSuggestion(profile, holdings, portfolio_return, est_final_value_cents, explanation)`, `ScenarioResult(loss_cents, remaining_cents)`; exception `InvalidInputError` | all |
| `portfolio/validation.py` | Input parsing and validation | `parse_amount(raw: str) -> int` [cents; raises `InvalidInputError` with a user-facing message]; `parse_risk_profile(raw: str) -> RiskProfile` | FR-1, FR-2, FR-3, AC-6 |
| `portfolio/data_loader.py` | Load and check the snapshot | `load_prices(path) -> DataFrame` [`date`, `ticker`, `adj_close` in USD]; `load_metadata(path) -> DataFrame`; `validate_dataset(prices, metadata) -> None` [raises `ValueError` listing the problems] | FR-4, FR-6, NFR-2 |
| `portfolio/analytics.py` | Stock and portfolio calculations | `historical_return(prices: Series) -> float` [decimal fraction]; `annualized_volatility(prices: Series) -> float` [decimal fraction]; `analyze_universe(prices, metadata) -> list[StockStats]` [sorted by ticker]; `portfolio_return(weights: dict[str, float], returns: dict[str, float]) -> float`; `estimated_final_value_cents(investment_cents: int, portfolio_return: float) -> int`; `uniform_decline_scenario(investment_cents: int, decline: Decimal = Decimal("0.10")) -> ScenarioResult` | FR-5, FR-6, FR-11, FR-13, FR-14, FR-16 |
| `portfolio/allocation.py` | Weights to cents and basis points | `normalize_weights(weights) -> dict[str, float]` [sums to 1]; `allocate_cents(total_cents: int, weights) -> dict[str, int]` [largest remainder, sums to `total_cents`]; `weights_to_basis_points(weights) -> dict[str, int]` [largest remainder, sums to 10,000]; `equal_weights(tickers: list[str]) -> dict[str, float]` | FR-10, FR-13, NFR-3 |
| `portfolio/strategies.py` | Strategy pattern for the risk profiles | Abstract base `RiskStrategy` with `profile`, `risk_aversion` (λ), `score(stock) -> float`, `select(universe) -> list[StockStats]`, `weights(selected) -> dict[str, float]`, `explain(selected, weights) -> str`; concrete `ConservativeStrategy`, `BalancedStrategy`, `GrowthStrategy`; factory `get_strategy(profile) -> RiskStrategy`; orchestrator `suggest_portfolio(universe, profile, investment_cents) -> PortfolioSuggestion` | FR-8, FR-9, FR-10, FR-11, FR-12 |
| `app.py` | Streamlit UI | Page layout, input widgets, tables, messages, disclaimer. Calls the modules above. | FR-1 to FR-16 (display) |

Dependency rules:

- `models` imports nothing from the project.
- `validation` and `allocation` import only `models` and the standard library.
- `data_loader` and `analytics` import `models` and pandas.
- `strategies` imports `models`, `analytics` and `allocation`.
- Only `app.py` imports Streamlit. No module imports `app`.
- Only `scripts/fetch_data.py` imports yfinance.

### 10.4 How the modules interact

One request, step by step:

1. On start, `app.py` loads the snapshot with `data_loader` (`load_prices`, `load_metadata`, `validate_dataset`) and builds the universe with `analytics.analyze_universe`.
2. The app shows the stock analysis table (FR-7, FR-16).
3. The user enters an amount and a profile. The app calls `validation.parse_amount` and `validation.parse_risk_profile`. On `InvalidInputError` it shows the message and stops there (FR-3).
4. The app calls `strategies.suggest_portfolio(universe, profile, investment_cents)`. That function calls `get_strategy`, then the strategy's `select` and `weights`, then `allocation.allocate_cents` and `allocation.weights_to_basis_points`, then `analytics.portfolio_return` and `analytics.estimated_final_value_cents`, then the strategy's `explain`. It returns a `PortfolioSuggestion`.
5. The app builds the baseline: `allocation.equal_weights`, then `analytics.portfolio_return` and `analytics.estimated_final_value_cents` (FR-13).
6. The app builds the scenario with `analytics.uniform_decline_scenario` (FR-14).
7. The app renders the holdings table, the explanation, the comparison, the scenario, the limitations and the disclaimer.

### 10.5 Design pattern: Strategy

- **Where**: the three risk profiles. `RiskStrategy` is the interface. `ConservativeStrategy`, `BalancedStrategy` and `GrowthStrategy` are the concrete strategies. `get_strategy` maps a `RiskProfile` to its strategy, and `suggest_portfolio` is the context that uses it.
- **Benefits**: each profile is isolated and can be tested on its own. Adding or changing a profile needs no UI changes, because the UI lists `RiskProfile` members and calls `get_strategy`. Shared steps (scoring and selection) live once in the base class.
- **Trade-offs**: more classes than a simple if/else. The shared interface constrains a future profile that might need different inputs (for example, data beyond return and volatility).
- **Alternative considered**: one function with an if/else per profile. Rejected because the profile rules would mix in one place and be harder to test separately.

## 11. Acceptance criteria

| ID | Criterion | Covers | Test file |
|---|---|---|---|
| AC-1 | A valid amount and any of the three profiles gives exactly 4 stocks, with 4 distinct tickers. | FR-8 | `tests/test_strategies.py` |
| AC-2 | The suggestion spans at least 3 sectors (sector labels from `metadata.csv`). | FR-9 | `tests/test_strategies.py` |
| AC-3 | Dollar allocations sum exactly to the input in cents, and percentages to exactly 10,000 bp, for every profile and for a large set of random amounts (at least 10,000 amounts from a fixed-seed generator, plus the minimum and maximum). | FR-10, NFR-3 | `tests/test_allocation.py` |
| AC-4 | Each stock's historical return matches an independent hand calculation from the CSV (first and last `adj_close`), within 1e-12. | FR-5 | `tests/test_analytics.py` |
| AC-5 | The portfolio return equals the weighted sum of the stock returns, computed independently, within 1e-12. | FR-11 | `tests/test_analytics.py` |
| AC-6 | Every invalid input in the section 9.2 table is rejected with its listed message, and the app does not crash (manual check M-3). | FR-3 | `tests/test_validation.py` |
| AC-7 | The equal-weight comparison gives the historical return and the estimated final value, and both match an independent calculation. | FR-13 | `tests/test_scenarios.py` |
| AC-8 | The 10% scenario gives the loss and the remaining value. The loss is `round_half_up(10%)` of the investment, and loss plus remaining equals the investment. | FR-14 | `tests/test_scenarios.py` |

## 12. Test plan

| Category | What | Where |
|---|---|---|
| Smoke | Every module imports; `RiskProfile` has exactly three members. | `tests/test_smoke.py` |
| Unit | Each module on its own, and the pure functions of `scripts/fetch_data.py` (no network). | `tests/test_<module>.py`, `tests/test_fetch_data.py` |
| Headless UI | The page renders without an exception; every invalid row of section 9.2 shows its message and no suggestion; each profile shows its holdings, comparison and scenario. Uses Streamlit's `AppTest`. | `tests/test_app.py` |
| Calculation verification | Tests compare results to values worked out by hand from a small fixture CSV. The verifier also recomputes at least 3 values from the real snapshot with throwaway code that does not import `portfolio`. `scripts/verify_calculations.py` recomputes the returns, volatilities, scores, picks, allocations, final values, baseline and scenario for four amounts, and compares them with the app's functions. | `tests/test_analytics.py`, `tests/test_scenarios.py`, `tests/test_verify_calculations.py`, `docs/calc-verification.md` |
| Input validation | Every row of the section 9.2 table. | `tests/test_validation.py` |
| Property-style | Allocation sums hold for many seeded random amounts and weights. Uses `random.Random` with a fixed seed so runs repeat; no extra libraries. | `tests/test_allocation.py` |
| Manual UI check | The checklist below. | `docs/test-results.md` |

Manual UI checklist:

- M-1: `streamlit run app.py` starts with the network turned off.
- M-2: The stock analysis table shows ticker, company name, sector, historical return and volatility for every stock.
- M-3: Each invalid input from section 9.2 shows its message, with no traceback.
- M-4: Each profile shows 4 stocks from at least 3 sectors. The percentage column totals 100.00%, and the dollar column totals the input.
- M-5: The explanation names each pick and the profile's rule.
- M-6: The equal-weight comparison and the 10% scenario are visible.
- M-7: The disclaimer and the limitations are visible.

Results are recorded in `docs/test-results.md` (test runs and manual checks) and `docs/calc-verification.md` (independent recomputation).

## 13. Risks

| ID | Risk | Response |
|---|---|---|
| R-1 | The data source changes, rate-limits or goes down. | A committed snapshot; the app never fetches (NFR-2). The fetch script and `DATA_SOURCE.md` document how the snapshot was made. |
| R-2 | Rounding errors make allocations not add up. | Integer cents, `Decimal` with `ROUND_HALF_UP`, the largest-remainder method, and property tests (AC-3). |
| R-3 | The strategy is hard to explain to a beginner. | One simple score formula, deterministic explanation templates, and section 6 as the written rationale. |
| R-4 | Teammates lack context on the setup and decisions. | AGENTS.md, this SPEC, TASKS.md and README.md, written to be read cold. |
| R-5 | AI agents drift from the spec or add unrequested features. | The orchestrator's spec review of every task diff, the fresh-context verifier, and the halt rule (AGENTS.md sections 6 and 7). |
| R-6 | A calculation bug passes tests written by the same agent that wrote the code. | The verifier recomputes values independently, without importing project code (`docs/agents/verifier.md`). |
| R-7 | yfinance price-column behavior (auto-adjust) is misread, so prices are not adjusted closes. | Check the installed version and document the column used (section 5.5). |
| R-8 | Open group decisions delay the work. | Tasks that don't depend on them (validation, allocation) start first; TASKS.md lists the decisions needed. |

## 14. Ethics and limitations

- Educational only. Not financial advice. No trades. No guaranteed returns. The app says so on screen (FR-15).
- One year of history is a weak predictor of future returns.
- Volatility is not the whole of risk. It misses, for example, drawdowns, liquidity and company-specific events.
- The 10% scenario is uniform, so it is trivial: every portfolio loses exactly 10%, whatever its weights.
- The chosen universe has survivorship and selection bias: today's listed companies, picked by the group.
- No personal data is collected, and there is no login.

## 15. Open items

Only O1 and O8 are still open. The group decided the rest; the decisions are recorded here and in the sections they affect.

| ID | Item | Status |
|---|---|---|
| O1 | Deadlines (repo, presentation, Loom video). | `TBD (group decision)` |
| O2 | Report and slides: who produces them and in what format. | Decided: the team (humans) writes the report and adds it to `docs/report/` as a PDF. AI agents do not draft or write it, and no AI-drafted report text goes in this repo. Teammates own the slides, the presentation and the Loom video. Agents do not make slides. (Corrected on 2026-11-30: this item wrongly said that agents draft the report.) |
| O3 | Portfolio strategy final approval. | Decided: section 6 approved as written. |
| O4 | Default N for the equal-weight baseline shown in the app. | Decided: the same 4 suggested stocks at 25% each (N = 4). The function still accepts any list of tickers (section 8). |
| O5 | Stock universe: the specific tickers (up to 20, at least 3 sectors). | Decided: AAPL, MSFT, NVDA, AMD, AMZN, TSLA, HD, MCD, JNJ, LLY, UNH, MRK, PG, KO, WMT, COST, NEE, DUK, SO, AEP (section 5.7). |
| O6 | Exact historical period dates (about one year; fixed at fetch time). | Decided: one year ending at the most recent completed trading day before the fetch (section 5.3). The exact dates are in `data/DATA_SOURCE.md`. |
| O7 | Minimum and maximum accepted investment amount. | Decided: minimum $1.00, maximum $1,000,000,000.00, inclusive (section 9.1). |
| O8 | Team member names (README placeholder). | `TBD (group decision)` |
| O9 | When screenshots are taken (human task). | Decided: after the UI is finished, by whoever records the Loom video. Not an agent task. |
| O10 | What the 10% decline scenario applies to. | Decided: the initial investment amount (an immediate hypothetical drop), not the estimated final value (section 4). |

## Appendix: Decision log (settled)

| ID | Topic | Decision |
|---|---|---|
| D1 | Agent instructions | `AGENTS.md` only. No `CLAUDE.md`/`CLAUDE.local.md`. Role instructions live in tool-neutral files under `docs/agents/`; `.claude/agents/` holds thin wrappers that point to them. |
| D2 | Stack | Python, Streamlit, pandas, yfinance, pytest. Dependencies in `requirements.txt` with pinned versions. No uv, no Poetry. |
| D3 | Data | One-time `scripts/fetch_data.py` produces a committed CSV snapshot with fixed start and end dates. The app reads only the snapshot and never fetches at runtime. Sector labels come from the data source (yfinance) and are recorded in the snapshot with their source documented. |
| D4 | Risk measure | Annualized volatility is added as a documented extra beyond the required calculations. |
| D5 | Money math | All money is integer cents. No floats for money. Use `decimal.Decimal` with `ROUND_HALF_UP` whenever a cent value is derived from a multiplication. |
| D6 | Allocation rounding | Largest-remainder method: floor each holding's exact cent share, then give the leftover cents one each to the holdings with the largest fractional remainders (ties broken by ticker, alphabetical). Dollar allocations always sum exactly to the investment. Percentages use the same method on basis points (10,000 = 100.00%), so they always display as exactly 100.00%. Weights are normalized to sum to 1 before any money math. |
| D7 | Input format | The amount accepts raw numeric values only: digits with an optional decimal point and at most 2 decimal places. Reject `$`, commas, spaces inside the number, signs, scientific notation, blank, whitespace-only, zero, negative, non-numeric, and more than 2 decimal places. Leading and trailing whitespace is stripped before validation. |
| D8 | Equal-weight baseline | An equal distribution of weight across N stocks. The comparison function takes any list of tickers. The default shown in the app is the same 4 suggested stocks at 25% each (O4, section 8). |
| D9 | Architecture | Six modules (section 10). Strategy design pattern for the three risk profiles. Module interfaces are defined here and as stubs before implementation. |
| D10 | Git workflow | The skeleton run committed directly to `main`. From the start of implementation, task branches merge into `integration` by pull request, and only a human merges `integration` into `main`; no direct commits or pushes to `main` (AGENTS.md section 8). |
| D11 | Agent QA | A fresh-context verifier, separate from the implementer. The orchestrator reviews every task diff against SPEC (this replaced the separate spec-reviewer agent). SPEC.md is the single source of truth for design. Halt after 2 failed fix attempts on the same issue (AGENTS.md section 7). |
| D12 | Commit attribution | Every commit made by an AI agent, under any account, ends with `AI-Model: <exact model name and version>` and `AI-Effort: <level>` trailers (AGENTS.md section 8). Any `Co-Authored-By:` trailer the tool adds stays as well. |
| D13 | Screenshots | Captured by a human in the group, not an agent, after the UI is finished (O9). |
