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
