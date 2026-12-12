"""Observe the caller's out buffer on frozen CRAFT logical binary programs."""
import ast
from collections import Counter
from io import BytesIO
import json
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
import zipfile

import numpy as np
import tensorflow as tf
import torch

import run_craft_ablation_pilot as pilot
from freeze_craft_and_replay import OUT, ROOT, PACKAGE, digest, read

DEST = OUT / "ablation-logical-out"
OPS = {"torch.logical_" + name: getattr(np, "logical_" + name) for name in ("and","or","xor")}


def observation(case, arrays, specs, programs, expected):
    keys = case["roles"]
    source = runpy.run_path(str(programs["source"]))["call"]
    args = {key:torch.tensor(arr.copy(),dtype=getattr(torch,specs[key]["dtype"])) for key,arr in arrays.items()}
    source_out = args[keys["out"]]
    source_value = source(args).numpy()
    seen = []
    def tensor(key):
        result = tf.constant(arrays[key],dtype=tf.dtypes.as_dtype(specs[key]["dtype"]))
        if key == keys["out"]:
            seen.append(result)
        return result
    target_value = np.asarray(runpy.run_path(str(programs["target"]),run_name="__main__",
                                            init_globals={"tf":tf,"tensor":tensor})["result"])
    # The frozen worker supplies a fresh eager tensor on every lookup. Observe
    # every out handle it gave the program; an unread buffer retains its input.
    target_buffers = [np.asarray(x) for x in seen] or [arrays[keys["out"]]]
    assert np.array_equal(source_out.numpy(),expected) and np.array_equal(source_value,expected)
    failures = [] if all(np.array_equal(v,expected) for v in target_buffers) else ["out-buffer-value-or-shape"]
    generic = pilot.clauses(target_value,source_value,pilot.GENERIC)
    return {"source":pilot.outcome(failures),"generic":pilot.outcome(generic),"source_error":None,"target_error":None,
            "source_reference_failures":[],"expected":expected.tolist(),"source_return":source_value.tolist(),
            "target_return":target_value.tolist(),"source_out":source_out.tolist(),"target_out":[v.tolist() for v in target_buffers],
            "target_out_lookups":len(seen)}


def main():
    if (DEST/"results.json").exists():
        raise FileExistsError(DEST)
    DEST.mkdir(exist_ok=True)
    sys.path.insert(0,str(ROOT/"benchmark/baselines"))
    from run_ablation_1025 import search
    commit=read(pilot.DEST/"manifest.json")["public_tests"]["pt-reductions.py"]["commit"]
    path="test/test_binary_ufuncs.py"
    code=subprocess.check_output(["git","-C",str(ROOT.parent/"frameworks/pytorch"),"show",commit+":"+path])
    (DEST/"public-source.py").write_bytes(code)
    helpers={n.name:n for n in ast.walk(ast.parse(code)) if isinstance(n,ast.FunctionDef)}
    cases,results=[],[]
    with tempfile.TemporaryDirectory() as work, zipfile.ZipFile(PACKAGE) as z:
        base=Path(work)
        z.extractall(base)
        for r in read(base/"paired-unified/manifest.json")["candidates"]:
            api,cid=r["source_api"],r["candidate_id"]
            if api not in OPS or not r["cohort"].startswith("recovered"):
                continue
            c=read(base/r["case"])
            item,=read(base/r["inputs"]["path"])
            arg=item["arguments"]
            f=read(base/arg["frozen_invocation"]["path"])
            keys={k:v["tensor"] for k,v in f["call_kwargs"].items()}
            assert set(keys)=={"input","other","out"} and f["tensors"][keys["out"]]["dtype"]=="bool"
            programs={side:base/ref["path"] for side,ref in c["programs"].items()}
            for side,path_obj in programs.items():
                assert digest(path_obj.read_bytes())==c["programs"][side]["sha256"]
            ref,=arg["fixture_arrays"]
            with np.load(BytesIO(z.read(ref["path"])),allow_pickle=False) as archive:
                frozen={k:archive[k] for k in archive.files}
            fn=helpers["test_"+api.split(".")[-1]]
            call=next(n for n in ast.walk(fn) if isinstance(n,ast.Call) and ast.unparse(n.func)=="self._test_logical")
            a,b,truth=[ast.literal_eval(n) for n in call.args[-3:]]
            probe={keys[role]:np.asarray(vals,dtype=frozen[keys[role]].dtype) for role,vals in
                   (("input",a),("other",b),("out",[]))}
            assert np.array_equal(OPS[api](probe[keys["input"]],probe[keys["other"]]),np.array(truth,dtype=bool))
            path_obj=DEST/"probes"/(cid+".npz")
            path_obj.parent.mkdir(exist_ok=True)
            np.savez_compressed(path_obj,**probe)
            case={"candidate_id":cid,"source_api":api,"source_fixture":r["source_case_id"],"generator":c["generator"],
                  "roles":keys,"case":r["case"],"source_branch":fn.name,"source_line":fn.lineno,
                  "probes":[{"index":1,"path":path_obj.relative_to(DEST).as_posix(),"sha256":digest(path_obj.read_bytes())}]}
            cases.append(case)
            records=[]
            for i,arrays in enumerate((frozen,probe)):
                expected=OPS[api](arrays[keys["input"]],arrays[keys["other"]])
                repeats=[observation(case,arrays,f["tensors"],programs,expected) for _ in range(3)]
                records.append({"input_index":i,"repeats":repeats,"stable":repeats[0]==repeats[1]==repeats[2]})
            results.append({"candidate_id":cid,"observations":records,"variants":pilot.evaluate_variants(records,search)})
    assert len(results)==18
    counts={k:dict(Counter(r["variants"][k]["verdict"] for r in results)) for k in results[0]["variants"]}
    pilot.write(DEST/"manifest.json",{"public_reference":f"https://github.com/pytorch/pytorch/blob/{commit}/{path}",
               "public_helper":"_test_logical / out branch","cases":cases,"excluded":[],"scope":"caller out buffer values and shape on CPU"})
    pilot.write(DEST/"results.json",{"counts":counts,"results":results})
    print(json.dumps(counts))
if __name__=="__main__":
    main()
