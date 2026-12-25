from collections import Counter, defaultdict
from pathlib import Path
from freeze_craft_and_replay import OUT,read

def main():
    dest = OUT / "eligibility-screen"
    screen = read(dest / "candidates.json")
    groups = defaultdict(set)
    for row in screen:
        if row["verified_campaign"]:
            groups[row["verified_campaign"]].add(row["candidate"])
    lines = ["# CRAFT 三配置消融进度", "", "分母为冻结数据包的 468 个候选。一次配对执行包括源端和目标端各一次。", "",
             "|批次|候选|补充输入|配对执行|Full 反驳|去源义务反驳|去补充搜索反驳|",
             "|---|---:|---:|---:|---:|---:|---:|"]
    totals = [0]*6
    for batch, ids in sorted(groups.items()):
        results = read(OUT/batch/"results.json")["results"]
        assert ids == {r["candidate_id"] for r in results}
        probes = sum(len(r["observations"])-1 for r in results)
        runs = sum(len(o["repeats"]) for r in results for o in r["observations"])
        nums = [len(ids), probes, runs]
        for config in ("full","without-source-obligations","without-additional-probing"):
            nums.append(sum(r["variants"][config]["verdict"]=="refuted" for r in results))
        lines.append(f"|[{batch}](../{batch}/results.json)|"+"|".join(map(str,nums))+"|")
        totals = [a+b for a,b in zip(totals,nums)]
    lines.extend(["|合计|"+"|".join(map(str,totals))+"|","","## 尚未进入三配置的候选",""])
    for status,count in Counter(r["status"] for r in screen if not r["verified_campaign"]).items():
        lines.append(f"- {status}：{count} 组")
    lines.extend(["","[逐候选筛查清单](SCREEN.md)。各批次登记的是适配后的公开前向测试义务。支持结论仅覆盖所测输入。原迁移测试意图标签待独立复核。"])
    (dest/"PROGRESS.md").write_text("\n".join(lines)+"\n",encoding="utf-8")

if __name__ == "__main__":
    main()
