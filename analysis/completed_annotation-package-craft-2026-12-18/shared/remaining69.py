"""Controlled forward/behavior replay for the pinned 61 + 8 CRAFT candidates."""
import ast
import contextlib
import copy
import io
import json
import runpy
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import tensorflow as tf
import torch
from scipy import linalg, special
import run_craft_ablation_pilot as pilot
from run_craft_leads106 import numpy_value, close
from freeze_craft_and_replay import OUT, PACKAGE, ROOT, read, digest

DEST = OUT/"ablation-remaining69"


def probe(data, api, raw, seed):
    rng = np.random.default_rng(seed)
    result = {}
    for key, x in data.items():
        shape = x.shape
        if not x.size and api.endswith("slogdet"):
            shape = (1,*shape[1:])
        a = rng.uniform(-2,2,shape)
        if x.dtype.kind in "ibu":
            a = rng.integers(0 if x.dtype.kind in "bu" else -4,5,shape)
        if x.dtype.kind=="c":
            a = a+1j*rng.uniform(-1,1,shape)
        if api.endswith(("inverse","logdet","lstsq")) and len(shape)>=2 and shape[-1]==shape[-2]:
            a = a/shape[-1]+np.eye(shape[-1])*2
        if api.endswith("floormod") and key=="input_1":
            a=np.where(a==0,1,a)
        if api.endswith("logical_not") and key==raw["call_kwargs"]["input"]["tensor"]:
            a=np.where(np.arange(x.size).reshape(shape)%2==seed%2,0,a)
        result[key]=np.asarray(a,dtype=x.dtype)
    return result


def outputs(obj):
    return [numpy_value(v) for v in (obj if isinstance(obj,(list,tuple)) else (obj,))]


def expected(api, xs, kw, raw, data):
    op=api.split(".")[-1]
    x=xs[0]
    binary={"eq":np.equal,"ge":np.greater_equal,"gt":np.greater,"le":np.less_equal,
            "lt":np.less,"floormod":np.mod}
    if op in binary: return binary[op](*xs)
    if op=="digamma": return special.digamma(x)
    if op=="tensordot": return np.tensordot(*xs,axes=kw.get("dims",kw.get("axes")))
    if op=="argmin": return np.argmin(x,axis=kw.get("dim",kw.get("axis")))
    if op=="roll": return np.roll(x,kw["shifts"],kw["dims"])
    if op=="ReLU6": return np.clip(x,0,6)
    if op=="logical_not": return np.logical_not(data[kw["input"]["tensor"]])
    if op=="chain_matmul": return data[raw["call_args"][0]["tensor"]]
    if op=="inverse": return np.linalg.inv(x)
    if op=="logdet":
        sign,log = np.linalg.slogdet(x)
        return np.where(sign<0,np.nan,log)
    if op=="slogdet": return tuple(np.linalg.slogdet(x))
    if op=="matrix_exp": return linalg.expm(x)
    if op=="cumulative_logsumexp":
        assert not kw["reverse"] and not kw["exclusive"]
        return np.logaddexp.accumulate(x,axis=kw["axis"])
    raise KeyError(api)


def raw_run(path, raw, data, side, framework, stride):
    tf.random.set_seed(raw.get("seed",0))
    torch.manual_seed(raw.get("seed",0))
    if framework=="tensorflow" and side=="source":
        with contextlib.redirect_stdout(io.StringIO()):
            return runpy.run_path(str(path))["result"],{}
    if framework=="pytorch" and side=="target":
        from baselines.fixed805_inputs import input_bindings
        specs=input_bindings(path.parent)
        bound={k:torch.tensor(x.copy(),dtype=getattr(torch,specs[k]["dtype"])) for k,x in data.items()}
        with contextlib.redirect_stdout(io.StringIO()):
            return runpy.run_path(str(path),init_globals={"tensor":bound.__getitem__,"torch":torch})["result"],bound
    if side=="source":
        bound={k:torch.tensor(x.copy(),dtype=getattr(torch,raw["tensors"][k]["dtype"]),
                     requires_grad=raw["tensors"][k]["requires_grad"]) for k,x in data.items()}
        if stride is not None:
            tree=ast.parse(path.read_bytes())
            node,=[n for n in ast.walk(tree) if isinstance(n,ast.Dict) and any(isinstance(k,ast.Constant) and k.value=="stride" for k in n.keys)]
            pos=next(i for i,k in enumerate(node.keys) if k.value=="stride")
            assert ast.literal_eval(node.values[pos])==raw["call_kwargs"]["stride"]
            node.values[pos]=ast.parse(repr(stride),mode="eval").body
            ns={"__name__":"adapted","__file__":str(path)}
            exec(compile(ast.fix_missing_locations(tree),str(path),"exec"),ns)
        else:
            ns=runpy.run_path(str(path))
        return ns["call"](bound),bound
    bound={k:tf.cast(tf.convert_to_tensor(x),tf.as_dtype(raw["tensors"][k]["dtype"])) for k,x in data.items()}
    return runpy.run_path(str(path),init_globals={"tensor":bound.__getitem__,"tf":tf})["result"],bound


def check(api,obj,bound,data,raw,kw,stride):
    op=api.split(".")[-1]
    if op=="empty_strided":
        if list(obj.shape)!=kw["size"] or str(obj.dtype) not in ("torch.float32","<dtype: 'float32'>"): return ["shape-or-dtype"]
        return [] if hasattr(obj,"stride") and list(obj.stride())==stride else ["requested-stride-unavailable-or-different"]
    vals=outputs(obj)
    xs=list(data.values())
    if op=="dropout":
        original=xs[0]
        out=vals[0]
        failures=[]
        if not np.all((out==0)|(out==original/(1-kw["p"]))): failures.append("zero-or-scaled")
        if obj is not bound["v0"] or not np.array_equal(numpy_value(bound["v0"]),out): failures.append("inplace-identity-or-mutation")
        return failures
    if op=="approx_max_k":
        v,idx=vals
        x=xs[0].astype(tf.bfloat16.as_numpy_dtype).astype(np.float32)
        if idx.dtype.kind not in "iu" or v.shape!=idx.shape or idx.shape[:-1]!=x.shape[:-1] or idx.shape[-1]<kw["k"]: return ["candidate-structure"]
        if (idx<0).any() or (idx>=x.shape[-1]).any() or any(len(set(i))!=len(i) for i in idx): return ["invalid-indices"]
        # Tie-compatible recall of the exact top k, independent of candidate ordering.
        top=np.sort(x)[:,-kw["k"]:]
        selected=np.sort(v.astype(np.float32))[:,-kw["k"]:]
        return [] if np.array_equal(v.astype(np.float32),np.take_along_axis(x,idx,-1)) and np.array_equal(selected,top) else ["value-index-or-topk"]
    if op=="lstsq":
        a,b=(x.astype(np.float64) for x in xs)
        sol=vals[0].astype(np.float64)
        norm=lambda t:np.linalg.norm(t,axis=(-2,-1))
        err=norm(a@sol-b)/(norm(a)*norm(sol)+norm(b))
        return [] if np.all(err<=np.sqrt(np.finfo(np.float32).eps)) else ["normalized-residual"]
    ref=expected(api,xs,kw,raw,data)
    refs=ref if isinstance(ref,tuple) else (ref,)
    failures=[] if len(refs)==len(vals) and all(close(v,np.asarray(e),api) for v,e in zip(vals,refs)) else ["forward-reference"]
    if "out" in kw and not close(numpy_value(bound[kw["out"]["tensor"]]),np.asarray(ref),api): failures.append("out-buffer")
    if kw.get("inplace") and not close(numpy_value(bound["v0"]),np.asarray(ref),api): failures.append("caller-visible-input")
    return failures


def process(base,r,invoke,search):
    cid,api=r["candidate"],r["source_api"]
    item,=read(base/r["input_manifest"])
    args=item["arguments"]
    paired="frozen_arrays" in args
    ref=args["frozen_arrays"] if paired else args["fixture_arrays"][0]
    with np.load(base/ref["path"]) as z:
        data={k:z[k] for k in (args["slots"]["source"] if paired else z.files)}
    raw=read(base/args["frozen_invocation"]["path"])
    kw=raw.get("call_kwargs",raw)
    case=read(base/r["frozen_case"])
    programs=[base/case["programs"][s]["path"] for s in ("source","target")]
    records,probes=[],[]
    for i,seed in enumerate((None,7,18)):
        vals=probe(data,api,raw,seed) if i else data
        eff=copy.deepcopy(item)
        stride=kw.get("stride")
        if stride and i:
            stride=[s*(i+1) for s in stride]
        if i:
            rel=Path("probes")/cid/(str(seed)+".npz")
            path=DEST/rel
            path.parent.mkdir(parents=True,exist_ok=True)
            np.savez_compressed(path,**vals)
            entry=dict(path=rel.as_posix(),sha256=digest(path.read_bytes()))
            probes.append(dict(index=i,seed=seed,stride=stride,**entry))
            if paired:
                (base/rel).parent.mkdir(parents=True,exist_ok=True)
                (base/rel).write_bytes(path.read_bytes())
                eff["arguments"]["frozen_arrays"]=entry
        if not paired and api.startswith("tf."):
            # The generated source loads source.npz adjacent to its code.
            holder=base/"adapted"/cid/str(i)
            holder.mkdir(parents=True,exist_ok=True)
            (holder/"source.py").write_bytes(programs[0].read_bytes())
            np.savez(holder/"source.npz",**vals)
            programs[0]=holder/"source.py"
        repeats=[]
        for _ in range(3):
            checks,obs,meta=[],[],[]
            for side,framework,path in zip(("source","target"),r["direction"].split("-to-"),programs):
                if paired:
                    obj=invoke(case,eff,side,framework,{"tensorflow":tf,"pytorch":torch}[framework])
                    bound={}
                else:
                    obj,bound=raw_run(path,raw,vals,side,framework,stride if i else None)
                checks.append(check(api,obj,bound,vals,raw,kw,stride))
                if api.endswith(("dropout","empty_strided")):
                    meta.append((list(obj.shape),obj.dtype.name if framework=="tensorflow" else str(obj.dtype).split(".")[-1]))
                else: obs.append(outputs(obj))
            if meta: generic=[] if meta[0]==meta[1] else ["shape-or-dtype"]
            elif len(obs[0])!=len(obs[1]): generic=["structure"]
            else: generic=[why for a,b in zip(*obs) for why in pilot.clauses(b,a,pilot.GENERIC)]
            repeats.append(dict(source=pilot.outcome(checks[1]),generic=pilot.outcome(generic),source_reference_failures=checks[0],
                            outputs=meta or [[pilot.array_hash(a) for a in side] for side in obs]))
        records.append(dict(input_index=i,stable=repeats.count(repeats[0])==3,repeats=repeats))
    if any(y["source_reference_failures"] for o in records for y in o["repeats"]):
        raise ValueError("source check failed: "+str([o["repeats"][0]["source_reference_failures"] for o in records]))
    return dict(candidate_id=cid,source_api=api,probes=probes,base_inputs=ref),dict(candidate_id=cid,observations=records,variants=pilot.evaluate_variants(records,search))


def main():
    torch.set_num_threads(1)
    selection=read(DEST/"selection.json")
    assert sorted(Counter(r["status"] for r in selection).values())==[8,61]
    screen={r["candidate"]:r for r in read(OUT/"eligibility-screen/candidates.json")}
    cases,results,excluded=[],[],[]
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(PACKAGE) as z:
        base=Path(tmp); z.extractall(base)
        sys.path[:0]=[str(base),str(base/"runtime/upstream"),str(ROOT/"benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search
        for item in selection:
            cid=item["candidate"]
            try:
                c,r=process(base,screen[cid],invoke,search)
            except Exception as e:
                excluded.append(dict(candidate_id=cid,reason=str(e)))
                print(screen[cid]["source_api"],cid,str(e)[:200])
                continue
            cases.append(c);results.append(r)
    pilot.write(DEST/"manifest.json",dict(cases=cases,excluded=excluded,protocol="Controlled adapted obligations; subgroup labels preserved in selection.json. empty_strided probes vary the literal source stride only; frozen targets ignore stride. Training dropout and empty_strided use shape/dtype as generic controls."))
    pilot.write(DEST/"results.json",dict(results=results))
    print("completed",len(cases),"excluded",len(excluded))

if __name__=="__main__":
    main()
