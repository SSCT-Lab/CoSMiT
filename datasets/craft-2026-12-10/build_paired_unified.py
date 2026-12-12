"""Pair existing CRAFT source programs on a shared, unchanged anchor fixture."""

import ast
from collections import Counter, defaultdict
import csv
import io
from pathlib import Path
import subprocess

from build_unified_tests import ROOT, file_reference, inspect_checks, read, write


PACKAGE = ROOT / "paired-unified"
CRAFT = Path(r"F:\codes\python\craft")


def rule(torch_api, tf_api, slots, controls=()):
    return (torch_api, tf_api, slots, controls)


UNARY = (
    "abs acos acosh asin asinh atan atanh ceil cos cosh digamma erf erfc exp expm1 floor "
    "lgamma log log1p reciprocal round rsqrt sigmoid sign sin sinh sqrt square tan tanh"
).split()
BINARY = {
    "div": "divide", "eq": "equal", "floor_divide": "floordiv", "remainder": "floormod",
    "gt": "greater", "ge": "greater_equal", "le": "less_equal", "lt": "less",
    "ne": "not_equal", "maximum": "maximum", "minimum": "minimum", "pow": "pow", "sub": "subtract",
}
AXIS = (("dim", "axis", None),)
REDUCTION = AXIS + (("keepdim", "keepdims", False),)
RULES = [
    *(rule("torch." + api, "tf.math." + api, 1) for api in UNARY),
    *(rule("torch." + pt, "tf.math." + tf, 2) for pt, tf in BINARY.items()),
    *(rule("torch." + pt, "tf.linalg." + tf, 1) for pt, tf in {
        "det": "det", "inverse": "inv", "matrix_exp": "expm", "slogdet": "slogdet",
    }.items()),
    *(rule("torch.nn.functional." + api, "tf.nn." + api, 1) for api in
      ("elu", "relu", "relu6", "selu", "softplus", "softsign")),
    *(rule("torch.nn.functional." + api, "tf.nn." + api, 1, AXIS) for api in
      ("softmax", "log_softmax")),
    rule("torch.neg", "tf.math.negative", 1),
    rule("torch.sgn", "tf.math.sign", 1),
    rule("torch.nn.functional.softplus", "tf.math.softplus", 1),
    rule("torch.nn.functional.leaky_relu", "tf.nn.leaky_relu", 1, (("negative_slope", "alpha", 0.01),)),
    rule("torch.logcumsumexp", "tf.math.cumulative_logsumexp", 1, AXIS),
    rule("torch.reshape", "tf.reshape", 1, (("shape", "shape", None),)),
    rule("torch.roll", "tf.roll", 1, (("shifts", "shift", None), ("dims", "axis", None))),
    rule("torch.cat", "tf.concat", "list", (("dim", "axis", 0),)),
    rule("torch.stack", "tf.stack", "list", (("dim", "axis", 0),)),
    rule("torch.amax", "tf.math.reduce_max", 1, REDUCTION),
    rule("torch.amin", "tf.math.reduce_min", 1, REDUCTION),
    rule("torch.mean", "tf.math.reduce_mean", 1, REDUCTION),
    rule("torch.argmax", "tf.math.argmax", 1, AXIS),
    rule("torch.argmin", "tf.math.argmin", 1, AXIS),
    rule("torch.tensordot", "tf.tensordot", 2, (("dims", "axes", None),)),
    rule("torch.where", "tf.where", 3),
]

TORCH_SLOTS = {
    "pow": ("input", "exponent"), "where": ("condition", "input", "other"),
    "tensordot": ("a", "b"), "cat": ("tensors",), "stack": ("tensors",),
}
TF_SLOTS = {
    "concat": ("values",), "stack": ("values",), "tensordot": ("a", "b"),
    "where": ("condition", "x", "y"),
}


def tf_signature(path, api):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    call, = [
        node.value for node in tree.body if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "result" for t in node.targets)
    ]
    if not isinstance(call, ast.Call) or ast.unparse(call.func) != api or any(k.arg is None for k in call.keywords):
        raise ValueError("non-direct TensorFlow invocation")

    def decode(node):
        if isinstance(node, (ast.List, ast.Tuple)):
            return [decode(child) for child in node.elts]
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "tf.convert_to_tensor":
            array, = node.args
            if not isinstance(array, ast.Subscript) or ast.unparse(array.value) != "_arrays":
                raise ValueError("unsupported TensorFlow array binding")
            dtype, = [ast.unparse(k.value).removeprefix("tf.") for k in node.keywords if k.arg == "dtype"]
            return {"tensor": ast.literal_eval(array.slice), "dtype": dtype}
        if isinstance(node, ast.Attribute) and ast.unparse(node).startswith("tf."):
            return ast.unparse(node)
        return ast.literal_eval(node)

    return [decode(x) for x in call.args], {k.arg: decode(k.value) for k in call.keywords}


def torch_signature(path, meta, api):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    function, = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "call"]
    returns = [node.value for node in ast.walk(function) if isinstance(node, ast.Return)]
    if (meta["module"] or len(returns) != 1 or not isinstance(returns[0], ast.Call)
            or ast.unparse(returns[0].func) != api):
        raise ValueError("non-direct PyTorch invocation")
    return meta["call_args"], meta["call_kwargs"]


def unpack(row, args, kwargs, mapping):
    pt = row["source"]["framework"] == "pytorch"
    api = row["source_api"].split(".")[-1]
    _, _, slots, controls = mapping
    number = 1 if slots == "list" else slots
    defaults = ("input", "other") if pt else ("x", "y")
    names = (TORCH_SLOTS if pt else TF_SLOTS).get(api, defaults)[:number]
    kw = dict(kwargs)
    if not pt:
        for alias in ("input", "features", "logits"):
            if names[0] in ("x", "values") and alias in kw and names[0] not in kw:
                kw[names[0]] = kw.pop(alias)
    positional = iter(args)
    missing = object()

    def pop_arg(name, default=missing):
        value = next(positional, missing)
        if value is not missing:
            if name in kw:
                raise ValueError("ambiguous argument binding")
            return value
        if name in kw:
            return kw.pop(name)
        if default is missing:
            raise ValueError(f"missing {name}")
        return default

    vals = [pop_arg(name) for name in names]
    tensors = vals[0] if slots == "list" else vals
    if not isinstance(tensors, list) or not tensors or not all(
        isinstance(v, dict) and "tensor" in v and "dtype" in v and not v.get("requires_grad") for v in tensors
    ):
        raise ValueError("tensor arity, scalar or gradient mode requires manual adaptation")
    if len({tensor["tensor"] for tensor in tensors}) != len(tensors):
        raise ValueError("repeated tensor bindings require manual adaptation")
    values = [pop_arg(p if pt else t, 0.2 if not pt and api == "leaky_relu" and t == "alpha" else default)
              for p, t, default in controls]
    if next(positional, missing) is not missing:
        raise ValueError("extra positional operation arguments")
    ignored = {"name": None, "_stacklevel": 3, "out": None, "dtype": None, "inplace": False,
               "reverse": False, "exclusive": False, "beta": 1,
               "rounding_mode": None, "alpha": 1, "decimals": 0, "output_type": "tf.int64"}
    for name, value in kw.items():
        if name not in ignored or (name != "_stacklevel" and value != ignored[name]):
            raise ValueError(f"unmatched operation argument {name}={value}")
    if api in {"argmax", "argmin", "softmax", "log_softmax", "roll", "reshape", "cumulative_logsumexp",
               "logcumsumexp", "tensordot"} and any(x is None for x in values):
        raise ValueError("axis defaults require an explicit correspondence")
    return tensors, values


def hints(cases, commit):
    paths = ["component/data/pt_tf_mapping_mul.csv", "tf_pt_test/data/tf_pt_mapping_validated.csv"]
    aliases = {row["source_api"] for row in cases}
    leads = defaultdict(set)
    approved = {(p, t) for p, t, _, _ in RULES}
    semantics = {tf.split(".")[-1]: tf for _, tf in approved if tf.startswith("tf.math.")}
    for path in paths:
        data = subprocess.check_output(["git", "-C", str(CRAFT), "show", f"{commit}:{path}"])
        for row in csv.DictReader(io.StringIO(data.decode("utf-8-sig"))):
            pt, tf = row["pytorch-api"], row["tensorflow-api"]
            if tf.count(".") == 1 and tf not in aliases:
                tf = semantics.get(tf.split(".")[-1], tf)
            if pt in aliases and tf in aliases:
                leads[pt].add(tf)
                leads[tf].add(pt)
    return leads, paths


def main():
    cases = read(ROOT / "candidates.json")
    original = {row["case_id"]: row for row in cases}
    grouped = defaultdict(list)
    for row in cases:
        grouped[row["source_api"]].append(row)
    commit = read(ROOT / "manifest.json")["source_commit"]
    leads, lead_paths = hints(cases, commit)
    planned = {}
    inventory = {}
    for row in cases:
        cid, api = row["case_id"], row["source_api"]
        inventory[cid] = {"source_case_id": cid, "source_api": api, "direction": row["direction"],
                          "program": row["source"], "upstream_commit": commit,
                          "upstream_mapping_leads": sorted(leads[api]), "approved_api_candidates": [],
                          "blocked_reasons": [], "pair_id": None}
    for mapping in RULES:
        pt, tf, tensor_args, control_specs = mapping
        if not grouped[pt] or not grouped[tf]:
            continue
        compatible = defaultdict(list)
        for api, counterpart in ((pt, tf), (tf, pt)):
            for row in grouped[api]:
                cid = row["case_id"]
                record = inventory[cid]
                record["approved_api_candidates"].append(counterpart)
                path = ROOT / row["source"]["code_path"]
                metameta = read(path.parent / "frozen_case.json")
                try:
                    args = (torch_signature(path, metameta, api) if api == pt else tf_signature(path, api))
                    slots, options = unpack(row, *args, mapping)
                except (ValueError, SyntaxError, KeyError, TypeError) as error:
                    record["blocked_reasons"].append(f"{counterpart}: {error}")
                    continue
                compatible[api].append((cid, slots, options))
        for api, counterpart in ((pt, tf), (tf, pt)):
            for cid, slots, options in compatible[api]:
                if cid in planned:
                    continue
                choices = [
                    (peer, target_slots, controls) for peer, target_slots, controls in compatible[counterpart]
                    if len(slots) == len(target_slots)
                    and all(a == b or (a is not None and b is not None) for a, b in zip(options, controls))
                ]
                if api == "tf.math.sign" and pt == "torch.sign" and any("complex" in s["dtype"] for s in slots):
                    inventory[cid]["blocked_reasons"].append("torch.sign: complex input requires torch.sgn")
                    continue
                if not choices:
                    inventory[cid]["blocked_reasons"].append(f"{counterpart}: no compatible argument profile")
                    continue
                dtype_names = lambda seq: [s["dtype"].removeprefix("torch.") for s in seq]
                peer, target_slots, peer_controls = min(
                    choices, key=lambda x: (options != x[2], dtype_names(slots) != dtype_names(x[1]), x[0])
                )
                src, dst = original[cid]["source"], original[peer]["source"]
                source_file, target_file = ROOT / src["code_path"], ROOT / dst["code_path"]
                pair_id = "paired-" + cid
                source_npz = source_file.parent / ("inputs.npz" if api == pt else "source.npz")
                refs = {"source": file_reference(source_file), "target": file_reference(target_file)}
                for role, code in (("source", src), ("target", dst)):
                    if refs[role]["sha256"] != code["code_sha256"]:
                        raise ValueError(f"Changed upstream code: {refs[role]['path']}")
                record = {
                    "candidate_id": pair_id, "source_case_id": cid, "counterpart_case_id": peer,
                    "source_api": api, "target_api": counterpart, "direction": original[cid]["direction"],
                    "origin": "paired-independent-craft-sources", "programs": refs, "upstream_commit": commit,
                    "source_checks": inspect_checks(source_file), "target_checks": inspect_checks(target_file),
                    "reference_labels": {"behavior": None, "intent": None}, "input_count": 1,
                    "intent_status": "source-test-obligations-not-registered",
                }
                setting = {
                    "input_index": 0, "arguments": {
                        "frozen_arrays": file_reference(source_npz),
                        "frozen_invocation": file_reference(source_file.parent / "frozen_case.json"),
                        "dtypes": dtype_names(slots), "control_values": options,
                        "slots": {"source": [s["tensor"] for s in slots],
                                  "target": [s["tensor"] for s in target_slots]},
                    },
                    "changes": ["Bind both native programs to the original source arrays and declared source dtypes.",
                                "Keep each program's operation, flags and literal parameters."],
                    "oracle_settings": {"purpose": "positional numeric diagnosis", "atol": 1e-5, "rtol": 1e-5},
                }
                _, target_kwargs = (tf_signature(target_file, counterpart) if counterpart == tf else
                                    torch_signature(target_file, read(target_file.parent / "frozen_case.json"), counterpart))
                # Preserve the source operation parameters. Only registered corresponding
                # literal parameters on the target can be rebound to the same logical value.
                updates = []
                for index, ((pt_name, tf_name, _), old, new) in enumerate(zip(control_specs, peer_controls, options)):
                    if old == new:
                        continue
                    target_name = tf_name if counterpart == tf else pt_name
                    updates.append({"name": target_name, "old": old, "new": new,
                                    "position": (1 if tensor_args == "list" else tensor_args) + index,
                                    "originally_keyword": target_name in target_kwargs})
                if updates:
                    setting["arguments"]["target_control_overrides"] = updates
                    setting["changes"][1] = "Rebind only the recorded corresponding target parameters."
                planned[cid] = pair_id
                inventory[cid]["pair_id"] = pair_id
                folder = PACKAGE / "candidates" / pair_id
                write(folder / "case.json", record)
                write(folder / "inputs.json", [setting])
    for item in inventory.values():
        item["status"] = (
            "paired-runtime-pending" if item["pair_id"] else
            "parameter-adaptation-needed" if item["approved_api_candidates"] else
            "upstream-api-lead-unverified" if item["upstream_mapping_leads"] else "no-pair-in-current-mapping"
        )
    write(PACKAGE / "source-inventory.json", list(inventory.values()))
    write(PACKAGE / "protocol.json", {
        "version": "craft-paired-unified-v1", "path_base": "CRAFT dataset root",
        "upstream_commit": commit, "mapping_lead_sources": lead_paths,
        "controlled_pairing_rule": "explicit API correspondence and same tensor arity; align registered literal controls",
        "input_selection": "one upstream source case per directional pair; no numeric output used to choose peers",
        "execution_contract": "paired_runtime.py dispatches original programs on the same array keys and declared input dtypes",
        "numeric_reference_policy": "source output measured on frozen input; target output stays in execution records",
        "evaluation": "behavior diagnostic; test intent and formal gold require independent evidence",
    })
    supplemental = read(ROOT / "unified-tests/manifest.json")["candidates"]
    entries = [{"candidate_id": pid, "cohort": "paired-independent-craft-sources",
                "case": f"paired-unified/candidates/{pid}/case.json"} for pid in planned.values()]
    entries.extend({"candidate_id": cid, "cohort": "recovered-dllens-mirrorfuzz-review",
                    "case": f"unified-tests/candidates/{cid}/case.json"} for cid in supplemental)
    write(PACKAGE / "manifest.json", {
        "source_inventory_count": len(inventory), "candidate_count": len(entries), "candidates": entries,
        "new_pairs_prepared": len(planned), "recovered_review_pairs": len(supplemental),
        "source_inventory_status": dict(Counter(x["status"] for x in inventory.values())),
    })
    print("Planned", len(planned), "pairs over", len(inventory), "source cases", flush=True)


if __name__ == "__main__":
    main()
