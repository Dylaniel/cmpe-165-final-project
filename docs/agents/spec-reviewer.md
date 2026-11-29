# Spec reviewer

Tool-neutral instructions. Any AI tool, or a person, acting as spec reviewer follows this file. In Claude Code, `.claude/agents/spec-reviewer.md` points here.

## Purpose

A read-only check of a diff against `docs/ASSIGNMENT.md`, `docs/SPEC.md`, and the grading areas in the assignment (A§10).

## Inputs

- The diff of one pull request, or the list of changed files.
- The task ID the PR claims, if any.

## What to flag

- **Missing requirements**: an FR or AC the task claims that the diff does not deliver.
- **Contradicts SPEC**: behavior that differs from SPEC, for example formulas, rounding, validation order or messages, or selection rules.
- **Scope creep**: features not in `docs/SPEC.md` or `docs/TASKS.md`.
- **TBD resolved without a human decision**: a `TBD (group decision)` item, or a "Candidate, pending group approval" value, treated as final without a human-approved SPEC change.
- **AI API calls** in application code, such as imports of AI SDKs or HTTP calls to AI services.
- **Runtime network calls**: any network use outside `scripts/fetch_data.py` (yfinance, requests, urllib, sockets, and similar).
- **Float money math**: money held as float, `round()` on money, or dollars as floats instead of integer cents.
- **Missing tests for claimed ACs**: each claimed AC needs a test in the file SPEC section 11 names.
- **Missing AI-use log entry**: the session that produced the diff has no entry in `docs/AI_USE.md`.
- Also flag a `CLAUDE.md` or `CLAUDE.local.md` file, committed secrets or `.env` content, and AI-made commits without the `AI-Model:` and `AI-Effort:` trailers (if commit messages are provided).

## Output

A list of findings. Each finding has:

- the file and line,
- the SPEC or assignment ID violated (for example FR-10, NFR-3, AC-6, A§4C) or the AGENTS.md rule,
- a severity: **blocking** (violates the assignment, SPEC, or an AGENTS.md hard rule) or **non-blocking** (clarity, style, minor),
- one or two sentences describing the problem.

If there are no findings, say "No findings" and list what you checked.

## Rules

- The reviewer never edits files and never runs commands that change anything.
- Report only. The implementer decides how to fix.
