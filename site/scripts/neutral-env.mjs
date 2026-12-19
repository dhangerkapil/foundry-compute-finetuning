// Neutral wording for the build environment on customer pages.
// The build ran in internal test subscriptions whose names mean nothing to a customer. Customer pages say
// "our test subscription" or "the build environment" instead. prepare-docs applies these rules to every
// generated page (so evidence scorecards and notebooks render neutrally without changing their bytes), and
// `node site/scripts/neutral-env.mjs --apply <files...>` applies them to guide sources.
// scripts/scan_publish.mjs fails the publish if any internal environment name is left on a customer page.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const S = '\\s+';
const escapeRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
// Build-team reviewer names mean nothing to a customer; the scanner fails the publish on any left over.
export const REVIEWER_RULE = [/\b(?:agent_a|agent_b)(\s+)(recomputed|checked|verified|reviewed)\b/gi, 'an independent reviewer$1$2'];

// The build environment's internal names are listed only in internal/publish-private.json in the build
// repository. internal/ is never exported, so this published script names none of them. A published copy has
// no such file: its text was already neutralised by scripts/relabel_publish.mjs, so only REVIEWER_RULE applies.
export function loadPrivateNames(start = path.dirname(fileURLToPath(import.meta.url))) {
  for (let dir = start, i = 0; i < 4; i += 1, dir = path.dirname(dir)) {
    const file = path.join(dir, 'internal', 'publish-private.json');
    if (fs.existsSync(file)) return JSON.parse(fs.readFileSync(file, 'utf8'));
  }
  return null;
}

// Ordered: specific phrases first, then the generic fallback. `\s+` keeps phrases that wrap across lines.
export function envRules(priv) {
  const env = priv?.build_environment;
  if (!env?.token) return [REVIEWER_RULE];
  const E = escapeRe(env.token);
  return [
    [new RegExp(`\\b${E}${S}build(${S}(?:subscription|project))\\b`, 'g'), 'build$1'],
    [new RegExp(`\\[${E}${S}check${S}V1\\]`, 'g'), '[Build check V1]'],
    [new RegExp(`\\[${E}${S}V1${S}evidence\\]`, 'g'), '[Build check V1]'],
    [new RegExp(`\\[${E}${S}V1${S}check`, 'g'), '[Build check V1'],
    [new RegExp(`\\[${E}${S}recovery\\]`, 'g'), '[recovery in the build environment]'],
    [new RegExp(`\\bthe${S}${E}${S}model${S}catalog${S}snapshot`, 'g'), 'the model catalog snapshot from our test subscription'],
    [new RegExp(`\\[${E}${S}checks\\]`, 'g'), '[Build checks]'],
    [new RegExp(`\\[${E}${S}portal${S}check`, 'g'), '[Portal check in our test subscription'],
    [new RegExp(`\\[${E}${S}catalog${S}snapshot`, 'g'), '[Catalog snapshot from our test subscription'],
    [new RegExp(`\\[${E}${S}catalog${S}observation\\]`, 'g'), '[catalog observation in our test subscription]'],
    [new RegExp(`\\[${E}${S}model${S}catalog${S}snapshot`, 'g'), '[Model catalog snapshot from our test subscription'],
    [new RegExp(`\\[${E}${S}deployment${S}SKU${S}catalog\\]`, 'g'), '[Deployment SKU catalog from our test subscription]'],
    [new RegExp(`${E}${S}evidence:`, 'g'), 'Build evidence:'],
    [new RegExp(`\\ban${S}${E}${S}portal${S}estimate`, 'g'), 'a portal estimate from our test subscription'],
    [new RegExp(`\\bthe${S}${E}${S}portal${S}estimate`, 'g'), 'the portal estimate from our test subscription'],
    [new RegExp(`\\b${E}${S}portal${S}estimate`, 'g'), 'portal estimate from our test subscription'],
    [new RegExp(`\\bthe${S}estimate${S}the${S}${E}(${S})portal${S}showed`, 'g'), 'the estimate the portal in our test subscription$1showed'],
    [new RegExp(`\\b${E}${S}portal${S}showed`, 'g'), 'portal in our test subscription showed'],
    [new RegExp(`"${E}${S}catalog"`, 'g'), '"Catalog we observed"'],
    [new RegExp(`\\b${E}${S}catalog${S}flags`, 'g'), 'Catalog flags we observed'],
    [new RegExp(`\\bthe${S}${E}${S}catalog\\b`, 'g'), 'the catalog we observed in our test subscription'],
    [new RegExp(`\\bThe${S}${E}${S}catalog\\b`, 'g'), 'The catalog we observed in our test subscription'],
    [new RegExp(`\\b${E}${S}catalog\\b`, 'g'), 'catalog we observed'],
    [new RegExp(`\\bour${S}own${S}${E}${S}runs`, 'g'), 'our own runs in the build environment'],
    [new RegExp(`\\bIn${S}the${S}${E}${S}build\\b`, 'g'), 'In the build environment'],
    [new RegExp(`\\bfrom${S}the${S}${E}${S}build\\b`, 'g'), 'from the build environment'],
    [new RegExp(`\\b${E}${S}build${S}exhausted`, 'g'), 'The build environment exhausted'],
    [new RegExp(`\\bobserved${S}${E}${S}recovery`, 'g'), 'recovery observed in the build environment'],
    [new RegExp(`\\bobserved${S}${E}${S}retry${S}exhaustion`, 'g'), 'retry exhaustion observed in the build environment'],
    [new RegExp(`\\b${E}${S}retry${S}exhaustion`, 'g'), 'retry exhaustion in the build environment'],
    [new RegExp(`\\b${E}${S}recovery${S}evidence`, 'g'), 'recovery evidence from the build environment'],
    [new RegExp(`\\bthe${S}${E}${S}test${S}project`, 'g'), 'our test project'],
    [new RegExp(`\\bThe${S}${E}${S}base${S}route`, 'g'), 'In the build environment, the base route'],
    [new RegExp(`\\bThe${S}recorded${S}${E}${S}route`, 'g'), 'The recorded route in our test subscription'],
    [new RegExp(`\\bThe${S}current${S}${E}${S}route`, 'g'), 'The current route in our test subscription'],
    [new RegExp(`\\bThe${S}${E}${S}untuned`, 'g'), 'In our test subscription, the untuned'],
    [new RegExp(`\\bThe${S}${E}${S}probe`, 'g'), 'The probe in our test subscription'],
    [new RegExp(`\\bThe${S}saved${S}${E}${S}deployment`, 'g'), 'The saved deployment'],
    [new RegExp(`\\bthe${S}read-only${S}${E}${S}observation`, 'g'), 'the read-only observation in our test subscription'],
    [new RegExp(`\\band${S}${E}${S}rejected`, 'g'), 'and our test subscription rejected'],
    [new RegExp(`(^|[.!?]\\s+|\\d{4},\\s+)${E}${S}rejected`, 'gm'), '$1our test subscription rejected'],
    [new RegExp(`\\bIn${S}${E},`, 'g'), 'In our test subscription,'],
    [new RegExp(`\\bin${S}${E}\\b`, 'g'), 'in our test subscription'],
    [new RegExp(`\\b${E}${S}portal\\b`, 'g'), 'test-subscription portal'],
    [new RegExp(`\\b${E}${S}check\\b`, 'g'), 'build check'],
    [new RegExp(`\\b${E}${S}checks\\b`, 'g'), 'build checks'],
    ...(env.secondary_tenant_pattern ? [[new RegExp(env.secondary_tenant_pattern, 'g'), 'our secondary test subscription']] : []),
    ...(env.secondary_pattern ? [[new RegExp(env.secondary_pattern, 'gi'), 'secondary test']] : []),
    // Used as an adjective after an article, a qualifier or a count, the name reads as "test-subscription".
    [new RegExp(`\\b(?:an|a)${S}${E}\\b(?=${S}[A-Za-z])`, 'g'), 'a test-subscription'],
    [new RegExp(`\\b(the|additional|primary|mapped|observed|Observed|\\d+)${S}${E}\\b(?=${S}[A-Za-z])`, 'g'), '$1 test-subscription'],
    [new RegExp(`\\bLive${S}${E}\\b`, 'g'), 'The live test subscription'],
    [new RegExp(`\\b${E}(?=${S}GPU\\b)`, 'g'), 'test-subscription'],
    [new RegExp(`\\b${E}\\b`, 'g'), 'our test subscription'],
    REVIEWER_RULE,
  ];
}
export const ENV_RULES = envRules(loadPrivateNames());

// Applies to all text, including code comments shown on rendered notebook pages.
export function neutralEnv(text, rules = ENV_RULES) {
  let out = text;
  for (const [re, to] of rules) out = out.replace(re, to);
  // A sentence that now starts with a lower-case rewrite gets its capital back.
  out = out.replace(/(^|[.!?]\s+|\n\n)(our test subscription|our secondary test subscription|portal estimate|catalog we observed|test-subscription portal|build check|an independent reviewer)/g,
    (all, pre, w) => pre + w[0].toUpperCase() + w.slice(1));
  return out;
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const at = process.argv.indexOf('--apply');
  if (at < 0) { console.error('Usage: node site/scripts/neutral-env.mjs --apply <file>...'); process.exit(2); }
  for (const f of process.argv.slice(at + 1)) {
    const raw = fs.readFileSync(f, 'utf8');
    const next = neutralEnv(raw);
    if (next !== raw) { fs.writeFileSync(f, next); console.log(`rewrote ${f}`); }
  }
}
