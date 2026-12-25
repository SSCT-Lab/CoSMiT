"""Adapt TensorFlow array-op forward checks to frozen CRAFT controls and programs."""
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

DEST = OUT / "ablation-tf-array"
FILES = {"tf.roll":"manip_ops_test", "tf.reshape":"reshape_op_test", "tf.concat":"concat_op_test"}


def probe_arrays(api, arrays, seed):
    rng = np.random.RandomState(seed)
    result = []
    for x in arrays:
        if api == "tf.reshape":
            # Preserve the frozen target shape, including zero-volume shapes.
            seq = np.arange(x.size, 0, -1) + seed
            values = seq % 2 if x.dtype.kind == "b" else seq
            values = values.reshape(x.shape if x.size else (0, seed))
        elif x.dtype.kind in "iu":
            values = rng.randint(-100, 100, size=x.shape)
        else:
            values = rng.random_sample(x.shape)
        result.append(values.astype(x.dtype))
    return result


def check(case, x, actual):
    binding = case["controls"]
    if case["source_api"] == "tf.reshape":
        return [] if actual.shape == x.reshape(binding["shape"]).shape else ["shape"]
    if case["source_api"] == "tf.roll":
        expected = np.roll(x, binding["shift"], binding["axis"])
    else:
        expected = np.concatenate(x, axis=binding["axis"])
        if case["dtype"] == "bfloat16":
            expected = expected.astype(tf.bfloat16.as_numpy_dtype).astype(np.float32)
    return [] if np.array_equal(actual, expected) else ["shape-or-element"]


def main():
    DEST.mkdir(exist_ok=True)
    checkout = ROOT.parent / "frameworks/tensorflow"
    commit = subprocess.check_output(["git","-C",checkout,"rev-parse","HEAD"], text=True).strip()
    refs = {}
    for api, name in FILES.items():
        path = f"tensorflow/python/kernel_tests/array_ops/{name}.py"
        source = subprocess.check_output(["git","-C",checkout,"show",f"{commit}:{path}"])
        (DEST / Path(path).name).write_bytes(source)
        refs[api] = dict(commit=commit,path=path,sha256=digest(source))
    cases, results, excluded = [], [], []
    with zipfile.ZipFile(PACKAGE) as archive, tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        archive.extractall(base)
        sys.path[:0] = [str(base), str(base/"runtime/upstream"), str(ROOT/"benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search
        def observe(*args):
            value = invoke(*args)
            if getattr(value, "dtype", None) == torch.bfloat16:
                return value.float()
            if getattr(value, "dtype", None) == tf.bfloat16:
                return tf.cast(value, tf.float32)
            return value
        for row in read(OUT/"eligibility-screen/candidates.json"):
            api = row["source_api"]
            if api not in FILES or not row["cohort"].startswith("paired") or row["verified_campaign"] not in (None, DEST.name):
                continue
            cid = row["candidate"]
            item, = read(base/row["input_manifest"])
            args = item["arguments"]
            x = pilot.load_base(base, item)
            arrays = x if isinstance(x, tuple) else (x,)
            seen = {tuple(map(pilot.array_hash, arrays))}
            probes = []
            for seed in (7, 18):
                values = probe_arrays(api, arrays, seed)
                signature = tuple(map(pilot.array_hash, values))
                if signature in seen:
                    continue
                seen.add(signature)
                path = Path("probes")/cid/f"{seed}.npz"
                (DEST/path).parent.mkdir(parents=True,exist_ok=True)
                np.savez_compressed(DEST/path, **dict(zip(args["slots"]["source"], values, strict=True)))
                probes.append(dict(index=len(probes)+1,seed=seed,path=path.as_posix(),sha256=digest((DEST/path).read_bytes())))
            c = dict(candidate_id=cid,source_api=api,dtype=args["dtypes"][0],case=row["frozen_case"],
                     base_inputs={"path":row["input_manifest"]},direction=row["direction"],probes=probes,
                     controls={k:v for k,v in row["binding"].items() if k in ("shape","axis","shift")},
                     source_check=dict(atol=None,rtol=None,require_dtype=False))
            rec = pilot.execute(base,c,observe,{"pytorch":torch,"tensorflow":tf},reference=lambda c,x:None,
                                probe_root=DEST,source_assertion=check)
            if not probes or any(y["source_error"] or y["target_error"] or y["source_reference_failures"]
                                 for obs in rec for y in obs["repeats"]):
                excluded.append(dict(candidate_id=cid,reason="source check or binding failed",observations=rec))
                continue
            cases.append(c)
            results.append(dict(candidate_id=cid, observations=rec, variants=pilot.evaluate_variants(rec,search)))
    pilot.write(DEST/"manifest.json",dict(cases=cases,excluded=excluded,sources=refs,
        adaptation="CPU forward outputs. Roll: exact numpy roll. Reshape: runtime output shape only, frozen shape argument. Concat: exact contents of all slices. Adapted supplementary arrays use seeded values, including varied integers and zero-volume input shapes."))
    counts = {k:dict(Counter(r["variants"][k]["verdict"] for r in results)) for k in results[0]["variants"]}
    pilot.write(DEST/"results.json",dict(results=results,counts=counts))
    print(len(cases),len(excluded),counts)

if __name__ == "__main__":
    main()
