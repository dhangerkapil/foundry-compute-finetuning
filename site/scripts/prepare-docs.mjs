// Build-time step: assemble site/docs from the customer-facing markdown, notebooks and scorecards.
// The repository files stay the single source of truth; site/docs is generated and git-ignored.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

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
  'docs/labs/lab04.md': 'labs/lab04.md',
  'docs/labs/lab04-cost-model.md': 'labs/lab04-cost-model.md',
  'docs/labs/lab05.md': 'labs/lab05.md',
  'docs/labs/day03-preview.md': 'labs/day03-preview.md',
  'docs/facilitator/RUNBOOK.md': 'facilitator/runbook.md',
  'docs/facilitator/TROUBLESHOOTING.md': 'facilitator/troubleshooting.md',
  'docs/facilitator/lab00-notes.md': 'facilitator/lab00-notes.md',
  'docs/facilitator/lab01-lab02.md': 'facilitator/lab01-lab02.md',
  'docs/facilitator/lab03ab-notes.md': 'facilitator/lab03ab-notes.md',
  'docs/facilitator/lab03cd-notes.md': 'facilitator/lab03cd-notes.md',
  'docs/facilitator/lab04-notes.md': 'facilitator/lab04-notes.md',
  'docs/capstone/decision-record.md': 'facilitator/capstone-decision-record.md',
  'docs/capstone/worked-example.md': 'facilitator/capstone-worked-example.md',
  'docs/sources.md': 'reference/sources.md',
  'docs/HARNESS_API.md': 'reference/harness-api.md',
  'harness/README.md': 'reference/harness-cli.md',
};

// Scorecards published as results pages (one per lab and round that has landed).
const PAIRED = 'Untuned base against fine-tuned model on the same frozen test set, with paired 95% confidence intervals';
const PAIRED_OVERVIEW = 'This page reproduces the scorecard from the lab\'s evidence pack without editing it. It compares the model you can run without fine-tuning with the model you run after fine-tuning, on the same frozen test set and prompt. A paired 95% confidence interval that includes zero is reported as **no significant difference**. Read [Reading the evidence](../concepts/04-reading-the-evidence.md) first if these tables are new to you.';
const RESULTS = [
  { src: 'evidence/lab00/run2/scorecard.md', out: 'results/lab00.md', title: 'Lab 0 results: banking intents', lab: 'labs/lab00.md' },
  { src: 'evidence/lab01/trackA/scorecard.md', out: 'results/lab01-track-a.md', title: 'Lab 1 results: Track A extraction', lab: 'labs/lab01.md', round2: true },
  { src: 'evidence/lab01/trackB/scorecard.md', out: 'results/lab01-track-b.md', title: 'Lab 1 results: Track B extraction', lab: 'labs/lab01.md' },
  { src: 'evidence/lab02/trackA/scorecard.md', out: 'results/lab02-track-a.md', title: 'Lab 2 results: Track A coding', lab: 'labs/lab02.md' },
  { src: 'evidence/lab02/trackB/scorecard.md', out: 'results/lab02-track-b.md', title: 'Lab 2 results: Track B coding', lab: 'labs/lab02.md', round2: true },
  {
    src: 'evidence/round2/scorecard.md', out: 'results/round2-scoped.md', title: 'Round 2 results: Track A extraction and Track B coding', lab: 'labs/lab01.md',
    round: 'round 2, scoped to two packs: Track A extraction (Lab 1) and Track B coding (Lab 2). The other packs and round 3 are pending.',
    description: 'Scoped round-2 results for Track A extraction and Track B coding, beside round 1. Track A is exploratory after a failed validation gate; the tuning effect is not isolated.',
    overview: 'This page reproduces the round-2 scorecard without editing it. It covers only two packs: Track A extraction (Lab 1) and Track B coding (Lab 2). Read three qualifications before the numbers. First, the Track A recipe failed its pre-registered validation gate for invalid outputs, so its results are **exploratory**. Second, the untuned model runs on Managed Compute and the tuned model runs serverless, so this compares the model you can run without fine-tuning with the model you run after fine-tuning; it does not isolate the effect of fine-tuning. Third, synthetic test sets were not measured in this round, and missing results are not zero scores. Read [Reading the evidence](../concepts/04-reading-the-evidence.md) first if these tables are new to you.',
  },
  // Labs 3A-3D publish the complete base-versus-tuned comparison; the single-run scorecards are linked as run details.
  { src: 'evidence/lab03a/README.md', out: 'results/lab03a.md', title: 'Lab 3A results: dispute intake', lab: 'labs/lab03a.md', runs: ['evidence/lab03a/base/scorecard.md', 'evidence/lab03a/tuned/scorecard.md'] },
  { src: 'evidence/lab03b/README.md', out: 'results/lab03b.md', title: 'Lab 3B results: settlement exceptions', lab: 'labs/lab03b.md', runs: ['evidence/lab03b/base/scorecard.md', 'evidence/lab03b/tuned/scorecard.md'] },
  { src: 'evidence/lab03c/scorecard.md', out: 'results/lab03c.md', title: 'Lab 3C results: complaints and notices', lab: 'labs/lab03c.md', runs: ['evidence/lab03c/base/scorecard.md', 'evidence/lab03c/tuned/scorecard.md'] },
  { src: 'evidence/lab03d/scorecard.md', out: 'results/lab03d.md', title: 'Lab 3D results: claims and submissions', lab: 'labs/lab03d.md', runs: ['evidence/lab03d/base/scorecard.md', 'evidence/lab03d/tuned/scorecard.md'] },
  {
    src: 'evidence/lab04/scorecard.md', out: 'results/lab04.md', title: 'Lab 4 results: MAI code repair', lab: 'labs/lab04.md',
    description: 'Tuned MAI code-repair results against a frontier reference, with individual Wilson intervals. No deployed base score, so no paired fine-tuning effect is claimed.',
    overview: 'This page reproduces the Lab 4 scorecard without editing it. **It is not a base-versus-tuned comparison.** The untuned MAI base had no deployed score in this environment, so there is no paired test and no fine-tuning improvement claim. The deployed results compare the tuned model with a different frontier reference using individual Wilson 95% intervals, beside the service validation telemetry. Read [Reading the evidence](../concepts/04-reading-the-evidence.md) for the difference between individual and paired intervals.',
  },
];

// Notebooks rendered read-only under their lab, keyed by repo folder.
const NOTEBOOK_DIRS = ['labs'];
const IMAGE_EXT = new Set(['.png', '.svg', '.jpg', '.jpeg', '.gif']);

const posix = (p) => p.split(path.sep).join('/');
const relFrom = (fromOut, to) => { const r = path.posix.relative(path.posix.dirname(fromOut), to); return r.startsWith('.') ? r : `./${r}`; };
// Mirrors the customer export's exclusions so a working-copy build links only to files the export publishes.
const INTERNAL = /^(docs\/PLAN\.md|docs\/ROUND3-SPEC\.md|docs\/WORKFLOW_AUTH_PLAN\.md|docs\/T\d+[-_][^/]*\.md|docs\/.*T\d+[-_][^/]*IMPLEMENTATION[^/]*\.md|docs\/facilitator\/FRESH-EYES\.md|AGENTS\.md|CLAUDE\.md|outputs(\/.*)?)$|(^|\/)\./;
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
  fs.writeFileSync(dest, text.replace(/\r\n/g, '\n'));
}

// Lab pages get a box that links each notebook of the lab, both rendered and as source.
const LAB_CODE = {
  'labs/lab00.md': ['labs/lab00'], 'labs/lab01.md': ['labs/lab01'], 'labs/lab02.md': ['labs/lab02'],
  'labs/lab02-preview.md': ['labs/lab02'], 'labs/lab03a.md': ['labs/lab03a_disputes'],
  'labs/lab03b.md': ['labs/lab03b_settlement'], 'labs/lab03c.md': ['labs/lab03c_complaints'],
  'labs/lab03d.md': ['labs/lab03d_claims'], 'labs/lab04.md': ['labs/lab04'], 'labs/lab05.md': ['labs/lab05'],
};

function notebookBox(outRel) {
  const dirs = LAB_CODE[outRel];
  if (!dirs) return '';
  const own = notebooks.filter((nb) => dirs.some((d) => nb.startsWith(`${d}/`)));
  const lines = own.map((nb) => `- **${path.posix.basename(nb)}**: [read it on this site](${relFrom(outRel, pageMap[nb])}) or [open the source notebook](${githubUrl(nb)})`);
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
const RATES = 'Planning figures recorded 11 December 2026 in the [Lab 0 price research](repo:evidence/lab00/research.md) and the [spend log](repo:evidence/SPEND.md). The USD 3.95 A100 hour is an E7 portal estimate, UNVERIFIED against the public pricing page. Check current rates on [Microsoft Foundry Models pricing](https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/aoai/)';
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
    next: ['Lab 2 optional preview: learn from an exact-code reward', 'lab02-preview.md'],
  },
  'labs/lab02-preview.md': {
    description: 'Optional: see how reinforcement fine-tuning learns from an exact-code reward, using saved runs and a local grader.',
    time: '30 minutes',
    cost: 'USD 0 for the saved exercise (no cloud calls). The facilitator rehearsal is priced in the [current rehearsal status](#current-rehearsal-status) section.',
    prereqs: '[Lab 2](lab02.md) complete.',
    build: 'Offline RFT files and an exact-code grader you can run locally.',
    evidence: 'A saved reward curve and the grader calibration; no tuned comparison is claimed until an adapter is served and scored.',
    questions: [
      'How does a reward from a grader differ from a labelled answer in SFT?',
      'Why is a rising reward curve not, by itself, evidence of a better model?',
      'What must exist before you compare an RFT model with the base?',
    ],
    next: ['Lab 3A: dispute intake workflow', 'lab03a.md'],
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
    next: ['Lab 3C: complaint and regulatory-notice intake', 'lab03c.md'],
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
    next: ['Lab 4: MAI fine-tuning for finance code repair', 'lab04.md'],
  },
  'labs/lab04.md': {
    description: 'Run reinforcement fine-tuning on an MAI code model for finance code repair, and read honestly what the evidence can and cannot claim.',
    time: '60 minutes',
    cost: 'USD 50.00 estimated for the corrected Developer RFT run (USD 40 per job-hour, retail list rate dated 11 December 2026), plus USD 0.36 per hour tuned hosting. See [step 7](#7-price-the-experiment) for every rate and its source.',
    prereqs: '[Lab 0](lab00.md) complete; [Training types](../concepts/02-training-types-and-where-they-run.md) read.',
    build: 'A bounded RFT run with a graded code-repair task set, and a deployed tuned model.',
    evidence: 'Tuned results with individual Wilson intervals against a frontier reference. No deployed base score exists, so no paired fine-tuning effect is claimed ([Lab 4 results](../results/lab04.md)).',
    questions: [
      'Why can this lab not claim a fine-tuning improvement?',
      'What is the difference between an individual Wilson interval and a paired interval?',
      'Which grader version did training use, and why does that matter?',
    ],
    next: ['What does MAI reinforcement fine-tuning cost?', 'lab04-cost-model.md'],
  },
  'labs/lab04-cost-model.md': {
    description: 'Work out what MAI reinforcement fine-tuning costs from billed job-hours, and add the cost of using the result.',
    time: '20 minutes',
    cost: 'USD 0 (a reading and arithmetic exercise). Rates are dated in [step 1](#1-pick-the-available-tier-and-its-rate).',
    prereqs: '[Lab 4](lab04.md) read.',
    build: 'A cost estimate for a larger RFT dataset and for serving the tuned model.',
    evidence: 'A dated, sourced cost table you can rerun with your own volumes.',
    questions: [
      'Why is the training estimate based on billed job-hours and not elapsed time?',
      'Which costs continue after training finishes?',
      'Why is a larger-dataset estimate only a range?',
    ],
    next: ['Lab 5: serving choices', 'lab05.md'],
  },
  'labs/lab05.md': {
    description: 'Choose how to serve a tuned model: Developer, serverless Global Standard or Managed Compute, with a break-even calculation.',
    time: '60 minutes',
    cost: `Under USD 1 for the guided calls (three calls cost about USD 0.00025; a Developer deployment for 24 hours about USD 0.075). ${RATES}.`,
    prereqs: '[Lab 0](lab00.md) complete, with a tuned model available.',
    build: 'Calls to an untuned and a tuned deployment, and a break-even table across serving options.',
    evidence: 'Token usage, latency and a volume at which Managed Compute becomes cheaper than serverless.',
    questions: [
      'When is a Developer deployment the right choice, and when is it not?',
      'At roughly what monthly volume does a dedicated Managed Compute host beat serverless in the table?',
      'What changes in the break-even if you run the host only during working hours?',
    ],
    next: ['Optional Day 3: grounded extraction with Programmed Training', 'day03-preview.md'],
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
};

// Concept chapters end with 'Check your understanding' (their own self-check) and 'Next'.
const CHAPTER_NEXT = {
  'concepts/01-when-to-fine-tune.md': ['Training types and where they run', '02-training-types-and-where-they-run.md'],
  'concepts/02-training-types-and-where-they-run.md': ['Governance and risk', '03-governance-and-risk.md'],
  'concepts/03-governance-and-risk.md': ['Reading the evidence', '04-reading-the-evidence.md'],
  'concepts/04-reading-the-evidence.md': ['Real-world complexity', 'real-world-complexity.md'],
  'concepts/real-world-complexity.md': ['Glossary', 'glossary.md'],
  'concepts/glossary.md': ['Use case UC1: document-to-data extraction', '../use-cases/uc1-extraction.md'],
};
const CHAPTER_QUESTIONS = {
  'concepts/real-world-complexity.md': [
    'Name two ways real FSI documents are harder than single-template synthetic ones.',
    'Why must the untuned base score below 90% for a lab to demonstrate anything?',
  ],
  'concepts/glossary.md': [
    'What is the difference between a paired interval and two separate intervals?',
    'What does UNKNOWN mean in an extraction record?',
  ],
};

function metaBlock(m) {
  return [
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
  return `${q}## Next\n\n[${next[0]}](${next[1]})\n\n`;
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
  let text = rewriteLinks(source, srcRel, outRel);
  if (meta) text = insertBeforeSources(text, furniture(endBlock(meta.questions, meta.next), outRel));
  else if (CHAPTER_NEXT[outRel]) text = insertBeforeSources(text, furniture(endBlock(/Check your understanding/.test(source) ? null : CHAPTER_QUESTIONS[outRel], CHAPTER_NEXT[outRel]), outRel));
  // Labs: metadata block, notebook box, then Overview (the guide's opening text).
  text = insertAfterH1(text, (meta ? furniture(metaBlock(meta), outRel) + '\n' : '') + notebookBox(outRel) + (meta && !/^## Overview\s*$/m.test(source) ? '## Overview\n\n' : ''));
  const h1 = body.match(/^# (.+)$/m);
  const fields = { ...(h1 ? { title: h1[1].replace(/[*`]/g, '').trim() } : {}), sidebar_position: position, description: meta?.description || describe(body), custom_edit_url: githubUrl(srcRel) };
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
  const body = parts.join('\n\n');
  const h1 = body.match(/^# (.+)$/m);
  const title = h1 ? plain(h1[1]) : path.posix.basename(nbRel);
  const header = `:::note[Read-only rendering]\n\nThis page shows the notebook \`${nbRel}\` with its saved outputs. To run it, [open the source notebook](${githubUrl(nbRel)}) in your clone of the repository.\n\n:::\n\n`;
  const text = h1 ? insertAfterH1(body, header) : `# ${title}\n\n${header}${body}`;
  write(outRel, frontMatter({ title, sidebar_label: path.posix.basename(nbRel), sidebar_position: position, description: describe(body) || `Read-only rendering of ${path.posix.basename(nbRel)} with saved outputs.`, custom_edit_url: githubUrl(nbRel) }) + text + '\n');
}

function publishResult(r, position) {
  if (!exists(r.src)) {
    write(r.out, frontMatter({ title: r.title, sidebar_position: position, description: 'Results are pending for this lab.' }) +
      `# ${r.title}\n\n:::caution[Pending]\n\nThe scorecard for this lab has not landed yet. This page fills in when it does.\n\n:::\n`);
    return;
  }
  const raw = fs.readFileSync(path.join(ROOT, r.src), 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
  const body = rewriteLinks(raw, r.src, r.out).replace(/^# .*\n/, '').replace(/^(#{2,5}) /gm, '#$1 ');
  const lab = relFrom(r.out, r.lab);
  const generated = raw.match(/Generated (\S+)\./);
  const intro = [
    `# ${r.title}`,
    '',
    `**Lab guide:** [${r.lab.replace('labs/', '').replace('.md', '')}](${lab})  `,
    `**Scorecard source:** [${r.src}](${githubUrl(r.src)})  `,
    `**Scorecard generated:** ${generated ? generated[1] : 'see the source file'}  `,
    `**Round:** ${r.round || (r.round2 ? 'round 1 (the published evidence pack). Round 2 has landed for this track: see [Round 2 results](round2-scoped.md). Round 3 is pending.' : 'round 1 (the published evidence pack). Round 2 and round 3 results are pending and are added here when their frozen evaluations finish.')}`,
    '',
    '## Overview',
    '',
    r.overview || PAIRED_OVERVIEW,
    ...(r.runs ? ['', `**Run details:** ${r.runs.filter(exists).map((s) => `[${s.split('/').slice(-2, -1)[0]} run](${githubUrl(s)})`).join(', ')}.`] : []),
    '',
    '## Scorecard',
    '',
  ].join('\n');
  write(r.out, frontMatter({ title: r.title, sidebar_position: position, description: r.description || `${PAIRED}: ${r.title.split(': ')[1]}.`, custom_edit_url: githubUrl(r.src) }) + intro + body);
}

function category(dir, label, position, description, extra = {}) {
  const dest = path.join(OUT, dir, '_category_.json');
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest, JSON.stringify({ label, position, link: { type: 'generated-index', description, ...extra } }, null, 2));
}

// Build.
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

category('get-started', 'Get started', 2, 'Agenda, prerequisites and setup, cost and clean-up, and the environments the workshop uses.');
category('concepts', 'Concepts', 3, 'When to fine-tune, training types and where they run, governance and risk, reading the evidence, real-world complexity and the glossary.');
category('use-cases', 'Use cases', 4, 'Six financial services use cases, each with the business problem, the measured result and the labs that build it.');
category('labs', 'Labs', 5, 'Hands-on labs. Each lab explains the topic first, then gives numbered steps linked to the notebook or code they run.');
category('notebooks', 'Notebooks (read-only)', 6, 'Read-only renderings of every lab notebook with its saved outputs. Run the source notebooks from your clone.');
category('results', 'Results', 7, 'One scorecard per lab, plus the scoped round-2 scorecard for Track A extraction and Track B coding. Labs 0 to 3D compare the untuned base with the fine-tuned model on the same frozen test set, with paired 95% confidence intervals. Lab 4 has no deployed base, so it reports tuned results only.');
category('facilitator', 'Facilitator guide', 8, 'Runbook, timing, per-lab notes, troubleshooting and the capstone.');
category('reference', 'Reference', 9, 'Sources, prices and limits, the harness API and the FAQ.');

// Authored site pages (home, get-started extras, use cases, reference extras) live in site/content.
for (const file of walk(AUTHORED, (f) => f.endsWith('.md'))) {
  const rel = posix(path.relative(AUTHORED, file));
  const raw = fs.readFileSync(file, 'utf8');
  write(rel, rewriteLinks(raw, `site/content/${rel}`, rel));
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
    category(dir, name.replace(/_/g, ' '), nbDirs.size, `Notebooks in ${dir.replace('notebooks/', 'labs/')}.`);
  }
  renderNotebook(nb, n + 1);
});

// Fail the build when a lab, use-case or concept chapter page lacks its required parts.
const REQUIRED = [
  { dir: 'labs', parts: [/^\*\*Time:\*\*/m, /^\*\*Estimated cost:\*\*/m, /^\*\*Prerequisites:\*\*/m, /^\*\*What you build:\*\*/m, /^\*\*Evidence you produce:\*\*/m, /^## Overview\s*$/m, /^## (?:\d+\. )?Check your understanding\s*$/m, /^## Next\s*$/m, /^description: .{20,}/m] },
  { dir: 'use-cases', parts: [/^\*\*Track:\*\*/m, /^\*\*Business problem:\*\*/m, /^\*\*Measured result:\*\*/m, /^\*\*Effort:\*\*/m, /^\*\*Data you need:\*\*/m, /^\*\*Model and training lane:\*\*/m, /^## Overview\s*$/m, /^## Learn\s*$/m, /^## Do\s*$/m, /^## Check your understanding\s*$/m, /^## Next\s*$/m] },
  { dir: 'concepts', parts: [/^## (?:\d+\. )?Check your understanding\s*$/m, /^## Next\s*$/m] },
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
    if (!/^## Next\s*\n\s*\n\[[^\]]+\]\([^)\s]+\)/m.test(text)) structureErrors.push(`${rel}: '## Next' has no link`);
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
if (structureErrors.length) {
  for (const e of structureErrors) console.error(`prepare-docs: ${e}`);
  console.error(`prepare-docs: ${structureErrors.length} required page parts missing.`);
  process.exit(1);
}

const byTarget = {};
for (const w of warnings) { const k = w.replace(/^.*?: /, '').replace(/#.*? kept/, ' kept'); byTarget[k] = (byTarget[k] || 0) + 1; }
for (const [k, n] of Object.entries(byTarget)) console.warn(`prepare-docs: ${n} x ${k}`);
console.log(`prepare-docs: ${Object.keys(PUBLISHED).length} guides, ${notebooks.length} notebooks, ${RESULTS.length} results pages, ${copiedAssets.size} images, ${warnings.length} warnings.`);
