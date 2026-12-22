"""Use the existing shoe support verifier as a subprocess."""
import subprocess
import sys

from .common import ROOT, result


def shoe_supports(ctx):
    proc = subprocess.run([sys.executable, str(ROOT / "tools/check_shoe_supports.py")],
                          cwd=ROOT, text=True, capture_output=True, timeout=120)
    lines = proc.stdout.splitlines()
    pairs = sum(line.startswith(("OK ", "FAIL ")) for line in lines)
    problems = [line for line in lines if line.startswith("FAIL ")]
    if proc.returncode and not problems:
        problems = [line for line in proc.stderr.splitlines() if line.strip()][-2:]
        if not problems:
            problems = [f"subprocess exited {proc.returncode}"]
    return result(f"legacy verifier exit {proc.returncode}; {pairs} pairs tested", problems)
