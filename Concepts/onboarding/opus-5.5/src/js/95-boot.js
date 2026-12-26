/* O55 boot — shims for the shell's existing callers, first-run auto-open (after Settings applyPaint, so the look
   preview is not overwritten), the resume chip, and driver switches:
   ?o55=off | fresh | tour | screen=<id> ; ?o55scenario=<id>[+<id>] */
(function () {
  'use strict';
  const O55 = window.O55, T = (k, v) => O55.t(k, v), U = O55.util;
  const q = new URLSearchParams(location.search);
  const sw = q.get('o55') || '';
  const scenario = q.get('o55scenario');
  if (scenario) O55.store.set('scenario', scenario);

  /* The shell's Settings rows, Home menu and hover labels still call the PM7 names; they now reach O55. */
  const onboardingApi = {
    schema: 'pm.o55.onboarding.v1',
    open: (o) => O55.ui.open(Object.assign({ returnFocus: document.activeElement }, o || {})),
    /* Run Onboarding Again: the Guided Tour is reset completely first (a running tour ends and its layout comes back;
       saved progress, a resume chip or a recovery note from before a reload all go), then onboarding starts over
       (see startOver in 60-ui-core.js) */
    replay: async () => {
      const returnFocus = document.activeElement;
      if (O55.tour && O55.tour.reset) await O55.tour.reset({ silent: true, force: true });
      return O55.ui.open({ fresh: true, returnFocus });
    },
    resume: () => O55.ui.open({ returnFocus: document.activeElement }),
    close: () => O55.ui.close('close'),
    skip: () => O55.ui.close('skip'),
    snapshot: () => JSON.parse(JSON.stringify({ session: O55.S.sess, plan: O55.S.sess ? O55.draft.exportPlan(O55.S.draft()) : null })),
    plan: () => (O55.S.sess ? O55.draft.exportPlan(O55.S.draft()) : null),
    scenario: (id) => { O55.store.set('scenario', id); O55.S.env = O55.fixtures.make(id); return O55.S.env.scenario; }
  };
  window.PM_O55_ONBOARDING = onboardingApi;
  window.PM7_ONBOARDING_CINEMATIC = onboardingApi;
  /* start: picks up a saved tour, or begins one · resume: the same, named for Settings › Resume the Guided Tour ·
     restart (replay): Settings › Start the Guided Tour over, from step one */
  if (!window.PM7_GUIDED_TOUR) window.PM7_GUIDED_TOUR = {
    start: (o) => (O55.tour && O55.tour.start ? O55.tour.start(o) : false),
    resume: (o) => (O55.tour && O55.tour.resume ? O55.tour.resume(o) : false),
    restart: (o) => (O55.tour && O55.tour.restart ? O55.tour.restart(o) : false),
    replay: (o) => (O55.tour && O55.tour.restart ? O55.tour.restart(o) : false),
    resumable: () => (O55.tour && O55.tour.resumable ? O55.tour.resumable() : null)
  };
  /* Settings Home › Essential setup: Run Onboarding Again, Resume the Guided Tour (only offered when there is a tour
     to pick up), Start the Guided Tour over. icon is the Settings page's own icon function. */
  window.O55TourSettingsRows = function (icon) {
    const r = O55.tour && O55.tour.resumable ? O55.tour.resumable() : null;
    const row = (action, id, ic, label, meta, extra) => `<button class="setup-row" data-action="${action}" data-ui-action-id="${id}"${extra || ''}><span class="setup-icon">${icon(ic)}</span><span class="setup-copy"><span class="setup-label">${U.esc(label)}</span><span class="setup-meta">${U.esc(meta)}</span></span>${icon('chevron')}</button>`;
    return row('replay-onboarding', 'settings.onboarding.run_again', 'home', T('settingsRows.onboarding'), T('settingsRows.onboardingMeta'), ' data-source-surface="home_menu"')
      + row('resume-guided-tour', 'settings.guided_tour.resume', 'play', T('tour.resume'), r ? (r.running ? T('settingsRows.tourOpen') : T('settingsRows.tourAt', { n: r.step, total: r.total })) : T('settingsRows.tourNone'), r ? '' : ' disabled aria-disabled="true"')
      + row('restart-guided-tour', 'settings.guided_tour.replay', 'refresh', T('settingsRows.restart'), T('settingsRows.restartMeta'));
  };

  /* the chips' hide button draws the set's close glyph (a literal times sign was a symbol glyph in the words) */
  const closeMark = () => U.nx('close', 12, 'control') || '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
  /* Resume chip: shown in the title bar area when setup was closed before finishing. */
  function removeChip(el) {
    if (!el) return;
    window.PMLayers.forget(el);
    el.remove();
  }
  function chip() {
    let el = document.getElementById('o55-resume');
    const saved = O55.store.get('onboarding', null);
    const show = saved && saved.status === 'closed';
    if (!show) { removeChip(el); return; }
    if (!el) {
      el = document.createElement('div'); el.id = 'o55-resume'; el.className = 'o55-resume'; el.setAttribute('data-pm-hover-exempt', 'true');
      window.PMLayers.mount(el, { level: 'prompt', passive: true }, document.body);
      el.addEventListener('click', (e) => {
        const b = e.target.closest('[data-o55-chip]'); if (!b) return;
        if (b.getAttribute('data-o55-chip') === 'resume') { removeChip(el); O55.ui.open({ returnFocus: document.activeElement }); }
        else removeChip(el);
      });
    }
    const committed = saved.commit && saved.commit.state === 'done', label = committed ? T('chrome.resumeOptional') : T('chrome.resume');
    /* its tip (pip.tips.chrome.resume) is its hover tag, as the window's sound and close buttons have theirs */
    const tip = O55.tips && O55.tips.of('resume', 'chrome'), title = label + (tip ? '\n' + tip.text : '');
    el.innerHTML = `<button type="button" data-o55-chip="resume" title="${U.esc(title)}" data-pm-hover-exempt="true">${O55.c.small('history', 14)}<span>${U.esc(label)}</span></button>`
      + `<button type="button" class="o55-resume-x" data-o55-chip="hide" aria-label="${U.esc(T('chrome.hide'))}" data-pm-hover-exempt="true">${closeMark()}</button>`;
  }
  /* Update only an existing chip; changing wording must not restore a dismissed chip. */
  window.addEventListener('o55:talk', () => {
    const button = document.querySelector('#o55-resume [data-o55-chip="resume"]');
    if (!button) return;
    const tip = O55.tips && O55.tips.of('resume', 'chrome');
    button.title = button.textContent.trim() + (tip ? '\n' + tip.text : '');
  });
  /* A tour interrupted by a reload offers to carry on from its last safe step. */
  function tourChip() {
    const t = O55.store.get('tour', null);
    let el = document.getElementById('o55-tourchip');
    if (!(t && ['running', 'restore-pending', 'resume-unavailable'].includes(t.status))) { removeChip(el); return; }
    if (!el) {
      el = document.createElement('div'); el.id = 'o55-tourchip'; el.className = 'o55-resume'; el.setAttribute('data-pm-hover-exempt', 'true'); window.PMLayers.mount(el, { level: 'prompt', passive: true }, document.body);
      el.addEventListener('click', (e) => { const b = e.target.closest('[data-o55-chip]'); if (!b) return; removeChip(el); if (b.getAttribute('data-o55-chip') === 'resume') O55.tour.start({}); });
    }
    el.innerHTML = `<button type="button" data-o55-chip="resume" data-pm-hover-exempt="true">${O55.c.small('spark', 14)}<span>${U.esc(t.status === 'restore-pending' ? T('tour.recoveryTitle') : T('tour.resume'))}</span></button><button type="button" class="o55-resume-x" data-o55-chip="hide" aria-label="${U.esc(T('chrome.hide'))}" data-pm-hover-exempt="true">${closeMark()}</button>`;
  }
  O55.boot = { chip, tourChip };

  function start() {
    O55.motion.watchLongTasks();
    /* the shell has mounted: rebind the shared chrome sound control to the current Project before any window
       or tour bar renders its control from it */
    if (O55.sound && O55.sound.refresh) { try { O55.sound.refresh('boot'); } catch (_) {} }
    if (window.PM51 && window.PM51.refreshTourRows) { try { window.PM51.refreshTourRows(); } catch (_) {} }
    /* the Project the person was last in (FO-222, O55.shell.restoreProject), whatever the window does */
    if (O55.shell && O55.shell.restoreProject) { try { O55.shell.restoreProject(); } catch (_) {} }
    if (sw === 'off') return;
    /* a new install (?o55=fresh, or no onboarding record yet: the window opens by itself) starts in Basic Dark; the
       head painted Basic Dark for it too (window.PM_O55_BOOT.install) */
    if (sw === 'fresh') { if (O55.shell && O55.shell.forgetSetup) O55.shell.forgetSetup({ all: true }); O55.store.clear('onboarding'); return O55.ui.open({ fresh: true, install: true }); }
    if (sw.startsWith('screen=')) return O55.ui.open({ screen: sw.slice(7) });
    if (sw === 'tour') return O55.tour && O55.tour.start && O55.tour.start({ source: 'switch' });
    const saved = O55.store.get('onboarding', null);
    tourChip();
    if (!saved) return O55.ui.open({ install: true });
    /* a run the page left with its window open (a reload, the tab closed) is offered again as one closed unfinished: the
       Resume chip and the bell's entry, on its step; it does not open by itself (FO-219, 60-ui-core.js parkStale) */
    if (saved.status === 'active' && O55.ui.parkStale && O55.ui.parkStale()) saved.status = 'closed';
    if (saved.status === 'closed') chip();
  }
  const kick = () => O55.motion.real.setTimeout(start, 140);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', kick); else kick();
})();
