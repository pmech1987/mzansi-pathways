/* Mzansi Pathways — Offline Grade 9/10/11 Subject-Choice Impact Guard (v143).
   Strict-CSP & Trusted-Types safe: pure DOM nodes (createElement + textContent), zero raw HTML sinks.
   Compares Mathematics vs Mathematical Literacy and With vs Without Physical Sciences without mutating saved marks. */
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

  function countCourses(subs, engine, cat) {
    var q = cat.query(subs, engine, { show: 'yes' });
    var rows = (q && Array.isArray(q.rows)) ? q.rows : [];
    var fields = {};
    for (var i = 0; i < rows.length; i++) {
      var f = rows[i].p && rows[i].p.field;
      if (f) fields[f] = (fields[f] || 0) + 1;
    }
    return {
      complete: !!(q && q.me && q.me.nsc && q.me.nsc.complete),
      count: rows.length,
      fields: fields
    };
  }

  function compareMathSwitch(subjects, engine, cat) {
    var subs = Array.isArray(subjects) ? subjects : [];
    if (!cat || typeof cat.query !== 'function' || !subs.length) {
      return { complete: false, currentKind: 'none', currentCount: 0, altCount: 0, diff: 0, direction: '' };
    }
    var base = countCourses(subs, engine, cat);
    var idxMath = subs.findIndex(function (s) { return s && /^mathematics$/i.test(String(s.name || '').trim()); });
    var idxLit = subs.findIndex(function (s) { return s && /^mathematical literacy$/i.test(String(s.name || '').trim()); });
    if (idxMath === -1 && idxLit === -1) {
      return { complete: base.complete, currentKind: 'none', currentCount: base.count, altCount: base.count, diff: 0, direction: '' };
    }
    var fromMath = idxMath !== -1;
    var targetIdx = fromMath ? idxMath : idxLit;
    var altName = fromMath ? 'Mathematical Literacy' : 'Mathematics';
    var cloned = subs.map(function (x, idx) {
      return idx === targetIdx ? Object.assign({}, x, { name: altName }) : Object.assign({}, x);
    });
    var alt = countCourses(cloned, engine, cat);
    return {
      complete: base.complete,
      currentKind: fromMath ? 'Mathematics' : 'Mathematical Literacy',
      altKind: altName,
      currentCount: base.count,
      altCount: alt.count,
      diff: alt.count - base.count,
      direction: fromMath ? 'Mathematics → Mathematical Literacy' : 'Mathematical Literacy → Mathematics'
    };
  }

  function comparePhysicalSciencesDrop(subjects, engine, cat) {
    var subs = Array.isArray(subjects) ? subjects : [];
    if (!cat || typeof cat.query !== 'function' || !subs.length) {
      return { complete: false, hasSci: false, currentCount: 0, altCount: 0, diff: 0 };
    }
    var base = countCourses(subs, engine, cat);
    var idxSci = subs.findIndex(function (s) { return s && /^physical sciences?$/i.test(String(s.name || '').trim()); });
    if (idxSci === -1) {
      return { complete: base.complete, hasSci: false, currentCount: base.count, altCount: base.count, diff: 0 };
    }
    var cloned = subs.map(function (x, idx) {
      return idx === idxSci ? Object.assign({}, x, { name: 'Business Studies' }) : Object.assign({}, x);
    });
    var alt = countCourses(cloned, engine, cat);
    return {
      complete: base.complete,
      hasSci: true,
      currentCount: base.count,
      altCount: alt.count,
      diff: alt.count - base.count
    };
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

  function mountSubjectGuard() {
    var host = document.getElementById('v94-smart-tools');
    if (!host || document.getElementById('v143-subject-guard-box')) return;

    var box = el('details', { id: 'v143-subject-guard-box', className: 'v97-backup-box v101-mt8 mz-guard-box' });
    box.appendChild(el('summary', { className: 'v97-backup-title v105-acc-summary' }, 'Before You Drop Maths or Physical Sciences (Subject-Choice Guard)'));
    box.appendChild(el('p', { className: 'v97-backup-desc' }, 'Thinking of switching Mathematics to Mathematical Literacy or dropping Physical Sciences in Grade 10/11? Check the exact course impact first without changing your saved marks.'));

    var btnRow = el('div', { className: 'mz-fresh-filters' });
    var runBtn = el('button', { type: 'button', id: 'v143-guard-run', className: 'v97-btn-primary' }, 'Check Subject-Switch Impact');
    btnRow.appendChild(runBtn);
    var out = el('div', { id: 'v143-guard-out', className: 'mz-boost-list', role: 'status', 'aria-live': 'polite' });
    box.appendChild(btnRow);
    box.appendChild(out);
    host.appendChild(box);

    function renderImpact() {
      while (out.firstChild) out.removeChild(out.firstChild);
      var subs = readSavedSubjects();
      var m = compareMathSwitch(subs, root, root.MZCAT);
      var sci = comparePhysicalSciencesDrop(subs, root, root.MZCAT);
      if (!m.complete) {
        out.appendChild(el('div', { className: 'mz-fresh-empty' }, 'Enter all 7 NSC marks on the Home tab first to see the exact subject-choice impact.'));
        return;
      }
      if (m.currentKind !== 'none') {
        var r1 = el('div', { className: 'mz-fresh-row' });
        var l1 = el('div', { className: 'mz-fresh-left' });
        l1.appendChild(el('div', { className: 'mz-fresh-name' }, m.direction));
        l1.appendChild(el('div', { className: 'mz-fresh-meta' }, 'Now: ' + m.currentCount + ' likely courses → After switch: ' + m.altCount + ' likely courses'));
        var cls1 = m.diff < 0 ? 'mz-fresh-badge mz-fresh-indicative' : (m.diff > 0 ? 'mz-fresh-badge mz-fresh-verified' : 'mz-fresh-badge mz-fresh-unloaded');
        var txt1 = m.diff < 0 ? ('⚠ ' + Math.abs(m.diff) + ' courses close') : (m.diff > 0 ? ('✓ +' + m.diff + ' courses open') : 'No change');
        r1.appendChild(l1);
        r1.appendChild(el('span', { className: cls1 }, txt1));
        out.appendChild(r1);
      }
      if (sci.hasSci) {
        var r2 = el('div', { className: 'mz-fresh-row' });
        var l2 = el('div', { className: 'mz-fresh-left' });
        l2.appendChild(el('div', { className: 'mz-fresh-name' }, 'Dropping Physical Sciences (replaced by Business Studies)'));
        l2.appendChild(el('div', { className: 'mz-fresh-meta' }, 'Now: ' + sci.currentCount + ' likely courses → Without Physical Sciences: ' + sci.altCount + ' likely courses'));
        var cls2 = sci.diff < 0 ? 'mz-fresh-badge mz-fresh-indicative' : 'mz-fresh-badge mz-fresh-unloaded';
        var txt2 = sci.diff < 0 ? ('⚠ ' + Math.abs(sci.diff) + ' courses close') : 'No change';
        r2.appendChild(l2);
        r2.appendChild(el('span', { className: cls2 }, txt2));
        out.appendChild(r2);
      }
      if (m.currentKind === 'none' && !sci.hasSci) {
        out.appendChild(el('div', { className: 'mz-fresh-empty' }, 'Add Mathematics, Mathematical Literacy, or Physical Sciences to your subject list to compare switches.'));
      }
    }

    runBtn.addEventListener('click', renderImpact);
    box.addEventListener('toggle', function () { if (box.open && !out.childNodes.length) renderImpact(); });
  }

  root.MZSubjectGuard = {
    compareMathSwitch: compareMathSwitch,
    comparePhysicalSciencesDrop: comparePhysicalSciencesDrop,
    mount: mountSubjectGuard
  };

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountSubjectGuard);
    else mountSubjectGuard();
  }
})(typeof window !== 'undefined' ? window : globalThis);
