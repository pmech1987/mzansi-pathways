import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');

function getIndexScripts() {
  const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
  return [...html.matchAll(/<script\s+src="\.\/([^"]+)"/g)].map(m => m[1]);
}

function makeDomNode(tag = 'div', id = '') {
  const attrs = {};
  const cls = new Set();
  const node = {
    tagName: tag.toUpperCase(),
    id,
    innerHTML: '',
    textContent: '',
    value: '',
    checked: false,
    hidden: false,
    style: {},
    dataset: {},
    children: [],
    childNodes: [],
    parentNode: null,
    classList: {
      add: (...a) => a.forEach(x => cls.add(x)),
      remove: (...a) => a.forEach(x => cls.delete(x)),
      toggle: (x, f) => { if (f === undefined) { cls.has(x) ? cls.delete(x) : cls.add(x); } else if (f) cls.add(x); else cls.delete(x); },
      contains: x => cls.has(x)
    },
    setAttribute: (k, v) => { attrs[k] = String(v); },
    getAttribute: k => (k in attrs ? attrs[k] : null),
    hasAttribute: k => (k in attrs),
    removeAttribute: k => { delete attrs[k]; },
    addEventListener: () => {},
    removeEventListener: () => {},
    appendChild: c => { c.parentNode = node; node.children.push(c); node.childNodes.push(c); return c; },
    insertBefore: c => { c.parentNode = node; node.children.push(c); return c; },
    removeChild: c => c,
    remove: () => {},
    insertAdjacentHTML: () => {},
    querySelector: () => null,
    querySelectorAll: () => [],
    closest: () => null,
    matches: () => false,
    focus: () => {},
    select: () => {},
    blur: () => {},
    click: () => {},
    scrollIntoView: () => {},
    getBoundingClientRect: () => ({ top: 0, bottom: 0, left: 0, right: 0, width: 360, height: 44 })
  };
  return node;
}

function bootAllIndexScriptsInVm() {
  const byId = new Map();
  const getEl = (id) => {
    if (!byId.has(id)) byId.set(id, makeDomNode('div', id));
    return byId.get(id);
  };
  const body = makeDomNode('body');
  const docEl = makeDomNode('html');
  const storageMap = new Map();
  const sessionMap = new Map();

  const ctx = {
    console,
    Math, Date, JSON, RegExp, Array, Object, String, Number, Boolean, Set, Map, Promise, Error, TypeError, ReferenceError,
    parseInt, parseFloat, isNaN, isFinite, encodeURIComponent, decodeURIComponent,
    setTimeout: () => 1,
    clearTimeout: () => {},
    setInterval: () => 1,
    clearInterval: () => {},
    requestAnimationFrame: (fn) => { try { fn(); } catch (_) {} return 1; },
    cancelAnimationFrame: () => {},
    navigator: {
      userAgent: 'Mozilla/5.0 Android',
      onLine: true,
      language: 'en-ZA',
      serviceWorker: { register: () => Promise.resolve({}), addEventListener: () => {} }
    },
    location: { href: 'https://mzansi-pathways.pages.dev/', origin: 'https://mzansi-pathways.pages.dev', pathname: '/', hash: '', search: '' },
    history: { replaceState: () => {}, pushState: () => {} },
    innerWidth: 360,
    innerHeight: 740,
    scrollY: 0,
    scrollTo: () => {},
    matchMedia: () => ({ matches: false, addEventListener: () => {}, addListener: () => {} }),
    addEventListener: () => {},
    removeEventListener: () => {},
    dispatchEvent: () => {},
    getComputedStyle: () => ({ display: 'block', visibility: 'visible' }),
    CustomEvent: function (t, o) { this.type = t; this.detail = o && o.detail; },
    Event: function (t) { this.type = t; },
    MutationObserver: class { observe() {} disconnect() {} takeRecords() { return []; } },
    ResizeObserver: class { observe() {} disconnect() {} },
    IntersectionObserver: class { observe() {} disconnect() {} },
    NodeFilter: { SHOW_TEXT: 4 },
    URL,
    URLSearchParams,
    Intl,
    fetch: (u) => {
      const clean = String(u || '').replace(/^\.?\//, '').split('?')[0];
      const fp = path.join(ROOT, clean);
      if (fs.existsSync(fp) && fs.statSync(fp).isFile()) {
        const txt = fs.readFileSync(fp, 'utf8');
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(txt), json: () => Promise.resolve(JSON.parse(txt)) });
      }
      return Promise.resolve({ ok: false, status: 404, json: () => Promise.resolve({}), text: () => Promise.resolve('') });
    },
    localStorage: {
      getItem: k => (storageMap.has(k) ? storageMap.get(k) : null),
      setItem: (k, v) => { storageMap.set(k, String(v)); },
      removeItem: k => { storageMap.delete(k); },
      clear: () => { storageMap.clear(); }
    },
    sessionStorage: {
      getItem: k => (sessionMap.has(k) ? sessionMap.get(k) : null),
      setItem: (k, v) => { sessionMap.set(k, String(v)); },
      removeItem: k => { sessionMap.delete(k); },
      clear: () => { sessionMap.clear(); }
    },
    document: {
      readyState: 'complete',
      body,
      documentElement: docEl,
      head: makeDomNode('head'),
      title: 'Mzansi Pathways',
      getElementById: getEl,
      querySelector: () => null,
      querySelectorAll: () => [],
      createElement: (tag) => makeDomNode(tag),
      createTextNode: (t) => ({ textContent: String(t) }),
      createTreeWalker: () => ({ nextNode: () => null }),
      addEventListener: () => {},
      removeEventListener: () => {},
      execCommand: () => true
    }
  };
  ctx.window = ctx;
  ctx.self = ctx;
  ctx.globalThis = ctx;
  vm.createContext(ctx);

  const scripts = getIndexScripts();
  assert.ok(scripts.length >= 25, `Expected >=25 index.html scripts, got ${scripts.length}`);
  for (const rel of scripts) {
    const code = fs.readFileSync(path.join(ROOT, rel), 'utf8');
    vm.runInContext(code, ctx, { filename: rel });
  }
  return { ctx, getEl, scripts };
}

test('All 28 index.html scripts boot cleanly and all 5 main tabs render without ReferenceError or fallback', () => {
  const { ctx, getEl } = bootAllIndexScriptsInVm();
  const mainEl = getEl('app-main');
  assert.ok(typeof ctx.render === 'function', 'global render() must exist');

  const tabs = ['results', 'careers', 'study', 'plan', 'work'];
  for (const tab of tabs) {
    vm.runInContext(`state.tab = ${JSON.stringify(tab)}; render();`, ctx);
    const html = mainEl.innerHTML || '';
    assert.ok(html.length > 500, `Tab "${tab}" rendered unexpectedly short HTML (${html.length} chars)`);
    assert.ok(!html.includes('This screen could not load.'), `Tab "${tab}" hit emergency error fallback!`);
    assert.ok(!html.includes('ReferenceError'), `Tab "${tab}" leaked ReferenceError into DOM`);
  }
});

test('Institutions drawer collapses 0-match / unloaded institutions into Other institutions', async () => {
  const { ctx, getEl } = bootAllIndexScriptsInVm();
  if (ctx.MZDATA && typeof ctx.MZDATA.load === 'function') await ctx.MZDATA.load();
  const mainEl = getEl('app-main');
  vm.runInContext(`state.tab = 'study'; state.instOpen = true; state.instQ = ''; state.instProv = ''; state.instType = ''; state.instMatchOnly = false; render();`, ctx);
  const html = mainEl.innerHTML || '';
  assert.ok(html.includes('inst-other-drawer'), 'Expected collapsible inst-other-drawer for 0-match/unloaded institutions');
  assert.ok(html.includes('Other institutions'), 'Expected "Other institutions" summary text');
});

test('Step 2 university ranking highlights Near home province and sets data-study-mode accurately', async () => {
  const { ctx, getEl } = bootAllIndexScriptsInVm();
  if (ctx.MZDATA && typeof ctx.MZDATA.load === 'function') await ctx.MZDATA.load();
  const mainEl = getEl('app-main');
  vm.runInContext(`
    state.province = 'Mpumalanga';
    state.tab = 'study';
    state.studyF = {};
    state.subjects = [
      { name: 'English Home Language', mark: 52, isHL: true },
      { name: 'IsiZulu First Additional Language', mark: 55, isFAL: true },
      { name: 'Mathematical Literacy', mark: 55 },
      { name: 'Life Orientation', mark: 65, isLO: true },
      { name: 'Geography', mark: 50 },
      { name: 'History', mark: 52 },
      { name: 'Tourism', mark: 54 }
    ];
    render();
  `, ctx);
  const html = mainEl.innerHTML || '';
  assert.ok(html.includes('id="study-unis"'), 'Expected Step 2 university ranking section');
  assert.ok(html.includes('Near home'), 'Expected Near home badge for home province institution');
  assert.ok(/data-study-uni="[^"]+"\s+data-study-mode="(yes|close|all)"/.test(html), 'Expected explicit data-study-mode on university rows');
});

test('Saved Study Paths courses show active toggle state and export into Dossier & Family Talk Script', () => {
  const { ctx, getEl } = bootAllIndexScriptsInVm();
  const mainEl = getEl('app-main');
  const firstId = vm.runInContext(`MZCAT.load().flat[0].id`, ctx);
  const firstName = vm.runInContext(`MZCAT.load().flat[0].name`, ctx);
  const firstInst = vm.runInContext(`MZCAT.load().flat[0].institutionId`, ctx);
  vm.runInContext(`state.studyPlanPicks = [${JSON.stringify(firstId)}]; state.tab = 'study'; state.studyF = { inst: ${JSON.stringify(firstInst)}, groupBy: 'flat', show: 'all', limit: 200 }; render();`, ctx);
  const html = mainEl.innerHTML || '';
  assert.ok(html.includes('✓ In my Plan'), 'Expected saved course button to display "✓ In my Plan"');
  assert.ok(html.includes('aria-pressed="true"'), 'Expected aria-pressed="true" on saved course button');
  const dossier = vm.runInContext(`buildFamilyDossier()`, ctx);
  const talk = vm.runInContext(`buildFamilyTalkScript()`, ctx);
  assert.ok(dossier.includes('SAVED STUDY PATHS COURSES (1)') && dossier.includes(firstName), 'Expected saved course in Family Dossier');
  assert.ok(talk.includes('Saved Course:') && talk.includes(firstName), 'Expected saved course in Family Talk Script');
});

test('RFC 5545 .ics export includes DTEND month rollover and copyTextSafe falls back cleanly on rejection', async () => {
  const { ctx } = bootAllIndexScriptsInVm();
  const ics = ctx.mzDeadlineIcs.buildIcs([
    { id: 'funza-2027', title: 'Funza Lushaka', date: '2026-11-30', notes: 'Verify on eservices.gov.za' }
  ]);
  assert.ok(ics.includes('DTSTART;VALUE=DATE:20261130\r\nDTEND;VALUE=DATE:20261201\r\n'), 'Expected RFC 5545 DTEND next-day rollover');
  ctx.navigator.clipboard = { writeText: () => Promise.reject(new Error('Permission denied')) };
  const ok = await ctx.mzCopyTextSafe('hello', 'copied', 'failed');
  assert.equal(ok, true, 'Expected copyTextSafe to fall back cleanly to execCommand when clipboard.writeText rejects');
});

test('MZStorage.repairState preserves blank/null marks without coercing to 0 and preserves valid 0/decimal marks', () => {
  const { ctx } = bootAllIndexScriptsInVm();
  const s = {
    subjects: [
      { name: 'English Home Language', mark: null, isHomeLanguage: true },
      { name: 'Mathematics', mark: '' },
      { name: 'Physical Sciences', mark: 0 },
      { name: 'Life Orientation', mark: '72,5%', isLifeOrientation: true },
      { name: 'IsiZulu FAL', mark: 120, isFAL: true }
    ]
  };
  ctx.MZStorage.repairState(s, [], []);
  assert.equal(s.subjects[0].mark, null, 'null mark must stay null on reload');
  assert.equal(s.subjects[1].mark, null, 'empty string mark must stay null on reload');
  assert.equal(s.subjects[2].mark, 0, 'explicit 0 mark must remain 0');
  assert.equal(s.subjects[3].mark, 72.5, 'SA decimal comma mark must parse to 72.5');
  assert.equal(s.subjects[4].mark, null, 'out-of-range mark > 100 must be rejected as null by parseMark');
  assert.equal(s.subjects[4].isFAL, true, 'isFAL flag must be preserved');
});

test('MZFreshness.summarize classifies loaded vs unloaded institutions honestly', async () => {
  const { ctx } = bootAllIndexScriptsInVm();
  assert.ok(ctx.MZFreshness && typeof ctx.MZFreshness.summarize === 'function', 'MZFreshness.summarize must exist');
  const loaded = (ctx.MZDATA && typeof ctx.MZDATA.load === 'function') ? await ctx.MZDATA.load() : null;
  const insts = (loaded && Array.isArray(loaded.institutions)) ? loaded.institutions : (ctx.MZCAT.load().institutions || []);
  const cat = ctx.MZCAT.load();
  const sum = ctx.MZFreshness.summarize(insts, cat, { generatedAt: '2026-11-28' });
  assert.equal(sum.totalInstitutions, insts.length);
  assert.ok(sum.loadedInstitutions >= 25, `Expected >=25 loaded institutions, got ${sum.loadedInstitutions}`);
  assert.ok(sum.totalProgrammes >= 500, `Expected >=500 total programmes, got ${sum.totalProgrammes}`);
  assert.ok(sum.rows.every(r => r.badge && r.lastChecked), 'Every freshness row must have an explicit icon+text badge and lastChecked label');
});

test('MZWhatIf.rankSubjectBoosts simulates +10% mark lifts without mutating saved subjects', () => {
  const { ctx } = bootAllIndexScriptsInVm();
  assert.ok(ctx.MZWhatIf && typeof ctx.MZWhatIf.rankSubjectBoosts === 'function', 'MZWhatIf.rankSubjectBoosts must exist');
  const subs = [
    { name: 'English Home Language', mark: 55, isHomeLanguage: true },
    { name: 'IsiZulu First Additional Language', mark: 58 },
    { name: 'Mathematics', mark: 50 },
    { name: 'Physical Sciences', mark: 48 },
    { name: 'Life Orientation', mark: 70, isLifeOrientation: true },
    { name: 'Geography', mark: 55 },
    { name: 'Accounting', mark: 52 }
  ];
  const before = JSON.stringify(subs);
  const res = ctx.MZWhatIf.rankSubjectBoosts(subs, ctx, ctx.MZCAT, 10);
  assert.equal(JSON.stringify(subs), before, 'rankSubjectBoosts must never mutate input subjects');
  assert.equal(res.complete, true);
  assert.equal(res.impacts.length, 6, 'Life Orientation must be excluded from subject boosts');
  assert.ok(res.impacts.some(x => x.deltaCourses > 0), 'Expected at least one subject +10% lift to unlock additional courses');
});

test('MZSubjectGuard.compareMathSwitch detects courses closing on Mathematics -> Mathematical Literacy without mutating input', () => {
  const { ctx } = bootAllIndexScriptsInVm();
  assert.ok(ctx.MZSubjectGuard && typeof ctx.MZSubjectGuard.compareMathSwitch === 'function', 'MZSubjectGuard must exist');
  const subs = [
    { name: 'English Home Language', mark: 72, isHomeLanguage: true },
    { name: 'IsiZulu First Additional Language', mark: 70 },
    { name: 'Mathematics', mark: 72 },
    { name: 'Physical Sciences', mark: 70 },
    { name: 'Life Orientation', mark: 75, isLifeOrientation: true },
    { name: 'Geography', mark: 68 },
    { name: 'Accounting', mark: 70 }
  ];
  const before = JSON.stringify(subs);
  const res = ctx.MZSubjectGuard.compareMathSwitch(subs, ctx, ctx.MZCAT);
  assert.equal(JSON.stringify(subs), before, 'compareMathSwitch must never mutate input subjects');
  assert.equal(res.complete, true);
  assert.equal(res.currentKind, 'Mathematics');
  assert.ok(res.diff < 0, `Switching Mathematics (72%) -> Mathematical Literacy should close courses, got diff=${res.diff}`);
});

test('MZBursaryMatch.matchRoutes ranks official bursaries accurately for low-income Bachelor STEM profile', () => {
  const { ctx } = bootAllIndexScriptsInVm();
  assert.ok(ctx.MZBursaryMatch && typeof ctx.MZBursaryMatch.matchRoutes === 'function', 'MZBursaryMatch must exist');
  const doc = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'bursaries.json'), 'utf8'));
  const subs = [
    { name: 'English Home Language', mark: 72, isHomeLanguage: true },
    { name: 'IsiZulu First Additional Language', mark: 70 },
    { name: 'Mathematics', mark: 72 },
    { name: 'Physical Sciences', mark: 70 },
    { name: 'Life Orientation', mark: 75, isLifeOrientation: true },
    { name: 'Geography', mark: 68 },
    { name: 'Accounting', mark: 70 }
  ];
  const rows = ctx.MZBursaryMatch.matchRoutes(doc.bursaries, { incomeBand: 'under_350k', subjects: subs });
  assert.equal(rows.length, doc.bursaries.length);
  assert.equal(rows[0].id, 'nsfas', 'Low-income profile should rank NSFAS first');
  assert.ok(rows.every(r => r.officialUrl.startsWith('https://') && r.badge && r.reason), 'Every matched bursary must carry an HTTPS portal URL, badge, and reason');
});

test('v147 Study empty state offers 1-tap reset button and MZFreshness distinguishes pending_review rows', () => {
  const { ctx, getEl } = bootAllIndexScriptsInVm();
  const mainEl = getEl('app-main');
  vm.runInContext(`state.tab = 'study'; state.studyF = { q: 'zzzzzz_no_such_course_999' }; render();`, ctx);
  const html = mainEl.innerHTML || '';
  assert.ok(html.includes('data-empty-reset-study="1"'), 'Expected 1-tap Clear all filters button in Study 0-results state');
  const sum = ctx.MZFreshness.summarize(
    [{ id: 'up', name: 'University of Pretoria', short: 'UP', province: 'Gauteng', type: 'University' }],
    { institutions: [{ id: 'up', programmes: [{ id: 'up_cs', status: 'pending_review', updatedAt: '2026-11-28' }] }] },
    {}
  );
  assert.ok(sum.rows[0].badge.includes('Official (pending review: 1)'), 'Expected pending_review badge, got: ' + sum.rows[0].badge);
});

test('v148 TVET college cards link to national DHET TVET programmes instead of showing None loaded yet', async () => {
  const { ctx, getEl } = bootAllIndexScriptsInVm();
  if (ctx.MZDATA && typeof ctx.MZDATA.load === 'function') await ctx.MZDATA.load();
  const mainEl = getEl('app-main');
  vm.runInContext(`state.tab = 'study'; state.instOpen = true; state.instType = 'TVET'; state.instQ = ''; state.instProv = ''; state.instMatchOnly = false; render();`, ctx);
  const html = mainEl.innerHTML || '';
  assert.ok(html.includes('data-study-inst="tvet_national"'), 'TVET college cards should link to national DHET TVET courses');
  assert.ok(html.includes('national DHET TVET courses'), 'TVET college cards should explain national DHET TVET courses');
  assert.ok(!html.includes('CONTRIBUTING.md'), 'TVET college cards must not show developer CONTRIBUTING.md text');
});

test('v149 MZFreshness recognizes national TVET coverage for individual TVET colleges', () => {
  const { ctx } = bootAllIndexScriptsInVm();
  const cat = ctx.MZCAT.load();
  const sum = ctx.MZFreshness.summarize(
    [{ id: 'cct', name: 'College of Cape Town (TVET)', short: 'CCT', province: 'Western Cape', type: 'TVET' }],
    cat,
    {}
  );
  assert.ok(sum.rows[0].badge.includes('National TVET (16 courses)'), 'Expected TVET college to show National TVET coverage, got: ' + sum.rows[0].badge);
});
