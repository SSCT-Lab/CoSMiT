"""Three-way CRAFT replay on the fixed 106 public-test leads, with adapted forward obligations."""
from collections import Counter
import copy
from pathlib import Path
import runpy
import sys
import tempfile
import zipfile

import numpy as np
import tensorflow as tf
import torch
from scipy.special import log_softmax, softmax

import run_craft_ablation_pilot as pilot
from freeze_craft_and_replay import ROOT, OUT, PACKAGE, digest, read

DEST = OUT / "ablation-leads106"


def numpy_value(value):
    if isinstance(value, torch.Tensor):
        value = value.detach()
        if value.dtype == torch.bfloat16:
            value = value.float()
    return np.asarray(value)


def reference(api, xs, kwargs, arrays):
    op = api.split(".")[-1].lower().rstrip("_")
    x = xs[0]
    dim = kwargs.get("dim")
    binary = {"divide":np.divide, "div":np.divide, "minimum":np.minimum,
              "maximum":np.maximum, "remainder":np.remainder}
    if op in binary:
        return binary[op](*xs)
    if op in ("ceil","floor","round"):
        return getattr(np,op)(x)
    if op in ("mean","reduce_mean"):
        return np.mean(x,axis=dim,keepdims=kwargs.get("keepdim",False))
    if op in ("stack","cat"):
        ordered = [arrays[v["tensor"]] for v in kwargs["tensors"]] if op=="stack" else xs
        return (np.stack if op=="stack" else np.concatenate)(ordered,axis=dim or 0)
    if op=="det":
        return np.linalg.det(x)
    if op=="reshape":
        return x.reshape(kwargs["shape"])
    if op=="unsqueeze":
        return np.expand_dims(x,dim)
    if op=="logcumsumexp":
        return np.logaddexp.accumulate(x,axis=dim)
    if op in ("softmax","log_softmax"):
        return (softmax if op=="softmax" else log_softmax)(x,axis=dim)
    if op=="bucketize":
        return np.searchsorted(arrays[kwargs["boundaries"]["tensor"]],arrays[kwargs["input"]["tensor"]],
                               side="right" if kwargs.get("right") else "left")
    if op=="batch_norm":
        get = lambda key: arrays[kwargs[key]["tensor"]].astype(np.float64)
        x = get("input")
        axes = (0,*range(2,x.ndim))
        shape = (1,-1,*([1]*(x.ndim-2)))
        return ((x-x.mean(axes,keepdims=True))/np.sqrt(x.var(axes,keepdims=True)+kwargs["eps"])
                *get("weight").reshape(shape)+get("bias").reshape(shape))
    if op=="hardtanh":
        return np.clip(x,kwargs["min_val"],kwargs["max_val"])
    if op=="elu":
        return np.where(x>0,x,kwargs.get("alpha",1)*np.expm1(np.minimum(x,0)))
    if op in ("leakyrelu","leaky_relu"):
        return np.where(x>=0,x,x*kwargs.get("negative_slope",.01))
    if op=="threshold":
        return np.where(x>kwargs["threshold"],x,kwargs["value"])
    if op=="relu":
        return np.maximum(x,0)
    raise KeyError(op)


def make_probe(arrays, api, raw, seed):
    result = {}
    kwargs = raw.get("call_kwargs",{})
    for j,(key,x) in enumerate(arrays.items()):
        shape = x.shape
        if not x.size and api=="tf.math.reduce_mean":
            shape = (0,seed)
        values = ((np.arange(np.prod(shape,dtype=int))+j*3+seed)%17-8).reshape(shape)
        if x.dtype.kind in "fc":
            values = values/4
        if api.endswith((".divide",".div",".remainder")) and j==1:
            values = np.where(values==0,1,values)
        if api=="torch.bucketize" and key==kwargs["boundaries"]["tensor"]:
            values = np.arange(x.size)*2-seed
        if api.endswith("batch_norm") and key==kwargs["running_var"]["tensor"]:
            values = abs(values)+1
        result[key] = values.astype(x.dtype)
    return result


def close(actual, expected, api):
    if actual.shape != expected.shape:
        return False
    if api.split(".")[-1] in ("cat","stack","bucketize","reshape","unsqueeze","ceil","floor","round","maximum","minimum"):
        return np.array_equal(actual,expected,equal_nan=True)
    try:
        if api.startswith("tf."):
            tf.test.TestCase().assertAllCloseAccordingToType(expected,actual)
        else:
            # Compare values at the source result precision, using torch's testing defaults.
            torch.testing.assert_close(torch.from_numpy(np.array(actual)),torch.from_numpy(np.array(expected,dtype=actual.dtype)),equal_nan=True)
        return True
    except AssertionError:
        return False


def recovered_run(base, programs, raw, arrays, side):
    path = base/programs["programs"][side]["path"]
    specs = raw["tensors"]
    if side=="source":
        torch.manual_seed(raw["seed"])
        bound = {k:torch.tensor(v.copy(),dtype=getattr(torch,specs[k]["dtype"]),requires_grad=specs[k]["requires_grad"])
                 for k,v in arrays.items()}
        output = runpy.run_path(str(path))["call"](bound)
    else:
        tf.random.set_seed(raw["seed"])
        bound = {k:tf.cast(tf.convert_to_tensor(v),tf.as_dtype(specs[k]["dtype"])) for k,v in arrays.items()}
        output = runpy.run_path(str(path),init_globals={"tf":tf,"tensor":bound.__getitem__})["result"]
    return numpy_value(output),bound


def process(base,row,invoke,search):
    cid,api = row["candidate"],row["source_api"]
    item, = read(base/row["input_manifest"])
    args = item["arguments"]
    paired = "frozen_arrays" in args
    ref = args["frozen_arrays"] if paired else args["fixture_arrays"][0]
    with np.load(base/ref["path"],allow_pickle=False) as f:
        keys = args["slots"]["source"] if paired else f.files
        arrays = {k:f[k] for k in keys}
    raw = read(base/args["frozen_invocation"]["path"])
    kwargs = raw.get("call_kwargs",{})
    programs = read(base/row["frozen_case"])
    inplace = kwargs.get("inplace",False) or api.endswith("_")
    def check(value,bound,expected):
        failures = [] if close(value,expected,api) else ["forward-value"]
        if inplace:
            key = next(iter(arrays))
            if not close(numpy_value(bound[key]), expected,api):
                failures.append("caller-input-after-inplace")
        if "out" in kwargs and not close(numpy_value(bound[kwargs["out"]["tensor"]]),expected,api):
            failures.append("out-buffer-value-or-shape")
        if api.endswith("batch_norm"):
            values = data[kwargs["input"]["tensor"]].astype(np.float64)
            axes = tuple(j for j in range(values.ndim) if j != 1)
            for field, stat in (("running_mean",values.mean(axis=axes)),("running_var",values.var(axis=axes,ddof=1))):
                key = kwargs[field]["tensor"]
                expected_state = (1-kwargs["momentum"])*data[key]+kwargs["momentum"]*stat
                if not close(numpy_value(bound[key]),expected_state,api):
                    failures.append(field)
        return failures
    observations,probes = [],[]
    for i,seed in enumerate((None,7,18)):
        data = arrays if i==0 else make_probe(arrays,api,raw,seed)
        effective = copy.deepcopy(item)
        if i:
            relative = Path("probes")/cid/f"{seed}.npz"
            path = DEST/relative
            path.parent.mkdir(parents=True,exist_ok=True)
            np.savez_compressed(path,**data)
            frozen = {"path":relative.as_posix(),"sha256":digest(path.read_bytes())}
            probes.append(dict(index=i,seed=seed,**frozen))
            if paired:
                (base/relative).parent.mkdir(parents=True,exist_ok=True)
                (base/relative).write_bytes(path.read_bytes())
                effective["arguments"]["frozen_arrays"]=frozen
        xs = list(data.values())
        expected = np.asarray(reference(api,xs,kwargs,data))
        repeats = []
        for repeat in range(3):
            outputs,checks = [],[]
            for side,framework in zip(("source","target"),row["direction"].split("-to-")):
                if paired:
                    value = numpy_value(invoke(programs,effective,side,framework,{"pytorch":torch,"tensorflow":tf}[framework]))
                    bound = {}
                else:
                    value,bound = recovered_run(base,programs,raw,data,side)
                outputs.append(value)
                checks.append(check(value,bound,expected))
            generic = pilot.clauses(outputs[1],outputs[0],pilot.GENERIC)
            repeats.append(dict(source=pilot.outcome(checks[1]),generic=pilot.outcome(generic),
                                source_reference_failures=checks[0],outputs=[pilot.array_hash(x) for x in outputs]))
        observations.append(dict(input_index=i,stable=repeats[0]==repeats[1]==repeats[2],repeats=repeats))
    if any(y["source_reference_failures"] for o in observations for y in o["repeats"]):
        raise ValueError("source failed adapted check: "+str([(o["input_index"],o["repeats"][0]["source_reference_failures"]) for o in observations]))
    case = dict(candidate_id=cid,source_api=api,cohort=row["cohort"],base_inputs=ref,probes=probes,
                scope="forward values and caller-visible inplace values" if inplace else "forward and out buffer" if "out" in kwargs else "forward and running statistics" if api.endswith("batch_norm") else "forward values",
                public_leads=row["source_test_leads"],native_leads=row["native_test_calls"])
    return dict(case=case,result=dict(candidate_id=cid,observations=observations,variants=pilot.evaluate_variants(observations,search)))


def main():
    torch.set_num_threads(1)
    selected = read(DEST/"selection.json")
    assert len(set(selected))==len(selected)==106
    screen={r["candidate"]:r for r in read(OUT/"eligibility-screen/candidates.json")}
    cases,results,excluded=[],[],[]
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(PACKAGE) as z:
        base=Path(tmp)
        z.extractall(base)
        sys.path[:0]=[str(base),str(base/"runtime/upstream"),str(ROOT/"benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search
        for cid in selected:
            checkpoint = DEST/"cases"/(cid+".json")
            if checkpoint.exists() and not screen[cid]["source_api"].endswith("batch_norm"):
                entry=read(checkpoint)
            else:
                try:
                    entry=process(base,screen[cid],invoke,search)
                except Exception as error:
                    print(cid,screen[cid]["source_api"],type(error).__name__,str(error)[:240],flush=True)
                    excluded.append(dict(candidate_id=cid,reason=f"{type(error).__name__}: {error}"[:900]))
                    continue
                pilot.write(checkpoint,entry)
            cases.append(entry["case"])
            results.append(entry["result"])
    pilot.write(DEST/"manifest.json",dict(cases=cases,excluded=excluded,protocol="Controlled adaptation, not verbatim upstream tests. NumPy/SciPy reference, framework default close (exact on structural operations), equal NaNs. Inplace checks compare caller-visible input against the expected post-call value. Supplementary tensors use fixed patterns with frozen controls. Training batch_norm checks the return and both running statistics. Stack with out checks the caller buffer."))
    counts={v:dict(Counter(r["variants"][v]["verdict"] for r in results)) for v in results[0]["variants"]}
    pilot.write(DEST/"results.json",dict(results=results,counts=counts))
    print(len(cases),len(excluded),counts)

if __name__=="__main__":
    main()
