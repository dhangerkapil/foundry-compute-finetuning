// Check every internal link and image in the built site resolves to a built file.
// Usage: node site/scripts/check-built-links.mjs site/build
import fs from 'node:fs';
import path from 'node:path';

const build = path.resolve(process.argv[2] || 'build');
const base = (process.env.SITE_BASE_URL || '/foundry-compute-finetuning/').replace(/\/?$/, '/');
const files = [];
(function walk(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, e.name);
    if (e.isDirectory()) walk(full); else if (e.name.endsWith('.html')) files.push(full);
  }
})(build);

function resolves(urlPath) {
  let p = decodeURIComponent(urlPath.split('#')[0].split('?')[0]);
  if (!p.startsWith(base)) return true; // outside the site (another origin path); not ours to check
  p = p.slice(base.length);
  const candidates = [p, `${p}.html`, path.posix.join(p, 'index.html')];
  return candidates.some((c) => { const f = path.join(build, c); return fs.existsSync(f) && fs.statSync(f).isFile(); });
}

const broken = [];
let checked = 0;
for (const file of files) {
  const html = fs.readFileSync(file, 'utf8');
  for (const m of html.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
    const url = m[1];
    if (/^(https?:|mailto:|data:|#|javascript:)/i.test(url)) continue;
    const abs = url.startsWith('/') ? url : path.posix.join('/' + path.relative(build, path.dirname(file)).split(path.sep).join('/'), url);
    checked += 1;
    if (!resolves(abs)) broken.push(`${path.relative(build, file)} -> ${url}`);
  }
}
if (broken.length) {
  console.error(broken.slice(0, 100).join('\n'));
  console.error(`Built-site link check FAILED: ${broken.length} broken of ${checked} internal links.`);
  process.exit(1);
}
console.log(`Built-site link check passed: ${checked} internal links in ${files.length} pages.`);
