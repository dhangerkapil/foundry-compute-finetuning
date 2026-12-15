// Fail-closed link check for the published GitHub tree.
// Usage: node scripts/check-repo-links.mjs <export-root> [<built-site-dir>]
// 1. Every relative link in an exported Markdown file (outside site/) must resolve to a file or folder in the export.
// 2. Every https://github.com/<repo>/blob|tree/main/<path> link in the built site must resolve in the export.
// Exit 1 on any broken link.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { BOUND_INPUTS } from './scan_publish.mjs';

const REPO = 'dhangerkapil/foundry-compute-finetuning';
const SKIP = new Set(['.git', 'node_modules', '.docusaurus', '.venv', 'site']);
const root = path.resolve(process.argv[2] || '.');
const built = process.argv[3] ? path.resolve(process.argv[3]) : null;
const broken = [];
let checked = 0;

function* files(dir, skip) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (skip.has(e.name)) continue;
    const full = path.join(dir, e.name);
    if (e.isDirectory()) yield* files(full, skip); else yield full;
  }
}

const decode = (s) => { try { return decodeURIComponent(s); } catch { return s; } };

// GitHub paths are case-sensitive; NTFS is not. Compare every segment with the real directory entries.
const listing = new Map();
function existsExact(target) {
  const abs = path.resolve(target);
  const rel = path.relative(root, abs);
  if (rel.startsWith('..') || path.isAbsolute(rel)) return fs.existsSync(abs);
  let dir = root;
  for (const seg of rel.split(path.sep).filter(Boolean)) {
    if (!listing.has(dir)) {
      try { listing.set(dir, new Set(fs.readdirSync(dir))); } catch { listing.set(dir, new Set()); }
    }
    if (!listing.get(dir).has(seg)) return false;
    dir = path.join(dir, seg);
  }
  return true;
}

// Evidence files whose exact bytes a published receipt cites stay byte-identical (PUBLISHED-COPY.json: kept
// or restored), as do the listed bound model inputs (BOUND_INPUTS). Their links to unpublished build notes are
// reported, not failed, and only while the file is under evidence/ or listed, and still has the recorded bytes.
// A broken link anywhere else fails, frozen or not.
const frozen = new Map();
try {
  const rec = JSON.parse(fs.readFileSync(path.join(root, 'PUBLISHED-COPY.json'), 'utf8'));
  for (const k of rec.kept || []) if (k.reason === 'cited by evidence') frozen.set(k.path, k.sha256);
  for (const r of rec.restored || []) frozen.set(r.path, r.sha256);
} catch { /* no record: nothing is frozen */ }
const frozenLinks = [];
const isFrozen = (rel) => (rel.startsWith('evidence/') || BOUND_INPUTS[rel] !== undefined) && frozen.has(rel)
  && crypto.createHash('sha256').update(fs.readFileSync(path.join(root, rel))).digest('hex') === frozen.get(rel);

// Hash-cited receipts (evidence/v2/hc4/r1-90f/byte-manifest.json) that are published untouched, so the
// relabel record does not list them, and that carry one link written one level too shallow. Only that link,
// only at these paths and only with these exact bytes is reported instead of failed.
const FROZEN_LINKS = {
  'evidence/v2/hc4/r1-90f/b-code/gates.md': { sha256: 'fa7d3df3a5fc26a5b0f8bae25ad54837865a051b301539c5fc72fbee4d182274', targets: ['../../../../harness/fsi_ft/hillclimb_reports.py'] },
  'evidence/v2/hc4/r1-90f/banking77/gates.md': { sha256: '7738d98df541aa1a4e4171f23f81e8a914e482ac77f95074eea29ad42d2fda8f', targets: ['../../../../harness/fsi_ft/hillclimb_reports.py'] },
};
const frozenLink = (rel, target) => FROZEN_LINKS[rel] !== undefined && FROZEN_LINKS[rel].targets.includes(target)
  && crypto.createHash('sha256').update(fs.readFileSync(path.join(root, rel))).digest('hex') === FROZEN_LINKS[rel].sha256;

for (const file of files(root, SKIP)) {
  if (!file.endsWith('.md')) continue;
  const rel = path.relative(root, file).split(path.sep).join('/');
  const text = fs.readFileSync(file, 'utf8').replace(/```[\s\S]*?```/g, '');
  for (const m of text.matchAll(/\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)/g)) {
    const target = m[1];
    if (/^(?:[a-z][a-z0-9+.-]*:|#|\/\/)/i.test(target)) continue;
    const clean = decode(target.split('#')[0].split('?')[0]);
    if (!clean) continue;
    checked++;
    const resolved = path.resolve(path.dirname(file), clean);
    if (existsExact(resolved)) continue;
    if (isFrozen(rel) || frozenLink(rel, target)) frozenLinks.push(`${rel}: ${target}`);
    else broken.push(`${rel}: ${target}`);
  }
}
if (frozenLinks.length) console.log(`${frozenLinks.length} links in hash-cited evidence files and bound inputs point outside the published copy (kept byte-identical): ${frozenLinks.slice(0, 5).join('; ')}`);

if (built) {
  const re = new RegExp(`https://github\\.com/${REPO.replace('/', '\\/')}/(?:blob|tree)/main/([^"'#?<>\\s)]+)`, 'g');
  const seen = new Set();
  for (const file of files(built, new Set())) {
    if (!/\.(html|js)$/.test(file)) continue;
    for (const m of fs.readFileSync(file, 'utf8').matchAll(re)) {
      const rel = decode(m[1]).replace(/\/$/, '');
      if (seen.has(rel)) continue;
      seen.add(rel);
      checked++;
      if (!existsExact(path.join(root, rel))) broken.push(`site -> github ${rel}`);
    }
  }
}

if (broken.length) {
  for (const b of broken.slice(0, 200)) console.error(`broken: ${b}`);
  console.error(`Repository link check FAILED: ${broken.length} of ${checked} links do not resolve in ${root}`);
  process.exit(1);
}
console.log(`Repository link check passed: ${checked} links resolve in ${root}.`);
