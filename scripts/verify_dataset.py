from data.functions import DATASET
from src.sandbox import run_tests


def main():
    valid = 0
    rows = []
    for i, entry in enumerate(DATASET):
        buggy = run_tests(entry["buggy_code"], entry["tests"])
        correct = run_tests(entry["correct_code"], entry["tests"])

        buggy_fails = not buggy["all_passed"]
        correct_passes = correct["all_passed"]
        ok = buggy_fails and correct_passes

        buggy_label = "fails" if buggy_fails else "PASSES"
        correct_label = "passes" if correct_passes else "FAILS"
        mark = "✓" if ok else "✗"

        line = f"{mark} [{i:>2}] {entry['name']:<24} buggy={buggy_label:<6} correct={correct_label}"
        if not ok:
            extras = []
            if not buggy_fails:
                extras.append("buggy never fails")
            if not correct_passes:
                err = correct["errors"] or f"failed={correct['failed']}/{correct['total']}"
                extras.append(f"correct broken: {err}")
            line += "   << " + "; ".join(extras)
        rows.append(line)
        if ok:
            valid += 1

    for row in rows:
        print(row)
    print()
    print(f"{valid}/{len(DATASET)} entries valid")


if __name__ == "__main__":
    main()
