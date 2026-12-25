"""Run frozen source-constraint checks and aggregate three DLLens output observations."""

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import inspect
import io
import json
from pathlib import Path
import sys
import tempfile
import urllib.request
import zipfile

import numpy as np
import yaml

from freeze_craft_and_replay import ROOT, OUT, PACKAGE, digest, encode, experiment, read
from report_frozen_craft_experiment import ports, unpack

DEST = OUT / "local-baselines"
DEPS = ROOT / "research-data/2026-10-11/frozen-dependencies"
COMMIT = "fb49c2169779053edf8b6f80c81fc043aa06f804"


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode(obj))


def verified_schemas(apis):
    tree = read(DEPS / "docter-tree.json")
    expected = {r["path"]: r["sha"] for r in tree["tree"]}
    cache = Path(tempfile.gettempdir()) / "cosmit-docter-fb49c216.zip"
    if not cache.exists():
        urllib.request.urlretrieve(f"https://codeload.github.com/lin-tan/DocTer/zip/{COMMIT}", cache)
    schemas = {}
    aliases = defaultdict(list)
    with zipfile.ZipFile(cache) as archive:
        for name in archive.namelist():
            path = name.partition("/")[2]
            if not path.startswith(("constraints_extracted/pytorch1.5/", "constraints_extracted/tensorflow2.1/")) or not path.endswith(".yaml"):
                continue
            payload = archive.read(name)
            git_blob = hashlib.sha1(f"blob {len(payload)}\0".encode()+payload).hexdigest()
            if git_blob != expected[path]:
                raise ValueError(f"DocTer schema differs from pinned tree: {path}")
            schema = yaml.safe_load(payload)
            title = schema.get("title")
            names = [title, *(schema.get("aliases") or [])]
            if not apis.intersection(names):
                continue
            ref = {"file": path, "sha256": digest(payload), "schema": schema}
            dest = DEST / "docter-schemas" / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(payload)
            if title in apis:
                schemas[title] = ref
            for alias in names[1:]:
                aliases[alias].append(ref)
    for api in apis - schemas.keys():
        if len(aliases[api]) == 1:
            schemas[api] = aliases[api][0]
    return schemas


def literal(value):
    if isinstance(value, dict) and "tensor" in value:
        return {"kind": "tensor", "dtype": value["dtype"].removeprefix("torch."), "shape":value["shape"]}
    return {"kind": "list" if isinstance(value,list) else "scalar", "value": value}


def source_arguments(api, source, frozen, array_file):
    if api.startswith("torch."):
        if frozen.get("call_args"):
            raise ValueError("positional/variadic source requires signature registration")
        return {k:literal(v) for k,v in frozen["call_kwargs"].items()}
    import tensorflow as tf
    tree = ast.parse(source)
    call, = [s.value for s in tree.body if isinstance(s, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == "result" for t in s.targets)]
    if ast.unparse(call.func) != api:
        raise ValueError("source is not a direct API call")
    function = tf
    for part in api.split(".")[1:]:
        function = getattr(function,part)
    with np.load(io.BytesIO(array_file),allow_pickle=False) as arrays:
        def parse(node):
            if isinstance(node,ast.Call) and ast.unparse(node.func)=="tf.convert_to_tensor":
                sub, = node.args
                if not isinstance(sub,ast.Subscript) or ast.unparse(sub.value)!="_arrays":
                    raise ValueError("unrecognized tensor binding")
                dtype, = [ast.unparse(k.value).removeprefix("tf.") for k in node.keywords if k.arg=="dtype"]
                return {"kind":"tensor","shape":list(arrays[ast.literal_eval(sub.slice)].shape),"dtype":dtype}
            if isinstance(node,(ast.List,ast.Tuple)):
                return {"kind":"list" if isinstance(node,ast.List) else "tuple","value":[
                    v.get("value",v) for v in (parse(child) for child in node.elts)]}
            if isinstance(node,ast.Attribute) and ast.unparse(node).startswith("tf."):
                return {"kind":"dtype","value":ast.unparse(node)}
            return literal(ast.literal_eval(node))
        return dict(inspect.signature(function).bind(*[parse(a) for a in call.args],
                          **{k.arg:parse(k.value) for k in call.keywords}).arguments)


def doc_check(api, ref, source, frozen, arrays):
    if ref is None:
        return {"state":"undetermined","reason":"no-matching-pinned-schema"}
    schema = ref["schema"]
    info = {"schema_api":schema["title"],"schema_file":ref["file"],"schema_sha256":ref["sha256"]}
    try:
        args = source_arguments(api,source,frozen,arrays)
        optional = schema.get("inputs",{}).get("optional",[])
        args = {k:v for k,v in args.items() if not(k in optional and v.get("kind")=="scalar" and v.get("value") is None)}
        schema_args = set(optional) | set(schema.get("inputs",{}).get("required",[])) | set(schema.get("constraints") or {})
        if set(args)-schema_args:
            raise ValueError("argument names outside historical signature: "+str(sorted(set(args)-schema_args)))
        report = ports.check_docter(schema,args)
        for check in report["checks"]:
            name, field = check["parameter"], check["field"]
            arg = args.get(name,{})
            if field=="ndim" and arg.get("kind")=="tensor":
                allowed = schema["constraints"][name][field]
                if isinstance(allowed,list) and all(str(x).isdigit() for x in allowed):
                    check["result"] = len(arg["shape"]) in [int(x) for x in allowed]
            if field=="enum" and arg.get("kind")=="tensor":
                check["result"] = None
        checks = [c["result"] for c in report["checks"]]
        state = "violated" if False in checks else "undetermined" if not checks or None in checks else "satisfied"
        return {**info,**report,"state":state}
    except (ValueError,TypeError,KeyError,AttributeError) as error:
        return {**info,"state":"undetermined","reason":str(error)}


def run_docter():
    with zipfile.ZipFile(PACKAGE) as archive:
        load = lambda name: json.loads(archive.read(name))
        rows = load("paired-unified/manifest.json")["candidates"]
        schemas = verified_schemas({r["source_api"] for r in rows})
        reports = []
        for r in rows:
            case = load(r["case"])
            item, = load(r["inputs"]["path"])
            args = item["arguments"]
            folder = Path(case["programs"]["source"]["path"]).parent
            arrays = archive.read((folder/"source.npz").as_posix()) if r["source_api"].startswith("tf.") else None
            report = doc_check(r["source_api"],schemas.get(r["source_api"]),archive.read(case["programs"]["source"]["path"]).decode(),
                               load(args["frozen_invocation"]["path"]),arrays)
            reports.append({"candidate_id":r["candidate_id"],"source_api":r["source_api"],"cohort":r["cohort"],**report})
    save(DEST/"docter.json",{"package_sha256":digest(PACKAGE.read_bytes()),"docter_commit":COMMIT,"results":reports})


def aggregate():
    ports.LOCK = DEPS/"sources.relocated.lock.json"
    compare = ports.dllens_comparator(np)
    package_hash = digest(PACKAGE.read_bytes())
    first = read(OUT/"dllens-output-baseline.json")
    docter = read(DEST/"docter.json")
    assert first["package_sha256"] == docter["package_sha256"] == package_hash
    rows = {x["candidate_id"]:{**x,"observations":[x["state"]]} for x in first["results"]}
    for n in (2,3):
        folder = DEST/f"repeat-{n}"
        run = read(folder/"summary.json")
        assert run["package_sha256"] == package_hash and set(rows)=={r["candidate_id"] for r in run["results"]}
        for rec in run["results"]:
            cid = rec["candidate_id"]
            base = folder/cid if cid.startswith("paired-") else folder/"review-runs"/cid/cid
            try:
                state = "agree" if compare(unpack(base/"source"),unpack(base/"target")) else "differ"
            except (OSError,ValueError,TypeError):
                state = "unavailable"
            rows[cid]["observations"].append(state)
    counts = defaultdict(lambda:defaultdict(Counter))
    assert len(rows) == len(docter["results"]) == len({r["candidate_id"] for r in docter["results"]}) == 468
    for doc in docter["results"]:
        row=rows[doc["candidate_id"]]
        obs=row["observations"]
        row["dllens"] = obs[0] if len(set(obs))==1 and obs[0]!="unavailable" else "undetermined"
        del row["state"]
        row["docter"] = doc["state"]
        for method in ("dllens","docter"):
            counts[row["cohort"]][method][row[method]]+=1
    save(DEST/"results.json",{"package_sha256":package_hash,"counts":counts,"model_calls":0,"results":list(rows.values())})
    lines = ["# CRAFT 冻结包本地基线结果", "",
             "| 数据来源 | 候选数 | DLLens 一致 | 差异 | 未决 | DocTer 满足 | 违反 | 未决 |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    totals = Counter()
    for cohort, label in [("paired-independent-craft-sources","独立程序受控配对"),
                          ("recovered-dllens-mirrorfuzz-review","恢复的 DLLens / MirrorFuzz 程序")]:
        dllens = counts[cohort]["dllens"]
        docter_counts = counts[cohort]["docter"]
        values = [sum(dllens.values()), dllens["agree"], dllens["differ"], dllens["undetermined"],
                  docter_counts["satisfied"], docter_counts["violated"], docter_counts["undetermined"]]
        assert sum(values[1:4]) == sum(values[4:]) == values[0]
        lines.append("| " + " | ".join(map(str,[label,*values])) + " |")
        totals.update(dict(enumerate(values)))
    lines.append("| 合计 | " + " | ".join(str(totals[i]) for i in range(7)) + " |")
    lines.extend(["", "每组使用一个冻结输入。DLLens 对三次双端执行的输出分别运行同一比较器。三次均一致或均差异时给出相应判定，观察缺失或判定波动时记为未决。",
                  "", "DocTer 核对源调用的实参与历史 API 约束。有明确违反项时记为违反，全部适用检查通过时记为满足，缺少匹配约束或检查无法完成时记为未决。",
                  "", "results.json 给出逐组判定和三次 DLLens 观察，docter.json 给出逐参数检查结果。两项均未调用模型。"])
    (DEST/"REPORT.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(json.dumps(counts))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=("docter","repeat-2","repeat-3","aggregate"))
    stage=parser.parse_args().stage
    if stage=="docter":
        run_docter()
    elif stage=="aggregate":
        aggregate()
    else:
        path=DEST/stage
        path.mkdir(parents=True,exist_ok=False)
        with tempfile.TemporaryDirectory() as work, zipfile.ZipFile(PACKAGE) as archive:
            archive.extractall(work)
            experiment(Path(work),path)
