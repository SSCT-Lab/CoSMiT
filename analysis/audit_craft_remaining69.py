"""Audit the two fixed groups and build their per-case report."""
from collections import Counter
from pathlib import Path
import numpy as np
from freeze_craft_and_replay import OUT, DATA, read, digest
from run_craft_ablation_pilot import array_hash

dest=OUT/"ablation-remaining69"
selected=read(dest/"selection.json")
manifest=read(dest/"manifest.json")
results=read(dest/"results.json")["results"]
assert not manifest["excluded"] and len({r["candidate"] for r in selected})==69
assert len(manifest["cases"])==len(results)==69
lines=["# CRAFT 两组补充消融","","源断言待定位组采用受控适配的前向或调用后状态检查，专项组沿用原有行为义务。每例有一个冻结输入、两个补充输入，每个输入配对运行三次。","",
"专项组的通用检查仅比较形状和 dtype。训练态 dropout 的两个框架不共享随机掩码，empty_strided 的元素未初始化。后者的两个探针分别将请求 stride 乘以 2、3；目标程序未读取该参数，保持原调用。缺少可观察的请求 stride 按已有专项规则判定。","",
"最小二乘用双精度重算归一化残差并与 sqrt(float32 epsilon) 比较。approx_max_k 在本批检查候选索引范围、唯一性、索引取值及排序后的 top-k 值，允许并列值选择不同索引。以上为本轮适配规则。","",
"|候选|分组|源 API|Full|去源义务|去补充搜索|Full 反驳依据|","|---|---|---|---|---|---|---|"]
def signature(path):
    with np.load(path,allow_pickle=False) as f:
        return tuple(sorted((k,array_hash(f[k])) for k in f.files))
for s,c,r in zip(selected,manifest["cases"],results):
    assert s["candidate"]==c["candidate_id"]==r["candidate_id"]
    assert len(r["observations"])==3 and all(o["stable"] and len(o["repeats"])==3 and all(not v["source_reference_failures"] for v in o["repeats"]) for o in r["observations"])
    sigs=[(signature(DATA/c["base_inputs"]["path"]),None)]
    for q in c["probes"]:
        path=dest/q["path"]
        assert digest(path.read_bytes())==q["sha256"]
        sigs.append((signature(path),tuple(q["stride"]) if q["stride"] else None))
    assert len(set(sigs))==3,c
    why=sorted({cl for o in r["observations"] for cl in o["repeats"][0]["source"]["clauses"]})
    verdicts=[r["variants"][k]["verdict"] for k in ("full","without-source-obligations","without-additional-probing")]
    lines.append("|"+"|".join([s["candidate"],s["status"],c["source_api"],*["支持" if x=="supported-on-tested-inputs" else "反驳" if x=="refuted" else "未决" for x in verdicts],", ".join(why) or "—"])+"|")
(dest/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
