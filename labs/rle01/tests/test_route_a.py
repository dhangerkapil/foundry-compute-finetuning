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
        self.assertEqual(len(dev), 64)


if __name__ == "__main__":
    unittest.main()
