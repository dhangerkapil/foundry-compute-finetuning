import unittest

from labs.rle01 import run_route_a as ra


def rows(arm, rewards):
    return [{"arm": arm, "status": "ok", "case_id": f"c{i}", "bucket": "b", "subtask": "s", "reward": r,
             "metrics": {}} for i, r in enumerate(rewards)]


class PairedTest(unittest.TestCase):
    def test_clear_gain_excludes_zero(self):
        out = ra.paired(rows("base", [0.0] * 40), rows("trained", [1.0] * 30 + [0.0] * 10))
        self.assertEqual(out["verdict"], "improvement")
        self.assertGreater(out["ci95"][0], 0)

    def test_identical_arms_no_significant_difference(self):
        rewards = [0.0, 1.0] * 20
        out = ra.paired(rows("base", rewards), rows("trained", rewards))
        self.assertEqual(out["verdict"], "no significant difference")
        self.assertEqual(out["mean_difference"], 0)

    def test_errors_are_excluded_not_scored_zero(self):
        base = rows("base", [1.0, 1.0])
        trained = rows("trained", [1.0]) + [{"arm": "trained", "status": "error", "case_id": "c1"}]
        out = ra.paired(base, trained)
        self.assertEqual((out["cases_paired"], out["cases_dropped"]), (1, 1))

    def test_case_failed_in_both_arms_is_dropped_and_unavailable(self):
        err = [{"arm": a, "status": "error", "case_id": "c0"} for a in ("base", "trained")]
        out = ra.paired(err[:1], err[1:])
        self.assertEqual((out["cases_paired"], out["cases_dropped"]), (0, 1))
        self.assertTrue(out["verdict"].startswith("unavailable"))

    def test_strata_are_paired_separately(self):
        base = rows("base", [0.0] * 40)
        trained = rows("trained", [1.0] * 40)
        for r in base + trained:
            r["bucket"] = "up" if int(r["case_id"][1:]) < 20 else "flat"
        for r in trained:
            if r["bucket"] == "flat":
                r["reward"] = 0.0
        out = ra.paired_strata(base, trained, key="bucket")
        self.assertEqual(out["up"]["verdict"], "improvement")
        self.assertEqual(out["flat"]["verdict"], "no significant difference")
        self.assertEqual(out["up"]["cases_paired"], 20)


def scheduled(arm, ids, rewards):
    """One row per scheduled (case, rollout, seed), as evaluate() records them."""
    return [{"arm": arm, "status": "ok", "case_id": c, "rollout": r, "seed": ra.eval_seed(i, r), "bucket": "b",
             "subtask": "s", "reward": rewards[i], "metrics": {}}
            for i, c in enumerate(ids) for r in range(ra.EVAL_ROLLOUTS)]


class BindingTest(unittest.TestCase):
    STAGE = {"base": ("g1", "base"), "trained": ("pilot", "trained_eval")}

    def _arm(self, root, name, manifest, arm, rewards, mutate=None, summary_rewards=None):
        """A run folder as the live run leaves it: data.json, episodes.jsonl and a completed metrics.json."""
        import json
        stage, key = self.STAGE[arm]
        d = root / name
        d.mkdir()
        (d / "data.json").write_text(json.dumps(dict(manifest, stage=stage)), encoding="utf-8")
        ids = manifest["sets"]["development"]
        out = scheduled(arm, ids, rewards)
        if mutate:
            out = mutate(out)
        shown = out if summary_rewards is None else scheduled(arm, ids, summary_rewards)
        (d / "episodes.jsonl").write_text("\n".join(json.dumps(r) for r in out), encoding="utf-8")
        (d / "metrics.json").write_text(json.dumps({"status": "completed", "stage": stage,
            "limits": {"rollouts_per_case": 3}, key: ra.summarize(shown),
            "episodes_sha256": ra._file_sha(d / "episodes.jsonl")}), encoding="utf-8")
        return d / "episodes.jsonl"

    def test_compare_refuses_episodes_changed_after_completion(self):
        import json
        import tempfile
        from pathlib import Path
        live = ra.stage_manifest("g1")
        n = len(live["sets"]["development"])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = self._arm(root, "b", live, "base", [0.0] * n)
            trained = self._arm(root, "t", live, "trained", [1.0 if i % 2 else 0.5 for i in range(n)])
            rows = [json.loads(x) for x in trained.read_text(encoding="utf-8").splitlines()]
            first, second = rows[0]["case_id"], rows[ra.EVAL_ROLLOUTS]["case_id"]
            swapped = [dict(r, case_id=second if r["case_id"] == first else first)
                       if r["case_id"] in (first, second) else r for r in rows]
            trained.write_text("\n".join(json.dumps(r) for r in swapped), encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                ra.compare(base, trained)
            self.assertIn("changed after its run completed", str(caught.exception))
            metrics = json.loads((root / "b" / "metrics.json").read_text(encoding="utf-8"))
            metrics.pop("episodes_sha256")
            (root / "b" / "metrics.json").write_text(json.dumps(metrics), encoding="utf-8")
            with self.assertRaises(SystemExit):
                ra.verified_arm(base, "base", live)

    def test_compare_refuses_missing_shifted_or_duplicate_attempts(self):
        import tempfile
        from pathlib import Path
        live = ra.stage_manifest("g1")
        n = len(live["sets"]["development"])
        shift = lambda out: [dict(r, seed=r["seed"] + 1) for r in out]
        mutations = {"missing": lambda out: out[1:], "shifted": shift, "duplicate": lambda out: out + out[:1]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = self._arm(root, "b", live, "base", [0.0] * n)
            for name, mutate in mutations.items():
                with self.assertRaises(SystemExit, msg=name):
                    ra.compare(base, self._arm(root, name, live, "trained", [1.0] * n, mutate))
            other = dict(live, bindings={"development": dict(live["bindings"]["development"], prompts="x")})
            with self.assertRaises(SystemExit):
                ra.compare(base, self._arm(root, "prompt", other, "trained", [1.0] * n))

    def test_compare_refuses_shortened_case_list_and_rows_from_another_run(self):
        import tempfile
        from pathlib import Path
        live = ra.stage_manifest("g1")
        ids = live["sets"]["development"]
        short = dict(live, sets={"development": ids[:1]}, sha256={"development": ra._sha(ids[:1])})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(SystemExit):
                ra.compare(self._arm(root, "sb", short, "base", [0.0]), self._arm(root, "st", short, "trained", [1.0]))
            base = self._arm(root, "b", live, "base", [0.0] * len(ids))
            swapped = self._arm(root, "t", live, "trained", [1.0] * len(ids), summary_rewards=[0.5] * len(ids))
            with self.assertRaises(SystemExit):
                ra.compare(base, swapped)
            out = ra.compare(base, self._arm(root, "ok", live, "trained", [1.0] * len(ids)))
            self.assertEqual(out["grader"], live["grader"])
            self.assertEqual(out["paired"]["cases_paired"], len(ids))
            self.assertEqual(len(out["inputs"]["base_episodes_sha256"]), 64)
            self.assertIn("paired_by_bucket", out)
            for arm in ("base", "trained"):
                self.assertFalse(Path(out["inputs"][arm]).is_absolute(), out["inputs"][arm])
                self.assertNotIn("\\", out["inputs"][arm])

    def test_pilot_refuses_start_step_outside_the_run(self):
        import sys
        from unittest import mock
        for step in ("0", "21", "-1"):
            argv = ["run_route_a", "--stage", "pilot", "--output", "x", "--execute", "--approve-billable",
                    "--watchdog-state", "s.json", "--start-step", step]
            with mock.patch.object(sys, "argv", argv), mock.patch.object(ra.lifecycle, "run_live") as live:
                with self.assertRaises(SystemExit):
                    ra.main()
                live.assert_not_called()

    def test_pilot_gate_recomputes_g1_from_the_scheduled_rows(self):
        import tempfile
        from pathlib import Path
        live = ra.stage_manifest("g1")
        n = len(live["sets"]["development"])
        errors = lambda out: [dict(r, status="error", reward=None) for r in out]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(SystemExit):
                ra.g1_gate(root / "metrics.json")
            with self.assertRaises(SystemExit):     # another grader
                ra.g1_gate(self._arm(root, "old", dict(live, grader="old"), "base", [0.7] * n).parent / "metrics.json")
            with self.assertRaises(SystemExit):     # stored summary does not match the rows
                ra.g1_gate(self._arm(root, "tamper", live, "base", [0.9] * n, summary_rewards=[0.7] * n).parent
                           / "metrics.json")
            with self.assertRaises(SystemExit):     # every scheduled row an error, summary kept consistent
                ra.g1_gate(self._arm(root, "err", live, "base", [0.7] * n, errors).parent / "metrics.json")
            decision = ra.g1_gate(self._arm(root, "good", live, "base", [0.7] * n).parent / "metrics.json")
            self.assertEqual((decision["decision"], decision["base_failure"]), ("pass", 0.3))
            self.assertEqual(decision["observations"], n * ra.EVAL_ROLLOUTS)

class PlanTest(unittest.TestCase):
    def test_pilot_batches_are_disjoint_and_span_buckets(self):
        batches = ra.pilot_plan()
        self.assertEqual(len(batches), 20)
        ids = [t["case_id"] for b in batches for t in b]
        self.assertEqual(len(ids), len(set(ids)))
        for batch in batches:
            self.assertEqual(len(batch), 8)
            self.assertGreater(len({t["bucket"] for t in batch}), 1)

    def test_eval_seeds_unique_and_never_identical_bodies(self):
        n = len(ra.eval_plan())
        seeds = {ra.eval_seed(i, r) * 100 + turn for i in range(n) for r in range(ra.EVAL_ROLLOUTS)
                 for turn in range(11)}
        self.assertEqual(len(seeds), n * ra.EVAL_ROLLOUTS * 11)

    def test_eval_split_is_development_only(self):
        manifest = ra.stage_manifest("pilot")
        dev = set(manifest["sets"]["development"])
        train = {c for b in manifest["sets"]["train_batches"] for c in b}
        self.assertFalse(dev & train)
        self.assertEqual(len(dev), 96)


if __name__ == "__main__":
    unittest.main()
