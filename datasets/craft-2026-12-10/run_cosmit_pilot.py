"""Run CoSMiT certification for a small set of fixed-input forward observations."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

from build_unified_tests import PACKAGE, RESULTS, ROOT, file_reference, read, write

sys.path.insert(0, str(ROOT.parents[1] / "src"))
from cosmit.engine.certification import Candidate, Observation, Property, certify


# One case per direction and generator. Choose finite, single-output forward
# results with a comparable return shape. Skip uninitialized/seeded sampling.
PILOT_CASES = (
    "review-3a25916269f672e8cd2dcd7f",  # DLLens: torch.bucketize
    "review-a158c19cf45b23f3d02f9389",  # MirrorFuzz: torch.logical_and
    "review-e4caa07d1c4636121a16c3df",  # DLLens: tf.linalg.lstsq
    "review-34c41a352677af9dbde88f7a",  # MirrorFuzz: tf.linalg.lstsq
)


def verify(item):
    path = ROOT / item["path"]
    if file_reference(path) != item:
        raise ValueError(f"Changed fixture or program: {path}")
    return path


def run_case(case_id, output):
    package_case = PACKAGE / "candidates" / case_id
    case = read(package_case / "case.json")
    item, = read(package_case / "inputs.json")
    fixture = verify(item["arguments"]["frozen_invocation"]).parent
    for reference in item["arguments"]["fixture_arrays"]:
        verify(reference)
    programs = {side: verify(ref) for side, ref in case["programs"].items()}
    source_reference = verify(item["source_reference"]["arrays"])

    with np.load(source_reference, allow_pickle=False) as arrays:
        reference = arrays["output_0"]
        if arrays.files != ["output_0"] or reference.dtype.kind not in "biuf" or not np.isfinite(reference).all():
            raise ValueError(f"Unsupported source reference for pilot: {case_id}")
        exact = reference.dtype.kind in "biu"

    upstream = ROOT / "runtime/upstream"
    env = os.environ.copy()
    env.update(
        PYTHONPATH=str(upstream), PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8",
        CUDA_VISIBLE_DEVICES="", TF_CPP_MIN_LOG_LEVEL="2", OMP_NUM_THREADS="1",
        TF_ENABLE_ONEDNN_OPTS="0",
    )
    dll = Path(sys.base_prefix) / "Library/bin"
    if dll.exists():
        env["PATH"] = str(dll) + os.pathsep + env.get("PATH", "")
    runs = Counter()

    def observer(side):
        def execute(probe):
            runs[side] += 1
            dest = output / case_id / f"pair-{runs[side]}" / side
            dest.mkdir(parents=True)
            framework = case[f"{side}_framework"]
            cmd = [
                sys.executable, "-X", "utf8", "-m", case["worker"],
                "torch" if framework == "torch" else "tf", str(programs[side]),
                str(fixture), str(dest), str(item["arguments"]["seed"]),
            ]
            try:
                process = subprocess.run(cmd, cwd=upstream, env=env, capture_output=True, timeout=60)
            except subprocess.TimeoutExpired as exc:
                (dest / "stdout.txt").write_bytes(exc.stdout or b"")
                (dest / "stderr.txt").write_bytes(exc.stderr or b"")
                return Observation(error="worker-timeout", infrastructure_error=True)
            (dest / "stdout.txt").write_bytes(process.stdout)
            (dest / "stderr.txt").write_bytes(process.stderr)
            if process.returncode or not (dest / "outputs.npz").exists():
                return Observation(error="worker-or-output-unavailable", infrastructure_error=True)
            with np.load(dest / "outputs.npz", allow_pickle=False) as arrays:
                if arrays.files != ["output_0"]:
                    return Observation(error="unsupported-output-structure", infrastructure_error=True)
                value = arrays["output_0"]
                if value.dtype.kind not in "biuf" or not np.isfinite(value).all():
                    return Observation(error="unsupported-output-values", infrastructure_error=True)
                return Observation(value=value.tolist(), dtype=value.dtype.name, shape=value.shape)
        return execute

    setting = item["oracle_settings"]
    probe = {"input_index": 0, "fixture_sha256": item["arguments"]["frozen_invocation"]["sha256"]}
    prop = Property(
        property_id="fixed-input-forward-value", clause_id="return-value",
        oracle="value", precondition=lambda candidate_input: candidate_input == probe,
        source=observer("source"), atol=0.0 if exact else setting["atol"],
        rtol=0.0 if exact else setting["rtol"],
    )
    candidate = Candidate(
        case_id, observer("target"), f"upstream review package/{case['generator']}",
        case["programs"]["target"]["sha256"], "registered-target-operation",
    )
    result = certify(prop, candidate, [probe], budget=3, confirmations=2)
    return {
        "source_api": case["source_api"], "source_case_id": case["source_case_id"],
        "generator": case["generator"], "direction": case["direction"],
        "tolerance": {"atol": prop.atol, "rtol": prop.rtol}, "side_runs": dict(runs),
        "intent_state": "undetermined", "intent_reason": "source-test-obligations-not-registered",
        "review_note": case["review_note"], **result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RESULTS / "cosmit-pilot")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda cid: run_case(cid, output), PILOT_CASES))
    write(output / "summary.json", {
        "scope": "fixed-input forward return value (shape and values); one fixture per pair",
        "candidate_count": len(results), "selection": "one per direction and generator; single finite real output",
        "evidence_counts": dict(Counter(result["evidence_state"] for result in results)),
        "pair_executions": sum(result["executions"] for result in results),
        "adapter": file_reference(ROOT / "run_cosmit_pilot.py"),
        "model_calls": 0, "results": results,
    })
    for result in results:
        print(result["source_api"], result["generator"], result["evidence_state"], result["executions"])


if __name__ == "__main__":
    main()
