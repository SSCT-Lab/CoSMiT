"""Replay TensorFlow public forward assertions on frozen native CRAFT pairs."""
import ast
from collections import Counter
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import tensorflow as tf
import torch

import run_craft_ablation_pilot as pilot
from freeze_craft_and_replay import ROOT, OUT, PACKAGE, read, digest

DEST = OUT / "ablation-tf-matrix-activation"
FILES = {
    "det": "linalg/determinant_op_test", "inv": "linalg/matrix_inverse_op_test",
    "expm": "linalg/matrix_exponential_op_test", "selu": "nn_ops/relu_op_test",
    "leaky_relu": "nn_ops/relu_op_test", "softsign": "nn_ops/softsign_op_test",
    "softmax": "nn_ops/softmax_op_test", "log_softmax": "nn_ops/softmax_op_test",
}
HELPERS = {"np_expm", "_npSelu", "_npLeakyRelu", "_npSoftsign", "_npSoftmax"}
checker = tf.test.TestCase()


def public_sources():
    checkout = ROOT.parent / "frameworks/tensorflow"
    commit = subprocess.check_output(["git", "-C", checkout, "rev-parse", "HEAD"], text=True).strip()
    refs, helpers = {}, {}
    for name in sorted(set(FILES.values())):
        path = "tensorflow/python/kernel_tests/" + name + ".py"
        data = subprocess.check_output(["git", "-C", checkout, "show", f"{commit}:{path}"])
        (DEST / Path(path).name).write_bytes(data)
        refs[name] = {"commit": commit, "path": path, "sha256": digest(data)}
        methods = [f for f in ast.walk(ast.parse(data)) if isinstance(f, ast.FunctionDef) and f.name in HELPERS]
        exec(compile(ast.Module(body=methods, type_ignores=[]), path, "exec"), {"np": np}, helpers)
    return refs, helpers


def public_inputs(name, dtype):
    if name in ("inv", "expm"):
        values = [[[1, 2], [3, 4]], [[1, 3], [3, 5]]]
        return [a + 1j*a if dtype.kind == "c" else a for a in (np.array(v, dtype=dtype) for v in values)]
    if name == "det":
        return [np.array(v, dtype=dtype) for v in ([[2, 3], [3, 4]], [[0, 0], [0, 0]])]
    if name in ("softmax", "log_softmax"):
        values = [[1, 1, 1, 1], [1, 2, 3, 4]]
    else:
        values = np.array([[-9, 7, -5, 3, -1], [1, -3, 5, -7, 9]])
        if name != "softsign":
            values = values / 10
    a = np.array(values, dtype=dtype)
    return [a, np.flip(a, axis=-1).copy()]


def check(case, x, value, helpers):
    name = case["operation"]
    axis = case["controls"].get("axis", -1)
    try:
        if name == "inv":
            identity = np.broadcast_to(np.eye(x.shape[-1], dtype=x.dtype), x.shape)
            checker.assertAllCloseAccordingToType(identity, value @ x, atol=.001, half_atol=.1)
            checker.assertEqual(x.shape, value.shape)
        elif name == "expm":
            expected = np.empty_like(x)
            if x.size:
                for idx in np.ndindex(x.shape[:-2]):
                    expected[idx] = helpers["np_expm"](x[idx])
            checker.assertAllClose(expected, value, atol=.001, rtol=.001)
        elif name == "det":
            expected = np.linalg.det(x).astype(x.dtype)
            checker.assertAllClose(expected, value, atol=5e-5)
        else:
            if name in ("softmax", "log_softmax"):
                expected = helpers["_npSoftmax"](None, x, dim=axis, log=name=="log_softmax")
                if name == "softmax":
                    sums = value.sum(axis=axis)
                    checker.assertAllCloseAccordingToType(np.ones(sums.shape), sums)
            elif name == "leaky_relu":
                expected = helpers["_npLeakyRelu"](None, x, case["controls"].get("alpha", .2))
            else:
                if name == "softsign" and case["declared_dtype"] == "bfloat16":
                    x = x.astype(tf.bfloat16.as_numpy_dtype)
                expected = helpers[{"softsign":"_npSoftsign", "selu":"_npSelu"}[name]](None, x)
            if name == "softsign":
                tol = .01 if case["declared_dtype"] == "bfloat16" else 1e-6
                checker.assertAllClose(expected.astype(np.float32) if tol == .01 else expected, value, rtol=tol, atol=tol)
            else:
                checker.assertAllCloseAccordingToType(expected, value)
            checker.assertEqual(expected.shape, value.shape)
    except AssertionError:
        return ["public-forward-assertion"]
    return []


def main():
    DEST.mkdir(exist_ok=True)
    refs, helpers = public_sources()
    cases, excluded, results = [], [], []
    with zipfile.ZipFile(PACKAGE) as archive, tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        archive.extractall(base)
        sys.path[:0] = [str(base), str(base/"runtime/upstream"), str(ROOT/"benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search
        for r in read(OUT/"eligibility-screen/candidates.json"):
            name = r["source_api"].split(".")[-1]
            if (not r["source_api"].startswith(("tf.linalg.", "tf.nn.")) or name not in FILES
                    or r["verified_campaign"] not in (None, DEST.name) or not r["cohort"].startswith("paired")):
                continue
            cid = r["candidate"]
            item, = read(base/r["input_manifest"])
            x = pilot.load_base(base, item)
            controls = {k:v for k,v in r["binding"].items() if not isinstance(v, dict)}
            probes = []
            seen = {pilot.array_hash(x)}
            for a in public_inputs(name, x.dtype):
                if pilot.array_hash(a) in seen:
                    continue
                seen.add(pilot.array_hash(a))
                path = Path("probes")/cid/f"{len(probes)+1}.npz"
                (DEST/path).parent.mkdir(parents=True, exist_ok=True)
                np.savez_compressed(DEST/path, **{item["arguments"]["slots"]["source"][0]:a})
                probes.append({"index":len(probes)+1, "path":path.as_posix(), "sha256":digest((DEST/path).read_bytes())})
            c = dict(candidate_id=cid, case=r["frozen_case"], operation=name, source_api=r["source_api"],
                     declared_dtype=item["arguments"]["dtypes"][0], controls=controls, direction=r["direction"], base_inputs={"path":r["input_manifest"]},
                     probes=probes, source_check=dict(atol=None, rtol=None, require_dtype=False))
            try:
                def observe(*args):
                    value = invoke(*args)
                    if getattr(value, "dtype", None) == torch.bfloat16:
                        return value.float()
                    if getattr(value, "dtype", None) == tf.bfloat16:
                        return tf.cast(value, tf.float32)
                    return value
                rec = pilot.execute(base,c,observe,{"pytorch":torch,"tensorflow":tf},reference=lambda c,x:None,
                                    probe_root=DEST,source_assertion=lambda c,x,v:check(c,x,v,helpers))
            except (ValueError, IndexError, TypeError) as error:
                excluded.append(dict(candidate_id=cid,reason=str(error)))
                continue
            if not probes or any(y["source_error"] or y["source_reference_failures"] or y["target_error"]
                                 for obs in rec for y in obs["repeats"]):
                excluded.append(dict(candidate_id=cid,reason="source check or binding failed", observations=rec))
                continue
            cases.append(c)
            results.append(dict(candidate_id=cid, observations=rec, variants=pilot.evaluate_variants(rec, search)))
    pilot.write(DEST/"manifest.json",dict(cases=cases, excluded=excluded, sources=refs,
                adaptation="Frozen base and controls; typed public matrix inputs or public activation pattern and its column reversal. CPU forward checks."))
    counts = {k:dict(Counter(r["variants"][k]["verdict"] for r in results)) for k in results[0]["variants"]}
    pilot.write(DEST/"results.json",dict(counts=counts, results=results))
    print(len(cases),len(excluded),counts)


if __name__ == "__main__":
    main()
