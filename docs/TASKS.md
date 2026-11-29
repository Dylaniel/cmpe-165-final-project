# TASKS

The work order for the project. IDs (FR-, NFR-, AC-, O-) refer to [SPEC.md](SPEC.md).

How to use this file:

- Work tasks in order within a phase. Check a task's "Depends on" before starting it.
- From Phase 1 on, each task gets its own branch `task/<task-id>-<short-slug>` and pull request (AGENTS.md section 8).
- A task is done when its "Done when" condition holds, the verifier has passed it, and its PR is merged. Then change `[ ]` to `[x]`.
- If a task hits the halt rule (AGENTS.md section 7), record it under [Blocked](#blocked).

**Gate:** nothing in Phases 3 to 8 starts until O3 and O5 are resolved, except tasks that don't depend on them. Phase 3 (validation and allocation) does not depend on them and can start now.

## Phase 0: Skeleton (done)

- [x] **T0.1** Repo structure, `.gitignore`, `.gitattributes`, pinned `requirements.txt`, `.venv` setup documented.
  - Satisfies: NFR-4 (setup only).
  - Done when: `python -m pytest` exits 0 in a fresh `.venv`.
- [x] **T0.2** Docs: `ASSIGNMENT.md`, `SPEC.md`, `TASKS.md`, `AI_USE.md`, `README.md`, and placeholders for test results, calculation verification, report, slides and data.
  - Satisfies: defines FR-1 to FR-16, NFR-1 to NFR-5, AC-1 to AC-8, R-1 to R-8.
  - Done when: SPEC has every section and ID; O1 to O10 are listed as `TBD (group decision)`.
- [x] **T0.3** Agent configuration: `AGENTS.md`, `docs/agents/verifier.md`, `docs/agents/spec-reviewer.md`, `.claude/agents/` wrappers, `.claude/settings.json`.
  - Satisfies: D1, D11, D12.
  - Done when: the wrappers point to `docs/agents/`, and no `CLAUDE.md` or `CLAUDE.local.md` exists.
- [x] **T0.4** Module stubs (`portfolio/`, `app.py`, `scripts/fetch_data.py`) and placeholder tests.
  - Satisfies: SPEC section 10.3 interfaces (stubs only).
  - Done when: smoke tests pass, every other test is skipped, and there are no collection errors.

## Phase 1: Group decisions

A human records each decision in SPEC (section 15 and the affected section) and in this file, through a PR.

- [ ] **T1.1** Decide O1 (deadlines). Related: Phase 8. Done when: dates are written in this file.
- [ ] **T1.2** Decide O2 (report and slides owner and format). Related: T8.1, T8.2. Done when: `docs/report/README.md` and `docs/slides/README.md` say who and what format.
- [ ] **T1.3** Decide O3 (approve the strategy in SPEC section 6, or change it). Related: FR-8, FR-9, FR-12. Done when: the "Candidate" label is removed from SPEC section 6 by a human. The final λ values may wait for T5.1.
- [ ] **T1.4** Decide O4 (default N for the equal-weight baseline shown in the app). Related: FR-13, AC-7. Done when: SPEC section 8 states it.
- [ ] **T1.5** Decide O5 (stock universe). Related: FR-4, FR-6, FR-9. Process: T2.1 proposes, the group reviews. Done when: SPEC section 15 lists the approved tickers.
- [ ] **T1.6** Decide O6 (exact period dates). Related: FR-4. Done when: SPEC section 5.3 states the dates.
- [ ] **T1.7** Decide O7 (minimum and maximum amount). Related: FR-3, AC-6. Done when: SPEC section 9.1 and the constants in `portfolio/validation.py` match the decision.
- [ ] **T1.8** Decide O8 (team member names). Related: README. Done when: names are in `README.md`.
- [ ] **T1.9** Decide O9 (when screenshots are taken). Related: T8.4. Done when: the timing is written in this file.
- [ ] **T1.10** Confirm or change O10 (10% scenario applies to the initial investment). Related: FR-14, AC-8. Done when: SPEC section 4 drops the "assumption to confirm" note or changes the formula.

## Phase 2: Data

- [ ] **T2.1** Propose a ticker list for group review (O5): up to 20 tickers, at least 3 sectors, a one-line rationale per ticker.
  - Satisfies: FR-4, FR-6, FR-9. Depends on: nothing.
  - Done when: the proposal is posted for the group (for example in a PR), and the group's decision is recorded in T1.5.
- [ ] **T2.2** Implement `scripts/fetch_data.py` (SPEC section 5).
  - Satisfies: FR-4, FR-6, NFR-2. Depends on: T1.5, T1.6.
  - Done when: the script writes `prices.csv`, `metadata.csv` and `DATA_SOURCE.md` in the section 5 format, and the yfinance price-column check (section 5.5) is documented.
- [ ] **T2.3** Run the fetch once and commit the snapshot.
  - Satisfies: FR-4. Depends on: T2.2.
  - Done when: `data/prices.csv` and `data/metadata.csv` are committed and match the section 5 schema.
- [ ] **T2.4** Complete `data/DATA_SOURCE.md`.
  - Satisfies: FR-4, FR-6. Depends on: T2.3.
  - Done when: every item in SPEC section 5.3 is filled in, and the README data-source section links to it.

## Phase 3: Validation and allocation (can start before Phase 2)

- [ ] **T3.1** Implement `portfolio/validation.py`.
  - Satisfies: FR-1, FR-2, FR-3, AC-6. Depends on: nothing. Bounds use the O7 candidate values until T1.7.
  - Done when: every row of SPEC section 9.2, and both risk-profile cases, have a passing test in `tests/test_validation.py`.
- [ ] **T3.2** Implement `portfolio/allocation.py`.
  - Satisfies: FR-10, NFR-3, AC-3 (allocation part). Depends on: nothing.
  - Done when: the SPEC section 7 worked example, the tie-break rule and the random-amount sum checks pass in `tests/test_allocation.py`.

## Phase 4: Data loader and analytics

- [ ] **T4.1** Implement `portfolio/data_loader.py`, and add `tests/test_data_loader.py`.
  - Satisfies: FR-4, FR-6, NFR-2. Depends on: O3, O5 (gate).
  - Done when: it loads the committed snapshot, and tests cover each schema problem in SPEC section 5.
- [ ] **T4.2** Implement `portfolio/analytics.py`.
  - Satisfies: FR-5, FR-6, FR-11, FR-13, FR-14, FR-16, AC-4, AC-5, AC-7 (calculation part), AC-8. Depends on: T4.1, T3.2.
  - Done when: `tests/test_analytics.py` and `tests/test_scenarios.py` pass, and the verifier has recomputed at least 3 values from the CSV.

## Phase 5: Strategies

- [ ] **T5.1** Implement `portfolio/strategies.py`.
  - Satisfies: FR-8, FR-9, FR-10, FR-11, FR-12, AC-1, AC-2, AC-3 (every-profile part). Depends on: T1.3, T3.2, T4.2.
  - Done when: `tests/test_strategies.py` and the every-profile part of AC-3 pass, and the group has approved the final λ values (O3).

## Phase 6: UI

- [ ] **T6.1** Implement `app.py`.
  - Satisfies: FR-1 to FR-16 (display), AC-6 (no crash), AC-7, AC-8 (display), NFR-2. Depends on: T3.1, T4.2, T5.1, T1.4.
  - Done when: the SPEC section 12 manual checklist (M-1 to M-7) passes and is recorded in `docs/test-results.md`.
  - Note: Streamlit collects usage statistics by default. Turn this off in `.streamlit/config.toml` (`[browser]` `gatherUsageStats = false`) so the running app makes no outside calls (NFR-2).

## Phase 7: Verification artifacts

- [ ] **T7.1** Complete `docs/test-results.md`: full `python -m pytest` results and the manual checklist.
  - Satisfies: AC-1 to AC-8 (evidence). Depends on: T6.1.
  - Done when: every AC has a recorded result.
- [ ] **T7.2** Complete `docs/calc-verification.md`: independent recomputation from the snapshot.
  - Satisfies: AC-4, AC-5, AC-7, AC-8 (evidence). Depends on: T6.1.
  - Done when: at least 3 stock returns, 1 portfolio return, 1 allocation, 1 baseline and 1 scenario are recomputed and match.

## Phase 8: Deliverables

- [ ] **T8.1** Final report in `docs/report/`. Owner and format: O2. Deadline: O1.
  - Satisfies: A§6, A§7. Depends on: T7.1, T7.2.
  - Done when: the report covers every A§6 item, is in `docs/report/`, and is linked from `README.md`.
- [ ] **T8.2** Presentation slides in `docs/slides/`. Owner and format: O2. Deadline: O1.
  - Satisfies: A§7, A§8. Depends on: T7.1.
  - Done when: no more than 10 slides cover every A§8 item, are in `docs/slides/`, and are linked from `README.md`.
- [ ] **T8.3** Final `README.md`.
  - Satisfies: A§7. Depends on: T1.8, T2.4, T8.1, T8.2, T8.5.
  - Done when: every A§7 README item is filled in, with no TBD left: team names (O8), data source, and the report, slides and Loom links.
- [ ] **T8.4** Screenshots in `docs/screenshots/`. Done by a human in the group, not an agent (D13). Timing: O9.
  - Satisfies: A§7. Depends on: T6.1.
  - Done when: screenshots of each main screen state are in `docs/screenshots/`.
- [ ] **T8.5** Record the Loom video and add its link to `README.md`. Human task. Deadline: O1.
  - Satisfies: A§7, A§8. Depends on: T6.1.
  - Done when: a video of no more than 1 minute shows the app running, and its link is in `README.md`.
- [ ] **T8.6** Complete the AI-use disclosure.
  - Satisfies: A§7. Depends on: nothing.
  - Done when: `docs/AI_USE.md` has an entry for every working session.

## Blocked

None yet. Format for an entry:

```
### <task ID>: <one-line summary>
- Failing: <test name or finding>
- Attempt 1 changed: <...>
- Attempt 2 changed: <...>
- Current hypothesis: <...>
- Reported to: <person>, <date>
```

## Decisions needed

All are `TBD (group decision)`. Details: SPEC section 15.

- O1 Deadlines (repo, presentation, Loom video).
- O2 Report and slides: who produces them and in what format.
- O3 Portfolio strategy final approval (candidate in SPEC section 6).
- O4 Default N for the equal-weight baseline shown in the app.
- O5 Stock universe: the specific tickers (up to 20, at least 3 sectors).
- O6 Exact historical period dates (about one year; fixed at fetch time).
- O7 Minimum and maximum accepted investment amount. Candidate, pending group approval: minimum $1.00, maximum $1,000,000,000.00.
- O8 Team member names (README placeholder).
- O9 When screenshots are taken (human task).
- O10 Assumption to confirm: the 10% decline scenario applies to the initial investment amount, not to the estimated final value.
