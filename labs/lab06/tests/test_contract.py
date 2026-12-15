import math
import unittest

from labs.lab06 import contract


class ContractTests(unittest.TestCase):
    def test_no_reference_leaks_into_source_and_splits_are_disjoint(self):
        sets = contract.examples()
        self.assertEqual([len(sets[k]) for k in ("train", "validation")], [4, 2])
        self.assertEqual(len({r["id"] for rows in sets.values() for r in rows}), 6)
        for rows in sets.values():
            for row in rows:
                self.assertNotIn(row["reference_summary"], row["text"])
                self.assertIn("not enacted law", row["text"])
        self.assertEqual(contract.manifest(), contract.manifest())

    def test_factuality_cap_and_ineligible_output(self):
        scores = dict.fromkeys(contract.WEIGHTS, 4)
        scores["factual_consistency"] = 1
        self.assertEqual(contract.illustrate_reward(scores)["eligible_reward"], .5)
        self.assertEqual(contract.illustrate_reward(scores, eligible=False)["eligible_reward"], 0.)
        scores["coverage"] = True
        with self.assertRaises(ValueError):
            contract.illustrate_reward(scores)

    def test_incomplete_invalid_and_duplicate_validation_never_select(self):
        for rows in ([{"id": "a", "reward": 1.}],
                     [{"id": "a", "reward": 1.}, {"id": "a", "reward": 1.}],
                     [{"id": "a", "reward": math.nan}, {"id": "b", "reward": .5}]):
            with self.assertRaises(ValueError):
                contract.select_checkpoint([{"step": 0, "checkpoint": "base", "rows": rows}], ["a", "b"])

    def test_regression_keeps_base_and_ties_keep_incumbent(self):
        points = [{"step": i, "checkpoint": f"step-{i}",
                   "rows": [{"id": "a", "reward": score}, {"id": "b", "reward": score}]}
                  for i, score in enumerate((.8, .8, .7))]
        result = contract.select_checkpoint(points, ["a", "b"])
        self.assertEqual(result["step"], 0)
        self.assertIn("UNMEASURED", result["qualification"])


if __name__ == "__main__":
    unittest.main()
