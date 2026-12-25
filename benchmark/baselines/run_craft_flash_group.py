"""Run the frozen CRAFT model-baseline groups using the existing Flash transport."""

import json
from pathlib import Path

import run_deepseek_flash_group as grouped

ROOT = grouped.base.ROOT
CAMPAIGN = ROOT / "research-data/2026-12-10/craft-frozen-v1/model-baselines"


def overview():
    """Report progress and actual API usage without starting a worker."""
    base = grouped.base
    plan = base.read(grouped.PLAN)
    results_dir = base.OUT
    all_jobs = base.read(base.PREP / "jobs-manifest.json")
    terminal = {}
    for job in all_jobs:
        path = results_dir / (job["job_id"] + ".json")
        if path.is_file():
            terminal[job["job_id"]] = base.read(path)["status"]
    attempts = [base.read(path) for path in results_dir.glob("attempt-*.json")]
    counts = {}
    for attempt in attempts:
        usage = attempt.get("response", {}).get("usage")
        row = counts.setdefault(attempt["kind"], {
            "attempts": 0, "attempts_without_usage": 0,
            "prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0,
        })
        row["attempts"] += 1
        if not isinstance(usage, dict):
            row["attempts_without_usage"] += 1
            continue
        for field in ("prompt_tokens", "completion_tokens", "total_tokens"):
            row[field] += usage.get(field) or 0
    groups = []
    for group in plan["groups"]:
        states = [terminal.get(job_id) for job_id in group["jobs"]]
        groups.append({
            "group": group["group"], "planned": len(states),
            "completed": states.count("completed"), "failed": states.count("failed"),
            "pending": states.count(None),
        })
    return {
        "planned": len(all_jobs), "completed": sum(g["completed"] for g in groups),
        "failed": sum(g["failed"] for g in groups), "pending": len(all_jobs) - len(terminal),
        "all_finished": len(terminal) == len(all_jobs), "groups": groups,
        "usage_by_method": counts,
        "usage_totals": {field: sum(m[field] for m in counts.values()) for field in (
            "attempts", "attempts_without_usage", "prompt_tokens", "completion_tokens", "total_tokens"
        )},
    }


if __name__ == "__main__":
    import sys

    grouped.base.PREP = CAMPAIGN / "model-jobs"
    grouped.base.OUT = CAMPAIGN / "results"
    grouped.PLAN = grouped.base.PREP / "groups-4workers.json"
    if sys.argv[1:] == ["--overview"]:
        print(json.dumps(overview(), indent=2))
    else:
        grouped.main(worker_script=Path(__file__))
