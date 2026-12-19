// Fail-closed confidentiality scan for a publishable tree (the customer export or the site build).
// Usage: node scripts/scan_publish.mjs <root> [--extra-terms <file>] [--private <file>]
//        node scripts/scan_publish.mjs --self-test
// Exit 1 on any finding. Optional private terms (tenant names, account names) can be supplied
// in a git-ignored file, one per line, so the terms themselves are never published.
// Build-environment names and private-preview names are read from internal/publish-private.json (or --private).
// internal/ is never exported, so this published scanner names none of them; without that file (a published
// copy and its CI) those rules are absent, and the self-test exercises them with synthetic names.
// Diagnostics never print a matched secret, ID or private term: only its rule, place and a short fingerprint.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import crypto from 'node:crypto';
import { fileURLToPath, pathToFileURL } from 'node:url';

const SKIP_DIRS = new Set(['.git', 'node_modules', '.docusaurus', '.venv']);
const BINARY = /\.(png|jpe?g|gif|ico|woff2?|ttf|eot|pdf|parquet|pkl|bin)$/i;
// Archives the scanner cannot open are refused rather than skipped.
const UNSCANNABLE_ARCHIVE = /\.(xz|zip|tar|7z|bz2|tgz)$/i;
const MAX_GUNZIP_BYTES = 256 * 1024 * 1024;
const escape = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// Credential key names; the key may be quoted (JSON, YAML, Python dicts) and the value may sit
// behind an escaped quote (JSON embedded in a notebook or a JSON string).
const SECRET_KEYS = 'SharedAccessKey|client_secret|clientSecret|api[_-]?key|apiKey|access[_-]?key|secret[_-]?key|access_token|refresh_token|password|passwd';
const Q = `(?:\\\\{0,3}["'])?`;

// The private name list. Only the build repository has it; see the header.
export const PRIVATE_CONFIG = 'internal/publish-private.json';
const NEVER = /(?!)/;
export function loadPrivate(file) {
  const candidate = file || path.join(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), PRIVATE_CONFIG);
  if (!fs.existsSync(candidate)) {
    if (file) throw new Error(`Private name file not found: ${file}`);
    return null;
  }
  return JSON.parse(fs.readFileSync(candidate, 'utf8'));
}
const withGlobal = (flags) => (flags || 'g').includes('g') ? (flags || 'g') : `${flags}g`;
// Build-environment names: with --private (the GitHub publish, whose stage is redacted first) they are flagged in
// every file; otherwise only on customer pages (CUSTOMER_PAGE), as other callers expect.
function privateRules(priv, envEverywhere = false) {
  if (!priv?.scan) return [];
  const rules = (priv.scan.internal_env || []).map((r) => ({ id: 'internal-env', re: new RegExp(r.pattern, withGlobal(r.flags)), everywhere: envEverywhere }));
  if (priv.scan.rle_private) rules.push({ id: 'rle-private', re: new RegExp(priv.scan.rle_private, 'gi') });
  return rules;
}

function buildRules(extraTerms, priv = null, { envEverywhere = false } = {}) {
  const rules = [
    { id: 'guid', re: /\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b/gi },
    { id: 'tenant-domain', re: /[a-z0-9-]+\.onmicrosoft\.com/gi },
    { id: 'email', re: /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g },
    { id: 'private-key', re: /-----BEGIN [A-Z ]*PRIVATE KEY-----/g },
    // A key body after the header is never a fixture, however it is wrapped: PEM lines, escaped
    // newlines, or base64 split across quoted string rows (see keyBodyAfter).
    { id: 'private-key-body', re: /-----BEGIN [A-Z ]*PRIVATE KEY-----/g },
    { id: 'github-token', re: /\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b/g },
    { id: 'azure-storage-key', re: /AccountKey=[A-Za-z0-9+/=]{40,}/g },
    { id: 'connection-secret', re: new RegExp(`\\b(?:${SECRET_KEYS})${Q}\\s*[:=]\\s*${Q}[A-Za-z0-9+/_\\-.~]{24,}`, 'gi') },
    { id: 'jwt', re: /\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}/g },
    { id: 'openai-style-key', re: /\bsk-[A-Za-z0-9]{32,}\b/g },
    { id: 'foundry-endpoint', re: /https:\/\/[a-z0-9-]+\.(?:openai\.azure\.com|cognitiveservices\.azure\.com|services\.ai\.azure\.com)/gi },
    { id: 'internal-name', re: /\b(?:AgentBus|CLAUDE\.md|AGENTS\.md|\.mcp\.json|Codex|Claude|Kapil)\b/gi },
    { id: 'internal-file', re: /\bdocs\/(?:PLAN|ROUND3-SPEC|WORKFLOW_AUTH_PLAN)\.md\b|\bdocs\/T\d+[-_][A-Za-z0-9-]+\.md\b|FRESH-EYES\.md/g },
    // Build-environment names (internal-env) and private-preview material (rle-private) come from the private
    // name list, never from this source. Tenant and account names stay in the git-ignored terms file.
    ...privateRules(priv, envEverywhere),
    ...extraTerms.map((t) => ({ id: 'private-term', re: new RegExp(`\\b${escape(t)}\\b`, 'gi') })),
  ];
  // Private-preview artefacts are blocked by file and folder name too, not only by content.
  rules.rlePath = priv?.scan?.rle_private_path ? new RegExp(priv.scan.rle_private_path, 'i') : NEVER;
  return rules;
}

// Rules whose matched text is safe to print (names of internal files and tools, never values). Private names
// (internal-env, rle-private, private-term) are never printed.
const PRINTABLE = new Set(['internal-name', 'internal-file', 'internal-path', 'forbidden-file', 'unscannable-archive', 'unreadable-archive']);
// Pages a customer reads: the guides, the participant notebooks, the setup and harness READMEs, authored site pages, and a site
// build's HTML and search index. Evidence keeps its recorded wording (much of it is hash-bound).
export const CUSTOMER_PAGE = /^(?:(?:docs|labs)\/.+\.md|labs\/.+\.ipynb|README\.md|setup\/README\.md|harness\/README\.md|site\/content\/.+\.md)$|^(?!evidence\/).*\.html$|(?:^|\/)search-index[^/]*\.json$/i;

// Placeholders and public addresses that are safe in docs.
const ALLOWED = [
  /^00000000-0000-0000-0000-000000000000$/,
  /@users\.noreply\.github\.com$/i,
  /^git@github\.com$/i,
  /@(?:[a-z0-9-]+\.)*example(?:\.(?:com|org|net|co\.uk))?$/i,
  /@(?:[a-z0-9-]+\.)*(?:test|invalid)$/i,
  /^noreply@/i,
];

// Unit-test fixtures (files under a tests/ folder) may use reserved placeholder values only:
// placeholder Foundry hosts, user:pass@ URL fixtures on placeholder or public hosts, a one-letter
// test mailbox and a repeating-digit GUID. No private-key header is ever allowed: key-detection
// tests assemble the header at runtime, so any literal header is flagged wherever it sits.
const TEST_PATH = /(^|\/)tests\//;
const PLACEHOLDER_HOST = '(?:example|sample|test|test-account|second|account-a|account-b)';
const TEST_FIXTURES = {
  'foundry-endpoint': new RegExp(`^https://${PLACEHOLDER_HOST}\\.`, 'i'),
  email: new RegExp(`^(?::?pass@(?:${PLACEHOLDER_HOST}\\.|management\\.azure\\.com$)|[a-z]@gmail\\.com$|admin@private\\.onmicrosoft\\.com$)`, 'i'),
  'tenant-domain': /^private\.onmicrosoft\.com$/i,
  guid: new RegExp(`^${['11111111', '2222', '3333', '4444', '555555555555'].join('-')}$`),
};
// Free text in service error messages and eval-group names that labels a per-call or per-job ID.
const ID_LABEL = /(?:request ID|validation runs for)\s*$/i;
// A built site's script bundles carry library code with minifier-generated names (`function ZQ9(n,t)`, `ZQ9(a,b)`).
// There, a build-environment name used as a function name or call is not the name; text in a bundle is still checked.
const SITE_BUNDLE = /^assets\/js\/[^/]+\.js$/;
const minifiedName = (rel, line, m) => SITE_BUNDLE.test(rel) && line[m.index + m[0].length] === '(';

// The settled copyright line (O24) may name its holder in LICENSE only.
const LINE_EXCEPTIONS = [
  { rel: /^LICENSE$/, id: 'internal-name', line: /^Copyright \(c\) 2026 Kapil Dhanger$/ },
];

// Archived original sources whose exact bytes are evidence: the reconciliation code and its receipts
// check their SHA-256, so they cannot be relabelled. Only these exact bytes may keep build-tool names
// (internal-name only); any other content at these paths is scanned normally.
export const HASH_BOUND = {
  'evidence/round2/reconciliation/infer-before-pacing-fix.py': 'e6874fe968b22ad4d42fee77f4ec78d3e0690a66d42f8e124731c36305e5cd1b',
  'evidence/round2/reconciliation/J664-b-code-r1-medium-4096/infer-after.py': '0465e1cc9392c0bd7c38e2327c3830e03ba827c9dcd5ebaeac94184c3dbdd212',
};
const staticBound = (rel, buf) => HASH_BOUND[rel] !== undefined
  && crypto.createHash('sha256').update(buf).digest('hex') === HASH_BOUND[rel];

// Frozen evidence binds files by SHA-256 or by git blob SHA-1. A file whose exact digest is cited by
// another file in the same tree is evidence and stays byte-identical. The scanner rebuilds this index
// from the tree it scans, so the exception never depends on the relabel record.
export const CITATION_RECORD = 'PUBLISHED-COPY.json';
const HEX_TOKEN = /\b(?:[0-9a-f]{64}|[0-9a-f]{40})\b/g;
const CITABLE = /\.(md|mdx|txt|json|jsonl|py|ps1|sh|ipynb|html|csv|yml|yaml|toml|cfg|ini|js|mjs|ts|tsx|css)(\.gz)?$/i;
export const digests = (buf) => ({
  sha256: crypto.createHash('sha256').update(buf).digest('hex'),
  blob: crypto.createHash('sha1').update(Buffer.concat([Buffer.from(`blob ${buf.length}\0`), buf])).digest('hex'),
});
export function citationIndex(root) {
  const index = new Map();
  const visit = (dir) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      if (SKIP_DIRS.has(entry.name) || entry.name === 'build') continue;
      const full = path.join(dir, entry.name);
      const rel = path.relative(root, full).split(path.sep).join('/');
      if (entry.isDirectory()) { visit(full); continue; }
      if (rel === CITATION_RECORD || !CITABLE.test(rel)) continue;
      let buf = fs.readFileSync(full);
      if (/\.gz$/i.test(rel)) { try { buf = zlib.gunzipSync(buf, { maxOutputLength: MAX_GUNZIP_BYTES }); } catch { continue; } }
      for (const m of buf.toString('latin1').matchAll(HEX_TOKEN)) {
        if (!index.has(m[0])) index.set(m[0], new Set());
        index.get(m[0]).add(rel);
      }
    }
  };
  visit(root);
  return index;
}
export function citedBy(rel, buf, index) {
  if (!index) return [];
  const d = digests(buf);
  const by = new Set([...(index.get(d.sha256) || []), ...(index.get(d.blob) || [])]);
  by.delete(rel);
  return [...by].sort();
}
// Customer guides (Markdown under docs/ and labs/, and the root README) always publish in their cleaned,
// relabelled form, even when a build-time receipt cites their committed bytes: a reader follows their
// links and reads their words. The relabel record keeps the committed and published SHA-256 of each one,
// so the receipt binding is still checkable. Exception: a Markdown file that lab code reads as a model
// input and binds by hash (listed with the reason) stays byte-identical, like evidence.
export const GUIDE = /^(?:(?:docs|labs)\/.+|README)\.md$/i;
export const BOUND_INPUTS = {
  'labs/lab03d_claims/appetite-guideline.md': 'model input: labs/lab03d_claims/appetite.py reads it and the Lab 3D manifests bind its SHA-256',
};
// Code/evidence agreement: uncited code that must keep its exact bytes for hash-cited evidence to verify.
// A test that asserts the exact launch identity (CLI path, agent name) of hash-cited code would fail once
// relabelled, and a documented rebuild step must reproduce a hash-cited output byte for byte. Only these
// exact files, pinned to their committed SHA-256, keep their names, each with its reason; any edit changes
// the hash and the publisher refuses until re-listed.
export const AGREEMENT_TESTS = {
  'labs/round2/tests/test_worker_launch.py': {
    sha256: '6eae09350bfd334d49e0a655d407143a562bd6d3d12aed36981b5b84b0329b6d',
    reason: 'tests hash-cited labs/round2/worker_launch.py, whose exact job identity (CLI path, --as agent) it asserts',
  },
  'labs/round2/scoped_report.py': {
    sha256: '7227b88d215758db39f3f5e41caa660f766cce64ebc74a87eb64a84c90ecdf45',
    reason: 'the documented Lab 1 and Lab 2 rebuild step runs it to reproduce hash-cited evidence/round2/scorecard.md byte for byte; '
      + 'its only names are build-plan link targets that the frozen scorecard carries too',
  },
};
export const agreementTest = (rel, buf) => AGREEMENT_TESTS[rel] !== undefined
  && crypto.createHash('sha256').update(buf).digest('hex') === AGREEMENT_TESTS[rel].sha256;
export const freezable = (rel) => !GUIDE.test(rel) || BOUND_INPUTS[rel] !== undefined;
export const hashBound = (rel, buf, index) => staticBound(rel, buf) || (freezable(rel) && citedBy(rel, buf, index).length > 0);

// File and folder names are part of the published copy too. Underscores, dots and hyphens separate words.
const INTERNAL_PATH = /(^|[/._-])(agentbus|codex|claude|kapil)([/._-]|$)/i;

function redact(id, value) {
  if (PRINTABLE.has(id)) return value.length > 80 ? `${value.slice(0, 77)}...` : value;
  return `[redacted ${value.length} chars, sha256:${crypto.createHash('sha256').update(value).digest('hex').slice(0, 10)}]`;
}

// GUID-shaped values are allowed only as the value of a request or response correlation key, or of a
// per-call operation key. They are per-call service IDs, not tenant or subscription IDs, and the evidence
// hashes bind them. meterId and offeringId are public Azure Retail Prices and model-catalog identifiers.
const CORRELATION_KEY = /(?:request_id|response_id|requestId|responseId|x-request-id|apim-request-id|x-ms-request-id|operation_id|operationId|activityId|etag|meterId|offeringId)\\{0,3}["']?\s*[:=]\s*(?:\\{0,3}["'])*(?:chatcmpl-)?$/i;
// Service object IDs that embed a GUID after a fixed type prefix (chat completions, Foundry graders).
const SERVICE_OBJECT_PREFIX = /(?:\bchatcmpl-|\bgrader-[0-9a-f]+-)$/i;

// Rules that must see across line breaks (a pretty-printed key and value on separate lines).
// rle-private is whole-text so a Markdown soft wrap inside a command cannot split it.
const WHOLE_TEXT = new Set(['connection-secret', 'private-key-body', 'rle-private']);

// Joins what follows a private-key header with string and line wrapping removed (quotes, commas,
// plus signs, brackets, whitespace, escaped newlines) and reports whether 40 or more base64 characters
// follow. Comment lines and trailing comments (#, //, --, ;) between rows are dropped first.
const KEY_WRAPPING = /\\[rn]|[\s"'`+,()[\]]/g;
const KEY_COMMENTS = /(?:^|[ \t])(?:#|\/\/|--(?!---)|;).*$/gm;
export function keyBodyAfter(text, end) {
  let tail = text.slice(end, end + 8192);
  const stop = tail.indexOf('-----END');
  if (stop >= 0) tail = tail.slice(0, stop);
  tail = tail.replace(/\\n/g, '\n').replace(KEY_COMMENTS, '');
  return /^[A-Za-z0-9+/]{40,}/.test(tail.replace(KEY_WRAPPING, ''));
}

// Decoded JSON text for notebooks and JSON evidence, so a command split across notebook
// source-array entries, or escaped inside a JSON string (\n), is seen as the reader sees it.
// String arrays are joined with no separator, the way Jupyter joins a cell's source, and each
// entry is also kept on its own line, so a neighbouring entry cannot erase a word boundary.
const JSON_TEXT = /\.(ipynb|json|jsonl)$/i;
function jsonStrings(value, out) {
  if (typeof value === 'string') out.push(value);
  else if (Array.isArray(value)) {
    if (value.length && value.every((v) => typeof v === 'string')) out.push(value.join(''), ...value);
    else for (const v of value) jsonStrings(v, out);
  } else if (value && typeof value === 'object') for (const [k, v] of Object.entries(value)) { out.push(k); jsonStrings(v, out); }
  return out;
}
export function decodedJsonText(rel, text) {
  if (!JSON_TEXT.test(rel)) return null;
  const docs = [];
  try { docs.push(JSON.parse(text)); } catch {
    for (const line of text.split(/\r?\n/)) { try { if (line.trim()) docs.push(JSON.parse(line)); } catch { /* raw scan still applies */ } }
  }
  return docs.length ? docs.map((d) => jsonStrings(d, []).join('\n')).join('\n') : null;
}

export function scanText(rel, text, rules, findings) {
  for (const rule of rules) {
    if (!WHOLE_TEXT.has(rule.id)) continue;
    for (const m of text.matchAll(rule.re)) {
      if (rule.id === 'private-key-body' && !keyBodyAfter(text, m.index + m[0].length)) continue;
      const line = text.slice(0, m.index).split('\n').length;
      findings.push({ rel, line, id: rule.id, match: redact(rule.id, m[0]) });
    }
  }
  const decoded = decodedJsonText(rel, text);
  const rle = decoded && rules.find((r) => r.id === 'rle-private');
  if (rle) for (const m of decoded.matchAll(rle.re)) findings.push({ rel, line: 0, id: 'rle-private', match: redact('rle-private', m[0]) });
  text.split(/\r?\n/).forEach((line, i) => {
    for (const rule of rules) {
      if (WHOLE_TEXT.has(rule.id)) continue;
      if (rule.id === 'internal-env' && !rule.everywhere && !CUSTOMER_PAGE.test(rel)) continue;
      if (rule.id === 'internal-name' && /^scripts\/(scan_publish\.mjs|relabel_publish\.mjs|customer_copy\.py|validate_customer_copy\.py|publish-site-repo\.ps1|tests\/test_(customer_copy|validate_customer_copy)\.py)$/.test(rel)) continue;
      if (rule.id === 'internal-file' && /^(scripts\/(scan_publish\.mjs|customer_copy\.py|validate_customer_copy\.py|tests\/test_(customer_copy|validate_customer_copy)\.py)|site\/scripts\/prepare-docs\.mjs)$/.test(rel)) continue;
      if (LINE_EXCEPTIONS.some((x) => x.id === rule.id && x.rel.test(rel) && x.line.test(line.trim()))) continue;
      for (const m of line.matchAll(rule.re)) {
        if (ALLOWED.some((a) => a.test(m[0]))) continue;
        if (rule.id === 'internal-env' && minifiedName(rel, line, m)) continue;
        if (TEST_PATH.test(rel) && TEST_FIXTURES[rule.id]?.test(m[0])) continue;
        if (rule.id === 'guid' && ID_LABEL.test(line.slice(0, m.index))) continue;
        if (rule.id === 'guid' && (CORRELATION_KEY.test(line.slice(0, m.index)) || SERVICE_OBJECT_PREFIX.test(line.slice(0, m.index)))) continue;
        findings.push({ rel, line: i + 1, id: rule.id, match: redact(rule.id, m[0]) });
      }
    }
  });
}

export function scanFile(rel, buf, rules, findings, ctx = {}) {
  const name = rel.split('/').pop();
  if (/^(\.agents|\.claude|\.codex|\.vscode)(\/|$)/.test(rel) || ['AGENTS.md', 'CLAUDE.md', '.mcp.json', '.env'].includes(rel)) {
    findings.push({ rel, line: 0, id: 'forbidden-file', match: rel });
    return;
  }
  // Path rules also run on the logical name inside a .gz (a manifest name inside name.gz).
  if (INTERNAL_PATH.test(rel)) findings.push({ rel, line: 0, id: 'internal-path', match: rel });
  if ((rules.rlePath || NEVER).test(rel)) findings.push({ rel, line: 0, id: 'rle-private', match: redact('rle-private', rel) });
  if (/\.gz$/i.test(name)) {
    let inner;
    try { inner = zlib.gunzipSync(buf, { maxOutputLength: MAX_GUNZIP_BYTES }); } catch (e) {
      findings.push({ rel, line: 0, id: 'unreadable-archive', match: String(e.code || e.message).slice(0, 60) });
      return;
    }
    const exempt = ctx.exempt || (ctx.published && freezable(rel) && (citedBy(rel, buf, ctx.index).length > 0 || citedBy(rel, inner, ctx.index).length > 0));
    scanFile(rel.replace(/\.gz$/i, ''), inner, rules, findings.__wrap ? findings : wrapFor(rel, findings), { ...ctx, exempt });
    return;
  }
  if (UNSCANNABLE_ARCHIVE.test(name)) { findings.push({ rel, line: 0, id: 'unscannable-archive', match: name }); return; }
  if (BINARY.test(name)) return;
  // Exceptions apply only to a published copy (a tree with the relabel record), never to the site build.
  if (ctx.exempt || staticBound(rel, buf) || (ctx.published && (hashBound(rel, buf, ctx.index) || agreementTest(rel, buf)))) {
    const kept = [];
    scanText(rel, buf.toString('utf8'), rules, kept);
    // A hash-bound customer page (a notebook cited by a receipt) still fails on a build-environment name.
    for (const f of kept) if (f.id !== 'internal-name' && f.id !== 'internal-file') findings.push(f);
    return;
  }
  scanText(rel, buf.toString('utf8'), rules, findings);
}

// Findings inside a .gz are reported against the archive path.
function wrapFor(archiveRel, findings) {
  const proxy = [];
  proxy.__wrap = true;
  proxy.push = (f) => findings.push({ ...f, rel: `${archiveRel}!${f.rel.split('/').pop()}` });
  return proxy;
}

function walk(root, dir, rules, findings, ctx) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (SKIP_DIRS.has(entry.name)) continue;
    const full = path.join(dir, entry.name);
    const rel = path.relative(root, full).split(path.sep).join('/');
    if (entry.isDirectory()) { walk(root, full, rules, findings, ctx); continue; }
    scanFile(rel, fs.readFileSync(full), rules, findings, ctx);
  }
}

function selfTest() {
  // Synthetic values only; nothing here is a live credential.
  const fake = 'A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8S9t0U1v2W3x4';
  const ghTok = `ghp_${'Z9y8X7w6V5u4T3s2R1q0P9o8N7m6L5k4J3'}`;
  // Random-looking base64 shaped like a key body; not a key.
  const keyBody = 'MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC' + fake;
  // Assembled at runtime so the export's tenant/subscription identifier check never sees a literal.
  const testGuid = ['1b2c3d4e', '0000', '4a5b', '8c9d', '0e1f2a3b4c5d'].join('-');
  const pemHeader = ['-----BEGIN', 'PRIVATE', 'KEY-----'].join(' ');
  const pemFooter = ['-----END', 'PRIVATE', 'KEY-----'].join(' ');
  const azureHost = ['openai', 'azure', 'com'].join('.');
  // Synthetic private names. The real build-environment and private-preview names live only in
  // internal/publish-private.json, which is never published, so these cases use stand-ins.
  const TEST_PRIVATE = {
    scan: {
      internal_env: [{ pattern: '\\bZQ9\\b', flags: 'g' }, { pattern: '\\bqa-sandbox\\b', flags: 'gi' }],
      rle_private: '\\bpreview\\.cfg\\b|\\bquokka-recipes\\b|\\bzzcli\\s+lab\\s+(?:alpha|beta|gamma)\\b|\\bQuokka\\b',
      rle_private_path: '(^|/)preview\\.cfg$|quokka-recipes|(^|[/._-])quokka([/._-]|$)',
    },
  };
  const SYNTHETIC = /zq9|qa-sandbox|quokka|preview\.cfg|zzcli/i;
  const rules = buildRules(['contosoprivate'], TEST_PRIVATE, { envEverywhere: true });
  const pageRules = buildRules(['contosoprivate'], TEST_PRIVATE);
  const cases = [
    { name: 'build environment name in a guide flagged', rel: 'docs/labs/lab01.md', text: 'Run 1 used the ZQ9 subscription.', want: 'internal-env' },
    { name: 'secondary tenant in an authored page flagged', rel: 'site/content/intro.md', text: 'Built in qa-sandbox tenant.', want: 'internal-env' },
    { name: 'build environment name in built HTML flagged', rel: 'docs/labs/lab01/index.html', text: '<p>our ZQ9 run</p>', want: 'internal-env' },
    { name: 'build environment name in a participant notebook flagged', rel: 'labs/lab01/lab01_extraction.ipynb', text: '"source": ["The ZQ9 base route"]', want: 'internal-env' },
    { name: 'mixed-case secondary tenant in a guide flagged', rel: 'docs/labs/a.md', text: 'Run 1 used the QA-Sandbox subscription.', want: 'internal-env' },
    { name: 'build environment name in evidence flagged', rel: 'evidence/lab01/run.json', text: '{"env": "ZQ9 portal estimate"}', want: 'internal-env' },
    { name: 'build environment name in code flagged', rel: 'labs/round3/x.py', text: '"""Provision the ZQ9 account."""', want: 'internal-env' },
    { name: 'without --private, evidence is checked on customer pages only', rel: 'evidence/lab01/run.json', text: '{"env": "ZQ9 portal estimate"}', page: true, want: null },
    { name: 'without --private, a guide is still checked', rel: 'docs/labs/lab01.md', text: 'Run 1 used the ZQ9 subscription.', page: true, want: 'internal-env' },
    { name: 'lower-case token as a drawing id is not a name', rel: 'docs/images/diagrams/a.drawio', text: '<mxCell id="zq9" value=""/>', want: null },
    { name: 'token inside an identifier is not a name', rel: 'docs/labs/lab01.md', text: 'See run-zq9a1 and 0xZQ9F.', want: null },
    { name: 'minified function name in a site bundle is not a name', rel: 'assets/js/1294.ad929602.js', text: 'function ZQ9(n,t){return n}z.Ke=function(n,t){return ZQ9(this.a,n)};', want: null },
    { name: 'build environment name in site bundle text still flagged', rel: 'assets/js/1294.ad929602.js', text: 'children:"Run 1 used the ZQ9 subscription."', want: 'internal-env' },
    { name: 'call-like name outside a site bundle still flagged', rel: 'labs/round3/x.py', text: 'account = ZQ9(region)', want: 'internal-env' },
    { name: 'preview manifest name in a guide flagged', rel: 'docs/labs/rle-preview.md', text: 'Edit the preview.cfg file.', want: 'rle-private' },
    { name: 'preview recipes repo in code flagged', rel: 'labs/rle01/fsi_desk/x.py', text: '# from microsoft-foundry/quokka-recipes', want: 'rle-private' },
    { name: 'preview CLI verb in evidence flagged', rel: 'evidence/v2/rle/run.json', text: '{"cmd": "zzcli lab alpha --suffix x"}', want: 'rle-private' },
    { name: 'preview service name flagged', rel: 'docs/a.md', text: 'Built on Quokka.', want: 'rle-private' },
    { name: 'public CLI verbs kept', rel: 'docs/labs/rle-preview.md', text: 'Run zzcli lab init and zzcli lab publish.', want: null },
    { name: 'preview manifest file name flagged', rel: 'labs/rle01/preview.cfg', text: 'max_concurrent_envs = 1\nport = 8000', want: 'rle-private' },
    { name: 'preview recipes directory name flagged', rel: 'vendor/quokka-recipes/README.md', text: 'x', want: 'rle-private' },
    { name: 'preview service name as a folder flagged', rel: 'tools/quokka/run.py', text: 'x', want: 'rle-private' },
    { name: 'service name inside a longer word is not a path hit', rel: 'docs/quokkas-notes.md', text: 'x', want: null },
    { name: 'wrapped preview command flagged', rel: 'docs/labs/rle-preview.md', text: 'Run zzcli lab\nalpha.', want: 'rle-private' },
    { name: 'wrapped preview command over an indent flagged', rel: 'docs/labs/rle-preview.md', text: 'Run zzcli\n  lab beta now.', want: 'rle-private' },
    { name: 'wrapped preview command over CRLF flagged', rel: 'docs/labs/rle-preview.md', text: 'Run zzcli\r\nlab gamma.', want: 'rle-private' },
    { name: 'preview command split across notebook source entries flagged', rel: 'labs/demo/demo.ipynb', text: JSON.stringify({ nbformat: 4, nbformat_minor: 5, metadata: {}, cells: [{ cell_type: 'markdown', metadata: {}, source: ['Run zzcli lab\n', 'alpha now.'] }] }), want: 'rle-private' },
    { name: 'preview command with an escaped newline in JSON flagged', rel: 'evidence/example.json', text: JSON.stringify({ command: 'zzcli lab\nalpha' }), want: 'rle-private' },
    { name: 'preview command with an escaped newline in JSONL flagged', rel: 'evidence/example.jsonl', text: `${JSON.stringify({ a: 1 })}\n${JSON.stringify({ cmd: 'zzcli\nlab beta' })}\n`, want: 'rle-private' },
    { name: 'gzipped notebook with a split preview command flagged', rel: 'labs/demo/demo.ipynb.gz', buf: zlib.gzipSync(Buffer.from(JSON.stringify({ cells: [{ source: ['zzcli lab\n', 'gamma'] }] }))), want: 'rle-private' },
    { name: 'gzipped JSON with an escaped preview command flagged', rel: 'evidence/x.json.gz', buf: zlib.gzipSync(Buffer.from(JSON.stringify({ c: 'zzcli lab\nalpha' }))), want: 'rle-private' },
    ...(() => {
      const prefix = { commands: ['help', 'zzcli lab\nalpha'] };
      const suffix = { commands: ['zzcli lab\nalpha', 'bet'] };
      const cases = [];
      for (const [label, doc] of [['prefix', prefix], ['suffix', suffix]]) {
        const json = JSON.stringify(doc);
        cases.push(
          { name: `preview command after a ${label} array neighbour in JSON flagged`, rel: 'evidence/a.json', text: json, want: 'rle-private' },
          { name: `preview command after a ${label} array neighbour in JSONL flagged`, rel: 'evidence/a.jsonl', text: `${json}\n`, want: 'rle-private' },
          { name: `preview command after a ${label} array neighbour in gzipped JSON flagged`, rel: 'evidence/a.json.gz', buf: zlib.gzipSync(Buffer.from(json)), want: 'rle-private' },
          { name: `preview command after a ${label} array neighbour in gzipped JSONL flagged`, rel: 'evidence/a.jsonl.gz', buf: zlib.gzipSync(Buffer.from(`${json}\n`)), want: 'rle-private' },
        );
      }
      return cases;
    })(),
    { name: 'public CLI verbs in a notebook kept', rel: 'labs/demo/demo.ipynb', text: JSON.stringify({ cells: [{ source: ['zzcli lab\n', 'init'] }] }), want: null },
    { name: 'quoted JSON api_key', rel: 'a.json', text: `{"api_key": "${fake}"}`, want: 'connection-secret' },
    { name: 'quoted JSON client_secret', rel: 'a.json', text: `{"client_secret":"${fake}"}`, want: 'connection-secret' },
    { name: 'escaped JSON in notebook', rel: 'a.ipynb', text: `"source": ["cfg = \\"{\\\\\\"apiKey\\\\\\": \\\\\\"${fake}\\\\\\"}\\""]`, want: 'connection-secret' },
    { name: 'python dict key', rel: 'a.py', text: `cfg = {'password': '${fake}'}`, want: 'connection-secret' },
    { name: 'unquoted assignment', rel: 'a.env.example', text: `API_KEY=${fake}`, want: 'connection-secret' },
    { name: 'GitHub token', rel: 'a.md', text: `token ${ghTok}`, want: 'github-token' },
    { name: 'private term', rel: 'a.md', text: 'Built for ContosoPrivate.', want: 'private-term' },
    { name: 'gzip payload', rel: 'raw.json.gz', buf: zlib.gzipSync(Buffer.from(`{"api_key": "${fake}"}`)), want: 'connection-secret' },
    { name: 'gzipped preview manifest name flagged', rel: 'labs/a/preview.cfg.gz', buf: zlib.gzipSync(Buffer.from('max_concurrent_envs = 1')), want: 'rle-private' },
    { name: 'corrupt gzip', rel: 'bad.json.gz', buf: Buffer.from('not gzip'), want: 'unreadable-archive' },
    { name: 'zip refused', rel: 'pack.zip', buf: Buffer.from('PK'), want: 'unscannable-archive' },
    { name: 'LICENSE holder allowed', rel: 'LICENSE', text: 'Copyright (c) 2026 Kapil Dhanger', want: null },
    { name: 'holder elsewhere flagged', rel: 'README.md', text: 'Copyright (c) 2026 Kapil Dhanger', want: 'internal-name' },
    { name: 'token counts are not secrets', rel: 'a.json', text: '{"total_tokens": 123456, "max_tokens": 2048}', want: null },
    { name: 'pretty-printed api_key (LF)', rel: 'a.json', text: `{"api_key":\n  "${fake}"}`, want: 'connection-secret' },
    { name: 'pretty-printed client_secret (CRLF)', rel: 'a.json', text: `{\r\n  "client_secret"\r\n  :\r\n  "${fake}"\r\n}`, want: 'connection-secret' },
    { name: 'request_id GUID allowed', rel: 'run.jsonl', text: '{"request_id": "1b2c3d4e-0000-4a5b-8c9d-0e1f2a3b4c5d"}', want: null },
    { name: 'escaped response_id GUID allowed', rel: 'a.ipynb', text: '"{\\"response_id\\": \\"1b2c3d4e-0000-4a5b-8c9d-0e1f2a3b4c5d\\"}"', want: null },
    { name: 'placeholder endpoint in a test allowed', rel: 'harness/tests/test_x.py', text: `e = "https://example.${azureHost}"`, want: null },
    { name: 'placeholder endpoint outside tests flagged', rel: 'harness/x.py', text: `e = "https://example.${azureHost}"`, want: 'foundry-endpoint' },
    { name: 'real-looking endpoint in a test flagged', rel: 'harness/tests/test_x.py', text: `e = "https://contoso-ft-01.${azureHost}"`, want: 'foundry-endpoint' },
    { name: 'tenant GUID still flagged', rel: 'a.json', text: `{"tenant_id": "${testGuid}"}`, want: 'guid' },
    { name: 'chat completion ID allowed', rel: 'a.json', text: '{"id": "chatcmpl-1b2c3d4e-0000-4a5b-8c9d-0e1f2a3b4c5d"}', want: null },
    { name: 'escaped chatcmpl response_id allowed', rel: 'a.json', text: '"{\\"response_id\\": \\"chatcmpl-1b2c3d4e-0000-4a5b-8c9d-0e1f2a3b4c5d\\"}"', want: null },
    { name: 'public meterId allowed', rel: 'p.json', text: '"meterId": "1b2c3d4e-0000-4a5b-8c9d-0e1f2a3b4c5d"', want: null },
    { name: 'subscription GUID after prefix still flagged', rel: 'a.json', text: `{"id": "/subscriptions/${testGuid}"}`, want: 'guid' },
    { name: 'literal header in the fixture file flagged', rel: 'harness/tests/test_data.py', text: `    "${pemHeader}",`, want: 'private-key' },
    { name: 'runtime-assembled header fixture allowed', rel: 'harness/tests/test_data.py', text: `    "-----BEGIN " + "PRIVATE KEY-----",`, want: null },
    { name: 'key body after a comment row flagged', rel: 'harness/tests/test_data.py', text: `    "${pemHeader}",\n    # PEM body\n${(keyBody + keyBody).match(/.{1,32}/g).map((r) => `    "${r}",  # row`).join('\n')}\n    "${pemFooter}",\n`, want: 'private-key-body' },
    { name: 'header-only key in another test flagged', rel: 'harness/tests/test_other.py', text: `    "${pemHeader}",`, want: 'private-key' },
    { name: 'full PEM key under tests flagged', rel: 'harness/tests/fixtures/signing-key.pem', text: `${pemHeader}\n${keyBody}\n${keyBody}\n${pemFooter}\n`, want: 'private-key-body' },
    { name: 'escaped key string in fixture file flagged', rel: 'harness/tests/test_data.py', text: `    "${pemHeader}\\n${keyBody}\\n${pemFooter}",`, want: 'private-key-body' },
    { name: 'key body as 32-column Python string rows flagged', rel: 'harness/tests/test_data.py', text: `    "${pemHeader}",\n${(keyBody + keyBody).match(/.{1,32}/g).map((r) => `    "${r}",`).join('\n')}\n    "${pemFooter}",\n`, want: 'private-key-body' },
    { name: 'key body as concatenated rows flagged', rel: 'harness/tests/test_data.py', text: `KEY = ("${pemHeader}\\n"\n${(keyBody + keyBody).match(/.{1,32}/g).map((r) => `  "${r}\\n"`).join('\n')}\n)\n`, want: 'private-key-body' },
    { name: 'header-only literal followed by other cases still flagged', rel: 'harness/tests/test_data.py', text: `    "sk-" + "a" * 24,\n    "${pemHeader}",\n    '{"client_secret":"' + "x" * 24 + '"}',\n])\n`, want: 'private-key' },
    { name: 'bare GUID still flagged', rel: 'a.md', text: `Subscription ${testGuid}`, want: 'guid' },
    { name: 'other bytes at a hash-bound path flagged', rel: 'evidence/round2/reconciliation/infer-before-pacing-fix.py', text: 'Invoke live work through an AgentBus durable job.', want: 'internal-name' },
    { name: 'secret at a hash-bound path flagged', rel: 'evidence/round2/reconciliation/infer-before-pacing-fix.py', text: `{"api_key": "${fake}"}`, want: 'connection-secret' },
    { name: 'internal name in a file path flagged', rel: 'labs/lab00/tests/test_agentbus_gate.py', text: 'x = 1', want: 'internal-path' },
    { name: 'internal name as a folder flagged', rel: 'notes/Codex/readme.md', text: 'x', want: 'internal-path' },
    { name: 'name inside a longer word is not a path hit', rel: 'docs/claudette-notes.md', text: 'x', want: null },
    { name: 'uncited code flagged in a published copy', rel: 'labs/x.py', text: 'raise RuntimeError("AgentBus is required")', ctx: { published: true, index: new Map() }, want: 'internal-name' },
    { name: 'cited code keeps names', rel: 'labs/x.py', text: 'raise RuntimeError("AgentBus is required")', cite: 'evidence/manifest.json', want: null },
    { name: 'cited customer guide still flagged', rel: 'labs/lab01/EVALUATION.md', text: 'Use an AgentBus durable job.', cite: 'evidence/lab01/final.json', want: 'internal-name' },
    { name: 'cited guide link to a build note flagged', rel: 'docs/labs/lab01.md', text: 'See [plan](../PLAN.md) and docs/PLAN.md.', cite: 'evidence/round2/final.json', want: 'internal-file' },
    { name: 'listed bound model input keeps names', rel: 'labs/lab03d_claims/appetite-guideline.md', text: 'See docs/PLAN.md.', cite: 'evidence/lab03d/manifest.json', want: null },
    { name: 'listed agreement test with other bytes flagged', rel: 'labs/round2/tests/test_worker_launch.py', text: 'agent = "codex"', ctx: { published: true, index: new Map() }, want: 'internal-name' },
    { name: 'code names flagged outside a published copy (site build)', rel: 'assets/js/main.js', text: 'const s = "AgentBus";', want: 'internal-name' },
    { name: 'lower-case reviewer name flagged on a site page', rel: 'docs/results/lab03a.md', text: 'before commit, claude recomputed every hash', want: 'internal-name' },
    { name: 'secret in published code still flagged', rel: 'labs/x.py', text: `cfg = {'password': '${fake}'}`, ctx: { published: true, index: new Map() }, want: 'connection-secret' },
    { name: 'cited evidence file keeps names', rel: 'evidence/plan.json', text: '{"by": "codex"}', cite: 'evidence/report.json', want: null },
    { name: 'cited by git blob SHA-1 keeps names', rel: 'evidence/plan.json', text: '{"by": "codex"}', cite: 'evidence/report.json', blob: true, want: null },
    { name: 'uncited evidence file flagged', rel: 'evidence/plan.json', text: '{"by": "codex"}', ctx: { published: true, index: new Map() }, want: 'internal-name' },
    { name: 'self-citation does not count', rel: 'evidence/plan.json', text: '{"by": "codex"}', cite: 'evidence/plan.json', want: 'internal-name' },
    { name: 'cited file still scanned for secrets', rel: 'evidence/plan.json', text: `{"api_key": "${fake}"}`, cite: 'evidence/report.json', want: 'connection-secret' },
    { name: 'new evidence JSON with the preview service name flagged', rel: 'evidence/lab05/new-receipt.json', text: '{"description": "created from Quokka evaluation checkpoint"}', want: 'rle-private' },
    { name: 'preview service name in a cited receipt still flagged', rel: 'evidence/lab05/receipt.json', text: '{"description": "created from Quokka evaluation checkpoint"}', cite: 'evidence/report.json', want: 'rle-private' },
    { name: 'build environment name in a cited receipt still flagged', rel: 'evidence/lab03a/base/summary.json', text: '{"source": "ZQ9 portal estimate"}', cite: 'evidence/lab03a/manifest.json', want: 'internal-env' },
  ];
  let failed = 0;
  for (const c of cases) {
    const found = [];
    const buf = c.buf || Buffer.from(c.text);
    let ctx = c.ctx || {};
    if (c.cite) { const d = digests(buf); ctx = { published: true, index: new Map([[c.blob ? d.blob : d.sha256, new Set([c.cite])]]) }; }
    scanFile(c.rel, buf, c.page ? pageRules : rules, found, ctx);
    const ids = found.map((f) => f.id);
    const ok = c.want ? ids.includes(c.want) : ids.length === 0;
    const leaked = found.some((f) => f.match.includes(fake) || f.match.includes(keyBody) || f.match.includes(ghTok) || /contosoprivate/i.test(f.match) || SYNTHETIC.test(f.match));
    if (!ok || leaked) { failed++; console.error(`self-test FAIL: ${c.name} -> ${JSON.stringify(ids)}${leaked ? ' (value leaked in diagnostics)' : ''}`); }
  }
  // With the private name list present (the build repository), its own samples must be flagged, never printed,
  // and its clean samples must pass. Failures name only the sample number and rule, never the sample.
  const priv = loadPrivate();
  let privateChecks = 0;
  if (priv) {
    const realRules = buildRules([], priv, { envEverywhere: true });
    for (const s of priv.self_test_flagged || []) {
      privateChecks++;
      const found = [];
      scanFile(s.rel, Buffer.from(s.text), realRules, found, {});
      const ids = found.map((f) => f.id);
      const printed = found.some((f) => f.id === s.rule && !f.match.startsWith('[redacted'));
      if (!ids.includes(s.rule) || printed) { failed++; console.error(`self-test FAIL: private sample ${privateChecks} (${s.rule}) -> ${JSON.stringify(ids)}${printed ? ' (value printed)' : ''}`); }
    }
    for (const s of priv.self_test_clean || []) {
      privateChecks++;
      const found = [];
      scanFile(s.rel, Buffer.from(s.text), realRules, found, {});
      if (found.length) { failed++; console.error(`self-test FAIL: private clean sample ${privateChecks} -> ${JSON.stringify(found.map((f) => f.id))}`); }
    }
  }
  // Preflight: the publishing tools ship byte-identical (relabel KEEP), so a rule change must not flag them, and
  // with the private list present they must carry none of its names.
  const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
  const keepFiles = ['LICENSE', 'scripts/scan_publish.mjs', 'scripts/relabel_publish.mjs', 'scripts/customer_copy.py',
    'scripts/validate_customer_copy.py', 'scripts/publish-site-repo.ps1', 'scripts/tests/test_customer_copy.py',
    'scripts/tests/test_validate_customer_copy.py', 'site/scripts/prepare-docs.mjs'];
  let kept = 0;
  for (const rel of keepFiles) {
    const full = path.join(repo, rel);
    if (!fs.existsSync(full)) continue;
    kept++;
    const found = [];
    scanFile(rel, fs.readFileSync(full), buildRules([], priv, { envEverywhere: true }), found, {});
    if (found.length) { failed++; console.error(`self-test FAIL: published tool ${rel} -> ${JSON.stringify(found.map((f) => `${f.line}:${f.id}`))}`); }
  }
  // The site's neutral-wording script is relabelled like other code, so only the private rules apply to it here.
  const neutral = path.join(repo, 'site/scripts/neutral-env.mjs');
  if (priv && fs.existsSync(neutral)) {
    kept++;
    const all = buildRules([], priv, { envEverywhere: true });
    const privateOnly = Object.assign(all.filter((r) => r.id === 'internal-env' || r.id === 'rle-private'), { rlePath: all.rlePath });
    const found = [];
    scanFile('site/scripts/neutral-env.mjs', fs.readFileSync(neutral), privateOnly, found, {});
    if (found.length) { failed++; console.error(`self-test FAIL: published tool site/scripts/neutral-env.mjs -> ${JSON.stringify(found.map((f) => `${f.line}:${f.id}`))}`); }
  }
  if (failed) { console.error(`Scanner self-test FAILED: ${failed} of ${cases.length + privateChecks + kept}`); process.exit(1); }
  console.log(`Scanner self-test passed: ${cases.length} cases, ${privateChecks} private-list samples and ${kept} published tool files, no value printed.`);
}

// Run only as a command, so other scripts can import the rules without starting a scan.
if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const args = process.argv.slice(2);
  if (args[0] === '--self-test') { selfTest(); process.exit(0); }
  const root = path.resolve(args[0] || '.');
  const extraAt = args.indexOf('--extra-terms');
  const extraTerms = extraAt >= 0 && fs.existsSync(args[extraAt + 1])
    ? fs.readFileSync(args[extraAt + 1], 'utf8').split(/\r?\n/).map((s) => s.trim()).filter((s) => s && !s.startsWith('#'))
    : [];
  const privateAt = args.indexOf('--private');
  const priv = loadPrivate(privateAt >= 0 ? args[privateAt + 1] : undefined);
  const findings = [];
  const published = fs.existsSync(path.join(root, CITATION_RECORD));
  walk(root, root, buildRules(extraTerms, priv, { envEverywhere: privateAt >= 0 }), findings, { published, index: published ? citationIndex(root) : null });
  if (findings.length) {
    const byRule = {};
    for (const f of findings) byRule[f.id] = (byRule[f.id] || 0) + 1;
    if (process.env.SCAN_REPORT) fs.writeFileSync(process.env.SCAN_REPORT, JSON.stringify(findings));
    for (const f of findings.slice(0, 200)) console.error(`${f.rel}:${f.line}: [${f.id}] ${f.match}`);
    console.error(`Confidentiality scan FAILED: ${findings.length} findings ${JSON.stringify(byRule)} under ${root}`);
    process.exit(1);
  }
  console.log(`Confidentiality scan passed under ${root}${priv ? (privateAt >= 0 ? ' (private name list applied to every file)' : ' (private name list applied)') : ' (no private name list)'}.`);
}
