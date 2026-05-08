import os
import subprocess
import sys
import tempfile


def run_tests(function_code: str, test_code: str, timeout: int = 10) -> dict:
    """Run pytest on function_code+test_code in a temp dir; return counts/errors."""
    with tempfile.TemporaryDirectory() as tmpdir:
        target_path = os.path.join(tmpdir, "target.py")
        test_path = os.path.join(tmpdir, "test_target.py")
        with open(target_path, "w") as f:
            f.write(function_code)
        with open(test_path, "w") as f:
            f.write("from target import *\n\n" + test_code)

        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "test_target.py",
                 "-v", "--tb=short", "--no-header"],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return {
                "passed": 0,
                "failed": 0,
                "total": 0,
                "all_passed": False,
                "errors": "timeout",
                "stdout": "",
            }

        stdout = result.stdout
        passed = 0
        failed = 0
        for line in stdout.splitlines():
            if not line.startswith("test_target.py::"):
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            if parts[1] == "PASSED":
                passed += 1
            elif parts[1] == "FAILED":
                failed += 1
        total = passed + failed

        errors = None
        if result.returncode not in (0, 1):
            # pytest exit codes: 0=all pass, 1=tests failed, 2=collection/usage error,
            # 3=internal error, 4=usage error, 5=no tests collected.
            errors = (result.stderr or stdout).strip() or f"pytest exit {result.returncode}"
        elif total == 0 and result.returncode != 0:
            errors = (result.stderr or stdout).strip() or "no tests collected"

        all_passed = errors is None and failed == 0 and passed > 0

        return {
            "passed": passed,
            "failed": failed,
            "total": total,
            "all_passed": all_passed,
            "errors": errors,
            "stdout": stdout,
        }


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from data.functions import DATASET

    entry = DATASET[0]
    print(f"--- smoke: {entry['name']} (buggy) ---")
    buggy_result = run_tests(entry["buggy_code"], entry["tests"])
    print(buggy_result)

    print(f"--- smoke: {entry['name']} (correct) ---")
    correct_result = run_tests(entry["correct_code"], entry["tests"])
    print(correct_result)
