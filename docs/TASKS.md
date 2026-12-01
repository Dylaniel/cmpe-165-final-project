# TASKS

The work order for the project. IDs (FR-, NFR-, AC-, O-) refer to [SPEC.md](SPEC.md).

How to use this file:

- Work tasks in order within a phase. Check a task's "Depends on" before starting it.
- From Phase 1 on, each task, or group of tasks in the bundles table below, gets its own branch `task/<task-id>-<short-slug>` and a pull request into `integration` (AGENTS.md section 8).
- A task is done when its "Done when" condition holds, the verifier has passed it, and its PR is merged into `integration`. Then change `[ ]` to `[x]`.
- If a task hits the halt rule (AGENTS.md section 7), record it under [Blocked](#blocked).

**Gate (cleared):** Phases 4 to 8 waited for O3 and O5. Both are decided.

Related tasks are implemented together, on one branch with one PR:

| Bundle | Tasks | Branch | Depends on |
|---|---|---|---|
| Setup | T0.5 | `task/T0-implementation-setup` | T0.4 |
| Validation and allocation | T3.1, T3.2 | `task/T3.1-validation-allocation` | Setup |
| Data | T2.2, T2.3, T2.4, T4.1 | `task/T2.2-data-snapshot` | Setup |
| Analytics | T4.2 | `task/T4.2-analytics` | Data |
| Strategies | T5.1 | `task/T5.1-strategies` | Validation and allocation; the T4.2 interfaces |
| UI | T6.1 | `task/T6.1-ui` | All of the above |
| Verification artifacts | T7.1, T7.2 | `task/T7.1-verification` | UI |
| Docs | T8.3 (except human items), T8.6 | `task/T8.3-docs` | Verification artifacts |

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
- [x] **T0.5** Implementation setup: record the group's decisions in SPEC and here, add the implementer role, update the verifier role, move spec review to the orchestrator, add the `integration` branch workflow.
  - Satisfies: D10, D11. Depends on: T0.3.
  - Done when: the PR is merged into `integration`.

## Phase 1: Group decisions

A human records each decision in SPEC (section 15 and the affected section) and in this file, through a PR. The project owner gave the group's decisions for O2 to O7, O9 and O10 in the implementation prompt (the group raised no objections to the proposed defaults), and T0.5 recorded them.

- [ ] **T1.1** Decide O1 (deadlines). Related: Phase 8. Done when: dates are written in this file.
- [x] **T1.2** Decide O2 (report and slides owner and format). Related: T8.1, T8.2. Done when: `docs/report/README.md` and `docs/slides/README.md` say who and what format.
- [x] **T1.3** Decide O3 (approve the strategy in SPEC section 6, or change it). Related: FR-8, FR-9, FR-12. Done when: the "Candidate" label is removed from SPEC section 6 on a human's decision. Approved as written; the λ values are final.
- [x] **T1.4** Decide O4 (default N for the equal-weight baseline shown in the app). Related: FR-13, AC-7. Done when: SPEC section 8 states it.
- [x] **T1.5** Decide O5 (stock universe). Related: FR-4, FR-6, FR-9. Process: T2.1 proposes, the group reviews. Done when: SPEC section 15 lists the approved tickers.
- [x] **T1.6** Decide O6 (exact period dates). Related: FR-4. Done when: SPEC section 5.3 states the rule. The exact dates are fixed by the fetch (T2.3) and recorded in `data/DATA_SOURCE.md`.
- [x] **T1.7** Decide O7 (minimum and maximum amount). Related: FR-3, AC-6. Done when: SPEC section 9.1 and the constants in `portfolio/validation.py` match the decision.
- [ ] **T1.8** Decide O8 (team member names). Related: README. Done when: names are in `README.md`.
- [x] **T1.9** Decide O9 (when screenshots are taken). Related: T8.4. Done when: the timing is written in this file. Decided: after the UI is finished (T6.1), by whoever records the Loom video.
- [x] **T1.10** Confirm or change O10 (10% scenario applies to the initial investment). Related: FR-14, AC-8. Done when: SPEC section 4 drops the "assumption to confirm" note or changes the formula.

## Phase 2: Data

- [x] **T2.1** Propose a ticker list for group review (O5): up to 20 tickers, at least 3 sectors, a one-line rationale per ticker. Superseded: the group approved the list in SPEC section 5.7 directly, without per-ticker rationales.
  - Satisfies: FR-4, FR-6, FR-9. Depends on: nothing.
  - Done when: the proposal is posted for the group (for example in a PR), and the group's decision is recorded in T1.5.
- [x] **T2.2** Implement `scripts/fetch_data.py` (SPEC section 5).
  - Satisfies: FR-4, FR-6, NFR-2. Depends on: T1.5, T1.6.
  - Done when: the script writes `prices.csv`, `metadata.csv` and `DATA_SOURCE.md` in the section 5 format, and the yfinance price-column check (section 5.5) is documented.
- [x] **T2.3** Run the fetch once and commit the snapshot.
  - Satisfies: FR-4. Depends on: T2.2.
  - Done when: `data/prices.csv` and `data/metadata.csv` are committed and match the section 5 schema.
- [x] **T2.4** Complete `data/DATA_SOURCE.md`.
  - Satisfies: FR-4, FR-6. Depends on: T2.3.
  - Done when: every item in SPEC section 5.3 is filled in, and the README data-source section links to it.

## Phase 3: Validation and allocation (can start before Phase 2)

- [x] **T3.1** Implement `portfolio/validation.py`.
  - Satisfies: FR-1, FR-2, FR-3, AC-6. Depends on: nothing. Bounds: O7 (decided).
  - Done when: every row of SPEC section 9.2, and both risk-profile cases, have a passing test in `tests/test_validation.py`.
- [x] **T3.2** Implement `portfolio/allocation.py`.
  - Satisfies: FR-10, NFR-3, AC-3 (allocation part). Depends on: nothing.
  - Done when: the SPEC section 7 worked example, the tie-break rule and the random-amount sum checks pass in `tests/test_allocation.py`.

## Phase 4: Data loader and analytics

- [x] **T4.1** Implement `portfolio/data_loader.py`, and add `tests/test_data_loader.py`.
  - Satisfies: FR-4, FR-6, NFR-2. Depends on: T2.3.
  - Done when: it loads the committed snapshot, and tests cover each schema problem in SPEC section 5.
- [x] **T4.2** Implement `portfolio/analytics.py`.
  - Satisfies: FR-5, FR-6, FR-11, FR-13, FR-14, FR-16, AC-4, AC-5, AC-7 (calculation part), AC-8. Depends on: T4.1, T3.2.
  - Done when: `tests/test_analytics.py` and `tests/test_scenarios.py` pass, and the verifier has recomputed at least 3 values from the CSV.

## Phase 5: Strategies

- [x] **T5.1** Implement `portfolio/strategies.py`.
  - Satisfies: FR-8, FR-9, FR-10, FR-11, FR-12, AC-1, AC-2, AC-3 (every-profile part). Depends on: T1.3, T3.2, T4.2.
  - Done when: `tests/test_strategies.py` and the every-profile part of AC-3 pass. The λ values are final (O3).

## Phase 6: UI

- [x] **T6.1** Implement `app.py`.
  - Satisfies: FR-1 to FR-16 (display), AC-6 (no crash), AC-7, AC-8 (display), NFR-2. Depends on: T3.1, T4.2, T5.1, T1.4.
  - Done when: every screen element in SPEC sections 4 to 9 works, the page shows the data period and source, and the headless UI tests in `tests/test_app.py` pass. T7.1 adds the manual checklist (M-1 to M-7), and a human completes it.
  - Note: Streamlit collects usage statistics by default. Turn this off in `.streamlit/config.toml` (`[browser]` `gatherUsageStats = false`) so the running app makes no outside calls (NFR-2).

## Phase 7: Verification artifacts

- [x] **T7.1** Complete `docs/test-results.md`: full `python -m pytest` results, the AC-to-test mapping, and the manual checklist for a human to complete.
  - Satisfies: AC-1 to AC-8 (evidence). Depends on: T6.1.
  - Done when: every AC has a recorded result.
- [x] **T7.2** Complete `docs/calc-verification.md`: independent recomputation from the snapshot, written by `scripts/verify_calculations.py` (which recomputes without importing `portfolio`, then compares with the app's functions).
  - Satisfies: AC-4, AC-5, AC-7, AC-8 (evidence). Depends on: T6.1.
  - Done when: at least 3 stock returns, 1 portfolio return, 1 allocation, 1 baseline and 1 scenario are recomputed and match.

## Phase 8: Deliverables

- [ ] **T8.1** Final report in `docs/report/`. Human task: the team writes it. AI agents do not draft or write it (O2). Deadline: O1.
  - Satisfies: A§6, A§7. Depends on: T7.1, T7.2.
  - Done when: the report covers every A§6 item, is in `docs/report/`, and is linked from `README.md`.
- [ ] **T8.2** Presentation slides in `docs/slides/`. Teammates own the slides and the presentation; agents do not make slides (O2). Deadline: O1.
  - Satisfies: A§7, A§8. Depends on: T7.1.
  - Done when: no more than 10 slides cover every A§8 item, are in `docs/slides/`, and are linked from `README.md`.
- [ ] **T8.3** Final `README.md`. Agent part done and verified (PR #8). Open: team names, report, slides, Loom link and screenshots (human items).
  - Satisfies: A§7. Depends on: T1.8, T2.4, T8.1, T8.2, T8.5.
  - Done when: every A§7 README item is filled in, with no TBD left: team names (O8), data source, and the report, slides and Loom links.
- [ ] **T8.4** Screenshots in `docs/screenshots/`. Done by a human in the group, not an agent (D13), after T6.1 (O9).
  - Satisfies: A§7. Depends on: T6.1.
  - Done when: screenshots of each main screen state are in `docs/screenshots/`.
- [ ] **T8.5** Record the Loom video and add its link to `README.md`. Human task. Deadline: O1.
  - Satisfies: A§7, A§8. Depends on: T6.1.
  - Done when: a video of no more than 1 minute shows the app running, and its link is in `README.md`.
- [ ] **T8.6** Complete the AI-use disclosure. Entries are complete through 2026-11-30 (PR #8). Open until the last working session.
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

Still `TBD (group decision)`. Details: SPEC section 15.

- O1 Deadlines (repo, presentation, Loom video).
- O8 Team member names (README placeholder).

Decided: O2 to O7, O9 and O10 (SPEC section 15).
