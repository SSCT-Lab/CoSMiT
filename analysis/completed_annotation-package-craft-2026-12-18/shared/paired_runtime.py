"""Execute both existing programs with the same frozen input bindings."""

import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import importlib.metadata
from pathlib import Path
import runpy
import subprocess
import sys
import time

import numpy as np

from build_paired_unified import PACKAGE
from build_unified_tests import ROOT, file_reference, read, write
from review_output_differences import observer_environment
from experiments.code.shared.numeric_oracle import compare_output_files, save_outputs


def resolve(ref):
    path = ROOT / ref["path"]
    if file_reference(path) != ref:
        raise ValueError(f"Changed material: {path}")
    return path


def load_case(candidate_id):
    folder = PACKAGE / "candidates" / candidate_id
    item, = read(folder / "inputs.json")
    return read(folder / "case.json"), item


class FrozenBinding(ast.NodeTransformer):
    """Replace only tensor-loading expressions. Preserve the API call and its options."""

    def visit_Call(self, node):
        if ast.unparse(node.func) == "tf.convert_to_tensor":
            return ast.copy_location(ast.Subscript(
                value=ast.Name(id="_bound", ctx=ast.Load()),
                slice=node.args[0].slice,
                ctx=ast.Load(),
            ), node)
        return self.generic_visit(node)


def literal(value):
    return ast.parse(repr(value), mode="eval").body


def rebound_torch(path, updates):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    call, = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "call"]
    assigns = {
        node.targets[0].id: node.value for node in call.body
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
    }
    args, kwargs = assigns["args"], assigns["kwargs"]
    for update in updates:
        name, position, value = update["name"], update["position"], literal(update["new"])
        keys = [ast.literal_eval(key) for key in kwargs.keys]
        if name in keys:
            kwargs.values[keys.index(name)] = value
        elif position < len(args.elts):
            args.elts[position] = value
        else:
            kwargs.keys.append(ast.Constant(name))
            kwargs.values.append(value)
    namespace = {"__name__": "__paired__", "__file__": str(path)}
    exec(compile(ast.fix_missing_locations(tree), str(path), "exec"), namespace)
    return namespace["call"]


def rebound_tf(call, updates):
    for update in updates:
        name, position, value = update["name"], update["position"], literal(update["new"])
        keyword = next((kw for kw in call.keywords if kw.arg == name), None)
        if keyword is not None:
            keyword.value = value
        elif position < len(call.args):
            call.args[position] = value
        else:
            call.keywords.append(ast.keyword(arg=name, value=value))
    return FrozenBinding().visit(call)


def invoke(case, item, side, framework, runtime):
    arguments = item["arguments"]
    code_path = resolve(case["programs"][side])
    with np.load(resolve(arguments["frozen_arrays"]), allow_pickle=False) as archive:
        arrays = [archive[key] for key in arguments["slots"]["source"]]
    dtypes = arguments["dtypes"]
    names = arguments["slots"][side]
    updates = arguments.get("target_control_overrides", []) if side == "target" else []
    seed = read(resolve(arguments["frozen_invocation"])).get("seed", 0)
    np.random.seed(seed)
    if framework == "pytorch":
        runtime.manual_seed(seed)
        tensors = {name: runtime.tensor(value.copy(), dtype=getattr(runtime, dtype))
                   for name, value, dtype in zip(names, arrays, dtypes)}
        call = rebound_torch(code_path, updates) if updates else runpy.run_path(str(code_path))["call"]
        return call(tensors)
    runtime.random.set_seed(seed)
    bound = {}
    for name, value, dtype in zip(names, arrays, dtypes):
        declared = runtime.dtypes.as_dtype(dtype)
        if dtype == "bfloat16":
            bound[name] = runtime.cast(runtime.convert_to_tensor(value.astype(np.float32)), declared)
        else:
            bound[name] = runtime.convert_to_tensor(value.copy(), dtype=declared)
    tree = ast.parse(code_path.read_text(encoding="utf-8"))
    assignment, = [node for node in tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "result" for t in node.targets)]
    program = ast.fix_missing_locations(ast.Expression(rebound_tf(assignment.value, updates)))
    return eval(compile(program, str(code_path), "eval"), {"tf": runtime, "_bound": bound})


def run_worker(framework, output):
    if framework == "pytorch":
        import torch as runtime
        runtime.set_num_threads(1)
        runtime.set_num_interop_threads(1)
    else:
        import tensorflow as runtime
        runtime.config.set_visible_devices([], "GPU")
        runtime.config.threading.set_inter_op_parallelism_threads(1)
        runtime.config.threading.set_intra_op_parallelism_threads(1)
    worker_plan = read(output / "worker-plan.json")
    for cid in worker_plan:
        case, item = load_case(cid)
        side = "source" if case["direction"].startswith(framework + "-to-") else "target"
        destination = output / cid / side
        trace = destination / "trace.json"
        if trace.exists():
            continue
        destination.mkdir(parents=True, exist_ok=True)
        started = time.perf_counter()
        report = {"case_id": cid, "framework": framework, "side": side, "executed": False,
                  "framework_version": runtime.__version__}
        try:
            result = invoke(case, item, side, framework, runtime)
            save_outputs(destination / "outputs.npz", result)
            report["executed"] = True
            report["output_structure"] = type(result).__name__
        except Exception as error:
            report["error"] = f"{type(error).__name__}: {error}"[:1500]
        report["seconds"] = time.perf_counter() - started
        write(trace, report)


def run_framework(framework, output):
    env = observer_environment()
    with (output / f"{framework}.log").open("wb") as log:
        return subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--worker", framework, "--output", str(output)],
            env=env, stdout=log, stderr=subprocess.STDOUT, timeout=900, check=False,
        ).returncode


def collect(output, plan):
    results = []
    for cid in plan:
        case, item = load_case(cid)
        record = {"candidate_id": cid, "source_case_id": case["source_case_id"],
                  "source_api": case["source_api"], "target_api": case["target_api"],
                  "direction": case["direction"], "source_executed": False, "target_executed": False}
        folder = output / cid
        for side in ("source", "target"):
            path = folder / side / "trace.json"
            trace = read(path) if path.exists() else {"executed": False, "error": "missing worker record"}
            record[f"{side}_executed"] = trace["executed"]
            if not trace["executed"]:
                record[f"{side}_error"] = trace.get("error")
        if record["source_executed"] and record["target_executed"]:
            source = folder / "source"
            target = folder / "target"
            try:
                oracle = item["oracle_settings"]
                record["numeric_diagnostic"] = compare_output_files(
                    source / "outputs.npz", target / "outputs.npz", atol=oracle["atol"], rtol=oracle["rtol"]
                )
                record["output_leaf_locations_match"] = (
                    [x["location"] for x in read(source / "outputs.json")]
                    == [x["location"] for x in read(target / "outputs.json")]
                )
            except (TypeError, ValueError) as error:
                record["numeric_diagnostic_error"] = str(error)
        results.append(record)
    write(output / "summary.json", {
        "candidate_count": len(results),
        "both_executed": sum(row["source_executed"] and row["target_executed"] for row in results),
        "source_failures": sum(not row["source_executed"] for row in results),
        "target_failures": sum(not row["target_executed"] for row in results),
        "numeric_agreement": dict(Counter(
            "agrees" if row["numeric_diagnostic"]["agrees"] else "differs"
            for row in results if "numeric_diagnostic" in row
        )),
        "runtime_versions": {name: importlib.metadata.version(name) for name in ("numpy", "torch", "tensorflow")},
        "model_calls": 0, "results": results,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", choices=("pytorch", "tensorflow"))
    parser.add_argument("--limit", type=int)
    parser.add_argument("--output", type=Path, default=PACKAGE / "validation")
    args = parser.parse_args()
    output = args.output.resolve()
    if args.worker:
        run_worker(args.worker, output)
        return
    entries = read(PACKAGE / "manifest.json")["candidates"]
    plan = [row["candidate_id"] for row in entries if row["cohort"] == "paired-independent-craft-sources"]
    if args.limit is not None:
        plan = plan[:args.limit]
    output.mkdir(parents=True, exist_ok=True)
    previous_plan = output / "worker-plan.json"
    if previous_plan.exists() and read(previous_plan) != plan:
        raise ValueError("Use a separate output directory for a different candidate set")
    write(previous_plan, plan)
    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(lambda fw: run_framework(fw, output), ("pytorch", "tensorflow")))
    collect(output, plan)
    if any(codes):
        raise SystemExit(f"Worker failures: {codes}; inspect execution logs")


if __name__ == "__main__":
    main()
