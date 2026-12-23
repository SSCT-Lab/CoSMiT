"""Score CRAFT predictions by program pair, with non-preservation positive."""
import csv
from collections import Counter, defaultdict

from align_craft_baselines import METHODS, align, index
from freeze_craft_and_replay import OUT, ROOT, read

PACKAGE = ROOT / "analysis/completed_annotation-package-craft-2026-12-18"
DEST = ROOT / "analysis/results/craft-annotated-2026-12-18"
VARIANTS = {"full": "Full", "without-source-obligations": "去源测试义务",
            "without-additional-probing": "去补充搜索"}
AXES = {"behavior": "行为", "intent": "意图"}
CORRECT = {"TP", "TN"}


def ratio(a, b):
    return a / b if b else None


def percent(x):
    return "—" if x is None else f"{x:.2%}"


def save(name, rows):
    with (DEST / name).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def classify(label, verdict, method):
    assert label in ("保持", "不保持")
    positive = label == "不保持"
    if verdict == "undetermined":
        return "U_positive" if positive else "U_negative"
    negative_code, positive_code = METHODS.get(method, METHODS["CoSMiT"])
    assert verdict in (negative_code, positive_code)
    if verdict == positive_code:
        return "TP" if positive else "FP"
    return "FN" if positive else "TN"


def score(rows):
    counts = Counter(r["category"] for r in rows)
    tp, fp, fn, tn, up, un = (counts[k] for k in ("TP", "FP", "FN", "TN", "U_positive", "U_negative"))
    n = len(rows)
    decided = tp + tn + fp + fn
    assert n == decided + up + un
    return dict(n=n, TP=tp, FP=fp, FN=fn, TN=tn, U_positive=up, U_negative=un,
                coverage=ratio(decided, n), precision=ratio(tp, tp+fp),
                recall_decided=ratio(tp, tp+fn), f1_decided=ratio(2*tp, 2*tp+fp+fn),
                accuracy_all=ratio(tp+tn, n), accuracy_decided=ratio(tp+tn, decided),
                recall_all_positives=ratio(tp, tp+fn+up))


def collect():
    gold = index(read(PACKAGE / "revision-2026-12-12/labels.json"), "original_id")
    cases = index(align())
    assert gold.keys() == cases.keys() and len(gold) == len({x["id"] for x in gold.values()}) == 468
    variants = {}
    for campaign in sorted({x["campaign"] for x in cases.values()}):
        for row in read(OUT / campaign / "results.json")["results"]:
            variants[row["candidate_id"]] = {name: row["variants"][k]["verdict"] for k, name in VARIANTS.items()}
    details = []
    changes = []
    for cid, label in gold.items():
        case = cases[cid]
        assert case["source_case"] == label["source_case"] and case["input_index"] == 0
        assert variants[cid]["Full"] == case["full"]
        assert variants[cid]["去补充搜索"] == case["frozen"]["CoSMiT"]
        assert [x["index"] for x in label["supplemental"]] == list(range(1, case["supplementary_inputs"]+1))
        assert set(case["tdl"].values()) == {"not-applicable-no-source-tdl"}
        common = dict(id=label["id"], candidate=cid, source=case["source_case"], api=case["source_api"],
                      origin="独立配对" if cid.startswith("paired-") else "恢复迁移",
                      direction=case["direction"], witness=case["witness"])
        for axis, title in AXES.items():
            baseline = case["frozen"].copy()
            if axis == "behavior":
                del baseline["IntentTester Target API"]
            else:
                baseline.update({"Direct LLM": case["direct_intent"], "Trace LLM": case["trace_intent"]})
            truth = label[axis]
            for extra in label["supplemental"]:
                assert truth == "不保持" or extra[axis] == truth
            disputed = label.get("before_adjudication", {}).get(axis) == "证据不足"
            for experiment, methods in [("基线", baseline), ("消融", variants[cid])]:
                for method, prediction in methods.items():
                    category = classify(truth, prediction, method)
                    details.append(dict(**common, axis=title, experiment=experiment, method=method,
                                        label=truth, prediction=prediction, category=category, adjudicated=disputed))
                    if experiment == "消融" and prediction != case["full"]:
                        initial = classify(truth, case["full"], "Full")
                        changes.append(dict(**common, axis=title, method=method, label=truth,
                                            transition="反驳转支持" if case["full"] == "refuted" else "支持转反驳",
                                            before=initial, after=category,
                                            effect="退化" if initial in CORRECT else "改善"))
    return details, changes


def main():
    details, changes = collect()
    grouped = defaultdict(list)
    for row in details:
        key = (row["experiment"], row["axis"], row["method"])
        for group in ["全部", row["origin"], row["direction"]]:
            grouped[group, *key].append(row)
        if not row["adjudicated"]:
            grouped["剔除本维度原未决", *key].append(row)
        alternative = row.copy()
        if row["axis"] == "行为" and row["adjudicated"]:
            alternative["category"] = classify("保持", row["prediction"], row["method"])
        grouped["最小二乘仅看残差", *key].append(alternative)
    metrics = [dict(group=g, experiment=e, axis=a, method=m, **score(values))
               for (g, e, a, m), values in grouped.items()]
    flips = []
    for axis in AXES.values():
        full = score(grouped["全部", "消融", axis, "Full"])
        correct = full["TP"] + full["TN"]
        for method in list(VARIANTS.values())[1:]:
            selected = [x for x in changes if x["axis"] == axis and x["method"] == method]
            counts = Counter(x["before"]+"_"+x["after"] for x in selected)
            regress = counts["TP_FN"] + counts["TN_FP"]
            improve = len(selected) - regress
            flips.append(dict(axis=axis, method=method, refuted_to_supported=counts["TP_FN"]+counts["FP_TN"],
                              supported_to_refuted=counts["TN_FP"]+counts["FN_TP"],
                              TP_FN=counts["TP_FN"], TN_FP=counts["TN_FP"], FP_TN=counts["FP_TN"],
                              FN_TP=counts["FN_TP"], regression=regress, improvement=improve,
                              regression_rate=ratio(regress, correct), improvement_rate=ratio(improve, full["n"]-correct)))
    DEST.mkdir(exist_ok=True, parents=True)
    save("metrics.csv", metrics)
    save("cases.csv", details)
    save("transitions.csv", changes)
    save("changes.csv", flips)
    report = ["# CRAFT 468 对程序的标注评估", "",
              "正类为不保持。按原始程序对编号连接，每对计一次。以冻结输入 0 对比基线。消融对全部登记输入取存在反例即不保持，已核对两维度的组级标签与输入 0 一致。", "",
              "CoSMiT 的同一判定分别对照两套标签。DLLens 检查输出差异，DocTer 检查源调用约束。两者在意图表中只作间接对照。IntentTester 仅使用目标 API 组件，缺源 TDL 的两项不适用。Direct 和 Trace 的意图均未决。", "",
              "覆盖率为确定判定占比。精确率、召回率和 F1 按确定判定计算。全体准确率分母含未决，末列召回率分母含未决正例。分母为零记 —。每组未决按真实正例、负例依次列出。", "",
              "标注含规则裁定，非独立人工终审。独立配对与恢复迁移的标签分布差异很大。公开测试标签和额外裁定探针未混入主比较。", "",
              "## 相对 Full 的变化", "", "|维度|配置|反驳转支持|支持转反驳|TP→FN|TN→FP|FP→TN|FN→TP|退化率|改善率|",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for row in flips:
        report.append("|"+"|".join(map(str,list(row.values())[:8]))+"|"+percent(row["regression_rate"])+"|"+percent(row["improvement_rate"])+"|")
    report += ["", "退化率分母为 Full 判对数，改善率分母为 Full 判错数。去源义务的 64 个新增反驳中 55 个受同位置 NaN 比较影响。补充搜索新增 6 对来自 3 个源用例。"]
    for group in dict.fromkeys(x["group"] for x in metrics):
        report += ["", "## "+group]
        for axis in AXES.values():
            report += ["", "### "+axis, "", "|实验|方法|N|TP/FP/FN/TN|未决+/−|覆盖率|精确率|召回率|F1|全体准确率|全正例召回率|",
                       "|---|---|---|---|---|---|---|---|---|---|---|"]
            for x in metrics:
                if x["group"] == group and x["axis"] == axis:
                    values = list(x.values())
                    fields = [x["experiment"],x["method"],str(x["n"]),"/".join(map(str,values[5:9])),
                              "/".join(map(str,values[9:11]))]
                    fields += [percent(x[k]) for k in ("coverage","precision","recall_decided","f1_decided","accuracy_all","recall_all_positives")]
                    report.append("|"+"|".join(fields)+"|")
    (DEST/"REPORT.md").write_text("\n".join(report)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
