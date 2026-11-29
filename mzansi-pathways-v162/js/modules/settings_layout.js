/* Mzansi Pathways — tidy Settings (v162).
 * Over many versions, separate modules each appended their own panel to Settings, so it became a long list with
 * "Done" in the middle and version tags like "(v97)". This module only REARRANGES and RENAMES what is already there:
 * it puts every panel into a small number of clearly named groups and keeps "Done" fixed at the bottom.
 * No panel logic changes. Trusted-DOM only. Safe to run many times.
 */
(function (root) {
  'use strict';
  var d = root.document;
  if (!d) return;

  var GROUPS = [
    { id: 'set-g-backup', title: 'Back up or move to a new phone', ids: ['v97-backup-box', 'v99-crypto-box'] },
    { id: 'set-g-reading', title: 'Easier reading', ids: ['v101-a11y-box'] },
    { id: 'set-g-dates', title: 'Reminders and app', ids: ['v102-ics-box', 'v100-pwa-box', 'v141-freshness-box', 'diag-panel'] },
    { id: 'set-g-privacy', title: 'Privacy', ids: ['v114-popia-box', 'legal-compliance-card'] }
  ];
  var RENAME = {
    'v97-backup-box': 'Save a backup file (simple)',
    'v99-crypto-box': 'Save a password-locked backup',
    'v101-a11y-box': 'Text size, spacing and contrast',
    'v102-ics-box': 'Add closing dates to my phone calendar',
    'v100-pwa-box': 'Install the app and check it works offline',
    'v141-freshness-box': 'When each institution was last checked',
    'diag-panel': 'Help: app health report (no personal data)',
    'v114-popia-box': 'Delete everything from this phone',
    'legal-compliance-card': 'Your privacy and where our information comes from'
  };

  function el(tag, cls, text) { var n = d.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

  function rename(box, label) {
    var sum = box.querySelector(':scope > summary');
    if (!sum) return;
    // Keep any icon/children the summary has (e.g. +/− markers) but replace the first text node.
    for (var i = 0; i < sum.childNodes.length; i++) {
      var c = sum.childNodes[i];
      if (c.nodeType === 3 && c.textContent.trim()) { c.textContent = label; return; }
      if (c.nodeType === 1 && c.children.length === 0 && c.textContent.trim()) { c.textContent = label; return; }
    }
    sum.insertBefore(d.createTextNode(label), sum.firstChild);
  }

  function arrange() {
    var modal = d.getElementById('settings-modal');
    if (!modal) return;
    var card = modal.firstElementChild;
    var done = d.getElementById('settings-done-btn');
    if (!card || !done) return;
    card.classList.add('mz-settings-card');
    var wanted = [];
    GROUPS.forEach(function (g) {
      var present = g.ids.map(function (id) { return d.getElementById(id); }).filter(Boolean);
      if (!present.length) return;
      var wrap = d.getElementById(g.id);
      if (!wrap) {
        wrap = el('section', 'mz-set-group'); wrap.id = g.id;
        var h = el('h3', 'mz-set-h', g.title); h.id = g.id + '-h'; wrap.setAttribute('aria-labelledby', h.id);
        wrap.appendChild(h);
      }
      present.forEach(function (box, i) {
        if (RENAME[box.id]) rename(box, RENAME[box.id]);
        if (wrap.children[i + 1] !== box) wrap.insertBefore(box, wrap.children[i + 1] || null);
      });
      wanted.push(wrap);
    });
    // "Done" always last, in a sticky footer.
    var foot = d.getElementById('mz-set-foot');
    if (!foot) { foot = el('div', 'mz-set-foot'); foot.id = 'mz-set-foot'; }
    if (done.parentNode !== foot) foot.appendChild(done);
    wanted.push(foot);
    // Move only when the order is wrong, so the watcher below never loops.
    var kids = card.children, n = kids.length, ok = n >= wanted.length;
    for (var k = 0; ok && k < wanted.length; k++) if (kids[n - wanted.length + k] !== wanted[k]) ok = false;
    if (!ok) wanted.forEach(function (w) { card.appendChild(w); });
    var kicker = card.querySelector('.text-blue-700.uppercase');
    if (kicker && /Preferences/.test(kicker.textContent)) kicker.textContent = 'Make the app work for you';
  }

  var busy = false;
  function schedule() { if (busy) return; busy = true; setTimeout(function () { busy = false; try { arrange(); } catch (e) { /* layout only: never break Settings */ } }, 30); }
  function start() {
    schedule();
    var modal = d.getElementById('settings-modal');
    if (modal && root.MutationObserver) new root.MutationObserver(function (muts) {
      for (var i = 0; i < muts.length; i++) if (muts[i].addedNodes.length) { schedule(); return; }
    }).observe(modal, { childList: true, subtree: true });
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', start); else start();
  root.MZSettingsLayout = { arrange: arrange, GROUPS: GROUPS, RENAME: RENAME };
})(typeof window !== 'undefined' ? window : globalThis);
