# Test results

This file is the testing record for the project (SPEC sections 11 and 12, task T7.1). It holds, in order:

1. the full `python -m pytest` run used as evidence,
2. the mapping from each acceptance criterion (AC-1 to AC-8) and each assignment section 9 item to its tests and evidence,
3. the test categories,
4. the known limits of the testing,
5. the manual UI checklist (M-1 to M-7), completed by a human on 2026-12-01,
6. the verifier results, one entry per task, recorded by the orchestrator.

The independent recomputation of the numbers from the snapshot is in [calc-verification.md](calc-verification.md).

## Full suite run

| Item | Value |
|---|---|
| Date | 2026-11-29 |
| Commit tested | `bf95d7b` (the last code commit; the documentation commit that records this run comes after it and changes no code) |
| Python | 3.14.4 |
| Operating system | Windows 11 (run from Git Bash) |
| Command | `python -m pytest -v` (from the repo root, in the project's `.venv`) |
| Exit code | 0 |
| Result | 391 passed, 0 failed, 0 skipped |
| Duration | 23.22 s |

Tests per file:

| Test file | Tests | What it covers |
|---|---|---|
| `tests/test_smoke.py` | 9 | Every module imports; `RiskProfile` has exactly three members (FR-2). |
| `tests/test_validation.py` | 33 | Amount parsing and every row of the SPEC 9.2 table, boundaries, hostile strings, risk profile parsing (FR-1 to FR-3, AC-6). |
| `tests/test_allocation.py` | 26 | Largest-remainder cents and basis points, ties, weights, equal weights; seeded random amounts (at least 10,000 plus the minimum and maximum) for every profile (FR-10, AC-3). |
| `tests/test_data_loader.py` | 36 | Loading the committed snapshot, every schema rule in `validate_dataset`, clear errors for bad files (FR-4, FR-6, NFR-2). |
| `tests/test_fetch_data.py` | 26 | The pure functions of `scripts/fetch_data.py` (period rule, cleaning, long format, price checks), with no network (FR-4). |
| `tests/test_analytics.py` | 55 | Historical return, volatility, universe table, portfolio return, estimated final value, against hand values and independent recomputation (FR-5, FR-6, FR-11, FR-16, AC-4, AC-5). |
| `tests/test_scenarios.py` | 27 | Equal-weight comparison and the 10% decline scenario, including half-cent and extreme amounts (FR-13, FR-14, AC-7, AC-8). |
| `tests/test_strategies.py` | 89 | Scores, selection rules (sector cap, forced fourth sector, ties), the three weighting rules, explanation text, end-to-end suggestions on the snapshot (FR-8 to FR-12, FR-15, AC-1, AC-2). |
| `tests/test_app.py` | 60 | Headless UI with Streamlit `AppTest`: page content, each invalid input, each profile's display, odd amounts, formatting helpers, no network library, usage statistics off (FR-1 to FR-16 display, AC-6, NFR-2). |
| `tests/test_verify_calculations.py` | 30 | The verification script: no `portfolio` or pandas import in the recomputation, agreement with the app, wrong, missing, empty or different values are reported with exit code 1 and no traceback, marker handling, repeatable output, the real command run in a temporary copy of the tree, the committed `calc-verification.md` is up to date (T7.2). |
| **Total** | **391** | |

## AC-to-test mapping

Test names are in the file named in the cell. "Verifier" refers to the entries in the section "Verifier results" below.

| AC | Test functions | Verifier evidence | Result |
|---|---|---|---|
| AC-1: four distinct stocks | `test_strategies.py`: `test_ac1_exactly_four_stocks_for_every_profile`, `test_ac1_ac2_hold_on_forcing_and_three_sector_universes`, `test_snapshot_ac1_ac2_every_profile`. UI: `test_app.py::test_valid_submit_holdings_comparison_and_scenario` | T5.1 (10,502 amounts per profile) and T6.1 (display) | PASS |
| AC-2: at least three sectors | `test_strategies.py`: `test_ac2_at_least_three_sectors_for_every_profile`, `test_ac1_ac2_hold_on_forcing_and_three_sector_universes`, `test_snapshot_ac1_ac2_every_profile`, `test_selection_caps_two_per_sector`, `test_fourth_pick_forces_new_sector`. UI: `test_app.py::test_valid_submit_holdings_comparison_and_scenario` | T5.1, T6.1 | PASS |
| AC-3: cents sum to the input, basis points to 10,000 | `test_allocation.py`: `test_ac3_allocations_sum_to_input_cents_random_weights`, `test_ac3_allocations_sum_to_input_cents_equal_and_growth_weights`, `test_ac3_allocations_sum_at_both_bounds`, `test_ac3_basis_points_sum_to_10000`, `test_ac3_basis_points_sum_to_10000_equal_and_growth_weights`, `test_ac3_every_profile_random_amounts_on_snapshot`, `test_ac3_every_profile_random_amounts`, `test_ac3_each_amount_within_one_cent_of_exact_share`. UI: `test_app.py::test_odd_amounts_totals_are_exact`, `test_app.py::test_conservative_percentages_total_100` | T3.1, T3.2 (11,916 seeded cases), T5.1, T6.1; recomputation in `calc-verification.md` | PASS |
| AC-4: historical return matches a hand calculation | `test_analytics.py`: `test_ac4_historical_return_hand_values`, `test_ac4_historical_return_matches_csv_for_all_20_tickers`, `test_ac4_historical_return_verifier_literals` | T4.2 (all 20 tickers); `calc-verification.md` (all 20, within 1e-12) | PASS |
| AC-5: portfolio return is the weighted sum | `test_analytics.py`: `test_ac5_portfolio_return_is_weighted_sum`, `test_ac5_portfolio_return_matches_exact_reference_on_snapshot`, `test_ac5_portfolio_return_is_independent_of_dict_order` | T4.2, T5.1; `calc-verification.md` (three profiles, worked example) | PASS |
| AC-6: every invalid input rejected with its message, no crash | `test_validation.py`: every `test_ac6_*` function (rows of SPEC 9.2, hostile strings) and `test_ac6_every_invalid_input_has_a_message`. UI: `test_app.py::test_ac6_invalid_amount_shows_message_and_no_suggestion` (one case per invalid row), `test_app.py::test_ac6_invalid_after_valid_leaves_no_stale_results` | T3.1 (all 21 rows), T6.1 (UI) | PASS (automated tests and M-3) |
| AC-7: equal-weight comparison | `test_scenarios.py`: `test_ac7_equal_weight_hand_worked_dollar_result`, `test_ac7_equal_weight_return_and_final_value`, `test_ac7_equal_weight_nvda_ko_literal_pair`, `test_ac7_equal_weight_accepts_any_ticker_list`, `test_ac7_single_ticker_equal_weight_is_that_stocks_return`. UI: `test_app.py::test_valid_submit_holdings_comparison_and_scenario` | T4.2, T6.1; `calc-verification.md` (baseline for every profile and amount) | PASS |
| AC-8: 10% scenario | `test_scenarios.py`: `test_ac8_loss_is_ten_percent_rounded_half_up`, `test_ac8_minimum_and_maximum_amounts`, `test_ac8_loss_and_remaining_sum_to_investment`, `test_ac8_half_up_matches_integer_arithmetic`. UI: `test_app.py::test_valid_submit_holdings_comparison_and_scenario`, `test_app.py::test_odd_amounts_totals_are_exact` | T4.2 (15,012 amounts), T6.1; `calc-verification.md` (four amounts) | PASS |

## Assignment section 9 mapping

The 12 minimum acceptance criteria of the assignment (section 9), in the assignment's order.

| # | Criterion | Tests | Other evidence | Result |
|---|---|---|---|---|
| 1 | Run using the documented data source | `test_data_loader.py`: `test_committed_snapshot_loads_and_validates`, `test_snapshot_has_spec_tickers`, `test_snapshot_has_about_one_year_of_dates`. `test_app.py::test_initial_page_shows_data_and_no_suggestion` | `data/DATA_SOURCE.md`; verifier T2.3; M-1 | PASS |
| 2 | Accept an investment amount and a risk profile | `test_app.py::test_form_inputs_are_text_and_fixed_profile_list`. `test_validation.py`: `test_accepts_whole_number`, `test_accepts_two_decimal_places`, `test_parse_risk_profile_accepts_three_profiles` | Verifier T3.1 | PASS |
| 3 | Calculate historical return and portfolio return | AC-4 and AC-5 tests above | `calc-verification.md` | PASS |
| 4 | Display sector classifications | `test_analytics.py::test_analyze_universe_sector_from_snapshot_metadata`. `test_data_loader.py::test_snapshot_types_and_sectors`. `test_app.py::test_initial_page_shows_data_and_no_suggestion` (Sector column) | Verifier T4.2, T6.1; M-2 | PASS |
| 5 | Suggest four stocks | AC-1 tests above | Verifier T5.1, T6.1; M-4 | PASS |
| 6 | Include at least three sectors | AC-2 tests above | Verifier T5.1, T6.1; M-4 | PASS |
| 7 | Allocate 100% of the investment | AC-3 tests above. `test_app.py::test_conservative_percentages_total_100` | Verifier T3.1, T5.1; M-4 | PASS |
| 8 | Display percentage and dollar allocations | `test_app.py::test_valid_submit_holdings_comparison_and_scenario`, `test_app.py::test_odd_amounts_totals_are_exact`. `test_strategies.py::test_explanation_weights_match_basis_points_and_total_100` | Verifier T6.1; M-4 | PASS |
| 9 | Compare the suggestion with an equal-weight portfolio | AC-7 tests above | `calc-verification.md`; M-6 | PASS |
| 10 | Include the 10% decline scenario | AC-8 tests above | `calc-verification.md`; M-6 | PASS |
| 11 | Handle invalid inputs | AC-6 tests above. `test_app.py::test_broken_dataset_shows_error_not_traceback` | Verifier T3.1, T6.1; M-3 | PASS |
| 12 | Explain the selected strategy and limitations | `test_strategies.py`: `test_explanation_exact_text_conservative`, `test_explanation_differs_per_profile_and_names_lambda_and_rule`, `test_explanation_lines_in_rank_order_with_every_field`. `test_app.py::test_initial_page_has_strategy_and_limitations` | Verifier T5.1, T6.1; M-5, M-7 | PASS |

## Test categories

| Category | Test files | What it is for |
|---|---|---|
| Smoke | `tests/test_smoke.py` | Catches a broken import or a changed enum early. |
| Unit | `tests/test_validation.py`, `test_allocation.py`, `test_data_loader.py`, `test_analytics.py`, `test_strategies.py`, `test_fetch_data.py` | Each module on its own, with small inputs worked out by hand and edge cases (empty, zero, boundary, hostile). The fetch script's pure functions are tested without the network. |
| Calculation verification | `tests/test_analytics.py`, `test_scenarios.py`, `test_strategies.py` (snapshot tests), `test_verify_calculations.py`, `scripts/verify_calculations.py`, `docs/calc-verification.md` | Compares the app with values computed independently from `data/prices.csv` (`csv`, `Fraction`, `Decimal`), within 1e-12 for floats and exactly for cents. The script repeats this for every profile and several amounts and writes the evidence file. |
| Input validation | `tests/test_validation.py`, and the AC-6 cases in `tests/test_app.py` | Every row of the SPEC 9.2 table with its exact message, plus hostile strings, and the UI showing the message without a traceback. |
| Property-style | `tests/test_allocation.py` (and the random-universe oracle in `tests/test_strategies.py`) | Sums and bounds hold for at least 10,000 amounts from a fixed-seed `random.Random`, so a run can be repeated. No extra library. |
| Headless UI | `tests/test_app.py` | Renders the page with Streamlit `AppTest`: content, each profile, each invalid input, escaping of dollar signs, no network library. Does not need a browser. |
| Manual | M-1 to M-7 below | What a program cannot judge: starting with the network off, the look of the page, readable messages. |

## Known limits of the testing

- The live data fetch (`scripts/fetch_data.py` talking to Yahoo Finance) is not covered by tests. Its pure functions are tested, and the committed snapshot is checked by `tests/test_data_loader.py` and by the verifier (T2.3). A verifier had no network, so the fetch itself was run only once, by an AI agent (the T2.2 implementer), for task T2.3.
- The manual checklist M-1 to M-7 was completed once, by one person (the project owner), on 2026-12-01.
- Mutation check by the verifier: the code was broken on purpose in 15 ways (one at a time, in a copy), and `scripts/verify_calculations.py` caught 12. It cannot catch the other 3, because the fixed snapshot never exercises them: the 2-per-sector cap raised to 3, the reversed selection tie-break, and half-even instead of half-up rounding of the final value. The unit tests do catch all three. Applying each change alone in a temporary copy outside the repo and running the suite there, these tests failed (the three `test_verify_calculations.py` tests that read `docs/` also failed in the copy only because `docs/` was not copied, so they are left out):
  - Cap raised to 3 (`MAX_PER_SECTOR = 3`): 22 tests in `test_strategies.py` and `test_app.py`, among them `test_selection_caps_two_per_sector` (all 3 profiles), `test_hand_checked_picks_per_profile`, `test_fourth_pick_forces_new_sector`, `test_random_universes_match_independent_oracle`, and `test_app.py::test_initial_page_has_strategy_and_limitations`.
  - Reversed tie-break (ties broken by descending ticker): `test_strategies.py::test_score_ties_broken_by_ticker` and `test_random_universes_match_independent_oracle`.
  - Half-even rounding in `estimated_final_value_cents` (the scenario loss still uses half-up): `test_analytics.py::test_estimated_final_value_rounds_half_up` and `test_estimated_final_value_half_cent_with_negative_return_rounds_up`.
- The UI tests use Streamlit `AppTest`, which does not run a browser. Layout, colors, column widths and how the tables look are not tested. The orchestrator looked at the layout in a browser at one width only (1200 px).
- The tables in the UI show preformatted text (for example `$1,351.36` and `35.14%`). If a user sorts a column in the browser, it sorts as text, not as a number.
- The tests compare the app with calculations written inside this project. The independence rests on the recomputation code being separate (it does not import `portfolio`) and on the fresh-context verifier, not on an outside tool such as a spreadsheet.
- The tests ran on one platform (Windows 11, Python 3.14.4). `AGENTS.md` says the pinned `requirements.txt` also resolves on Python 3.12, and NFR-4 requires Windows and macOS, but neither Python 3.12 nor macOS was run for this record.
- The data is one fixed year. The tests check that the stated rules and arithmetic are followed, not that the suggestions are good advice.

## Manual UI checklist

For a human to complete. Start the app with `streamlit run app.py` from the repo root with the virtual environment active. The expected values use the committed snapshot (2025-11-28 to 2026-11-27) and the amount `1000`. Leave "Result", "Checked by" and "Date" empty until the check is done.

| ID | Steps | Expected | Result | Checked by | Date |
|---|---|---|---|---|---|
| M-1 | 1. Turn the network off (Wi-Fi off, no cable). 2. Activate the virtual environment. 3. Run `streamlit run app.py`. 4. Open the address the terminal prints. | The server starts and the page opens with the title "Stock Portfolio Suggestion Engine". The analysis table is filled in. No error appears in the terminal or on the page. | PASS | Dylan Shanaghy (project owner) | 2026-12-01 |
| M-2 | Scroll to the "Stock analysis" table. | 20 rows with the columns Ticker, Company, Sector, Historical return, Annualized volatility. AAPL: Apple Inc., Technology, 29.03%, 25.01%. KO: 36.75%, 19.06%. AMD: 95.16%, 75.53%. NVDA: -14.77%, 52.35%. The sectors shown are Technology, Consumer Cyclical, Healthcare, Consumer Defensive and Utilities. | PASS | Dylan Shanaghy (project owner) | 2026-12-01 |
| M-3 | For each input in the table "M-3 inputs" below, type it into the amount box, keep any profile, and press "Suggest a portfolio". | Each input shows its message in a red box. No suggestion is shown and no traceback appears. The app stays usable: after a valid amount (`1000`), a suggestion appears. | PASS | Dylan Shanaghy (project owner) | 2026-12-01 |
| M-4 | Enter `1000`. For each profile in turn (Conservative, Balanced, Growth), press "Suggest a portfolio" and read the holdings table. | The holdings listed under "M-4 holdings" below. For each profile: 4 different tickers from at least 3 sectors, the "Total" row shows 100.00% and $1,000.00, and the sentence under the table says the 4 stocks cover 3 sectors. | PASS | Dylan Shanaghy (project owner) | 2026-12-01 |
| M-5 | For each profile, read "Why these stocks". | One line per stock, in the order of the holdings table, with the ticker, the company, the sector, return, volatility, score and weight. A paragraph names the profile, its lambda (1.5, 0.5 or 0.0) and its weighting rule (inverse volatility, equal, or by rank 40/30/20/10), and mentions the sector rules. | PASS | Dylan Shanaghy (project owner) | 2026-12-01 |
| M-6 | For each profile, read "Compared with equal weights" and "Hypothetical: all stocks fall 10%". | Comparison, Conservative: 35.14% and $1,351.36 against 35.13% and $1,351.26. Balanced: 51.66% and $1,516.61 on both sides, with a note that the columns are the same. Growth: 60.64% and $1,606.42 against 51.66% and $1,516.61. Scenario for every profile: initial investment $1,000.00, estimated loss $100.00, remaining value $900.00. | PASS | Dylan Shanaghy (project owner) | 2026-12-01 |
| M-7 | Read the top of the page (before and after a suggestion) and the end of the page. | A yellow box at the top says: "Educational only. This app does not give financial advice, execute trades, or guarantee returns." The section "How the strategy works" lists the three profiles with lambda 1.5, 0.5, 0.0 and the sector rules. The section "Limitations" lists 6 points (past data is a weak predictor, volatility is not all of risk, the 10% scenario is uniform, survivorship bias, educational only, no personal data). | PASS | Dylan Shanaghy (project owner) | 2026-12-01 |

M-3 inputs. Type the text between the quotes, without the quotes. For the blank rows, clear the box (or type spaces) before pressing the button.

| Input | Message expected |
|---|---|
| (empty) | Please enter an investment amount. |
| three spaces | Please enter an investment amount. |
| `-5` | The investment amount must be greater than zero. |
| `0` | The investment amount must be greater than zero. |
| `0.00` | The investment amount must be greater than zero. |
| `0.01` | The minimum investment is $1.00. |
| `1000000000.01` | The maximum investment is $1,000,000,000.00. |
| `10.555` | Use at most 2 decimal places. |
| `abc` | Enter a plain number such as 1000 or 1000.50, without $, commas, spaces, or signs. |
| `$1000` | same as `abc` |
| `1,000` | same as `abc` |
| `1 000` | same as `abc` |
| `+5` | same as `abc` |
| `1e3` | same as `abc` |
| `1000.` | same as `abc` |
| `.50` | same as `abc` |

These must be accepted (a suggestion appears): `1000`, `1000.5`, `1000.50`, ` 250 ` (with spaces around), `1000000000.00`, and `1` (the minimum, $1.00).

M-4 holdings for `1000`, in the order of the table:

- Conservative: KO 30.47% $304.67; JNJ 26.92% $269.20; MRK 19.40% $193.97; AAPL 23.21% $232.16. Sectors: Consumer Defensive, Healthcare, Healthcare, Technology.
- Balanced: AMD, KO, JNJ, MRK, each 25.00% $250.00. Sectors: Technology, Consumer Defensive, Healthcare, Healthcare.
- Growth: AMD 40.00% $400.00; MRK 30.00% $300.00; KO 20.00% $200.00; JNJ 10.00% $100.00. Sectors: Technology, Healthcare, Consumer Defensive, Healthcare.

## Verifier results

One entry per task, recorded by the orchestrator from the verifier's report (`docs/agents/verifier.md`).

### T3.1, T3.2 Validation and allocation: PASS

- Date 2026-11-29, branch `task/T3.1-validation-allocation`, commit `b4d92a0`, PR #2. Verifier: Sonnet, medium effort.
- `python -m pytest`: exit 0, 66 passed, 0 failed, 20 skipped (placeholders of later tasks only).

| ID | Result | Evidence |
|---|---|---|
| FR-1, FR-3, AC-6 | PASS | All 21 rows of the SPEC 9.2 table match in result and exact message. Step order and both O7 bounds match. 59 adversarial inputs, 0 mismatches. |
| FR-2 | PASS | The three profiles, ignoring case and outer whitespace. Invalid values give the SPEC 9.3 message. |
| FR-10, NFR-3, AC-3 (allocation part) | PASS | An independent largest-remainder implementation matched on 11,916 seeded cases plus a grid with the minimum and maximum, for cents and basis points. All sums exact, `0 <= L < n` held. |

- Recomputed: $1,000.00 at 1/3, 1/3, 1/6, 1/6 gives 33333, 33333, 16667, 16667 cents and 3333, 3333, 1667, 1667 bp. The app's values are the same.
- Not checked here: manual check M-3 (UI), and AC-3 for every profile (T5.1).

### T2.2 to T2.4, T4.1 Data snapshot and loader: PASS (after one fix round)

- Date 2026-11-29, branch `task/T2.2-data-snapshot`, commit `d96e35a`, PR #3. Verifier: Sonnet, medium effort.
- `python -m pytest`: exit 0, 128 passed, 0 failed, 20 skipped (placeholders of later tasks only).

| Item | Result | Evidence |
|---|---|---|
| T2.2 | PASS | Period rule and cleaning rules checked on the verifier's own synthetic frames. |
| T2.3, FR-4 | PASS | Checked without importing `portfolio`: 20 tickers x 251 dates, sorted, no duplicates, finite positive prices. The only missing weekdays are NYSE holidays. |
| T2.4, FR-6 | PASS | Every SPEC 5.3 item is in `data/DATA_SOURCE.md`, its numbers agree with the CSVs, and the text equals the script's output. |
| T4.1 | PASS | Every schema rule broken on purpose and rejected with a clear message. All 5,020 loaded prices equal a direct CSV read. |
| NFR-2 | PASS | No network imports in `portfolio/`. |

- First round: FAIL on one finding. A CSV whose first data row has more fields than the header raised `TypeError`. Fixed in `d96e35a` (attempt 1) and re-checked: PASS.
- Not checked: live yfinance behavior, because the verifier had no network.

### T4.2 Analytics: PASS

- Date 2026-11-29, branch `task/T4.2-analytics`, commit `ad9bcdd`, PR #4. Verifier: Sonnet, medium effort.
- `python -m pytest`: exit 0, 210 passed, 0 failed, 11 skipped (T5.1 placeholders only).

| ID | Result | Evidence |
|---|---|---|
| FR-5, AC-4 | PASS | All 20 historical returns identical to an independent recomputation from `data/prices.csv`. |
| FR-16 | PASS | All 20 volatilities agree; maximum difference 5.6e-17. |
| FR-11, AC-5 | PASS | Four weighted portfolios, difference 0. |
| FR-13, AC-7 (calculation part) | PASS | 16 equal-weight results agree with exact `Fraction` and `Decimal` arithmetic. Half-cent and maximum-amount cases correct. |
| FR-14, AC-8 | PASS | 15,012 amounts agree with integer arithmetic, 0 mismatches. Loss plus remaining always equals the investment. |
| FR-6 | PASS | Names and sectors equal `metadata.csv`. The result is sorted by ticker and does not depend on row order. |
| NFR-1, NFR-3, SPEC 10.3 | PASS | Independent of dict order, integer cents, signatures and imports match. |

- Not checked here: the on-screen part of AC-7 and AC-8 (T6.1).

### T5.1 Strategies: PASS

- Date 2026-11-29, branch `task/T5.1-strategies`, commit `43725bd`, PR #5. Verifier: Sonnet, medium effort.
- `python -m pytest`: 301 passed, 0 failed, 0 skipped. The verifier read the result from the summary line; the exit code 0 was confirmed on `integration` after the merge.

| ID | Result | Evidence |
|---|---|---|
| AC-1, AC-2, AC-3 (every profile) | PASS | 10,502 amounts per profile, 0 violations. Sector labels from `metadata.csv`. |
| FR-8, FR-9 | PASS | 9,000 random universes against an independent implementation, 0 differences; the cap and the forced 4th pick were exercised in 1,387 of them. |
| FR-10, FR-11 | PASS | 12 profile and amount combinations identical to an independent recomputation. |
| FR-12, SPEC 6.4 | PASS | All 12 pick lines equal independently built strings. Weights shown sum to 100.00%. |
| NFR-1, NFR-3, NFR-5, O3, SPEC 10.3 | PASS | Identical over shuffled input, no float money, no network or AI, parameters as in SPEC 6.2. |

### T6.1 Streamlit UI: PASS (after one fix round)

- Date 2026-11-29, branch `task/T6.1-ui`, full check at commit `e6cb01a`, re-check at `72efb9e`, PR #6. Verifier: Sonnet, medium effort.
- `python -m pytest`: exit 0, 361 passed, 0 failed, 0 skipped.

| ID | Result | Evidence |
|---|---|---|
| AC-6, FR-3 | PASS | Every invalid SPEC 9.2 row plus hostile inputs: exact message, no crash, no stale results. |
| AC-1 to AC-3, FR-8 to FR-11 (display) | PASS | 3 profiles x 4 amounts ($1.00, $1,000.00, $12,345.67, $1,000,000,000.00) identical to an independent recomputation. |
| AC-7, AC-8 (display) | PASS | Baseline and scenario identical to an independent calculation. |
| FR-4, FR-5, FR-6, FR-7, FR-16 | PASS | All 20 rows of the analysis table recomputed. |
| FR-12, FR-15 | PASS | Explanation, strategy, limitations and disclaimer shown before and after a submit. |
| NFR-2 | PASS | First check: Streamlit looks up its external IP at a headless start. Fixed in `72efb9e` (attempt 1, server bound to localhost) and re-checked. |
| NFR-3, NFR-5, SPEC 10.3 | PASS | Integer-cent formatting, no AI, only `app.py` imports Streamlit. |

Assignment section 9, minimum acceptance criteria: all 12 met.

- Not checked here: a start with the network physically off (M-1), and the rest of the manual checklist (a human completes it). The orchestrator looked at the layout in a browser at 1200 px wide.
- Later change, 2026-11-30, commit `f21a76d`, PR #10: one sentence of teaching text in `app.py` was reworded. **No verifier ran on it**, because the project owner asked the orchestrator to make it directly. Orchestrator checks: `python -m pytest` 391 passed, exit 0; the page renders in `AppTest` and shows the new sentence.

### T7.1, T7.2 Verification artifacts: PASS

- Date 2026-11-29, branch `task/T7.1-verification`, full check at commit `c62a9f1`, re-check at `2c67796`, PR #7. Verifier: Sonnet, medium effort.
- `python -m pytest`: exit 0, 391 passed, 0 failed, 0 skipped. The verifier ran it on Python 3.12.10; the run recorded above used 3.14.4.

| Item | Result | Evidence |
|---|---|---|
| T7.2 recomputation | PASS | No `portfolio`, pandas or network. 213 checks, 0 mismatches. A re-run leaves `git status` clean. |
| T7.2 error detection | PASS | 12 of 15 deliberate changes to `portfolio/` caught, see below. |
| T7.1 | PASS | Counts match collection, every named test exists, and every expected value in the manual checklist (M-2 to M-7) agrees with the app. |

Deliberate changes, one at a time in a copy (mismatches reported by the script):

| Change | Mismatches |
|---|---|
| Conservative lambda 1.5 to 1.0 | 61 |
| Balanced lambda 0.5 to 0.6 | 20 |
| Population instead of sample standard deviation | 60 |
| 250 instead of 252 trading days | 60 |
| Final value rounded down | 14 |
| Decline 9% instead of 10% | 8 |
| Scenario applied to another base | 8 |
| Scenario loss rounded down | 2 |
| Allocation tie-break reversed | 2 |
| Growth weights changed | 16 |
| Sector cap 2 to 1 | 88 |
| Forced-sector rule removed | 41 |
| Sector cap 2 to 3 | 0 (not caught) |
| Selection tie-break reversed | 0 (not caught) |
| Final value rounded half-even | 0 (not caught) |

- The last three can't show up in the fixed snapshot. Unit tests catch all three (see "Known limits of the testing").
- The verifier's prose gave other totals (11, and later 13 of 16) than its own table (12 of 15). The orchestrator re-ran the 15 changes above: 12 of 15, with the same mismatch counts.
- Not checked: the manual checklist itself.

### T8.3, T8.6 README and AI-use log: PASS

- Date 2026-11-30, branch `task/T8.3-docs`, commit `925b81c`, PR #8. Verifier: Sonnet, medium effort.
- `python -m pytest`: exit 0, 391 passed, 0 failed, 0 skipped (Python 3.14.4). In a fresh copy on Python 3.12.10: 391 passed.

| Item | Result | Evidence |
|---|---|---|
| README against assignment section 7 | PASS | Every item is present or an honest placeholder (team names, report, slides, Loom link, screenshots). |
| README facts | PASS | Checked against `app.py`, the CSVs, `data/DATA_SOURCE.md`, the installed packages and the Streamlit source. |
| Setup | PASS | Git Bash steps followed in a fresh copy: install, tests, calculation check, server health check. |
| Links | PASS | All relative links in 7 documents resolve. |
| Report ownership | PASS | No file assigns the report to agents. No `report.md` exists. |
| AI-use log | PASS | PR numbers, models, efforts and numbers agree with the git history and the records. |

- Not checked: the PowerShell and macOS/Linux setup steps (read only), a real first-start email prompt, and log statements that git can't show.
