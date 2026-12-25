"""Adapt the TensorFlow binary comparison and broadcasting assertions to frozen pairs."""
from collections import Counter
import ast
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import tensorflow as tf
import torch

import run_craft_ablation_pilot as pilot
from freeze_craft_and_replay import OUT, PACKAGE, ROOT, digest, read

DEST = OUT / "ablation-comparisons"
OPS = {"tf.math." + name: getattr(np, name) for name in ("less", "less_equal", "greater", "greater_equal", "equal")}


def main():
    DEST.mkdir(exist_ok=False)
    commit = read(pilot.DEST / "manifest.json")["public_tests"]["tf-reductions.py"]["commit"]
    path = "tensorflow/python/kernel_tests/math_ops/cwise_ops_binary_test.py"
    code = subprocess.check_output(["git","-C",str(ROOT.parent/"frameworks/tensorflow"),"show",commit+":"+path])
    (DEST/"public-source.py").write_bytes(code)
    method = next(n for n in ast.walk(ast.parse(code)) if isinstance(n,ast.FunctionDef) and n.name=="testTensorCompareTensor")
    authorized = {"float16","float32","float64","int32","int64"}
    cases, excluded, results = [], [], []
    with tempfile.TemporaryDirectory() as temp, zipfile.ZipFile(PACKAGE) as archive:
        base = Path(temp)
        archive.extractall(base)
        sys.path[:0] = [str(base),str(base/"runtime/upstream"),str(ROOT/"benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search
        for r in read(base/"paired-unified/manifest.json")["candidates"]:
            if r["source_api"] not in OPS or not r["cohort"].startswith("paired-"):
                continue
            cid,api = r["candidate_id"],r["source_api"]
            item, = read(base/r["inputs"]["path"])
            args = item["arguments"]
            values = pilot.load_base(base,item)
            dtype = args["dtypes"][0]
            if dtype not in authorized or args["dtypes"] != [dtype,dtype] or any(a.dtype.name!=dtype for a in values):
                excluded.append({"candidate_id":cid,"reason":"outside selected real dtype branch"})
                continue
            np.broadcast_shapes(*(a.shape for a in values))
            probes = []
            seen = {tuple(pilot.array_hash(a) for a in values)}
            for xs,ys in [((1,3,2),(1,3,2)),((1,3,2),(2,)),((2,0,5),(2,0,1))]:
                arrays = [np.linspace(start,end,int(np.prod(shape))).astype(dtype).reshape(shape)
                          for start,end,shape in [(-15,15,xs),(20,-10,ys)]]
                key = tuple(pilot.array_hash(a) for a in arrays)
                if key in seen:
                    continue
                seen.add(key)
                index = len(probes)+1
                filename = Path("probes")/cid/f"{index}.npz"
                (DEST/filename).parent.mkdir(parents=True,exist_ok=True)
                np.savez_compressed(DEST/filename,**dict(zip(args["slots"]["source"],arrays,strict=True)))
                probes.append({"index":index,"path":filename.as_posix(),"sha256":digest((DEST/filename).read_bytes()),"shapes":[xs,ys]})
            cases.append({"candidate_id":cid,"source_api":api,"direction":r["direction"],"case":r["case"],
                          "base_inputs":r["inputs"],"probes":probes,"dtype":dtype,"public_test_line":method.lineno,
                          "source_check":{"atol":0,"rtol":0,"require_dtype":False}})
        pilot.write(DEST/"manifest.json",{"cases":cases,"excluded":excluded,"public_reference":f"https://github.com/tensorflow/tensorflow/blob/{commit}/{path}",
                                         "scope":"CPU adaptation of dense tensor comparison, NumPy values, shape, and broadcasting"})
        for case in cases:
            records = pilot.execute(base,case,invoke,{"tensorflow":tf,"pytorch":torch},
                                    reference=lambda c,xy: OPS[c["source_api"]](*xy),probe_root=DEST)
            results.append({"candidate_id":case["candidate_id"],"observations":records,"variants":pilot.evaluate_variants(records,search)})
    counts={k:dict(Counter(r["variants"][k]["verdict"] for r in results)) for k in results[0]["variants"]}
    pilot.write(DEST/"results.json",{"counts":counts,"results":results})
    print(len(cases),len(excluded),counts)

if __name__ == "__main__":
    main()
