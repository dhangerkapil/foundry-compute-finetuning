// Recorded neutral relabel for the published GitHub copy.
// Usage: node scripts/relabel_publish.mjs <stage>
// The build used an internal coordination tool, two AI review agents and a named owner. Their names
// and internal build-note paths are build history, not workshop content. This pass replaces them with
// neutral labels in every text file of the publish stage and writes PUBLISHED-COPY.json, which lists
// each changed file with its source SHA-256 (the value evidence manifests bind) and its published
// SHA-256, so every receipt stays verifiable. Replacements are identifier-safe and applied the same way
// in code and tests, so behaviour is unchanged. Nothing else in a file changes.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { HASH_BOUND, hashBound } from './scan_publish.mjs';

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

export function relabelText(text) {
  const counts = {};
  let out = text;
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

function relabelStage(root) {
  const changed = [];
  for (const rel of walk(root, root, []).sort()) {
    if (rel === RECORD || KEEP.test(rel) || !TEXT.test(rel)) continue;
    const file = path.join(root, rel);
    const raw = fs.readFileSync(file);
    // Archived originals whose exact bytes are evidence stay byte-identical.
    if (hashBound(rel, raw)) continue;
    const { text, counts } = relabelText(raw.toString('utf8'));
    if (!Object.keys(counts).length) continue;
    const out = Buffer.from(text, 'utf8');
    fs.writeFileSync(file, out);
    changed.push({ path: rel, source_sha256: sha256(raw), published_sha256: sha256(out), replacements: counts });
  }
  const record = {
    kind: 'published_copy_neutral_relabel',
    note: 'The build was coordinated by an internal tool and reviewed by two AI agents. In this published copy their names, '
      + "the build owner's name and the paths of unpublished build notes are replaced with neutral labels: "
      + 'BuildCoordinator or coordinator for the coordination tool, Agent-A and Agent-B (agent_a, agent_b in code) for the two review agents, '
      + "'the workshop owner' for the build owner, and '(not published)' for internal build-note paths. "
      + 'Nothing else changed. Evidence manifests bind source_sha256; compare it with the value here to verify a receipt.',
    labels: [...new Map(RULES.map((r) => [r.id + r.to, { rule: r.id, label: r.to }])).values()],
    files: changed,
  };
  fs.writeFileSync(path.join(root, RECORD), JSON.stringify(record, null, 2) + '\n');
  return changed;
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const stage = process.argv[2];
  if (!stage || !fs.existsSync(stage)) { console.error('Usage: node scripts/relabel_publish.mjs <stage>'); process.exit(2); }
  const changed = relabelStage(path.resolve(stage));
  const total = changed.reduce((n, f) => n + Object.values(f.replacements).reduce((a, b) => a + b, 0), 0);
  console.log(`Relabelled ${total} occurrences in ${changed.length} files; record: ${RECORD}`);
}
