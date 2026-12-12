"""Extend the frozen pilot to TensorFlow unary CPU forward-value and shape tests."""
import ast
import json
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import tensorflow as tf
import torch

import run_craft_ablation_pilot as pilot
from freeze_craft_and_replay import OUT, PACKAGE, ROOT, digest, read

DEST = OUT / "ablation-unary"
OPERATIONS = {name: getattr(np, name) for name in ("negative", "sin", "cos", "tanh", "abs")}
BRANCHES = {"float16": "Half", "float32": "Float", "float64": "Double",
            "complex64": "Complex64", "complex128": "Complex128"}


def main():
    DEST.mkdir(exist_ok=False)
    public = read(pilot.DEST / "manifest.json")["public_tests"]["tf-reductions.py"]["commit"]
    filename = "tensorflow/python/kernel_tests/math_ops/cwise_ops_unary_test.py"
    code = subprocess.check_output(["git", "-C", str(ROOT.parent / "frameworks/tensorflow"),
                                    "show", f"{public}:{filename}"])
    (DEST / "public-source.py").write_bytes(code)
    cls = next(n for n in ast.parse(code).body if isinstance(n, ast.ClassDef) and n.name == "UnaryOpTest")
    methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
    cases, skipped, results = [], [], []
    with tempfile.TemporaryDirectory() as work, zipfile.ZipFile(PACKAGE) as archive:
        base = Path(work)
        archive.extractall(base)
        sys.path[:0] = [str(base), str(base / "runtime/upstream"), str(ROOT / "benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search
        for row in read(base / "paired-unified/manifest.json")["candidates"]:
            op = row["source_api"].removeprefix("tf.math.")
            if op not in OPERATIONS or not row["cohort"].startswith("paired-"):
                continue
            item, = read(base / row["inputs"]["path"])
            dtype, = item["arguments"]["dtypes"]
            branch = "test" + BRANCHES.get(dtype, "") + "Basic"
            node = methods.get(branch)
            cid = row["candidate_id"]
            x = pilot.load_base(base, item)
            if node is None or not np.isfinite(x).all() or not x.size:
                skipped.append([cid, dtype, "outside selected finite nonempty dtype branches"])
                continue
            expression = f"(x, np.{op}, math_ops.{op})"
            if expression not in ast.unparse(node):
                skipped.append([cid, dtype, "no matching public call on x"])
                continue
            # Reproduce x from the selected public method's first assignment.
            assignment = node.body[0]
            if not isinstance(assignment, ast.Assign) or ast.unparse(assignment.targets[0]) != "x":
                raise ValueError(branch)
            probe = eval(compile(ast.Expression(assignment.value), filename, "eval"), {"np": np, "__builtins__": {}})
            if probe.dtype != x.dtype or pilot.array_hash(x) == pilot.array_hash(probe):
                skipped.append([cid, dtype, "public fixture duplicate or different storage dtype"])
                continue
            path = Path("probes") / f"{cid}.npz"
            (DEST / path).parent.mkdir(exist_ok=True)
            slot, = item["arguments"]["slots"]["source"]
            np.savez_compressed(DEST / path, **{slot: probe})
            tol = 1e-3 if dtype == "float16" else 1e-6
            cases.append({"candidate_id": cid, "source_api": row["source_api"], "direction": row["direction"],
                          "operation": op, "case": row["case"], "base_inputs": row["inputs"],
                          "target_api": read(base / row["case"])["target_api"], "dtype": dtype,
                          "source_test": branch, "public_line": node.lineno,
                          "probe_expression": ast.unparse(assignment.value),
                          "source_check": {"rtol": tol, "atol": tol, "require_dtype": False},
                          "probes": [{"index": 1, "path": path.as_posix(), "sha256": digest((DEST / path).read_bytes())}]})
        pilot.write(DEST / "manifest.json", {"cases": cases, "skipped": skipped, "public_reference":
                   f"https://github.com/tensorflow/tensorflow/blob/{public}/{filename}", "scope": "CPU forward shape and value only"})
        for c in cases:
            records = pilot.execute(base, c, invoke, {"tensorflow": tf, "pytorch": torch},
                                    reference=lambda spec, x: OPERATIONS[spec["operation"]](x), probe_root=DEST)
            results.append({"candidate_id": c["candidate_id"], "observations": records,
                            "variants": pilot.evaluate_variants(records, search)})
    counts = {k: dict(Counter(r["variants"][k]["verdict"] for r in results)) for k in results[0]["variants"]}
    pilot.write(DEST / "results.json", {"counts": counts, "results": results})
    print(len(cases), len(skipped), json.dumps(counts))


if __name__ == "__main__":
    main()
