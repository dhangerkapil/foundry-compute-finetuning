"""The publish script refuses export folders that overlap the build repository (F767)."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "publish-site-repo.ps1"
PWSH = shutil.which("pwsh")


@unittest.skipUnless(PWSH, "pwsh is required")
class ExportRepoGuardTest(unittest.TestCase):
    def run_script(self, export_repo: str, stage: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [PWSH, "-NoProfile", "-File", str(SCRIPT), "-ExportRepo", export_repo, "-Stage", stage],
            cwd=ROOT, capture_output=True, text=True, timeout=120)

    def setUp(self):
        # An empty stage: a run that passes the guard fails at once on the missing README, before any mirror.
        self.stage = tempfile.mkdtemp(prefix="t99-guard-stage-")
        self.addCleanup(shutil.rmtree, self.stage, True)

    def assert_overlap_refused(self, export_repo: str):
        result = self.run_script(export_repo, self.stage)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("overlaps", result.stdout + result.stderr)

    def test_ancestor_refused(self):
        self.assert_overlap_refused("..")

    def test_source_root_refused(self):
        self.assert_overlap_refused(".")

    def test_descendant_refused(self):
        self.assert_overlap_refused("outputs\\t99-guard-x")

    def test_stage_overlap_refused(self):
        self.assert_overlap_refused(str(Path(self.stage) / "export"))

    def test_safe_sibling_passes_guard(self):
        sibling = ROOT.parent / "t99-guard-sibling-never-created"
        result = self.run_script(str(sibling), self.stage)
        self.assertNotIn("overlaps", result.stdout + result.stderr)
        self.assertFalse(sibling.exists())

    def assert_stage_refused(self, stage: str):
        sibling = str(ROOT.parent / "t99-guard-sibling-never-created")
        # A clean delivery omits Git metadata. A refused stage must neither
        # create these files nor change them in a source checkout.
        def protected_files():
            return {name: (ROOT / name).read_bytes() if (ROOT / name).exists() else None
                    for name in (".gitignore", ".gitattributes", "README.md", "scripts/publish-site-repo.ps1")}

        before = protected_files()
        result = self.run_script(sibling, stage)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("-Stage", result.stdout + result.stderr)
        self.assertIn("build repository", result.stdout + result.stderr)
        self.assertEqual(protected_files(), before)

    def test_stage_source_root_refused(self):
        self.assert_stage_refused(".")

    def test_stage_ancestor_refused(self):
        self.assert_stage_refused("..")

    def test_stage_inside_source_outside_outputs_refused(self):
        self.assert_stage_refused("scripts")

    def test_stage_under_outputs_passes_guard(self):
        (ROOT / "outputs").mkdir(exist_ok=True)
        stage = tempfile.mkdtemp(prefix="t99-guard-stage-", dir=ROOT / "outputs")
        self.addCleanup(shutil.rmtree, stage, True)
        result = self.run_script(str(ROOT.parent / "t99-guard-sibling-never-created"), stage)
        self.assertNotIn("build repository", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
