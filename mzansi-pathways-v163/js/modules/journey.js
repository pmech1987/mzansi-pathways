/* Mzansi Pathways — "My next steps" journey (v160).
 * A short, friendly path that grows with the learner: it looks at what they have actually done,
 * shows ONE clear next step, celebrates finished steps, and changes when life changes
 * (lower marks, a deadline coming up, no place yet).
 * Pure logic in computeJourney() (runs in Node tests); render() returns escaped HTML for app.js.
 * Privacy: the only thing remembered is which step ids were already celebrated, on this device,
 * and nothing at all in Shared PC / Class Mode.
 */
(function (root) {
  'use strict';

  var SEEN_KEY = 'mz_journey_seen_v1';

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  // snap: { marksComplete, exampleMarks, marksVerified, passLevel, mood, picks, planStarted,
  //         docsDone, docsTotal, evidenceReal, cvReady, savedJobs, deadlines: [{ title, days }] }
  function computeJourney(snap) {
    var s = snap || {};
    var steps = [];
    var lowPass = s.marksComplete && /did not meet|higher certificate/i.test(String(s.passLevel || ''));

    steps.push({ id: 'marks', title: 'Type in your own marks', why: 'Every match on this app is worked out from your marks, so start here.',
      btn: 'Enter my marks', tab: 'results', sub: 'My marks', done: !!s.marksComplete && !s.exampleMarks });
    steps.push({ id: 'confirm', title: 'Double-check your marks', why: 'One wrong number can hide a course you qualify for. It takes 30 seconds.',
      btn: 'Check my marks', tab: 'results', sub: 'My marks', done: !!s.marksVerified });

    if (lowPass || s.mood === 'stressed') {
      steps.push({ id: 'routes', title: 'Look at colleges, trades and learnerships', why: 'These are real routes to good jobs, and many accept you with the marks you have now.',
        btn: 'Show me these options', tab: 'study', quick: 'nouni', done: !!s.sawRoutes });
    }
    if (s.mood === 'second_chance') {
      steps.push({ id: 'improve', title: 'See what a better mark would open', why: 'Try raising one subject and watch which courses appear.',
        btn: 'Try it', tab: 'results', sub: 'My marks', done: !!s.triedWhatIf });
    }

    steps.push({ id: 'picks', title: 'Save courses you like', why: 'Tap "Add to Plan" on two or three courses so you can compare them later.',
      btn: 'Find courses', tab: 'study', quick: 'yes', done: (s.picks || 0) >= 1 });
    steps.push({ id: 'plan', title: 'Choose your Plan A, B and C', why: 'Popular courses fill up. A backup close to home means you are never left with nothing.',
      btn: 'Open my plan', tab: 'plan', done: !!s.planStarted });
    steps.push({ id: 'docs', title: 'Get your documents ready', why: 'Most applications need your ID, results and proof of address. Tick them off as you collect them.',
      btn: 'See the list', tab: 'plan', sub: 'Documents', done: (s.docsDone || 0) >= Math.min(3, s.docsTotal || 3),
      progress: s.docsTotal ? (s.docsDone || 0) + ' of ' + s.docsTotal + ' ready' : '' });
    steps.push({ id: 'proof', title: 'Write down one thing you can do', why: 'Fixed a phone, helped at a shop, ran a school project? That is real experience for your CV.',
      btn: 'Add my proof', tab: 'vault', done: !!s.evidenceReal });
    steps.push({ id: 'cv', title: 'Make your first CV', why: 'Add your name and contact details and the app builds a simple CV you can send.',
      btn: 'Build my CV', tab: 'vault', done: !!s.cvReady });
    steps.push({ id: 'job', title: 'Save a job or learnership to apply for', why: 'Earning while you study or wait is a smart move. Save one to come back to.',
      btn: 'Look at jobs', tab: 'work', done: (s.savedJobs || 0) >= 1 });

    // A deadline in the next 14 days jumps to the front, whatever else is happening.
    var urgent = (s.deadlines || []).filter(function (d) { return d && typeof d.days === 'number' && d.days >= 0 && d.days <= 14; })
      .sort(function (a, b) { return a.days - b.days; })[0] || null;
    if (urgent) {
      steps.unshift({ id: 'deadline', urgent: true, title: urgent.title + ': ' + (urgent.days === 0 ? 'closes today' : urgent.days + (urgent.days === 1 ? ' day left' : ' days left')),
        why: 'Apply on the official website before it closes. Applying is usually free; never pay an agent.', btn: 'See my dates', tab: 'plan', sub: 'Costs & dates', done: false });
    }

    var snoozed = Array.isArray(s.snoozed) ? s.snoozed : [];
    steps.forEach(function (x) { x.snoozed = !x.done && !x.urgent && snoozed.indexOf(x.id) >= 0; });
    var counted = steps.filter(function (x) { return !x.urgent; });
    var doneN = counted.filter(function (x) { return x.done; }).length;
    var total = counted.length;
    var open = steps.filter(function (x) { return !x.done; });
    var next = open.filter(function (x) { return !x.snoozed; })[0] || open[0] || null;
    var then = next && next.urgent ? (counted.filter(function (x) { return !x.done && !x.snoozed; })[0] || counted.filter(function (x) { return !x.done; })[0] || null) : null;
    var pct = total ? Math.round((doneN / total) * 100) : 0;
    var stage = doneN === total ? { name: 'Ready to apply', line: 'You have done every step. Keep checking your dates and good luck!' }
      : pct >= 60 ? { name: 'Nearly there', line: 'Just a few things left. You are doing well.' }
      : doneN >= 2 ? { name: 'On your way', line: 'Good progress. Keep going, one step at a time.' }
      : { name: 'Getting started', line: doneN ? 'Nice start. Small steps add up.' : 'Small steps. Start with the one below.' };
    return { steps: steps, next: next, then: then, doneN: doneN, total: total, pct: pct, stage: stage };
  }

  function canStore() {
    try { return root.sessionStorage.getItem('mz_shared_pc_mode') !== '1' && !!root.localStorage; } catch (e) { return false; }
  }
  function readSeen() {
    if (!canStore()) return null;
    try { var v = JSON.parse(root.localStorage.getItem(SEEN_KEY) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; }
  }
  function writeSeen(ids) {
    if (!canStore()) return;
    try { root.localStorage.setItem(SEEN_KEY, JSON.stringify(ids)); } catch (e) { /* storage full or blocked: celebrate again later, no harm */ }
  }

  // Which finished steps have not been celebrated yet? Records them so each is celebrated once.
  // The very first visit only records (no burst of toasts for things already done).
  function takeNewlyDone(j) {
    var seen = readSeen();
    if (seen === null) return [];
    var first = false;
    try { first = root.localStorage.getItem(SEEN_KEY) === null; } catch (e) { first = true; }
    var doneIds = j.steps.filter(function (x) { return x.done; }).map(function (x) { return x.id; });
    var fresh = doneIds.filter(function (id) { return seen.indexOf(id) < 0; });
    // Keep earlier ids too, so undoing and redoing a step does not celebrate it twice.
    writeSeen(seen.concat(fresh));
    return first ? [] : fresh;
  }

  var SNOOZE_KEY = 'mz_journey_snooze_v1', SNOOZE_DAYS = 7;
  function snoozedIds(now) {
    if (!canStore()) return [];
    var t = (now || Date.now());
    try {
      var m = JSON.parse(root.localStorage.getItem(SNOOZE_KEY) || '{}');
      return Object.keys(m).filter(function (k) { return typeof m[k] === 'number' && m[k] > t; });
    } catch (e) { return []; }
  }
  function snooze(id, now) {
    if (!canStore() || !/^[a-z]{2,20}$/.test(String(id))) return false;
    try {
      var m = JSON.parse(root.localStorage.getItem(SNOOZE_KEY) || '{}');
      if (!m || typeof m !== 'object') m = {};
      m[id] = (now || Date.now()) + SNOOZE_DAYS * 86400000;
      root.localStorage.setItem(SNOOZE_KEY, JSON.stringify(m));
      return true;
    } catch (e) { return false; }
  }

  function stepAttrs(x) {
    return 'data-tab="' + esc(x.tab) + '"' + (x.sub ? ' data-journey-sub="' + esc(x.sub) + '"' : '') + (x.quick ? ' data-journey-quick="' + esc(x.quick) + '"' : '');
  }

  function render(snap, opts) {
    var j = computeJourney(snap);
    var o = opts || {};
    var fresh = o.celebrate === false ? [] : takeNewlyDone(j);
    var nextHtml = j.next
      ? '<div class="mzj-next' + (j.next.urgent ? ' mzj-urgent' : '') + '">' +
          '<div class="mzj-kicker">' + (j.next.urgent ? 'Don’t miss this' : 'Your next step') + '</div>' +
          '<div class="mzj-title">' + esc(j.next.title) + '</div>' +
          '<p class="mzj-why">' + esc(j.next.why) + (j.next.progress ? ' <strong>(' + esc(j.next.progress) + ')</strong>' : '') + '</p>' +
          '<button type="button" class="mzj-go" ' + stepAttrs(j.next) + '>' + esc(j.next.btn) + ' →</button>' +
          (!j.next.urgent && !j.next.snoozed ? ' <button type="button" class="mzj-snooze" data-journey-snooze="' + esc(j.next.id) + '">Not now</button>' : '') +
        '</div>'+
        (j.then ? '<div class="mzj-then"><span class="mzj-kicker2">After that:</span> <button type="button" class="mzj-thenbtn" ' + stepAttrs(j.then) + '>' + esc(j.then.title) + ' →</button></div>' : '')
      : '<div class="mzj-next mzj-done-all"><div class="mzj-title">You’re ready to apply 🎉</div><p class="mzj-why">' + esc(j.stage.line) + '</p></div>';
    var list = j.steps.filter(function (x) { return !x.urgent; }).map(function (x, i) {
      var cur = j.next && j.next.urgent ? j.then : j.next;
      var isNext = !!cur && x.id === cur.id;
      var cls = 'mzj-step' + (x.done ? ' is-done' : '') + (isNext ? ' is-next' : '') + (fresh.indexOf(x.id) >= 0 ? ' is-fresh' : '');
      return '<li class="' + cls + '"' + (isNext ? ' aria-current="step"' : '') + '>' +
        '<button type="button" class="mzj-dotbtn" ' + stepAttrs(x) + '>' +
          '<span class="mzj-dot" aria-hidden="true">' + (x.done ? '✓' : (i + 1)) + '</span>' +
          '<span class="mzj-label">' + esc(x.title) + '<span class="mzj-sr">' + (x.done ? ' (done)' : isNext ? ' (next)' : '') + '</span></span>' +
        '</button></li>';
    }).join('');
    var celebrate = fresh.length
      ? '<div class="mzj-cheer" role="status">Nice one! You finished: ' + esc(j.steps.filter(function (x) { return fresh.indexOf(x.id) >= 0; }).map(function (x) { return x.title.toLowerCase(); }).join(', ')) + '.</div>'
      : '';
    return {
      journey: j,
      fresh: fresh,
      html: '<section id="mz-journey" class="mzj" aria-labelledby="mzj-h">' +
        '<div class="mzj-head"><h2 id="mzj-h" class="mzj-h">My next steps</h2><span class="mzj-stage">' + esc(j.stage.name) + '</span></div>' +
        '<div class="mzj-bar" role="progressbar" aria-label="Steps done" aria-valuemin="0" aria-valuemax="' + j.total + '" aria-valuenow="' + j.doneN + '" aria-valuetext="' + j.doneN + ' of ' + j.total + ' steps done"><span class="mzj-fill" data-pct="' + (Math.round(j.pct / 10) * 10) + '"></span></div>' +
        '<div class="mzj-count">' + j.doneN + ' of ' + j.total + ' steps done · ' + esc(j.stage.line) + '</div>' +
        celebrate + nextHtml +
        '<details class="mzj-all"><summary>See all steps</summary><ol class="mzj-list">' + list + '</ol></details>' +
      '</section>'
    };
  }

  // Steps that point at a sub-screen (e.g. "My marks", "Documents") or a quick filter: set those up
  // before the normal [data-tab] click handler in app.js switches the tab.
  if (root.document && root.document.addEventListener) {
    root.document.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-journey-sub],[data-journey-quick]') : null;
      if (!b) return;
      var sub = b.getAttribute('data-journey-sub');
      if (sub && root.MZScreens) root.MZScreens.go(b.getAttribute('data-tab'), sub);
      var q = b.getAttribute('data-journey-quick');
      if (q && typeof root.__mzJourneyQuick === 'function') root.__mzJourneyQuick(q);
    }, true);
    // "Not now": set a step aside for a week and show the next one (the learner decides the order).
    root.document.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-journey-snooze]') : null;
      if (!b) return;
      if (snooze(b.getAttribute('data-journey-snooze')) && typeof root.__mzRender === 'function') root.__mzRender();
    });
  }

  var api = { computeJourney: computeJourney, render: render, snoozedIds: snoozedIds, snooze: snooze, SEEN_KEY: SEEN_KEY };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.MZJourney = api;
})(typeof window !== 'undefined' ? window : globalThis);
