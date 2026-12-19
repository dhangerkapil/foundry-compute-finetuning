"""Five offline checks of the adjacent non-launching arithmetic excerpt.

The five original test-method bodies and mocked import are retained exactly.
The complete operational launcher is internal and not published here. These
tests do not verify its machine gate, orchestration, capture or cleanup.
"""
from copy import deepcopy
import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch


EXCERPT = Path(__file__).with_name("Q94-continuation-group.py")


def grace(spec):
    return spec.get("startup_grace_seconds", 300)


class SupervisorBudgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = EXCERPT
        spec = importlib.util.spec_from_file_location("q94_supervisor_under_test", path)
        cls.wrapper = importlib.util.module_from_spec(spec)
        # Importing the wrapper must not invoke main or launch any process.
        with patch.object(subprocess, "run", side_effect=AssertionError("Import launched a command")), \
             patch.object(subprocess, "Popen", side_effect=AssertionError("Import launched a child")):
            spec.loader.exec_module(cls.wrapper)

    def budget(self, specs):
        before = deepcopy(specs)
        result = self.wrapper.supervisor_budget(specs, startup_grace=grace, cleanup_margin=300)
        self.assertEqual(specs, before, "The supervisor changed a committed specification")
        return result

    def test_legacy_300_second_grace_keeps_original_outer_budget(self):
        specs = [{"lifetime_seconds": 64800}, {"lifetime_seconds": 64800}]
        self.assertEqual(self.budget(specs), 66720)

    def test_q94_guard_starting_after_900_seconds_keeps_its_full_horizon(self):
        spec = {"lifetime_seconds": 64800, "startup_grace_seconds": 900}
        started = 10000
        hard_end = started + self.budget([spec]) + 60
        guard_created = started + 900
        guard_final = guard_created + grace(spec) + spec["lifetime_seconds"] + 600
        self.assertGreaterEqual(hard_end, guard_final + 120)
        # The previous fixed-300 supervisor would stop before the guard.
        self.assertLess(started + 66720 + 60, guard_final)

    def test_mixed_specs_use_the_largest_complete_guard_horizon(self):
        specs = [{"lifetime_seconds": 64800},
                 {"lifetime_seconds": 64400, "startup_grace_seconds": 900}]
        self.assertEqual(self.budget(specs), 66920)
        for spec in specs:
            guard_final_after_latest_start = 900 + grace(spec) + spec["lifetime_seconds"] + 600
            self.assertGreaterEqual(self.budget(specs), guard_final_after_latest_start + 120)

    def test_exhausted_admission_slack_refuses_launch_without_renewal(self):
        required = self.budget([{"lifetime_seconds": 64800, "startup_grace_seconds": 900}])
        started = 10000
        hard_end = started + required + 60
        self.wrapper.check_supervisor_launch(started + 59, hard_end, required)
        for delay in (60, 61, 600):
            with self.subTest(delay=delay), self.assertRaises(TimeoutError):
                self.wrapper.check_supervisor_launch(started + delay, hard_end, required)

    def test_latest_admitted_guard_retains_final_120_second_join_allowance(self):
        specs = [{"lifetime_seconds": 64800, "startup_grace_seconds": 900},
                 {"lifetime_seconds": 64800}]
        started = 10000
        required = self.budget(specs)
        hard_end = started + required + 60
        guard_launch = started + 59
        self.wrapper.check_supervisor_launch(guard_launch, hard_end, required)
        for spec in specs:
            guard_final = guard_launch + 900 + grace(spec) + spec["lifetime_seconds"] + 600
            self.assertGreater(hard_end, guard_final + 120)
            join_until = min(hard_end, max(guard_launch + 900, guard_final + 120))
            self.assertEqual(join_until, guard_final + 120)


if __name__ == "__main__":
    unittest.main(verbosity=2)
