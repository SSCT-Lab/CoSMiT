"""Audit recorded CRAFT verdict transitions and replay their numerical witnesses."""
import copy
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import tensorflow as tf
import torch

from freeze_craft_and_replay import OUT, PACKAGE, ROOT, digest, read
from run_craft_ablation_pilot import GENERIC, array_hash, write
from run_craft_leads106 import close, numpy_value, recovered_run, reference
from run_craft_remaining69 import check as check_behavior, outputs, raw_run
from run_craft_logical_out import OPS as LOGICAL_OPS, observation as observe_logical_out

DEST = OUT / "ablation-review"
CONFIGS = ("full", "without-source-obligations", "without-additional-probing")
REFUTED = "refuted"
SUPPORTED = "supported-on-tested-inputs"


def witness(record, config):
    result = record["variants"][config]
    for stage in ("base", "probes"):
        if result[stage] is not None and result[stage]["witness"] is not None:
            observation = record["observations"][result[stage]["witness"]]
            oracle = "generic" if config == CONFIGS[1] else "source"
            assert observation["stable"] and len(observation["repeats"]) == 3
            assert all(o[oracle]["state"] == "violation" for o in observation["repeats"])
            return observation["input_index"], observation["repeats"][0][oracle]["clauses"]
    raise ValueError("Refuted verdict lacks a confirmed witness")


def replay_input(base, row, campaign, case, index, invoke):
    item, = read(base / row["input_manifest"])
    args = item["arguments"]
    paired = "frozen_arrays" in args
    raw = read(base / args["frozen_invocation"]["path"])
    programs = read(base / row["frozen_case"])
    base_ref = args["frozen_arrays"] if paired else args["fixture_arrays"][0]
    path = base / base_ref["path"]
    expected_hash = base_ref["sha256"]
    if index:
        ref = next(q for q in case["probes"] if q["index"] == index)
        path = OUT / campaign / ref["path"]
        expected_hash = ref["sha256"]
        if paired:
            item = copy.deepcopy(item)
            rel = Path("audit-probes") / row["candidate"] / path.name
            (base / rel).parent.mkdir(parents=True, exist_ok=True)
            (base / rel).write_bytes(path.read_bytes())
            item["arguments"]["frozen_arrays"] = {"path":rel.as_posix(),"sha256":expected_hash}
    assert digest(path.read_bytes()) == expected_hash
    with np.load(path, allow_pickle=False) as z:
        data = {key:z[key] for key in (args["slots"]["source"] if paired else z.files)}
    pairs = []
    for side, framework in zip(("source","target"), row["direction"].split("-to-"), strict=True):
        if paired:
            obj = invoke(programs, item, side, framework, {"tensorflow":tf,"pytorch":torch}[framework])
            if getattr(obj, "dtype", None) == tf.bfloat16:
                obj = tf.cast(obj, tf.float32)
            pairs.append((outputs(obj),{}))
        elif campaign == "ablation-remaining69":
            file = base / programs["programs"][side]["path"]
            if index and framework=="tensorflow" and side=="source":
                folder=base/"audit-tf-source"/row["candidate"]/str(index)
                folder.mkdir(parents=True,exist_ok=True)
                (folder/"source.py").write_bytes(file.read_bytes())
                np.savez(folder/"source.npz",**data)
                file=folder/"source.py"
            obj,bound = raw_run(file, raw, data, side, framework, None)
            pairs.append((outputs(obj),bound))
        else:
            obj,bound = recovered_run(base,programs,raw,data,side)
            pairs.append(([obj],bound))
    return pairs, raw, data


def comparison_details(source, target):
    if len(source)!=len(target):
        raise AssertionError("Unexpected change in output count")
    details=[]
    for a,b in zip(source,target,strict=True):
        with np.errstate(all="ignore"):
            common = np.isfinite(a) & np.isfinite(b)
            delta = np.abs(a[common].astype(complex)-b[common].astype(complex))
            details.append(dict(shape=list(a.shape),dtypes=[str(a.dtype),str(b.dtype)],
                strict=bool(np.allclose(b,a,**GENERIC)), equal_nan=bool(np.allclose(b,a,**GENERIC,equal_nan=True)),
                matching_nan=int((np.isnan(a)&np.isnan(b)).sum()),max_finite_abs_delta=float(delta.max(initial=0)),
                source_sha256=array_hash(a),target_sha256=array_hash(b)))
    return details


def specialized_details(api, pairs, data):
    source,target = (v for v,_ in pairs)
    if api=="tf.linalg.lstsq":
        a,b=(v.astype(np.float64) for v in data.values())
        norm=lambda v:np.linalg.norm(v,axis=(-2,-1))
        residuals=[]
        for solution in (source[0],target[0]):
            x=solution.astype(np.float64)
            residuals.append(float(np.max(norm(a@x-b)/(norm(a)*norm(x)+norm(b)))))
        return dict(max_condition=float(np.max(np.linalg.cond(a))),max_normalized_residual=residuals)
    if api=="tf.math.approx_max_k":
        a=next(iter(data.values())).astype(tf.bfloat16.as_numpy_dtype).astype(np.float32)
        s,t=source[1],target[1]
        return dict(index_disagreements=int(np.count_nonzero(s!=t)),
                    differing_index_sets=sum(set(x)!=set(y) for x,y in zip(s,t,strict=True)),
                    values_equal=bool(np.array_equal(source[0],target[0])),
                    values_match_indices=[bool(np.array_equal(v,np.take_along_axis(a,i,-1))) for v,i in (source,target)])
    return {}


def verify_removed_checks(base,row,campaign,case,index,clauses,invoke):
    api=row["source_api"]
    if campaign=="ablation-leads106" and clauses==["caller-input-after-inplace"]:
        details=inspect_probe(base,row,campaign,case,index,invoke)
        assert not details["target_state_pass"]
        return details
    assert index==0
    item,=read(base/row["input_manifest"])
    args=item["arguments"]
    raw=read(base/args["frozen_invocation"]["path"])
    archive=args["fixture_arrays"][0]
    assert digest((base/archive["path"]).read_bytes())==archive["sha256"]
    with np.load(base/archive["path"],allow_pickle=False) as f:
        data=dict(f)
    programs={k:base/v["path"] for k,v in read(base/row["frozen_case"])["programs"].items()}
    kwargs=raw["call_kwargs"]
    if campaign=="ablation-logical-out":
        keys=case["roles"]
        expected=LOGICAL_OPS[api](data[keys["input"]],data[keys["other"]])
        observation=observe_logical_out(case,data,raw["tensors"],programs,expected)
        assert observation["source"]["clauses"]==clauses and observation["generic"]["state"]=="pass"
        return {k:observation[k] for k in ("source_out","target_out","target_out_lookups")}
    native,bound_source=raw_run(programs["source"],raw,data,"source","pytorch",None)
    migrated,bound_target=raw_run(programs["target"],raw,data,"target","tensorflow",None)
    if campaign=="ablation-leads106" and api=="torch.stack":
        key=kwargs["out"]["tensor"]
        expected=np.stack([data[x["tensor"]] for x in kwargs["tensors"]],axis=kwargs["dim"])
        assert close(numpy_value(native),expected,api) and close(numpy_value(migrated),expected,api)
        assert close(numpy_value(bound_source[key]),expected,api) and not close(numpy_value(bound_target[key]),expected,api)
    else:
        stride=kwargs.get("stride")
        assert check_behavior(api,native,bound_source,data,raw,kwargs,stride)==[]
        assert check_behavior(api,migrated,bound_target,data,raw,kwargs,stride)==clauses
    result=dict(source_shape=list(native.shape),target_shape=list(migrated.shape))
    if "out" in kwargs:
        key=kwargs["out"]["tensor"]
        result.update(source_buffer_shape=list(bound_source[key].shape),target_buffer_shape=list(bound_target[key].shape))
    elif "stride" in kwargs:
        result.update(source_stride=list(native.stride()),target_has_stride=hasattr(migrated,"stride"))
    else:
        key=next(iter(data))
        result.update(source_changed_elements=int(np.count_nonzero(numpy_value(bound_source[key])!=data[key])),
                      target_changed_elements=int(np.count_nonzero(numpy_value(bound_target[key])!=data[key])))
    return result


def inspect_probe(base,row,campaign,case,index,invoke):
    pairs, raw, data = replay_input(base,row,campaign,case,index,invoke)
    (src,src_state),(tgt,tgt_state)=pairs
    key, = data
    original=data[key]
    expected=reference(row["source_api"],[original],raw["call_kwargs"],data)
    after_source=numpy_value(src_state[key])
    after_target=numpy_value(tgt_state[key])
    mismatch=~np.isclose(after_target,expected,rtol=1e-5,atol=1e-8)
    sample=[]
    for coords in np.argwhere(mismatch)[:3]:
        pos=tuple(int(i) for i in coords)
        sample.append(dict(coordinate=list(pos),input=float(original[pos]),source_after=float(after_source[pos]),
                           target_after=float(after_target[pos]),target_return=float(tgt[0][pos])))
    assert close(after_source,expected,row["source_api"]) and close(tgt[0],expected,row["source_api"])
    return dict(input_index=index,shape=list(original.shape),source_changed=int(np.count_nonzero(original!=after_source)),
                target_changed=int(np.count_nonzero(original!=after_target)),
                target_state_pass=close(after_target,expected,row["source_api"]),
                kwargs={k:v for k,v in raw["call_kwargs"].items() if not isinstance(v,dict)},
                examples=sample)


def main():
    torch.set_num_threads(1)
    tf.config.threading.set_intra_op_parallelism_threads(1)
    tf.config.threading.set_inter_op_parallelism_threads(1)
    rows={r["candidate"]:r for r in read(OUT/"eligibility-screen/candidates.json")}
    review=[]
    seen=set()
    tally=Counter()
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(PACKAGE) as archive:
        base=Path(tmp)
        archive.extractall(base)
        sys.path[:0]=[str(base),str(base/"runtime/upstream")]
        from paired_runtime import invoke
        for campaign in sorted({r["verified_campaign"] for r in rows.values()}):
            cases={r["candidate_id"]:r for r in read(OUT/campaign/"manifest.json")["cases"]}
            for result in read(OUT/campaign/"results.json")["results"]:
                cid=result["candidate_id"]
                assert cid not in seen and rows[cid]["verified_campaign"]==campaign
                seen.add(cid)
                row=rows[cid]
                case=cases[cid]
                full,generic,base_only=(result["variants"][k]["verdict"] for k in CONFIGS)
                tally[full,generic,base_only]+=1
                if full==generic==base_only:
                    if full==REFUTED:
                        print("Both refuted",cid,row["source_api"],witness(result,CONFIGS[0]),witness(result,CONFIGS[1]))
                    continue
                entry=dict(candidate_id=cid,source_case=row["source_case"],source_api=row["source_api"],
                           campaign=campaign,verdicts=dict(zip(CONFIGS,(full,generic,base_only),strict=True)))
                if full==REFUTED and generic==SUPPORTED:
                    index,clauses=witness(result,CONFIGS[0])
                    entry["removed_checks"]=clauses
                    entry["removed_check_replay"]=verify_removed_checks(base,row,campaign,case,index,clauses,invoke)
                if full==SUPPORTED and generic==REFUTED:
                    index,_=witness(result,CONFIGS[1])
                    rechecks=[]
                    for obs in result["observations"]:
                        probe_index=obs["input_index"]
                        pairs,_,data=replay_input(base,row,campaign,case,probe_index,invoke)
                        details=comparison_details(pairs[0][0],pairs[1][0])
                        strict_state=all(d["strict"] for d in details)
                        assert strict_state==(obs["repeats"][0]["generic"]["state"]=="pass"),(cid,probe_index)
                        rechecks.append(dict(input_index=probe_index,outputs=details))
                        if probe_index==index:
                            observed=details
                            extra=specialized_details(row["source_api"],pairs,data)
                    entry["generic_witness"]=dict(input_index=index,outputs=observed,specialized=extra,
                                                  equal_nan_all_inputs=all(d["equal_nan"] for q in rechecks for d in q["outputs"]),
                                                  inputs=rechecks)
                if full==REFUTED and base_only==SUPPORTED:
                    index,_=witness(result,CONFIGS[0])
                    before=inspect_probe(base,row,campaign,case,0,invoke)
                    after=inspect_probe(base,row,campaign,case,index,invoke)
                    assert before["target_state_pass"] and not after["target_state_pass"]
                    probe=next(p for p in case["probes"] if p["index"]==index)
                    program=read(base/row["frozen_case"])["programs"]["target"]["path"]
                    entry["supplementary_witness"]=dict(base=before,probe=after,probe_file=probe["path"],target_program=program)
                review.append(entry)
    assert seen==set(rows) and len(seen)==468
    write(DEST/"review.json",dict(candidates=len(seen),transitions=review))
    print(tally)
    print(Counter(r["source_api"] for r in review if "generic_witness" in r and r["generic_witness"]["equal_nan_all_inputs"]))

if __name__=="__main__":
    main()
