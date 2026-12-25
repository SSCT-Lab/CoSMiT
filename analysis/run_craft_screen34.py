"""Replay the preselected 34 screened candidates using dense CPU forward branches."""
import ast
from collections import Counter
import json
import math
from pathlib import Path
import sys
import tempfile
import zipfile

import numpy as np
import tensorflow as tf
import torch

import run_craft_ablation_pilot as pilot
from freeze_craft_and_replay import OUT, PACKAGE, ROOT, digest, read

DEST = OUT / "ablation-screen34"
OPS = {name: getattr(np, name) for name in ("cosh", "log", "log1p", "sqrt", "sign", "square")}
OPS.update(atanh=np.arctanh, erf=np.vectorize(math.erf), erfc=np.vectorize(math.erfc),
           lgamma=np.vectorize(math.lgamma), rsqrt=lambda x: 1.0 / np.sqrt(x),
           sigmoid=lambda x: 1.0 / (1.0 + np.exp(-x)))
OPS.update(acos=np.arccos, acosh=np.arccosh, asin=np.arcsin, asinh=np.arcsinh,
           atan=np.arctan, exp=np.exp, expm1=np.expm1, reciprocal=lambda x: 1.0 / x,
           sinh=np.sinh, tan=np.tan, abs=np.abs, negative=np.negative,
           sign=lambda x: x / np.abs(x) if np.iscomplexobj(x) else np.sign(x))


def in_scope(x, op, variable, dtype):
    if x.dtype.name != dtype or not x.size or not np.isfinite(x).all():
        return "dtype, empty or nonfinite input"
    if variable == "z" and not (x > 0).all():
        return "outside positive public branch"
    if variable == "w" and not (x > 1).all():
        return "outside public branch greater than one"
    if variable == "k" and not (abs(x) < 1).all():
        return "outside open unit interval"
    if variable == "y" and (x == 0).any():
        return "outside nonzero public branch"
    if op == "lgamma" and ((x <= 0) & (x == np.floor(x))).any():
        return "pole outside finite-reference scope"
    with np.errstate(all="ignore"):
        return None if np.isfinite(OPS[op](x)).all() else "nonfinite reference"


def public_fixture(method, branch, api):
    call = next(n for n in ast.walk(method) if isinstance(n, ast.Call) and n.lineno == branch["line"]
                and len(n.args) >= 3 and ast.unparse(n.args[2]) == "math_ops." + api)
    assert ast.unparse(call.args[1]) == branch["oracle_expression"]
    variable = branch["input_expression"]
    env = {"np": np, "__builtins__": {"__import__": __import__}}
    for stmt in method.body:
        if not isinstance(stmt, ast.Assign) or stmt.lineno >= call.lineno:
            continue
        lhs, = stmt.targets
        if not isinstance(lhs, ast.Name) or lhs.id not in {"x",variable}:
            continue
        env[lhs.id] = eval(compile(ast.Expression(stmt.value), "<pinned upstream fixture>", "eval"), env)
    return env[variable]


def main(public_only=False):
    dest = OUT / "ablation-public78" if public_only else DEST
    screen = read(OUT / "eligibility-screen/candidates.json")
    selected = [r for r in screen if r["native_cpu_forward_branch"] and bool(r["donor_leads"]) != public_only
                and r["verified_campaign"] not in {"ablation-pilot", "ablation-unary"} and not r["registered_behavior"]]
    assert len(selected) == len({r["candidate"] for r in selected}) == (78 if public_only else 34)
    if (dest/"results.json").exists():
        raise FileExistsError(dest/"results.json")
    dest.mkdir(exist_ok=True)
    code = (OUT / "ablation-unary/public-source.py").read_bytes()
    cls = next(n for n in ast.parse(code).body if isinstance(n, ast.ClassDef) and n.name == "UnaryOpTest")
    methods = {n.name:n for n in cls.body if isinstance(n, ast.FunctionDef)}
    cases, excluded, results = [], [], []
    with tempfile.TemporaryDirectory() as temp, zipfile.ZipFile(PACKAGE) as archive:
        base = Path(temp)
        archive.extractall(base)
        sys.path[:0] = [str(base), str(base/"runtime/upstream"), str(ROOT/"benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search
        for r in selected:
            cid = r["candidate"]
            branch = r["native_cpu_forward_branch"]
            op = r["source_api"].split(".")[-1]
            item, = read(base/r["input_manifest"])
            dtype, = item["arguments"]["dtypes"]
            slot, = item["arguments"]["slots"]["source"]
            x = pilot.load_base(base,item)
            fixture = public_fixture(methods[branch["branch"]],branch,op)
            reason = in_scope(x,op,branch["input_expression"],dtype)
            if reason:
                excluded.append({"candidate_id":cid,"api":op,"reason":reason})
                continue
            seen = {pilot.array_hash(x)}
            probes = []
            rejected = []
            def add(arr, origin):
                issue = in_scope(arr,op,branch["input_expression"],dtype)
                key = pilot.array_hash(arr)
                if issue or key in seen:
                    rejected.append({"origin":origin,"reason":issue or "duplicate actual tensor"})
                    return
                seen.add(key)
                i = len(probes)+1
                path = Path("probes")/cid/f"{i}.npz"
                (dest/path).parent.mkdir(parents=True,exist_ok=True)
                np.savez_compressed(dest/path, **{slot:arr})
                probes.append({"index":i,"origin":origin,"path":path.as_posix(),"sha256":digest((dest/path).read_bytes())})
            for donor in r["donor_leads"]:
                path = ROOT/donor["file"]
                assert digest(path.read_bytes()) == donor["archive_sha256"]
                with np.load(path,allow_pickle=False) as arr:
                    add(arr[slot],donor["source_case"])
            add(fixture,"public-test/"+branch["branch"]+"/"+branch["input_expression"])
            if not probes:
                excluded.append({"candidate_id":cid,"api":op,"reason":"no distinct eligible probe","rejections":rejected})
                continue
            assert dtype in {"float32","float64","complex64","int32"}
            cases.append({"candidate_id":cid,"source_api":r["source_api"],"operation":op,"direction":r["direction"],
                          "case":r["frozen_case"],"base_inputs":{"path":r["input_manifest"]},"source_branch":branch,
                          "source_check":{"atol":1e-6,"rtol":1e-6,"require_dtype":False},"probes":probes,"rejected":rejected})
        pilot.write(dest/"manifest.json",{"cases":cases,"excluded":excluded,"public_source_sha256":digest(code),
                    "public_reference":read(OUT/"ablation-unary/manifest.json")["public_reference"]})
        for case in cases:
            records = pilot.execute(base,case,invoke,{"tensorflow":tf,"pytorch":torch},
                                    reference=lambda c,x: OPS[c["operation"]](x),probe_root=dest)
            results.append({"candidate_id":case["candidate_id"],"observations":records,"variants":pilot.evaluate_variants(records,search)})
    counts={k:dict(Counter(r["variants"][k]["verdict"] for r in results)) for k in results[0]["variants"]}
    summary={"counts":counts,"admitted":len(cases),"excluded":len(excluded),"probes":sum(len(c["probes"]) for c in cases),
             "paired_executions":sum(len(o["repeats"]) for r in results for o in r["observations"]),
             "source_failed_or_execution_error":sum(bool(rep["source_reference_failures"] or rep["source_error"] or rep["target_error"]) for r in results for o in r["observations"] for rep in o["repeats"])}
    pilot.write(dest/"results.json",{"summary":summary,"results":results})
    print(json.dumps(summary))
    print(Counter(r["reason"] for r in excluded))
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--public-only", action="store_true")
    main(parser.parse_args().public_only)
