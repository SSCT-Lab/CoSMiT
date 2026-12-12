"""Summarize the registered behavior-check ablation on the fixed CRAFT inputs."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import zipfile

from freeze_craft_and_replay import OUT, PACKAGE, digest, encode, read

DEST = OUT / "ablation"
REPLAY = DEST / "registered-behavior-replay"
SUPPORTED = "supported-on-tested-inputs"


def generic_state(result):
    # The existing observer provides the same, stability-checked shape/dtype
    # comparisons for both configurations. Element equality is undefined for
    # uninitialized storage and would require aligned masks for dropout.
    outcomes = [result["metadata_checks"][name]["outcome"] for name in ("shape", "dtype")]
    if "violation" in outcomes:
        # This localized study only uses the metadata controls to establish
        # support. A new negative would need its own repeated witness.
        raise ValueError(f"Unexpected metadata violation: {result['candidate_id']}")
    return SUPPORTED if all(outcome == "pass" for outcome in outcomes) else "undetermined"


def main():
    replay = read(REPLAY / "summary.json")
    package_hash = digest(PACKAGE.read_bytes())
    if replay["package_sha256"] != package_hash:
        raise ValueError("Replay package mismatch")
    with zipfile.ZipFile(PACKAGE) as archive:
        load = lambda name: json.loads(archive.read(name))
        rows = load("paired-unified/manifest.json")["candidates"]
        manifest = {row["candidate_id"]: row for row in rows}
        if len(manifest) != len(rows) or len(rows) != 468:
            raise ValueError("Unexpected candidate count")
        for row in rows:
            items = load(row["inputs"]["path"])
            case = load(row["case"])
            if len(items) != 1 or items[0]["input_index"] != 0:
                raise ValueError(f"Supplementary input coverage changed: {row['candidate_id']}")
            if case.get("intent_obligations") or any(case["source_checks"].values()):
                raise ValueError(f"Source obligation coverage changed: {row['candidate_id']}")
        registrations = load("unified-tests/behavior-obligations-reviewed.json")["cases"]
        expected = {
            row["candidate_id"] for row in registrations
            if set(row["checks"]) & {"requested-stride", "input-mutation-and-return-identity"}
        }
    results = []
    seen = set()
    for reference in replay["results"]:
        result = read(REPLAY / reference)
        cid = result["candidate_id"]
        if cid not in expected or cid in seen or manifest[cid]["source_case_id"] != result["source_case_id"]:
            raise ValueError(f"Unexpected replay row: {cid}")
        seen.add(cid)
        controls = generic_state(result)
        specialized = result["evidence_state"]
        if not result["traces"] or any(trace["outcome"] not in ("pass", "violation") for trace in result["traces"]):
            raise ValueError(f"Missing comparable observations: {cid}")
        full = "refuted" if specialized == "refuted" else SUPPORTED if specialized == controls == SUPPORTED else "undetermined"
        results.append({
            "candidate_id": cid, "source_api": result["source_api"], "source_case_id": result["source_case_id"],
            "with_registered_behavior_checks": full, "without_registered_behavior_checks": controls,
            "registered_failed_clause": result["failed_clause"],
            "shape_outcome": result["metadata_checks"]["shape"]["outcome"],
            "dtype_outcome": result["metadata_checks"]["dtype"]["outcome"],
            "replay_record": f"registered-behavior-replay/{Path(reference).as_posix()}",
        })
    if seen != expected or len(results) != replay["candidate_count"]:
        raise ValueError("Incomplete replay")

    by_api = defaultdict(list)
    for result in results:
        by_api[result["source_api"]].append(result)
    transitions = Counter((r["with_registered_behavior_checks"], r["without_registered_behavior_checks"]) for r in results)
    report = {
        "scope": "diagnostic ablation of registered API behavior checks on previously reviewed cases",
        "package_sha256": package_hash,
        "registered_api_behavior_cases": len(results),
        "distinct_source_fixtures": replay["distinct_source_fixtures"],
        "intent_ablation": {"applicable_candidates": 0, "reason": "no registered source test obligations"},
        "additional_probing_ablation": {"applicable_candidates": 0, "reason": "one frozen input per candidate"},
        "fresh_pairs": replay["pair_executions"],
        "model_calls": 0,
        "transitions": [{"from": a, "to": b, "count": n} for (a, b), n in sorted(transitions.items())],
        "results": results,
    }
    (DEST / "results.json").write_bytes(encode(report))

    lines = [
        "# CRAFT 冻结包的行为检查消融", "",
        f"冻结包含 {len(rows)} 组，每组一个已执行的固定输入。"
        f"本轮消融覆盖已有可执行 API 特定观察器的 {len(results)} 组，对应 "
        f"{replay['distinct_source_fixtures']} 个不同源输入。这些案例来自先前对输出差异的定向复核。", "",
        "两种配置使用相同双端程序、冻结输入和观察。保留特定检查时，同时要求返回形状、dtype、"
        "以及已登记的 stride 或原地操作行为符合要求。移除特定检查时只评估形状和 dtype。"
        "未初始化张量的元素值没有规定，dropout 的随机掩码也没有跨框架对齐。", "",
        "| 源 API | 组数 | 注册行为检查 refuted | 仅形状与 dtype 支持 | 反驳→支持 |",
        "|---|---:|---:|---:|---:|",
    ]
    for api, group in sorted(by_api.items()):
        counts = Counter((r["with_registered_behavior_checks"], r["without_registered_behavior_checks"]) for r in group)
        refuted = sum(n for (full, _), n in counts.items() if full == "refuted")
        supported = sum(n for (_, control), n in counts.items() if control == SUPPORTED)
        lines.append(f"| `{api}` | {len(group)} | {refuted} | {supported} | {counts['refuted', SUPPORTED]} |")
    lines.extend([
        "", f"新采集 {replay['pair_executions']} 次双端执行记录，包含首次观察和差异复验。"
        "移除特定检查的配置复用同一批形状和 dtype 观察。逐案判定见 [results.json](results.json)。",
        "", "全量语料缺少登记的源测试义务，所以旧实验中的去源测试义务消融暂不适用。"
        "每组只有一个冻结输入，当前补充探针数为零，无法比较补充搜索的检出收益。"
        "当前结果描述这批定向样本中的检出差异，准确率、召回率和 F1 需要适用的独立标注。",
    ])
    (DEST / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(report["transitions"]))


if __name__ == "__main__":
    main()
