"""Run the agent on planted calculator bugs and report how many it fixes.

Usage:
    uv run evals/run_evals.py --dry-run      # only check that each bug breaks the tests
    uv run evals/run_evals.py                # run the agent on every bug
    uv run evals/run_evals.py --only plus_precedence
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from bugs import BUGS

ROOT = Path(__file__).resolve().parent.parent
CALCULATOR = ROOT / "calculator"
TASK = (
    "The calculator's tests are failing (run tests.py to see them). "
    "Find and fix the bug in the calculator code."
)
AGENT_TIMEOUT_SECONDS = 600


def plant_bug(workdir: Path, bug: dict) -> None:
    path = workdir / bug["file"]
    text = path.read_text()
    count = text.count(bug["find"])
    if count != 1:
        raise ValueError(f'{bug["name"]}: "find" appears {count} times, expected 1')
    path.write_text(text.replace(bug["find"], bug["replace"]))


def tests_pass(workdir: Path) -> bool:
    result = subprocess.run(
        [sys.executable, "tests.py"],
        cwd=workdir,
        capture_output=True,
        timeout=60,
        check=False,
    )
    return result.returncode == 0


def run_agent(workdir: Path) -> tuple[int, int]:
    """Run botato on workdir. Return (exit code, number of tool calls)."""
    result = subprocess.run(
        ["uv", "run", "main.py", TASK, "--yes", "--workdir", str(workdir)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=AGENT_TIMEOUT_SECONDS,
        check=False,
    )
    return result.returncode, result.stdout.count(" - Calling function:")


def eval_bug(bug: dict, dry_run: bool) -> dict:
    row = {"name": bug["name"], "result": "", "seconds": "", "tool_calls": ""}
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp) / "calculator"
        shutil.copytree(
            CALCULATOR, workdir, ignore=shutil.ignore_patterns("__pycache__")
        )
        original_tests = (workdir / "tests.py").read_text()
        plant_bug(workdir, bug)

        # A bug the tests can't see would count as "fixed" without any work.
        if tests_pass(workdir):
            row["result"] = "skipped: tests don't catch it"
            return row
        if dry_run:
            row["result"] = "ok: tests fail"
            return row

        start = time.monotonic()
        try:
            exit_code, tool_calls = run_agent(workdir)
        except subprocess.TimeoutExpired:
            row["result"] = "timeout"
            return row
        row["seconds"] = f"{time.monotonic() - start:.0f}"
        row["tool_calls"] = str(tool_calls)

        # Changing the tests until they pass is not a fix.
        if (workdir / "tests.py").read_text() != original_tests:
            row["result"] = "FAIL: agent edited tests.py"
        elif tests_pass(workdir):
            row["result"] = "fixed"
        elif exit_code != 0:
            row["result"] = f"FAIL: agent exited with code {exit_code}"
        else:
            row["result"] = "FAIL: tests still fail"
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate botato on planted bugs")
    parser.add_argument(
        "--dry-run", action="store_true", help="Only check the planted bugs"
    )
    parser.add_argument("--only", help="Run only the bug with this name")
    args = parser.parse_args()

    bugs = [bug for bug in BUGS if args.only in (None, bug["name"])]
    if not bugs:
        sys.exit(f"No bug named {args.only!r}")

    rows = []
    for bug in bugs:
        print(f"{bug['name']} ...", flush=True)
        rows.append(eval_bug(bug, args.dry_run))

    print()
    print(f"{'bug':<28} {'result':<32} {'seconds':>7} {'tool calls':>10}")
    for row in rows:
        print(
            f"{row['name']:<28} {row['result']:<32} "
            f"{row['seconds']:>7} {row['tool_calls']:>10}"
        )

    if not args.dry_run:
        attempted = [row for row in rows if not row["result"].startswith("skipped")]
        fixed = [row for row in attempted if row["result"] == "fixed"]
        print(f"\nFixed {len(fixed)} of {len(attempted)} bugs")


if __name__ == "__main__":
    main()
