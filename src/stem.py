from dotenv import load_dotenv
load_dotenv()

import json
import os
import time

from src.llm import llm_call, llm_call_with_tools, strip_fences
from src.sandbox import run_tests


RUN_TESTS_TOOL = {
    "type": "function",
    "function": {
        "name": "run_tests",
        "description": (
            "Run pytest on a candidate fixed function against the fixed task tests. "
            "Returns counts and error info. Use this to verify a fix before finalizing."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "function_code": {
                    "type": "string",
                    "description": "Full Python source for the candidate fixed function.",
                },
            },
            "required": ["function_code"],
        },
    },
}


def _save_log(phase: str, data: dict) -> str:
    """Write JSON log immediately so a crash never loses prior phase output."""
    ts = int(time.time())
    os.makedirs("experiments/logs", exist_ok=True)
    path = f"experiments/logs/{ts}_{phase}.json"
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)
    return path


def discovery(examples: list) -> str:
    """META analyzes 3 (buggy_code, tests) pairs — no correct_code — for skill needs."""
    body = ""
    for i, e in enumerate(examples, 1):
        body += f"\n--- Example {i}: {e['name']} ---\nBuggy code:\n{e['buggy_code']}\nTests:\n{e['tests']}\n"
    user_msg = (
        "You are surveying a class of Python bug-fixing tasks. Below are 3 examples "
        "(buggy code + failing pytest tests). You do NOT see correct fixes.\n\n"
        "Identify: (a) the kinds of bugs likely in this class, (b) skills/strategies "
        "an agent needs to fix them, (c) common pitfalls.\n\n"
        f"Examples:{body}\n\n"
        "Output a concise markdown analysis. No code, no fences."
    )
    return llm_call([{"role": "user", "content": user_msg}], model_tier="meta")


def self_design(analysis: str) -> str:
    """META writes the inner agent's system prompt given the analysis + tool registry."""
    user_msg = (
        "You are writing the system prompt for a Python bug-fixing agent.\n\n"
        f"Domain analysis:\n{analysis}\n\n"
        "The agent has exactly one tool:\n"
        "- run_tests(function_code: str) -> {passed, failed, total, all_passed, errors}\n"
        "  The tests are fixed for each task; the agent only supplies function_code.\n\n"
        "Constraints on the agent's behavior to encode in the prompt:\n"
        "- It receives one (buggy_code, tests) pair per task.\n"
        "- It should call run_tests to verify a candidate before finalizing.\n"
        "- Its FINAL message must be the raw fixed function code only — no fences, no prose.\n\n"
        "Output ONLY the system prompt text. No explanations. No markdown fences."
    )
    raw = llm_call([{"role": "user", "content": user_msg}], model_tier="meta")
    return strip_fences(raw)


def inner_agent(system_prompt: str, buggy_code: str, tests: str, max_turns: int = 5) -> str:
    """Tool-using inner agent. Runs at most max_turns; returns final fix string."""
    user_msg = (
        f"Buggy function:\n{buggy_code}\n\n"
        f"Failing tests:\n{tests}\n\n"
        "Fix it. Use run_tests to verify. Your final message must be ONLY the fixed function code."
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_msg},
    ]
    last_attempt = ""
    for _ in range(max_turns):
        msg = llm_call_with_tools(messages, [RUN_TESTS_TOOL], model_tier="inner")
        if not msg.tool_calls:
            return strip_fences(msg.content or "")

        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }
                for tc in msg.tool_calls
            ],
        })

        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments)
            except json.JSONDecodeError:
                args = {}
            fn_code = args.get("function_code", "") or ""
            if fn_code:
                last_attempt = fn_code

            full = run_tests(fn_code, tests)
            slim = {
                "passed": full["passed"],
                "failed": full["failed"],
                "total": full["total"],
                "all_passed": full["all_passed"],
                "errors": (full["errors"] or "")[:500] or None,
            }
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(slim),
            })

    return strip_fences(last_attempt)


def evaluate_on_validation(system_prompt: str, validation_set: list) -> dict:
    """Run inner_agent on each entry; score = passed/total. Return per-fn rows + average."""
    per_function = []
    for entry in validation_set:
        fix = inner_agent(system_prompt, entry["buggy_code"], entry["tests"])
        result = run_tests(fix, entry["tests"])
        total = result["total"] or 1
        score = result["passed"] / total
        per_function.append({
            "name": entry["name"],
            "score": score,
            "passed": result["passed"],
            "failed": result["failed"],
            "total": result["total"],
            "all_passed": result["all_passed"],
            "errors": (result["errors"] or "")[:500] or None,
            "fix": fix,
        })
    average = sum(pf["score"] for pf in per_function) / max(len(per_function), 1)
    return {"per_function": per_function, "average": average}


def reflect(current_prompt: str, eval_result: dict, iteration: int) -> str:
    """META rewrites the system prompt using the 3 worst failures from the last eval."""
    failures = sorted(
        [pf for pf in eval_result["per_function"] if pf["score"] < 1.0],
        key=lambda x: x["score"],
    )[:3]

    body = ""
    for i, f in enumerate(failures, 1):
        body += (
            f"\n--- Failure {i}: {f['name']} (score={f['score']:.2f}, "
            f"passed={f['passed']}/{f['total']}) ---\n"
            f"Agent's submitted fix:\n{f['fix']}\n"
            f"Sandbox errors: {f['errors']}\n"
        )

    user_msg = (
        f"You are improving a Python bug-fixing agent's system prompt (iteration {iteration}).\n\n"
        f"Current prompt:\n---\n{current_prompt}\n---\n\n"
        f"Average validation score: {eval_result['average']:.3f}\n\n"
        f"Worst {len(failures)} failures:{body}\n"
        "Rewrite the system prompt to fix these failure modes. Keep what works. "
        "Output ONLY the new prompt text. No explanations. No fences."
    )
    raw = llm_call([{"role": "user", "content": user_msg}], model_tier="meta")
    return strip_fences(raw)


def stem_process(discovery_examples: list, validation_set: list, max_iter: int = 3) -> dict:
    """Orchestrate discovery → self-design → eval/reflect loop with plateau + regression guards."""
    print("Phase 1: Discovery...")
    examples_clean = [
        {"name": e["name"], "buggy_code": e["buggy_code"], "tests": e["tests"]}
        for e in discovery_examples
    ]
    analysis = discovery(examples_clean)
    _save_log("discovery", {"input": examples_clean, "analysis": analysis})

    print("Phase 2: Self-design...")
    prompt = self_design(analysis)
    _save_log("self_design", {"analysis": analysis, "prompt": prompt})

    history = []
    stop_reason = "max_iter"
    for it in range(max_iter):
        print(f"Phase 3.{it}: Eval ({len(validation_set)} entries)...")
        eval_result = evaluate_on_validation(prompt, validation_set)
        _save_log(f"eval_iter_{it}", {"prompt": prompt, "result": eval_result})
        score = eval_result["average"]
        history.append({"iter": it, "prompt": prompt, "eval": eval_result, "score": score})
        print(f"  iter {it}: avg score = {score:.3f}")

        if it > 0:
            delta = score - history[it - 1]["score"]
            if delta < 0:
                stop_reason = "regression"
                break
            if 0 <= delta < 0.05:
                stop_reason = "plateau"
                break

        if it < max_iter - 1:
            print(f"Phase 3.{it}: Reflect...")
            new_prompt = reflect(prompt, eval_result, it)
            _save_log(f"reflect_iter_{it}", {"old_prompt": prompt, "new_prompt": new_prompt, "eval_average": score})
            prompt = new_prompt

    best = max(history, key=lambda h: h["score"])
    print(f"Phase 4: Lock. stop_reason={stop_reason}, best score={best['score']:.3f}")
    _save_log("final", {
        "stop_reason": stop_reason,
        "best_iter": best["iter"],
        "best_score": best["score"],
        "best_prompt": best["prompt"],
        "history_summary": [{"iter": h["iter"], "score": h["score"]} for h in history],
    })

    return {
        "best_prompt": best["prompt"],
        "history": history,
        "stop_reason": stop_reason,
    }


if __name__ == "__main__":
    from data.functions import DISCOVERY, VALIDATION

    result = stem_process(DISCOVERY, VALIDATION[:2], max_iter=2)
    best_score = max(h["score"] for h in result["history"])
    bp = result["best_prompt"]

    print()
    print(f"stop_reason: {result['stop_reason']}")
    print(f"best score:  {best_score:.3f}")
    print(f"best_prompt length: {len(bp)} chars")
    print(f"best_prompt[:200]: {bp[:200]!r}")
