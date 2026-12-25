"""Offline eligibility census for every frozen CRAFT candidate."""
import ast
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import zipfile

from freeze_craft_and_replay import ROOT, DATA, PACKAGE, OUT, read

DEST = OUT / "eligibility-screen"
DTYPES = {"float16":"Half", "float32":"Float", "float64":"Double", "complex64":"Complex64",
          "complex128":"Complex128", "int32":"Int32", "int64":"Int64", "int8":"Int8", "int16":"Int16"}


def signature(value):
    if isinstance(value, list):
        return [signature(v) for v in value]
    if not isinstance(value, dict):
        return value
    if "tensor" in value or "__ndarray__" in value:
        return {k: value[k] for k in ("shape","dtype","declared_dtype","requires_grad") if k in value}
    return {k: signature(v) for k,v in value.items()}


def binding(frozen):
    if "call_kwargs" in frozen:
        return signature({k:frozen.get(k) for k in ("call_args","call_kwargs","module","forward_input","module_state")})
    return signature({k:v for k,v in frozen.items() if k not in ("api","_tf_api")})


def public_index():
    index = defaultdict(list)
    for path in sorted((ROOT/"research-data/2026-10-16/public-tests-110/candidates").glob("*/metadata.json")):
        meta = read(path)
        entries = [(meta.get("source_api"),meta.get("source_match",""),meta.get("source_test"))]
        entries += [(x["api"],x.get("match",""),x.get("test")) for x in meta.get("target_tests",[])]
        for api, match, test in entries:
            if not test or not api or not match.startswith(("exact","namespace re-export","documented alias")):
                continue
            where = path.parents[2]/test["excerpt_file"]
            if not where.is_file() or hashlib.sha256(where.read_bytes()).hexdigest()!=test["excerpt_sha256"]:
                continue
            lead = {"url":test["url"],"function":test["function"],"match":match,"excerpt":where.relative_to(ROOT).as_posix()}
            for name in {api,match.split("selected ")[-1] if "selected " in match else api}:
                if not any(x["url"]==lead["url"] for x in index[name]):
                    index[name].append(lead)
    return index


def unary_leads():
    path=OUT/"ablation-unary/public-source.py"
    methods={}
    for cls in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(cls,ast.ClassDef) and cls.name=="UnaryOpTest":
            for fn in cls.body:
                if not isinstance(fn,ast.FunctionDef):
                    continue
                for call in ast.walk(fn):
                    if not isinstance(call,ast.Call) or ast.unparse(call.func) not in ("self._compareBoth","self._compareCpu") or len(call.args)<3:
                        continue
                    api=ast.unparse(call.args[2])
                    if api.startswith("math_ops."):
                        methods[fn.name,"tf.math."+api.split(".")[-1]]={"branch":fn.name,"input_expression":ast.unparse(call.args[0]),"oracle_expression":ast.unparse(call.args[1]),"line":call.lineno}
    return methods


def native_calls(apis):
    """Index explicit API invocations in locally available framework test methods."""
    matches = defaultdict(list)
    aliases = {"F": "torch.nn.functional", "nn": "torch.nn"}
    for repo, folder, glob in (("pytorch", "test", "test*.py"),
                               ("tensorflow", "tensorflow/python/kernel_tests", "*test.py")):
        checkout = ROOT.parent / "frameworks" / repo
        for file in sorted((checkout / folder).rglob(glob)):
            source = file.read_text(encoding="utf-8")
            for method in ast.walk(ast.parse(source)):
                if not isinstance(method, ast.FunctionDef) or not method.name.startswith("test"):
                    continue
                for call in ast.walk(method):
                    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
                        continue
                    name = ast.unparse(call.func)
                    prefix, _, tail = name.partition(".")
                    api = aliases.get(prefix, prefix) + "." + tail
                    if repo == "tensorflow" and prefix in {"math_ops", "nn_ops"}:
                        api = ("tf.math." if prefix == "math_ops" else "tf.nn.") + tail
                    if api in apis and len(matches[api]) < 8:
                        matches[api].append({"file": str(file), "function": method.name, "line": call.lineno})
    return matches


def main():
    known={}
    campaigns = ["ablation-pilot", "ablation-unary"]
    branch_exclusions = {}
    for campaign in ("ablation-screen34", "ablation-public78", "ablation-comparisons", "ablation-logical-out", "ablation-torch-unary", "ablation-tf-matrix-activation", "ablation-tf-array", "ablation-leads106", "ablation-remaining69", "ablation-branch49"):
        if (OUT / campaign / "results.json").exists():
            campaigns.append(campaign)
            for row in read(OUT / campaign / "manifest.json")["excluded"]:
                branch_exclusions[row["candidate_id"]] = row["reason"]
    for name in campaigns:
        rows=read(OUT/name/"manifest.json")["cases"]
        results={r["candidate_id"]:r for r in read(OUT/name/"results.json")["results"]}
        for row in rows:
            cid=row["candidate_id"]
            assert row["probes"] and len(results[cid]["variants"])==3 and cid not in known
            known[cid]=(name,len(row["probes"]))
    partial={r["candidate_id"]:r["registered_failed_clause"] for r in read(OUT/"ablation/results.json")["results"]}
    index=public_index()
    unary=unary_leads()
    pool=defaultdict(list)
    for original in read(DATA/"candidates.json"):
        folder=(DATA/original["source"]["code_path"]).parent
        raw=read(folder/"frozen_case.json")
        key=(original["source_api"],json.dumps(binding(raw),sort_keys=True))
        hashes=original["fixture_provenance"]["sha256"]
        arrays=next((f for f in ("inputs.npz","source.npz","frozen_inputs.npz") if f in hashes),None)
        if arrays:
            pool[key].append((original["case_id"],hashes[arrays],(folder/arrays).relative_to(ROOT).as_posix()))
    output=[]
    with zipfile.ZipFile(PACKAGE) as z:
        load=lambda p: json.loads(z.read(p))
        frozen_rows = load("paired-unified/manifest.json")["candidates"]
        explicit = native_calls({row["source_api"] for row in frozen_rows})
        for row in frozen_rows:
            cid,api=row["candidate_id"],row["source_api"]
            case=load(row["case"])
            item,=load(row["inputs"]["path"])
            args=item["arguments"]
            raw=load(args["frozen_invocation"]["path"])
            sig=binding(raw)
            array_refs=args.get("fixture_arrays") or [args["frozen_arrays"]]
            excluded={x["sha256"] for x in array_refs}
            donors=[]
            for other,h,path in pool[api,json.dumps(sig,sort_keys=True)]:
                if other!=row["source_case_id"] and h not in excluded:
                    donors.append({"source_case":other,"file":path,"archive_sha256":h})
                    excluded.add(h)
            dtype=(args.get("dtypes") or [""])[0]
            method=unary.get(("test"+DTYPES.get(dtype,"")+"Basic",api))
            if method and any(size==0 for a in raw.values() if isinstance(a,dict) for size in a.get("shape",[])):
                method=unary.get(("testFloatEmpty",api)) if dtype=="float32" else None
            target=case.get("target_api")
            tree=ast.parse(z.read(case["programs"]["target"]["path"]).decode())
            target_calls=sorted({ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n,ast.Call) and ast.unparse(n.func).startswith(("torch.","tf.","F."))})
            reviewed=known.get(cid)
            leads=index.get(api,[])
            if reviewed: status="已完成三配置"
            elif branch_exclusions.get(cid) == "source check or binding failed": status="源断言或运行时绑定待修复"
            elif cid in branch_exclusions: status="冻结基础输入超出已核查分支"
            elif cid in partial: status="已完成专项行为消融"
            elif method: status="已定位源框架断言分支"
            elif leads or explicit.get(api): status="已有公开 API 测试线索"
            else: status="需继续定位源断言"
            output.append(dict(candidate=cid,source_api=api,direction=row["direction"],cohort=row["cohort"],status=status,
                source_case=row["source_case_id"],frozen_case=row["case"],input_manifest=row["inputs"]["path"],binding=sig,
                source_test_leads=leads,native_test_calls=explicit.get(api,[]),native_cpu_forward_branch=method,target_api=target,target_calls=target_calls,
                target_test_leads={k:index[k] for k in sorted(set(target_calls+[target] if target else target_calls)) if k in index},
                donor_leads=donors,validated_probes=reviewed[1] if reviewed else 0,
                verified_campaign=reviewed[0] if reviewed else None,registered_behavior=partial.get(cid),
                reviewed_branch_exclusion=branch_exclusions.get(cid)))
    assert len(output)==len({r["candidate"] for r in output})==468
    DEST.mkdir(exist_ok=True)
    (DEST/"candidates.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    counts=Counter(r["status"] for r in output)
    lines=["# CRAFT 全量消融适用性筛查","","覆盖冻结包全部 468 个候选。状态按既有执行证据优先归类。","","|状态|候选数|","|---|---:|"]
    lines.extend(f"|{s}|{n}|" for s,n in counts.items())
    lines+=["","公开测试线索来自本地版本化的历史测试摘录。源框架分支来自 TensorFlow UnaryOpTest 的 CPU 前向 NumPy 对照，匹配 API 与声明 dtype；后续需检查值域、空输入、参考函数和容差，并执行源断言。目标调用和目标侧公开测试仅供追溯。专项行为案例检查 stride 或原地修改。","","从 1,505 个 CRAFT 源记录按同 API、张量形状、dtype 和冻结调用参数检索供体，排除相同源编号和相同数组归档哈希。供体数是静态线索，接入时仍须按实际数组去重并验证域和双端绑定。此前适配过的探针单独计数。搜索范围内未命中时可继续查其他公开测试。所有原程序意图标签仍待独立复核。","","|候选|源 API|当前状态|源框架断言分支 / 公开测试线索|同签名供体数|已验证探针|","|---|---|---|---|---:|---:|"]
    for r in output:
        method=r["native_cpu_forward_branch"]
        lead=method["branch"]+" L"+str(method["line"]) if method else r["source_test_leads"][0]["function"] if r["source_test_leads"] else "—"
        if lead == "—" and r["native_test_calls"]:
            lead = r["native_test_calls"][0]["function"]
        lines.append(f"|{r['candidate']}|{r['source_api']}|{r['status']}|{lead}|{len(r['donor_leads'])}|{r['validated_probes']}|")
    (DEST/"SCREEN.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(counts)
    print("with donors",sum(bool(r["donor_leads"]) for r in output),"native and donors pending",sum(r["status"]=="已定位源框架断言分支" and bool(r["donor_leads"]) for r in output))
if __name__=="__main__":
    main()
