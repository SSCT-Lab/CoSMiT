"""Register public-test obligations and evaluate three variants on 15 CRAFT pairs."""

import copy
from collections import Counter
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np

from freeze_craft_and_replay import OUT, PACKAGE, ROOT, digest, encode, read

DEST = OUT / "ablation-pilot"
REDUCTIONS = {
    "torch.amax": "max", "tf.math.reduce_max": "max",
    "torch.amin": "min", "tf.math.reduce_min": "min",
}
SELU_CASE = "paired-tfpt-2fa3a8aaa0a548f0"
GENERIC = {"rtol": 1e-5, "atol": 1e-7}
PUBLIC = {
    "pt-reductions.py": ("pytorch", "test/test_reductions.py"),
    "tf-reductions.py": ("tensorflow", "tensorflow/python/kernel_tests/math_ops/reduction_ops_test.py"),
    "tf-selu.py": ("tensorflow", "tensorflow/python/kernel_tests/nn_ops/relu_op_test.py"),
    "pt-selu.py": ("pytorch", "test/test_nn.py"),
}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode(value))


def materialize_public_tests():
    output = DEST / "public-tests"
    output.mkdir()
    refs = {}
    for name, (repo, relative_path) in PUBLIC.items():
        checkout = ROOT.parent / "frameworks" / repo
        commit = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", "HEAD"],
                                         text=True).strip()
        # Read the recorded commit so local line-ending settings do not change the evidence.
        source = subprocess.check_output(["git", "-C", str(checkout), "show", f"{commit}:{relative_path}"])
        (output / name).write_bytes(source)
        slug = f"{repo}/{repo}"
        refs[name] = {
            "commit": commit, "path": relative_path, "sha256": digest(source),
            "url": f"https://github.com/{slug}/blob/{commit}/{relative_path}",
        }
    return refs


def load_base(base, case_item):
    ref = case_item["arguments"]["frozen_arrays"]
    path = base / ref["path"]
    if digest(path.read_bytes()) != ref["sha256"]:
        raise ValueError(f"Input checksum differs: {path}")
    keys = case_item["arguments"]["slots"]["source"]
    with np.load(path, allow_pickle=False) as arrays:
        return arrays[keys[0]] if len(keys) == 1 else tuple(arrays[key] for key in keys)


def array_hash(array):
    return digest(encode([str(array.dtype), list(array.shape)]) + array.tobytes())


def domain(array, expected_dtype, axes):
    return (
        str(array.dtype) == expected_dtype and array.size > 0 and array.ndim >= 1
        and all(-array.ndim <= axis < array.ndim for axis in axes) and bool(np.isfinite(array).all())
    )


def prepare(base, manifest):
    selected = [r for r in manifest if r["source_api"] in REDUCTIONS or r["candidate_id"] == SELU_CASE]
    if len(selected) != 15 or any(r["cohort"] != "paired-independent-craft-sources" for r in selected):
        raise ValueError("Unexpected CRAFT pilot cohort")
    inputs = {r["candidate_id"]: read(base / r["inputs"]["path"])[0] for r in selected}
    arrays = {cid: load_base(base, item) for cid, item in inputs.items()}
    items = []
    for row in selected:
        cid = row["candidate_id"]
        case = read(base / row["case"])
        item = inputs[cid]
        dtype, = item["arguments"]["dtypes"]
        x = arrays[cid]
        operation = REDUCTIONS.get(row["source_api"], "selu")
        if operation == "selu":
            axes, keepdims = (), False
            ptest = {"file": "pt-selu.py", "test": "test_nonlinearity_propagate_nan", "applicability": "NaN check, outside finite pilot"}
            ttest = {"file": "tf-selu.py", "test": "SeluTest.testNumbers -> _testSelu -> _npSelu"}
            oracle = {"rtol": 1e-3, "atol": 1e-3, "require_dtype": False}
            # The first probe uses the float16 input of the published testNumbers.
            # The second is the public finite fixture from testNpSelu, adapted to the pilot dtype.
            donor_inputs = [
                ("SeluTest.testNumbers", np.array([[-9, 7, -5, 3, -1], [1, -3, 5, -7, 9]], dtype=dtype)),
                ("SeluTest.testNpSelu cast to pilot dtype", np.array(
                    [[-.9, .7, -.5, .3, -.1], [.1, -.3, .5, -.7, .9]], dtype=dtype)),
            ]
        else:
            axis, keepdims = item["arguments"]["control_values"]
            axes = tuple(axis if isinstance(axis, list) else [axis])
            pt_name = "test_amax" if operation == "max" else "test_amin"
            pt_shape = "test_dim_multi" if len(axes) > 1 else "test_dim_single"
            ptest = {"file": "pt-reductions.py", "test": f"{pt_name} + {pt_shape}{'_keepdim' if keepdims else ''}"}
            if len(axes) > 1:
                ptest["value_reference"] = "test_amin_amax_some_dims"
            ttest = {"file": "tf-reductions.py", "test": f"{operation.title()}ReductionTest._compare and _compareAll"}
            oracle = (
                {"rtol": 0, "atol": 0, "require_dtype": True}
                if row["direction"] == "pytorch-to-tensorflow" else
                {"rtol": 1e-6, "atol": 1e-6, "require_dtype": False}
            )
            donor_inputs = [
                (donor["candidate_id"], arrays[donor["candidate_id"]]) for donor in selected
                if donor["source_api"] in REDUCTIONS and donor["candidate_id"] != cid
            ]
        if not domain(x, dtype, axes):
            raise ValueError(f"Base input outside registered domain: {cid}")
        probes = []
        seen = {array_hash(x)}
        # Order the pool using input metadata only, preferring the base input rank.
        for origin, probe in sorted(donor_inputs, key=lambda d: (d[1].ndim != x.ndim, d[0])):
            if not domain(probe, dtype, axes) or array_hash(probe) in seen:
                continue
            seen.add(array_hash(probe))
            index = len(probes) + 1
            path = Path("probes") / cid / f"{index}.npz"
            (DEST / path).parent.mkdir(parents=True, exist_ok=True)
            source_slot, = item["arguments"]["slots"]["source"]
            np.savez_compressed(DEST / path, **{source_slot: probe})
            probes.append({
                "index": index, "origin": origin, "path": path.as_posix(),
                "sha256": digest((DEST / path).read_bytes()), "shape": list(probe.shape),
            })
            if index == 3:
                break
        items.append({
            "candidate_id": cid, "direction": row["direction"], "source_api": row["source_api"],
            "target_api": case["target_api"], "case": row["case"], "base_inputs": row["inputs"],
            "programs": case["programs"], "operation": operation, "dtype": dtype, "axes": list(axes),
            "keepdims": keepdims, "source_check": oracle, "pytorch_test": ptest, "tensorflow_test": ttest,
            "base_shape": list(x.shape), "probes": probes, "source_fixture": row["source_case_id"],
            "target_original_assertion": "not-present-in-craft-program",
            "oracle_provenance": "controlled adaptation of linked public tests",
        })
    return items


def expected_output(case, x):
    operation = case["operation"]
    if operation == "selu":
        scale = 1.0507009873554804934193349852946
        scale_alpha = 1.7580993408473768599402175208123
        return np.where(x < 0, scale_alpha * (np.exp(x) - 1), scale * x)
    reduce = np.max if operation == "max" else np.min
    return reduce(x, axis=tuple(case["axes"]), keepdims=case["keepdims"])


def clauses(actual, expected, tolerance, require_dtype=False):
    if actual.shape != expected.shape:
        return ["shape"]
    failed = []
    if require_dtype and actual.dtype != expected.dtype:
        failed.append("dtype")
    if not np.allclose(actual, expected, equal_nan=False, **tolerance):
        failed.append("value")
    return failed


def outcome(failures):
    return {"state": "violation" if failures else "pass", "clauses": failures}


def execute(base, case, invoke, runtimes, reference=expected_output, probe_root=None, source_assertion=None):
    original, = read(base / case["base_inputs"]["path"])
    programs = read(base / case["case"])
    probe_refs = [{"index": 0, **original["arguments"]["frozen_arrays"]}]
    for probe in case["probes"]:
        path = Path("pilot-probes") / case["candidate_id"] / Path(probe["path"]).name
        (base / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile((probe_root or DEST) / probe["path"], base / path)
        probe_refs.append({"index": probe["index"], "path": path.as_posix(), "sha256": probe["sha256"]})
    runtime_names = case["direction"].split("-to-")
    records = []
    for ref in probe_refs:
        item = copy.deepcopy(original)
        item["arguments"]["frozen_arrays"] = {k: ref[k] for k in ("path", "sha256")}
        x = load_base(base, item)
        expected = reference(case, x)
        tolerance = {k: case["source_check"][k] for k in ("atol", "rtol")}
        required_dtype = case["source_check"]["require_dtype"]
        repeats = []
        for _ in range(3):
            observed = []
            for side, framework in zip(("source", "target"), runtime_names):
                try:
                    value = invoke(programs, item, side, framework, runtimes[framework])
                    observed.append((np.asarray(value), None))
                except (ValueError, TypeError, RuntimeError, AttributeError, KeyError,
                        runtimes["tensorflow"].errors.OpError) as error:
                    observed.append((None, f"{type(error).__name__}: {error}"[:350]))
            (source, source_error), (target, target_error) = observed
            def check(value):
                if source_assertion is not None:
                    return source_assertion(case, x, value)
                return clauses(value, expected, tolerance, required_dtype)
            source_failures = check(source) if source_error is None else []
            if source_error or target_error or source_failures:
                native = generic = {"state": "undetermined", "clauses": []}
            else:
                native = outcome(check(target))
                generic = outcome(clauses(target, source, GENERIC))
            repeats.append({
                "source": native, "generic": generic, "source_error": source_error,
                "target_error": target_error, "source_reference_failures": source_failures,
                "outputs": [
                    None if value is None else {"shape": list(value.shape), "dtype": str(value.dtype), "sha256": array_hash(value)}
                    for value, _ in observed
                ],
            })
        records.append({"input_index": ref["index"], "stable": repeats[0] == repeats[1] == repeats[2], "repeats": repeats})
    return records


def evaluate_variants(records, search):
    variants = {}
    for name, key, use_probes in (
        ("full", "source", True), ("without-source-obligations", "generic", True),
        ("without-additional-probing", "source", False),
    ):
        base = search(records, [0], key)
        probes = None
        if use_probes and base["witness"] is None and len(records) > 1:
            probes = search(records, range(1, len(records)), key, budget=16)
        combined = base["verdict"]
        if probes and probes["witness"] is not None:
            combined = probes["verdict"]
        elif probes and base["verdict"] != probes["verdict"]:
            combined = "undetermined"
        variants[name] = {"verdict": combined, "base": base, "probes": probes}
    return variants


def main():
    import torch
    import tensorflow as tf

    DEST.mkdir(parents=True, exist_ok=False)
    versions = {"pytorch": torch.__version__, "tensorflow": tf.__version__, "numpy": np.__version__}
    public = materialize_public_tests()
    with tempfile.TemporaryDirectory() as work, zipfile.ZipFile(PACKAGE) as archive:
        base = Path(work)
        archive.extractall(base)
        for path, expected in read(base / "SHA256.json").items():
            if digest((base / path).read_bytes()) != expected:
                raise ValueError(f"Frozen archive contents changed: {path}")
        sys.path[:0] = [str(base), str(base / "runtime/upstream"), str(ROOT / "benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search

        registered = prepare(base, read(base / "paired-unified/manifest.json")["candidates"])
        write(DEST / "manifest.json", {
            "package_sha256": digest(PACKAGE.read_bytes()), "versions": versions,
            "public_tests": public, "generic_tolerances": GENERIC, "supplementary_budget": 16,
            "cases": registered,
        })
        results = []
        runtimes = {"pytorch": torch, "tensorflow": tf}
        for case in registered:
            observations = execute(base, case, invoke, runtimes)
            variants = evaluate_variants(observations, search)
            results.append({"candidate_id": case["candidate_id"], "source_api": case["source_api"],
                            "observations": observations, "variants": variants})
            print(case["source_api"], len(observations) - 1,
                  {name: v["verdict"] for name, v in variants.items()}, flush=True)
        summary = {
            "cases": len(results), "probes": sum(len(row["observations"]) - 1 for row in results),
            "paired_executions": sum(3 * len(row["observations"]) for row in results),
            "counts": {
                key: dict(Counter(row["variants"][key]["verdict"] for row in results))
                for key in results[0]["variants"]
            },
            "source_obligation_failures": sum(
                bool(repeat["source_reference_failures"])
                for row in results for rec in row["observations"] for repeat in rec["repeats"]
            ),
            "results": results,
        }
        write(DEST / "results.json", summary)


if __name__ == "__main__":
    main()
