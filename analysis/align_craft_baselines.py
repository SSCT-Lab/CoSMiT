"""Join frozen CRAFT observations by candidate and quantify incremental search."""
import json
import zipfile
from collections import Counter

from freeze_craft_and_replay import ROOT, OUT, PACKAGE, read, digest, encode

DEST = ROOT / "analysis/results/craft-frozen-v1-comparison"
METHODS = {
    "CoSMiT": ("supported-on-tested-inputs","refuted"),
    "DLLens": ("agree","differ"),
    "Direct LLM": ("preserved","violated"),
    "Trace LLM": ("preserved","violated"),
    "DocTer": ("satisfied","violated"),
    "IntentTester Target API": ("valid","invalid"),
}
LABELS = {"supported-on-tested-inputs":"支持","refuted":"反驳","preserved":"保持","violated":"违反",
          "agree":"一致","differ":"差异","undetermined":"未决","valid":"通过","invalid":"异常","satisfied":"满足"}


def index(rows, key="candidate_id"):
    items = {r[key]:r for r in rows}
    assert len(items)==len(rows)
    return items


def align():
    local = read(OUT/"local-baselines/results.json")
    assert digest(PACKAGE.read_bytes()) == local["package_sha256"]
    fixed = index(local["results"])
    screen = index(read(OUT/"eligibility-screen/candidates.json"),"candidate")
    models = OUT/"model-baselines"
    jobs = read(models/"results/candidate-results.json")
    eligibility = index(read(models/"model-jobs/eligibility.json"))
    runs = {kind:index([j for j in jobs if j["kind"]==kind])
            for kind in ("direct-llm","trace-llm","intenttester-target-api")}
    assert all(j["coverage_complete"] and j["completed_batches"]==j["planned_batches"]==1 for j in jobs)
    ablations = {}
    for campaign in {s["verified_campaign"] for s in screen.values()}:
        records = index(read(OUT/campaign/"results.json")["results"])
        assert set(records)=={cid for cid,s in screen.items() if s["verified_campaign"]==campaign}
        ablations.update(records)
    rows=[]
    with zipfile.ZipFile(PACKAGE) as archive:
        frozen = index(json.loads(archive.read("paired-unified/manifest.json"))["candidates"])
        assert len(frozen)==468 and len(jobs)==1404
        assert all(set(t)==set(frozen) for t in (fixed,screen,eligibility,ablations,*runs.values()))
        for cid,meta in frozen.items():
            s=screen[cid]
            assert fixed[cid]["cohort"]==s["cohort"]==meta["cohort"]
            assert meta["inputs"]["path"]==s["input_manifest"] and meta["source_case_id"]==s["source_case"]
            raw=archive.read(s["input_manifest"])
            assert digest(raw)==meta["inputs"]["sha256"]
            frozen_input,=json.loads(raw)
            rec=ablations[cid]
            first=rec["observations"][0]
            assert first["input_index"]==frozen_input["input_index"]==0
            base=rec["variants"]["without-additional-probing"]
            full=rec["variants"]["full"]
            assert base["verdict"]==full["base"]["verdict"] and base["probes"] is None
            assert all(o["source"]["state"]==("pass" if base["verdict"]==METHODS["CoSMiT"][0] else "violation")
                       for o in first["repeats"])
            direct,trace,api=(runs[k][cid] for k in runs)
            assert isinstance(api["valid"],bool)
            scores={"CoSMiT":base["verdict"],"DLLens":fixed[cid]["dllens"],
                    "Direct LLM":direct["behavior_verdict"],"Trace LLM":trace["behavior_verdict"],
                    "DocTer":fixed[cid]["docter"],"IntentTester Target API":"valid" if api["valid"] else "invalid"}
            assert all(v in (*METHODS[k],"undetermined") for k,v in scores.items())
            probes=full["probes"]
            witness=probes["witness"] if probes else None
            if witness is not None:
                assert witness>0 and rec["observations"][witness]["stable"]
            rows.append(dict(candidate_id=cid,source_case=s["source_case"],source_api=s["source_api"],
                target_api=s["target_api"],direction=s["direction"],cohort=s["cohort"],input_manifest=meta["inputs"],
                input_index=0,frozen=scores,base_clauses=first["repeats"][0]["source"]["clauses"],
                direct_intent=direct["intent_verdict"],trace_intent=trace["intent_verdict"],
                tdl={k:v for k,v in eligibility[cid].items() if "tdl" in k},campaign=s["verified_campaign"],
                full=full["verdict"],supplementary_inputs=len(rec["observations"])-1,
                search_tested=probes["tested_inputs"] if probes else 0,witness=witness,
                added_clauses=rec["observations"][witness]["repeats"][0]["source"]["clauses"] if witness else []))
    return rows


def report(rows):
    lines=["# CRAFT 冻结输入上的逐组比较","","每行对应一个迁移程序对。CoSMiT 取 input_index=0 的判定，并与去补充搜索配置核对。DLLens 比较三次执行的输出，Direct 和 Trace 使用行为字段。DocTer 检查源调用约束，IntentTester 检查目标 API 用法。两项 TDL 检查缺少源 TDL，Direct 和 Trace 的意图字段均未决。模型提示对大数组使用预览，4 个 stack 候选仅提供数组元数据。","","各方法的异常列分别指反驳、输出差异、行为违反、约束违反或用法异常。交集仅描述同一候选上共同报告异常的次数。未决单列，覆盖率分母为该层全部程序对。"]
    groups={"全部":rows}
    for field in ("cohort","direction"):
        for name in sorted({r[field] for r in rows}):
            groups[name]=[r for r in rows if r[field]==name]
    for name,subset in groups.items():
        lines.extend(["",f"## {name}（{len(subset)} 对）","","|方法|通过或支持|异常|未决|覆盖率|CoSMiT 反驳且该方法异常|CoSMiT 反驳且该方法通过|CoSMiT 反驳且该方法未决|CoSMiT 支持且该方法异常|","|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
        for method,(ok,bad) in METHODS.items():
            n=Counter(r["frozen"][method] for r in subset)
            flagged=Counter(r["frozen"][method] for r in subset if r["frozen"]["CoSMiT"]=="refuted")
            cells=[method,n[ok],n[bad],n["undetermined"],f'{(n[ok]+n[bad])/len(subset):.2%}']
            cells+=["—"]*4 if method=="CoSMiT" else [flagged[bad],flagged[ok],flagged["undetermined"],n[bad]-flagged[bad]]
            lines.append("|"+"|".join(map(str,cells))+"|")
    lines+=["","## 补充搜索的增量","","|来源或方向|固定输入反驳|加入搜索后反驳|支持→反驳|反驳→支持|新增涉及源用例|","|---|---:|---:|---:|---:|---:|"]
    for name,subset in groups.items():
        added=[r for r in subset if r["frozen"]["CoSMiT"]!=r["full"] and r["full"]=="refuted"]
        before=sum(r["frozen"]["CoSMiT"]=="refuted" for r in subset)
        after=sum(r["full"]=="refuted" for r in subset)
        lines.append(f'|{name}|{before}|{after}|{len(added)}|{len(added)+before-after}|{len({r["source_case"] for r in added})}|')
    lines+=["",f'共归档 {sum(r["supplementary_inputs"] for r in rows)} 个补充输入。按 Full 的提前停止规则，实际参与判定的补充输入共 {sum(r["search_tested"] for r in rows)} 个。新增反驳均涉及原地激活后的输入回写。下表基线列沿用冻结输入判定。',"","|候选|源 API|源用例|首个反例索引|DLLens|Direct|Trace|DocTer|IntentTester API|","|---|---|---|---:|---|---|---|---|---|"]
    for r in rows:
        if r["full"]!=r["frozen"]["CoSMiT"]:
            lines.append("|"+"|".join([r["candidate_id"],r["source_api"],r["source_case"],str(r["witness"]),*[LABELS[r["frozen"][m]] for m in list(METHODS)[1:]]])+"|")
    lines+=["","[逐组对照表](CASES.md) · [完整数据](aligned.json) · [反例复核](../../../research-data/2026-12-10/craft-frozen-v1/ablation-review/REPORT.md)"]
    return lines


def main():
    rows=align()
    assert all(r["direct_intent"]==r["trace_intent"]=="undetermined" and set(r["tdl"].values())=={"not-applicable-no-source-tdl"} for r in rows)
    changes={r["candidate_id"] for r in rows if r["full"]!=r["frozen"]["CoSMiT"]}
    assert changes=={r["candidate_id"] for r in read(OUT/"ablation-review/review.json")["transitions"] if "supplementary_witness" in r}
    lines=["# 468 个程序对的判定","","[汇总和判定口径](REPORT.md)","","|候选编号|源 API|目标 API 或生成程序|方向|CoSMiT 固定|DLLens|Direct|Trace|DocTer|IntentTester API|CoSMiT 加搜索|新增反驳|","|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        cells=[r["candidate_id"],r["source_api"],r["target_api"] or "生成程序",r["direction"],
               *[LABELS[r["frozen"][m]] for m in METHODS],LABELS[r["full"]],"是" if r["candidate_id"] in changes else ""]
        lines.append("|"+"|".join(cells)+"|")
    DEST.mkdir(exist_ok=True,parents=True)
    (DEST/"aligned.json").write_bytes(encode(rows))
    (DEST/"CASES.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    (DEST/"REPORT.md").write_text("\n".join(report(rows))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
