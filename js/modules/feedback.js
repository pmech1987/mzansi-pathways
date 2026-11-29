/* Mzansi Pathways — learner feedback that helps the data get better (v161).
 * "Report a problem" on any course opens a short form, then a pre-filled GitHub "data correction" issue
 * (or copies the report so a learner without GitHub can send it to a teacher). The Learner feedback queue
 * workflow counts reports per course (no usernames kept); once 2+ different people report a course, every
 * learner sees "Reported by learners, being re-checked" on it. Nothing here changes a number or a status.
 * Privacy: no marks, names or phone numbers go into a report; the form refuses links, phone and ID numbers.
 * Trusted-DOM only (createElement / textContent), strict-CSP safe.
 */
(function (root) {
  'use strict';

  var REPO = 'https://github.com/pmech1987/mzansi-pathways';
  var LOCAL_KEY = 'mz_reported_v1';
  var KINDS = [
    ['aps_wrong', 'The APS is wrong'],
    ['subject_wrong', 'A subject or mark rule is wrong'],
    ['course_closed', 'This course is closed or not offered'],
    ['date_wrong', 'A closing date is wrong'],
    ['link_broken', 'The link does not work'],
    ['other', 'Something else']
  ];
  var BAD = /https?:\/\/|www\.|\S+@\S+|\b\d{13}\b|(?:^|\D)0\d{2}[\s-]?\d{3}[\s-]?\d{4}(?!\d)|\+27[\s-]?\d{9}/i;

  function shared() { try { return root.sessionStorage.getItem('mz_shared_pc_mode') === '1'; } catch (e) { return true; } }
  function readLocal() { try { var v = JSON.parse(root.localStorage.getItem(LOCAL_KEY) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } }
  function addLocal(id) {
    if (shared()) return;
    try { var v = readLocal(); if (v.indexOf(id) < 0) v.push(id); root.localStorage.setItem(LOCAL_KEY, JSON.stringify(v.slice(-200))); } catch (e) { /* storage blocked: fine */ }
  }

  function issueUrl(info, kindLabel, note) {
    var wrong = kindLabel + (note ? ': ' + note : '') + '\n\nprogramme id: ' + info.id;
    var q = 'template=data_correction.yml' +
      '&title=' + encodeURIComponent('Data: ' + info.inst + ' - ' + info.name) +
      '&where=' + encodeURIComponent(info.inst + ', ' + info.name) +
      '&wrong=' + encodeURIComponent(wrong);
    return REPO + '/issues/new?' + q;
  }
  function reportText(info, kindLabel, note) {
    return 'Mzansi Pathways - data problem\nCourse: ' + info.name + '\nInstitution: ' + info.inst +
      '\nProblem: ' + kindLabel + (note ? '\nDetails: ' + note : '') + '\nprogramme id: ' + info.id +
      '\nPlease check the official prospectus page.';
  }

  // ------------------------------------------------------------------ re-check flags from the queue
  var queue = null;
  function loadQueue() {
    if (queue !== null || typeof root.fetch !== 'function') return;
    queue = {};
    root.fetch('./data/feedback_queue.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      (d && Array.isArray(d.items) ? d.items : []).forEach(function (it) { if (it && it.flag && typeof it.programmeId === 'string') queue[it.programmeId] = it.reports || 2; });
      decorate();
    }).catch(function () { /* offline: no flags, nothing breaks */ });
  }
  function decorate() {
    var mine = readLocal();
    var els = root.document.querySelectorAll('[data-report-flag]');
    for (var i = 0; i < els.length; i++) {
      var id = els[i].getAttribute('data-report-flag');
      var t = '';
      if (queue && queue[id]) t = '⚠ Reported by ' + queue[id] + ' learners. Being re-checked: confirm on the official page.';
      else if (mine.indexOf(id) >= 0) t = '✓ You reported this. Thank you, it helps everyone.';
      if (els[i].textContent !== t) els[i].textContent = t;
      els[i].hidden = !t;
    }
  }

  // ------------------------------------------------------------------ the report form
  var lastFocus = null;
  function el(tag, cls, text) { var n = root.document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function close(box) { if (box && box.parentNode) box.parentNode.removeChild(box); if (lastFocus && lastFocus.focus) lastFocus.focus(); }

  function openForm(info) {
    var d = root.document;
    lastFocus = d.activeElement;
    var old = d.getElementById('mz-report'); if (old) old.parentNode.removeChild(old);
    var box = el('div', 'mzr-wrap'); box.id = 'mz-report';
    var card = el('div', 'mzr-card'); card.setAttribute('role', 'dialog'); card.setAttribute('aria-modal', 'true'); card.setAttribute('aria-labelledby', 'mzr-h');
    var h = el('h2', 'mzr-h', 'What is wrong with this course?'); h.id = 'mzr-h';
    var sub = el('p', 'mzr-sub', info.name + ' · ' + info.inst);
    var fs = el('fieldset', 'mzr-kinds'); var lg = el('legend', 'mzr-sr', 'Choose the problem'); fs.appendChild(lg);
    KINDS.forEach(function (k, i) {
      var lab = el('label', 'mzr-opt'); var r = el('input'); r.type = 'radio'; r.name = 'mzr-kind'; r.value = k[0]; if (i === 0) r.checked = true;
      lab.appendChild(r); lab.appendChild(el('span', null, k[1])); fs.appendChild(lab);
    });
    var nl = el('label', 'mzr-nl', 'What should it say? (optional)'); nl.setAttribute('for', 'mzr-note');
    var note = el('textarea', 'mzr-note'); note.id = 'mzr-note'; note.maxLength = 300; note.rows = 3;
    note.placeholder = 'e.g. The 2027 prospectus page 41 says APS 30';
    var warn = el('div', 'mzr-warn'); warn.setAttribute('role', 'alert'); warn.hidden = true;
    var priv = el('p', 'mzr-priv', 'Reports are public. Never add your marks, ID number, phone number or address.');
    var row = el('div', 'mzr-row');
    var go = el('a', 'mzr-go', 'Send report on GitHub ↗'); go.target = '_blank'; go.rel = 'noopener noreferrer'; go.href = REPO;
    var copy = el('button', 'mzr-copy', 'Copy report'); copy.type = 'button';
    var cancel = el('button', 'mzr-cancel', 'Cancel'); cancel.type = 'button';
    var help = el('p', 'mzr-help', 'GitHub needs a free account. No account? Tap "Copy report" and send it to your LO teacher or a career counsellor.');
    row.appendChild(go); row.appendChild(copy); row.appendChild(cancel);
    [h, sub, fs, nl, note, warn, priv, row, help].forEach(function (n) { card.appendChild(n); });
    box.appendChild(card); d.body.appendChild(box);

    function current() {
      var picked = card.querySelector('input[name="mzr-kind"]:checked');
      var k = KINDS.filter(function (x) { return picked && x[0] === picked.value; })[0] || KINDS[KINDS.length - 1];
      var txt = String(note.value || '').replace(/\s+/g, ' ').trim().slice(0, 300);
      return { label: k[1], note: txt, bad: BAD.test(txt) };
    }
    function refresh() {
      var c = current();
      warn.hidden = !c.bad;
      warn.textContent = c.bad ? 'Please remove links, phone numbers, email addresses or ID numbers before sending.' : '';
      go.href = c.bad ? REPO : issueUrl(info, c.label, c.note);
      go.setAttribute('aria-disabled', c.bad ? 'true' : 'false');
    }
    card.addEventListener('change', refresh); note.addEventListener('input', refresh); refresh();
    go.addEventListener('click', function (e) { if (current().bad) { e.preventDefault(); note.focus(); return; } addLocal(info.id); decorate(); setTimeout(function () { close(box); }, 50); });
    copy.addEventListener('click', function () {
      var c = current(); if (c.bad) { note.focus(); return; }
      var text = reportText(info, c.label, c.note);
      if (typeof root.mzCopyTextSafe === 'function') root.mzCopyTextSafe(text, 'Report copied. Paste it in a message to your teacher.', 'Could not copy. Take a screenshot instead.');
      addLocal(info.id); decorate(); close(box);
    });
    cancel.addEventListener('click', function () { close(box); });
    box.addEventListener('click', function (e) { if (e.target === box) close(box); });
    box.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { close(box); return; }
      if (e.key !== 'Tab') return;
      var f = card.querySelectorAll('input,textarea,button,a[href]'); if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && d.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && d.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    var firstRadio = card.querySelector('input[name="mzr-kind"]'); if (firstRadio) firstRadio.focus();
  }

  if (root.document && root.document.addEventListener) {
    root.document.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-report-prog]') : null;
      if (!b) return;
      e.preventDefault();
      openForm({ id: b.getAttribute('data-report-prog'), name: b.getAttribute('data-report-name') || 'Course', inst: b.getAttribute('data-report-inst') || '' });
    });
    var start = function () {
      loadQueue(); decorate();
      var main = root.document.getElementById('app-main');
      if (main && root.MutationObserver) {
        var pending = false;
        new root.MutationObserver(function () { if (pending) return; pending = true; (root.requestAnimationFrame || setTimeout)(function () { pending = false; decorate(); }); }).observe(main, { childList: true, subtree: true });
      }
    };
    if (root.document.readyState === 'loading') root.document.addEventListener('DOMContentLoaded', start); else start();
  }

  var api = { issueUrl: issueUrl, reportText: reportText, BAD: BAD, KINDS: KINDS };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.MZFeedback = api;
})(typeof window !== 'undefined' ? window : globalThis);
