"""Collect blind, human-readable observations for the frozen CRAFT annotation package."""
import copy
import sys
import tempfile
import zipfile
from pathlib import Path
import numpy as np
import tensorflow as tf
import torch
from freeze_craft_and_replay import OUT, PACKAGE, read, encode, digest
from run_craft_remaining69 import raw_run

CACHE = Path(tempfile.gettempdir())/"cosmit-annotation-craft-468-v1"


def describe(x):
    a=np.asarray(x)
    flat=a.ravel()
    result=dict(shape=list(a.shape),dtype=str(a.dtype),size=a.size,
                preview=[str(v) for v in flat[:16]])
    if a.size and a.dtype.kind in "iuf":
        finite=a[np.isfinite(a)]
        result["nonfinite"]=int(a.size-finite.size)
        if finite.size:
            result.update(min=str(finite.min()),max=str(finite.max()))
    return result


def collect(base,row,case,invoke):
    cid=row["candidate"]
    folder=CACHE/cid
    folder.mkdir(parents=True,exist_ok=True)
    item,=read(base/row["input_manifest"])
    args=item["arguments"]
    raw=read(base/args["frozen_invocation"]["path"])
    programs=read(base/row["frozen_case"])
    paired="frozen_arrays" in args
    ref=args["frozen_arrays"] if paired else args["fixture_arrays"][0]
    observations=[]
    for i,q in enumerate([ref]+case["probes"]):
        path=(base if not i else OUT/row["verified_campaign"])/q["path"]
        assert digest(path.read_bytes())==q["sha256"] and q.get("index",0)==i
        effective=copy.deepcopy(item)
        if i and paired:
            rel=Path("extras")/cid/path.name
            (base/rel).parent.mkdir(parents=True,exist_ok=True)
            (base/rel).write_bytes(path.read_bytes())
            effective["arguments"]["frozen_arrays"]={"path":rel.as_posix(),"sha256":q["sha256"]}
        with np.load(path,allow_pickle=False) as z:
            data={k:z[k] for k in (args["slots"]["source"] if paired else z.files)}
        values={}
        report=dict(input_index=i,inputs={k:describe(v) for k,v in data.items()},stride=q.get("stride") or raw.get("call_kwargs",{}).get("stride"))
        for side,framework in zip(("source","target"),row["direction"].split("-to-")):
            if paired:
                obj=invoke(programs,effective,side,framework,{"tensorflow":tf,"pytorch":torch}[framework])
                bound={}
            else:
                code=base/programs["programs"][side]["path"]
                if framework=="tensorflow" and side=="source" and i:
                    holder=base/"extra-tf"/cid/str(i)
                    holder.mkdir(parents=True,exist_ok=True)
                    (holder/"source.py").write_bytes(code.read_bytes())
                    np.savez(holder/"source.npz",**data)
                    code=holder/"source.py"
                obj,bound=raw_run(code,raw,data,side,framework,q.get("stride"))
            summary={}
            report[side]=summary
            if row["source_api"]=="torch.empty_strided":
                summary.update(shape=list(obj.shape),dtype=str(obj.dtype),stride=list(obj.stride()) if hasattr(obj,"stride") else None)
                continue
            def capture(name,tensor):
                dtype=str(tensor.dtype)
                if isinstance(tensor,torch.Tensor):
                    tensor=tensor.detach()
                    if tensor.dtype==torch.bfloat16:
                        tensor=tensor.float()
                arr=np.asarray(tensor)
                if arr.dtype.name=="bfloat16":
                    arr=arr.astype(np.float32)
                values[side+"_"+name]=arr
                summary[name]=dict(describe(arr),native_dtype=dtype)
            for j,obj_value in enumerate(obj if isinstance(obj,(list,tuple)) else (obj,)):
                capture("output"+str(j),obj_value)
            if bound:
                keys={v["tensor"] for k,v in raw.get("call_kwargs",{}).items() if k in ("out","running_mean","running_var") and isinstance(v,dict)}
                if raw.get("call_kwargs",{}).get("inplace") or row["source_api"].endswith("_"):
                    keys.add("v0")
                for key in sorted(keys):
                    capture("after_"+key,bound[key])
                    summary["returned_same_"+key]=obj is bound[key]
        if values:
            np.savez_compressed(folder/f"observation-{i}.npz",**values)
        observations.append(report)
    (folder/"observations.json").write_bytes(encode(observations))


def main():
    torch.set_num_threads(1)
    rows=read(OUT/"eligibility-screen/candidates.json")
    records={c["candidate_id"]:c for b in {r["verified_campaign"] for r in rows} for c in read(OUT/b/"manifest.json")["cases"]}
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(PACKAGE) as z:
        base=Path(tmp)
        z.extractall(base)
        sys.path[:0]=[str(base),str(base/"runtime/upstream")]
        from paired_runtime import invoke
        for row in rows:
            cid=row["candidate"]
            if not (CACHE/cid/"observations.json").exists():
                collect(base,row,records[cid],invoke)
    print("Done",len(rows))

if __name__=="__main__":
    main()
