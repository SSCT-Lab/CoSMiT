from pathlib import Path
import numpy as np
from freeze_craft_and_replay import OUT, read
from run_craft_ablation_pilot import GENERIC, array_hash

dest=OUT/"ablation-branch49"
m=read(dest/"manifest.json")
rows=read(dest/"results.json")["results"]
assert len(rows)==49 and not m["excluded"]
lines=["# 冻结分支排除组的补充实验","","保留冻结基础输入。38 组浮点一元运算采用 NumPy 前向参考值，11 组整数比较采用布尔数组精确相等。每例增加两个独立输入，三次重复。原公开测试所选生成分支的限制保留在下表；本轮仅为受控适配，不涉及梯度。","",
"|候选|源 API|以前排除原因|基础参考输出 NaN 元素数|Full|去源义务|去补充搜索|","|---|---|---|---:|---|---|---|"]
n=0
for c,r in zip(m["cases"],rows,strict=True):
    cid=c["candidate_id"]
    assert cid==r["candidate_id"]
    vals=[]
    for side in ("source","target"):
        with np.load(OUT/cid/side/"outputs.npz") as f:
            a=f[f.files[0]]
            vals.append(a)
    same=np.allclose(*vals,**GENERIC,equal_nan=True)
    strict=np.allclose(*vals,**GENERIC,equal_nan=False)
    assert same and strict==(not bool(c["base_nan"]))
    n+=not strict
    verdict=[r["variants"][k]["verdict"] for k in ("full","without-source-obligations","without-additional-probing")]
    lines.append("|"+"|".join([cid,c["source_api"],c["prior_exclusion"],str(c["base_nan"]),*["支持" if v=="supported-on-tested-inputs" else "反驳" for v in verdict]])+"|")
lines+=["",f"对已归档的冻结基础输入双端输出复算：保留通用比较器原容差，仅切换同位置 NaN 是否相等，{n} 组由不相等变为相等，其余均相等。"]
(dest/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(n)
