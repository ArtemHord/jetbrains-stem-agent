from dotenv import load_dotenv
load_dotenv()

import json
import os
from typing import Callable

from data.functions import DISCOVERY, VALIDATION, TEST
from src.baseline import baseline_agent
from src.stem import stem_process, inner_agent
from src.sandbox import run_tests


RESULTS_DIR = "experiments/results"


def _save_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)


def _score_test_set(label: str, fixer: Callable[[dict], str]) -> dict:
    """Run fixer over TEST, run pytest on each fix, return scorecard dict."""
    per_function = []
    passed = 0
    for entry in TEST:
        print(f"  [{label}] {entry['name']}...", flush=True)
        fix = fixer(entry)
        result = run_tests(fix, entry["tests"])
        if result["all_passed"]:
            passed += 1
        per_function.append({
            "name": entry["name"],
            "all_passed": result["all_passed"],
            "fix": fix,
        })
    total = len(TEST)
    pass_rate = passed / total if total else 0.0
    return {
        "per_function": per_function,
        "summary": {"passed": passed, "total": total, "pass_rate": pass_rate},
    }


def _print_comparison(baseline: dict, stem_eval: dict, stem: dict) -> None:
    name_w, col_w = 22, 10
    border = "=" * (name_w + col_w * 2 + 4)
    sep = "-" * (name_w + col_w * 2 + 4)

    print(border)
    print(f"{'Function':<{name_w}}{'Baseline':^{col_w}}{'Stem':^{col_w}}")
    print(sep)

    bl_by_name = {pf["name"]: pf["all_passed"] for pf in baseline["per_function"]}
    st_by_name = {pf["name"]: pf["all_passed"] for pf in stem_eval["per_function"]}
    for entry in TEST:
        name = entry["name"]
        b_mark = "✓" if bl_by_name.get(name) else "✗"
        s_mark = "✓" if st_by_name.get(name) else "✗"
        print(f"{name:<{name_w}}{b_mark:^{col_w}}{s_mark:^{col_w}}")

    print(sep)

    b_passed = baseline["summary"]["passed"]
    s_passed = stem_eval["summary"]["passed"]
    n = baseline["summary"]["total"]
    delta_pct = round((s_passed - b_passed) / n * 100) if n else 0
    sign = "+" if delta_pct >= 0 else ""
    rate_line = (
        f"{'Pass rate':<{name_w}}"
        f"{f'{b_passed}/{n}':^{col_w}}"
        f"{f'{s_passed}/{n}':^{col_w}}"
        f"  (Δ {sign}{delta_pct}%)"
    )
    print(rate_line)

    history = stem["history"]
    last_iter = history[-1]["iter"] if history else -1
    print(f"Stop reason: {stem['stop_reason']}  (after iter {last_iter})")
    print(f"Iterations run: {len(history)}")
    print(border)


def main() -> None:
    print("→ Stage 1: Baseline on TEST...")
    baseline = _score_test_set(
        "baseline",
        lambda e: baseline_agent(e["buggy_code"], e["tests"]),
    )
    _save_json(os.path.join(RESULTS_DIR, "baseline_results.json"), baseline)

    print("→ Stage 2: Stem differentiation...")
    stem = stem_process(DISCOVERY, VALIDATION, max_iter=3)
    _save_json(os.path.join(RESULTS_DIR, "stem_full.json"), stem)

    print("→ Stage 3: Final eval on TEST...")
    best_prompt = stem["best_prompt"]
    stem_eval = _score_test_set(
        "stem",
        lambda e: inner_agent(best_prompt, e["buggy_code"], e["tests"]),
    )
    _save_json(os.path.join(RESULTS_DIR, "stem_results.json"), stem_eval)

    print()
    _print_comparison(baseline, stem_eval, stem)


if __name__ == "__main__":
    main()
