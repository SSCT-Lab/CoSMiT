"""Seal the audited CRAFT replay cohort and run a fresh fixed-input comparison."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/craft-2026-12-10"
PACKAGE = ROOT / "datasets/craft-frozen-2026-12-10-v1.zip"
OUT = ROOT / "research-data/2026-12-10/craft-frozen-v1"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def encode(value):
    return json.dumps(value, indent=2, ensure_ascii=False).encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def references(value):
    if isinstance(value, list):
        for item in value:
            yield from references(item)
    if isinstance(value, dict):
        if "path" in value and "sha256" in value:
            yield value
        for item in value.values():
            yield from references(item)


def freeze():
    ready = read(DATA / "paired-unified/execution-ready.json")
    rows = ready["candidates"]
    previous = read(DATA / "SHA256.json")
    ids = [row["candidate_id"] for row in rows]
    if len(ids) != len(set(ids)) or len(ids) != 468:
        raise ValueError("Unexpected or repeated candidate IDs")
    inputs = set()
    for row in rows:
        case = read(DATA / row["case"])
        item, = read(DATA / row["inputs"]["path"])
        if (case["candidate_id"] != row["candidate_id"] or case["source_case_id"] != row["source_case_id"]
                or row["runtime_status"] != "both-executed" or item["input_index"] != 0):
            raise ValueError(row["candidate_id"])
        for ref in references([case, row, item, {"path": row["case"], "sha256": row["case_sha256"]}]):
            path = ref["path"]
            if ref["sha256"] != previous[path]:
                raise ValueError(f"Inconsistent reference: {path}")
            inputs.add(path)
        for program in case["programs"].values():
            inputs.update(p.relative_to(DATA).as_posix() for p in (DATA / program["path"]).parent.iterdir()
                          if p.is_file() and p.name in {"source.py","target.py","source.npz","inputs.npz","frozen_case.json","frozen_inputs.npz"})
    inputs.update(p.relative_to(DATA).as_posix() for p in (DATA / "runtime/upstream").rglob("*.py"))
    inputs.update(["build_unified_tests.py","build_paired_unified.py","paired_runtime.py","replay_unified_case.py",
                   "review_output_differences.py","paired-unified/execution-ready.json","paired-unified/protocol.json",
                   "unified-tests/behavior-obligations-reviewed.json","paired-unified/source-inventory.json"])
    checksums = {}
    with tempfile.TemporaryDirectory(dir=PACKAGE.parent) as work:
        tmp = Path(work) / PACKAGE.name
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as archive:
            for path in sorted(inputs):
                payload = (DATA / path).read_bytes()
                checksums[path] = digest(payload)
                if checksums[path] != previous[path]:
                    raise ValueError(f"Changed file: {path}")
                archive.writestr(path, payload)
            manifest = {"version":"craft-frozen-2026-12-10-v1","candidate_count":len(rows),
                        "candidates":rows,"distinct_source_fixtures":len({r["source_case_id"] for r in rows}),
                        "scope":"one fixed input per pair; forward replay; no independent gold",
                        "cohorts":dict(Counter(r["cohort"] for r in rows))}
            payload = encode(manifest)
            archive.writestr("paired-unified/manifest.json",payload)
            checksums["paired-unified/manifest.json"] = digest(payload)
            archive.writestr("SHA256.json",encode(checksums))
        tmp.rename(PACKAGE)


def experiment(data, out):
    sys.path.insert(0,str(data))
    from build_unified_tests import compare_output_files
    from paired_runtime import run_framework
    from replay_unified_case import replay_review_case, load_evaluation_case
    rows = read(data / "paired-unified/execution-ready.json")["candidates"]
    paired = [r["candidate_id"] for r in rows if r["cohort"]=="paired-independent-craft-sources"]
    reviewed = [r["candidate_id"] for r in rows if r["candidate_id"] not in set(paired)]
    (out / "worker-plan.json").write_bytes(encode(paired))
    for fw in ("pytorch","tensorflow"):
        if run_framework(fw,out):
            raise RuntimeError(fw)

    def run_review(cid):
        _, case, item = load_evaluation_case(cid)
        replay_review_case(case,item,out / "review-runs" / cid)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(run_review,reviewed))
    results = []
    grouped = defaultdict(Counter)
    for row in rows:
        cid = row["candidate_id"]
        base = out / cid if cid in paired else out / "review-runs" / cid / cid
        record = {"candidate_id":cid,"cohort":row["cohort"],"direction":row["direction"],"source_api":row["source_api"]}
        try:
            for side in ("source","target"):
                if not read(base / side / "trace.json")["executed"]:
                    raise ValueError(side + " execution failed")
            source = base / "source/outputs.npz"
            diag = compare_output_files(source,base / "target/outputs.npz")
            reference = compare_output_files(data / row["source_reference"]["arrays"]["path"],source)
            record.update(source_reproduces_frozen_output=reference["agrees"], diagnostic=diag,
                          state="agree" if diag["agrees"] else "differ")
        except (OSError, ValueError, KeyError) as error:
            record.update(state="unavailable", error=str(error))
        grouped[row["cohort"]][record["state"]]+=1
        results.append(record)
    result = {"package_sha256":digest(PACKAGE.read_bytes()), "fresh_native_pairs":len(results),
              "cohort_results":dict(grouped),"model_calls":0,"results":results}
    (out / "summary.json").write_bytes(encode(result))
    print(result["cohort_results"],flush=True)


if __name__=="__main__":
    if not PACKAGE.exists():
        freeze()
    OUT.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="craft-frozen-") as work:
        data = Path(work)
        with zipfile.ZipFile(PACKAGE) as archive:
            checks = json.loads(archive.read("SHA256.json"))
            for name, expected in checks.items():
                if digest(archive.read(name)) != expected:
                    raise ValueError(name)
            archive.extractall(data)
        experiment(data,OUT)
