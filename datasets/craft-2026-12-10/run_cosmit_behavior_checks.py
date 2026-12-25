"""Certify registered stride and in-place obligations on original frozen inputs."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time

from build_unified_tests import PACKAGE, RESULTS, ROOT, file_reference, read, write
from review_output_differences import observer_environment
from run_cosmit_pilot import verify

sys.path.insert(0, str(ROOT.parents[1] / "src"))
from cosmit.engine.certification import Candidate, Observation, Property, certify, evaluate
import cosmit.engine.certification as certification


STRIDE = "requested-stride"
INPLACE = "input-mutation-and-return-identity"
WORKER = ROOT / "review_output_differences.py"
REGISTRATION = PACKAGE / "behavior-obligations-reviewed.json"


def clause_value(record, clause):
    if clause == STRIDE:
        return record["observed_stride"]
    return [record["input_changed"], record["result_is_input"]]


def runtime_observation(case_id, source_api, side, dest, env):
    """Re-execute a frozen program and record only its public structure/state."""
    dest.mkdir(parents=True)
    try:
        process = subprocess.run(
            [sys.executable, str(WORKER), "--observe", side],
            input=json.dumps({case_id: source_api}).encode("utf-8"),
            capture_output=True, env=env, timeout=60,
        )
    except subprocess.TimeoutExpired as error:
        (dest / "stdout.txt").write_bytes(error.stdout or b"")
        (dest / "stderr.txt").write_bytes(error.stderr or b"")
        raise RuntimeError("observer-timeout") from error
    (dest / "stdout.txt").write_bytes(process.stdout)
    (dest / "stderr.txt").write_bytes(process.stderr)
    if process.returncode:
        raise RuntimeError(f"observer-exit-{process.returncode}")
    record = json.loads(process.stdout)[case_id]
    write(dest / "observation.json", record)
    return record


def run_case(registration, output, env):
    case_id = registration["candidate_id"]
    folder = PACKAGE / "candidates" / case_id
    case = read(folder / "case.json")
    item, = read(folder / "inputs.json")
    definitions = [key for key in (STRIDE, INPLACE) if key in registration["checks"]]
    clause, = definitions
    if (case["direction"] != "pytorch-to-tensorflow" or registration["source_api"] != case["source_api"]
            or registration["input_index"] != item["input_index"]):
        raise ValueError(f"Unexpected registration for {case_id}")
    frozen = verify(item["arguments"]["frozen_invocation"])
    for reference in [*item["arguments"]["fixture_arrays"], *case["programs"].values()]:
        verify(reference)
    kwargs = read(frozen)["call_kwargs"]
    if clause == INPLACE and not kwargs["inplace"]:
        raise ValueError(f"In-place observer requires inplace=True: {case_id}")
    expected = kwargs["stride"] if clause == STRIDE else [True, True]
    probe = {
        "input_index": item["input_index"],
        "frozen_invocation": item["arguments"]["frozen_invocation"],
        "fixture_arrays": item["arguments"]["fixture_arrays"],
    }
    side_runs = Counter()
    records = {"source": [], "target": []}

    def observer(side):
        def execute(_probe):
            side_runs[side] += 1
            dest = output / case_id / f"pair-{side_runs[side]}" / side
            try:
                record = runtime_observation(case_id, case["source_api"], side, dest, env)
                records[side].append(record)
                value = clause_value(record, clause)
                if side == "source" and value != expected:
                    return Observation(error="source-does-not-satisfy-registered-clause", infrastructure_error=True)
                return Observation(value=value)
            except (RuntimeError, OSError, ValueError, KeyError) as error:
                write(dest / "observer-error.json", {"error": str(error)})
                return Observation(error="observer-failure", infrastructure_error=True)
        return execute

    precondition = lambda supplied: supplied == probe
    origin = f"upstream review package/{case['generator']}"
    target_hash = case["programs"]["target"]["sha256"]
    prop = Property(f"fixed-input/{clause}", clause, "value", precondition, observer("source"))
    candidate = Candidate(case_id, observer("target"), origin, target_hash, "registered-target-operation")
    result = certify(prop, candidate, [probe], budget=3, confirmations=2)

    def metadata(side):
        def execute(_probe):
            rows = records[side]
            if len(rows) != side_runs[side]:
                return Observation(error="metadata-observation-missing", infrastructure_error=True)
            first = [(row["dtype_name"], row["shape"]) for row in rows]
            if not first or any(row != first[0] for row in first[1:]):
                return Observation(error="metadata-not-stable", infrastructure_error=True)
            dtype, shape = first[0]
            return Observation(dtype=dtype, shape=tuple(shape))
        return execute

    # Use the same live observations for controls, without counting extra executions.
    metadata_candidate = Candidate(case_id, metadata("target"), origin, target_hash, candidate.target_binding)
    metadata_checks = {}
    for key in ("shape", "dtype"):
        control = Property(f"fixed-input/control-{key}", f"return-{key}", key, precondition, metadata("source"))
        metadata_checks[key] = evaluate(control, metadata_candidate, probe)
    result.update(
        source_api=case["source_api"], source_case_id=case["source_case_id"],
        generator=case["generator"], direction=case["direction"], side_runs=dict(side_runs),
        expected_source_value=expected, metadata_checks=metadata_checks,
        evidence_scope="manually registered API behavior on the frozen input",
        intent_state="undetermined",
    )
    write(output / case_id / "result.json", result)
    print(case_id, result["evidence_state"], result["failed_clause"], flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RESULTS / "cosmit-behavior-checks")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    registrations = [
        case for case in read(REGISTRATION)["cases"]
        if STRIDE in case["checks"] or INPLACE in case["checks"]
    ]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    env = observer_environment()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(lambda case: run_case(case, output, env), registrations))
    elapsed = time.perf_counter() - start
    write(output / "summary.json", {
        "selection": "previously reviewed stride and in-place differences; diagnostic verification",
        "candidate_count": len(results),
        "distinct_source_fixtures": len({result["source_case_id"] for result in results}),
        "evidence_counts": dict(Counter(result["evidence_state"] for result in results)),
        "failed_clause_counts": dict(Counter(r["failed_clause"] for r in results if r["failed_clause"])),
        "metadata_checks": {
            key: dict(Counter(r["metadata_checks"][key]["outcome"] for r in results))
            for key in ("shape", "dtype")
        },
        "pair_executions": sum(result["executions"] for result in results),
        "side_executions": sum(sum(result["side_runs"].values()) for result in results),
        "wall_seconds_including_worker_startup": elapsed,
        "model_calls": 0,
        "registration": file_reference(REGISTRATION),
        "observer": file_reference(WORKER),
        "engine_sha256": sha256(Path(certification.__file__).read_bytes()).hexdigest(),
        "results": [f"{row['candidate_id']}/result.json" for row in results],
    })


if __name__ == "__main__":
    main()
