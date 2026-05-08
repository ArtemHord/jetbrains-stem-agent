from dotenv import load_dotenv
load_dotenv()

from src.llm import llm_call, strip_fences

SYSTEM_PROMPT = (
    "You are given a buggy Python function and pytest tests that fail on it. "
    "Output ONLY the fixed function code. No explanations, no markdown fences, no prose."
)


def baseline_agent(buggy_code: str, tests: str) -> str:
    """Single-shot LLM fix; no tools, no iteration. Returns cleaned code string."""
    user_msg = f"Buggy function:\n{buggy_code}\n\nFailing tests:\n{tests}"
    raw = llm_call(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        model_tier="inner",
    )
    return strip_fences(raw)


if __name__ == "__main__":
    from data.functions import DATASET
    from src.sandbox import run_tests

    entry = DATASET[1]
    print(f"--- baseline smoke: {entry['name']} ---")
    fix = baseline_agent(entry["buggy_code"], entry["tests"])
    print("--- generated fix ---")
    print(fix)
    print("--- run_tests ---")
    result = run_tests(fix, entry["tests"])
    print(f"all_passed={result['all_passed']}  passed={result['passed']}  failed={result['failed']}")
    if result["errors"]:
        print(f"errors: {result['errors']}")
