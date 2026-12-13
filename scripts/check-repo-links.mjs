// Fail-closed link check for the published GitHub tree.
// Usage: node scripts/check-repo-links.mjs <export-root> [<built-site-dir>]
// 1. Every relative link in an exported Markdown file (outside site/) must resolve to a file or folder in the export.
// 2. Every https://github.com/<repo>/blob|tree/main/<path> link in the built site must resolve in the export.
// Exit 1 on any broken link.
import fs from 'node:fs';
import path from 'node:path';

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

for (const file of files(root, SKIP)) {
  if (!file.endsWith('.md')) continue;
  const text = fs.readFileSync(file, 'utf8').replace(/```[\s\S]*?```/g, '');
  for (const m of text.matchAll(/\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\s*\)/g)) {
    const target = m[1];
    if (/^(?:[a-z][a-z0-9+.-]*:|#|\/\/)/i.test(target)) continue;
    const clean = decode(target.split('#')[0].split('?')[0]);
    if (!clean) continue;
    checked++;
    const resolved = path.resolve(path.dirname(file), clean);
    if (!existsExact(resolved)) broken.push(`${path.relative(root, file).split(path.sep).join('/')}: ${target}`);
  }
}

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
