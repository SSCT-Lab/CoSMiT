"""Build the frozen-fixture package and compare archived outputs for diagnosis."""

import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "unified-tests"
RESULTS = ROOT / "adaptation-results"
sys.path.insert(0, str(ROOT / "runtime/upstream"))
from experiments.code.shared.numeric_oracle import compare_output_files


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def file_reference(path):
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(path.read_bytes()).hexdigest()}


def inspect_checks(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {
        "assert_lines": [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assert)],
        "possible_checker_calls": [
            {"line": node.lineno, "callee": ast.unparse(node.func)}
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and any(term in ast.unparse(node.func).lower()
                    for term in ("assert", "allclose", "expect", "testing", "raises"))
        ],
    }


def build():
    cases = read(ROOT / "supplemental-candidates.json")
    atol = rtol = 1e-5
    rows = []
    diagnostics = []
    table = [
        "# CRAFT 复核子集适配清单", "",
        "每组沿用一个冻结输入和两端原始程序。输出诊断使用上游比较器，"
        "atol 与 rtol 均为 1e-5。外置人工审核的判据尚待逐组登记。", "",
        "|候选|源 API|方向|迁移程序来源|输出诊断|待核查条件|",
        "|---|---|---|---|---|---|",
    ]
    caveats = {
        "torch.empty_strided": "未初始化值不构成数值预期，应核查布局与 stride",
        "torch.nn.functional.dropout": "跨库随机掩码可能不同，应核查概率、缩放和训练模式",
        "tf.math.approx_max_k": "多输出与近似选择，需核查值、索引及并列项规则",
        "tf.linalg.lstsq": "核查 fast、正则化、求解方法和输入条件",
    }
    for case in cases:
        cid = case["case_id"]
        fixture = ROOT / "local-sources" / cid
        replay = (ROOT / case["replay_record"]).parent
        reverse = case["direction"] == "pytorch-to-tensorflow"
        worker = "experiments.code.shared.reverse.worker" if reverse else "baselines.fixed805_worker"
        programs = {side: file_reference(fixture / f"{side}.py") for side in ("source", "target")}
        for side, item in programs.items():
            if item["sha256"] != case[side]["code_sha256"]:
                raise ValueError(f"Changed program: {cid}/{side}")
        arrays = [
            file_reference(fixture / name)
            for name in (["inputs.npz"] if reverse else ["source.npz", "frozen_inputs.npz"])
        ]
        frozen = file_reference(fixture / "frozen_case.json")
        seed = read(fixture / "frozen_case.json").get("seed", 0)
        reference = {
            "arrays": file_reference(replay / "source/outputs.npz"),
            "structure": file_reference(replay / "source/outputs.json"),
            "origin": "local source replay",
        }
        caveat = caveats.get(case["source_api"], "核查参数、结构、边界条件及原生计算绑定")
        meta = {
            "candidate_id": cid,
            "source_case_id": case["source_case_id"],
            "source_api": case["source_api"],
            "direction": case["direction"],
            "source_framework": "torch" if reverse else "tensorflow",
            "target_framework": "tensorflow" if reverse else "torch",
            "generator": case["generator"],
            "program_stages": case["stages"],
            "upstream_commit": case["upstream_commit"],
            "programs": programs,
            "worker": worker,
            "input_count": 1,
            "source_checks": inspect_checks(fixture / "source.py"),
            "target_checks": inspect_checks(fixture / "target.py"),
            "intent_obligations": [],
            "intent_status": "source-test-obligations-not-registered",
            "reference_labels": {"behavior": None, "intent": None},
            "review_note": caveat,
        }
        inputs = [{
            "input_index": 0,
            "arguments": {"fixture_arrays": arrays, "frozen_invocation": frozen, "seed": seed},
            "source_reference": reference,
            "oracle_settings": {"purpose": "upstream numeric diagnostic", "atol": atol, "rtol": rtol},
            "changes": ["Invoke the unchanged programs through their upstream worker."],
        }]
        folder = PACKAGE / "candidates" / cid
        write(folder / "case.json", meta)
        write(folder / "inputs.json", inputs)
        rows.append(cid)
        comparison = compare_output_files(
            replay / "source/outputs.npz", replay / "target/outputs.npz", atol=atol, rtol=rtol
        )
        diagnostics.append({"candidate_id": cid, "source_api": case["source_api"], **comparison})
        state = "一致" if comparison["agrees"] else "有差异"
        table.append(
            f"|{cid}|{case['source_api']}|{case['direction']}|{case['generator']}|{state}|{caveat}|"
        )

    write(PACKAGE / "manifest.json", {
        "candidates": rows, "candidate_count": len(rows), "input_count": len(rows),
        "cohort": "upstream DLLens/MirrorFuzz review subset",
        "direction_counts": dict(Counter(case["direction"] for case in cases)),
        "generator_counts": dict(Counter(case["generator"] for case in cases)),
    })
    write(PACKAGE / "protocol.json", {
        "version": "craft-frozen-fixture-v1",
        "path_base": "CRAFT dataset root",
        "input_scope": "one unchanged frozen fixture per migrated program",
        "oracle_source": {
            "upstream_paths": ["baselines/configs/fixed700.json", "baselines/configs/fixed805.json"],
            "implementation": "runtime/upstream/experiments/code/shared/numeric_oracle.py",
            "atol": atol, "rtol": rtol, "used_for_S_or_P": False,
        },
        "intent_review_dimensions": [
            "core_operation", "tensor_data_and_structure", "parameters",
            "boundary_condition", "property_assertions", "no_bypass",
        ],
        "review_protocol_sources": [
            "baselines/reports/fixed700/intent_reviews/REVIEW_PROTOCOL.md",
            "baselines/reports/fixed805/intent_reviews/REVIEW_PROTOCOL.md",
        ],
        "reference_policy": "source runtime observation; no target outputs or review labels in input files",
    })
    write(RESULTS / "output-diagnostics.json", {
        "candidate_count": len(rows),
        "agrees": sum(d["agrees"] for d in diagnostics),
        "differs": sum(not d["agrees"] for d in diagnostics),
        "results": diagnostics,
    })
    (RESULTS / "ADAPTATIONS.md").write_text("\n".join(table) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
