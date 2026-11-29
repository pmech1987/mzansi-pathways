/* Mzansi Pathways — "How complete is this?" panel (v162).
 * Shows learners honestly what the app covers and what is still missing, from data/coverage.json
 * (built by scripts/build_coverage.py after every pipeline run). Mounted at the top of Study > Institutions.
 * Trusted-DOM only. Offline: if the file cannot load, nothing is shown and nothing breaks.
 */
(function (root) {
  'use strict';
  var d = root.document;
  if (!d) return;
  var data = null, loading = false;

  function el(tag, cls, text) { var n = d.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

  function build(cov) {
    var s = cov.summary || {}, rows = cov.institutions || [];
    var unis = rows.filter(function (r) { return r.type !== 'TVET'; });
    var tvet = rows.filter(function (r) { return r.type === 'TVET'; });
    var uniWith = unis.filter(function (r) { return r.courses > 0; }).length;
    var read2027 = unis.filter(function (r) { return r.prospectusConfigured; }).length;
    var box = el('section', 'mz-cov'); box.id = 'mz-coverage'; box.setAttribute('data-mz-sub', 'Institutions');
    box.appendChild(el('h2', 'mz-cov-h', 'How complete is this app?'));
    var ul = el('ul', 'mz-cov-list');
    ul.appendChild(el('li', null, '✓ ' + uniWith + ' of ' + unis.length + ' universities and universities of technology have courses (' + (s.courses || 0) + ' courses).'));
    ul.appendChild(el('li', null, (read2027 === unis.length ? '✓ ' : '○ ') + 'The newest (2027) prospectus has been found for ' + read2027 + ' of ' + unis.length + '. The others still show earlier, unconfirmed rules.'));
    ul.appendChild(el('li', null, '○ ' + tvet.length + ' TVET colleges: the national TVET course list' + (s.nationalTvetCourses ? ' (' + s.nationalTvetCourses + ' courses)' : '') + ' is shown for all of them; each college’s own list is still being added.'));
    box.appendChild(ul);
    var gaps = unis.filter(function (r) { return r.why; });
    if (gaps.length) {
      var det = el('details', 'mz-cov-more');
      det.appendChild(el('summary', null, 'Why some are not up to date (' + gaps.length + ')'));
      var gl = el('ul', 'mz-cov-gaps');
      gaps.forEach(function (r) {
        var li = el('li');
        li.appendChild(el('strong', null, r.name + ': '));
        li.appendChild(d.createTextNode(r.why + ' '));
        if (r.officialUrl && /^https:\/\//.test(r.officialUrl)) {
          var a = el('a', null, 'Their website ↗'); a.href = r.officialUrl; a.target = '_blank'; a.rel = 'noopener noreferrer'; li.appendChild(a);
        }
        gl.appendChild(li);
      });
      det.appendChild(gl);
      box.appendChild(det);
    }
    box.appendChild(el('p', 'mz-cov-note', 'Always confirm on the institution’s own website before you apply. Last updated ' + (cov.generatedAt || 'recently') + '.'));
    return box;
  }

  function mount() {
    var main = d.getElementById('app-main');
    var act = d.querySelector('.tab-btn.active[data-tab]');
    if (!main || !act || act.getAttribute('data-tab') !== 'study') return;
    if (d.getElementById('mz-coverage') || !data) return;
    var bar = main.querySelector('.mz-sub');
    var box = build(data);
    // screens.js labels panes only when a tab first draws, so label this late arrival ourselves.
    box.setAttribute('data-mzp', 'Institutions');
    var sel = main.querySelector('.mz-sub [aria-selected="true"]');
    box.hidden = !!(sel && sel.getAttribute('data-sub') !== 'Institutions');
    if (bar && bar.nextSibling) main.insertBefore(box, bar.nextSibling); else main.appendChild(box);
  }
  function load() {
    if (data || loading || typeof root.fetch !== 'function') return;
    loading = true;
    root.fetch('./data/coverage.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { if (j && Array.isArray(j.institutions)) { data = j; mount(); } })
      .catch(function () { /* offline: no panel */ });
  }
  function start() {
    load();
    var main = d.getElementById('app-main');
    if (main && root.MutationObserver) new root.MutationObserver(function () { if (!d.getElementById('mz-coverage')) mount(); }).observe(main, { childList: true });
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', start); else start();
  var api = { build: build };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.MZCoverage = api;
})(typeof window !== 'undefined' ? window : globalThis);
