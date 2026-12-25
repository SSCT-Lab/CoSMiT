"""Extend forward-only NumPy oracle coverage to the 49 frozen branch exclusions."""
from collections import Counter
from pathlib import Path
import sys
import tempfile
import zipfile

import numpy as np
import torch
import tensorflow as tf
from freeze_craft_and_replay import ROOT, OUT, PACKAGE, read, digest
import run_craft_ablation_pilot as pilot

DEST = OUT/"ablation-branch49"
OPS = {"acos":np.arccos,"acosh":np.arccosh,"asin":np.arcsin,"atanh":np.arctanh,
       "tan":np.tan,"log":np.log,"sqrt":np.sqrt,"rsqrt":lambda x:1/np.sqrt(x),"log1p":np.log1p,
       **{k:getattr(np,k) for k in ("equal","less","greater","greater_equal","less_equal")}}


def oracle(name, arrays):
    with np.errstate(all="ignore"):
        return OPS[name](*arrays)


def main():
    DEST.mkdir(exist_ok=True)
    screen=read(OUT/"eligibility-screen/candidates.json")
    selection=DEST/"selection.json"
    if not selection.exists():
        chosen=[r for r in screen if not r["verified_campaign"] and r["reviewed_branch_exclusion"]]
        assert len(chosen)==49
        pilot.write(selection,[r["candidate"] for r in chosen])
    ids=read(selection)
    assert len(ids)==len(set(ids))==49
    rows={r["candidate"]:r for r in screen}
    cases,results,excluded=[],[],[]
    with zipfile.ZipFile(PACKAGE) as archive,tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        archive.extractall(base)
        sys.path[:0]=[str(base),str(base/"runtime/upstream"),str(ROOT/"benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search
        for cid in ids:
            r=rows[cid]
            item,=read(base/r["input_manifest"])
            args=item["arguments"]
            x=pilot.load_base(base,item)
            arrays=x if isinstance(x,tuple) else (x,)
            op=r["source_api"].split(".")[-1]
            ref=oracle(op,arrays)
            unary=len(arrays)==1
            probes=[]
            seen={tuple(map(pilot.array_hash,arrays))}
            # One finite-output interior probe, plus a reordering of the actual frozen values.
            for kind in ("interior","reversed","shifted","second-interior"):
                inputs=[]
                for j,a in enumerate(arrays):
                    if kind in ("interior","second-interior"):
                        values=np.linspace(.125,.875,a.size) if unary else np.resize([1,3,2,0] if j else [3,3,0,2],a.size)
                        if kind=="second-interior": values=values+.0625 if unary else values+1
                        if op=="acosh": values=1+values
                    elif kind=="reversed":
                        values=a.ravel()[::-1]
                    else:
                        values=np.roll(a.ravel(),1)
                    inputs.append(np.asarray(values,dtype=a.dtype).reshape(a.shape))
                signature=tuple(map(pilot.array_hash,inputs))
                if signature in seen: continue
                seen.add(signature)
                path=Path("probes")/cid/(kind+".npz")
                (DEST/path).parent.mkdir(parents=True,exist_ok=True)
                np.savez_compressed(DEST/path,**dict(zip(args["slots"]["source"],inputs,strict=True)))
                probes.append(dict(index=len(probes)+1,path=path.as_posix(),kind=kind,sha256=digest((DEST/path).read_bytes())))
                if len(probes)==2: break
            c=dict(candidate_id=cid,case=r["frozen_case"],base_inputs={"path":r["input_manifest"]},
                   probes=probes,source_api=r["source_api"],direction=r["direction"],prior_exclusion=r["reviewed_branch_exclusion"],
                   dtype=str(arrays[0].dtype),base_nan=int(np.isnan(ref).sum()),base_inf=int(np.isinf(ref).sum()),
                   source_check=dict(rtol=1e-6,atol=1e-6,require_dtype=True))
            def check(case,x,value):
                expected=oracle(op,x if isinstance(x,tuple) else (x,))
                if value.shape!=expected.shape or value.dtype!=expected.dtype: return ["shape-or-dtype"]
                if unary:
                    return [] if np.allclose(value,expected,rtol=1e-6,atol=1e-6,equal_nan=True) else ["reference-value"]
                return [] if np.array_equal(value,expected) else ["comparison-result"]
            rec=pilot.execute(base,c,invoke,{"tensorflow":tf,"pytorch":torch},reference=lambda c,x:None,probe_root=DEST,source_assertion=check)
            if not probes or any(not obs["stable"] or any(y["source_error"] or y["target_error"] or y["source_reference_failures"] for y in obs["repeats"]) for obs in rec):
                excluded.append(dict(candidate_id=cid,reason="reference or binding check failed",observations=rec))
                continue
            assert len(probes)==2
            cases.append(c)
            results.append(dict(candidate_id=cid,observations=rec,variants=pilot.evaluate_variants(rec,search)))
    pilot.write(DEST/"manifest.json",dict(cases=cases,excluded=excluded,scope="Controlled forward-only extension to frozen input values and integer dtypes; no gradient claims. Compare NumPy reference shape/dtype, NaN positions, infinity signs and finite values. Historical generic comparison keeps equal_nan=False."))
    pilot.write(DEST/"results.json",dict(results=results))
    print(len(cases),len(excluded),Counter(len(c["probes"]) for c in cases))
if __name__=="__main__":
    main()
