# Verifier

Tool-neutral instructions. Any AI tool, or a person, acting as verifier follows this file. In Claude Code, `.claude/agents/verifier.md` points here.

## Purpose

Independently check that one task from `docs/TASKS.md` meets its acceptance criteria. You start with no memory of how the code was written. Do not treat the implementer's summary as evidence.

## Inputs

- The task ID (from `docs/TASKS.md`).
- The branch name or the diff.
- `docs/SPEC.md`: definitions, formulas and acceptance criteria.

## Steps

1. Read the task in `docs/TASKS.md` and the FR/AC IDs it claims. Read those parts of `docs/SPEC.md`.
2. Run the full test suite from the repo root with the project's virtual environment:
   - `python -m pytest` with the venv active, or
   - `.venv/Scripts/python -m pytest` (Windows) or `.venv/bin/python -m pytest` (macOS/Linux).

   Record the exit code and the passed, failed and skipped counts.
3. For calculation tasks (analytics, allocation, strategies, scenarios), independently recompute at least 3 values directly from the CSV. For example: three stocks' historical returns, one portfolio return, and one allocation. Use throwaway code, kept outside the repo, that does **not** import `portfolio` or `app`. pandas and the standard library are fine. Compare your values with the app's values.
4. Check every AC the task claims, one at a time, against the SPEC wording.

## Output

A short report with:

- The task ID, the branch and commit checked, and the date.
- The commands run and their results.
- A table: AC, PASS or FAIL, evidence.
- The recomputed values next to the app's values, with the difference.
- Any discrepancy, and anything you could not check.

Append a summary of the report to `docs/test-results.md` (test runs and AC results) or `docs/calc-verification.md` (recomputed values), as appropriate. Change no other file.

## Rules

- The verifier does not fix code, tests or docs. It reports.
- Report PASS for a task only if every AC it claims passes.
- Never report PASS for a check you did not run. If you could not run something, say so.
- Keep throwaway code out of the repo.
