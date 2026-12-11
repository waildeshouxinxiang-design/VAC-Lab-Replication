import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vaclab.analyze import analyze
from vaclab.evaluate import evaluate
from vaclab.models import ProtocolError, chat_completion, validate_actor, validate_verifier
from vaclab.prompts import actor_messages, verifier_messages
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
            self.assertNotEqual(result["contrasts"]["I12"]["estimate"], 0)
            self.assertGreater(sum(row["mean_damaged"] for row in result["cells"]), 0)
            self.assertTrue(result["decomposition"]["rank_reversal"])
            feedback_keys = {(row["snapshot_id"], row["verifier_id"], row["rep_id"])
                             for row in _load_jsonl(out / "feedback.jsonl")}
            self.assertEqual(len(feedback_keys), 48)
            self.assertTrue(all((row["snapshot_id"], row["verifier_id"], row["rep_id"]) in feedback_keys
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
        model = {"endpoint": "https://example.com/v1", "api_key_env": "VACLAB_TEST_KEY",
                 "model": "test", "temperature": 0, "max_tokens": 100, "timeout": 1,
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
                      "model": "test", "temperature": 0, "max_tokens": 100, "timeout": 1,
                      "response_format": "json_object", "max_attempts": 2}
            config = {"task_ids": ["C01"], "verifier_repeats": 1, "actor_repeats": 1,
                      "verifiers": [dict(member, id="V1", family="F1"), dict(member, id="V2", family="F2")],
                      "actors": [dict(member, id="A1", family="F1"), dict(member, id="A2", family="F2")]}
            config_path = Path(temp) / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            with patch("vaclab.models.urllib.request.urlopen", side_effect=OSError("offline")):
                counts = execute("live", config_path, Path(temp) / "run")
            self.assertEqual(counts["feedback"], 4)
            self.assertEqual(counts["runs"], 8)
            rows = _load_jsonl(Path(temp) / "run" / "runs.jsonl")
            self.assertTrue(all(row["protocol_failure"] for row in rows))
            self.assertTrue(all(row["protocol_failures"] for row in rows))

    def test_oracle_control_excluded_from_primary_contrast(self):
        with tempfile.TemporaryDirectory() as temp:
            config = {"task_ids": ["C01"], "verifier_repeats": 1, "actor_repeats": 1,
                      "verifiers": [{"id": "V1"}, {"id": "V2"}, {"id": "Oracle", "oracle": True}],
                      "actors": [{"id": "A1"}, {"id": "A2"}]}
            config_path = Path(temp) / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            out = Path(temp) / "run"
            self.assertEqual(execute("mock", config_path, out), {"snapshots": 2, "feedback": 6, "runs": 12})
            result = analyze(out)
            self.assertEqual(len(result["cells"]), 6)
            self.assertIsNotNone(result["contrasts"])
            oracle = [row for row in _load_jsonl(out / "feedback.jsonl") if row["verifier_id"] == "Oracle"]
            self.assertEqual([row["feedback"]["verdict"] for row in oracle], ["pass", "fail"])


if __name__ == "__main__":
    unittest.main()
