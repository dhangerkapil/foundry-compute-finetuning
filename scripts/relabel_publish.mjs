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
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';
import { AGREEMENT_TESTS, agreementTest, citationIndex, citedBy, digests, freezable, hashBound } from './scan_publish.mjs';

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
  return { changed, kept, renamed, restored, rebound };
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const stage = process.argv[2];
  if (!stage || !fs.existsSync(stage)) { console.error('Usage: node scripts/relabel_publish.mjs <stage>'); process.exit(2); }
  const at = process.argv.indexOf('--source');
  const { changed, kept, renamed, restored, rebound } = relabelStage(path.resolve(stage), at > 0 ? path.resolve(process.argv[at + 1]) : null);
  const total = changed.reduce((n, f) => n + Object.values(f.replacements).reduce((a, b) => a + b, 0), 0);
  console.log(`Relabelled ${total} occurrences in ${changed.length} files; kept ${kept.length} cited files byte-identical; `
    + `renamed ${renamed.length}; restored ${restored.length} cited files to their committed bytes; `
    + `${rebound.length} cited customer guides published cleaned (rebound); record: ${RECORD}`);
}
