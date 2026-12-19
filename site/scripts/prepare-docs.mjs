// Build-time step: assemble site/docs from the customer-facing markdown, notebooks and scorecards.
// The repository files stay the single source of truth; site/docs is generated and git-ignored.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createSlugger } from '@docusaurus/utils';
import { neutralEnv } from './neutral-env.mjs';
import { HUB_TABS, HUB_PAGES } from './hub-meta.mjs';

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = path.resolve(SITE, '..');
const OUT = path.join(SITE, 'docs');
const AUTHORED = path.join(SITE, 'content');
const REPO_URL = (process.env.SITE_REPO_URL || 'https://github.com/dhangerkapil/foundry-compute-finetuning').replace(/\/$/, '');
const BRANCH = process.env.SITE_REPO_BRANCH || 'main';

// Repository markdown published on the site, keyed by repo path -> site path (under docs/).
const PUBLISHED = {
  'docs/AGENDA.md': 'get-started/agenda.md',
  'setup/README.md': 'get-started/setup.md',
  'docs/concepts/m1-hill-climbing-machine.md': 'concepts/m1-hill-climbing-machine.md',
  'docs/concepts/m2-customization-stack.md': 'concepts/m2-customization-stack.md',
  'docs/concepts/01-when-to-fine-tune.md': 'concepts/01-when-to-fine-tune.md',
  'docs/concepts/02-training-types-and-where-they-run.md': 'concepts/02-training-types-and-where-they-run.md',
  'docs/concepts/03-governance-and-risk.md': 'concepts/03-governance-and-risk.md',
  'docs/concepts/04-reading-the-evidence.md': 'concepts/04-reading-the-evidence.md',
  'docs/concepts/real-world-complexity.md': 'concepts/real-world-complexity.md',
  'docs/concepts/glossary.md': 'concepts/glossary.md',
  'docs/labs/lab00.md': 'labs/lab00.md',
  'docs/labs/lab01.md': 'labs/lab01.md',
  'docs/labs/lab02.md': 'labs/lab02.md',
  'docs/labs/lab02-preview.md': 'labs/lab02-preview.md',
  'docs/labs/lab03a.md': 'labs/lab03a.md',
  'docs/labs/lab03b.md': 'labs/lab03b.md',
  'docs/labs/lab03c.md': 'labs/lab03c.md',
  'docs/labs/lab03d.md': 'labs/lab03d.md',
  'docs/labs/lab04.md': 'mai/lab04-mai-code-repair.md',
  'docs/labs/lab04-cost-model.md': 'mai/lab04-cost-model.md',
  'docs/labs/lab05.md': 'managed-compute/lab05-serving-choices.md',
  'docs/labs/day03-preview.md': 'labs/day03-preview.md',
  'docs/labs/lab06.md': 'labs/lab06.md',
  'docs/labs/rle-preview.md': 'labs/rle-preview.md',
  'docs/mai/mai-01-meet-the-mai-models.md': 'mai/mai-01-meet-the-mai-models.md',
  'docs/mai/mai-02-fine-tune-mai-code-with-rft.md': 'mai/mai-02-fine-tune-mai-code-with-rft.md',
  'docs/mai/mai-03-mai-agent-hill-climb.md': 'mai/mai-03-mai-agent-hill-climb.md',
  'docs/managed-compute/mc-01-deploy-and-call.md': 'managed-compute/mc-01-deploy-and-call.md',
  'docs/managed-compute/mc-02-lora-multi-lora.md': 'managed-compute/mc-02-lora-multi-lora.md',
  'docs/managed-compute/mc-03-operations-economics.md': 'managed-compute/mc-03-operations-economics.md',
  'docs/facilitator/RUNBOOK.md': 'facilitator/runbook.md',
  'docs/facilitator/TROUBLESHOOTING.md': 'facilitator/troubleshooting.md',
  'docs/facilitator/lab00-notes.md': 'facilitator/lab00-notes.md',
  'docs/facilitator/lab01-lab02.md': 'facilitator/lab01-lab02.md',
  'docs/facilitator/lab03ab-notes.md': 'facilitator/lab03ab-notes.md',
  'docs/facilitator/lab03cd-notes.md': 'facilitator/lab03cd-notes.md',
  'docs/facilitator/lab04-notes.md': 'facilitator/lab04-notes.md',
  'docs/facilitator/lab06-notes.md': 'facilitator/lab06-notes.md',
  'docs/capstone/decision-record.md': 'facilitator/capstone-decision-record.md',
  'docs/capstone/worked-example.md': 'facilitator/capstone-worked-example.md',
  'docs/sources.md': 'reference/sources.md',
  'docs/platform-status.md': 'reference/platform-status.md',
  'docs/HARNESS_API.md': 'reference/harness-api.md',
  'harness/README.md': 'reference/harness-cli.md',
};
// Hub progress is saved in the browser by card ID. A page that moved keeps the ID of its first
// published path, so a participant's saved status and older progress exports still apply.
const PROGRESS_IDS = {
  'managed-compute/lab05-serving-choices.md': 'labs/lab05',
  'mai/lab04-mai-code-repair.md': 'labs/lab04',
  'mai/lab04-cost-model.md': 'labs/lab04-cost-model',
};

// Scorecards published as results pages (one per lab and round that has landed).
const PAIRED_OVERVIEW = 'This page reproduces the scorecard from the lab\'s evidence pack. Build-environment names are replaced with neutral wording; nothing else is changed. It compares the model you can run without fine-tuning with the model you run after fine-tuning, on the same frozen test set and prompt. A paired 95% confidence interval that includes zero is reported as **no significant difference**. Read [Reading the evidence](../concepts/04-reading-the-evidence.md) first if these tables are new to you.';
// Round 3 closed time-boxed (T109); R3_LINK is replaced with the evidence link when the page is written.
const R3_ROUND = 'Round 3 has closed, time-boxed, with no measured round-3 gain, no-gain result or regression for any pack: see R3_LINK.';
const RESULTS = [
  { src: 'evidence/lab00/run2/scorecard.md', out: 'results/lab00.md', title: 'Lab 0 results: banking intents', lab: 'labs/lab00.md' },
  { src: 'evidence/lab01/trackA/scorecard.md', out: 'results/lab01-track-a.md', title: 'Lab 1 results: Track A extraction', lab: 'labs/lab01.md', round2: true },
  { src: 'evidence/lab01/trackB/scorecard.md', out: 'results/lab01-track-b.md', title: 'Lab 1 results: Track B extraction', lab: 'labs/lab01.md' },
  { src: 'evidence/lab02/trackA/scorecard.md', out: 'results/lab02-track-a.md', title: 'Lab 2 results: Track A coding', lab: 'labs/lab02.md' },
  { src: 'evidence/lab02/trackB/scorecard.md', out: 'results/lab02-track-b.md', title: 'Lab 2 results: Track B coding', lab: 'labs/lab02.md', round2: true },
  {
    src: 'evidence/round2/scorecard.md', out: 'results/round2-scoped.md', title: 'Round 2 results: Track A extraction and Track B coding', lab: 'labs/lab01.md',
    round: 'round 2, scoped to two packs: Track A extraction (Lab 1) and Track B coding (Lab 2). The other packs were not run in round 2. ' + R3_ROUND,
    description: 'Scoped round-2 results for Track A extraction and Track B coding, beside round 1. Track A is exploratory after a failed validation gate; the tuning effect is not isolated.',
    overview: 'This page reproduces the round-2 scorecard. Build-environment names are replaced with neutral wording; nothing else is changed. It covers only two packs: Track A extraction (Lab 1) and Track B coding (Lab 2). Read three qualifications before the numbers. First, the Track A recipe failed its pre-registered validation gate for invalid outputs, so its results are **exploratory**. Second, the untuned model runs on Managed Compute and the tuned model runs serverless, so this compares the model you can run without fine-tuning with the model you run after fine-tuning; it does not isolate the effect of fine-tuning. Third, synthetic test sets were not measured in this round, and missing results are not zero scores. Read [Reading the evidence](../concepts/04-reading-the-evidence.md) first if these tables are new to you.',
  },
  // Labs 3A-3D publish the complete base-versus-tuned comparison; the single-run scorecards are linked as run details.
  { src: 'evidence/lab03a/README.md', out: 'results/lab03a.md', title: 'Lab 3A results: dispute intake', lab: 'labs/lab03a.md', runs: ['evidence/lab03a/base/scorecard.md', 'evidence/lab03a/tuned/scorecard.md'] },
  { src: 'evidence/lab03b/README.md', out: 'results/lab03b.md', title: 'Lab 3B results: settlement exceptions', lab: 'labs/lab03b.md', runs: ['evidence/lab03b/base/scorecard.md', 'evidence/lab03b/tuned/scorecard.md'] },
  { src: 'evidence/lab03c/scorecard.md', out: 'results/lab03c.md', title: 'Lab 3C results: complaints and notices', lab: 'labs/lab03c.md', runs: ['evidence/lab03c/base/scorecard.md', 'evidence/lab03c/tuned/scorecard.md'] },
  { src: 'evidence/lab03d/scorecard.md', out: 'results/lab03d.md', title: 'Lab 3D results: claims and submissions', lab: 'labs/lab03d.md', runs: ['evidence/lab03d/base/scorecard.md', 'evidence/lab03d/tuned/scorecard.md'] },
  {
    src: 'evidence/lab04/scorecard.md', out: 'results/lab04.md', title: 'Lab 4 results: MAI code repair', lab: 'mai/lab04-mai-code-repair.md',
    description: 'Tuned MAI code-repair results against a frontier reference, with individual Wilson intervals. No deployed base score, so no paired fine-tuning effect is claimed.',
    overview: 'This page reproduces the Lab 4 scorecard. Build-environment names are replaced with neutral wording; nothing else is changed. **It is not a base-versus-tuned comparison.** The untuned MAI base had no deployed score in this environment, so there is no paired test and no fine-tuning improvement claim. The deployed results compare the tuned model with a different frontier reference using individual Wilson 95% intervals, beside the service validation telemetry. Read [Reading the evidence](../concepts/04-reading-the-evidence.md) for the difference between individual and paired intervals.',
  },
];

// Sidebar label and the bold summary block for each results page. Every decimal figure in a verdict must
// appear in the scorecard (or a listed check file) to the precision shown; the build fails otherwise.
// An improvement means the paired 95% interval excludes zero on that set; otherwise no significant difference.
const SAME_MODEL = 'This compares the model you can run without fine-tuning with the model you run after fine-tuning, so it does not isolate the effect of fine-tuning on its own.';
const RESULT_META = {
  'results/lab00.md': {
    label: 'Lab 0: Banking intents', pack: 'Lab 0 banking intents, run 2',
    test: '300 frozen banking-intent items (public Banking77 subset). The set was inspected while diagnosing run 1, so it is not a new independent holdout.',
    metric: 'Accuracy.',
    verdict: 'First attempt: tuned minus base -14.67 points (-19.67 to -9.33), a significant **drop**, with 52 of 300 tuned answers invalid. With up to 5 attempts per item: +0.67 points (-2.67 to +4.00), **no significant difference**.',
    comparison: SAME_MODEL,
  },
  'results/lab01-track-a.md': {
    label: 'Lab 1: Track A', pack: 'Track A extraction (a-extract), round 1',
    test: 'Synthetic dispute and settlement documents, plus a small realistic set.',
    metric: 'Record exact match; field F1 is reported beside it.',
    verdict: 'Record exact match: synthetic +0.28 (0.21 to 0.35), an **improvement**; realistic +0.20 (0.00 to 0.40), **no significant difference**. Field F1: synthetic +0.014 (-0.003 to +0.029), no significant difference; realistic +0.04 (0.005 to 0.088), an improvement.',
    comparison: SAME_MODEL,
  },
  'results/lab01-track-b.md': {
    label: 'Lab 1: Track B', pack: 'Track B extraction (b-extract), round 1',
    test: 'Synthetic complaint, claims and onboarding documents, plus a small realistic set.',
    metric: 'Record exact match; field F1 is reported beside it.',
    verdict: 'Record exact match: synthetic +0.46 (0.40 to 0.52), an **improvement**; realistic 0.00 (-0.15 to +0.15), **no significant difference**. Field F1: synthetic +0.065 (0.056 to 0.074), an improvement; realistic +0.012 (-0.027 to +0.048), no significant difference.',
    comparison: SAME_MODEL,
  },
  'results/lab02-track-a.md': {
    label: 'Lab 2: Track A', pack: 'Track A coding (a-code), round 1',
    test: 'Synthetic dispute and exception texts with a closed label list, plus a small realistic set.',
    metric: 'Accuracy.',
    verdict: 'Accuracy: synthetic +0.20 (0.15 to 0.25), an **improvement**; realistic +0.05 (0.00 to 0.15), **no significant difference**.',
    comparison: SAME_MODEL,
  },
  'results/lab02-track-b.md': {
    label: 'Lab 2: Track B', pack: 'Track B coding (b-code), round 1',
    test: 'Synthetic complaint and claims texts with a closed label list, plus a small realistic set.',
    metric: 'Accuracy.',
    verdict: 'Accuracy: synthetic +0.14 (0.08 to 0.19), an **improvement**; realistic -0.15 (-0.30 to 0.00), **no significant difference**.',
    comparison: SAME_MODEL,
  },
  'results/round2-scoped.md': {
    label: 'Round 2: scoped results', pack: 'Track A extraction (a-extract) and Track B coding (b-code), round 2',
    test: '20-item realistic sets and 100-item sealed sets for both packs; synthetic sets were not measured.',
    metric: 'Field F1 (Track A); accuracy (Track B).',
    verdict: 'Track A field F1, **exploratory**: realistic +0.046 (+0.003 to +0.095), an improvement; sealed +0.009 (-0.015 to +0.029), no significant difference. Track B accuracy: realistic -0.05 (-0.15 to 0.00), **no significant difference**; sealed +0.09 (+0.02 to +0.17), an **improvement**.',
    comparison: SAME_MODEL,
  },
  'results/lab03a.md': {
    label: 'Lab 3A: Dispute intake', pack: 'Lab 3A dispute-intake workflow, round 1',
    test: '102 synthetic dispute cases, plus 7 realistic cases.',
    metric: 'Ticket correctness.',
    verdict: 'Ticket correctness: synthetic +8.8 points (-1.0 to +18.6), **no significant difference**; realistic +14.3 points (0.0 to +42.9), no significant difference. Straight-through processing stayed at 0%.',
    comparison: SAME_MODEL,
    check: ['evidence/lab03a/compare-base-vs-tuned.json'],
  },
  'results/lab03b.md': {
    label: 'Lab 3B: Settlement exceptions', pack: 'Lab 3B settlement-exception workflow, round 1',
    test: '99 synthetic settlement messages, plus 7 realistic messages.',
    metric: 'Ticket correctness.',
    verdict: 'Ticket correctness: synthetic +15.2 points (+4.0 to +27.3), an **improvement**; realistic 0.0 points (-42.9 to +42.9), **no significant difference**. Schema-valid realistic answers fell from 6 of 7 to 4 of 7.',
    comparison: SAME_MODEL,
  },
  'results/lab03c.md': {
    label: 'Lab 3C: Complaints', pack: 'Lab 3C complaint and notice workflow, round 1',
    test: 'Synthetic complaint and regulatory-notice cases, plus a small realistic set.',
    metric: 'Ticket exact reference agreement.',
    verdict: 'Ticket agreement: synthetic +0.61 (+0.51 to +0.71), an **improvement**; realistic 0.00 (0.00 to 0.00), **no significant difference**. Realistic all-fields extraction -0.17 (-0.50 to 0.00), no significant difference.',
    comparison: SAME_MODEL,
  },
  'results/lab03d.md': {
    label: 'Lab 3D: Claims', pack: 'Lab 3D claims and submission workflow, round 1',
    test: 'Synthetic FNOL and commercial-submission cases, plus a small realistic set.',
    metric: 'Ticket exact reference agreement.',
    verdict: 'Ticket agreement: synthetic +0.37 (+0.29 to +0.46), an **improvement**; realistic 0.00 (-0.40 to +0.40), **no significant difference**.',
    comparison: SAME_MODEL,
  },
  'results/lab04.md': {
    label: 'Lab 4: MAI code repair', pack: 'Lab 4 MAI code repair, final tuned model',
    test: '20 held-out finance code-repair tasks with unit tests.',
    metric: 'pass@1, with individual Wilson 95% intervals.',
    verdict: 'Tuned model 20 of 20 (83.9% to 100%), the same as the frontier reference. There is no deployed base score, so **no fine-tuning improvement is claimed**.',
  },
};
const USE_CASE_LABELS = {
  'use-cases/uc1-extraction.md': 'UC1: Extraction',
  'use-cases/uc2-taxonomy-coding.md': 'UC2: Taxonomy coding',
  'use-cases/uc3-disputes.md': 'UC3: Disputes',
  'use-cases/uc4-settlement-exceptions.md': 'UC4: Settlement exceptions',
  'use-cases/uc5-complaints.md': 'UC5: Complaints',
  'use-cases/uc6-claims.md': 'UC6: Claims',
};
const NOTEBOOK_LABELS = { lab00: 'Lab 0', lab01: 'Lab 1', lab02: 'Lab 2', lab03a: 'Lab 3A', lab03b: 'Lab 3B', lab03c: 'Lab 3C', lab03d: 'Lab 3D', lab04: 'Lab 4', lab05: 'Lab 5', day03: 'Day 3', mai01: 'MAI-1', mai02: 'MAI-2', mai03: 'MAI-3', rle01: 'RL-1', mc01: 'MC-1', mc02: 'MC-2', mc03: 'MC-3' };

// Sidebar label, card description and page title for each rendered notebook. The build fails if a notebook has no entry.
// Titles use one style (lower case after the colon, as on the results pages) and replace the notebook's own H1.
const NOTEBOOK_PAGES = {
  'labs/lab06/lab06_optional.ipynb': ['Lab 6 notebook', 'Inspect the LLM-judge rubric, fixed validation selection and dated preview access offline. Integration mechanics only; no quality claim.', 'Lab 6: optional training and tuning previews'],
  'labs/lab00/lab00_evaluate_first.ipynb': ['Lab 0 notebook', 'Score the untuned and the fine-tuned gpt-oss-20b on the same 300 frozen banking-intent items, with saved outputs.', 'Lab 0: evaluate first'],
  'labs/lab01/lab01_extraction.ipynb': ['Lab 1 notebook', 'Turn long financial documents into strict JSON records that say UNKNOWN instead of guessing, and score base against tuned.', 'Lab 1: document-to-data extraction'],
  'labs/lab02/lab02_coding.ipynb': ['Lab 2 notebook', 'Code texts against a closed financial taxonomy and measure auto-coding at a 99% precision target.', 'Lab 2: large-taxonomy coding'],
  'labs/lab02/lab02_preview_rft.ipynb': ['Lab 2 preview: RFT', 'Offline preview of reinforcement fine-tuning: prepare data, test the exact-code reward and inspect saved runs.', 'Lab 2 optional preview: exact-code RFT'],
  'labs/lab03a_disputes/lab03a_dispute_intake.ipynb': ['Lab 3A notebook', 'Run the card-dispute intake workflow step by step on the base and tuned models, with Reg E and Reg Z clocks.', 'Lab 3A: dispute intake'],
  'labs/lab03b_settlement/lab03b_settlement_intake.ipynb': ['Lab 3B notebook', 'Run the settlement-exception intake workflow from message to desk queue on the base and tuned models.', 'Lab 3B: settlement-exception intake'],
  'labs/lab03c_complaints/lab03c.ipynb': ['Lab 3C notebook', 'Read saved base and tuned runs of the complaint and regulatory-notice workflow and rebuild mixed variants offline.', 'Lab 3C: complaint and regulatory-notice intake'],
  'labs/lab03d_claims/lab03d.ipynb': ['Lab 3D notebook', 'Read saved base and tuned runs of the claims (FNOL) and submission workflow and rebuild mixed variants offline.', 'Lab 3D: claims and submission intake'],
  'labs/lab04/lab04_mai_code_repair.ipynb': ['Lab 4 notebook', 'Read one bounded reinforcement fine-tuning experiment on an MAI code model: pass@1, grader reward and their limits.', 'Lab 4: MAI code repair'],
  'labs/lab05/lab05_serving_choices.ipynb': ['Lab 5 notebook', 'Compare serving choices for a tuned model offline; cells that call Azure run only when you switch them on.', 'Lab 5: serving choices'],
  'labs/mai01/mai01_meet_the_mai_models.ipynb': ['MAI-1 notebook', 'List the MAI models in your region, call MAI-Thinking-1, Microsoft-Decision-1.1 and MAI-Transcribe-2-Streaming live, record what is gated, and clean up.', 'MAI-1: meet the MAI models'],
  'labs/mai02/mai02_rft_mai_code.ipynb': ['MAI-2 notebook', 'Replay a committed RFT run on MAI-Code-1.1-Flash offline: grade repairs with the unit-test grader, compare before and after with a paired 95% interval, and dry-run the job request.', 'MAI-2: fine-tune MAI-Code-1.1-Flash with RFT'],
  'labs/mai03/mai03_agent_hillclimb.ipynb': ['MAI-3 notebook', 'Take apart the MAI code-repair agent offline: its task, its run_tests tool, one scripted episode, hidden-test grading, the five splits and the deployment lifecycle rules.', 'MAI-3: MAI agent hill-climb'],
  'labs/mc01/mc01_deploy_and_call.ipynb': ['MC-1 notebook', 'Deploy gpt-oss-20b on one Managed Compute GPU, call it with a Content Safety check, read its Azure Monitor metrics, delete it and count the cost.', 'MC-1: deploy and call an open model'],
  'labs/mc02/mc02_lora_multi_lora.ipynb': ['MC-2 notebook', 'Serve two LoRA adapters on one gpt-oss-120b Managed Compute target, call each by name, score them on the same serving, run the gates and tear down.', 'MC-2: LoRA adapters and multi-LoRA serving'],
  'labs/mc03/mc03_operations_economics.ipynb': ['MC-3 notebook', 'Read serving measurements, inspect token and GPU telemetry, compare dated list-price scenarios, and prepare open-weight teacher labels. Offline by default, with a guarded live option.', 'MC-3: operations and economics'],
  'labs/preview/day03_programmed_training.ipynb': ['Day 3 preview notebook', 'Optional offline preview of grounded extraction: a tool contract and grader on synthetic notices.', 'Optional Day 3: grounded extraction, offline first'],
  'labs/rle01/rle01_fsi_desk.ipynb': ['RL-1 notebook', 'Test and validate the intake desk grader, run the untuned baseline and a short GRPO pilot on Programmed Training, and compare them with a paired 95% interval.', 'RL-1: the intake desk on Programmed Training'],
};

// One card description per notebook folder, for folders that hold more than one notebook.
const NOTEBOOK_DIR_DESCRIPTIONS = {
  lab02: 'Code texts against a closed financial taxonomy, plus an optional offline preview of reinforcement fine-tuning.',
};

// Notebooks rendered read-only under their lab, keyed by repo folder.
const NOTEBOOK_DIRS = ['labs'];
const IMAGE_EXT = new Set(['.png', '.svg', '.jpg', '.jpeg', '.gif']);

const posix = (p) => p.split(path.sep).join('/');
const relFrom = (fromOut, to) => { const r = path.posix.relative(path.posix.dirname(fromOut), to); return r.startsWith('.') ? r : `./${r}`; };
// Mirrors the customer export's exclusions so a working-copy build links only to files the export publishes.
const INTERNAL = /^(docs\/PLAN\.md|docs\/ROUND3-SPEC\.md|docs\/WORKFLOW_AUTH_PLAN\.md|docs\/T\d+[-_][^/]*\.md|docs\/.*T\d+[-_][^/]*IMPLEMENTATION[^/]*\.md|docs\/facilitator\/FRESH-EYES\.md|(?!README\.md$)[^/]+\.md|outputs(\/.*)?|internal(\/.*)?)$|(^|\/)\./;
const exists = (rel) => !INTERNAL.test(rel) && fs.existsSync(path.join(ROOT, rel));
const isDir = (rel) => exists(rel) && fs.statSync(path.join(ROOT, rel)).isDirectory();
const githubUrl = (rel, anchor = '') => `${REPO_URL}/${isDir(rel) ? 'tree' : 'blob'}/${BRANCH}/${rel.split('/').map(encodeURIComponent).join('/')}${anchor}`;
const warnings = [];

function walk(dir, filter) {
  const out = [];
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name.startsWith('.') || ['node_modules', '__pycache__', 'tests', 'outputs'].includes(entry.name)) continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walk(full, filter));
    else if (filter(full)) out.push(full);
  }
  return out;
}

// Map of repo path -> site path for everything that becomes a site page.
const pageMap = { ...PUBLISHED };
for (const r of RESULTS) pageMap[r.src] = r.out;
const notebooks = NOTEBOOK_DIRS.flatMap((d) => walk(path.join(ROOT, d), (f) => f.endsWith('.ipynb')))
  .map((f) => posix(path.relative(ROOT, f)))
  .sort();
for (const nb of notebooks) pageMap[nb] = `notebooks/${nb.replace(/^labs\//, '').replace(/\.ipynb$/, '.md')}`;

function frontMatter(fields) {
  const lines = Object.entries(fields)
    .filter(([, v]) => v !== undefined && v !== null && v !== '')
    .map(([k, v]) => `${k}: ${typeof v === 'number' ? v : JSON.stringify(String(v))}`);
  return `---\n${lines.join('\n')}\n---\n\n`;
}

function stripFrontMatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n/);
  return m ? { fm: m[1], body: text.slice(m[0].length) } : { fm: '', body: text };
}

function plain(md) {
  return md
    .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/[*_`>#]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

function describe(body) {
  for (const block of body.split(/\r?\n\s*\r?\n/)) {
    const t = block.trim();
    if (!t || /^(#|\||!\[|```|:::|<|- |\d+\. |---)/.test(t)) continue;
    const text = plain(t).replace(/^Allow [^.]*\.\s*/, '');
    if (text.length < 30) continue;
    const sentence = text.match(/^.*?[.!?](\s|$)/);
    const first = (sentence ? sentence[0] : text).trim();
    return first.length > 200 ? `${first.slice(0, 197).trimEnd()}...` : first;
  }
  return '';
}

// Rewrite one link target found in a file at repo path `fromRel` that is written to site path `outRel`.
function rewriteTarget(target, fromRel, outRel) {
  if (!target || /^(https?:|mailto:|#|data:)/i.test(target)) return target;
  if (target.startsWith('repo:')) {
    const rel = target.slice(5).split('#')[0];
    if (!exists(rel)) return null;
    if (IMAGE_EXT.has(path.posix.extname(rel).toLowerCase())) {
      copyAsset(rel, `assets/${rel}`);
      return relFrom(outRel, `assets/${rel}`);
    }
    return githubUrl(rel, target.includes('#') ? target.slice(target.indexOf('#')) : '');
  }
  if (fromRel.startsWith('site/content/')) return target;
  const hashAt = target.indexOf('#');
  const rawPath = hashAt >= 0 ? target.slice(0, hashAt) : target;
  const anchor = hashAt >= 0 ? target.slice(hashAt) : '';
  if (!rawPath) return target;
  let decoded;
  try { decoded = decodeURIComponent(rawPath); } catch { decoded = rawPath; }
  const repoRel = path.posix.normalize(path.posix.join(path.posix.dirname(fromRel), decoded)).replace(/\/$/, '');
  if (repoRel.startsWith('..')) return null;
  if (repoRel === 'docs/PLAN.md' && anchor.startsWith('#7-')) return relFrom(outRel, 'concepts/04-reading-the-evidence.md');
  if (pageMap[repoRel]) {
    return relFrom(outRel, pageMap[repoRel]) + anchor;
  }
  if (IMAGE_EXT.has(path.posix.extname(repoRel).toLowerCase()) && exists(repoRel)) {
    const assetOut = `assets/${repoRel}`;
    copyAsset(repoRel, assetOut);
    return relFrom(outRel, assetOut);
  }
  if (exists(repoRel)) return githubUrl(repoRel, anchor);
  return null;
}

const copiedAssets = new Set();
function copyAsset(repoRel, outRel) {
  if (copiedAssets.has(outRel)) return;
  const dest = path.join(OUT, outRel);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.copyFileSync(path.join(ROOT, repoRel), dest);
  copiedAssets.add(outRel);
}

function rewriteLinks(body, fromRel, outRel) {
  let inFence = false;
  return body.split('\n').map((line) => {
    if (/^\s*(```|~~~)/.test(line)) { inFence = !inFence; return line; }
    if (inFence) return line;
    return line.replace(/(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]+)>?(\s+"[^"]*")?\s*\)/g, (all, bang, text, target, title) => {
      const next = rewriteTarget(target, fromRel, outRel);
      if (next === null) {
        warnings.push(`${fromRel}: link to unpublished target ${target} kept as text`);
        return bang ? `*${text || 'image'}*` : text;
      }
      return `${bang}[${text}](${next}${title || ''})`;
    });
  }).join('\n');
}

function write(outRel, text) {
  const dest = path.join(OUT, outRel);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  // Every generated page carries neutral build-environment wording (see neutral-env.mjs).
  fs.writeFileSync(dest, neutralEnv(text.replace(/\r\n/g, '\n')));
}

// Lab pages get a box that links each notebook of the lab, both rendered and as source.
const LAB_CODE = {
  'labs/lab06.md': ['labs/lab06'],
  'labs/rle-preview.md': ['labs/rle01'],
  'labs/lab00.md': ['labs/lab00'], 'labs/lab01.md': ['labs/lab01'], 'labs/lab02.md': ['labs/lab02'],
  'labs/lab02-preview.md': ['labs/lab02'], 'labs/lab03a.md': ['labs/lab03a_disputes'],
  'labs/lab03b.md': ['labs/lab03b_settlement'], 'labs/lab03c.md': ['labs/lab03c_complaints'],
  'labs/lab03d.md': ['labs/lab03d_claims'], 'mai/lab04-mai-code-repair.md': ['labs/lab04'], 'managed-compute/lab05-serving-choices.md': ['labs/lab05'],
  'mai/mai-01-meet-the-mai-models.md': ['labs/mai01'],
  'mai/mai-02-fine-tune-mai-code-with-rft.md': ['labs/mai02'],
  'mai/mai-03-mai-agent-hill-climb.md': ['labs/mai03'],
  'managed-compute/mc-01-deploy-and-call.md': ['labs/mc01'],
  'managed-compute/mc-02-lora-multi-lora.md': ['labs/mc02'],
  'managed-compute/mc-03-operations-economics.md': ['labs/mc03'],
};

function notebookBox(outRel) {
  const dirs = LAB_CODE[outRel];
  if (!dirs) return '';
  const own = notebooks.filter((nb) => dirs.some((d) => nb.startsWith(`${d}/`)));
  const lines = own.map((nb) => `- **${NOTEBOOK_PAGES[nb]?.[0] || path.posix.basename(nb)}** (\`${path.posix.basename(nb)}\`): [read it on this site](${relFrom(outRel, pageMap[nb])}) or [open the source notebook](${githubUrl(nb)})`);
  const code = dirs.filter(isDir).map((d) => `- Lab code folder: [${d}](${githubUrl(d)})`);
  if (!lines.length && !code.length) return '';
  return `:::info[Notebooks and code for this lab]\n\n${[...lines, ...code].join('\n')}\n\n:::\n\n`;
}

function insertAfterH1(body, block) {
  if (!block) return body;
  const m = body.match(/^# .*\n/m);
  if (!m) return block + body;
  const at = m.index + m[0].length;
  return `${body.slice(0, at)}\n${block}${body.slice(at)}`;
}

// Per-lab page furniture: one-line card summary, the bold metadata block, 'Check your understanding' and 'Next'.
// Cost figures are planning estimates from each guide's own dated cost section, not invoices.
const RATES = 'Planning figures recorded 11 December 2026 in the [Lab 0 price research](repo:evidence/lab00/research.md) and the [spend log](repo:evidence/SPEND.md). The USD 3.95 A100 hour is a portal estimate from our test subscription, UNVERIFIED against the public pricing page. Check current rates on [Microsoft Foundry Models pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)';
const LAB_META = {
  'labs/lab00.md': {
    description: 'Measure an untuned gpt-oss-20b on banking intents, fine-tune it once, and score both on the same frozen test set.',
    time: '75 minutes',
    cost: `One SFT job (planning allowance USD 40, the same one-epoch allowance as Lab 1), USD 2.50 for tuned evaluation, and a share of the shared base host at USD 3.95 per A100 hour. ${RATES}.`,
    prereqs: '[Setup and readiness](../get-started/setup.md) complete; [Reading the evidence](../concepts/04-reading-the-evidence.md) read.',
    build: 'A frozen intent test set, a base score, one supervised fine-tuning job and a tuned score.',
    evidence: 'A before/after evidence pack with a paired 95% confidence interval ([Lab 0 results](../results/lab00.md)).',
    questions: [
      'Why must the base and the tuned model be scored on the same frozen test set with the same prompt?',
      'A paired 95% interval of [-0.027, +0.040] for accuracy: what do you report?',
      'Which resource keeps billing after the lab ends, and how do you stop it?',
    ],
    next: ['Lab 1: turn documents into checked records', 'lab01.md'],
  },
  'labs/lab01.md': {
    description: 'Fine-tune an extractor that turns long financial documents into strict JSON records and returns UNKNOWN instead of guessing.',
    time: '105 minutes',
    cost: `About USD 42.50 per team per track: USD 40 for one SFT job and USD 2.50 for tuned evaluation, plus a share of shared hosting (USD 3.95 per A100 hour, USD 0.30 per tuned-deployment hour). ${RATES}.`,
    prereqs: '[Lab 0](lab00.md) complete; your track chosen (Track A payments and disputes, or Track B insurance and onboarding).',
    build: 'A tuned extractor for your track and its baseline ladder (base, larger open model, frontier comparator).',
    evidence: 'Field F1, record exact match, schema validity and invented-field rate, paired on synthetic and realistic sets ([Track A](../results/lab01-track-a.md), [Track B](../results/lab01-track-b.md); round 2 for Track A: [Round 2 results](../results/round2-scoped.md)).',
    questions: [
      'Why does the extraction contract require UNKNOWN for a field the document does not support?',
      'Your synthetic record exact match improves but the realistic interval includes zero. What do you tell a model-risk reviewer?',
      'Which checks stay outside the model, even after fine-tuning?',
    ],
    next: ['Lab 2: code against a closed label list', 'lab02.md'],
  },
  'labs/lab02.md': {
    description: 'Fine-tune a coder that assigns one label from a closed financial taxonomy, then measure auto-coding at a 99% precision target.',
    time: '90 minutes',
    cost: `About USD 42.50 per team: USD 40 for one-epoch SFT and USD 2.50 for tuned evaluation; optional facilitator reruns cost USD 2.50 (gpt-oss-120b) or USD 25 (frontier) per pack. ${RATES}.`,
    prereqs: '[Lab 1](lab01.md) complete, on the same track.',
    build: 'A tuned coder on the full label list, a label-space sweep and an auto-coding threshold.',
    evidence: 'Accuracy, macro F1 and coverage at 99% precision, paired on synthetic and realistic sets ([Track A](../results/lab02-track-a.md), [Track B](../results/lab02-track-b.md); round 2 for Track B: [Round 2 results](../results/round2-scoped.md)).',
    questions: [
      'Why is accuracy alone a poor measure when a few labels dominate the data?',
      'What does coverage at 99% precision tell an operations manager?',
      'Why are training settings chosen on validation data and never on the frozen test set?',
    ],
    next: [['Track A', 'Lab 3A: dispute intake workflow', 'lab03a.md'], ['Track B', 'Lab 3C: complaint and regulatory-notice intake', 'lab03c.md']],
  },
  'labs/lab02-preview.md': {
    description: 'Optional: see how reinforcement fine-tuning learns from an exact-code reward, using saved runs and a local grader.',
    time: '30 minutes',
    cost: 'USD 0 for the saved exercise (no cloud calls). The facilitator rehearsal is priced in the [current rehearsal status](#current-rehearsal-status) section.',
    prereqs: '[Lab 2](lab02.md) complete. Run it after Lab 5, or whenever the room has time.',
    build: 'Offline RFT files and an exact-code grader you can run locally.',
    evidence: 'A saved reward curve and the grader calibration; no tuned comparison is claimed until an adapter is served and scored.',
    questions: [
      'How does a reward from a grader differ from a labelled answer in SFT?',
      'Why is a rising reward curve not, by itself, evidence of a better model?',
      'What must exist before you compare an RFT model with the base?',
    ],
    next: ['Optional Day 3: grounded extraction with Programmed Training', 'day03-preview.md'],
  },
  'labs/lab03a.md': {
    description: 'Put the Track A extractor and coder inside a card-dispute workflow with Reg E and Reg Z clocks handled by rules.',
    time: '60 minutes',
    cost: `Tuned inference at USD 0.07 and 0.30 per million input and output tokens, plus base hosting at USD 3.95 per A100 hour for the hours the shared host runs; step 8 prices each step. ${RATES}.`,
    prereqs: '[Lab 1](lab01.md) and [Lab 2](lab02.md) complete on Track A.',
    build: 'An ingest, extract, rules, code and route pipeline, run on the base and on the tuned models.',
    evidence: 'Paired step-by-step comparisons, including mixed runs that change one step at a time ([Lab 3A results](../results/lab03a.md)).',
    questions: [
      'Why are the Reg E and Reg Z deadlines computed by rules instead of by the model?',
      'What do the mixed runs (tuned extractor with base coder, and the reverse) tell you?',
      'Straight-through stays at 0%. What does that mean for the business case?',
    ],
    next: ['Lab 3B: settlement-exception intake workflow', 'lab03b.md'],
  },
  'labs/lab03b.md': {
    description: 'Put the Track A extractor and coder inside a settlement-exception workflow that routes breaks to desk queues.',
    time: '60 minutes',
    cost: `Tuned inference at USD 0.07 and 0.30 per million input and output tokens, plus base hosting at USD 3.95 per A100 hour for the hours the shared host runs; step 8 prices each step. ${RATES}.`,
    prereqs: '[Lab 1](lab01.md) and [Lab 2](lab02.md) complete on Track A.',
    build: 'A settlement-exception pipeline from message to desk queue, run on the base and on the tuned models.',
    evidence: 'Paired step-by-step comparisons with schema-validity warnings on realistic messages ([Lab 3B results](../results/lab03b.md)).',
    questions: [
      'Ticket correctness improved on the synthetic set. Why is that not enough to deploy?',
      'Why does a drop in schema-valid answers on realistic messages matter more than a small accuracy change?',
      'Which step would you tune next, and what evidence would you need first?',
    ],
    next: ['MAI-2: fine-tune MAI-Code-1.1-Flash with RFT', '../mai/mai-02-fine-tune-mai-code-with-rft.md'],
  },
  'labs/lab03c.md': {
    description: 'Put the Track B extractor and coder inside a complaint and regulatory-notice workflow with evidence quotes and clocks.',
    time: '60 minutes',
    cost: 'USD 0 for the guided path: it reads saved base and tuned runs and rebuilds mixed variants locally with no model calls. Live reruns are priced in [step 7](#7-price-each-step-and-decide).',
    prereqs: '[Lab 1](lab01.md) and [Lab 2](lab02.md) complete on Track B.',
    build: 'A complaint-intake pipeline with notice flags, clocks, coding and routing, compared base against tuned.',
    evidence: 'Paired changes on synthetic and realistic cases, and priced decisions ([Lab 3C results](../results/lab03c.md)).',
    questions: [
      'Why must every extracted complaint fact carry an evidence quote?',
      'The synthetic gains are large but the realistic intervals include zero. What do you conclude?',
      'Which outputs would a complaints officer still review by hand?',
    ],
    next: ['Lab 3D: claims and submission intake', 'lab03d.md'],
  },
  'labs/lab03d.md': {
    description: 'Put the Track B extractor and coder inside a claims (FNOL) and commercial-submission intake workflow.',
    time: '60 minutes',
    cost: 'USD 0 for the guided path: it reads saved base and tuned runs and rebuilds mixed variants locally with no model calls. Live reruns are priced in [step 8](#8-price-each-step-and-decide).',
    prereqs: '[Lab 1](lab01.md) and [Lab 2](lab02.md) complete on Track B.',
    build: 'An FNOL and submission pipeline with completeness checks, appetite coding and simulated queues.',
    evidence: 'Paired changes on synthetic and realistic cases ([Lab 3D results](../results/lab03d.md)).',
    questions: [
      'Which page reference does the FNOL record carry, and what does the submission schema not promise?',
      'Why is the appetite recommendation reviewed by an underwriter rather than automated?',
      'How do you read a realistic-set interval of [-0.40, +0.40]?',
    ],
    next: ['MAI-2: fine-tune MAI-Code-1.1-Flash with RFT', '../mai/mai-02-fine-tune-mai-code-with-rft.md'],
  },
  'mai/lab04-mai-code-repair.md': {
    description: 'Run reinforcement fine-tuning on an MAI code model for finance code repair, and read honestly what the evidence can and cannot claim.',
    time: '60 minutes',
    cost: 'USD 50.00 estimated for the corrected Developer RFT run (USD 40 per job-hour, retail list rate dated 11 December 2026), plus USD 0.36 per hour tuned hosting. See [step 7](#7-price-the-experiment) for every rate and its source.',
    prereqs: '[Lab 0](../labs/lab00.md) complete; [Training types](../concepts/02-training-types-and-where-they-run.md) read.',
    build: 'A bounded RFT run with a graded code-repair task set, and a deployed tuned model.',
    evidence: 'Tuned results with individual Wilson intervals against a frontier reference. No deployed base score exists, so no paired fine-tuning effect is claimed ([Lab 4 results](../results/lab04.md)).',
    questions: [
      'Why can this lab not claim a fine-tuning improvement?',
      'What is the difference between an individual Wilson interval and a paired interval?',
      'Which grader version did training use, and why does that matter?',
    ],
    next: ['What does MAI reinforcement fine-tuning cost?', 'lab04-cost-model.md'],
  },
  'mai/lab04-cost-model.md': {
    description: 'Work out what MAI reinforcement fine-tuning costs from billed job-hours, and add the cost of using the result.',
    time: '20 minutes',
    cost: 'USD 0 (a reading and arithmetic exercise). Rates are dated in [step 1](#1-pick-the-available-tier-and-its-rate).',
    prereqs: '[Lab 4](lab04-mai-code-repair.md) read.',
    build: 'A cost estimate for a larger RFT dataset and for serving the tuned model.',
    evidence: 'A dated, sourced cost table you can rerun with your own volumes.',
    questions: [
      'Why is the training estimate based on billed job-hours and not elapsed time?',
      'Which costs continue after training finishes?',
      'Why is a larger-dataset estimate only a range?',
    ],
    next: ['Lab 5: serving choices', '../managed-compute/lab05-serving-choices.md'],
  },
  'managed-compute/lab05-serving-choices.md': {
    description: 'Choose how to serve a tuned model: Developer, serverless Global Standard or Managed Compute, with a break-even calculation.',
    time: '60 minutes',
    cost: `Under USD 1 for the guided calls (three calls cost about USD 0.00025; a Developer deployment for 24 hours about USD 0.075). ${RATES}.`,
    prereqs: '[Lab 0](../labs/lab00.md) complete, with a tuned model available.',
    build: 'Calls to an untuned and a tuned deployment, and a break-even table across serving options.',
    evidence: 'Token usage, latency and a volume at which Managed Compute becomes cheaper than serverless.',
    questions: [
      'When is a Developer deployment the right choice, and when is it not?',
      'At roughly what monthly volume does a dedicated Managed Compute host beat serverless in the table?',
      'What changes in the break-even if you run the host only during working hours?',
    ],
    next: ['Optional preview: learn from an exact-code reward', '../labs/lab02-preview.md'],
  },
  'labs/day03-preview.md': {
    description: 'Optional: preview grounded extraction with Programmed Training, offline first, with a bounded facilitator-only cloud run.',
    time: '45 minutes',
    cost: 'USD 0 offline. The facilitator-only cloud smoke is priced in [step 5](#5-read-the-bounded-run-contract).',
    prereqs: '[Lab 1](lab01.md) complete.',
    build: 'Eight original synthetic cases and a local grader run.',
    evidence: 'A local grader report; no cloud result is claimed unless the facilitator run completes.',
    questions: [
      'Why does the preview run offline first?',
      'What does the bounded run contract limit?',
      'How do you verify clean-up after a cloud run?',
    ],
    next: ['Results', '../results/lab00.md'],
  },
  'labs/lab06.md': {
    description: 'Optional integration demonstration of an LLM-judge training loop, plus public-source Frontier Tuning and weight-import talk tracks.',
    time: '45 minutes',
    cost: 'USD 0 offline. USD 5 planning estimate for the optional facilitator integration run; billing unverified.',
    prereqs: 'Workshop Python environment; preview training access only for the optional live demonstration.',
    build: 'Scripted rubric checks, fixed validation selection and a dated access decision.',
    evidence: 'Integration receipts and cleanup. Two-item validation is selection telemetry, not a quality result.',
    questions: ['Why keep the judge fixed?', 'Why is validation selection not independent quality evidence?', 'Why does a plugin installation not prove service access?'],
    next: ['Reading the evidence', '../concepts/04-reading-the-evidence.md'],
  },
  'labs/rle-preview.md': {
    description: 'Optional: practise on an RL environment, a simulated intake desk with tools, hidden answers and a frozen grader, offline first, with a measured Programmed Training pilot.',
    time: 'About 30 minutes offline; about 2.6 hours on the paid path',
    cost: 'USD 0 offline. The paid path needs Programmed Training access, with a planning allowance of about USD 220 (UNVERIFIED); see [Time and cost](#time-and-cost).',
    prereqs: 'Workshop Python environment from [Setup](../get-started/setup.md); Programmed Training access only for the paid path.',
    build: 'Desk tests, a reproduced grader validation and your own attempt to game the grader, then the notebook replay of the recorded pilot.',
    evidence: 'A local grader validation report. The recorded pilot is one run on synthetic development cases, not a tuned recipe.',
    questions: [
      'Why must a grader be validated before it is used for RL training?',
      'Why does a honeypot tool call score 0 rather than lose a few points?',
      'What does one 20-step pilot on synthetic cases not tell you?',
    ],
    next: ['Lab 6: Optional previews', 'lab06.md'],
  },
};

// Concept chapters end with 'Check your understanding' (their own self-check) and 'Next'.
const CHAPTER_NEXT = {
  'concepts/m1-hill-climbing-machine.md': ['M2: The customization stack', 'm2-customization-stack.md'],
  'concepts/m2-customization-stack.md': ['When to fine-tune', '01-when-to-fine-tune.md'],
  'concepts/01-when-to-fine-tune.md': ['Training types and where they run', '02-training-types-and-where-they-run.md'],
  'concepts/02-training-types-and-where-they-run.md': ['Governance and risk', '03-governance-and-risk.md'],
  'concepts/03-governance-and-risk.md': ['Reading the evidence', '04-reading-the-evidence.md'],
  'concepts/04-reading-the-evidence.md': ['Real-world complexity', 'real-world-complexity.md'],
  'concepts/real-world-complexity.md': ['Glossary', 'glossary.md'],
  'concepts/glossary.md': ['Use case UC1: document-to-data extraction', '../use-cases/uc1-extraction.md'],
};
const CHAPTER_QUESTIONS = {
  'concepts/m1-hill-climbing-machine.md': [
    'Why is the package, not the model, the unit you compare?',
    'Which split decides whether a candidate is promoted, and which split is opened only once?',
    'A candidate gains 4 points but suppresses one escalation flag. Which gate rejects it?',
  ],
  'concepts/m2-customization-stack.md': [
    'Why can Agent Optimizer not improve an agent whose model is a Managed Compute deployment?',
    'Name two limits on LoRA adapters served on one Managed Compute target.',
    'Which costs more per GPU-hour, Global or Data Zone Managed Compute, and roughly by how much?',
  ],
  'concepts/real-world-complexity.md': [
    'Name two ways real business documents are harder than single-template synthetic ones.',
    'Why must the untuned base score below 90% for a lab to demonstrate anything?',
  ],
  'concepts/glossary.md': [
    'What is the difference between a paired interval and two separate intervals?',
    'What does UNKNOWN mean in an extraction record?',
  ],
};

// Sidebar label, track and order for each lab: Lab 0 to Lab 5 first, then the optional previews.
const LAB_EXTRA = {
  'labs/lab00.md': ['Lab 0: Evaluate first', 'Both tracks (shared starting lab)'],
  'labs/lab01.md': ['Lab 1: Extraction', 'Track A (payments and disputes) or Track B (insurance and onboarding); pick one'],
  'labs/lab02.md': ['Lab 2: Taxonomy coding', 'Track A or Track B, the same track as Lab 1'],
  'labs/lab03a.md': ['Lab 3A: Dispute intake', 'Track A'],
  'labs/lab03b.md': ['Lab 3B: Settlement exceptions', 'Track A'],
  'labs/lab03c.md': ['Lab 3C: Complaints and notices', 'Track B'],
  'labs/lab03d.md': ['Lab 3D: Claims and submissions', 'Track B'],
  'mai/lab04-mai-code-repair.md': ['Lab 4: MAI code repair', 'Both tracks (shared)'],
  'mai/lab04-cost-model.md': ['Lab 4: RFT cost model', 'Both tracks (shared)'],
  'managed-compute/lab05-serving-choices.md': ['Lab 5: Serving choices', 'Both tracks (shared)'],
  'labs/lab02-preview.md': ['Preview: RFT exact-code reward', 'Both tracks, optional'],
  'labs/day03-preview.md': ['Preview: Programmed Training', 'Both tracks, optional (Day 3)'],
  'labs/lab06.md': ['Lab 6: Optional previews', 'Both tracks, optional'],
  'labs/rle-preview.md': ['Preview: RL environment', 'Both tracks, optional'],
};
// A lab page that moved into the Managed Compute or MAI section sorts after that section's own pages.
for (const [rel, [label, track]] of Object.entries(LAB_EXTRA)) Object.assign(LAB_META[rel], { label, track, position: Object.keys(LAB_EXTRA).indexOf(rel) + 1 + (rel.startsWith('labs/') ? 0 : 100) });

// Every other guide page: a short sidebar label, a card description, and the bold block under its H1.
// Concepts: Reading time (computed from the page), Who it's for, You'll be able to.
// Get started, facilitator and reference pages: Who it's for, When to use it.
const FACILITATOR = 'Facilitators and lab helpers.';
const PAGE_META = {
  'facilitator/lab06-notes.md': { label: 'Lab 6 notes', position: 8, description: 'Bounded LLM-judge integration, independent cleanup and public-source preview talk tracks.', who: FACILITATOR, when: 'Before and during the optional Lab 6 demonstration.' },
  'get-started/agenda.md': { label: 'Agenda', position: 1, description: 'Four ways to run the workshop: two full days, an optional Day 3, a one-day cut and a two-hour executive briefing.', who: 'Organisers, facilitators and participants planning their time.', when: 'When you choose a format and book the room, and on the day to keep time.' },
  'get-started/setup.md': { label: 'Setup and readiness', position: 2, description: 'Module 0: check your Microsoft Foundry project, roles and region, build the Python environment and run the offline readiness checks.', who: 'Every participant, and the facilitator who prepares the shared project.', when: '60 to 90 minutes before the event, and again if a readiness check fails.' },
  'get-started/cost-and-cleanup.md': { label: 'Cost and clean-up', position: 3, who: 'Facilitators and budget owners.', when: 'Before the event to set a budget, and after it to delete what you created.' },
  'get-started/environments.md': { label: 'Environments', position: 4, who: 'Facilitators and platform teams preparing the Microsoft Foundry project.', when: 'Before the event, to see how your subscription may differ from the build environment.' },
  'concepts/m1-hill-climbing-machine.md': { label: 'M1: The hill-climbing machine', description: 'Improve one use case a measured step at a time: the package as the unit of comparison, rungs R0 to R3, five data splits, gates G1 to G7 and the ledger.', who: 'Everyone: business, risk and engineering readers.', able: 'explain how a climb decides to keep or reject a change, and when it should stop.' },
  'concepts/m2-customization-stack.md': { label: 'M2: The customization stack', description: 'Prompt, retrieval, Managed Training and custom loops; serverless, Managed Compute and your own cluster; LoRA adapters, the MAI family and a break-even worksheet.', who: 'Architects and engineers; business readers can skim the tables.', able: 'place a change on the right layer and size where the tuned model should run.' },
  'concepts/01-when-to-fine-tune.md': { label: '1. When to fine-tune', description: 'Climb the ladder from prompting to fine-tuning only when a measured gap remains, with value measures and worked financial-services examples.', who: 'Everyone, including business and risk readers. No fine-tuning experience needed.', able: 'decide whether a workflow step needs fine-tuning at all, and name the measured gap that justifies it.' },
  'concepts/02-training-types-and-where-they-run.md': { label: '2. Training types', description: 'SFT, DPO and RFT; Global, Data Zone and Developer training tiers; deployment options; and which model lanes support what.', who: 'Engineers and architects; business readers can skim the decision tree.', able: 'pick a training technique, tier and deployment option for a model, and check it against the current catalog.' },
  'concepts/03-governance-and-risk.md': { label: '3. Governance and risk', description: 'Model-risk evidence mapped to SR 11-7, data residency, licences, safety evaluation, lifecycle and regulatory hooks for fine-tuned models.', who: 'Risk, compliance and model-validation readers, and the engineers who give them evidence.', able: 'list the evidence a model-risk reviewer needs for a fine-tuned model and plan for model retirement.' },
  'concepts/04-reading-the-evidence.md': { label: '4. Reading the evidence', description: 'How to read a before/after scorecard: the one comparison that matters, paired 95% confidence intervals, and why synthetic scores overstate.', who: 'Everyone who reads a results page.', able: 'read a scorecard top to bottom and say "improvement" or "no significant difference" correctly.' },
  'concepts/real-world-complexity.md': { label: 'Real-world complexity', description: 'Why each example use case is a genuine financial services task, and how the workshop data compares with real documents, messages and code.', who: 'Business sponsors and architects judging whether the labs reflect real work.', able: 'explain where the workshop data matches real financial-services work and where it is simpler.' },
  'concepts/glossary.md': { label: 'Glossary', who: 'Anyone new to fine-tuning or to the statistics used here.', able: 'look up any term used in the labs and results pages in plain English.' },
  'facilitator/runbook.md': { label: 'Runbook', position: 1, description: 'Everything a facilitator needs to deliver the workshop: rules for the room, preparation, the run of show for each day and clean-up.', who: FACILITATOR, when: 'From a week before the event until clean-up is confirmed.' },
  'facilitator/troubleshooting.md': { label: 'Troubleshooting', position: 2, description: 'Errors seen in the build and in the room, grouped by sign-in, quota, deployment, training, evaluation and local machine, with fixes.', who: 'Facilitators and participants.', when: 'When something fails in the room.' },
  'facilitator/lab00-notes.md': { label: 'Lab 0 notes', position: 3, description: 'Preparing and running Lab 0: the Managed Compute baseline, a no-cloud fallback, and how to teach an honest "no significant difference".', who: FACILITATOR, when: 'Before and during Lab 0.' },
  'facilitator/lab01-lab02.md': { label: 'Lab 1 and 2 notes', position: 4, description: 'Preparing both tracks for Labs 1 and 2, the build commands, the teaching sequence and known data limitations to say aloud.', who: FACILITATOR, when: 'Before and during Labs 1 and 2.' },
  'facilitator/lab03ab-notes.md': { label: 'Lab 3A and 3B notes', position: 5, description: 'Run of show, talk track and failure handling for the Track A workflow labs: disputes and settlement exceptions.', who: FACILITATOR, when: 'Before and during Labs 3A and 3B.' },
  'facilitator/lab03cd-notes.md': { label: 'Lab 3C and 3D notes', position: 6, description: 'Run of show, talk track and failure handling for the Track B workflow labs: complaints and notices, claims and submissions.', who: FACILITATOR, when: 'Before and during Labs 3C and 3D.' },
  'facilitator/lab04-notes.md': { label: 'Lab 4 notes', position: 7, description: 'Preparing and teaching Lab 4, MAI code repair with reinforcement fine-tuning, and explaining what its evidence cannot claim.', who: FACILITATOR, when: 'Before and during Lab 4.' },
  'facilitator/capstone-decision-record.md': { label: 'Capstone decision record', position: 8, description: 'The template each team fills in for one workflow: baseline ladder, tuned results, cost per accepted record, risks and a 12-week MVP plan.', who: 'Participant teams, with a facilitator.', when: 'In the closing capstone session.' },
  'facilitator/capstone-worked-example.md': { label: 'Capstone worked example', position: 9, description: 'The capstone decision record filled in from the workshop\'s own Track A dispute-intake evidence.', who: 'Facilitators, and teams who want a model answer.', when: 'Before the capstone, to show what a complete record looks like.' },
  'reference/platform-status.md': { label: 'Platform status', position: 6, description: 'A dated table of what the workshop checked live in Microsoft Foundry: Managed Compute, adapters, fine-tuning jobs, Agent Optimizer, MAI models and previews.', who: 'Facilitators and architects preparing a delivery.', when: 'Before a delivery, to see what was verified and when, then recheck it in your own project.' },
  'reference/sources.md': { label: 'Sources', position: 1, description: 'Every external source cited in the concept modules and diagrams, grouped by type: Microsoft Learn, announcements, regulation, statistics and licences.', who: 'Anyone checking a claim.', when: 'When you need the primary source behind a statement on these pages.' },
  'reference/prices-and-limits.md': { label: 'Prices and limits', position: 2, who: 'Budget owners and facilitators.', when: 'Before you estimate a run, to find the dated rate or limit and its source.' },
  'reference/harness-api.md': { label: 'Harness API', position: 3, description: 'The request shapes the workshop harness sends to Microsoft Foundry for files, fine-tuning jobs, deployments, monitoring and clean-up.', who: 'Engineers extending or debugging the harness.', when: 'When a lab call fails, or when you adapt the harness to your own project.' },
  'reference/harness-cli.md': { label: 'Harness CLI', position: 4, description: 'The fsi_ft command line: readiness checks, data contracts, metrics, evidence packs, recovery and clean-up.', who: 'Engineers running the labs from a terminal.', when: 'When you run a lab step outside its notebook.' },
  'reference/faq.md': { label: 'FAQ', position: 5, description: 'Short answers on customer data, whether the workshop builds a live system, when an improvement is claimed, and cross-serving comparisons.', who: 'Anyone with a quick question.', when: 'Before you ask a facilitator.' },
};
const readingTime = (body) => `${Math.max(1, Math.round(plain(body).split(/\s+/).length / 200))} minutes`;
function pageBlock(m, body, level) {
  if (!m || (!m.who && !m.able)) return '';
  // A concept guide that lists its own outcomes ("**You will be able to:**") keeps that list instead.
  const ownOutcomes = /^\*\*You will be able to:\*\*/m.test(body);
  const lines = m.able
    ? [`**Reading time:** ${readingTime(body)}  `, `**Who it's for:** ${m.who}  `, ...(level ? [`**Level:** ${level}  `] : []), ...(ownOutcomes ? [] : [`**You'll be able to:** ${m.able}`])]
    : [`**Who it's for:** ${m.who}  `, `**When to use it:** ${m.when}`];
  return `${lines.join('\n').replace(/ {2}$/, '')}\n\n`;
}

// Authored pages (site/content): set label, order and description in their front matter, and add the
// block under the H1, joined to an existing bold block (Time, Prerequisites) when the page has one.
function addPageFields(text, rel) {
  const m = PAGE_META[rel] || (USE_CASE_LABELS[rel] && { label: USE_CASE_LABELS[rel] });
  if (!m) return text;
  const { fm, body } = stripFrontMatter(text);
  const fields = { sidebar_label: m.label, sidebar_position: m.position, description: m.description };
  let head = fm;
  for (const [k, v] of Object.entries(fields)) {
    if (v === undefined) continue;
    const line = `${k}: ${typeof v === 'number' ? v : JSON.stringify(String(v))}`;
    head = new RegExp(`^${k}:.*$`, 'm').test(head) ? head.replace(new RegExp(`^${k}:.*$`, 'm'), line) : `${head}\n${line}`;
  }
  let out = body;
  const block = pageBlock(m, body).trimEnd();
  if (block) {
    const h1 = out.match(/^# .*\n+/m);
    const at = h1.index + h1[0].length;
    out = /^\*\*/.test(out.slice(at)) ? `${out.slice(0, at)}${block}  \n${out.slice(at)}` : `${out.slice(0, at)}${block}\n\n${out.slice(at)}`;
  }
  return `---\n${head.replace(/^\n+/, '')}\n---\n\n${out.replace(/^\n+/, '')}`;
}

function metaBlock(m) {
  return [
    `**Track:** ${m.track}  `,
    `**Time:** ${m.time}  `,
    `**Estimated cost:** ${m.cost}  `,
    `**Prerequisites:** ${m.prereqs}  `,
    `**What you build:** ${m.build}  `,
    `**Evidence you produce:** ${m.evidence}`,
    '',
  ].join('\n');
}

function endBlock(questions, next) {
  const q = questions && questions.length ? `## Check your understanding\n\n${questions.map((x, n) => `${n + 1}. ${x}`).join('\n')}\n\n` : '';
  // A track-aware Next is a list of [track, label, link].
  const link = Array.isArray(next[0]) ? next.map(([t, l, h]) => `${t}: [${l}](${h})`).join('. ') + '.' : `[${next[0]}](${next[1]})`;
  return `${q}## Next\n\n${link}\n\n`;
}

// Insert before the final Sources section (or append).
function insertBeforeSources(body, block) {
  const m = [...body.matchAll(/^## Sources\s*$/gm)].pop();
  if (!m) return `${body.trimEnd()}\n\n${block}`;
  return `${body.slice(0, m.index)}${block}${body.slice(m.index)}`;
}

// Generated page furniture (metadata block, Check your understanding, Next) is written with links relative
// to the output page, or as repo:<path> for a file in the repository. It is never resolved against the
// source guide. Every relative furniture link is checked against the built docs tree at the end.
const furnitureLinks = [];
function furniture(block, outRel) {
  return block.replace(/\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)\)/g, (all, text, target) => {
    if (/^(https?:|mailto:|#)/i.test(target)) return all;
    if (target.startsWith('repo:')) {
      const next = rewriteTarget(target, 'site/content/furniture.md', outRel);
      if (next === null) { furnitureErrors.push(`${outRel}: furniture link ${target} targets a file that does not exist`); return all; }
      return `[${text}](${next})`;
    }
    furnitureLinks.push({ outRel, target });
    return all;
  });
}
const furnitureErrors = [];

// Customer pages carry no build-team governance figures; teams set their own budget and approval rule.
const CUSTOMER_REWRITES = [
  [/This repository's\s+soft cap is USD 1,500; obtain the required approval before exceeding it or before\s+any single operation above USD 300 \(raised on 11 December 2026, \[plan, section 9\]\([^)]*\)\)\./,
    'Set your own budget and approval threshold before you start, and get approval before you exceed either.'],
  [/keep the project's USD 1,500 total soft cap and USD 300\s+single-operation approval rule visible \(raised on 11 December 2026\) \(\[spend rules\]\([^)]*\)\)\./,
    'keep your own budget and approval threshold visible.'],
  [/current approved gates are USD 300 per operation and USD 1,500 cumulative \(\[workshop plan\]\([^)]*\)\)/,
    'check it against your own budget and approval threshold'],
];

function publishMarkdown(srcRel, outRel, position) {
  if (!exists(srcRel)) { warnings.push(`missing source ${srcRel}`); return; }
  const raw = fs.readFileSync(path.join(ROOT, srcRel), 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
  const { fm, body } = stripFrontMatter(raw);
  const meta = LAB_META[outRel];
  let source = body;
  for (const [re, to] of CUSTOMER_REWRITES) source = source.replace(re, to);
  // The bold Time field already states the duration, so the Overview does not repeat it.
  // Covers 'Allow 30 minutes.' and longer forms such as 'Allow 60 minutes (half of ...; ...).'.
  if (meta) source = source.replace(/^(# .*\n+)Allow \d+ minutes\b(?:\s*\([^)]*\))?[^.\n]*\.\s*/m, '$1');
  if (outRel.startsWith('concepts/')) source = source.replace(/^(## (?:\d+\. )?)Self-check\s*$/m, '$1Check your understanding');
  // A concept guide's opening "Level 100. Session M1 ..." line moves into the bold block as its Level field.
  let level;
  if (PAGE_META[outRel]?.able) source = source.replace(/^(# .*\n+)Level (\d[^\n]*)\n+/m, (all, h, rest) => { level = rest.trim(); return h; });
  let text = rewriteLinks(source, srcRel, outRel);
  if (meta) text = insertBeforeSources(text, furniture(endBlock(meta.questions, meta.next), outRel));
  else if (CHAPTER_NEXT[outRel]) text = insertBeforeSources(text, furniture(endBlock(/Check your understanding/.test(source) ? null : CHAPTER_QUESTIONS[outRel], CHAPTER_NEXT[outRel]), outRel));
  // Labs: metadata block, notebook box, then Overview (the guide's opening text).
  const page = PAGE_META[outRel];
  text = insertAfterH1(text, (meta ? furniture(metaBlock(meta), outRel) + '\n' : '') + pageBlock(page, body, level) + notebookBox(outRel) + (meta && !/^## Overview\s*$/m.test(source) ? '## Overview\n\n' : ''));
  const h1 = body.match(/^# (.+)$/m);
  const fields = { ...(h1 ? { title: h1[1].replace(/[*`]/g, '').trim() } : {}), sidebar_label: meta?.label || page?.label, sidebar_position: meta?.position || page?.position || position, description: meta?.description || page?.description || describe(body), custom_edit_url: githubUrl(srcRel) };
  const head = fm ? `---\n${fm}\n${Object.entries(fields).filter(([k]) => !new RegExp(`^${k}:`, 'm').test(fm)).map(([k, v]) => `${k}: ${typeof v === 'number' ? v : JSON.stringify(String(v))}`).join('\n')}\n---\n\n` : frontMatter(fields);
  write(outRel, head + text);
}

function fence(text, lang = '') {
  const longest = Math.max(2, ...((text.match(/`+/g) || []).map((s) => s.length)));
  const ticks = '`'.repeat(longest + 1);
  return `${ticks}${lang}\n${text.replace(/\n$/, '')}\n${ticks}`;
}

const asText = (v) => (Array.isArray(v) ? v.join('') : v || '');

function renderNotebook(nbRel, position) {
  const outRel = pageMap[nbRel];
  const nb = JSON.parse(fs.readFileSync(path.join(ROOT, nbRel), 'utf8'));
  const lang = nb.metadata?.kernelspec?.language || nb.metadata?.language_info?.name || 'python';
  const parts = [];
  let imageCount = 0;
  for (const cell of nb.cells || []) {
    const src = asText(cell.source);
    if (cell.cell_type === 'markdown') {
      parts.push(rewriteLinks(src, nbRel, outRel));
    } else if (cell.cell_type === 'code') {
      if (src.trim()) parts.push(fence(src, lang));
      for (const output of cell.outputs || []) {
        if (output.output_type === 'stream') {
          parts.push(`Output:\n\n${fence(asText(output.text), 'text')}`);
        } else if (output.output_type === 'error') {
          parts.push(`Error output:\n\n${fence(`${output.ename}: ${output.evalue}`, 'text')}`);
        } else if (output.data) {
          const png = output.data['image/png'];
          if (png) {
            imageCount += 1;
            const assetOut = `assets/notebooks/${nbRel.replace(/\.ipynb$/, '')}/output-${imageCount}.png`;
            const dest = path.join(OUT, assetOut);
            fs.mkdirSync(path.dirname(dest), { recursive: true });
            fs.writeFileSync(dest, Buffer.from(asText(png).replace(/\s/g, ''), 'base64'));
            parts.push(`![Saved output figure ${imageCount} from this notebook](${relFrom(outRel, assetOut)})`);
          } else if (output.data['text/markdown']) {
            parts.push(rewriteLinks(asText(output.data['text/markdown']), nbRel, outRel));
          } else if (output.data['text/plain']) {
            parts.push(`Output:\n\n${fence(asText(output.data['text/plain']), 'text')}`);
          }
        }
      }
    }
  }
  const body0 = parts.join('\n\n');
  const [label, description, fixedTitle] = NOTEBOOK_PAGES[nbRel] || [];
  if (!label || !fixedTitle) furnitureErrors.push(`${nbRel}: no complete NOTEBOOK_PAGES entry (sidebar label, description and title)`);
  const h1 = body0.match(/^# (.+)$/m);
  const title = fixedTitle || (h1 ? plain(h1[1]) : path.posix.basename(nbRel));
  const body = h1 ? body0.replace(/^# .+$/m, `# ${title}`) : body0;
  const header = `:::note[Read-only rendering]\n\nThis page shows the notebook \`${nbRel}\` with its saved outputs. Build-environment names are replaced with neutral wording; nothing else is changed. To run it, [open the source notebook](${githubUrl(nbRel)}) in your clone of the repository.\n\n:::\n\n`;
  const text = h1 ? insertAfterH1(body, header) : `# ${title}\n\n${header}${body}`;
  write(outRel, frontMatter({ title, sidebar_label: label || path.posix.basename(nbRel), sidebar_position: position, description: description || describe(body), custom_edit_url: githubUrl(nbRel) }) + text + '\n');
}

// Every decimal figure in a verdict must match a number in the scorecard or its check files, at the
// precision shown (as a fraction or in points), so a headline cannot drift from the scorecard below it.
function checkVerdictFigures(r, rm, raw) {
  const texts = [raw, ...(rm.check || []).map((p) => fs.readFileSync(path.join(ROOT, p), 'utf8'))];
  const source = texts.join('\n').match(/[-+]?\d+\.\d+(?:e-?\d+)?/gi)?.map(Number) || [];
  for (const tok of rm.verdict.match(/[-+]?\d+\.\d+/g) || []) {
    const d = tok.split('.')[1].length;
    const n = Number(tok);
    const tol = 0.5 * 10 ** -d + 1e-9;
    if (!source.some((v) => Math.abs(v - n) <= tol || Math.abs(v * 100 - n) <= tol)) furnitureErrors.push(`${r.out}: verdict figure ${tok} is not in ${r.src}`);
  }
}

function publishResult(r, position) {
  if (!exists(r.src)) {
    write(r.out, frontMatter({ title: r.title, sidebar_label: RESULT_META[r.out]?.label, sidebar_position: position, description: 'Results are pending for this lab.' }) +
      `# ${r.title}\n\n:::caution[Pending]\n\nThe scorecard for this lab has not landed yet. This page fills in when it does.\n\n:::\n`);
    return;
  }
  const raw = fs.readFileSync(path.join(ROOT, r.src), 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
  const body = rewriteLinks(raw, r.src, r.out).replace(/^# .*\n/, '').replace(/^(#{2,5}) /gm, '#$1 ');
  const lab = relFrom(r.out, r.lab);
  const generated = raw.match(/Generated (\S+)\./);
  const rm = RESULT_META[r.out];
  if (!rm) { furnitureErrors.push(`${r.out}: no RESULT_META entry (Pack, Test set, Primary metric, Verdict)`); return; }
  checkVerdictFigures(r, rm, raw);
  const intro = [
    `# ${r.title}`,
    '',
    `**Pack:** [${rm.pack}](${githubUrl(path.posix.dirname(r.src))})  `,
    `**Test set:** ${rm.test}  `,
    `**Primary metric:** ${rm.metric}  `,
    `**Verdict:** ${rm.verdict}  `,
    ...(rm.comparison ? [`**Comparison:** ${rm.comparison}  `] : []),
    `**Lab guide:** [${LAB_META[r.lab]?.label || r.lab.replace('labs/', '').replace('.md', '')}](${lab})  `,
    `**Scorecard source:** [${r.src}](${githubUrl(r.src)})  `,
    `**Scorecard generated:** ${generated ? generated[1] : 'see the source file'}  `,
    `**Round:** ${(r.round || (r.round2 ? 'round 1 (the published evidence pack). Round 2 has landed for this track: see [Round 2 results](round2-scoped.md). ' + R3_ROUND : ['labs/lab01.md', 'labs/lab02.md'].includes(r.lab) ? 'round 1 (the published evidence pack). ' + R3_ROUND : 'round 1 (the published evidence pack). The round-2 and round-3 hill-climbs covered only the Lab 1 and Lab 2 packs.')).replace('R3_LINK', `[the final round-3 results](${githubUrl('evidence/round3/RESULTS-R3.md')})`)}`,
    '',
    '## Overview',
    '',
    r.overview || PAIRED_OVERVIEW,
    ...(r.runs ? ['', `**Run details:** ${r.runs.filter(exists).map((s) => `[${s.split('/').slice(-2, -1)[0]} run](${githubUrl(s)})`).join(', ')}.`] : []),
    '',
    '## Scorecard',
    '',
  ].join('\n');
  write(r.out, frontMatter({ title: r.title, sidebar_label: rm.label, sidebar_position: position, description: r.description || plain(rm.verdict), custom_edit_url: githubUrl(r.src) }) + intro + body);
}

function category(dir, label, position, description, extra = {}) {
  const dest = path.join(OUT, dir, '_category_.json');
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest, JSON.stringify({ label, position, description, link: { type: 'generated-index', description, ...extra } }, null, 2));
}

// Build.
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

category('get-started', 'Get started', 2, 'Agenda, prerequisites and setup, cost and clean-up, and the environments the workshop uses.');
category('concepts', 'Concepts', 3, 'When to fine-tune, training types and where they run, governance and risk, reading the evidence, real-world complexity and the glossary.');
category('use-cases', 'Use cases', 4, 'Six worked example use cases from financial services, each with the business problem, the measured result and the labs that build it.');
category('labs', 'Labs', 5, 'Hands-on labs. Each lab explains the topic first, then gives numbered steps linked to the notebook or code they run.');
category('managed-compute', 'Managed Compute', 5.4, 'Open-weight models on your own GPUs in Microsoft Foundry: deploy, call, monitor and delete, then serve several LoRA adapters on one deployment.');
category('mai', 'MAI models', 5.5, 'The Microsoft AI (MAI) model family in Microsoft Foundry: what each model does, what you can tune, and how to call it.');
category('notebooks', 'Notebooks (read-only)', 6, 'Read-only renderings of every lab notebook with its saved outputs. Run the source notebooks from your clone.');
category('results', 'Results', 7, 'One scorecard per lab, plus the scoped round-2 scorecard for Track A extraction and Track B coding. Labs 0 to 3D compare the untuned base with the fine-tuned model on the same frozen test set, with paired 95% confidence intervals. Lab 4 has no deployed base, so it reports tuned results only.');
category('facilitator', 'Facilitator guide', 8, 'Runbook, timing, per-lab notes, troubleshooting and the capstone.');
category('reference', 'Reference', 9, 'Sources, prices and limits, the harness API and the FAQ.');

// Authored site pages (home, get-started extras, use cases, reference extras) live in site/content.
for (const file of walk(AUTHORED, (f) => f.endsWith('.md'))) {
  const rel = posix(path.relative(AUTHORED, file));
  const raw = fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n');
  write(rel, addPageFields(rewriteLinks(raw, `site/content/${rel}`, rel), rel));
}

let i = 0;
for (const [src, out] of Object.entries(PUBLISHED)) publishMarkdown(src, out, (i += 1) + 10);
RESULTS.forEach((r, n) => publishResult(r, n + 2));

const nbDirs = new Set();
notebooks.forEach((nb, n) => {
  const dir = path.posix.dirname(pageMap[nb]);
  if (!nbDirs.has(dir)) {
    nbDirs.add(dir);
    const name = dir.split('/').pop();
    const key = name.split('_')[0];
    category(dir, NOTEBOOK_LABELS[key] ? `${NOTEBOOK_LABELS[key]} notebooks` : `${name[0].toUpperCase()}${name.slice(1).replace(/_/g, ' ')} notebooks`, nbDirs.size, NOTEBOOK_DIR_DESCRIPTIONS[key] || notebooks.filter((x) => path.posix.dirname(pageMap[x]) === dir).map((x) => NOTEBOOK_PAGES[x]?.[1] || '').join(' ') || `Notebooks in ${dir.replace('notebooks/', 'labs/')}.`);
  }
  renderNotebook(nb, n + 1);
});

// Fail the build when a lab, use-case or concept chapter page lacks its required parts.
const REQUIRED = [
  { dir: 'labs', parts: [/^\*\*Track:\*\*/m, /^\*\*Time:\*\*/m, /^\*\*Estimated cost:\*\*/m, /^\*\*Prerequisites:\*\*/m, /^\*\*What you build:\*\*/m, /^\*\*Evidence you produce:\*\*/m, /^## Overview\s*$/m, /^## (?:\d+\. )?Check your understanding\s*$/m, /^## Next\s*$/m, /^description: .{20,}/m] },
  { dir: 'use-cases', parts: [/^\*\*Track:\*\*/m, /^\*\*Business problem:\*\*/m, /^\*\*Measured result:\*\*/m, /^\*\*Effort:\*\*/m, /^\*\*Data you need:\*\*/m, /^\*\*Model and training lane:\*\*/m, /^## Overview\s*$/m, /^## Learn\s*$/m, /^## Do\s*$/m, /^## Check your understanding\s*$/m, /^## Next\s*$/m] },
  { dir: 'concepts', parts: [/^\*\*Reading time:\*\*/m, /^\*\*Who it's for:\*\*/m, /^\*\*(?:You'll|You will) be able to:\*\*/m, /^## (?:\d+\. )?Check your understanding\s*$/m, /^## Next\s*$/m] },
];
// Every page: a short sidebar label and a card description; each page type: its bold block under the H1.
const BLOCKS = [
  { dir: 'results', parts: [/^\*\*Pack:\*\*/m, /^\*\*Test set:\*\*/m, /^\*\*Primary metric:\*\*/m, /^\*\*Verdict:\*\*/m] },
  { dir: 'get-started', parts: [/^\*\*Who it's for:\*\*/m, /^\*\*When to use it:\*\*/m] },
  { dir: 'facilitator', parts: [/^\*\*Who it's for:\*\*/m, /^\*\*When to use it:\*\*/m] },
  { dir: 'reference', parts: [/^\*\*Who it's for:\*\*/m, /^\*\*When to use it:\*\*/m] },
];
const structureErrors = [...furnitureErrors];
for (const { outRel, target } of furnitureLinks) {
  const rel = path.posix.normalize(path.posix.join(path.posix.dirname(outRel), target.split('#')[0]));
  if (!fs.existsSync(path.join(OUT, rel))) structureErrors.push(`${outRel}: furniture link ${target} does not resolve to a built page`);
}
// Each lab's Evidence field links to every results page of that lab.
for (const r of RESULTS) {
  const meta = LAB_META[r.lab];
  const link = relFrom(r.lab, r.out);
  if (meta && !meta.evidence.includes(`](${link})`)) structureErrors.push(`${r.lab}: Evidence you produce does not link ${link}`);
}
for (const { dir, parts } of REQUIRED) {
  for (const f of walk(path.join(OUT, dir), (x) => x.endsWith('.md'))) {
    const text = fs.readFileSync(f, 'utf8');
    const rel = posix(path.relative(OUT, f));
    for (const re of parts) if (!re.test(text)) structureErrors.push(`${rel}: missing ${re.source}`);
    if (!/^## Next\s*\n\s*\n(?:Track [AB]: )?\[[^\]]+\]\([^)\s]+\)/m.test(text)) structureErrors.push(`${rel}: '## Next' has no link`);
    // Learn before Do: a lab explains the topic with a diagram before its first numbered step,
    // and every hands-on step keeps the four-part template.
    if (dir === 'labs') {
      const firstStep = text.search(/^(?:#{2,4} (?:Step )?1[.:)]|1\. \*\*)/m);
      const before = firstStep < 0 ? text : text.slice(0, firstStep);
      if (!/```mermaid|!\[[^\]]*\]\(/.test(before)) structureErrors.push(`${rel}: no diagram before the first numbered step`);
      for (const label of ['Do this', 'You should see', 'What just happened', 'If it goes wrong']) {
        if (!text.includes(`**${label}`)) structureErrors.push(`${rel}: no '${label}' part`);
      }
    }
    if (['concepts/01-when-to-fine-tune.md', 'concepts/02-training-types-and-where-they-run.md'].includes(rel) && !text.includes('**Do this')) {
      structureErrors.push(`${rel}: no hands-on exercise with the four-part template`);
    }
  }
}
for (const { dir, parts } of BLOCKS) {
  for (const f of walk(path.join(OUT, dir), (x) => x.endsWith('.md'))) {
    const text = fs.readFileSync(f, 'utf8');
    for (const re of parts) if (!re.test(text)) structureErrors.push(`${posix(path.relative(OUT, f))}: missing ${re.source}`);
  }
}
for (const f of walk(OUT, (x) => x.endsWith('.md'))) {
  const { fm } = stripFrontMatter(fs.readFileSync(f, 'utf8'));
  const rel = posix(path.relative(OUT, f));
  const label = fm.match(/^sidebar_label: "?(.*?)"?$/m);
  if (!label) structureErrors.push(`${rel}: no sidebar_label`);
  else if (label[1].length > 32) structureErrors.push(`${rel}: sidebar_label longer than 32 characters`);
  if (!/^description: .{20,}/m.test(fm)) structureErrors.push(`${rel}: no description of 20 characters or more`);
}
if (structureErrors.length) {
  for (const e of structureErrors) console.error(`prepare-docs: ${e}`);
  console.error(`prepare-docs: ${structureErrors.length} required page parts missing.`);
  process.exit(1);
}

// Workshop hub (src/pages/index.js). The board's cards come from the generated pages' front matter:
// hub fields (scripts/hub-meta.mjs) are written into each page's front matter here, and the board is
// read back from it, so a card always shows the page's own title, description and time. A page in a
// board tab with no hub metadata fails the build. The agenda strip is checked against docs/AGENDA.md
// and the results strip is read from the round-2 scorecard, so the front page never drifts.
const hubErrors = [];
const fmValue = (fm, key) => {
  const m = fm.match(new RegExp(`^${key}: (.*)$`, 'm'));
  if (!m) return undefined;
  try { return JSON.parse(m[1].trim()); } catch { return m[1].trim().replace(/^['"]|['"]$/g, ''); }
};
const docUrl = (rel, fm) => fmValue(fm, 'slug') || `/${rel.replace(/\.md$/, '')}`;
const readDoc = (rel) => stripFrontMatter(fs.readFileSync(path.join(OUT, rel), 'utf8'));
const boardTabOf = {};
// A page a tab lists by name (for example the capstone in Fine-tuning) stays there even when another tab walks its folder.
const namedPage = new Set(HUB_TABS.flatMap((t) => t.pages || []));
for (const tab of HUB_TABS) {
  for (const rel of tab.pages || []) boardTabOf[rel] = tab;
  for (const d of tab.dirs) for (const f of walk(path.join(OUT, d), (x) => x.endsWith('.md'))) {
    const rel = posix(path.relative(OUT, f));
    if (!namedPage.has(rel)) boardTabOf[rel] = tab;
  }
}
for (const rel of Object.keys(HUB_PAGES)) if (!boardTabOf[rel]) hubErrors.push(`hub board: ${rel} has metadata but no page in a board tab`);
// A tab's section link must be the generated-index route of its folder: link.slug when set, otherwise the
// label slug made by Docusaurus's own slugger. The built-link check cannot see it because inactive tabs are
// not in the rendered HTML, so any value that differs fails, whatever its prefix.
for (const tab of HUB_TABS) {
  const cat = tab.dirs.length === 1 && path.join(OUT, tab.dirs[0], '_category_.json');
  if (!cat || !fs.existsSync(cat)) continue;
  const c = JSON.parse(fs.readFileSync(cat, 'utf8'));
  if (c.link?.type !== 'generated-index') continue;
  const want = c.link.slug ? `/${c.link.slug.replace(/^\//, '')}` : `/category/${createSlugger().slug(String(c.label))}`;
  if (tab.category !== want) hubErrors.push(`hub board: tab ${tab.id} category ${tab.category ?? '(none)'} is not its section route ${want}`);
}
const usd = (s) => s.match(/USD \d+(?:[.,]\d+)*/g) || [];
for (const [rel, tab] of Object.entries(boardTabOf)) {
  if (!fs.existsSync(path.join(OUT, rel))) { hubErrors.push(`hub board: ${rel} is not a built page`); continue; }
  const m = HUB_PAGES[rel];
  if (!m) { hubErrors.push(`hub board: ${rel} has no hub metadata in scripts/hub-meta.mjs (effort, track)`); continue; }
  if (!['L', 'M', 'H'].includes(m.effort)) hubErrors.push(`hub board: ${rel} effort must be L, M or H`);
  if (!['A', 'B', 'both'].includes(m.track)) hubErrors.push(`hub board: ${rel} track must be A, B or both`);
  const group = m.group || tab.groupOf?.[rel.split('/')[0]];
  if (tab.groups && !tab.groups.includes(group)) hubErrors.push(`hub board: ${rel} group must be one of ${tab.groups.join(', ')}`);
  if (rel.startsWith('labs/')) {
    if (!m.cost) hubErrors.push(`hub board: ${rel} has no short cost`);
    else for (const f of usd(m.cost)) if (!usd(LAB_META[rel]?.cost || '').includes(f)) hubErrors.push(`hub board: ${rel} cost '${f}' is not in the lab's Estimated cost`);
  } else if (m.cost) {
    const own = (readDoc(rel).body.match(/^\*\*Estimated cost:\*\*.*$/m) || [''])[0];
    for (const f of usd(m.cost)) if (!usd(own).includes(f)) hubErrors.push(`hub board: ${rel} cost '${f}' is not in the page's Estimated cost`);
  }
  for (const n of m.notebooks || []) if (!fs.existsSync(path.join(OUT, n))) hubErrors.push(`hub board: ${rel} notebook ${n} is not a built page`);
  const { fm, body } = readDoc(rel);
  const time = m.time || LAB_META[rel]?.time || `${readingTime(body).replace(/^1 minutes$/, '1 minute')} read`;
  const fields = { hub_tab: tab.id, hub_group: group, hub_effort: m.effort, hub_track: m.track, hub_time: time, hub_cost: m.cost, hub_notebooks: (m.notebooks || []).join(',') };
  const add = Object.entries(fields).filter(([, v]) => v).map(([k, v]) => `${k}: ${JSON.stringify(String(v))}`).join('\n');
  fs.writeFileSync(path.join(OUT, rel), `---\n${fm}\n${add}\n---\n${body}`);
}
const board = HUB_TABS.map((tab) => ({ id: tab.id, label: tab.label, blurb: tab.blurb, category: tab.category, groups: tab.groups || null, cards: [], soon: (tab.soon || []).map((s) => ({ id: `soon/${s.page.replace(/\.md$/, '')}`, title: s.title, description: s.description })) }));
for (const tab of HUB_TABS) {
  for (const s of tab.soon || []) {
    if (!s.page || !s.title || !s.description) hubErrors.push(`hub board: a '${tab.id}' coming-soon card needs page, title and description`);
    else if (fs.existsSync(path.join(OUT, s.page))) hubErrors.push(`hub board: ${s.page} is built, so move it from '${tab.id}' soon to HUB_PAGES`);
  }
}
for (const rel of Object.keys(boardTabOf).filter((r) => HUB_PAGES[r] && fs.existsSync(path.join(OUT, r)))) {
  const { fm } = readDoc(rel);
  const card = {
    id: PROGRESS_IDS[rel] || rel.replace(/\.md$/, ''), title: fmValue(fm, 'sidebar_label') || fmValue(fm, 'title'), description: fmValue(fm, 'description'), url: docUrl(rel, fm),
    time: fmValue(fm, 'hub_time'), cost: fmValue(fm, 'hub_cost') || null, effort: fmValue(fm, 'hub_effort'), track: fmValue(fm, 'hub_track'), group: fmValue(fm, 'hub_group') || null,
    notebooks: (fmValue(fm, 'hub_notebooks') || '').split(',').filter(Boolean).map((n) => { const nfm = readDoc(n).fm; return { title: fmValue(nfm, 'sidebar_label'), url: docUrl(n, nfm) }; }),
    order: (boardTabOf[rel].pages || []).includes(rel) ? 0 : Number(fmValue(fm, 'sidebar_position') || 99),
  };
  for (const k of ['title', 'description', 'time', 'effort', 'track']) if (!card[k]) hubErrors.push(`hub board: ${rel} front matter has no ${k}`);
  board.find((t) => t.id === fmValue(fm, 'hub_tab')).cards.push(card);
}
for (const t of board) t.cards.sort((a, b) => a.order - b.order || a.title.localeCompare(b.title));
for (const rel of Object.keys(PROGRESS_IDS)) if (!HUB_PAGES[rel]) hubErrors.push(`hub board: progress ID for ${rel}, which is not a hub card`);
const cardIds = board.flatMap((t) => t.cards.map((c) => c.id));
for (const id of new Set(cardIds.filter((id, i) => cardIds.indexOf(id) !== i))) hubErrors.push(`hub board: two cards share the progress ID ${id}`);
// Section links of the former root Home page (now /overview), forwarded by the hub.
const legacyAnchors = (readDoc('intro.md').body.match(/^#{2,3} .+$/gm) || []).map((h) => h.replace(/^#+ /, '').toLowerCase().replace(/[^\w\s-]/g, '').trim().replace(/\s+/g, '-'));

const hub = JSON.parse(fs.readFileSync(path.join(SITE, 'src/data/hub.json'), 'utf8'));
const agendaLines = fs.readFileSync(path.join(ROOT, 'docs/AGENDA.md'), 'utf8').split(/\r?\n/);
for (const day of hub.agenda) {
  for (const s of day.sessions) {
    const line = agendaLines.find((l) => l.startsWith(`| ${s.time} |`) && l.includes(s.match));
    if (!line) hubErrors.push(`hub agenda: ${day.day} ${s.time} '${s.match}' is not in docs/AGENDA.md`);
    else if (s.href && !line.includes(s.href)) hubErrors.push(`hub agenda: ${day.day} ${s.time} link ${s.href} is not the material docs/AGENDA.md gives`);
    if (s.to && !fs.existsSync(path.join(OUT, `${s.to.split('#')[0].replace(/^\//, '')}.md`)) && !s.to.startsWith('/category/')) hubErrors.push(`hub agenda: ${s.to} is not a built page`);
  }
}
function scorecardRow(text, heading, set) {
  const start = text.indexOf(heading);
  if (start < 0) return null;
  const end = text.indexOf('\n#### ', start + heading.length);
  const section = text.slice(start, end < 0 ? undefined : end);
  const row = section.split(/\r?\n/).find((l) => l.startsWith(`| ${set} |`));
  if (!row) return null;
  const cells = row.split('|').slice(1, -1).map((c) => c.trim());
  const num = (c) => Number((c || '').split('<br/>')[0]);
  const invalid = (c) => { const m = (c || '').match(/invalid ([\d.]+)%/); return m ? Number(m[1]) : 0; };
  const ci = cells[6].match(/^([+-]?[\d.]+) \[([+-]?[\d.]+), ([+-]?[\d.]+)\]$/);
  if (!ci || Number.isNaN(num(cells[4])) || Number.isNaN(num(cells[5]))) return null;
  return { n: Number(cells[1]), base: num(cells[4]), tuned: num(cells[5]), baseInvalid: invalid(cells[4]), tunedInvalid: invalid(cells[5]), diff: Number(ci[1]), lo: Number(ci[2]), hi: Number(ci[3]), assessment: cells[7], significant: Number(ci[2]) > 0 || Number(ci[3]) < 0 };
}
const r2 = fs.readFileSync(path.join(ROOT, 'evidence/round2/scorecard.md'), 'utf8');
const hubResults = {};
for (const [key, heading] of [['aExtract', '#### a-extract: field_f1'], ['bCode', '#### b-code: accuracy']]) {
  hubResults[key] = { sealed: scorecardRow(r2, heading, 'Sealed v2'), realistic: scorecardRow(r2, heading, 'Realistic') };
  if (!hubResults[key].sealed || !hubResults[key].realistic) hubErrors.push(`hub results: could not read ${heading} rows from evidence/round2/scorecard.md`);
}
// MAI-2: the RFT job's own Step 0 (the base) and final-step evaluations on the frozen test tasks, paired per task.
{
  const s = JSON.parse(fs.readFileSync(path.join(ROOT, 'evidence/lab04/t79/main2/scorecard.json'), 'utf8')).service || {};
  const pb = s.paired_bootstrap || {};
  const [basePass, n] = s.step0_pass || [];
  const [tunedPass, nTuned] = s.final_pass || [];
  if (!s.primary || !n || n !== nTuned || pb.n !== n || ![pb.difference, pb.ci_low, pb.ci_high].every(Number.isFinite)) hubErrors.push('hub results: could not read the MAI-2 service result from evidence/lab04/t79/main2/scorecard.json');
  else hubResults.mai2 = { n, basePass, tunedPass, base: basePass / n, tuned: tunedPass / n, diff: pb.difference, lo: pb.ci_low, hi: pb.ci_high, assessment: pb.conclusion, significant: pb.ci_low > 0 || pb.ci_high < 0 };
}
// Hill-climb board: one card per use case, one row per rung. Every status must be in the closed list and every
// page and evidence link must resolve, so a renamed evidence file fails the build instead of leaving a dead link.
const climb = JSON.parse(fs.readFileSync(path.join(SITE, 'src/data/hillclimb.json'), 'utf8'));
// A board path is public only after normalising: no absolute paths, no '..', nothing under internal/ or another INTERNAL path.
const publicRepoPath = (rel) => {
  if (typeof rel !== 'string' || !rel || /^[\\/]|^[A-Za-z]:/.test(rel)) return null;
  const norm = path.posix.normalize(rel.replace(/\\/g, '/'));
  if (norm.startsWith('..') || /^internal(\/|$)/i.test(norm) || INTERNAL.test(norm)) return null;
  return norm;
};
for (const probe of ['internal/rle/README.md', './internal/rle/README.md', 'docs/../internal/rle/README.md', 'Internal/x.md', '../x.md', '/etc/x', 'docs/PLAN.md']) {
  if (publicRepoPath(probe) !== null) hubErrors.push(`hill-climb board: self-check accepted internal path ${probe}`);
}
const repoLink = (raw, what) => {
  const rel = publicRepoPath(raw);
  if (rel && pageMap[rel]) { const out = pageMap[rel]; return fs.existsSync(path.join(OUT, out)) ? docUrl(out, readDoc(out).fm) : null; }
  if (rel && exists(rel)) return githubUrl(rel);
  hubErrors.push(`hill-climb board: ${what} ${raw} does not exist or is internal`);
  return null;
};
const hubClimb = {
  asOf: climb.asOf, intro: climb.intro, statuses: climb.statuses,
  cards: climb.cards.map((c) => ({
    id: c.id, title: c.title, lane: c.lane, pageLabel: c.pageLabel, page: repoLink(c.page, `${c.id} page`),
    rungs: c.rungs.map((r) => {
      if (!climb.statuses[r.status]) hubErrors.push(`hill-climb board: ${c.id} '${r.rung}' has unknown status ${r.status}`);
      return { rung: r.rung, status: r.status, detail: r.detail, evidence: repoLink(r.evidence, `${c.id} '${r.rung}' evidence`) };
    }),
  })),
};
if (hubErrors.length) {
  for (const e of hubErrors) console.error(`prepare-docs: ${e}`);
  process.exit(1);
}
fs.mkdirSync(path.join(SITE, 'src/data/generated'), { recursive: true });
fs.writeFileSync(path.join(SITE, 'src/data/generated/hub-hillclimb.json'), JSON.stringify(hubClimb, null, 2) + '\n');
fs.mkdirSync(path.join(SITE, 'src/data/generated'), { recursive: true });
fs.writeFileSync(path.join(SITE, 'src/data/generated/hub-results.json'), JSON.stringify(hubResults, null, 2) + '\n');
fs.writeFileSync(path.join(SITE, 'src/data/generated/hub-board.json'), JSON.stringify({ tabs: board, legacyAnchors }, null, 2) + '\n');

const byTarget = {};
for (const w of warnings) { const k = w.replace(/^.*?: /, '').replace(/#.*? kept/, ' kept'); byTarget[k] = (byTarget[k] || 0) + 1; }
for (const [k, n] of Object.entries(byTarget)) console.warn(`prepare-docs: ${n} x ${k}`);
console.log(`prepare-docs: ${Object.keys(PUBLISHED).length} guides, ${notebooks.length} notebooks, ${RESULTS.length} results pages, ${copiedAssets.size} images, ${warnings.length} warnings.`);
