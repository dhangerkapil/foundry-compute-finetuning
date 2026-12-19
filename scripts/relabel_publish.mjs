// Recorded neutral relabel for the published GitHub copy.
// Usage: node scripts/relabel_publish.mjs <stage> [--source <repo>]
// The build used an internal coordination tool, two AI review agents and a named owner. Their names
// and internal build-note paths are build history, not workshop content. This pass replaces them with
// neutral labels in the text files of the publish stage and writes PUBLISHED-COPY.json, which lists
// each changed file with its source SHA-256 and its published SHA-256. Source code is relabelled like any
// other text (code and its tests change together). A file whose exact SHA-256 or git blob SHA-1 another
// file in the stage cites (a receipt, plan or manifest binds it) is never changed, so every frozen binding
// still verifies against the published tree; it is listed under kept. Customer guides (scan_publish GUIDE)
// are the exception: they always publish cleaned and relabelled, and when a receipt cites their committed
// bytes the record lists them under rebound with the committed and published SHA-256. File names carrying
// the internal names are renamed, unless a file in the stage refers to that name (then the publish fails).
// Private names (the build environment's internal names and a private-preview service's internal name) are a
// separate, stricter pass: see redactPrivateStage. They are listed only in internal/publish-private.json in the
// build repository, which is never exported, so this published script names none of them.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';
import { AGREEMENT_TESTS, agreementTest, citationIndex, citedBy, digests, freezable, hashBound } from './scan_publish.mjs';
import { envRules, REVIEWER_RULE } from '../site/scripts/neutral-env.mjs';

const SKIP_DIRS = new Set(['.git', 'node_modules', '.docusaurus', '.venv', 'build']);
const TEXT = /\.(md|mdx|txt|json|jsonl|py|ps1|sh|ipynb|html|csv|yml|yaml|toml|cfg|ini|js|mjs|ts|tsx|css)$/i;
// Files that must keep the real names to do their job (the scanner and the exporter, and their tests).
const KEEP = /^(LICENSE|scripts\/(scan_publish\.mjs|relabel_publish\.mjs|customer_copy\.py|validate_customer_copy\.py|publish-site-repo\.ps1|tests\/test_(customer_copy|validate_customer_copy)\.py)|site\/scripts\/prepare-docs\.mjs)$/;
export const RECORD = 'PUBLISHED-COPY.json';

// Ordered: file paths first, then names. Labels contain no quotes or backslashes (JSON-safe) and the
// lower-case labels are valid identifiers.
export const RULES = [
  { id: 'build-plan-path', re: /\bdocs\/PLAN\.md\b/g, to: 'the build plan (not published)' },
  { id: 'build-spec-path', re: /\bdocs\/ROUND3-SPEC\.md\b/g, to: 'the round-3 build specification (not published)' },
  { id: 'build-note-path', re: /\bdocs\/(?:WORKFLOW_AUTH_PLAN|T\d+[-_][A-Za-z0-9-]+)\.md\b/g, to: 'an internal build note (not published)' },
  { id: 'build-note-path', re: /FRESH-EYES\.md/g, to: 'the fresh-eyes review notes' },
  { id: 'agent-instruction-file', re: /\b(?:CLAUDE|AGENTS)\.md\b/g, to: 'the build agent instructions (not published)' },
  { id: 'agent-instruction-file', re: /\.mcp\.json\b/g, to: 'the build tool configuration (not published)' },
  { id: 'coordination-tool', re: /\bAgentBus\b/g, to: 'BuildCoordinator' },
  { id: 'coordination-tool', re: /\bagentbus\b/g, to: 'coordinator' },
  { id: 'review-agent', re: /\bCodex\b/g, to: 'Agent-B' },
  { id: 'review-agent', re: /\bcodex\b/g, to: 'agent_b' },
  { id: 'review-agent', re: /\bClaude\b/g, to: 'Agent-A' },
  { id: 'review-agent', re: /\bclaude\b/g, to: 'agent_a' },
  { id: 'build-owner', re: /\bKapil\b/g, to: 'the workshop owner' },
  { id: 'build-owner', re: /\bkapil\b/g, to: 'owner' },
];

const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');

const PATH_RULES = RULES.filter((r) => r.id.endsWith('-path') || r.id === 'agent-instruction-file');
// A Markdown link whose target is an unpublished build file is reduced to its text, so no link target is
// rewritten into prose. The optional middle part covers a link split across two adjacent string literals
// in code ("[text]" newline "(target)"), which keeps the code valid.
const LINK = /\[([^\]\n]*)\](\s*["']\s*\n\s*["'])?\(\s*<?([^)\s>]+)>?\s*\)/g;

export function relabelText(text) {
  const counts = {};
  let out = text.replace(LINK, (whole, label, split, target) => {
    const rule = PATH_RULES.find((r) => { r.re.lastIndex = 0; const hit = r.re.test(target); r.re.lastIndex = 0; return hit; });
    if (!rule) return whole;
    counts[rule.id] = (counts[rule.id] || 0) + 1;
    return label + (split || '');
  });
  for (const rule of RULES) {
    out = out.replace(rule.re, () => { counts[rule.id] = (counts[rule.id] || 0) + 1; return rule.to; });
  }
  return { text: out, counts };
}

function walk(root, dir, files) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (!SKIP_DIRS.has(entry.name)) walk(root, path.join(dir, entry.name), files);
    } else if (entry.isFile()) {
      files.push(path.relative(root, path.join(dir, entry.name)).split(path.sep).join('/'));
    }
  }
  return files;
}

const PATH_LABELS = { agentbus: 'coordination', codex: 'agent_b', claude: 'agent_a', kapil: 'owner' };
const PATH_NAME = /(^|[/._-])(agentbus|codex|claude|kapil)(?=[/._-]|$)/gi;

function readBlobs(source, shas) {
  const blobs = new Map();
  const unique = [...new Set(shas)];
  if (!unique.length) return blobs;
  const out = execFileSync('git', ['-C', source, 'cat-file', '--batch'], { input: unique.join('\n') + '\n', maxBuffer: 2 ** 31 - 1 });
  let at = 0;
  while (at < out.length) {
    const eol = out.indexOf(0x0a, at);
    const [sha, type, size] = out.subarray(at, eol).toString('utf8').split(' ');
    if (type !== 'blob') throw new Error(`git cat-file --batch: ${sha} is ${type}`);
    const start = eol + 1;
    blobs.set(sha, Buffer.from(out.subarray(start, start + Number(size))));
    at = start + Number(size) + 1;
  }
  for (const sha of unique) if (!blobs.has(sha)) throw new Error(`git cat-file --batch: missing ${sha}`);
  return blobs;
}

function relabelStage(root, source) {
  const changed = [];
  const kept = [];
  const renamed = [];
  const restored = [];
  const rebound = [];
  // Built once from the untouched stage, so a citation is judged against the source bytes.
  const index = citationIndex(root);
  const files = walk(root, root, []).sort();
  // The export rewrites some files (for example links to unpublished build notes). A file whose committed
  // bytes another published file cites gets those exact bytes back, so the binding verifies here too.
  // Customer guides are never restored: they keep the cleaned text and are recorded under rebound.
  const committed = new Map();
  // Committed SHA-256 of every text file the export rewrote (stage bytes differ from HEAD), so a relabelled
  // file's record names its committed source as well as the exporter output it was relabelled from.
  const exported = new Map();
  if (source) {
    const head = new Map();
    for (const line of execFileSync('git', ['-C', source, 'ls-tree', '-r', 'HEAD'], { maxBuffer: 64 << 20 }).toString().split('\n')) {
      const m = line.match(/^\d+ blob ([0-9a-f]{40})\t(.+)$/);
      if (m) head.set(m[2], m[1]);
    }
    const pending = [];
    for (const rel of files) {
      if (rel === RECORD || !head.has(rel) || !TEXT.test(rel)) continue;
      const buf = fs.readFileSync(path.join(root, rel));
      if (digests(buf).blob !== head.get(rel)) pending.push({ rel, buf });
    }
    // One git process for every committed blob: spawning one per file can exhaust process start-up
    // resources in a detached job (Windows status 0xC0000142).
    const blobs = readBlobs(source, pending.map((p) => head.get(p.rel)));
    for (const { rel, buf } of pending) {
      const original = blobs.get(head.get(rel));
      exported.set(rel, sha256(original));
      const by = citedBy(rel, original, index);
      if (!by.length) continue;
      if (!freezable(rel)) { committed.set(rel, { sha256: sha256(original), cited_by: by }); continue; }
      fs.writeFileSync(path.join(root, rel), original);
      restored.push({ path: rel, sha256: sha256(original), export_sha256: sha256(buf), cited_by: by });
    }
  }
  // Renames are checked before anything is written, so a refused rename leaves the stage untouched.
  // The publishing tools (KEEP) may name a path in their own checks and self-tests.
  for (const rel of files) {
    const to = rel.replace(PATH_NAME, (m, sep, name) => sep + PATH_LABELS[name.toLowerCase()]);
    if (to === rel) continue;
    const stem = path.posix.basename(rel).replace(/\.[^.]+$/, '');
    const refs = files.filter((f) => f !== rel && !KEEP.test(f) && TEXT.test(f) && fs.readFileSync(path.join(root, f), 'latin1').includes(stem));
    if (refs.length) throw new Error(`Cannot rename ${rel}: referenced by ${refs.slice(0, 3).join(', ')}`);
    if (files.includes(to)) throw new Error(`Cannot rename ${rel}: ${to} exists`);
    renamed.push({ from: rel, to });
  }
  for (const rel of files) {
    if (rel === RECORD || KEEP.test(rel) || !TEXT.test(rel)) continue;
    const file = path.join(root, rel);
    const raw = fs.readFileSync(file);
    const { text, counts } = relabelText(raw.toString('utf8'));
    const cite = !freezable(rel) && (committed.get(rel) || (citedBy(rel, raw, index).length ? { sha256: sha256(raw), cited_by: citedBy(rel, raw, index) } : null));
    if (!Object.keys(counts).length) {
      if (cite) rebound.push({ path: rel, committed_sha256: cite.sha256, published_sha256: sha256(raw), cited_by: cite.cited_by });
      continue;
    }
    if (hashBound(rel, raw, index)) {
      kept.push({ path: rel, sha256: sha256(raw), reason: 'cited by evidence', cited_by: citedBy(rel, raw, index), names: counts });
      continue;
    }
    if (AGREEMENT_TESTS[rel]) {
      if (!agreementTest(rel, raw)) throw new Error(`${rel} changed since it was listed in AGREEMENT_TESTS; review it and update its SHA-256`);
      kept.push({ path: rel, sha256: sha256(raw), reason: AGREEMENT_TESTS[rel].reason, names: counts });
      continue;
    }
    const out = Buffer.from(text, 'utf8');
    fs.writeFileSync(file, out);
    changed.push({ path: rel, source_sha256: sha256(raw), published_sha256: sha256(out), replacements: counts,
      ...(exported.has(rel) ? { committed_sha256: exported.get(rel), source_is: 'customer export output (rewritten from the committed file)' } : {}) });
    if (cite) rebound.push({ path: rel, committed_sha256: cite.sha256, published_sha256: sha256(out), cited_by: cite.cited_by });
  }
  for (const { from, to } of renamed) {
    fs.mkdirSync(path.dirname(path.join(root, to)), { recursive: true });
    fs.renameSync(path.join(root, from), path.join(root, to));
  }
  const record = {
    kind: 'published_copy_neutral_relabel',
    note: 'The build was coordinated by an internal tool and reviewed by two AI agents. In this published copy their names, '
      + "the build owner's name and the paths of unpublished build notes are replaced with neutral labels: "
      + 'BuildCoordinator or coordinator for the coordination tool, Agent-A and Agent-B (agent_a, agent_b in data fields) for the two review agents, '
      + "'the workshop owner' for the build owner, and '(not published)' for internal build-note paths. "
      + 'Nothing else changed. Every file whose exact SHA-256 or git blob SHA-1 another published file cites '
      + 'is byte-identical to the source, so frozen receipts verify against this tree; those files may still name the build tools '
      + '(listed under kept, and under restored when the export had rewritten them). Customer guides are the exception: '
      + 'they are published cleaned, and a guide whose committed bytes a build receipt cites is listed under rebound '
      + 'with its committed and published SHA-256. A relabelled file that the customer export had already rewritten '
      + '(for example a reviewed code identifier rewrite) also lists committed_sha256, the SHA-256 of its committed source; '
      + 'its source_sha256 is then the export output. File names that carried those names are listed under renamed; no published file refers to them.',
    labels: [...new Map(RULES.map((r) => [r.id + r.to, { rule: r.id, label: r.to }])).values()],
    files: changed,
    kept,
    renamed,
    restored,
    rebound,
  };
  fs.writeFileSync(path.join(root, RECORD), JSON.stringify(record, null, 2) + '\n');
  return { changed, kept, renamed, restored, rebound, record };
}

// Private names are removed from every text file in the stage, including the publishing tools and files that
// evidence cites by hash, because no published file may carry them. The build-environment wording is the site's
// own neutral wording (site/scripts/neutral-env.mjs); the other rules come from the private list. Each changed file
// is listed under redacted with its SHA-256 before and after, so a receipt that cites the earlier bytes still maps
// to the published file. A private name inside encoded data (base64 and similar runs) is never rewritten: the
// publish stops instead, so no data is corrupted. A page screenshot that shows a private name is replaced by a
// reviewed copy with the name painted over (image_redactions in the private list), listed under redacted the same way.
export const PRIVATE_CONFIG = 'internal/publish-private.json';
const withGlobal = (flags) => ((flags || 'g').includes('g') ? (flags || 'g') : `${flags}g`);

export function privateRedactionRules(priv) {
  if (!priv) return [];
  const extra = (priv.redactions || []).map((r) => ({ id: r.id, re: new RegExp(r.pattern, withGlobal(r.flags)), to: r.to }));
  const env = envRules(priv).filter((r) => r !== REVIEWER_RULE).map(([re, to]) => ({ id: 'build-environment-name', re, to }));
  return [...extra, ...env];
}

function privateDetectors(priv) {
  return [
    ...(priv?.scan?.internal_env || []).map((r) => new RegExp(r.pattern, withGlobal(r.flags))),
    ...(priv?.scan?.rle_private ? [new RegExp(priv.scan.rle_private, 'gi')] : []),
  ];
}

// Standard base64 only: path separators like '_', '-' and '.' end a run, so a long file path is not "encoded".
const ENCODED_CHAR = /[A-Za-z0-9+/=]/;
function insideEncodedRun(text, start, end) {
  let a = start;
  while (a > 0 && ENCODED_CHAR.test(text[a - 1])) a -= 1;
  let b = end;
  while (b < text.length && ENCODED_CHAR.test(text[b])) b += 1;
  return b - a >= 64;
}

export function redactText(text, rules) {
  let out = text;
  const counts = {};
  for (const { id, re, to } of rules) {
    const n = (out.match(re) || []).length;
    if (!n) continue;
    counts[id] = (counts[id] || 0) + n;
    out = out.replace(re, to);
  }
  return { text: out, counts };
}

export function redactPrivateStage(root, priv, record, privateDir = null) {
  const rules = privateRedactionRules(priv);
  if (!rules.length) return [];
  const detectors = privateDetectors(priv);
  // A kept or restored file stayed byte-identical so a receipt's hash still matched, which is also why it could
  // keep build-history names. Once a private name is removed it is no longer byte-identical, so it is relabelled too.
  const relabelAlso = new Set([...(record?.kept || []), ...(record?.restored || [])].map((k) => k.path));
  // Plan every change and run the encoded-data guard on every file first, so a refusal writes nothing.
  const pending = [];
  for (const rel of walk(root, root, []).sort()) {
    if (rel === RECORD || !TEXT.test(rel)) continue;
    const raw = fs.readFileSync(path.join(root, rel));
    const text = raw.toString('utf8');
    const hits = detectors.flatMap((re) => [...text.matchAll(re)]);
    if (!hits.length) continue;
    if (hits.some((m) => insideEncodedRun(text, m.index, m.index + m[0].length))) {
      throw new Error(`A private name sits inside encoded data in ${rel}. Remove it from the source; nothing was published.`);
    }
    let { text: out, counts } = redactText(text, rules);
    if (out !== text && relabelAlso.has(rel)) {
      const again = relabelText(out);
      out = again.text;
      for (const [id, n] of Object.entries(again.counts)) counts[id] = (counts[id] || 0) + n;
    }
    if (out !== text) pending.push({ rel, raw, out: Buffer.from(out, 'utf8'), counts });
  }
  // Pixels cannot be rewritten like text, so a listed image is swapped for its reviewed copy, and only while the
  // staged image is still the exact file that was reviewed and the copy is the exact file that was approved.
  for (const img of priv.image_redactions || []) {
    if (!privateDir) throw new Error('Image redactions need the folder of the private name list. Nothing was published.');
    const target = path.join(root, img.path);
    if (!fs.existsSync(target)) throw new Error(`An image listed for redaction is not in the stage: ${img.path}. Nothing was published.`);
    const raw = fs.readFileSync(target);
    if (sha256(raw) !== img.before_sha256) throw new Error(`The image ${img.path} changed after its redaction was reviewed. Review it again; nothing was published.`);
    const out = fs.readFileSync(path.join(privateDir, img.replacement));
    if (sha256(out) !== img.published_sha256) throw new Error(`The reviewed copy of ${img.path} does not match its recorded hash. Nothing was published.`);
    pending.push({ rel: img.path, raw, out, counts: { 'image-region': img.regions || 1 } });
  }
  const redacted = [];
  for (const { rel, raw, out, counts } of pending) {
    fs.writeFileSync(path.join(root, rel), out);
    redacted.push({ path: rel, before_sha256: sha256(raw), published_sha256: sha256(out), replacements: counts });
  }
  if (!redacted.length || !record) return redacted;
  // Reconcile the record so every published hash it states is the final one.
  const byPath = new Map(redacted.map((r) => [r.path, r]));
  for (const entry of [...record.files, ...record.rebound, ...record.restored]) {
    const r = byPath.get(entry.path);
    if (r) Object.assign(entry, { published_sha256: r.published_sha256, private_names_removed: true });
  }
  // A kept file was byte-identical to its source. One that carried a private name no longer is, so it moves here.
  for (const k of record.kept) {
    const r = byPath.get(k.path);
    if (r) Object.assign(r, { cited_by: k.cited_by, previously_kept_because: k.reason });
  }
  record.kept = record.kept.filter((k) => !byPath.has(k.path));
  for (const r of record.restored) if (byPath.has(r.path)) byPath.get(r.path).cited_by = r.cited_by;
  record.note = record.note
    .replace('Nothing else changed. ', 'Apart from the private-name redaction described under private_redaction, nothing else changed. ')
    .replace('is byte-identical to the source, so frozen receipts verify against this tree;',
      'is byte-identical to the source, so frozen receipts verify against this tree, except the files listed under redacted;');
  record.private_redaction = {
    note: 'Internal names of the build environment and of a private-preview service are replaced with neutral wording '
      + "(for example 'our test subscription', 'build checks' and 'service-internal') in every published text file, "
      + 'including the publishing tools and files that build receipts cite by hash. Each such file is listed under '
      + 'redacted with its SHA-256 before and after this pass; a receipt that cites the before value refers to the same '
      + 'file with only those names changed. A file that had been kept byte-identical for such a receipt is no longer '
      + 'byte-identical once a private name is removed, so its build-history names are relabelled as well. A page '
      + 'screenshot that showed such a name is published with the name painted over and is listed under redacted too.',
    rules: [...new Set(redacted.flatMap((r) => Object.keys(r.replacements)))].sort(),
  };
  record.redacted = redacted;
  fs.writeFileSync(path.join(root, RECORD), JSON.stringify(record, null, 2) + '\n');
  return redacted;
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const stage = process.argv[2];
  if (!stage || !fs.existsSync(stage)) { console.error('Usage: node scripts/relabel_publish.mjs <stage> [--source <repo>] [--private <file>]'); process.exit(2); }
  const at = process.argv.indexOf('--source');
  const pat = process.argv.indexOf('--private');
  const privateFile = pat > 0 ? path.resolve(process.argv[pat + 1])
    : path.join(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), PRIVATE_CONFIG);
  if (pat > 0 && !fs.existsSync(privateFile)) { console.error('The private name file given with --private does not exist.'); process.exit(2); }
  const priv = fs.existsSync(privateFile) ? JSON.parse(fs.readFileSync(privateFile, 'utf8')) : null;
  const { changed, renamed, restored, rebound, record } = relabelStage(path.resolve(stage), at > 0 ? path.resolve(process.argv[at + 1]) : null);
  const redacted = priv ? redactPrivateStage(path.resolve(stage), priv, record, path.dirname(privateFile)) : [];
  const total = changed.reduce((n, f) => n + Object.values(f.replacements).reduce((a, b) => a + b, 0), 0);
  console.log(`Relabelled ${total} occurrences in ${changed.length} files; kept ${record.kept.length} cited files byte-identical; `
    + `renamed ${renamed.length}; restored ${restored.length} cited files to their committed bytes; `
    + `${rebound.length} cited customer guides published cleaned (rebound); `
    + `${priv ? `removed private names from ${redacted.length} files` : 'no private name list found'}; record: ${RECORD}`);
}
