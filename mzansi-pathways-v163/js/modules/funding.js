/* Mzansi Pathways — Funding, NSFAS Pre-Check, Deadlines & Institutions Module (Step 2 of app.js modular split).
   Strict-CSP & Trusted-Types safe: returns HTML strings for Trusted Types rendering, zero inline handlers. */
(function (root) {
  'use strict';

  function esc(s) {
    return String(s || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  // Deadlines are stored as ISO dates (YYYY-MM-DD). Badge from the real date; words only for free-text values.
  function getDeadlineBadge(deadlineStr, now) {
    var raw = String(deadlineStr || '').trim();
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(raw);
    if (m) {
      var ref = now instanceof Date ? now : new Date();
      var today = Date.UTC(ref.getFullYear(), ref.getMonth(), ref.getDate());
      var days = Math.round((Date.UTC(+m[1], +m[2] - 1, +m[3]) - today) / 86400000);
      if (days < 0) return { label: 'Closed (check next intake)', cls: 'bg-rose-50 text-rose-800 border-rose-200', days: days };
      if (days === 0) return { label: 'Closes today', cls: 'bg-rose-50 text-rose-800 border-rose-300', days: days };
      if (days <= 30) return { label: 'Closes in ' + days + (days === 1 ? ' day' : ' days'), cls: 'bg-amber-50 text-amber-900 border-amber-200', days: days };
      return { label: 'Open', cls: 'bg-emerald-50 text-emerald-800 border-emerald-200', days: days };
    }
    var s = raw.toLowerCase();
    if (s.includes('rolling') || s.includes('open')) {
      return { label: 'Open / Rolling', cls: 'bg-emerald-50 text-emerald-800 border-emerald-200' };
    }
    return { label: 'Check closing date', cls: 'bg-slate-100 text-slate-700 border-slate-200' };
  }

  // NSFAS rules for 2027 (nsfas.org.za, 2027 cycle): bursary at R350 000 or less a year (gross household income);
  // R600 000 or less for students with disabilities; SASSA grant recipients qualify automatically; a NEW loan for
  // households between R350 000 and R600 000. The 2027 window ran 18 Sep - 31 Oct 2026 (no extension).
  var NSFAS_CYCLE = { year: 2027, opened: '2026-09-18', closed: '2026-10-31' };
  function nsfasWindowNote(now) {
    var today = (now instanceof Date ? now : new Date()).toISOString().slice(0, 10);
    if (today > NSFAS_CYCLE.closed) return ' NSFAS applications for ' + NSFAS_CYCLE.year + ' closed on 31 October 2026. The next round usually opens in September; if you already applied, check your status on myNSFAS.';
    if (today >= NSFAS_CYCLE.opened) return ' NSFAS ' + NSFAS_CYCLE.year + ' applications are open until 31 October 2026. Applying is free.';
    return '';
  }
  function getNsfasPreCheck(incomeBand, now) {
    var inc = Number(incomeBand) || 0;
    var when = nsfasWindowNote(now);
    if (inc <= 350000) {
      return {
        band: 'NSFAS bursary range (R350 000 or less a year)',
        detail: 'Your household income is within the NSFAS bursary limit for public universities and TVET colleges. SASSA grant recipients qualify automatically. You still need to be accepted to study, and NSFAS checks income itself.' + when,
        cls: 'border-l-emerald-700'
      };
    }
    if (inc <= 600000) {
      return {
        band: 'NSFAS loan range (R350 001 to R600 000 a year)',
        detail: 'Too high for the NSFAS bursary, but you may qualify for the new NSFAS student loan. Students with a disability qualify for the bursary up to R600 000. Also look at Funza Lushaka (teaching), SETA bursaries and university merit awards.' + when,
        cls: 'border-l-amber-600'
      };
    }
    return {
      band: 'Above NSFAS limits (more than R600 000 a year)',
      detail: 'Look at company and industry bursaries, SETA learnerships (you earn while you learn), merit scholarships, and lower-cost colleges close to home.',
      cls: 'border-l-slate-700'
    };
  }


  function getDaysUntilIso(iso) {
    var m = String(iso || '').match(/^(\d{4}-\d{2}-\d{2})$/);
    if (!m) return null;
    var t = new Date();
    t.setHours(0, 0, 0, 0);
    return Math.round((new Date(m[1] + 'T00:00:00').getTime() - t.getTime()) / 86400000);
  }

  function renderFunding(bursaries) {
    var b = Array.isArray(bursaries) ? bursaries : [];
    if (!b.length) return '';
    return '<details open class="mt-4 bg-white rounded-3xl p-4 border border-slate-200 shadow-sm"><summary class="font-extrabold text-sm cursor-pointer min-h-[44px] flex items-center">Funding &amp; bursaries (' + b.length + ')</summary><div class="space-y-2 mt-2 text-xs">' +
      b.map(function (x) {
        return '<div class="p-3 rounded-xl bg-slate-50 border border-slate-200"><div class="font-extrabold">' + esc(x.name) + ' <span class="text-[10px] font-bold text-slate-500">' + esc(x.type) + '</span></div><div>' + esc(x.summary) + '</div><div class="text-slate-600">' + esc(x.note) + '</div></div>';
      }).join('') +
      '<div class="text-[11px] font-bold text-amber-900">Amounts, criteria and deadlines are not shown until checked against the funder\'s official site. Never pay to apply.</div></div></details>';
  }

  function renderInstitutions(ctx) {
    var MZDATA = ctx.MZDATA;
    var state = ctx.state;
    var SAMPLE_PROGRAMMES = ctx.SAMPLE_PROGRAMMES || [];
    var all = (MZDATA && MZDATA.state && MZDATA.state.institutions) || [];
    if (!all.length) return '';
    var yr = state.intakeYear;
    var q = (state.instQ || '').trim().toLowerCase(), fp = state.instProv || '', ft = state.instType || '';
    var ins = all.filter(function (i) {
      return (!fp || i.province === fp) && (!ft || i.type === ft) && (!q || (i.name + ' ' + (i.short || '') + ' ' + i.province + ' ' + i.type).toLowerCase().includes(q));
    });
    var years = MZDATA.yearChoices();
    var cov = years.map(function (y) {
      var ps = SAMPLE_PROGRAMMES.filter(function (p) { return p.intakeYear === y; });
      return { y: y, n: ps.length, v: ps.filter(function (p) { return p.verificationStatus === 'verified'; }).length };
    });
    var catTotal = (root.MZCAT && root.MZCAT.load && root.MZCAT.load().flat) ? root.MZCAT.load().flat.length : 0;
    var catInsts = (root.MZCAT && root.MZCAT.institutionsWithData) ? root.MZCAT.institutionsWithData().length : 0;
    var nonEmptyCov = cov.filter(function (c) { return c.n > 0; });
    var covHtml = '<div class="p-3 rounded-xl bg-slate-50 border border-slate-200 text-[11px] space-y-1.5">' +
      '<div class="font-extrabold text-slate-800">' + (catTotal ? (catTotal + ' courses loaded across ' + catInsts + ' institutions (indicative — confirm on each official site)') : '76 South African public institutions listed') + '</div>' +
      (nonEmptyCov.length ? ('<div class="flex flex-wrap gap-1.5 pt-0.5">' + nonEmptyCov.map(function (c) {
        return '<button type="button" data-year-jump="' + c.y + '" class="px-2.5 py-1 rounded-lg border ' + (c.y === yr ? 'bg-slate-900 text-white border-slate-900' : 'bg-white text-slate-800 border-slate-300') + ' font-bold">' + c.y + ' intake (' + c.n + ')</button>';
      }).join('') + '</div>') : '') +
      '</div>';

    var hasCat = function (id) {
      return root.MZCAT && root.MZCAT.load().institutions.some(function (x) { return x.id === id && x.programmes.length; });
    };
    var matchByInst = {};
    var subsForMatch = (state && Array.isArray(state.subjects)) ? state.subjects : [];
    var nscComplete = false;
    if (root.MZCAT && typeof root.MZCAT.query === 'function' && typeof root.evaluateNsc === 'function') {
      try {
        var allQ = root.MZCAT.query(subsForMatch, root, { show: 'all' });
        nscComplete = !!(allQ && allQ.me && allQ.me.nsc && allQ.me.nsc.complete);
        (allQ.rows || []).forEach(function (r) {
          var iid = r.inst && r.inst.id;
          if (!iid) return;
          var b = matchByInst[iid] || (matchByInst[iid] = { yes: 0, close: 0, total: 0 });
          b.total++;
          if (r.ev.tier === 'qualify' || r.ev.tier === 'open') b.yes++;
          else if (r.ev.tier === 'close') b.close++;
        });
      } catch (e) {}
    }

    var card = function (i) {
      var progs = SAMPLE_PROGRAMMES.filter(function (p) { return p.institution.indexOf(i.name) === 0; });
      var thisYr = progs.filter(function (p) { return p.intakeYear === yr; });
      var ver = thisYr.filter(function (p) { return p.verificationStatus === 'verified'; }).length;
      var others = Array.from(new Set(progs.filter(function (p) { return p.intakeYear && p.intakeYear !== yr; }).map(function (p) { return p.intakeYear; }))).sort();
      var aps = i.type === 'TVET'
        ? esc(i.apsNote || "Use the college's own entry rules.")
        : i.apsMethod
          ? 'APS method loaded: ' + esc(i.apsMethod.replace(/_/g, ' ')) + '. Re-checked each year.'
          : 'This institution uses its own APS table. Use its official calculator.';
      var draft = i.listStatus === 'draft_unchecked'
        ? '<div class="text-[11px] font-bold text-amber-900 bg-amber-50 border border-amber-200 rounded-lg p-1.5">Draft list entry: name and province not yet checked against the official DHET list. Confirm on the DHET site before relying on it.</div>'
        : '';
      var link = i.officialUrl
        ? '<a href="' + esc(i.officialUrl) + '" target="_blank" rel="noopener noreferrer" class="px-3 py-2 rounded-xl bg-slate-900 text-white font-bold min-h-[44px] inline-flex items-center">Official website</a>'
        : '<a href="https://www.dhet.gov.za/" target="_blank" rel="noopener noreferrer" class="px-3 py-2 rounded-xl bg-slate-900 text-white font-bold min-h-[44px] inline-flex items-center">Find on DHET site</a>';
      var catInsts = root.MZCAT ? root.MZCAT.load().institutions : [];
      var ci = catInsts.find(function (x) { return x.id === i.id; }) || null;
      var isTvetFallback = false;
      if (!ci && i.type === 'TVET') {
        ci = catInsts.find(function (x) { return x.id === 'tvet_national'; }) || null;
        if (ci) isTvetFallback = true;
      }
      var targetInstId = isTvetFallback ? 'tvet_national' : i.id;
      var n = ci ? ci.programmes.length : 0;
      var deptCount = ci ? Array.from(new Set(ci.programmes.map(function (p) { return p.faculty; }))).length : 0;
      var m = matchByInst[targetInstId] || { yes: 0, close: 0, total: n };
      var matchBadge = '';
      if (n > 0) {
        if (isTvetFallback) {
          matchBadge = '<span class="ml-auto mr-2 px-2 py-0.5 rounded-full bg-teal-100 text-teal-900 border border-teal-300 text-[10px] font-bold whitespace-nowrap">' + (nscComplete && m.yes > 0 ? (m.yes + ' national TVET') : (n + ' TVET courses')) + '</span>';
        } else if (nscComplete && m.yes > 0) {
          matchBadge = '<span class="ml-auto mr-2 px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-900 border border-emerald-300 text-[10px] font-extrabold whitespace-nowrap">' + m.yes + ' match' + (m.close ? ' · ' + m.close + ' close' : '') + '</span>';
        } else if (nscComplete && m.close > 0) {
          matchBadge = '<span class="ml-auto mr-2 px-2 py-0.5 rounded-full bg-amber-100 text-amber-950 border border-amber-300 text-[10px] font-extrabold whitespace-nowrap">' + m.close + ' close</span>';
        } else {
          matchBadge = '<span class="ml-auto mr-2 px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 border border-slate-300 text-[10px] font-bold whitespace-nowrap">' + n + ' courses</span>';
        }
      }
      var catSummary = '<div><strong>Your match here:</strong> ' + (n
        ? (isTvetFallback
            ? (nscComplete ? (m.yes + ' likely qualify, ' + m.close + ' close across ' + n + ' national DHET TVET courses in ' + deptCount + ' departments — confirm campus availability with this college') : (n + ' national DHET TVET courses in ' + deptCount + ' departments — confirm campus availability with this college'))
            : (nscComplete ? (m.yes + ' likely qualify, ' + m.close + ' close (out of ' + n + ' courses in ' + deptCount + ' departments)') : (n + ' courses in ' + deptCount + ' departments — enter all 7 marks to see your matches')))
        : 'None loaded yet') + '</div>';
      var studyMode = nscComplete ? (m.yes > 0 ? 'yes' : (m.close > 0 ? 'close' : 'all')) : 'all';
      var seeLabel = isTvetFallback
        ? (nscComplete && m.yes > 0 ? ('See ' + m.yes + ' national TVET courses →') : ('See ' + n + ' national TVET courses →'))
        : (nscComplete && m.yes > 0 ? ('See my ' + m.yes + ' matching courses →') : (nscComplete && m.close > 0 ? ('See ' + m.close + ' close courses →') : ('See ' + n + ' courses →')));
      var seeBtn = (n > 0)
        ? '<button type="button" data-study-inst="' + esc(targetInstId) + '" data-study-mode="' + studyMode + '" class="px-3 py-2 rounded-xl bg-teal-700 text-white font-bold min-h-[44px]">' + seeLabel + '</button>'
        : '';

      return '<details class="rounded-xl bg-slate-50 border border-slate-200 p-2"><summary class="font-extrabold min-h-[44px] flex items-center gap-1 cursor-pointer"><span>' + esc(i.name) + ' <span class="ml-1 text-[10px] font-bold text-slate-500">' + esc(i.short) + ' · ' + esc(i.province) + '</span></span>' + matchBadge + '</summary>' +
        '<div class="space-y-1 pt-1 text-xs"><div><strong>Type:</strong> ' + esc(i.type) + '</div>' + draft + '<div>' + aps + '</div>' +
        catSummary +
        '<div><strong>' + yr + ' verified prospectus records:</strong> ' + thisYr.length + ' (' + ver + ' fully verified)' + (thisYr.length ? '' : ' - none yet, confirm with the institution') + '</div>' +
        (others.length ? '<div class="text-slate-600">Other years loaded: ' + others.join(', ') + '. Rules are for that year only.</div>' : '') +
        '<div class="flex flex-wrap gap-2 pt-1">' + link + seeBtn + '</div>' +
        '<div class="text-[11px] text-slate-500">Admission and campus offerings are decided by the institution. Always confirm on the official site.</div></div></details>';
    };

    var matchOnly = !!(state && state.instMatchOnly);
    if (matchOnly) {
      ins = ins.filter(function (i) {
        var m = matchByInst[i.id];
        return m && (nscComplete ? (m.yes > 0 || m.close > 0) : m.total > 0);
      });
    }
    var homeProv = String((root.MZSelectors && typeof root.MZSelectors.getHome === 'function' ? root.MZSelectors.getHome(state).province : (state && state.province)) || '').trim().toLowerCase();
    var nearHome = function (x) { return homeProv && String(x.province || '').toLowerCase() === homeProv ? 1 : 0; };
    ins.sort(function (a, b) {
      var ma = matchByInst[a.id] || { yes: 0, close: 0, total: 0 }, mb = matchByInst[b.id] || { yes: 0, close: 0, total: 0 };
      return (mb.yes - ma.yes) || (mb.close - ma.close) || (nearHome(mb.inst || b) - nearHome(ma.inst || a)) || ((hasCat(b.id) ? 1 : 0) - (hasCat(a.id) ? 1 : 0)) || String(a.name || '').localeCompare(String(b.name || ''));
    });
    var groups = Array.from(new Set(ins.map(function (i) { return i.type; })));
    var types = Array.from(new Set(all.map(function (i) { return i.type; })));
    var selCls = 'px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs font-bold';
    var matchBtnCls = matchOnly ? 'px-3 py-2 rounded-xl bg-emerald-700 text-white border border-emerald-700 text-xs font-extrabold' : 'px-3 py-2 rounded-xl bg-emerald-50 text-emerald-900 border border-emerald-300 text-xs font-bold';
    var filters = '<div class="flex flex-wrap gap-2"><input id="inst-search" type="text" value="' + esc(state.instQ || '') + '" aria-label="Search institutions" placeholder="Search name, province, type..." class="flex-1 min-w-[160px] px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs font-semibold" />' +
      '<select id="inst-prov" aria-label="Institution province" class="' + selCls + '"><option value="">All provinces</option>' + MZDATA.PROVINCES.map(function (v) { return '<option value="' + v + '" ' + (fp === v ? 'selected' : '') + '>' + v + '</option>'; }).join('') + '</select>' +
      '<select id="inst-type" aria-label="Institution type" class="' + selCls + '"><option value="">All types</option>' + types.map(function (v) { return '<option value="' + esc(v) + '" ' + (ft === v ? 'selected' : '') + '>' + esc(v) + '</option>'; }).join('') + '</select>' +
      '<button type="button" id="inst-match-only" aria-pressed="' + (matchOnly ? 'true' : 'false') + '" class="' + matchBtnCls + '">' + (matchOnly ? 'Showing where I match ✓' : 'Only where I match') + '</button></div>' +
      '<div class="text-[11px] text-slate-500">Showing ' + ins.length + ' of ' + all.length + (matchOnly ? ' (filtered to institutions where you qualify or are close)' : '') + '</div>';

    var hasActiveFilter = !!(q || fp || ft || matchOnly);
    var renderGrouped = function (list) {
      var grps = Array.from(new Set(list.map(function (i) { return i.type; })));
      return grps.map(function (g) {
        return '<div class="text-[11px] font-extrabold text-slate-500 uppercase pt-1">' + esc(g) + '</div>' + list.filter(function (i) { return i.type === g; }).map(card).join('');
      }).join('');
    };
    var body = '';
    if (!ins.length) {
      body = '<div class="text-xs text-slate-500">No institution matches. Clear the search or filters.</div>';
    } else if (hasActiveFilter) {
      body = renderGrouped(ins);
    } else {
      var primaryIns = ins.filter(function (i) {
        var m = matchByInst[i.id];
        return nscComplete ? (m && (m.yes > 0 || m.close > 0)) : hasCat(i.id);
      });
      var otherIns = ins.filter(function (i) { return primaryIns.indexOf(i) === -1; });
      if (primaryIns.length && otherIns.length) {
        body = renderGrouped(primaryIns) +
          '<details id="inst-other-drawer" class="mt-2 rounded-xl bg-slate-50 border border-slate-200 p-2"><summary class="font-bold text-xs text-slate-700 cursor-pointer min-h-[44px] flex items-center justify-between gap-2"><span>Other institutions (' + otherIns.length + ' — 0 matches or no prospectus loaded yet)</span><span class="text-[11px] text-slate-500 whitespace-nowrap">Show</span></summary><div class="space-y-2 pt-2">' + renderGrouped(otherIns) + '</div></details>';
      } else {
        body = renderGrouped(ins);
      }
    }

    return '<details id="inst-panel" ' + (state.instOpen ? 'open' : '') + ' class="mt-4 bg-white rounded-3xl p-4 border border-slate-200 shadow-sm"><summary class="font-extrabold text-sm cursor-pointer min-h-[44px] flex items-center"><span>Institutions</span>&nbsp;(' + all.length + ')</summary><div class="space-y-2 mt-2">' + covHtml + filters + body + '<div class="text-[11px] text-slate-500">Private colleges and SETAs are added once checked against official lists.</div></div></details>';
  }

  root.MZFunding = {
    getDeadlineBadge: getDeadlineBadge,
    getNsfasPreCheck: getNsfasPreCheck,
    getDaysUntilIso: getDaysUntilIso,
    renderFunding: renderFunding,
    renderInstitutions: renderInstitutions
  };
})(typeof window !== 'undefined' ? window : globalThis);
