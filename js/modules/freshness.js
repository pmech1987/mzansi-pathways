/* Mzansi Pathways — Institution Data Freshness Dashboard (v141, Roadmap #8).
   Strict-CSP & Trusted-Types safe: pure DOM creation (createElement + textContent), pure DOM nodes only. */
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

  function classifyInst(inst, catInst) {
    var progs = (catInst && Array.isArray(catInst.programmes)) ? catInst.programmes : [];
    var count = progs.length;
    var verified = 0;
    var autoVer = 0;
    var pendingRev = 0;
    var lastChecked = '';
    for (var i = 0; i < progs.length; i++) {
      var p = progs[i];
      if (p.status === 'verified') verified++;
      else if (p.status === 'auto_verified') autoVer++;
      else if (p.status === 'pending_review') pendingRev++;
      var d = p.verifiedAt || p.checkedAt || p.updatedAt || '';
      if (d && d > lastChecked) lastChecked = d;
    }
    if (!lastChecked && inst) lastChecked = inst.verifiedAt || inst.checkedAt || inst.updatedAt || '';
    var status = 'unloaded';
    var badge = '○ Not loaded yet';
    if (count > 0) {
      if (verified > 0) { status = 'verified'; badge = '✓ Verified (' + verified + ')'; }
      else if (autoVer > 0) { status = 'auto'; badge = '✓ Auto-checked (' + autoVer + ')'; }
      else if (pendingRev > 0) { status = 'indicative'; badge = '◔ Official (pending review: ' + pendingRev + ')'; }
      else { status = 'indicative'; badge = '◔ Indicative (' + count + ')'; }
    }
    return {
      id: inst.id,
      name: inst.name || inst.id,
      short: inst.short || '',
      province: inst.province || '',
      type: inst.type || '',
      count: count,
      status: status,
      badge: badge,
      lastChecked: lastChecked || 'Not yet checked'
    };
  }

  function summarize(institutions, catalogue, manifest) {
    var instList = Array.isArray(institutions) ? institutions : [];
    var catInsts = (catalogue && Array.isArray(catalogue.institutions)) ? catalogue.institutions : [];
    var byId = {};
    for (var i = 0; i < catInsts.length; i++) byId[catInsts[i].id] = catInsts[i];
    var tvetNat = byId['tvet_national'] || null;
    var rows = instList.map(function (inst) {
      var ci = byId[inst.id];
      if (!ci && inst && inst.type === 'TVET' && tvetNat) {
        var r = classifyInst(inst, tvetNat);
        r.badge = '◔ National TVET (' + r.count + ' courses)';
        return r;
      }
      return classifyInst(inst, ci);
    });
    rows.sort(function (a, b) {
      return (b.count - a.count) || String(a.name).localeCompare(String(b.name));
    });
    var loaded = rows.filter(function (r) { return r.count > 0; }).length;
    var totalProgrammes = rows.reduce(function (acc, r) { return acc + r.count; }, 0);
    return {
      rows: rows,
      totalInstitutions: rows.length,
      loadedInstitutions: loaded,
      unloadedInstitutions: rows.length - loaded,
      totalProgrammes: totalProgrammes,
      manifestDate: (manifest && (manifest.generatedAt || manifest.builtAt || manifest.asOf)) || ''
    };
  }

  function mountFreshness() {
    var modal = document.getElementById('settings-modal');
    if (!modal || document.getElementById('v141-freshness-box')) return;
    var host = modal.querySelector('.space-y-4, .space-y-3') || modal.firstElementChild || modal;

    var box = el('details', { id: 'v141-freshness-box', className: 'v97-backup-box v105-settings-acc mz-fresh-box' });
    box.appendChild(el('summary', { className: 'v97-backup-title v105-acc-summary' }, 'Data Freshness & Last Checked per Institution'));
    var summaryLine = el('p', { className: 'v97-backup-desc mz-fresh-summary' }, 'Loading institution freshness summary...');
    box.appendChild(summaryLine);

    var filterBar = el('div', { className: 'mz-fresh-filters', role: 'group', 'aria-label': 'Filter institution freshness' });
    var listHost = el('div', { className: 'mz-fresh-list' });
    box.appendChild(filterBar);
    box.appendChild(listHost);
    host.appendChild(box);

    var currentFilter = 'loaded';
    var cachedSummary = null;

    function renderList() {
      while (listHost.firstChild) listHost.removeChild(listHost.firstChild);
      if (!cachedSummary) return;
      var items = cachedSummary.rows.filter(function (r) {
        if (currentFilter === 'loaded') return r.count > 0;
        if (currentFilter === 'needs') return r.status === 'unloaded' || r.status === 'indicative';
        return true;
      });
      if (!items.length) {
        listHost.appendChild(el('div', { className: 'mz-fresh-empty' }, 'No institutions in this filter.'));
        return;
      }
      items.forEach(function (r) {
        var row = el('div', { className: 'mz-fresh-row' });
        var left = el('div', { className: 'mz-fresh-left' });
        left.appendChild(el('div', { className: 'mz-fresh-name' }, r.name + (r.short ? ' (' + r.short + ')' : '')));
        left.appendChild(el('div', { className: 'mz-fresh-meta' }, r.province + (r.type ? ' · ' + r.type : '') + ' · Last checked: ' + r.lastChecked));
        var badge = el('span', { className: 'mz-fresh-badge mz-fresh-' + r.status }, r.badge);
        row.appendChild(left);
        row.appendChild(badge);
        listHost.appendChild(row);
      });
    }

    var filters = [['loaded', 'With courses'], ['needs', 'Needs check'], ['all', 'All']];
    var btns = {};
    filters.forEach(function (pair) {
      var b = el('button', { type: 'button', className: 'mz-fresh-btn', 'aria-pressed': pair[0] === currentFilter ? 'true' : 'false' }, pair[1]);
      b.addEventListener('click', function () {
        currentFilter = pair[0];
        Object.keys(btns).forEach(function (k) { btns[k].setAttribute('aria-pressed', k === currentFilter ? 'true' : 'false'); });
        renderList();
      });
      btns[pair[0]] = b;
      filterBar.appendChild(b);
    });

    function hydrate() {
      var cat = (root.MZCAT && typeof root.MZCAT.load === 'function') ? root.MZCAT.load() : { institutions: [] };
      var instP = (root.MZDATA && typeof root.MZDATA.load === 'function')
        ? root.MZDATA.load().then(function (d) { return (d && Array.isArray(d.institutions)) ? d.institutions : (Array.isArray(root.MZDATA.institutions) ? root.MZDATA.institutions : []); }).catch(function () { return []; })
        : Promise.resolve([]);
      var manP = (typeof fetch === 'function')
        ? fetch('./data/data_manifest.json').then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; })
        : Promise.resolve(null);
      var srcP = (typeof fetch === 'function')
        ? fetch('./data/sources.json').then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; })
        : Promise.resolve(null);
      Promise.all([instP, manP, srcP]).then(function (res) {
        var insts = (Array.isArray(res[0]) && res[0].length) ? res[0] : (cat.institutions || []);
        cachedSummary = summarize(insts, cat, res[1]);
        var pdfCount = (res[2] && Array.isArray(res[2].sources)) ? res[2].sources.filter(function (s) { return s && s.intakeYear === 2027 && s.url; }).length : 0;
        summaryLine.textContent = cachedSummary.loadedInstitutions + ' of ' + cachedSummary.totalInstitutions +
          ' institutions have courses loaded (' + cachedSummary.totalProgrammes + ' courses total' +
          (pdfCount ? ('; ' + pdfCount + ' official 2027 PDFs configured for nightly extraction') : '') + ').';
        renderList();
      }).catch(function () {});
    }

    box.addEventListener('toggle', function () { if (box.open && !cachedSummary) hydrate(); });
  }

  root.MZFreshness = {
    summarize: summarize,
    mount: mountFreshness
  };

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountFreshness);
    else mountFreshness();
  }
})(typeof window !== 'undefined' ? window : globalThis);
