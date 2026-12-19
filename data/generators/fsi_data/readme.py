"""Write data/packs/<pack>/README.md from the pack manifest (provenance, hashes, limits)."""

from __future__ import annotations

from pathlib import Path

from . import common

REG_E = "[Regulation E, 12 CFR 1005.11](https://www.consumerfinance.gov/rules-policy/regulations/1005/11/)"
REG_Z = "[Regulation Z, 12 CFR 1026.13](https://www.consumerfinance.gov/rules-policy/regulations/1026/13/)"
REG_X = "[Regulation X, 12 CFR 1024.35](https://www.consumerfinance.gov/rules-policy/regulations/1024/35/)"
MCC = ("IRS merchant category codes from [Rev. Proc. 2004-43](https://www.irs.gov/pub/irs-irbs/irb04-31.pdf), "
       "read from the machine-readable copy in [greggles/mcc-codes](https://github.com/greggles/mcc-codes) (The Unlicense)")
CFPB = ("CFPB complaint product and issue taxonomy, read from the public "
        "[Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) search API. "
        "No complaint narratives are used ([release notes](https://cfpb.github.io/api/ccdb/release-notes.html))")
FCA = "[FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf) product and cause slice"

PACKS = {
    "a-extract": {
        "title": "Track A extraction (Lab 1, used by Labs 3A and 3B)",
        "what": [
            "`dispute`: a cardholder narrative (email, letter or call note), a transaction record and sometimes a merchant response, to a dispute record.",
            "`settlement`: MT548-style or sese.024-style settlement status messages and custodian emails, to a settlement exception record. The layouts imitate the style only; no code-list text is copied.",
            "`descriptor`: a raw card transaction descriptor, to a 10-field merchant record.",
        ],
        "sources": [f"Original templates written for this workshop.",
                    f"Dispute scenarios use the original dispute categories in `data/taxonomies/dispute_categories.json`, aligned to the error types in {REG_E} and {REG_Z}.",
                    "Settlement scenarios use the original break reasons in `data/taxonomies/settlement_break_reasons.json`.",
                    f"Merchant name stems are keyed by {MCC}."],
    },
    "a-code": {
        "title": "Track A coding (Lab 2, used by Labs 3A and 3B)",
        "what": [
            "`mcc`: a card descriptor or merchant note, to an IRS merchant category code (about 280 classes).",
            "`dispute`: a cardholder narrative, to one of the original dispute categories.",
            "`settlement_break`: an operations note, custodian email or status excerpt, to one of the original settlement break reasons.",
        ],
        "sources": [MCC + ".",
                    f"Dispute categories are original and network-neutral, aligned to {REG_E} and {REG_Z}.",
                    "Settlement break reasons are original."],
    },
    "b-extract": {
        "title": "Track B extraction (Lab 1, used by Labs 3C and 3D)",
        "what": [
            "`complaint`: complaint letters and emails, to a record with issues and verbatim evidence quotes. Escalation flags for "
            f"{REG_E}, {REG_Z} and {REG_X} notices are in the metadata.",
            "`fnol`: first notices of loss, to a claim intake record.",
            "`submission`: commercial submission emails with a location schedule and a loss-run table, to a submission record.",
            "`kyc_loan`: KYC and loan packet pages, to an applicant record. Identity document numbers are obviously fake.",
        ],
        "sources": ["Original templates written for this workshop.", CFPB + " (linked codes only).",
                    "Perils and lines of business are original lists."],
    },
    "b-code": {
        "title": "Track B coding (Lab 2, used by Labs 3C and 3D)",
        "what": [
            "`complaint_us`: a consumer complaint, to a CFPB product and issue pair.",
            "`complaint_uk`: a UK consumer complaint, to an FCA PS25/19 product and cause pair (only when the slice is verified).",
            "`peril`: a claim note, to an original peril or cause-of-loss code.",
            "`lob`: a policy or submission summary, to a line of business.",
        ],
        "sources": [CFPB + ".", FCA + ".", "Perils and lines of business are original lists written for this workshop."],
    },
}

LIMITS = [
    "**Synthetic data overstates accuracy.** Scores on these splits are smoke tests. Always report the `realistic` split beside them, and never headline synthetic scores.",
    "Inputs come from templates. Test items share templates with training items (see the near-duplicate count in `data/packs/VALIDATION.md`), so the test split measures in-distribution performance only.",
    "The 20 `realistic` items were hand-written by an AI agent as stand-ins. They are **not human gold**. A 200-item gold set written by subject-matter experts is still to do (PLAN section 8).",
    "No paraphrase pass was run in this version, so there was no model spend. If one is added, it may use only gpt-oss-120b and must be logged in `evidence/SPEND.md`.",
    "English only. Track B is mostly US with a small UK slice.",
    "Every name, address, phone number (555-01xx), email domain (example.com, example.org, example.net), card (masked or token), BIC (country code ZZ), ISIN (prefix ZZ) and ID number is invented. Any match with a real person or firm is a coincidence.",
    "Labels are generated by code from the scenario that produced the text. Where noise or a missing field removes the evidence, the gold value is UNKNOWN.",
    "Plausibility rules (amount ranges, channel wording, locale, business-day dates, verbatim gold) are checked in code by `check_item` in each pack module, so they catch only the patterns they encode. The realism review in `data/REVIEW.md` samples the rest by hand.",
]

# Items judged unrealistic out of 10 per pack on the last three fresh AI review
# draws (data/REVIEW.md rounds 3b, 5 and 6).
REALISM = {"a-extract": (2, 2, 2), "a-code": (4, 3, 3), "b-extract": (3, 3, 1), "b-code": (3, 1, 6)}

TEMPLATED = [
    "Inputs are rendered from templates, so many read as templated or stilted, and some combine details an analyst would find odd. "
    "On the last three fresh 40-item AI reviews (rounds 3b, 5 and 6 in `data/REVIEW.md`), 12, 9 and 12 of 40 items across the four packs "
    "were judged unrealistic. For this pack it was {r[0]}, {r[1]} and {r[2]} of 10. Reviewers differed in strictness. "
    "Gold labels were wrong in 0 of 160 reviewed items.",
    "Three generator passes fixed every pattern the reviews named, but did not bring the rate down to the target of at most 4 of 40. "
    "The lead accepted this as a known limitation and froze the packs, so downstream labs can pin the frozen test hashes. "
    "A later version may paraphrase train and validation only with gpt-oss-120b; it will be versioned separately and will never change the frozen test set.",
    "**Synthetic scores therefore overstate real-world accuracy.** Always show the `realistic` split result beside every synthetic score.",
]

CODE_LIMITS = [
    "Cue phrases from the taxonomy files (`cues` lists) appear verbatim in complaint and note text in train, validation and test alike. A model can score well on the test split by matching those phrases, so lean on the `realistic` split for any headline claim.",
]


def write_readme(pack_dir: Path, manifest: dict) -> None:
    pack = manifest["pack"]
    info = PACKS[pack]
    c = manifest["counts"]
    lines = [f"# {pack}: {info['title']}", "",
             "Synthetic data with labels generated by code. Built by `data/generators` (see `data/README.md`).", "",
             "## What is in it", ""]
    lines += [f"- {w}" for w in info["what"]]
    lines += ["", "## Files", "",
              "| File | Rows | What |", "|---|---|---|",
              f"| `train.jsonl` | {c['train']['total']} | Training split |",
              f"| `val.jsonl` | {c['val']['total']} | Validation split |",
              f"| `test.jsonl` | {c['test']['total']} | Frozen test split. Never train on it. |",
              f"| `realistic.jsonl` | {c['realistic']['total']} | Hand-written stand-ins, not human gold |",
              "| `<split>.meta.jsonl` | same | id, subtask, difficulty, renderer, gold target, workflow metadata (same line order) |",
              "| `manifest.json` | | Counts, seed, generator version, SHA-256 of every file |"]
    if manifest.get("label_sweep"):
        lines.append("| `label_subsets/<subtask>/<size>.json` | | Lab 2 sweep: label subset, its system prompt file and the test ids it covers |")
    lines += ["", "Each line of a split file is `{\"messages\": [system, user, assistant]}`. The system prompt is the exact file in "
              "`data/prompts/`; base and tuned runs use the same prompt. The assistant message is the gold JSON.", "",
              "## Mix", "", "| Split | " + " | ".join(sorted(manifest["subtasks"])) + " |",
              "|---|" + "---|" * len(manifest["subtasks"])]
    for split in ("train", "val", "test", "realistic"):
        lines.append(f"| {split} | " + " | ".join(str(c[split]["by_subtask"].get(s, 0)) for s in sorted(manifest["subtasks"])) + " |")
    lines += ["", "Difficulty in every synthetic split: " + ", ".join(f"{k} {int(v * 100)}%" for k, v in manifest["difficulty_mix"].items()) + ".", ""]
    if manifest.get("label_sweep"):
        lines += ["## Lab 2 label-space sweep", "",
                  "| Subset | Labels | Sweep set items | Frozen test items inside the subset |", "|---|---|---|---|"]
        lines += [f"| {k} | {v['size']} | {v['sweep_items']} | {v['frozen_test_items']} |" for k, v in manifest["label_sweep"].items()]
        lines += ["", "Subsets are nested and span every parent group. The tuned model is trained once on the full label set.",
                  "Each subset has its own sweep set (`label_subsets/<subtask>/<size>.jsonl`): fresh items whose gold code is in the subset "
                  "(or UNKNOWN), with the subset prompt, the usual difficulty mix and no input shared with any split. Score every sweep point "
                  "on its sweep set so each point has the same number of items. The frozen test ids inside each subset are listed too, "
                  "but small subsets cover only a few of them.", ""]
    if manifest.get("train_label_coverage"):
        lines += ["## Train label coverage", "",
                  "The train split first draws items until every label has a train example (two when the split has room), "
                  "then fills the rest at random. `python -m fsi_data.validate` fails if any label, sweep gold or frozen test "
                  "gold has no train example.", "",
                  "| Subtask | Labels | Labels with a train example | Fewest train examples for one label |", "|---|---|---|---|"]
        lines += [f"| {k} | {v['labels']} | {v['labels_in_train']} | {v['min_train_examples']} |"
                  for k, v in manifest["train_label_coverage"].items()]
        lines += ["", "Labels with one or two train examples are still rare classes, so per-class recall on them is noisy.", ""]
    lines += ["## Sources and licence", ""]
    lines += [f"- {s}" for s in info["sources"]]
    if manifest.get("taxonomies"):
        lines += [f"- `{t['file']}`: {t['labels']} labels, SHA-256 `{t['sha256'][:16]}...`" for t in manifest["taxonomies"].values()]
    lines += ["- Retrieval dates, selection rules and licences for each taxonomy: `data/taxonomies/SOURCES.md`.",
              "- The synthetic records and the original lists are released under this repository's licence. "
              "The repository has no LICENSE file yet, so the lead must add one before customer delivery.", "",
              "## Provenance", "",
              f"- Generator version: `{manifest['generator_version']}`",
              f"- Seed: `{manifest['seed']}`",
              "- Rebuild: `cd data/generators && python -m fsi_data.build --pack " + pack + "`",
              "- Check: `python -m fsi_data.validate --determinism` rebuilds every pack and compares the hashes below.", "",
              "| File | SHA-256 |", "|---|---|"]
    lines += [f"| `{k}` | `{v}` |" for k, v in manifest["sha256"].items() if "label_subsets" not in k]
    lines += ["", "## Known limitation: templated synthetic text", ""]
    for x in TEMPLATED:
        lines += [x.format(r=REALISM[pack]), ""]
    lines += ["## Known limits", ""] + [f"- {x}" for x in LIMITS]
    if manifest["kind"] == "code":
        lines += [f"- {x}" for x in CODE_LIMITS]
    lines += ["", "## Sources", ""]
    lines += ["- " + s for s in [REG_E, REG_Z, REG_X,
                                 "[Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/)",
                                 "[CFPB release notes](https://cfpb.github.io/api/ccdb/release-notes.html)",
                                 "[FCA PS25/19](https://www.fca.org.uk/publication/policy/ps25-19.pdf)",
                                 "[IRS Rev. Proc. 2004-43, IRB 2004-31](https://www.irs.gov/pub/irs-irbs/irb04-31.pdf)",
                                 "[greggles/mcc-codes](https://github.com/greggles/mcc-codes)",
                                 "[RFC 2606, reserved example domains](https://www.rfc-editor.org/rfc/rfc2606)"]]
    common.write_text(pack_dir / "README.md", "\n".join(lines))
