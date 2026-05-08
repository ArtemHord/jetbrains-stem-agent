# Project: Stem Agent for Python Bug-Fixing (JetBrains Internship Task)

## Goal
Build a "stem agent" — a meta-process that takes a class of tasks (here: fixing bugs in Python functions) and produces a specialized agent for that class. The specialized agent is the output; the stem process is the deliverable.

## Architecture

The stem process has 4 phases:
1. **Discovery** — META_MODEL sees 3 examples (buggy_code + tests, *no* correct_code) and produces an analysis of required skills.
2. **Self-design** — META_MODEL takes that analysis + the tool registry and writes the inner agent's system prompt.
3. **Eval + Reflect Loop** (max 3 iterations) — inner agent runs on validation set. If score delta < 5%, stop. Otherwise META_MODEL sees current prompt + validation results + 3 worst failures and rewrites the prompt.
4. **Lock** — return the highest-scoring prompt as the final specialized agent.

**Inner agent contract:** receives one (buggy_code, tests) pair, may call `run_tests`, returns `fixed_code`.

**Safeguards (stem-cell metaphor):**
- Plateau detection: stop when score delta < 5%.
- Rollback-to-best: if a new prompt scores worse, revert.
- Max iteration bound: 3.

## Tech Stack
- Python 3.10+
- `openai` SDK — NOT LangChain, NOT LangGraph, NOT OpenAI Agents SDK. Loops stay explicit (`while`/`for`).
- `coverage` + `pytest` for sandboxing.
- `subprocess` with timeout for safe code execution.
- `python-dotenv` to load `OPENAI_API_KEY` from `.env`.
- Logging: every phase output as JSON to `experiments/logs/`.

## Models (hybrid)
- `META_MODEL = "gpt-5.4"` — discovery, self-design, reflection (high reasoning).
- `INNER_MODEL = "gpt-5.4-mini"` — the inner agent fixing bugs (subagent pattern).

## File Structure
```
src/
├── llm.py        # OpenAI client wrapper, with model_tier param ("meta" or "inner")
├── sandbox.py    # run_tests(function_code, test_code) -> dict
├── baseline.py   # baseline_agent(buggy_code, tests) -> fixed_code (single LLM call, no tools)
├── stem.py       # stem_process(...) -> (best_prompt, log)
└── eval.py       # evaluate_agent_on_dataset(agent_fn, test_set) -> per-function and aggregate metrics
data/
└── functions.py  # DATASET, DISCOVERY, VALIDATION, TEST splits (already exists)
experiments/
├── logs/         # JSON logs of every phase, every iteration
└── results/      # baseline_results.json, stem_results.json
main.py           # Entry point: runs full experiment
```

## Sandbox Spec
`run_tests(function_code, test_code, timeout=10)`:
- Writes both to a temp dir, runs `pytest test_target.py` via subprocess, parses output.
- Returns: `{"passed": int, "failed": int, "errors": str_or_none, "all_passed": bool}`.
- Handles: timeout (`errors="timeout"`), syntax errors in generated code (`errors=stderr`), import errors.

## Coding Standards
- **No premature abstraction.** Concrete functions, not classes, unless state is needed. If a function exceeds ~40 lines, pause and ask whether it should split.
- **No external dependencies** beyond `requirements.txt`.
- **Comment WHY, not WHAT.** The reader knows Python.
- **Print progress** at each phase (`"Phase 1: Discovery..."`) so the user can watch it run.
- **Save logs immediately** after each phase. If we crash, we lose nothing.
- **Fail loud.** Raise on errors, don't silently swallow.
- **Scope discipline.** No UI, no web server, no extra tools beyond `run_tests` unless I ask.

## Workflow (per component)
1. **Explore** — read CLAUDE.md + the already-written files this component touches. State assumptions out loud.
2. **Plan** — write a short plan in chat: function signatures, dependencies, edge cases. No code yet.
3. **Confirm** — if anything is ambiguous OR deviates from CLAUDE.md, ask. Otherwise proceed.
4. **Code** — implement minimally. No speculative features.
5. **Smoke test** — run on one concrete example (e.g. one function from the DISCOVERY split) and show me raw output.
6. **Stop.** Do not move to the next component on your own.

## My Working Style
- If a request conflicts with CLAUDE.md, cite the line and ask which wins.
- If you want to deviate from CLAUDE.md, propose it explicitly before doing it.