"""Replay PyTorch unary reference tests against the frozen native program pair."""
import ast
import inspect
from collections import Counter
from numbers import Number
from pathlib import Path
import sys
import tempfile
import zipfile
from types import SimpleNamespace

import numpy as np
import tensorflow as tf
import torch
from torch.testing._internal.common_methods_invocations import unary_ufuncs, generate_elementwise_unary_tensors
from torch.testing._internal.common_utils import TestCase, torch_to_numpy_dtype_dict, numpy_to_torch_dtype_dict

import run_craft_ablation_pilot as pilot
from freeze_craft_and_replay import ROOT, OUT, PACKAGE, digest, read

DEST = OUT/"ablation-torch-unary"
OPS = {op.name:op for op in unary_ufuncs if op.ref is not None and not op.variant_test_name}
source = ROOT.parent/"frameworks/pytorch/test/test_unary_ufuncs.py"


def original_assertion():
    methods = [node for node in ast.walk(ast.parse(source.read_bytes()))
               if isinstance(node,ast.FunctionDef) and node.name in ("assertEqualHelper","_test_reference_numerics")]
    assert len(methods)==2
    namespace = {}
    exec(compile(ast.Module(body=methods,type_ignores=[]),str(source),"exec"), globals(),namespace)
    return type("ForwardCheck",(TestCase,),namespace)()


def main():
    checker = original_assertion()
    screen = read(OUT/"eligibility-screen/candidates.json")
    dest = DEST
    if (dest/"results.json").exists():
        raise FileExistsError(dest)
    dest.mkdir(exist_ok=True)
    (dest/"public-source.py").write_bytes(source.read_bytes())
    cases,excluded,results=[],[],[]
    with zipfile.ZipFile(PACKAGE) as archive,tempfile.TemporaryDirectory() as temp:
        base=Path(temp)
        archive.extractall(base)
        sys.path[:0]=[str(base),str(base/"runtime/upstream"),str(ROOT/"benchmark/baselines")]
        from paired_runtime import invoke
        from run_ablation_1025 import search
        for r in screen:
            name=r["source_api"].removeprefix("torch.")
            if r["verified_campaign"] or name not in OPS or not r["cohort"].startswith("paired"):
                continue
            cid=r["candidate"]
            item,=read(base/r["input_manifest"])
            args=item["arguments"]
            if len(args["dtypes"])!=1 or args["control_values"]:
                excluded.append({"candidate_id":cid,"reason":"parameterized branch requires its own registration"})
                continue
            x=pilot.load_base(base,item)
            dtype=getattr(torch,args["dtypes"][0])
            op=OPS[name]
            if dtype not in op.supported_dtypes("cpu") or x.dtype.name!=args["dtypes"][0]:
                excluded.append({"candidate_id":cid,"reason":"reference dtype or storage differs"})
                continue
            torch.manual_seed(7)
            probes=[]
            seen={pilot.array_hash(x)}
            for sample in generate_elementwise_unary_tensors(op,device="cpu",dtype=dtype,requires_grad=False):
                if sample.kwargs or sample.input.numel()>1024:
                    continue
                array=sample.input.numpy()
                if pilot.array_hash(array) in seen:
                    continue
                seen.add(pilot.array_hash(array))
                i=len(probes)+1
                path=Path("probes")/cid/f"{i}.npz"
                (dest/path).parent.mkdir(parents=True,exist_ok=True)
                np.savez_compressed(dest/path,**{args["slots"]["source"][0]:array})
                probes.append({"index":i,"path":path.as_posix(),"sha256":digest((dest/path).read_bytes()),"shape":list(array.shape)})
                if i==2:
                    break
            if not probes:
                excluded.append({"candidate_id":cid,"reason":"no directly bindable public probe"})
                continue
            cases.append({"candidate_id":cid,"source_api":r["source_api"],"direction":r["direction"],"case":r["frozen_case"],
                          "operation":name,"base_inputs":{"path":r["input_manifest"]},"probes":probes,"dtype":args["dtypes"][0],
                          "source_check":{"rtol":None,"atol":None,"require_dtype":True},"seed":7})
        def check(case,x,actual):
            op=OPS[case["operation"]]
            class Replay:
                ref=staticmethod(op.ref)
                sample_kwargs=staticmethod(op.sample_kwargs)
                def __call__(self,t,**kwargs):
                    if kwargs:
                        raise ValueError("unbound opinfo kwargs")
                    return torch.from_numpy(np.array(actual))
            try:
                checker._test_reference_numerics(getattr(torch,case["dtype"]),Replay(),[SimpleNamespace(input=torch.from_numpy(x))])
                return []
            except AssertionError:
                return ["public-reference-comparison"]
        admitted=[]
        for c in cases:
            rec=pilot.execute(base,c,invoke,{"tensorflow":tf,"pytorch":torch},reference=lambda c,x:None,
                              probe_root=dest,source_assertion=check)
            if any(y["source_reference_failures"] or y["target_error"] or y["source_error"] for x in rec for y in x["repeats"]):
                excluded.append({"candidate_id":c["candidate_id"],"reason":"source assertion or binding failed","records":rec})
                continue
            admitted.append(c)
            results.append({"candidate_id":c["candidate_id"],"observations":rec,"variants":pilot.evaluate_variants(rec,search)})
    pilot.write(dest/"manifest.json",{"cases":admitted,"excluded":excluded,"torch_version":torch.__version__,"expecttest":"0.3.0",
               "generator_file_sha256":digest(Path(inspect.getfile(generate_elementwise_unary_tensors)).read_bytes()),
               "public_source_sha256":digest(source.read_bytes()),"scope":"CPU forward reference; adapted input generator"})
    counts={k:dict(Counter(r["variants"][k]["verdict"] for r in results)) for k in results[0]["variants"]}
    pilot.write(dest/"results.json",{"counts":counts,"results":results})
    print(len(admitted),len(excluded),counts)
if __name__=="__main__":
    main()
