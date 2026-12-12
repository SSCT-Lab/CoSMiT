"""Common replay entry point for paired and original CRAFT review programs."""

import argparse
import subprocess
import sys
from pathlib import Path

from build_paired_unified import PACKAGE
from build_unified_tests import ROOT, read, write
from paired_runtime import collect, resolve, run_framework
from review_output_differences import observer_environment


def load_evaluation_case(candidate_id):
    manifest = read(PACKAGE / "execution-ready.json")
    entry = next((row for row in manifest["candidates"] if row["candidate_id"] == candidate_id), None)
    if entry is None:
        raise ValueError(f"Candidate is outside the validated replay set: {candidate_id}")
    case = read(resolve({"path": entry["case"], "sha256": entry["case_sha256"]}))
    item, = read(resolve(entry["inputs"]))
    for key, ref in entry["source_reference"].items():
        resolve(ref)
    return entry, case, item


def replay_review_case(case, item, output):
    env = observer_environment()
    upstream = ROOT / "runtime/upstream"
    env["PYTHONPATH"] = str(upstream)
    fixture = resolve(item["arguments"]["frozen_invocation"]).parent
    for ref in item["arguments"]["fixture_arrays"]:
        resolve(ref)
    results = {}
    for side in ("source", "target"):
        program = resolve(case["programs"][side])
        fw = case[f"{side}_framework"]
        dest = output / case["candidate_id"] / side
        dest.mkdir(parents=True)
        cmd = [sys.executable, "-X", "utf8", "-m", case["worker"], "torch" if fw == "torch" else "tf",
               str(program), str(fixture), str(dest), str(item["arguments"]["seed"])]
        with (dest / "worker.log").open("wb") as log:
            proc = subprocess.run(cmd, cwd=upstream, env=env, stdout=log,
                                  stderr=subprocess.STDOUT, timeout=60, check=False)
        trace = dest / "trace.json"
        results[side] = {"executed": proc.returncode == 0 and trace.exists() and read(trace)["executed"],
                         "exit_code": proc.returncode}
    write(output / "summary.json", {"candidate_id": case["candidate_id"], "sides": results, "model_calls": 0})
    return all(row["executed"] for row in results.values())


def replay_case(candidate_id, output):
    entry, case, item = load_evaluation_case(candidate_id)
    output.mkdir(parents=True, exist_ok=False)
    if entry["cohort"] == "recovered-dllens-mirrorfuzz-review":
        return replay_review_case(case, item, output)
    plan = [candidate_id]
    write(output / "worker-plan.json", plan)
    codes = [run_framework(fw, output) for fw in ("pytorch", "tensorflow")]
    collect(output, plan)
    return not any(codes) and read(output / "summary.json")["both_executed"] == 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate_id")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if not replay_case(args.candidate_id, args.output.resolve()):
        raise SystemExit("Both ends did not execute; see replay logs")


if __name__ == "__main__":
    main()
