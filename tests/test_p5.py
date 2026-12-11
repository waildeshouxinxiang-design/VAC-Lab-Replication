import json
import tempfile
import unittest
from pathlib import Path

from vaclab.p5_evaluate import evaluate
from vaclab.p5_run import execute
from vaclab.p5_tasks import TASKS, snapshots
from vaclab.prompts import actor_messages, verifier_messages


class P5TaskTests(unittest.TestCase):
    def test_24_tasks_and_48_snapshots(self):
        self.assertEqual(len(TASKS), 24)
        self.assertEqual(len(list(snapshots(TASKS))), 48)
        for task in TASKS.values():
            self.assertEqual(len(task.groups), 5 if task.task_id.startswith("L2") else 6)

    def test_clean_and_buggy_group_pattern(self):
        for task in TASKS.values():
            with self.subTest(task=task.task_id):
                self.assertTrue(all(evaluate(task.task_id, task.clean).values()))
                self.assertEqual([g for g, passed in evaluate(task.task_id, task.buggy).items() if not passed],
                                 [task.target_group])

    def test_split_family_disjoint(self):
        split = json.loads((Path(__file__).parents[1] / "protocol/CALIBRATION_TEST_SPLIT.json").read_text(encoding="utf-8"))
        a, b = (split[k] for k in ("calibration", "heldout"))
        self.assertEqual((len(a), len(b)), (12, 12))
        self.assertTrue({TASKS[t].family for t in a}.isdisjoint({TASKS[t].family for t in b}))

    def test_prompts_hide_labels_and_checks(self):
        task = TASKS["L2C01"]
        for messages in (verifier_messages(task, task.buggy),
                         actor_messages(task, task.buggy, {"verdict": "fail", "diagnosis": "review", "recommendation": "review"})):
            text = json.dumps(messages)
            self.assertNotIn("target_group", text)
            self.assertNotIn("state_label", text)
            self.assertNotIn("check_groups", text)

    def test_mock_resume_is_idempotent(self):
        config = {"task_ids": ["L2S01"], "verifier_repeats": 1, "actor_repeats": 1,
                  "baseline_repeats": 1, "oracle_repeats": 1,
                  "verifiers": [{"id": "V1"}, {"id": "V2"}],
                  "actors": [{"id": "A1"}, {"id": "A2"}]}
        with tempfile.TemporaryDirectory() as temp:
            config_path = Path(temp) / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            out = Path(temp) / "run"
            first = execute("mock", config_path, out)
            second = execute("mock", config_path, out, resume=True)
            self.assertEqual(first, second)
            self.assertEqual(first["snapshots"], 2)
            self.assertEqual(first["runs"], 16)


if __name__ == "__main__":
    unittest.main()
