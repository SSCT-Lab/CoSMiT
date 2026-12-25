"""Apply the pinned DLLens output comparator to the fresh native replay."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

from freeze_craft_and_replay import ROOT, OUT, PACKAGE, digest, encode, read

sys.path.insert(0,str(ROOT / "benchmark/baselines"))
import verification_ports as ports


def unpack(folder):
    structure = read(folder / "outputs.json")
    with np.load(folder / "outputs.npz",allow_pickle=False) as arrays:
        leaves = {tuple(x["location"]):arrays[x["key"]] for x in structure}
    if any(a.dtype.kind not in "biufc" for a in leaves.values()):
        raise ValueError("non-numeric output")
    def decode(node):
        if node in leaves:
            return leaves[node]
        keys = {p[len(node)] for p in leaves if p[:len(node)] == node}
        positions = [str(i) for i in range(len(keys))]
        if not keys or keys != set(positions):
            raise ValueError("unsupported output structure")
        return [decode((*node,i)) for i in positions]
    return decode(())


def main():
    ports.LOCK = ROOT / "research-data/2026-10-11/frozen-dependencies/sources.relocated.lock.json"
    compare = ports.dllens_comparator(np)
    replay = read(OUT / "summary.json")
    contracts = read(OUT / "cosmit-registered-behavior/summary.json")
    assert digest(PACKAGE.read_bytes()) == replay["package_sha256"] == contracts["package_sha256"]
    rows = []
    groups = defaultdict(Counter)
    for item in replay["results"]:
        cid = item["candidate_id"]
        folder = OUT / cid if cid.startswith("paired-") else OUT / "review-runs" / cid / cid
        row = {"candidate_id":cid,"cohort":item["cohort"]}
        try:
            row["state"] = "agree" if compare(unpack(folder/"source"),unpack(folder/"target")) else "differ"
        except (OSError,ValueError,TypeError) as exc:
            row.update(state="unavailable",reason=str(exc))
        rows.append(row)
        groups[item["cohort"]][row["state"]] += 1
    (OUT / "dllens-output-baseline.json").write_bytes(encode({
        "scope":"single fresh observation per frozen input, pinned DLLens compare_res",
        "cohort_results":dict(groups),"results":rows,"package_sha256":replay["package_sha256"],
    }))
    unstable = [r for r in replay["results"] if r.get("source_reproduces_frozen_output") is False]
    lines = ["# CRAFT 冻结包第一轮实验", "",
             "|程序来源|组数|上游逐位置诊断 一致 / 差异 / 未决|DLLens 输出比较 一致 / 差异 / 未决|",
             "|---|---:|---|---|"]
    for key,name in [("paired-independent-craft-sources","受控配对"),("recovered-dllens-mirrorfuzz-review","上游复核程序")]:
        values = replay["cohort_results"][key]
        format_counts = lambda counts: " / ".join(str(counts.get(k,0)) for k in ("agree","differ","unavailable"))
        lines.append(f"|{name}|{sum(values.values())}|{format_counts(values)}|{format_counts(groups[key])}|")
    lines.extend(["",f"源端相对冻结参考输出超差 {len(unstable)} 组，涉及 {dict(Counter(r['source_api'] for r in unstable))}。",
                  "逐位置诊断使用 atol=rtol=1e-5。DLLens 沿用仓库锁定的 compare_res，展平后使用 atol=0.1。本轮每组使用一个冻结输入。",
                  "",f"CoSMiT 在已登记的 {contracts['candidate_count']} 个案例上完成 {contracts['pair_executions']} 次双端执行，"
                  f"判定分布为 {contracts['evidence_counts']}，违反的检查项为 {contracts['failed_clause_counts']}。",
                  "该子集来自先前对差异案例的复核。各方法结果描述固定输入上的观察；独立标注、额外输入域及模型基线仍待完成。",
                  "",f"冻结包 SHA-256 为 `{replay['package_sha256']}`。"])
    (OUT/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("\n".join(lines))


if __name__=="__main__":
    main()
