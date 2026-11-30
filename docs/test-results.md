# Test results

Placeholder. This file will record:

- the results of each full `python -m pytest` run used as evidence (date, commit, passed, failed and skipped counts),
- the result of each acceptance criterion, AC-1 to AC-8 (SPEC section 11),
- the manual UI checklist, M-1 to M-7 (SPEC section 12),
- the verifier's summaries (`docs/agents/verifier.md`).

Filled in during Phases 3 to 6, and completed in Phase 7 (task T7.1 in `docs/TASKS.md`).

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
