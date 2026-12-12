from pathlib import Path
import json
from collections import Counter
import numpy as np
from freeze_craft_and_replay import OUT, DATA, read
import run_craft_ablation_pilot as p
d=OUT/"ablation-leads106"
selected=read(d/"selection.json")
manifest=read(d/"manifest.json")
rows=read(d/"results.json")["results"]
assert selected==[r["candidate_id"] for r in rows]==[c["candidate_id"] for c in manifest["cases"]]
assert len(set(selected))==106 and not manifest["excluded"]
changes=Counter()
replayed=Counter()
lines=["# 106 组公开测试线索的受控适配消融","","固定名单覆盖 58 个独立双端程序对和 48 个恢复程序对。检查范围由每例的 scope 给出。补充输入为本实验设计的固定模式，参考输出由 NumPy/SciPy 计算。公开线索用于定位相关检查，不代表运行了原测试的全部断言。训练态批归一化另查运行统计；原地激活查调用者可见的输入值；stack 查 out 缓冲区。","",
"四个 stack 源程序均会调整非空 out 的形状。当前 PyTorch 能运行并给出弃用警告，结论依赖本次冻结运行环境。","",
"|候选|源 API|检查范围|Full|去源义务|去补充搜索|","|---|---|---|---|---|---|"]
for c,r in zip(manifest["cases"],rows):
    cid=c["candidate_id"]
    assert all(o["stable"] and len(o["repeats"])==3 and not any(y["source_reference_failures"] for y in o["repeats"]) for o in r["observations"])
    def sig(path):
        with np.load(path,allow_pickle=False) as f:
            return sorted((k,p.array_hash(f[k])) for k in f.files)
    sigs=[sig(DATA/c["base_inputs"]["path"])]+[sig(d/q["path"]) for q in c["probes"]]
    assert len({str(s) for s in sigs})==3,cid
    for j,side in enumerate(("source","target")):
        root=OUT/cid/side if cid.startswith("paired") else DATA/"execution-recovery-2026-12-10"/cid/side
        if (root/"outputs.npz").exists():
            with np.load(root/"outputs.npz",allow_pickle=False) as f:
                if len(f.files)==1:
                    same=p.array_hash(f[f.files[0]])==r["observations"][0]["repeats"][0]["outputs"][j]
                    replayed[side,same]+=1
                    if not same:
                        print(cid,side,c["source_api"])
    vs=[r["variants"][k]["verdict"] for k in ("full","without-source-obligations","without-additional-probing")]
    changes[tuple(vs)]+=1
    lines.append("|"+"|".join([cid,c["source_api"],c["scope"],*["反驳" if v=="refuted" else "支持" for v in vs]])+"|")
(d/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(changes,replayed)
