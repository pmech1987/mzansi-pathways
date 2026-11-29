/* Mzansi Pathways — Offline Subject Boost / Rewrite Impact Simulator (v142).
   Strict-CSP & Trusted-Types safe: pure DOM nodes (createElement + textContent), zero raw HTML sinks.
   Simulates +5% or +10% subject mark improvements in memory without modifying the learner's saved marks. */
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

  function rankSubjectBoosts(subjects, engine, cat, delta) {
    var subs = Array.isArray(subjects) ? subjects : [];
    var step = Number(delta) || 10;
    if (!cat || typeof cat.query !== 'function' || !subs.length) {
      return { baseline: 0, delta: step, complete: false, impacts: [] };
    }
    var baseQ = cat.query(subs, engine, { show: 'yes' });
    var complete = !!(baseQ && baseQ.me && baseQ.me.nsc && baseQ.me.nsc.complete);
    var baseline = (baseQ && Array.isArray(baseQ.rows)) ? baseQ.rows.length : 0;
    var impacts = [];

    for (var i = 0; i < subs.length; i++) {
      var s = subs[i];
      if (!s || s.isLifeOrientation || s.isLO) continue;
      if (String(s.name || '').toLowerCase() === 'life orientation') continue;
      var raw = s.mark;
      if (raw === null || raw === undefined || String(raw).trim() === '') continue;
      var cur = Number(raw);
      if (!Number.isFinite(cur) || cur >= 100) continue;
      var nextMark = Math.min(100, cur + step);
      var cloned = subs.map(function (x, idx) {
        return idx === i ? Object.assign({}, x, { mark: nextMark }) : Object.assign({}, x);
      });
      var q2 = cat.query(cloned, engine, { show: 'yes' });
      var newTotal = (q2 && Array.isArray(q2.rows)) ? q2.rows.length : baseline;
      var gain = Math.max(0, newTotal - baseline);
      impacts.push({
        name: String(s.name || 'Subject'),
        fromMark: cur,
        toMark: nextMark,
        deltaCourses: gain,
        newTotal: newTotal
      });
    }

    impacts.sort(function (a, b) {
      return (b.deltaCourses - a.deltaCourses) || (a.fromMark - b.fromMark) || a.name.localeCompare(b.name);
    });
    return { baseline: baseline, delta: step, complete: complete, impacts: impacts };
  }

  function readSavedSubjects() {
    try {
      var raw = localStorage.getItem('mzansi_pathways_v2_state');
      if (raw) {
        var st = JSON.parse(raw);
        if (st && Array.isArray(st.subjects) && st.subjects.length) return st.subjects;
      }
    } catch (_) {}
    if (root.state && Array.isArray(root.state.subjects)) return root.state.subjects;
    return [];
  }

  function mountWhatIf() {
    var host = document.getElementById('v94-smart-tools');
    if (!host || document.getElementById('v142-boost-box')) return;

    var box = el('details', { id: 'v142-boost-box', className: 'v97-backup-box v101-mt8 mz-boost-box' });
    box.appendChild(el('summary', { className: 'v97-backup-title v105-acc-summary' }, 'Which Subject Unlocks the Most Courses? (Rewrite / Boost Simulator)'));
    box.appendChild(el('p', { className: 'v97-backup-desc' }, 'Test a +5% or +10% lift on each subject without changing your saved marks. Shows which subject to prioritise for finals or Second Chance Matric.'));

    var ctrl = el('div', { className: 'mz-fresh-filters', role: 'group', 'aria-label': 'Simulated mark lift' });
    var out = el('div', { id: 'v142-boost-out', className: 'mz-boost-list', role: 'status', 'aria-live': 'polite' });
    box.appendChild(ctrl);
    box.appendChild(out);
    host.appendChild(box);

    var step = 10;
    var btns = {};

    function runSim() {
      while (out.firstChild) out.removeChild(out.firstChild);
      var subs = readSavedSubjects();
      var res = rankSubjectBoosts(subs, root, root.MZCAT, step);
      if (!res.complete) {
        out.appendChild(el('div', { className: 'mz-fresh-empty' }, 'Enter all 7 NSC marks on the Home tab first so we can simulate your exact course unlocks.'));
        return;
      }
      out.appendChild(el('div', { className: 'mz-boost-base' }, 'Current likely courses: ' + res.baseline + ' · Simulating +' + res.delta + '% on one subject at a time:'));
      var top = res.impacts.slice(0, 6);
      if (!top.length) {
        out.appendChild(el('div', { className: 'mz-fresh-empty' }, 'All non-LO subjects are already at 100%.'));
        return;
      }
      top.forEach(function (item) {
        var row = el('div', { className: 'mz-fresh-row' });
        var left = el('div', { className: 'mz-fresh-left' });
        left.appendChild(el('div', { className: 'mz-fresh-name' }, item.name));
        left.appendChild(el('div', { className: 'mz-fresh-meta' }, item.fromMark + '% → ' + item.toMark + '% (total: ' + item.newTotal + ' likely courses)'));
        var badgeCls = item.deltaCourses > 0 ? 'mz-fresh-badge mz-fresh-verified' : 'mz-fresh-badge mz-fresh-unloaded';
        var badgeTxt = item.deltaCourses > 0 ? ('+' + item.deltaCourses + ' courses unlocked') : 'No new courses';
        row.appendChild(left);
        row.appendChild(el('span', { className: badgeCls }, badgeTxt));
        out.appendChild(row);
      });
    }

    [[5, '+5% lift'], [10, '+10% lift']].forEach(function (pair) {
      var b = el('button', { type: 'button', className: 'mz-fresh-btn', 'aria-pressed': pair[0] === step ? 'true' : 'false' }, pair[1]);
      b.addEventListener('click', function () {
        step = pair[0];
        Object.keys(btns).forEach(function (k) { btns[k].setAttribute('aria-pressed', Number(k) === step ? 'true' : 'false'); });
        runSim();
      });
      btns[pair[0]] = b;
      ctrl.appendChild(b);
    });

    var calcBtn = el('button', { type: 'button', id: 'v142-boost-run', className: 'v97-btn-primary' }, 'Calculate Best Subject');
    calcBtn.addEventListener('click', runSim);
    ctrl.appendChild(calcBtn);

    box.addEventListener('toggle', function () { if (box.open && !out.childNodes.length) runSim(); });
  }

  root.MZWhatIf = {
    rankSubjectBoosts: rankSubjectBoosts,
    mount: mountWhatIf
  };

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountWhatIf);
    else mountWhatIf();
  }
})(typeof window !== 'undefined' ? window : globalThis);
