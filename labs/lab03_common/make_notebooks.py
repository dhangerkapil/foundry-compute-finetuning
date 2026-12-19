"""Write the Lab 3A and 3B notebooks from one template, so both stay in step.

  python -m labs.lab03_common.make_notebooks
"""
from __future__ import annotations

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

from labs.lab03_common.workflow import ROOT

SPEC = {
    "3a": {"file": "labs/lab03a_disputes/lab03a_dispute_intake.ipynb", "title": "Lab 3A: dispute intake",
           "guide": "docs/labs/lab03a.md", "evidence": "evidence/lab03a", "subtask": "dispute",
           "case": "a-extract-test-0002",
           "rules_note": "Reg E (12 CFR 1005.11) and Reg Z (12 CFR 1026.13) clocks, the evidence checklist and the queue"},
    "3b": {"file": "labs/lab03b_settlement/lab03b_settlement_intake.ipynb",
           "title": "Lab 3B: settlement-exception intake", "guide": "docs/labs/lab03b.md",
           "evidence": "evidence/lab03b", "subtask": "settlement", "case": "a-extract-test-0000",
           "rules_note": "the comparison with the expected settlement instructions and the desk routing"},
}


def build(lab: str) -> nbformat.NotebookNode:
    s = SPEC[lab]
    cells = [
        new_markdown_cell(f"# {s['title']}\n\nThis notebook follows the participant guide [{s['guide']}](../../{s['guide']}). "
                          "Each section says what to do, what you should see, what just happened and what to do if it goes wrong. "
                          "Cloud runs are off until you set `LIVE = True` and fill in the deployment names your facilitator gives you."),
        new_markdown_cell("## 1. Setup and offline check\n\n**Do this:** select the repository `.venv` kernel and run the next two cells.\n\n"
                          "**You should see:** `OK` from the unit tests and `ticket_correct: 1.0` from the oracle run.\n\n"
                          "**What just happened:** the oracle feeds the gold answers through the rules. It tests the rules, not a model.\n\n"
                          "**If it goes wrong:** open the notebook from the repository so the root is found, and use the `.venv` kernel."),
        new_code_cell("from pathlib import Path\nimport json, subprocess, sys\n"
                      "ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / 'setup/requirements.txt').exists())\n"
                      "sys.path.insert(0, str(ROOT))\nPY = sys.executable\n"
                      "def run(*args):\n    out = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True)\n"
                      "    print((out.stdout + out.stderr)[-3000:])\n    return out.returncode\nprint(ROOT.name, sys.version.split()[0])"),
        new_code_cell(f"assert run('-m', 'unittest', 'labs.lab03a_disputes.tests.test_rules', 'labs.lab03b_settlement.tests.test_rules') == 0, 'unit tests failed: read the output above'\n"
                      f"assert run('-m', 'labs.lab03_common.run', 'score', '--lab', '{lab}', '--run', 'oracle', '--oracle', '--status', 'offline rules check') == 0, 'oracle run failed: read the output above'"),
        new_markdown_cell(f"## 2. Ingest: one case\n\n**Do this:** run the cell to show case `{s['case']}` and the system data the rules use.\n\n"
                          "**You should see:** the document text and the fields the bank's own systems supply.\n\n"
                          "**What just happened:** ingest joins the document with system data. The model never guesses that data.\n\n"
                          "**If it goes wrong:** the frozen pack may have changed; check the hashes in `data/README.md`."),
        new_code_cell(f"from labs.lab03_common import workflow as wf\nimport importlib\n"
                      f"rules = importlib.import_module({('labs.lab03a_disputes.rules' if lab == '3a' else 'labs.lab03b_settlement.rules')!r})\n"
                      f"case = next(c for c in wf.load_cases({s['subtask']!r}, 'test') if c['id'] == {s['case']!r})\n"
                      "print(case['input'][:1500])\nprint('System data:', rules.system_data(case))"),
        new_markdown_cell(f"## 3. Rules on the gold record\n\n**Do this:** run the cell to build the ticket from the gold record and gold code.\n\n"
                          f"**You should see:** {s['rules_note']}.\n\n"
                          "**What just happened:** fixed code, not a model, built the ticket. No money, trade or instruction changes are ever proposed.\n\n"
                          "**If it goes wrong:** read the `reasons` list; it names the exact check that failed."),
        new_code_cell("ticket = rules.build_ticket(case['fields'], case['gold_code'], rules.system_data(case))\nprint(json.dumps(ticket, indent=1))"),
        new_markdown_cell("## 4. Run the pipeline in Microsoft Foundry\n\n**Do this:** set `LIVE = True` and the three deployment names, then run the cell. "
                          "It scores four runs: base, tuned, tuned extractor only and tuned coder only.\n\n"
                          "**You should see:** a summary per split for each run, and scorecards under the evidence folder.\n\n"
                          "**What just happened:** each case went through extract, rules, code and the review queue. Answers are cached, so a rerun resumes.\n\n"
                          "**If it goes wrong:** for HTTP 429 set `CONCURRENCY = 2` and run again. The untuned gpt-oss-20b runs on Managed Compute and bills by the GPU hour; delete it when you finish. "
                          "Each step is priced on its own route (`managed-compute` for the base, `tuned` for tuned deployments). Hourly routes need the measured hosting cost in `HOSTING_USD`, or the cost shows as unavailable. "
                          "If you change a deployment or prompt, use a new run name: the cache only serves identical requests."),
        new_code_cell(f"LIVE = False\nBASE, TUNED_EXTRACT, TUNED_CODE = '<base-deployment>', '<tuned-extract>', '<tuned-code>'\nCONCURRENCY = '8'\n"
                      "# Measured hosting cost per run (deployment hours times the hourly rate). None leaves the cost unavailable.\n"
                      "HOSTING_USD = {'base': None, 'tuned': None, 'tuned-extract-only': None, 'tuned-code-only': None}\n"
                      "RUNS = {'base': (BASE, BASE, 'managed-compute', 'managed-compute'), 'tuned': (TUNED_EXTRACT, TUNED_CODE, 'tuned', 'tuned'),\n"
                      "        'tuned-extract-only': (TUNED_EXTRACT, BASE, 'tuned', 'managed-compute'),\n"
                      "        'tuned-code-only': (BASE, TUNED_CODE, 'managed-compute', 'tuned')}\n"
                      "if LIVE:\n    for name, (ext, code, ext_price, code_price) in RUNS.items():\n"
                      "        hosting = [] if HOSTING_USD[name] is None else ['--hosting-usd', str(HOSTING_USD[name])]\n"
                      f"        run('-m', 'labs.lab03_common.run', 'score', '--lab', '{lab}', '--run', name, '--extract-deployment', ext,\n"
                      "            '--code-deployment', code, '--extract-price', ext_price, '--code-price', code_price, *hosting,\n"
                      "            '--status', 'measured', '--concurrency', CONCURRENCY)\n"
                      "else:\n    print('LIVE is False: no cloud call made. The next cell shows saved evidence.')"),
        new_markdown_cell("## 5. Read the scorecards\n\n**Do this:** run the cell. It shows every saved scorecard for this lab.\n\n"
                          "**You should see:** step measures (extraction, code) and end-to-end measures (ticket correctness, straight-through rate at 95% precision, flag recall, review minutes, cost per accepted case), with the realistic split beside the synthetic test split.\n\n"
                          "**What just happened:** the `base` run is the untuned gpt-oss-20b, the starting point for the before/after. The `provisional-oss120b` run used a prompted stand-in model and is labelled so. Neither is a fine-tuning result.\n\n"
                          "**If it goes wrong:** no scorecard means no run has been saved yet."),
        new_code_cell("from IPython.display import Markdown, display\n"
                      f"for card in sorted((ROOT / {s['evidence']!r}).glob('*/scorecard.md')):\n"
                      "    display(Markdown(card.read_text(encoding='utf-8')))"),
        new_markdown_cell("## 6. Compare base and tuned\n\n**Do this:** after the base and tuned runs exist, run the cell.\n\n"
                          "**You should see:** for each measure, the paired difference (tuned minus base) and its 95% confidence interval, "
                          "then `examples.md`: up to five cases the tuned models fixed and at least two they broke or left wrong, realistic cases first. It never invents a case.\n\n"
                          "**What just happened:** both runs used the same cases, prompts and rules. Each interval is after minus before: entirely above zero is an improvement, entirely below zero is a regression, and an interval that includes zero is no significant difference.\n\n"
                          "**If it goes wrong:** `Runs must cover the same cases` means the runs used different splits."),
        new_code_cell(f"if (ROOT / {s['evidence']!r} / 'tuned' / 'cases.jsonl').exists() and (ROOT / {s['evidence']!r} / 'base' / 'cases.jsonl').exists():\n"
                      f"    run('-m', 'labs.lab03_common.run', 'compare', '--lab', '{lab}', '--before', 'base', '--after', 'tuned')\n"
                      f"    run('-m', 'labs.lab03_common.run', 'examples', '--lab', '{lab}', '--before', 'base', '--after', 'tuned')\n"
                      "else:\n    print('Base and tuned runs are not saved yet: no comparison to show.')"),
        new_markdown_cell("## 7. Decide and clean up\n\n**Do this:** fill in the priced decision table in the guide for each step: keep the prompt, add retrieval, tune the extractor, tune the coder, or stop. "
                          "Then delete any deployment you created and record it in `evidence/RESOURCES.md`.\n\n"
                          "**You should see:** one decision per step, with its price and its evidence.\n\n"
                          "**What just happened:** you turned measured differences into a priced go or no-go for each step.\n\n"
                          "**If it goes wrong:** if the numbers do not support a decision, \"no significant difference\" and \"keep the prompt\" are valid results."),
    ]
    nb = new_notebook(cells=cells)
    nb.metadata = {"kernelspec": {"display_name": "Python (.venv)", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}}
    return nb


def main():
    for lab, s in SPEC.items():
        path = ROOT / s["file"]
        nbformat.write(build(lab), path)
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
