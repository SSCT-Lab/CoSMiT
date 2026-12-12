"""Review the frozen fixtures with output differences using API-specific checks."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

import ml_dtypes
import numpy as np

from build_unified_tests import PACKAGE, RESULTS, ROOT, file_reference, read, write


CASES = ROOT / "local-sources"
REPLAY = ROOT / "execution-recovery-2026-12-10"
AUDIT = RESULTS / "obligation-review"
SOURCES = {
    "torch.empty_strided": ["https://docs.pytorch.org/docs/2.9/generated/torch.empty_strided.html",
                           "https://www.tensorflow.org/api_docs/python/tf/raw_ops/Empty"],
    "torch.nn.functional.dropout": ["https://docs.pytorch.org/docs/2.9/generated/torch.nn.functional.dropout.html",
                                    "https://www.tensorflow.org/api_docs/python/tf/nn/dropout"],
    "tf.linalg.lstsq": ["https://www.tensorflow.org/api_docs/python/tf/linalg/lstsq",
                       "https://docs.pytorch.org/docs/2.9/generated/torch.linalg.lstsq.html"],
    "tf.math.approx_max_k": ["https://www.tensorflow.org/api_docs/python/tf/math/approx_max_k"],
}


def observe(program_id, side, api):
    """The same program and fixture with an extra observer for structure/state."""
    fixture = CASES / program_id
    path = fixture / f"{side}.py"
    spec = read(fixture / "frozen_case.json")
    seed = spec["seed"]
    np.random.seed(seed)
    state = {}
    if side == "source":
        import torch

        torch.set_num_threads(1)
        torch.manual_seed(seed)
        namespace = runpy.run_path(str(path))
        inputs = namespace["load_inputs"](fixture / "inputs.npz")
        snapshots = {key: value.clone() for key, value in inputs.items()}
        result = namespace["call"](inputs)
        if api.endswith("dropout"):
            state = {
                "input_changed": not torch.equal(inputs["v0"], snapshots["v0"]),
                "result_is_input": result is inputs["v0"],
            }
    else:
        import tensorflow as tf

        tf.config.set_visible_devices([], "GPU")
        tf.config.threading.set_inter_op_parallelism_threads(1)
        tf.config.threading.set_intra_op_parallelism_threads(1)
        tf.random.set_seed(seed)
        loaded = {}
        snapshots = {}

        def tensor(key):
            with np.load(fixture / "inputs.npz", allow_pickle=False) as arrays:
                value = arrays[key]
            native = tf.constant(value, dtype=tf.dtypes.as_dtype(spec["tensors"][key]["dtype"]))
            snapshots[key] = native.numpy().copy()
            loaded[key] = native
            return native

        result = runpy.run_path(str(path), run_name="__main__", init_globals={"tensor": tensor, "tf": tf})["result"]
        if api.endswith("dropout"):
            state = {
                "input_changed": not np.array_equal(loaded["v0"].numpy(), snapshots["v0"]),
                "result_is_input": result is loaded["v0"],
            }
    stride = getattr(result, "stride", None)
    return {
        "shape": list(result.shape), "dtype": str(result.dtype),
        "dtype_name": str(result.dtype).removeprefix("torch.") if side == "source" else result.dtype.name,
        "observed_stride": list(stride()) if callable(stride) else None, **state,
    }


def observer_environment():
    env = os.environ.copy()
    env.update(PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", CUDA_VISIBLE_DEVICES="",
               TF_CPP_MIN_LOG_LEVEL="2", TF_ENABLE_ONEDNN_OPTS="0", OMP_NUM_THREADS="1")
    dll = Path(sys.base_prefix) / "Library/bin"
    if dll.exists():
        env["PATH"] = str(dll) + os.pathsep + env.get("PATH", "")
    return env


def observer_results(cases):
    env = observer_environment()
    results = {}
    for side in ("source", "target"):
        process = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--observe", side],
            input=json.dumps(cases), encoding="utf-8", capture_output=True, env=env, timeout=90,
        )
        if process.returncode:
            raise RuntimeError(process.stderr)
        results[side] = json.loads(process.stdout)
    return results


def output_arrays(cid, side):
    with np.load(REPLAY / cid / side / "outputs.npz", allow_pickle=False) as arrays:
        return [arrays[key] for key in arrays.files]


def review_empty(case, observation):
    cid = case["case_id"]
    fixture = CASES / cid
    kwargs = read(fixture / "frozen_case.json")["call_kwargs"]
    trace = read(REPLAY / cid / "target/trace.json")
    source = observation["source"][cid]
    target = observation["target"][cid]
    expected = kwargs["stride"]
    stride_missing = source["observed_stride"] == expected and target["observed_stride"] is None
    return {
        "requested_stride": expected, "source": source, "target": target,
        "source_stride_matches_request": source["observed_stride"] == expected,
        "target_shape_matches_request": target["shape"] == kwargs["size"],
        "target_operations": trace["operations"],
        "positional_output_comparison_sufficient": False,
        "check": "requested-stride",
        "finding": "requested-stride-missing" if stride_missing else "requires-review",
    }


def review_dropout(case, observation):
    cid = case["case_id"]
    fixture = CASES / cid
    kwargs = read(fixture / "frozen_case.json")["call_kwargs"]
    with np.load(fixture / "inputs.npz", allow_pickle=False) as arrays:
        x = arrays["v0"]
    left, = output_arrays(cid, "source")
    right, = output_arrays(cid, "target")
    scale = 1 / (1 - kwargs["p"])

    def distribution(output):
        # A zero input cannot reveal whether its mask was retained.
        nonzero = x != 0
        return {
            "every_element_zero_or_scaled_input": bool(np.all((output == 0) | (output == x * scale))),
            "drop_fraction_among_nonzero_inputs": float(np.mean(output[nonzero] == 0)),
        }

    source = observation["source"][cid]
    target = observation["target"][cid]
    inplace_missing = (kwargs["inplace"] and source["input_changed"] and source["result_is_input"]
                       and not target["input_changed"] and not target["result_is_input"])
    return {
        "p": kwargs["p"], "training": kwargs["training"], "inplace": kwargs["inplace"],
        "mask_disagreement_fraction": float(np.mean(((left == 0) != (right == 0))[x != 0])),
        "source": {**source, **distribution(left)},
        "target": {**target, **distribution(right)},
        "positional_output_comparison_sufficient": False,
        "check": "input-mutation-and-return-identity",
        "finding": "inplace-side-effect-missing" if inplace_missing else "requires-review",
    }


def review_lstsq(case):
    cid = case["case_id"]
    with np.load(CASES / cid / "source.npz", allow_pickle=False) as arrays:
        a = arrays["input_0"].astype(np.float64)
        b = arrays["input_1"].astype(np.float64)
    kwargs = read(CASES / cid / "frozen_case.json")
    xs, = output_arrays(cid, "source")
    xt, = output_arrays(cid, "target")
    reference = np.linalg.solve(a, b)  # These frozen systems are square and full rank.
    condition = np.linalg.cond(a)
    stability_scale = 1 / np.sqrt(np.finfo(xs.dtype).eps)

    def errors(x):
        x = x.astype(np.float64)
        norm = lambda y: np.linalg.norm(y, axis=(-2, -1))
        return {
            "relative_residual": (norm(a @ x - b) / norm(b)).tolist(),
            "relative_solution_error_vs_float64": (norm(x - reference) / norm(reference)).tolist(),
        }

    return {
        "fast": kwargs["fast"], "l2_regularizer": kwargs["l2_regularizer"],
        "condition_numbers": condition.tolist(), "float32_stability_scale": float(stability_scale),
        "ranks": np.linalg.matrix_rank(a).tolist(),
        "max_abs_source_target_difference": float(np.max(np.abs(xs.astype(float) - xt.astype(float)))),
        "source": errors(xs), "target": errors(xt),
        "target_operations": read(REPLAY / cid / "target/trace.json")["operations"],
        "positional_output_comparison_sufficient": False,
        "check": "least-squares-residual-and-float64-reference",
        "finding": "solver-sensitive-numerical-difference" if np.any(condition >= stability_scale) else "requires-review",
    }


def review_topk(case):
    cid = case["case_id"]
    fixture = CASES / cid
    kwargs = read(fixture / "frozen_case.json")
    k = kwargs["k"]
    with np.load(fixture / "source.npz", allow_pickle=False) as arrays:
        x = arrays["input_0"].astype(ml_dtypes.bfloat16).astype(np.float32)
    sv, si = output_arrays(cid, "source")
    tv, ti = output_arrays(cid, "target")
    expected_values = np.sort(x, axis=-1)[:, -k:]

    def check(values, indices):
        in_range = np.all((indices >= 0) & (indices < x.shape[-1]))
        return {
            "shapes": [list(values.shape), list(indices.shape)],
            "indices_in_range": bool(in_range),
            "indices_unique_per_row": all(len(set(row)) == len(row) for row in indices.tolist()),
            "values_match_input_at_indices": bool(in_range and np.array_equal(values, np.take_along_axis(x, indices, axis=-1))),
            "values_match_exact_topk": bool(np.array_equal(np.sort(values, axis=-1), expected_values)),
        }

    source, target = check(sv, si), check(tv, ti)
    tie_compatible = np.array_equal(sv, tv) and all(
        side[key] for side in (source, target)
        for key in ("indices_in_range", "indices_unique_per_row",
                    "values_match_input_at_indices", "values_match_exact_topk")
    )
    return {
        "k": k, "aggregate_to_topk": kwargs["aggregate_to_topk"],
        "source": source, "target": target,
        "value_arrays_identical": bool(np.array_equal(sv, tv)),
        "indices_that_differ": int(np.count_nonzero(si != ti)),
        "rows_with_different_index_sets": sum(set(a) != set(b) for a, b in zip(si.tolist(), ti.tolist())),
        "declared_source_outputs": read(REPLAY / cid / "source/outputs.json"),
        "declared_target_outputs": read(REPLAY / cid / "target/outputs.json"),
        "positional_output_comparison_sufficient": False,
        "check": "topk-value-index-consistency-with-ties",
        "finding": "tie-compatible-indices" if tie_compatible else "requires-review",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observe", choices=("source", "target"))
    args = parser.parse_args()
    if args.observe:
        cases = json.load(sys.stdin)
        print(json.dumps({cid: observe(cid, args.observe, api) for cid, api in cases.items()}))
        return

    differences = {
        row["candidate_id"] for row in read(RESULTS / "output-diagnostics.json")["results"] if not row["agrees"]
    }
    cases = [row for row in read(ROOT / "supplemental-candidates.json") if row["case_id"] in differences]
    observation = observer_results({
        case["case_id"]: case["source_api"] for case in cases if case["direction"] == "pytorch-to-tensorflow"
    })
    checks = {
        "torch.empty_strided": lambda case: review_empty(case, observation),
        "torch.nn.functional.dropout": lambda case: review_dropout(case, observation),
        "tf.linalg.lstsq": review_lstsq,
        "tf.math.approx_max_k": review_topk,
    }
    rows = []
    for case in cases:
        cid, api = case["case_id"], case["source_api"]
        result = checks[api](case)
        rows.append({
            "candidate_id": cid, "source_case_id": case["source_case_id"],
            "source_api": api, "generator": case["generator"],
            "contract_sources": SOURCES[api],
            "programs": {side: file_reference(CASES / cid / f"{side}.py") for side in ("source", "target")},
            "intent_gold": None, "behavior_gold": None, **result,
        })
    write(AUDIT / "obligation-review.json", {
        "reviewed_program_pairs": len(rows),
        "distinct_source_fixtures": len({row["source_case_id"] for row in rows}),
        "fresh_structural_or_state_side_executions": sum(len(cases) for cases in observation.values()),
        "findings": dict(Counter(row["finding"] for row in rows)),
        "scope": "API-derived checks on the original frozen inputs; observed difference subset",
        "results": rows,
    })
    registrations = {
        "torch.empty_strided": {
            "checks": ["shape-and-dtype", "requested-stride"],
            "scope": "The frozen invocation supplies size and stride explicitly. Element values are unspecified.",
        },
        "torch.nn.functional.dropout": {
            "checks": ["shape-and-dtype", "zero-or-scale", "input-mutation-and-return-identity"],
            "scope": "The frozen invocation requests p=0.5, training=True and inplace=True. "
                     "Compare mutation and aliasing separately from sampled values. Drop rate is descriptive for one draw.",
        },
        "tf.linalg.lstsq": {
            "checks": ["shape-and-dtype", "least-squares-residual-and-float64-reference"],
            "scope": "Check the fixed fast=True, l2_regularizer=0 problem. Numerical residual and reference error "
                     "are diagnostics pending a conditioning-aware acceptance criterion.",
        },
        "tf.math.approx_max_k": {
            "checks": ["value-index-consistency", "cardinality-and-return-dtypes"],
            "scope": "With aggregate_to_topk=False the result may include at least k entries. "
                     "Exact tied-index ordering is outside the fixed input check.",
        },
    }
    write(PACKAGE / "behavior-obligations-reviewed.json", {
        "scope": "Checks derived from the source invocation and API contract",
        "selection": "12 cases selected for review after the output diagnostics",
        "cases": [{
            "candidate_id": case["case_id"], "source_api": case["source_api"],
            "input_index": 0, "contract_sources": SOURCES[case["source_api"]],
            **registrations[case["source_api"]],
        } for case in cases],
    })


if __name__ == "__main__":
    main()
