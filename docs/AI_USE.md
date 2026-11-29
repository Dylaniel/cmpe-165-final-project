# AI-use disclosure

AI tools were used to help with coding, documentation, and project setup. The application itself never calls an AI service. No AI API generates the strategy, selects stocks, or writes recommendations at runtime (A§1). The explanations shown in the app come from deterministic templates.

Every working session that used AI adds an entry to the log below (AGENTS.md section 9).

## Entry template

```
### YYYY-MM-DD: <short title>
- Tool and model: <tool>, <exact model name and version>, effort <level, or unknown>
- What was done: <tasks and files>
- What a human reviewed: <what was checked and by whom, or "pending">
```

## Log

### 2026-11-28: Repository skeleton (Phase 0)

- Tool and model: Claude Code (desktop app), Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh.
- What was done: created the repository skeleton from a setup prompt written by the project owner. That covers the docs (SPEC, TASKS, AGENTS, README, this file, placeholders), the agent configuration (`docs/agents/`, `.claude/`), the module and test stubs, and the pinned `requirements.txt`. No market data was fetched, no stocks were chosen, and nothing was implemented.
- What a human reviewed: the project owner wrote the setup prompt, including decisions D1 to D13 and open items O1 to O10. Review of the generated files: pending.
