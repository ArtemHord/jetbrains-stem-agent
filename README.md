# Stem Agent for Python Bug Fixing

A meta-process that takes a class of programming tasks (here: fixing bugs in Python functions) and produces a specialized agent for that class. Built for the JetBrains AI Engineering internship task.

## Architecture

Discovery → Self-design → Eval+Reflect Loop → Lock.

Hybrid models: gpt-5.4 for meta-cognition (discovery, reflection), gpt-5.4-mini for the inner agent (bug fixing).

## Setup

```bash
git clone <repo-url> && cd stem-agent
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
echo "OPENAI_API_KEY=sk-..." > .env
```

## Run

```bash
python main.py 2>&1 | tee experiments/results/run_output.txt
```


## Artifacts

- `experiments/results/baseline_results.json` — baseline scores per function
- `experiments/results/stem_full.json` — full stem-process trajectory (history, best_prompt, stop_reason)
- `experiments/results/stem_results.json` — final stem-agent scores
- `experiments/logs/*.json` — per-phase logs of differentiation
- `WRITEUP.md` — Task 1 write-up
- `ESSAY.md` — Task 2 essay

Built with [Claude Code](https://claude.com/claude-code). See `CLAUDE.md` for the project context.