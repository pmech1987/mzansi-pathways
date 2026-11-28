/* Mzansi Pathways — Offline Funding & Bursary Route Matcher (v144).
   Strict-CSP & Trusted-Types safe: pure DOM nodes (createElement + textContent), zero raw HTML sinks.
   Uses ONLY verified entries from data/bursaries.json + learner profile (income band, NSC pass, subjects).
   Never invents bursary rand amounts, closing dates, or unverified eligibility promises. */
(function (root) {
  'use strict';

  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (k === 'className') n.className = attrs[k];
        else n.setAttribute(k, attrs[k]);
      });
    }
    if (text != null) n.textContent = String(text);
    return n;
  }

  function hasMarkAtLeast(subs, pattern, minMark) {
    return (subs || []).some(function (s) {
      if (!s || s.mark === null || s.mark === undefined) return false;
      var m = Number(s.mark);
      return Number.isFinite(m) && m >= minMark && pattern.test(String(s.name || '').trim());
    });
  }

  function matchRoutes(bursaries, profile) {
    var list = Array.isArray(bursaries) ? bursaries : [];
    var prof = profile || {};
    var subs = Array.isArray(prof.subjects) ? prof.subjects : [];
    var income = String(prof.incomeBand || '');
    var nsc = prof.nsc || (typeof root.evaluateNsc === 'function' ? root.evaluateNsc(subs) : { passLevel: '', aps: null });
    var pass = String(nsc.passLevel || '');
    var isBachelor = /bachelor/i.test(pass);
    var isDiploma = /diploma/i.test(pass);
    var aps = Number(nsc.aps);
    var strongStemOrAcc = hasMarkAtLeast(subs, /^mathematics$/i, 60) || hasMarkAtLeast(subs, /^physical sciences?$/i, 60) || hasMarkAtLeast(subs, /^accounting$/i, 60);

    var ranked = list.map(function (b) {
      var id = String(b.id || '');
      var tier = 'indicative';
      var badge = '◔ Check official rules';
      var reason = b.summary || '';
      var score = 1;

      if (id === 'nsfas') {
        if (/sassa|350|under_350|low/i.test(income) || !income) {
          tier = 'verified';
          badge = '✓ Priority route to check';
          reason = 'Public university & TVET bursary route (confirm household income rules & SASSA/SARS checks on nsfas.org.za).';
          score = 5;
        } else if (/600|missing|middle/i.test(income)) {
          tier = 'verified';
          badge = '✓ Check NSFAS loan scheme';
          reason = 'Household income may fall in the Missing Middle loan band — verify current criteria directly on nsfas.org.za.';
          score = 4;
        } else {
          tier = 'unloaded';
          badge = '○ Check income threshold';
          reason = 'Selected income band is above the standard NSFAS bursary threshold — verify exceptions on nsfas.org.za.';
          score = 1;
        }
      } else if (id === 'funza_lushaka') {
        if (isBachelor) {
          tier = 'verified';
          badge = '✓ Meets BEd pass type';
          reason = 'Your Bachelor pass meets the general entry level for a 4-year BEd teaching degree (service obligation applies).';
          score = 4;
        } else {
          tier = 'indicative';
          badge = '◔ Needs Bachelor pass';
          reason = 'Funza Lushaka funds 4-year BEd / PGCE teaching routes (requires Bachelor pass or prior degree).';
          score = 2;
        }
      } else if (id === 'seta_learnerships') {
        tier = 'verified';
        badge = '✓ Open route (no uni APS)';
        reason = 'SETA learnerships, apprenticeships & bursaries do not require university APS — check sector SETAs via DHET.';
        score = (!isBachelor && !isDiploma) ? 5 : 3;
      } else if (id === 'employer_bursaries') {
        if (isBachelor && strongStemOrAcc) {
          tier = 'verified';
          badge = '✓ Strong scarce-skills fit';
          reason = 'Your Maths/Science/Accounting marks (60%+) align with common corporate scarce-skills bursaries (confirm each employer\'s page).';
          score = 4;
        } else {
          tier = 'indicative';
          badge = '◔ Check employer criteria';
          reason = b.summary || 'Companies fund scarce-skills study; check each company\'s official careers page.';
          score = 2;
        }
      } else if (id === 'university_funds') {
        if ((isBachelor || isDiploma) && Number.isFinite(aps) && aps >= 30) {
          tier = 'verified';
          badge = '✓ Check merit & aid office';
          reason = 'With APS ' + aps + ', check each university\'s merit bursary & financial aid office when applying.';
          score = 3;
        } else {
          tier = 'indicative';
          badge = '◔ Ask financial aid office';
          reason = b.summary || 'Ask each institution\'s financial aid office about internal bursaries and fee assistance.';
          score = 2;
        }
      }

      return {
        id: id,
        name: b.name || id,
        type: b.type || '',
        tier: tier,
        badge: badge,
        reason: reason,
        note: b.note || '',
        officialUrl: (typeof b.officialUrl === 'string' && b.officialUrl.indexOf('https://') === 0) ? b.officialUrl : '',
        lastVerifiedAt: b.lastVerifiedAt || '',
        score: score
      };
    });

    ranked.sort(function (a, b) {
      return (b.score - a.score) || String(a.name).localeCompare(String(b.name));
    });
    return ranked;
  }

  function readSavedProfile() {
    try {
      var raw = localStorage.getItem('mzansi_pathways_v2_state');
      if (raw) {
        var st = JSON.parse(raw);
        if (st && typeof st === 'object') return st;
      }
    } catch (_) {}
    return (root.state && typeof root.state === 'object') ? root.state : {};
  }

  function mountBursaryMatch() {
    var host = document.getElementById('v94-smart-tools');
    if (!host || document.getElementById('v144-bursary-box')) return;

    var box = el('details', { id: 'v144-bursary-box', className: 'v97-backup-box v101-mt8 mz-bursary-box' });
    box.appendChild(el('summary', { className: 'v97-backup-title v105-acc-summary' }, 'Funding & Bursary Routes That Fit Your Profile'));
    box.appendChild(el('p', { className: 'v97-backup-desc' }, 'Official South African funding channels ranked for your income band, NSC pass level, and subjects. Always confirm current closing dates and criteria on the funder\'s official portal.'));

    var out = el('div', { id: 'v144-bursary-out', className: 'mz-boost-list', role: 'status', 'aria-live': 'polite' });
    box.appendChild(out);
    host.appendChild(box);

    var loadedOnce = false;

    function renderRows(bursaries) {
      while (out.firstChild) out.removeChild(out.firstChild);
      var prof = readSavedProfile();
      var rows = matchRoutes(bursaries, prof);
      if (!rows.length) {
        out.appendChild(el('div', { className: 'mz-fresh-empty' }, 'No official bursary records loaded yet.'));
        return;
      }
      rows.forEach(function (r) {
        var row = el('div', { className: 'mz-fresh-row' });
        var left = el('div', { className: 'mz-fresh-left' });
        left.appendChild(el('div', { className: 'mz-fresh-name' }, r.name + (r.type ? ' · ' + r.type : '')));
        left.appendChild(el('div', { className: 'mz-fresh-meta' }, r.reason));
        if (r.note) left.appendChild(el('div', { className: 'mz-fresh-meta' }, r.note));
        var right = el('div', { className: 'mz-bursary-actions' });
        right.appendChild(el('span', { className: 'mz-fresh-badge mz-fresh-' + r.tier }, r.badge));
        if (r.officialUrl) {
          var link = el('a', {
            href: r.officialUrl,
            target: '_blank',
            rel: 'noopener noreferrer',
            className: 'mz-fresh-btn mz-bursary-link'
          }, 'Official portal ↗');
          right.appendChild(link);
        }
        row.appendChild(left);
        row.appendChild(right);
        out.appendChild(row);
      });
    }

    function hydrate() {
      loadedOnce = true;
      var fetchP = (typeof fetch === 'function')
        ? fetch('./data/bursaries.json').then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; })
        : Promise.resolve(null);
      fetchP.then(function (doc) {
        var list = (doc && Array.isArray(doc.bursaries)) ? doc.bursaries : [];
        renderRows(list);
      }).catch(function () {});
    }

    box.addEventListener('toggle', function () { if (box.open && !loadedOnce) hydrate(); });
  }

  root.MZBursaryMatch = {
    matchRoutes: matchRoutes,
    mount: mountBursaryMatch
  };

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountBursaryMatch);
    else mountBursaryMatch();
  }
})(typeof window !== 'undefined' ? window : globalThis);
