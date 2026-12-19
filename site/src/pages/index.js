import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import clsx from 'clsx';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import hub from '@site/src/data/hub.json';
import board from '@site/src/data/generated/hub-board.json';
import results from '@site/src/data/generated/hub-results.json';
import climb from '@site/src/data/generated/hub-hillclimb.json';
import styles from './index.module.css';

const STORE = 'fsi-ft-workshop-board-v1';
const TRACKS = [
  { id: 'all', label: 'All topics', hint: 'Both example tracks' },
  { id: 'A', label: 'Track A', hint: 'Payments and capital markets' },
  { id: 'B', label: 'Track B', hint: 'Banking and insurance' },
];
const STATUSES = [
  { id: 'not-started', label: 'Not started' },
  { id: 'in-progress', label: 'In progress' },
  { id: 'done', label: 'Done' },
];
const EFFORT = {
  L: 'Low effort: read or follow along, no cloud calls of your own',
  M: 'Medium effort: hands-on steps, no training job',
  H: 'High effort: hands-on with a fine-tuning job',
};
const TRACK_LABEL = { A: 'Track A', B: 'Track B', both: 'Both tracks' };
const ALL_IDS = new Set(board.tabs.flatMap((t) => t.cards.map((c) => c.id)));

const inTrack = (itemTrack, track) => track === 'all' || !itemTrack || itemTrack === 'both' || itemTrack === track;
const pct = (x) => `${(x * 100).toFixed(1).replace(/\.0$/, '')}%`;
const pts = (x) => `${x > 0 ? '+' : ''}${(x * 100).toFixed(1).replace(/\.0$/, '')}`;
// Keep product names and acronyms ("Managed Compute", "MAI models") as written; lowercase plain labels.
const sectionName = (label) => (/[A-Z]{2}|\s[A-Z]/.test(label) ? label : label.toLowerCase());
const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

// Small stroke icons drawn for this page. Decorative only; every use has a text label beside it.
const ICONS = {
  clock: 'M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20ZM12 6v6l4 2',
  coin: 'M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20ZM15 9.5c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2s1.3 1.7 3 2 3 .8 3 2-1.3 2-3 2c-1.4 0-2.5-.5-3-1.5M12 6v2M12 16v2',
  notebook: 'M6 2h13v20H6zM3 6h3M3 10h3M3 14h3M3 18h3M10 7h6M10 11h6M10 15h4',
};
function Icon({ name }) {
  return (
    <svg className={styles.icon} viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor"
      strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false">
      <path d={ICONS[name]} />
    </svg>
  );
}

function useStatuses() {
  const [statuses, setStatuses] = useState({});
  useEffect(() => {
    try { setStatuses(JSON.parse(window.localStorage.getItem(STORE) || '{}') || {}); } catch { setStatuses({}); }
  }, []);
  const save = useCallback((next) => {
    setStatuses(next);
    try { window.localStorage.setItem(STORE, JSON.stringify(next)); } catch { /* storage blocked: keep in memory */ }
  }, []);
  return [statuses, save];
}

function TrackFilter({ track, setTrack }) {
  return (
    <fieldset className={styles.filter}>
      <legend className={styles.filterLegend}>Filter topics</legend>
      {TRACKS.map((t) => (
        <label key={t.id} className={clsx(styles.filterOpt, track === t.id && styles.filterOn)}>
          <input type="radio" name="track" value={t.id} checked={track === t.id} onChange={() => setTrack(t.id)} />
          <span className={styles.filterName}>{t.label}</span>
          <span className={styles.filterHint}>{t.hint}</span>
        </label>
      ))}
    </fieldset>
  );
}

function Actions({ statuses, save, setMessage }) {
  const fileRef = useRef(null);
  const menuRef = useRef(null);
  const close = () => { if (menuRef.current) menuRef.current.open = false; };
  useEffect(() => {
    const onClick = (e) => { if (menuRef.current?.open && !menuRef.current.contains(e.target)) close(); };
    const onKey = (e) => {
      if (e.key === 'Escape' && menuRef.current?.open) {
        close();
        menuRef.current.querySelector('summary')?.focus();
      }
    };
    document.addEventListener('click', onClick);
    document.addEventListener('keydown', onKey);
    return () => { document.removeEventListener('click', onClick); document.removeEventListener('keydown', onKey); };
  }, []);
  const exportJson = () => {
    const blob = new Blob([JSON.stringify({ format: STORE, exported: new Date().toISOString(), statuses }, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'workshop-progress.json';
    a.click();
    URL.revokeObjectURL(a.href);
    setMessage('Exported your statuses to workshop-progress.json.');
    close();
  };
  const importJson = async (e) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    close();
    if (!file) return;
    try {
      const data = JSON.parse(await file.text());
      const isRecord = (x) => x !== null && typeof x === 'object' && !Array.isArray(x);
      if (!isRecord(data) || data.format !== STORE || !isRecord(data.statuses)) throw new Error('not an export');
      const src = data.statuses;
      const valid = STATUSES.map((s) => s.id);
      const next = {};
      let skipped = 0;
      for (const [id, v] of Object.entries(src)) {
        if (ALL_IDS.has(id) && valid.includes(v)) next[id] = v; else skipped += 1;
      }
      // An export that had statuses but none match this board is not ours; keep current progress.
      if (Object.keys(src).length > 0 && Object.keys(next).length === 0) throw new Error('no known topics');
      save(next);
      setMessage(`Imported ${Object.keys(next).length} statuses${skipped ? `; skipped ${skipped} unknown or invalid entries` : ''}.`);
    } catch {
      setMessage('That file is not a workshop progress export. Nothing changed.');
    }
  };
  const reset = () => {
    close();
    if (window.confirm('Reset every topic to Not started? This clears the statuses saved in this browser.')) {
      save({});
      setMessage('All statuses reset to Not started.');
    }
  };
  return (
    <details className={styles.actions} ref={menuRef}>
      <summary className="button button--secondary button--sm">Actions</summary>
      <div className={styles.actionsMenu}>
        <button type="button" onClick={exportJson}>Export statuses (JSON)</button>
        <button type="button" onClick={() => fileRef.current?.click()}>Import statuses (JSON)</button>
        <button type="button" onClick={reset}>Reset all statuses</button>
        <p className={styles.actionsNote}>Statuses stay in this browser only. No sign-in, no server, no tracking.</p>
      </div>
      <input ref={fileRef} type="file" accept="application/json,.json" className={styles.hiddenInput} onChange={importJson} tabIndex={-1} aria-hidden="true" />
    </details>
  );
}

function Legend() {
  return (
    <details className={styles.legend}>
      <summary>Legend</summary>
      <dl className={styles.legendList}>
        {Object.entries(EFFORT).map(([k, v]) => (
          <div key={k}><dt><span className={clsx(styles.badge, styles[`effort${k}`])}>Effort {k}</span></dt><dd>{v}.</dd></div>
        ))}
        <div><dt><span className={clsx(styles.badge, styles.trackA)}>Track A</span></dt><dd>Example track: payments and capital markets, with disputes and settlement exceptions.</dd></div>
        <div><dt><span className={clsx(styles.badge, styles.trackB)}>Track B</span></dt><dd>Example track: banking and insurance, with complaints, notices and claims.</dd></div>
        <div><dt><span className={clsx(styles.badge, styles.trackBoth)}>Both tracks</span></dt><dd>Shared by both example tracks. Labs 1 and 2 run in the track you pick.</dd></div>
        <div><dt><span className={styles.metaItem}><Icon name="clock" /> Time</span></dt><dd>Session time from the lab guide, or the reading time of the page.</dd></div>
        <div><dt><span className={styles.metaItem}><Icon name="coin" /> Cost</span></dt><dd>Planning estimate from the page's own cost section, not an invoice. Labs, Managed Compute and MAI models.</dd></div>
        <div><dt><span className={styles.metaItem}><Icon name="notebook" /> Notebook</span></dt><dd>The topic runs a notebook. The link opens its read-only rendering.</dd></div>
        <div><dt><span className={clsx(styles.status, styles['statusnot-started'])}>Status</span></dt><dd>Your progress: Not started, In progress or Done. Saved in this browser only.</dd></div>
        <div><dt><span className={clsx(styles.badge, styles.soonBadge)}>Coming soon</span></dt><dd>A topic that is planned but not on the site yet. It has no link and no status.</dd></div>
      </dl>
    </details>
  );
}

function Card({ card, status, setStatus }) {
  const id = `card-${slug(card.id)}`;
  return (
    <article className={clsx(styles.card, styles[`card-${status}`])} aria-labelledby={id}>
      <h4 id={id} className={styles.cardTitle}><Link to={card.url}>{card.title}</Link></h4>
      <p className={styles.cardText}>{card.description}</p>
      <div className={styles.badges}>
        <span className={clsx(styles.badge, styles[`effort${card.effort}`])} title={EFFORT[card.effort]}>Effort {card.effort}</span>
        <span className={clsx(styles.badge, card.track === 'A' ? styles.trackA : card.track === 'B' ? styles.trackB : styles.trackBoth)}>{TRACK_LABEL[card.track]}</span>
      </div>
      <ul className={styles.meta}>
        <li className={styles.metaItem}><Icon name="clock" /> <span className={styles.srOnly}>Time: </span>{card.time}</li>
        {card.cost && <li className={styles.metaItem}><Icon name="coin" /> <span className={styles.srOnly}>Estimated cost: </span>{card.cost}</li>}
        {card.notebooks.map((n) => (
          <li key={n.url} className={styles.metaItem}><Icon name="notebook" /> <Link to={n.url}>{n.title}</Link></li>
        ))}
      </ul>
      <label className={styles.statusRow}>
        <span className={styles.srOnly}>Status for {card.title}</span>
        <select className={clsx(styles.status, styles[`status${status}`])} value={status} onChange={(e) => setStatus(card.id, e.target.value)}>
          {STATUSES.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
        </select>
      </label>
    </article>
  );
}

function SoonCard({ card }) {
  const id = `card-${slug(card.id)}`;
  return (
    <article className={clsx(styles.card, styles.cardSoon)} aria-labelledby={id}>
      <h4 id={id} className={styles.cardTitle}>{card.title}</h4>
      <p className={styles.cardText}>{card.description}</p>
      <div className={styles.badges}>
        <span className={clsx(styles.badge, styles.soonBadge)}>Coming soon</span>
      </div>
    </article>
  );
}

function Tabs({ tab, setTab, counts }) {
  const refs = useRef([]);
  const onKey = (e, i) => {
    const n = board.tabs.length;
    const to = { ArrowRight: (i + 1) % n, ArrowLeft: (i - 1 + n) % n, Home: 0, End: n - 1 }[e.key];
    if (to === undefined) return;
    e.preventDefault();
    setTab(board.tabs[to].id);
    refs.current[to]?.focus();
  };
  return (
    <div className={styles.tabs} role="tablist" aria-label="Workshop areas">
      {board.tabs.map((t, i) => (
        <button key={t.id} ref={(el) => { refs.current[i] = el; }} type="button" role="tab" id={`tab-${t.id}`}
          aria-selected={tab === t.id} aria-controls={`panel-${t.id}`} tabIndex={tab === t.id ? 0 : -1}
          className={clsx(styles.tab, tab === t.id && styles.tabOn)} onClick={() => setTab(t.id)} onKeyDown={(e) => onKey(e, i)}>
          {t.label}
          <span className={styles.tabCount}>{counts[t.id].done}/{counts[t.id].total}<span className={styles.srOnly}> done</span></span>
        </button>
      ))}
    </div>
  );
}

function Panel({ t, track, statuses, setStatus }) {
  const visible = t.cards.filter((c) => inTrack(c.track, track));
  const hidden = t.cards.length - visible.length;
  const groups = t.groups ? t.groups.map((g) => ({ g, cards: visible.filter((c) => c.group === g) })).filter((x) => x.cards.length) : [{ g: null, cards: visible }];
  return (
    <div role="tabpanel" id={`panel-${t.id}`} aria-labelledby={`tab-${t.id}`} tabIndex={0} className={styles.panel}>
      <p className={styles.panelBlurb}>{t.blurb} <Link to={t.category}>Open the {sectionName(t.label)} section</Link>.</p>
      {groups.map(({ g, cards }) => (
        <section key={g || 'all'} aria-label={g || t.label}>
          {g && <h3 className={styles.groupTitle}>{g}</h3>}
          <div className={styles.grid}>
            {cards.map((c) => <Card key={c.id} card={c} status={statuses[c.id] || 'not-started'} setStatus={setStatus} />)}
          </div>
        </section>
      ))}
      {t.soon.length > 0 && (
        <section aria-label={`${t.label}: coming soon`}>
          <h3 className={styles.groupTitle}>Coming soon</h3>
          <div className={styles.grid}>
            {t.soon.map((c) => <SoonCard key={c.id} card={c} />)}
          </div>
        </section>
      )}
      {hidden > 0 && <p className={styles.hiddenNote}>{hidden} {hidden === 1 ? 'topic' : 'topics'} for the other track hidden. Choose All topics to see them.</p>}
    </div>
  );
}

function AgendaStrip({ track }) {
  return (
    <div className={styles.days}>
      {hub.agenda.map((day) => {
        const id = `day-${slug(day.day)}`;
        return (
          <section key={day.day} className={clsx(styles.day, day.optional && styles.dayOptional)} aria-labelledby={id}>
            <h3 id={id} className={styles.dayTitle}>{day.day}{day.optional && <span className={styles.optional}>Optional</span>}<span className={styles.dayTheme}>{day.theme}</span></h3>
            <ol className={styles.sessions}>
              {day.sessions.filter((s) => inTrack(s.track, track)).map((s) => (
                <li key={`${s.time}-${s.title}`}>
                  <time className={styles.sessionTime}>{s.time}</time>
                  {s.href ? <Link href={s.href}>{s.title}</Link> : <Link to={s.to}>{s.title}</Link>}
                </li>
              ))}
            </ol>
          </section>
        );
      })}
    </div>
  );
}

function Highlights() {
  const b = results.bCode;
  const a = results.aExtract;
  const m = results.mai2;
  const invalid = (r) => (r.tunedInvalid > 0 || r.baseInvalid > 0 ? ` Invalid answers: ${r.baseInvalid}% untuned, ${r.tunedInvalid}% fine-tuned.` : '');
  return (
    <div className={styles.results}>
      <article className={styles.result}>
        <p className={styles.resultKicker}>Round 2 · Track B coding · sealed set of {b.sealed.n}</p>
        <p className={clsx(styles.resultBig, b.sealed.significant && styles.good)}>{b.sealed.significant ? `${pts(b.sealed.diff)} points` : 'No significant difference'}</p>
        <p>Accuracy {pct(b.sealed.base)} to {pct(b.sealed.tuned)}, paired 95% interval {pts(b.sealed.lo)} to {pts(b.sealed.hi)} points: {b.sealed.assessment}.{invalid(b.sealed)} Realistic set of {b.realistic.n}: {pts(b.realistic.diff)} ({pts(b.realistic.lo)} to {pts(b.realistic.hi)}), {b.realistic.assessment}.</p>
      </article>
      <article className={styles.result}>
        <p className={styles.resultKicker}>Round 2 · Track A extraction · sealed set of {a.sealed.n} · exploratory</p>
        <p className={styles.resultBig}>{a.sealed.significant ? `${pts(a.sealed.diff)} points` : 'No significant difference'}</p>
        <p>Field F1 {pct(a.sealed.base)} to {pct(a.sealed.tuned)}, paired 95% interval {pts(a.sealed.lo)} to {pts(a.sealed.hi)} points; the untuned model is already near the ceiling.{invalid(a.sealed)} Realistic set of {a.realistic.n}: {pts(a.realistic.diff)} ({pts(a.realistic.lo)} to {pts(a.realistic.hi)}), {a.realistic.assessment}. The recipe failed its pre-registered validation gate.</p>
      </article>
      <article className={styles.result}>
        <p className={styles.resultKicker}>MAI-2 · RFT on MAI-Code-1.1-Flash · {m.n} frozen code-repair tasks</p>
        <p className={clsx(styles.resultBig, m.significant && styles.good)}>{m.significant ? `${pts(m.diff)} points` : 'No significant difference'}</p>
        <p>pass@1 {pct(m.base)} for the base, measured at the training job's Step 0, and {pct(m.tuned)} after fine-tuning; paired 95% interval {pts(m.lo)} to {pts(m.hi)} points: {m.assessment}. Synthetic tasks. <Link to="/mai/mai-02-fine-tune-mai-code-with-rft">Read MAI-2</Link>.</p>
      </article>
      <article className={clsx(styles.result, styles.resultPending)}>
        <p className={styles.resultKicker}>Not yet a result</p>
        <p><span className={styles.pending}>Time-boxed</span> Round 3 trained models on realistic multi-document packets. One pack (A-code) selected an epoch on validation data, but its held-out comparison captured no tuned answers, so round 3 claims no gain. See the <a href="#hill-climb-board">hill-climb board</a>.</p>
      </article>
      <p className={styles.resultsFoot}>Labs 0 to 3D score the model you can run without fine-tuning against the model you run after fine-tuning, on the same frozen test set and prompt, and claim a gain only when the paired 95% interval excludes zero. The two run on different serving paths, so the tuning effect is not isolated. Figures are read from the scorecard when the site is built. <Link to="/results/round2-scoped">Read the round-2 scorecard</Link> or <Link to="/concepts/04-reading-the-evidence">how to read the evidence</Link>.</p>
    </div>
  );
}

const TONE = { good: 'toneGood', info: 'toneInfo', warn: 'toneWarn', neutral: 'toneNeutral' };

function ClimbBoard() {
  return (
    <>
      <p className={styles.bandIntro}>{climb.intro} Status as of {climb.asOf}. <Link to="/concepts/m1-hill-climbing-machine">How a climb works</Link>.</p>
      <div className={styles.climbGrid}>
        {climb.cards.map((c) => (
          <article key={c.id} className={styles.climbCard} aria-labelledby={`climb-${c.id}`}>
            <h3 id={`climb-${c.id}`} className={styles.climbTitle}>{c.title}</h3>
            <p className={styles.climbLane}>{c.lane}{c.page && <> · <Link to={c.page}>{c.pageLabel}</Link></>}</p>
            <ol className={styles.rungs}>
              {c.rungs.map((r) => {
                const st = climb.statuses[r.status];
                return (
                  <li key={r.rung} className={styles.rung}>
                    <span className={styles.rungName}>{r.rung}</span>
                    <span className={clsx(styles.chip, styles[TONE[st.tone]])}>{st.label}</span>
                    <span className={styles.rungDetail}>{r.detail}{r.evidence && <> (<Link to={r.evidence} aria-label={`Evidence for ${c.title}, ${r.rung}`}>evidence</Link>)</>}</span>
                  </li>
                );
              })}
            </ol>
          </article>
        ))}
      </div>
    </>
  );
}

export default function Home() {
  const { siteConfig } = useDocusaurusContext();
  const overview = useBaseUrl('/overview');
  const [track, setTrack] = useState('all');
  const [tab, setTab] = useState(board.tabs[0].id);
  const [statuses, save] = useStatuses();
  const [message, setMessage] = useState('');
  const setStatus = useCallback((id, v) => {
    const next = { ...statuses };
    if (v === 'not-started') delete next[id]; else next[id] = v;
    save(next);
  }, [statuses, save]);

  // The docs Home used to live at the site root; forward its old section links to /overview.
  useEffect(() => {
    const forward = () => {
      const h = decodeURIComponent(window.location.hash.slice(1));
      if (h && board.legacyAnchors.includes(h) && !document.getElementById(h)) window.location.replace(`${overview}${window.location.search}${window.location.hash}`);
    };
    forward();
    window.addEventListener('hashchange', forward);
    return () => window.removeEventListener('hashchange', forward);
  }, [overview]);

  const counts = useMemo(() => Object.fromEntries(board.tabs.map((t) => {
    const cards = t.cards.filter((c) => inTrack(c.track, track));
    return [t.id, { total: cards.length, done: cards.filter((c) => statuses[c.id] === 'done').length }];
  })), [track, statuses]);
  const current = board.tabs.find((t) => t.id === tab);

  return (
    <Layout title="Workshop hub" description="Learn which steps of a business workflow are worth fine-tuning in Microsoft Foundry, and prove it with before/after numbers. For any industry; the worked examples use financial-services scenarios.">
      <header className={styles.hero}>
        <div className={clsx('container', styles.heroInner)}>
          <div>
            <p className={styles.eyebrow}>Hands-on workshop · Microsoft Foundry</p>
            <h1 className={styles.heroTitle}>{siteConfig.title}</h1>
            <p className={styles.heroLead}>Learn which steps of a business workflow are worth fine-tuning in Microsoft Foundry, and prove it with before/after numbers.</p>
            <p className={styles.heroWho}>For any industry. The worked examples use financial-services scenarios (payments, capital markets, banking and insurance), and the same steps apply to your own documents, labels and graders. Synthetic and public data only; every lab builds a PoC.</p>
          </div>
          <div className={styles.heroButtons}>
            <Link className="button button--primary" to="/category/get-started">Start the workshop</Link>
            <Link className="button button--secondary" to="/category/labs">Browse the labs</Link>
            <Link className="button button--secondary" to="/category/results">See the results</Link>
          </div>
        </div>
      </header>
      <main>
        <section className={clsx('container', styles.section)} aria-labelledby="board">
          <div className={styles.boardHead}>
            <div>
              <h2 id="board">Workshop board</h2>
              <p className={styles.boardIntro}>Every topic as a card, by area. Filter by example track and mark your progress as you go.</p>
            </div>
            <div className={styles.toolbar}>
              <TrackFilter track={track} setTrack={setTrack} />
              <Actions statuses={statuses} save={save} setMessage={setMessage} />
            </div>
          </div>
          <Legend />
          <p className={styles.message} role="status" aria-live="polite">{message}</p>
          <Tabs tab={tab} setTab={setTab} counts={counts} />
          <Panel t={current} track={track} statuses={statuses} setStatus={setStatus} />
        </section>
        <section className={clsx('container', styles.section)} aria-labelledby="hill-climb-board">
          <h2 id="hill-climb-board">Hill-climb board</h2>
          <ClimbBoard />
        </section>
        <section className={styles.band} aria-labelledby="path">
          <div className="container">
            <h2 id="path">Suggested path</h2>
            <p className={styles.bandIntro}>Two days of talks and labs, plus an optional third day. Times are local, from the <Link to="/get-started/agenda">agenda</Link>, which also has a one-day cut and an executive briefing.</p>
            <AgendaStrip track={track} />
          </div>
        </section>
        <section className={clsx('container', styles.section)} aria-labelledby="highlights">
          <h2 id="highlights">Results so far</h2>
          <Highlights />
        </section>
      </main>
    </Layout>
  );
}
