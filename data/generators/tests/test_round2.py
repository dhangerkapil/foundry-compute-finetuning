"""Offline tests for the round-2 splits (T77). Run from data/generators:
    python -m unittest discover -s tests
"""

import importlib
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "harness"))

from fsi_data import DEFAULT_SEED, common, round2  # noqa: E402
from fsi_data.build import PACK_MODULES  # noqa: E402


class StyleLayerTests(unittest.TestCase):
    def test_restyle_keeps_every_verbatim_gold_value(self):
        for pack in ("a-extract", "b-extract"):
            mod = importlib.import_module(PACK_MODULES[pack])
            rng = common.derive_rng(7, "t77-test", pack)
            for subtask in sorted(mod.SUBTASKS):
                for difficulty in common.DIFFICULTIES:
                    for _ in range(15):
                        base = mod.generate_one(rng, subtask, difficulty)
                        styled = round2.restyle(rng, mod, subtask, base, difficulty)
                        # Short enum values ("no", "yes") can sit inside a key the layer upper-cases;
                        # exact-copy fields are longer, and check_item covers them in every build.
                        for value in [v for v in round2.verbatim_gold(base["input"], base["target"]) if len(v) > 3]:
                            self.assertIn(value, styled["input"], f"{pack}/{subtask}/{difficulty}")
                        self.assertEqual(styled["target"], base["target"])

    def test_restyle_is_deterministic(self):
        mod = importlib.import_module(PACK_MODULES["b-code"])
        a = common.derive_rng(3, "x")
        b = common.derive_rng(3, "x")
        for subtask in sorted(mod.SUBTASKS):
            ia = round2.restyle(a, mod, subtask, mod.generate_one(a, subtask, "clean"), "clean")
            ib = round2.restyle(b, mod, subtask, mod.generate_one(b, subtask, "clean"), "clean")
            self.assertEqual(ia, ib)

    def test_quoted_thread_uses_a_real_reply_header_and_no_numbers_in_the_body(self):
        rng = common.derive_rng(11, "t77-thread")
        email = "From: a@example.org\nTo: claims@example.com\nDate: 01/23/2026\nSubject: New claim\n\nHello."
        for subtask in sorted(round2._THREAD_FAMILY):
            for _ in range(20):
                quoted = round2._quoted_thread(rng, subtask, email)
                self.assertNotIn("earlier date", quoted)
                self.assertTrue(quoted.startswith(("On ", "-----Original Message-----")), quoted)
                self.assertIn("2025", quoted)  # dated the year before the email
                body = quoted.split("\n")[-1]
                self.assertFalse(any(c.isdigit() for c in body), body)
        self.assertTrue(round2._quoted_thread(rng, "fnol", "no header").endswith(tuple(
            body for _, _, _, body in round2._THREADS["policy"])))

    def test_email_footers_fit_the_sender_and_never_say_do_not_reply(self):
        all_tails = [t for tails in round2._EMAIL_TAILS.values() for t in tails] + round2._EXTERNAL_BANNERS
        self.assertFalse([t for t in all_tails if "not monitored" in t or "do not reply" in t.lower()])
        self.assertFalse([t for t in round2._EMAIL_TAILS["consumer"] if "confidential" in t or "printing" in t])

    def test_short_paged_email_is_redrawn_but_long_submission_is_kept(self):
        short = {"renderer": "email", "input": "From: x\n\n[page 1]\nPolicy HO-1.\n\n[page 2]\nTime 4 PM."}
        self.assertTrue(round2.odd_layout(short))
        self.assertFalse(round2.odd_layout({**short, "input": short["input"] + "\n" + "schedule line\n" * 100}))
        self.assertFalse(round2.odd_layout({**short, "renderer": "form"}))

    def test_code_pack_ocr_noise_never_touches_label_cues(self):
        mod = importlib.import_module(PACK_MODULES["b-code"])
        rng = common.derive_rng(5, "t77-ocr")
        for subtask in sorted(mod.SUBTASKS):
            for _ in range(10):
                text = mod.generate_one(rng, subtask, "clean")["input"]
                cues = round2.cue_spans(mod, subtask, text)
                noisy = common.ocr_noise(rng, text, rate=0.3, protect=cues)
                for cue in cues:
                    self.assertIn(cue, noisy, subtask)


class StyleBalanceTests(unittest.TestCase):
    @staticmethod
    def rows(op_for):
        out = []
        for i in range(600):
            diff = ["clean", "noisy", "ambiguous", "missing", "adversarial"][i % 5]
            out.append({"renderer": "email", "difficulty": diff, "target": {"code": "UNKNOWN" if i % 7 == 0 else "X"},
                        "meta": {"r2_style": ["quoted_thread"] if op_for(i, diff) else []}})
        return out

    def test_flags_an_op_that_marks_hard_items(self):
        errors, _ = round2.style_balance(self.rows(lambda i, d: d in ("ambiguous", "missing", "adversarial")
                                                   and i % 2 == 0), "code")
        self.assertTrue(any("quoted_thread" in e and "difficulty=clean" in e for e in errors), errors)

    def test_passes_an_op_spread_evenly(self):
        errors, worst = round2.style_balance(self.rows(lambda i, d: i % 3 == 0), "code")
        self.assertFalse([e for e in errors if "quoted_thread" in e], errors)
        self.assertIn("quoted_thread", worst)


class ProvenanceTests(unittest.TestCase):
    GOOD = {"key": "k", "output": "x", "model": "gpt-oss-120b", "deployment": "fsi-lab00-oss120b-b77a",
            "deployment_model": {"name": "gpt-oss-120b", "version": "1", "format": "OpenAI-OSS"},
            "response_model": "fsi-lab00-oss120b-b77a", "provenance": "verified",
            "endpoint_bound": "checked-before-calls"}

    def test_admits_only_rows_the_service_verified_as_gpt_oss_120b(self):
        self.assertEqual(round2.provenance_issues(self.GOOD), [])
        legacy = {"key": "k", "output": "x", "model": "gpt-oss-120b", "deployment": "fsi-lab00-oss120b-b77a"}
        self.assertTrue(round2.provenance_issues(legacy))
        self.assertTrue(round2.provenance_issues({**self.GOOD, "deployment_model": {"name": "gpt-6-astra"}}))
        self.assertTrue(round2.provenance_issues({**self.GOOD, "response_model": "another-deployment"}))
        self.assertTrue(round2.provenance_issues({k: v for k, v in self.GOOD.items() if k != "endpoint_bound"}))
        self.assertFalse(round2.model_is_paraphraser("gpt-oss-20b"))

    def test_paraphrase_cli_refuses_a_proprietary_deployment_before_any_call(self):
        import paraphrase_round2 as pr
        client = mock.MagicMock()
        astra = {"name": "gpt-6-astra", "version": "1", "format": "OpenAI"}
        with (mock.patch("fsi_ft.config.load_settings", return_value=mock.MagicMock()),
              mock.patch.object(pr, "check_binding"),
              mock.patch.object(pr, "deployment_model", return_value=astra),
              mock.patch("openai.OpenAI", return_value=client)):
            with self.assertRaises(SystemExit) as ctx:
                pr.main(["--deployment", "a-proprietary-deployment", "--workers", "1"])
        self.assertIn("O1 rule 6", str(ctx.exception))
        client.chat.completions.create.assert_not_called()

    def test_paraphrase_cli_never_caches_a_response_from_another_model(self):
        import tempfile

        import paraphrase_round2 as pr
        resp = mock.MagicMock(model="gpt-6-astra")
        resp.choices = [mock.MagicMock()]
        resp.choices[0].message.content = "rewritten"
        client = mock.MagicMock()
        client.chat.completions.create.return_value = resp
        row = {"pack": "a-code", "split": "train", "key": "k1", "input": "text", "keep": []}
        oss = {"name": "gpt-oss-120b", "version": "1", "format": "OpenAI-OSS"}
        with (tempfile.TemporaryDirectory() as tmp,
              mock.patch("fsi_ft.config.load_settings", return_value=mock.MagicMock(openai_endpoint="https://x")),
              mock.patch.object(pr, "check_binding"),
              mock.patch.object(pr, "deployment_model", return_value=oss),
              mock.patch.object(pr, "Token"), mock.patch("openai.OpenAI", return_value=client),
              mock.patch.object(pr.round2, "candidates", return_value=[row]),
              mock.patch.object(pr.common, "PACK_DIR", Path(tmp))):
            rc = pr.main(["--deployment", "fsi-lab00-oss120b-b77a", "--workers", "1"])
            self.assertEqual(rc, 1)
            self.assertFalse(list(Path(tmp).rglob("*.jsonl")))


    def test_paraphrase_cli_refuses_an_endpoint_of_another_account(self):
        import paraphrase_round2 as pr
        settings = mock.MagicMock(openai_endpoint="https://account-b.openai.azure.com/openai/v1/")
        account_a = {"properties": {"endpoint": "https://account-a.cognitiveservices.azure.com/",
                                    "endpoints": {"OpenAI Language Model Instance API": "https://account-a.openai.azure.com/"},
                                    "customSubDomainName": "account-a"}}
        client = mock.MagicMock()
        with (mock.patch("fsi_ft.config.load_settings", return_value=settings),
              mock.patch.object(pr, "_arm_get", return_value=account_a),
              mock.patch("openai.OpenAI", return_value=client)):
            with self.assertRaises(SystemExit) as ctx:
                pr.main(["--deployment", "fsi-lab00-oss120b-b77a", "--workers", "1"])
        self.assertIn("not an endpoint of the account", str(ctx.exception))
        client.chat.completions.create.assert_not_called()
        self.assertIn("account-a.services.ai.azure.com", pr.account_hosts(account_a))


class ParaphraseCheckTests(unittest.TestCase):
    ORIGINAL = ("From: Wren Proxley <wren.proxley@example.org>\nDate: 06/03/2026\n\n"
                "My card ending 9610 was charged $86.40 twice. I want the duplicate reversed.")
    TARGET = {"customer_name": "Wren Proxley", "account_last4": "9610", "amount": "86.40"}

    def test_accepts_a_faithful_rewrite(self):
        para = ("From: Wren Proxley <wren.proxley@example.org>\nDate: 06/03/2026\n\n"
                "Hi, you took $86.40 off my card ending 9610 two times. Please reverse the second one.")
        self.assertEqual(round2.verify_paraphrase(self.ORIGINAL, para, self.TARGET), [])

    def test_rejects_new_or_lost_numbers_and_dropped_gold(self):
        added = self.ORIGINAL.replace("twice.", "twice, and $12.00 once.")
        self.assertTrue(any("new numbers" in p for p in round2.verify_paraphrase(self.ORIGINAL, added, self.TARGET)))
        dropped = self.ORIGINAL.replace("Wren Proxley <", "W. Proxley <")
        self.assertTrue(any("dropped" in p for p in round2.verify_paraphrase(self.ORIGINAL, dropped, self.TARGET)))
        self.assertTrue(round2.verify_paraphrase(self.ORIGINAL, "Here is the rewritten text:\n" + self.ORIGINAL,
                                                 self.TARGET))

    def test_clean_paraphrase_normalises_typography(self):
        raw = "**Policy** HO‑2906605 on February 23, 2026 — it’s fine"
        self.assertEqual(round2.clean_paraphrase(raw), "Policy HO-2906605 on February 23, 2026 - it's fine")


class SmallBuildTests(unittest.TestCase):
    def test_small_build_is_deterministic_and_never_repeats_round1(self):
        with mock.patch.object(round2, "TRAIN_SIZE", 40), mock.patch.object(round2, "VAL_SIZE", 20):
            _, _, a = round2.build_items("a-extract", DEFAULT_SEED, common.PACK_DIR / "a-extract")
            _, _, b = round2.build_items("a-extract", DEFAULT_SEED, common.PACK_DIR / "a-extract")
        self.assertEqual(a, b)
        seen, test_loose = round2.round1_inputs(common.PACK_DIR / "a-extract")
        for split in ("train", "val"):
            for it in a[split]:
                self.assertNotIn(common.normalise_text(it["input"]), seen)
                self.assertNotIn(round2.loose_key(it["input"]), test_loose)

    def test_option_c_picks_more_prose_and_uses_a_second_attempt_only_when_the_first_fails(self):
        import importlib
        with mock.patch.object(round2, "TRAIN_SIZE", 40), mock.patch.object(round2, "VAL_SIZE", 20):
            _, _, splits = round2.build_items("b-extract", DEFAULT_SEED, common.PACK_DIR / "b-extract")
        items = splits["train"]
        a = round2.paraphrase_plan(DEFAULT_SEED, "b-extract", "train", items)
        c = round2.paraphrase_plan(DEFAULT_SEED, "b-extract", "train", items, "c")
        self.assertTrue(set(a) <= set(c) and len(c) > len(a))
        mod = importlib.import_module(round2.PACK_MODULES["b-extract"])
        good = dict(ProvenanceTests.GOOD)
        i = c[0]
        it = items[i]
        k1, k2 = round2.attempt_keys(it["input"], "c")
        cache = {k1: {**good, "key": k1, "output": ""},  # the first attempt fails (empty)
                 k2: {**good, "key": k2, "output": it["input"] + "\n\nThanks"}}
        seen = {common.normalise_text(x["input"]) for x in items}
        for variant, want in (("a", None), ("c", 2)):
            trial = list(items)
            with mock.patch.object(round2, "balance_paraphrases", return_value=0):  # one item cannot balance
                round2.apply_paraphrases(mod, DEFAULT_SEED, "b-extract", "train", trial, cache, set(seen), set(), variant)
            self.assertEqual(trial[i]["meta"].get("paraphrase_attempt"), want)
            self.assertEqual(bool(trial[i]["meta"].get("paraphrased")), variant == "c")
        with mock.patch.object(round2, "build_items", return_value=(mod, {}, {"train": items, "val": []})), \
                mock.patch.object(round2, "load_cache", return_value={k1: cache[k1]}):
            asked = [r for r in round2.candidates(DEFAULT_SEED, ["b-extract"], "c") if r["input"] == it["input"]]
        self.assertEqual([(r["key"], r["attempt"]) for r in asked], [(k2, 2)])

    def test_round1_inputs_never_lists_sealed_files(self):
        opened = []
        real = common.read_jsonl

        def spy(path):
            opened.append(Path(path).as_posix())
            return real(path)

        with mock.patch.object(common, "read_jsonl", spy):
            round2.round1_inputs(common.PACK_DIR / "b-code")
        self.assertTrue(opened)
        self.assertFalse([p for p in opened if "sealed" in p])


if __name__ == "__main__":
    unittest.main()
