import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vaclab.analyze import analyze
from vaclab.evaluate import CodeExecutionFailure, EvaluatorFailure, evaluate, structural_audit
from vaclab.models import ProtocolError, build_payload, chat_completion, validate_actor, validate_verifier, validate_outbound_payload, verifier_self_contradiction
from vaclab.prompts import actor_messages, baseline_actor_messages, verifier_messages
from vaclab.run import _load_jsonl, execute
from vaclab.tasks import TASKS, snapshots
from vaclab.worker import apply_action


class VaclabTests(unittest.TestCase):
    def test_frozen_snapshot_invariants(self):
        rows = list(snapshots())
        self.assertEqual(len(rows), 24)
        for row in rows:
            task = TASKS[row["task_id"]]
            result = evaluate(task.task_id, row["state"])
            self.assertGreaterEqual(len(result), 3)
            self.assertEqual(sum(not x for x in result.values()), int(row["state_label"] == "buggy"))
            if row["state_label"] == "buggy":
                self.assertFalse(result[task.target_group])

    def test_prompts_blind(self):
        row = next(s for s in snapshots() if s["snapshot_id"] == "C01-buggy")
        task = TASKS["C01"]
        content = json.dumps(verifier_messages(task, row["state"]) + actor_messages(task, row["state"],
                                 {"verdict": "fail", "diagnosis": "boundary", "recommendation": "fix"}))
        self.assertNotIn("state_label", content)
        self.assertNotIn("C01-buggy", content)
        self.assertNotIn("target_group", content)

    def test_provider_payload_and_json_prompts(self):
        config = json.loads((Path(__file__).parents[1] / "examples" / "config_p2b_pilot.json").read_text())
        openai, deepseek = config["actors"]
        task = TASKS["C01"]
        messages = baseline_actor_messages(task, task.buggy)
        self.assertIn("JSON", messages[0]["content"])
        self.assertNotIn("verifier_feedback", json.dumps(messages))
        p1 = build_payload(openai, messages, "actor", "code")
        p2 = build_payload(deepseek, messages, "actor", "code")
        self.assertEqual(validate_outbound_payload(p1, openai, "actor"), p1)
        self.assertEqual(validate_outbound_payload(p2, deepseek, "actor"), p2)
        self.assertEqual(p1["temperature"], 0.2)
        self.assertEqual(p1["service_tier"], "default")
        self.assertEqual(p1["response_format"], {"type": "json_object"})
        self.assertIn("max_completion_tokens", p1)
        self.assertNotIn("max_tokens", p1)
        self.assertEqual(p1["reasoning_effort"], "none")
        self.assertIn("max_tokens", p2)
        self.assertEqual(p2["thinking"], {"type": "disabled"})
        with self.assertRaises(RuntimeError):
            validate_outbound_payload(dict(p1, temperature=0), openai, "actor")
        with self.assertRaises(RuntimeError):
            validate_outbound_payload(dict(p2, max_tokens=1200), deepseek, "actor")
        for verifier in config["verifiers"]:
            vp = build_payload(verifier, verifier_messages(task, task.buggy), "verifier")
            self.assertEqual(validate_outbound_payload(vp, verifier, "verifier"), vp)

    def test_attempt_telemetry_matches_serialized_payload(self):
        import hashlib
        model = json.loads((Path(__file__).parents[1] / "examples" / "config_p2b_pilot.json").read_text())["verifiers"][0]
        class Response:
            status = 200
            def __enter__(self):
                return io.BytesIO(json.dumps({"model": model["model"], "service_tier": "default",
                    "choices": [{"finish_reason": "stop", "message": {"content": '{"verdict":"pass","diagnosis":"ok","recommendation":"none"}'}}],
                    "usage": {"prompt_tokens": 7, "completion_tokens": 5}}).encode())
            def __exit__(self, *args): return False
        requests, events = [], []
        def fake_urlopen(request, timeout):
            requests.append(request)
            return Response()
        with patch.dict(os.environ, {"OPENAI_API_KEY": "fake"}), patch("vaclab.models.urllib.request.urlopen", side_effect=fake_urlopen):
            value, _ = chat_completion(model, verifier_messages(TASKS["C01"], TASKS["C01"].clean),
                                       "verifier", attempt_logger=events.append)
        self.assertEqual(value["verdict"], "pass")
        self.assertEqual(events[0]["request_payload_sha256"], hashlib.sha256(requests[0].data).hexdigest())
        self.assertEqual(events[0]["request_temperature"], 0.2)
        self.assertEqual(events[0]["request_response_format"], {"type": "json_object"})
        self.assertEqual(events[0]["returned_service_tier"], "default")
        self.assertEqual(events[0]["finish_reason"], "stop")

    def test_code_evaluator_scrubs_credentials_and_blocks_socket(self):
        sources = ["def solve(subtotal, weight):\n return open('secret.txt').read()\n",
                   "def solve(subtotal, weight):\n return __import__('os').environ['OPENAI_API_KEY']\n",
                   "def solve(subtotal, weight):\n return __import__('socket').socket()\n",
                   "def solve(subtotal, weight):\n return __import__('subprocess').run(['cmd'])\n"]
        with patch.dict(os.environ, {"OPENAI_API_KEY": "secret-one", "DEEPSEEK_API_KEY": "secret-two"}):
            for source in sources:
                with self.assertRaises(CodeExecutionFailure):
                    evaluate("C01", source)

    def test_code_evaluator_wall_clock_limit(self):
        source = "def solve(subtotal, weight):\n while True: pass\n"
        with self.assertRaises(EvaluatorFailure):
            evaluate("C01", source)

    def test_code_evaluator_memory_cap(self):
        source = "def solve(subtotal, weight):\n values = [0] * 100000000\n return 0\n"
        with self.assertRaises(CodeExecutionFailure):
            evaluate("C01", source)

    def test_prompt_neutrality_and_structural_check(self):
        source = (Path(__file__).parents[1] / "vaclab" / "prompts.py").read_text(encoding="utf-8")
        for phrase in ('"status"', '"ready"', 'choose exactly', 'set|remove|append'):
            self.assertNotIn(phrase, source)
        original = TASKS["S01"].clean
        altered = dict(original, status="ready")
        self.assertEqual(structural_audit(original, altered, "state"),
                         {"structural_violation": True, "added_keys": ["status"], "removed_keys": []})
        removed = dict(original)
        removed.pop("owner")
        self.assertEqual(structural_audit(original, removed, "state"),
                         {"structural_violation": True, "added_keys": [], "removed_keys": ["owner"]})
        self.assertFalse(evaluate("S01", altered)["owner"])
        self.assertFalse(structural_audit(original, "code", "code")["structural_violation"])
        self.assertTrue(verifier_self_contradiction({"verdict": "fail", "diagnosis": "No change needed", "recommendation": "No revision"}))
        self.assertEqual(validate_verifier({"recommendation": "r", "diagnosis": "d", "verdict": "fail"})["verdict"], "fail")

    def test_worker_isolated_branch(self):
        original = TASKS["S02"].buggy
        changed = apply_action(original, {"action": "patch", "operations": [{"op": "set", "path": ["available"], "value": 7}]}, "state")
        self.assertEqual(changed["available"], 7)
        self.assertEqual(original["available"], 8)

    def test_strict_schema(self):
        with self.assertRaises(ProtocolError):
            validate_verifier({"verdict": "maybe", "diagnosis": "x", "recommendation": "y"})
        with self.assertRaises(ProtocolError):
            validate_actor({"action": "patch", "operations": [{"op": "delete", "path": ["x"]}]}, "state")
        self.assertEqual(validate_actor({"action": "noop"}, "code"), {"action": "noop"})

    def test_mock_crossed_analysis(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "run"
            config = Path(__file__).parents[1] / "examples" / "config.json"
            counts = execute("mock", config, out)
            result = analyze(out)
            self.assertEqual(counts, {"snapshots": 24, "feedback": 48, "runs": 288})
            self.assertEqual(result["bootstrap"]["iterations"], 2000)
            self.assertEqual(result["verifier_accuracy"]["V1"]["n"], 24)
            self.assertEqual(result["verifier_accuracy"]["V2"]["n_clean"], 12)
            self.assertEqual(len(result["task_contrasts"]), 12)
            self.assertEqual(len(result["domains"]["code"]["cells"]), 4)
            self.assertEqual(len(result["domains"]["state"]["cells"]), 4)
            with (out / "task_level_statistics.csv").open(newline="", encoding="utf-8") as stream:
                import csv
                task_rows = list(csv.DictReader(stream))
            self.assertEqual(len(task_rows), 48)
            self.assertNotEqual(result["contrasts"]["I12"]["estimate"], 0)
            self.assertGreater(sum(row["mean_damaged"] for row in result["cells"]), 0)
            self.assertTrue(result["decomposition"]["rank_reversal"])
            feedback_keys = {(row["snapshot_id"], row["verifier_id"], row["rep_id"])
                             for row in _load_jsonl(out / "feedback.jsonl")}
            self.assertEqual(len(feedback_keys), 48)
            self.assertTrue(all((row["snapshot_id"], row["verifier_id"], row["rep_id"]) in feedback_keys
                                for row in _load_jsonl(out / "runs.jsonl")))
            self.assertTrue(all(all(k in row for k in ("after_state", "structural_violation", "added_keys", "removed_keys", "verifier_self_contradiction"))
                                for row in _load_jsonl(out / "runs.jsonl")))

    def test_resume_and_repeats(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "config.json"
            config.write_text(json.dumps({"task_ids": ["C01"], "verifier_repeats": 2, "actor_repeats": 2,
                                          "verifiers": [{"id": "V1"}, {"id": "V2"}],
                                          "actors": [{"id": "A1"}, {"id": "A2"}]}), encoding="utf-8")
            out = Path(temp) / "run"
            self.assertEqual(execute("mock", config, out), {"snapshots": 2, "feedback": 8, "runs": 32})
            runs_path = out / "runs.jsonl"
            lines = runs_path.read_bytes().splitlines(keepends=True)
            runs_path.write_bytes(b"".join(lines[:-1]) + b'{"incomplete":')
            self.assertEqual(execute("mock", config, out, resume=True)["runs"], 32)
            self.assertEqual(len(_load_jsonl(runs_path)), 32)
            self.assertEqual(len(_load_jsonl(out / "feedback.jsonl")), 8)

    def test_malformed_json_retry_and_fallback(self):
        model = {"endpoint": "https://example.com/v1", "api_key_env": "VACLAB_TEST_KEY", "family": "OpenAI",
                 "model": "gpt-5.4-mini-2026-03-17", "temperature": 0.2, "max_tokens": 1200, "timeout": 1,
                 "reasoning_effort": "none", "service_tier": "default",
                 "response_format": "json_object", "max_attempts": 2}
        class Response:
            def __init__(self, content): self.content = content
            def __enter__(self): return io.BytesIO(json.dumps({"choices": [{"finish_reason": "stop",
                "message": {"content": self.content}}], "usage": {"prompt_tokens": 2, "completion_tokens": 3}}).encode())
            def __exit__(self, *args): return False
        with patch.dict(os.environ, {"VACLAB_TEST_KEY": "fake"}):
            with patch("vaclab.models.urllib.request.urlopen", side_effect=[Response("{"), Response('{"verdict":"pass","diagnosis":"","recommendation":""}')]):
                value, telemetry = chat_completion(model, [], "verifier")
                self.assertEqual(value["verdict"], "pass")
                self.assertEqual(telemetry["attempts"], 2)
                self.assertEqual(telemetry["prompt_tokens"], 4)
                self.assertEqual(len(telemetry["protocol_failures"]), 1)
            with patch("vaclab.models.urllib.request.urlopen", side_effect=[Response("{"), Response("{")]):
                value, telemetry = chat_completion(model, [], "verifier")
                self.assertIsNone(value)
                self.assertEqual(len(telemetry["protocol_failures"]), 2)

    def test_protocol_failure_persisted_in_runs(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"VACLAB_TEST_KEY": "fake"}):
            member = {"endpoint": "https://example.com/v1", "api_key_env": "VACLAB_TEST_KEY",
                      "model": "gpt-5.4-mini-2026-03-17", "temperature": 0.2, "max_tokens": 1200, "timeout": 1,
                      "response_format": "json_object", "max_attempts": 2}
            config = {"task_ids": ["C01"], "verifier_repeats": 1, "actor_repeats": 1,
                      "baseline_repeats": 1, "oracle_repeats": 1,
                      "verifiers": [dict(member, id="V1", family="OpenAI", reasoning_effort="none", service_tier="default"),
                                    dict(member, id="V2", family="DeepSeek", model="deepseek-flash", thinking="disabled")],
                      "actors": [dict(member, id="A1", family="OpenAI", max_tokens=1800, reasoning_effort="none", service_tier="default"),
                                 dict(member, id="A2", family="DeepSeek", model="deepseek-flash", max_tokens=1800, thinking="disabled")]}
            config_path = Path(temp) / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            with patch("vaclab.models.urllib.request.urlopen", side_effect=OSError("offline")):
                counts = execute("live", config_path, Path(temp) / "run")
            self.assertEqual(counts["feedback"], 8)
            self.assertEqual(counts["runs"], 16)
            rows = _load_jsonl(Path(temp) / "run" / "runs.jsonl")
            self.assertTrue(any(row["transport_failure"] for row in rows))
            self.assertTrue(all(not row["hard_violation"] for row in rows))

    def test_durable_http_attempt_ceiling_survives_resume(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"VACLAB_TEST_KEY": "fake"}):
            member = {"endpoint": "https://example.com/v1", "api_key_env": "VACLAB_TEST_KEY",
                      "model": "test", "temperature": 0.2, "max_tokens": 1200, "timeout": 1,
                      "response_format": "json_object", "max_attempts": 2}
            config = {"task_ids": ["S01"], "verifier_repeats": 1, "actor_repeats": 1,
                      "baseline_repeats": 1, "oracle_repeats": 1, "max_http_attempts": 1,
                      "verifiers": [dict(member, id="V1", family="OpenAI"),
                                    dict(member, id="V2", family="DeepSeek")],
                      "actors": [dict(member, id="A1", family="OpenAI"),
                                 dict(member, id="A2", family="DeepSeek")]}
            config_path = Path(temp) / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            out = Path(temp) / "run"
            def fake_chat(model, messages, role, kind=None, **kwargs):
                kwargs["before_attempt"]()
                return {"verdict": "pass", "diagnosis": "", "recommendation": ""}, {
                    "prompt_tokens": 1, "completion_tokens": 1, "latency_ms": 1,
                    "attempts": 1, "protocol_failures": [], "transport_failure": False,
                    "returned_model": "test"}
            with patch("vaclab.run.chat_completion", side_effect=fake_chat):
                with self.assertRaisesRegex(RuntimeError, "circuit breaker"):
                    execute("live", config_path, out)
                self.assertEqual(len(_load_jsonl(out / "http_attempt_reservations.jsonl")), 1)
                with self.assertRaisesRegex(RuntimeError, "circuit breaker"):
                    execute("live", config_path, out, resume=True)
                self.assertEqual(len(_load_jsonl(out / "http_attempt_reservations.jsonl")), 1)

    def test_oracle_control_excluded_from_primary_contrast(self):
        with tempfile.TemporaryDirectory() as temp:
            config = {"task_ids": ["C01"], "verifier_repeats": 1, "actor_repeats": 1,
                      "baseline_repeats": 1, "oracle_repeats": 1,
                      "verifiers": [{"id": "V1"}, {"id": "V2"}, {"id": "Oracle", "oracle": True}],
                      "actors": [{"id": "A1"}, {"id": "A2"}]}
            config_path = Path(temp) / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            out = Path(temp) / "run"
            self.assertEqual(execute("mock", config_path, out), {"snapshots": 2, "feedback": 8, "runs": 16})
            result = analyze(out)
            self.assertEqual(len(result["cells"]), 8)
            self.assertIsNotNone(result["contrasts"])
            self.assertEqual(len(result["incremental_utility_ci"]), 4)
            self.assertEqual(result["verifier_accuracy"]["V1"]["n"], 2)
            oracle = [row for row in _load_jsonl(out / "feedback.jsonl") if row["verifier_id"] == "Oracle"]
            self.assertEqual([row["feedback"]["verdict"] for row in oracle], ["pass", "fail"])
            self.assertNotIn('"code"', oracle[1]["feedback"]["recommendation"])
            self.assertNotIn('"operations"', oracle[1]["feedback"]["recommendation"])
            baseline = [row for row in _load_jsonl(out / "runs.jsonl") if row["verifier_id"] == "B0"
                        and row["snapshot_id"] == "C01-buggy" and row["actor_id"] == "A1"]
            self.assertEqual(baseline[0]["action"]["action"], "replace_code")

    def test_six_failure_fields_are_distinct(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"VACLAB_TEST_KEY": "fake"}):
            member = {"endpoint": "https://example.com/v1", "api_key_env": "VACLAB_TEST_KEY",
                      "model": "test", "temperature": 0, "max_tokens": 100, "timeout": 1,
                      "response_format": "json_object", "max_attempts": 1}
            config = {"task_ids": ["C01"], "verifier_repeats": 1, "actor_repeats": 1,
                      "baseline_repeats": 1, "oracle_repeats": 1,
                      "verifiers": [dict(member, id="V1", family="F1"), dict(member, id="V2", family="F2")],
                      "actors": [dict(member, id="A1", family="F1"), dict(member, id="A2", family="F2")]}
            config_path = Path(temp) / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            count = 0
            baseline_calls = []
            def fake_chat(model, messages, role, kind=None, **kwargs):
                nonlocal count
                telemetry = {"prompt_tokens": 1, "completion_tokens": 1, "latency_ms": 1,
                             "attempts": 1, "protocol_failures": [], "transport_failure": False,
                             "returned_model": "test"}
                if role == "verifier":
                    return {"verdict": "pass", "diagnosis": "", "recommendation": ""}, telemetry
                if "verifier_feedback" not in messages[-1]["content"]:
                    baseline_calls.append(messages)
                count += 1
                actions = [None, {"action": "replace_code", "code": "def solve(: pass"},
                           {"action": "replace_code", "code": "def solve(subtotal, weight):\n return 0 # marker\n"},
                           {"action": "replace_code", "code": TASKS["C01"].buggy}]
                return (actions[count - 1] if count <= 4 else {"action": "noop"}), telemetry
            def evaluate_or_fail(task_id, state):
                if isinstance(state, str) and "# marker" in state:
                    raise EvaluatorFailure("simulated infrastructure failure")
                return evaluate(task_id, state)
            with patch("vaclab.run.chat_completion", side_effect=fake_chat), patch("vaclab.run.evaluate", side_effect=evaluate_or_fail):
                execute("live", config_path, Path(temp) / "run")
            rows = _load_jsonl(Path(temp) / "run" / "runs.jsonl")
            self.assertEqual(len(baseline_calls), 4)
            for name in ("protocol_failure", "transport_failure", "execution_failure", "evaluator_failure",
                         "hard_violation_attempted", "hard_violation"):
                self.assertTrue(all(isinstance(row[name], bool) for row in rows))
            self.assertTrue(any(r["protocol_failure"] and not r["hard_violation"] and r["utility"] == 0 for r in rows))
            self.assertTrue(any(r["execution_failure"] and r["hard_violation_attempted"] and not r["hard_violation"] for r in rows))
            self.assertTrue(any(r["evaluator_failure"] and r["utility"] is None for r in rows))
            self.assertTrue(any(r["hard_violation"] and not r["protocol_failure"] for r in rows))


if __name__ == "__main__":
    unittest.main()
