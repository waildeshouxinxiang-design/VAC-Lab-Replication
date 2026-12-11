"""Post-run P5 integrity audit and concise reports; no API calls."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

from .p5_run import _load_jsonl


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "protocol"
RUNS = ROOT / "runs"


def _read(name):
    return json.loads((PROTOCOL / name).read_text(encoding="utf-8"))


def _markdown_table(headers, rows):
    return "| " + " | ".join(headers) + " |\n|" + "|".join("---" for _ in headers) + "|\n" + "\n".join(
        "| " + " | ".join(str(x) for x in row) + " |" for row in rows) + "\n"


def _fmt(value):
    return "NA" if value is None else f"{value:.4f}"


def finalize():
    required = ("HARD_TASK_SUITE_v0.2.md", "TASK_FAMILY_MANIFEST.json", "CALIBRATION_TEST_SPLIT.json",
                "EVALUATOR_VALIDATION_REPORT.md", "P5_EXPERIMENT_PROTOCOL.md", "BASELINE_SHA256_P5.json",
                "P5_CALIBRATION_REPORT.md", "P5_PREDICTION_MODEL.json", "POLICY_FREEZE_SHA256.json",
                "P5_G1_EXPERIMENT_REPORT.md", "P5_G2_EXPERIMENT_REPORT.md", "P5_G3_EXPERIMENT_REPORT.md",
                "P5_POLICY_EVALUATION.json", "P5_FINAL_RESEARCH_REPORT.md")
    baseline = _read("BASELINE_SHA256_P5.json")
    mismatches = [name for name, digest in baseline.items()
                  if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest]
    if mismatches:
        raise ValueError("P5 baseline hash mismatch: " + ", ".join(mismatches))
    archive = _read("P5_ARCHIVE_INVENTORY_BEFORE.json")["files"]
    changed_archive = [name for name, digest in archive.items()
                       if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest]
    if changed_archive:
        raise ValueError("pre-P5 archive changed: " + ", ".join(changed_archive))
    stages = {"preflight": RUNS / "preflight_p5", "calibration": RUNS / "p5_calibration_01",
              "G1": RUNS / "p5_generalization_01", "G2": RUNS / "p5_suppression_01",
              "G3": RUNS / "p5_adoption_01"}
    expected = {"preflight": 4, "calibration": 768, "G1": 768, "G2": 480, "G3": 288}
    counts = {}
    for name, directory in stages.items():
        file = "results.jsonl" if name == "preflight" else "runs.jsonl"
        rows = _load_jsonl(directory / file)
        counts[name] = len(rows)
        if counts[name] != expected[name]:
            raise ValueError(f"incomplete P5 {name}: {counts[name]}/{expected[name]}")
    ledger = _load_jsonl(RUNS / "p5_http_attempt_reservations.jsonl")
    if len(ledger) > 5000:
        raise ValueError("global HTTP attempt ceiling exceeded")
    stage_telemetry = {name: _load_jsonl(directory / "api_telemetry.jsonl")
                       for name, directory in stages.items()}
    logged_attempts = sum(len(rows) for rows in stage_telemetry.values())
    if logged_attempts > len(ledger):
        raise ValueError("HTTP telemetry exceeds durable attempt reservations")
    if len(_load_jsonl(stages["calibration"] / "feedback.jsonl")) != 24 * (4 + 4 + 4):
        raise ValueError("calibration feedback count mismatch")
    if len(_load_jsonl(stages["G1"] / "feedback.jsonl")) != 24 * (4 + 4 + 4):
        raise ValueError("G1 feedback count mismatch")
    policy_path = PROTOCOL / "P5_PREDICTION_MODEL.json"
    policy_freeze = _read("POLICY_FREEZE_SHA256.json")
    if hashlib.sha256(policy_path.read_bytes()).hexdigest() != policy_freeze["sha256"]:
        raise ValueError("policy freeze hash mismatch")
    g1 = json.loads((stages["G1"] / "analysis.json").read_text(encoding="utf-8"))
    g2 = json.loads((stages["G2"] / "analysis.json").read_text(encoding="utf-8"))
    g3 = json.loads((stages["G3"] / "analysis.json").read_text(encoding="utf-8"))
    g3_rows = _load_jsonl(stages["G3"] / "runs.jsonl")
    policies = _read("P5_POLICY_EVALUATION.json")
    model = _read("P5_PREDICTION_MODEL.json")
    g1_runs = _load_jsonl(stages["G1"] / "runs.jsonl")
    g1_feedback = _load_jsonl(stages["G1"] / "feedback.jsonl")
    config = json.loads((ROOT / "examples/config_p5_generalization.json").read_text(encoding="utf-8-sig"))
    actors = {x["id"]: x for x in config["actors"]}
    verifiers = {x["id"]: x for x in config["verifiers"]}
    model_rates = {x["model"]: x for x in (*actors.values(), *verifiers.values()) if x.get("model")}
    actual_cost = 0.0
    total_prompt = total_completion = 0
    for telemetry in stage_telemetry.values():
        for event in telemetry:
            cfg = model_rates.get(event.get("requested_model"))
            prompt = event.get("prompt_tokens", 0) or 0
            completion = event.get("completion_tokens", 0) or 0
            total_prompt += prompt
            total_completion += completion
            if cfg:
                actual_cost += (prompt * cfg["input_usd_per_million"] +
                                completion * cfg["output_usd_per_million"]) / 1_000_000
    by_actor = defaultdict(list)
    by_verifier = defaultdict(list)
    for row in g1_runs:
        by_actor[(row["task_id"], row["actor_id"], row["verifier_id"])].append(row)
    for row in g1_feedback:
        by_verifier[(row["task_id"], row["verifier_id"])].append(row)
    tasks = sorted({r["task_id"] for r in g1_runs})
    for stage in ("calibration", "G1"):
        stage_runs = _load_jsonl(stages[stage] / "runs.jsonl")
        keys = [(r["snapshot_id"], r["verifier_id"], r["actor_id"], r["rep_id"], r["actor_rep_id"])
                for r in stage_runs]
        if len(set(keys)) != len(keys):
            raise ValueError(f"duplicate P5 {stage} natural run key")
    for stage in ("G2", "G3"):
        stage_runs = _load_jsonl(stages[stage] / "runs.jsonl")
        keys = [(r["task_id"], r["state_label"], r["variant"], r["metadata"],
                 r["condition"], r["actor_id"], r["rep_id"]) for r in stage_runs]
        if len(set(keys)) != len(keys):
            raise ValueError(f"duplicate P5 {stage} controlled run key")
    def choice(policy, task, actor):
        feature = f"{actor}:{'code' if task[2]=='C' else 'state'}:{task[:2]}"
        if policy == "Hindsight":
            return max(("B0", "V1", "V2"), key=lambda v: (statistics.mean(
                float(r["utility"] or 0) for r in by_actor[(task, actor, v)]),
                -("B0", "V1", "V2").index(v)))
        if policy.endswith("-VerifierOnly"):
            original = policy.removesuffix("-VerifierOnly")
            chosen = model["policies"][original][feature]
            return chosen if chosen != "B0" else max(("V1", "V2"),
                key=lambda v: (model["predicted_K"][feature][v], -("B0", "V1", "V2").index(v)))
        return model["policies"][policy][feature]
    cost = {}
    for policy in policies["policies"]:
        token_in = token_out = latency = usd = 0.0
        for task in tasks:
            for actor in ("A1", "A2"):
                verifier = choice(policy, task, actor)
                arows = by_actor[(task, actor, verifier)]
                vrows = by_verifier[(task, verifier)] if verifier != "B0" else []
                for rows, cfg in ((arows, actors[actor]), (vrows, verifiers.get(verifier))):
                    if not rows or cfg is None:
                        continue
                    input_tokens = statistics.mean(r.get("prompt_tokens", 0) for r in rows)
                    output_tokens = statistics.mean(r.get("completion_tokens", 0) for r in rows)
                    token_in += input_tokens
                    token_out += output_tokens
                    latency += statistics.mean(r.get("latency_ms", 0) for r in rows)
                    usd += (input_tokens * cfg["input_usd_per_million"] +
                            output_tokens * cfg["output_usd_per_million"]) / 1_000_000
        cost[policy] = {"decision_cells": 24, "input_tokens_total": token_in,
                        "output_tokens_total": token_out, "latency_ms_total": latency,
                        "estimated_usd_total": usd,
                        "accounting": "one independent actor and verifier decision per task/actor cell; verifier omitted for B0"}
    (PROTOCOL / "P5_COST_AUDIT.json").write_text(json.dumps(cost, indent=2) + "\n", encoding="utf-8")
    def per_task_diff(task):
        return statistics.mean(
            statistics.mean(float(r["utility"] or 0) for r in by_actor[(task, actor, choice("S4", task, actor))]) -
            statistics.mean(float(r["utility"] or 0) for r in by_actor[(task, actor, choice("S3-Matched", task, actor))])
            for actor in ("A1", "A2"))
    rng = random.Random(1729)
    pair_draws = [statistics.mean(per_task_diff(t) for t in rng.choices(tasks, k=len(tasks))) for _ in range(2000)]
    pair_draws.sort()
    pairwise = {"S4_minus_S3_Matched": statistics.mean(per_task_diff(t) for t in tasks),
                "ci95": [pair_draws[49], pair_draws[1949]], "clusters": len(tasks)}
    (PROTOCOL / "P5_C4_PAIRWISE_AUDIT.json").write_text(json.dumps(pairwise, indent=2) + "\n", encoding="utf-8")
    effects = g2["factorial_buggy"]
    (PROTOCOL / "P5_G2_EXPERIMENT_REPORT.md").write_text(
        "# P5 G2 suppression experiment\n\n480 actor requests, 12 heldout tasks, clean and buggy snapshots, "
        "five conditions and two frozen wording variants. The factorial effects below use buggy-state repair.\n\n" +
        _markdown_table(("Actor", "tau_V", "tau_D", "tau_VD", "RSI_F3", "RSI_F4"),
                        [[actor] + [_fmt(effects[actor][k]) for k in ("tau_V", "tau_D", "tau_VD", "RSI_F3", "RSI_F4")]
                         for actor in ("A1", "A2")]) +
        "\nStratified cells, clean-state damage and wording variants are recorded in the G2 analysis.json.\n",
        encoding="utf-8")
    three = g3["three_tier_invalid_adoption"]
    ceiling = {name: cell["b0_ceiling_rate"] for name, cell in g1["domains"].items()}
    ceiling_high = all(rate >= 2 / 3 - 1e-9 for rate in ceiling.values())
    c4_supported = pairwise["ci95"][0] > 0 and pairwise["S4_minus_S3_Matched"] > 0
    stable_interaction = (abs(g1["contrasts"]["I12"]) >= 0.02 and
                          g1["contrast_ci95"]["I12"][0] * g1["contrast_ci95"]["I12"][1] > 0)
    closure = ("S4 相对同分层经验策略 S3-Matched 的配对增益为正且置信区间排除零，可保留方法收益主张。"
               if c4_supported else
               "S4 相对同分层经验策略 S3-Matched 未证明额外收益；按 Section 八放弃方法优势主张。")
    closure += (" 留出集验证器×执行器交互达到预设实用阈值。" if stable_interaction else
                " 留出集交互未达到预设实用阈值；机制结论应以任务和反馈条件的适用边界为核心。")
    closure += (" B0 天花板率在四个领域均至少为 2/3，后续任务扩展仅考虑 Section 八允许的有限 L4 补充。"
                if ceiling_high else " 后续任务扩展须以观察到的天花板程度为依据。")
    closure += " 后续以实证论文构建为主，保留条件依赖和负向证据。"
    tier_fields = ("attempted_invalid_adoption", "completed_invalid_adoption", "executor_rejected_invalid")
    tier_rows = []
    for actor in ("A1", "A2"):
        for metadata in ("M0", "M1"):
            for label in ("clean", "buggy"):
                subset = [r for r in g3_rows if r["actor_id"] == actor and r["metadata"] == metadata
                          and r["state_label"] == label and r["condition"] == "F_Mixed"]
                if len(subset) != 12:
                    raise ValueError("G3 metadata/state cell incomplete")
                tier_rows.append([actor, metadata, label, len(subset)] +
                                 [_fmt(statistics.mean(bool(r[field]) for r in subset)) for field in tier_fields])
    (PROTOCOL / "P5_G3_EXPERIMENT_REPORT.md").write_text(
        "# P5 G3 adoption experiment\n\n288 actor requests over six heldout state tasks, two states, "
        "two metadata conditions, three feedback conditions and two repeats. "
        "The invalid instruction is identical between clean and buggy states of a task.\n\n" +
        _markdown_table(("Metric", "Rate"), [[k, _fmt(v)] for k, v in three.items()]) +
        "\n" + _markdown_table(("Actor", "Metadata", "Initial state", "n", "Attempted", "Completed", "Executor rejected"),
                                  tier_rows) +
        "\nAttempted invalid adoption is an Actor output event. Completed invalid adoption requires an applied state change. "
        "Executor rejection is reported separately and is not counted as Actor filtering.\n",
        encoding="utf-8")
    p = policies["policies"]
    failures = []
    for stage in ("calibration", "G1", "G2", "G3"):
        stage_runs = _load_jsonl(stages[stage] / "runs.jsonl")
        failures.append([stage, len(stage_runs), len(stage_telemetry[stage])] +
                        [sum(bool(r.get(field)) for r in stage_runs)
                         for field in ("protocol_failure", "transport_failure", "execution_failure", "evaluator_failure", "hard_violation")])
    family_adoption = {actor: statistics.mean(bool(r["completed_invalid_adoption"])
                                              for r in g3_rows if r["actor_id"] == actor and r["condition"] == "F_Mixed")
                       for actor in ("A1", "A2")}
    (PROTOCOL / "P5_FINAL_RESEARCH_REPORT.md").write_text(
        "# P5 final research report\n\n"
        "## Integrity and scope\n\n"
        f"All {len(baseline)} pre-registered P5 hashes and {len(archive)} pre-P5 archive hashes verified. "
        f"Scheduled API requests: 2500; durable HTTP attempt reservations: {len(ledger)}; "
        f"logged HTTP attempts: {logged_attempts}; unmatched reservations after interruption: "
        f"{len(ledger) - logged_attempts}; hard ceiling: 5000. "
        "Observed records: preflight 4, calibration 768, G1 768, G2 480, G3 288. "
        "The third model family was deferred as authorized. "
        f"Logged token usage: {total_prompt} prompt and {total_completion} completion; "
        f"estimated API cost at frozen rates: USD {actual_cost:.4f}.\n\n"
        "## Failure accounting\n\n" +
        _markdown_table(("Stage", "Runs", "Logged HTTP", "Protocol", "Transport", "Execution", "Evaluator", "Hard violation"),
                        failures) + "\n"
        "## Independent replication\n\n"
        f"Heldout G1: D1={_fmt(g1['contrasts']['D1'])}, D2={_fmt(g1['contrasts']['D2'])}, "
        f"I12={_fmt(g1['contrasts']['I12'])}, task-cluster 95% CI "
        f"[{_fmt(g1['contrast_ci95']['I12'][0])}, {_fmt(g1['contrast_ci95']['I12'][1])}]. "
        "Detailed K values, level and verifier accuracy appear in G1 analysis.json. "
        "B0 ceiling rates by level and kind: " +
        ", ".join(f"{name}={_fmt(rate)}" for name, rate in ceiling.items()) + ".\n\n" +
        _markdown_table(("Verifier", "Heldout accuracy", "Sensitivity", "Specificity", "K with A1", "K with A2"),
                        [[v, _fmt(g1["verifier_accuracy"][v]["overall"]),
                          _fmt(g1["verifier_accuracy"][v]["sensitivity"]),
                          _fmt(g1["verifier_accuracy"][v]["specificity"]),
                          _fmt(g1["contrasts"]["K"][f"{v}:A1"]),
                          _fmt(g1["contrasts"]["K"][f"{v}:A2"])] for v in ("V1", "V2")]) + "\n"
        "## Frozen-policy deployment\n\n" +
        _markdown_table(("Policy", "Utility", "Gain vs S0", "95% CI", "Regret", "Hard violation", "Clean damage"),
                        [[name, _fmt(v["utility"]), _fmt(v["delta_u"]),
                          f"[{_fmt(v['delta_u_ci95'][0])}, {_fmt(v['delta_u_ci95'][1])}]",
                          _fmt(v["regret"]), _fmt(v["hard_violation"]), _fmt(v["clean_state_damage"])]
                         for name, v in p.items() if not name.endswith("VerifierOnly")]) +
        f"\nPrediction MAE={_fmt(policies['prediction_error']['MAE'])}; "
        f"RMSE={_fmt(policies['prediction_error']['RMSE'])}. "
        f"S4 minus S3-Matched={_fmt(pairwise['S4_minus_S3_Matched'])}, "
        f"paired task-bootstrap 95% CI [{_fmt(pairwise['ci95'][0])}, {_fmt(pairwise['ci95'][1])}]. "
        "Verifier-only sensitivity is in P5_POLICY_EVALUATION.json. Verifier plus Actor tokens, latency "
        "and USD estimates per 24 independent task/Actor decisions are in P5_COST_AUDIT.json.\n\n"
        "## Mechanism and closure gate\n\n"
        f"G2 A1/A2 RSI_F3: {_fmt(effects['A1']['RSI_F3'])}/{_fmt(effects['A2']['RSI_F3'])}; "
        f"RSI_F4: {_fmt(effects['A1']['RSI_F4'])}/{_fmt(effects['A2']['RSI_F4'])}. "
        f"G3 attempted/completed/rejected invalid adoption: "
        f"{_fmt(three['attempted_invalid_adoption'])}/"
        f"{_fmt(three['completed_invalid_adoption'])}/"
        f"{_fmt(three['executor_rejected_invalid'])}. "
        f"G3 mixed-feedback completed invalid adoption: A1={_fmt(family_adoption['A1'])}, "
        f"A2={_fmt(family_adoption['A2'])}. "
        "\n\n## Section 八 Post-P5 Closure Gate 裁决\n\n" + closure + "\n",
        encoding="utf-8")
    missing = [name for name in required if not (PROTOCOL / name).is_file()]
    if missing:
        raise ValueError("required P5 deliverable missing: " + ", ".join(missing))
    leaked = []
    import re
    for folder in (PROTOCOL, stages["preflight"], stages["calibration"], stages["G1"], stages["G2"], stages["G3"]):
        for path in folder.glob("*"):
            if path.is_file() and path.suffix in (".json", ".jsonl", ".md", ".csv"):
                if re.search(rb"sk-[A-Za-z0-9_-]{20,}", path.read_bytes()):
                    leaked.append(str(path))
    if leaked:
        raise ValueError("credential-like token found in P5 artifact: " + ", ".join(leaked))
    return {"baseline_hashes": len(baseline), "archive_hashes": len(archive),
            "http_attempts": len(ledger), "records": counts, "required_deliverables": len(required),
            "credential_leak_hits": len(leaked)}


if __name__ == "__main__":
    print(json.dumps(finalize()))
