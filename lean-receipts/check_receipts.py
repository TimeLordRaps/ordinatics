"""Regenerate and kernel-check positive and intentionally false receipts."""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIN = "56a005855ea17e0b0958f73ec801ae140b0a1679"
CASES = {"hole": "nestedSample1", "value": "nestedIdentity", "sign": "lateSignSign",
         "part": "nestedPart", "guards": "nestedRaw"}

def run(args, cwd, env=None):
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=180)

def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--mathlib", type=Path, required=True)
    cli.add_argument("--ordinatics-src", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--positive-only", action="store_true")
    a = cli.parse_args()
    mathlib, output = a.mathlib.resolve(), a.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    commit = run(["git", "rev-parse", "HEAD"], mathlib).stdout.strip()
    if commit != PIN:
        raise SystemExit("Mathlib checkout does not match the pinned commit")
    version = run(["lake", "env", "lean", "--version"], mathlib)
    if version.returncode or "version 4.35.0" not in version.stdout:
        raise SystemExit(f"Expected Lean 4.35.0, got {version.stdout} {version.stderr}")
    env = dict(os.environ)
    env["PYTHONPATH"] = str(a.ordinatics_src.resolve()) + os.pathsep + env.get("PYTHONPATH", "")
    core = "\n\n".join((ROOT / f).read_text(encoding="utf-8-sig")
                       for f in ("HyperrealBridge.lean", "ReceiptProofPart.lean"))
    entries = {"positive": None} if a.positive_only else {"positive": None, **CASES}
    for name, desired_failure in entries.items():
        generated = output / f"{name}-fixtures.lean"
        cmd = [sys.executable, str(ROOT / "emit_receipts.py"), str(generated)]
        if desired_failure:
            cmd += ["--tamper", name]
        subprocess.run(cmd, env=env, check=True, timeout=90)
        joined = core + "\n\n" + generated.read_text(encoding="utf-8")
        lean_file = output / f"{name}-review.lean"
        lean_file.write_bytes(joined.encode("utf-8"))
        result = run(["lake", "env", "lean", str(lean_file), "-DwarningAsError=true"], mathlib)
        log = result.stdout + result.stderr
        (output / f"{name}.txt").write_bytes(log.encode("utf-8"))
        if desired_failure is None:
            axiom_reports = re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", log)
            reviewed = {n.rsplit(".", 1)[-1] for n, _ in axiom_reports}
            required = {"expression_sampling", "nestedSample1", "nestedPart", "positivePoleUnbounded"}
            allowed = {"propext", "Classical.choice", "Quot.sound"}
            unexpected = {a.strip() for _, raw in axiom_reports for a in raw.split(",")
                          if a.strip()} - allowed
            if result.returncode != 0 or not required <= reviewed or unexpected:
                raise SystemExit("Positive Lean check failed; see positive.txt")
        else:
            lines = joined.splitlines()
            expected_start = next(i for i, line in enumerate(lines, 1)
                                  if line.startswith(f"theorem {desired_failure} "))
            end = next((i for i in range(expected_start+1,len(lines)+1)
                        if not lines[i-1].strip()), len(lines)+1)
            errors = [int(n) for n in re.findall(r"\.lean:(\d+):\d+: error", log)]
            if result.returncode == 0 or not errors or any(
                not expected_start <= n < end for n in errors
            ):
                raise SystemExit(f"{name}: rejection was missing or in the wrong theorem; see {name}.txt")
        print(f"{name}: {'certificate accepted' if desired_failure is None else 'forgery rejected in '+desired_failure}",
              flush=True)

if __name__ == "__main__":
    main()
