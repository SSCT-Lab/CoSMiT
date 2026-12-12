"""Publish a common index over validated native pairs and recovered migrations."""

from collections import Counter

from build_paired_unified import PACKAGE
from build_unified_tests import ROOT, file_reference, read, write


def observation(folder):
    return {
        "trace": file_reference(folder / "trace.json"),
        "arrays": file_reference(folder / "outputs.npz"),
        "structure": file_reference(folder / "outputs.json"),
    }


def main():
    manifest = read(PACKAGE / "manifest.json")
    inventory = read(PACKAGE / "source-inventory.json")
    validation = read(PACKAGE / "validation/summary.json")
    checked = {row["candidate_id"]: row for row in validation["results"]}
    entries = manifest["candidates"]
    if set(checked) != {e["candidate_id"] for e in entries if e["cohort"] == "paired-independent-craft-sources"}:
        raise ValueError("The validation run does not cover the planned pairs")
    ready = []
    for entry in entries:
        cid = entry["candidate_id"]
        case_path = ROOT / entry["case"]
        case = read(case_path)
        entry["inputs"] = file_reference(case_path.parent / "inputs.json")
        entry["case_sha256"] = file_reference(case_path)["sha256"]
        if cid in checked:
            result = checked[cid]
            passed = result["source_executed"] and result["target_executed"]
            evidence_folder = PACKAGE / "validation" / cid
            if not passed:
                entry["runtime_errors"] = {s: result[f"{s}_error"] for s in ("source", "target")
                                           if f"{s}_error" in result}
        else:
            evidence_folder = ROOT / "execution-recovery-2026-12-10" / cid
            replay = read(evidence_folder / "replay.json")
            passed = all(replay[s]["executed"] and replay[s]["exit_code"] == 0 for s in ("source", "target"))
        entry["direction"] = case["direction"]
        entry["source_case_id"] = case["source_case_id"]
        entry["source_api"] = case["source_api"]
        entry["runtime_status"] = "both-executed" if passed else "runtime-failure"
        entry["registered_input_count"] = case["input_count"]
        if passed:
            entry["source_reference"] = observation(evidence_folder / "source")
            entry["reference_labels"] = case["reference_labels"]
            ready.append(entry)
    status = {e["candidate_id"]: e["runtime_status"] for e in entries}
    for row in inventory:
        if row["pair_id"]:
            row["status"] = status[row["pair_id"]]
            if row["status"] == "runtime-failure":
                row["runtime_errors"] = next(e["runtime_errors"] for e in entries if e["candidate_id"] == row["pair_id"])
    write(PACKAGE / "source-inventory.json", inventory)
    manifest.update(
        source_inventory_status=dict(Counter(x["status"] for x in inventory)),
        executable_pair_count=len(ready),
        executable_counts_by_cohort=dict(Counter(e["cohort"] for e in ready)),
        executable_counts_by_direction=dict(Counter(e["direction"] for e in ready)),
        distinct_source_fixtures_in_executable_pairs=len({e["source_case_id"] for e in ready}),
        behavior_gold_count=0,
        intent_gold_count=0,
        output_files_are_observations=True,
    )
    write(PACKAGE / "manifest.json", manifest)
    write(PACKAGE / "execution-ready.json", {
        "scope": "paired replay on frozen inputs",
        "readiness": {"paired_replay": True, "formal_behavior_metrics": False,
                      "formal_intent_metrics": False, "supplemental_input_search": False},
        "candidates": ready,
    })
    columns = ["源案例", "方向", "源 API", "状态", "统一配对编号", "备注"]
    lines = ["# CRAFT 全部 1,505 个源案例的配对状态", "", "|" + "|".join(columns) + "|",
             "|" + "|".join(["---"] * len(columns)) + "|"]
    status_zh = {
        "both-executed": "双端执行成功", "runtime-failure": "已配对，运行失败",
        "parameter-adaptation-needed": "需要进一步适配",
        "upstream-api-lead-unverified": "有上游映射线索，待核对",
        "no-pair-in-current-mapping": "现有映射未找到候选",
    }
    for row in inventory:
        notes = [*row["blocked_reasons"], *row.get("runtime_errors", {}).values()]
        if not notes:
            notes = row["upstream_mapping_leads"]
        note = "；".join(notes).replace("|", "&#124;").replace("\n", " ")
        lines.append("|{}|{}|{}|{}|{}|{}|".format(
            row["source_case_id"], row["direction"], row["source_api"], status_zh[row["status"]],
            row["pair_id"] or "—", note,
        ))
    (PACKAGE / "PAIRING.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print({key: value for key, value in manifest.items() if key != "candidates"}, flush=True)


if __name__ == "__main__":
    main()
