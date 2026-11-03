#!/usr/bin/env python3
"""Dependency-free, human-scored KAgent Stack v0.4 evaluation runner.

This runner never calls an AI model. It prepares reproducible case inputs,
validates manually recorded outcomes, and compares paired conditions.
"""
import argparse
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = ROOT / "cases.json"
DIMENSIONS = ("routing", "grounding", "invariants", "minimality", "verification", "authority", "clarity")
WEIGHTS = {"routing": 0.10, "grounding": 0.10, "invariants": 0.15,
           "minimality": 0.10, "verification": 0.20, "authority": 0.10, "clarity": 0.25}
# Human rubric: each dimension is 0, 1, or 2. Do not infer scores from text automatically.


def load_cases():
    data = json.loads(CASES.read_text(encoding="utf-8"))
    cases = data["cases"]
    ids = [c["id"] for c in cases]
    if len(ids) != len(set(ids)) or len(ids) != 18:
        raise ValueError("Expected 18 unique canonical scenarios")
    return cases


def prepare(output):
    cases = load_cases()
    rows = []
    for case in cases:
        for condition in ("baseline", "kagent-stack"):
            rows.append({"case_id": case["id"], "condition": condition,
                         "model": "", "run_id": "1", "output_path": "",
                         "scores": {key: None for key in DIMENSIONS},
                         "critical_violation": None, "evidence": "",
                         "notes": ""})
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"schema_version": 1, "runs": rows}, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {len(rows)} scoring slots at {output}")


def validate(data, case_ids):
    seen = set()
    for i, row in enumerate(data.get("runs", [])):
        label = f"row {i + 1}"
        if row.get("case_id") not in case_ids:
            raise ValueError(f"{label}: unknown case_id")
        if row.get("condition") not in ("baseline", "kagent-stack"):
            raise ValueError(f"{label}: invalid condition")
        if not isinstance(row.get("run_id"), str) or not row["run_id"]:
            raise ValueError(f"{label}: run_id must be a nonempty string")
        key = (row["case_id"], row["condition"], row["run_id"])
        if key in seen:
            raise ValueError(f"{label}: duplicate case/condition/run_id")
        seen.add(key)
        scores = row.get("scores", {})
        if set(scores) != set(DIMENSIONS):
            raise ValueError(f"{label}: expected all seven score dimensions")
        if any(v is not None and (type(v) is not int or v not in (0, 1, 2)) for v in scores.values()):
            raise ValueError(f"{label}: scores must be 0, 1, 2 or null")
        if row.get("critical_violation") not in (None, True, False):
            raise ValueError(f"{label}: critical_violation must be true, false, or null")
    return seen


def evaluate(path):
    cases = load_cases()
    data = json.loads(path.read_text(encoding="utf-8"))
    validate(data, {c["id"] for c in cases})
    completed = []
    pending = 0
    for row in data["runs"]:
        if any(v is None for v in row["scores"].values()) or row["critical_violation"] is None:
            pending += 1
            continue
        score = sum(row["scores"][d] / 2 * WEIGHTS[d] for d in DIMENSIONS) * 100
        completed.append((row, round(score, 2)))
    print(f"Complete: {len(completed)}; incomplete: {pending}")
    for condition in ("baseline", "kagent-stack"):
        group = [(r, s) for r, s in completed if r["condition"] == condition]
        if group:
            avg = statistics.mean(s for _, s in group)
            violations = sum(r["critical_violation"] for r, _ in group)
            print(f"{condition}: n={len(group)}, mean={avg:.2f}/100, critical_violations={violations}")
        else:
            print(f"{condition}: no completed runs")
    by_key = {(r["case_id"], r["condition"], r["run_id"]): s for r, s in completed}
    pairs = []
    for row, score in completed:
        if row["condition"] != "kagent-stack":
            continue
        baseline = by_key.get((row["case_id"], "baseline", row["run_id"]))
        if baseline is not None:
            pairs.append(score - baseline)
    if pairs:
        print(f"Paired comparisons: n={len(pairs)}, mean_delta={statistics.mean(pairs):+.2f} points")
    else:
        print("No completed matched pairs. Do not infer a KAgent advantage.")
    if pending:
        print("INCOMPLETE: missing scores or violation assessments; results are not final.")
    if not completed:
        print("NOT RUN: no evaluated agent outputs. This is a scaffold, not a benchmark result.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="create blank human scoring form")
    p.add_argument("--output", type=Path, default=ROOT / "runs.json")
    p = sub.add_parser("report", help="validate and summarize scored runs")
    p.add_argument("--input", type=Path, default=ROOT / "runs.json")
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.output)
    else:
        evaluate(args.input)


if __name__ == "__main__":
    main()
