/* O55.ui — the onboarding window. One bounded modal over the dimmed, inert live app (PWIZ-022): chapter rail, scene
   stage, content pane, Back / Close / sound always reachable. Screens are registered by 65-73-*.js.
   Navigation keeps a real history (Back returns to where you came from). State changes inside a screen are quiet
   morphs (no replayed entrance); only a real screen change gets choreography, with an inert, ID-free outgoing layer. */
(function () {
  'use strict';
  const O55 = window.O55, U = O55.util, T = (k, v) => O55.t(k, v);
  const SCREENS = O55.screens = { defs: {}, define(id, def) { def.id = id; this.defs[id] = def; } };
  const ROOT_ID = 'pm-o55-onboarding';
  const KEY = 'onboarding';
  /* NieR Mode's skin of the window (66-nier-window.js, O55.nierWindow) hears the window's moments here and answers
     only while NieR Mode is painted; a hook that answers true has drawn the moment its own way. The four looks' own
     hero moments (66-family-window.js, O55.famWindow) are asked after it, only when its answer is falsy, and stand
     down themselves while NieR Mode is painted: NieR's hooks run exactly as before, and NieR always wins. */
  const ask = (k, who, name, a, b) => { if (!k || !k[name]) return false; try { return k[name](a, b); } catch (e) { console.warn('O55: ' + who + ' skin', name, e); return false; } };
  const skin = (name, a, b) => ask(O55.nierWindow, 'NieR', name, a, b) || ask(O55.famWindow, 'family', name, a, b);

  const S = O55.S = {
    env: null, sess: null, root: null, open: false, busyNav: false,
    draft() { return this.sess.drafts[this.sess.active]; },
    save() { if (this.sess) O55.store.set(KEY, this.sess); },
    ctx() { const s = this.sess; return { serverConfirmed: !!(s.server.confirmed || s.connect.confirmed), restoreConfirmed: !!(s.restore && s.restore.confirmed), reviewConfirmed: !!this.draft().review_confirmed, committed: s.commit.state === 'done' }; },
    set(patch) { O55.draft.set(this.draft(), patch); this.save(); }
  };

  function freshSession() {
    return {
      v: 1, status: 'active', screen: 'welcome', history: [], started: new Date().toISOString(),
      drafts: { main: O55.draft.create('new_or_local'), connect: O55.draft.create('connect_existing') }, active: 'main',
      charms: [], ui: {}, forgeAccounts: {}, server: { confirmed: false, claimed: false, restored: false }, connect: { confirmed: false, paired: false, newProject: false },
      ssh: {}, commit: { state: 'none', attempt: 0 }, backup: { dest: null, state: 'none' }, ai: { accounts: {}, skipped: false, free: 'none' }, tour: null
    };
  }
  O55.session = { fresh: freshSession };

  /* ---------------------------------------------------------------- DOM */
  const closeTitle = () => T('chrome.closeHint') + (O55.tips && O55.tips.of('close', 'chrome') ? '\n' + O55.tips.of('close', 'chrome').text : '');
  function build() {
    if (S.root) return S.root;
    const root = document.createElement('div');
    root.id = ROOT_ID; root.className = 'o55-root'; root.hidden = true; root.setAttribute('data-open', 'false');
    root.setAttribute('data-pm-hover-exempt', 'true');
    root.innerHTML = `<div class="o55-scrim" aria-hidden="true"></div>`
      + `<div class="o55-win" role="dialog" aria-modal="true" aria-labelledby="o55-h">`
      + `<header class="o55-head"><div class="o55-brand" aria-hidden="true">${logo()}<span>${U.esc(T('chrome.brand'))}</span></div>`
      + `<nav class="o55-rail" aria-label="${U.esc(T('chrome.progressLabel'))}"></nav>`
      + `<div class="o55-headctl"><span class="o55-lookslot"></span><span class="o55-talkslot"></span><span class="o55-soundslot"></span>`
      + `<button type="button" class="o55-iconbtn o55-close" data-o55-do="close" data-pm-hover-exempt="true" aria-label="${U.esc(T('chrome.close'))}" title="${U.esc(closeTitle())}">`
      + `${U.nx('close', 18, 'control') || '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'}<span>${U.esc(T('chrome.close'))}</span></button></div></header>`
      /* the interior holds its own strips' Glass lenses, in its own layer under the header and Adjust NieR (FO-83, 10-window.css) */
      + `<div class="o55-body" data-lg-lens-host=""><div class="o55-stage o55-scene-host"></div><section class="o55-pane"></section></div>`
      + `<div class="o55-live" aria-live="polite" role="status"></div></div>`;
    document.body.appendChild(root);
    S.root = root;
    // The header menu shares the window's clip. Recompute its room when either
    // the window or header controls resize (including wording and look changes).
    const lookRoom = new ResizeObserver(sizeLookMenu);
    lookRoom.observe(root.querySelector('.o55-win'));
    lookRoom.observe(root.querySelector('.o55-head'));
    lookRoom.observe(root.querySelector('.o55-lookslot'));
    root.addEventListener('click', onClick);
    root.addEventListener('input', onInput);
    root.addEventListener('change', onInput);
    ['keydown', 'keyup', 'keypress'].forEach((ev) => root.addEventListener(ev, onKey));
    /* the look menu closes on Escape wherever focus is: a press on its own padding or on a note's words leaves focus on
       the page's body, where the window's own keys never hear it (FO-89); the window's Escape (onKey) closes the menu */
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && S.open && S.lookOpen && (e.target === document.body || e.target === document.documentElement)) onKey(e); });
    root.addEventListener('pointerdown', (e) => { if (e.target.closest('.o55-scrim')) nudge(); });
    /* Input never waits for a performance (hero spec section 1 rule 7): a press or a key while the stage or the skin is
       still playing a moment snaps it to its end state. Caught on the way down, never prevented, so it still acts. */
    const snap = (e) => { if (e.type === 'keydown' && /^(Shift|Control|Alt|Meta|CapsLock|Fn)$/.test(e.key)) return; skin('input', e); };
    root.addEventListener('pointerdown', snap, true);
    root.addEventListener('keydown', snap, true);
    new MutationObserver(() => { if (S.open) syncTheme(true); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-o55-nier', 'data-o55-nier-parts'] });
    document.addEventListener('visibilitychange', () => { root.setAttribute('data-o55-ambient', document.hidden ? 'off' : 'on'); });
    /* Pip watches what you point at (hover intent), wonders at what you type, and is happy at what you choose */
    const pane = root.querySelector('.o55-pane');
    pane.addEventListener('pointermove', (e) => { hv.x = e.clientX; hv.y = e.clientY; }, { passive: true });
    pane.addEventListener('pointerover', (e) => { hv.x = e.clientX; hv.y = e.clientY; wantHover(hoverOf(e.target)); });
    pane.addEventListener('pointerleave', () => wantHover(null));
    pane.addEventListener('focusin', (e) => {
      const b = e.target.closest && e.target.closest('[data-o55-bind]');
      if (b) { const id = b.getAttribute('data-o55-bind'); if (S.pipTyping !== id) { S.pipTyping = id; renderScene(); } }
      const h = hoverOf(e.target);
      if (h && e.target.matches(':focus-visible')) { hv.byFocus = true; hv.want = h; setHover(h); }
    });
    pane.addEventListener('focusout', (e) => {
      if (S.pipTyping && e.target.closest && e.target.closest('[data-o55-bind]')) { S.pipTyping = null; O55.motion.real.setTimeout(() => renderScene(), 0); }
      const to = e.relatedTarget && e.relatedTarget.closest && hoverOf(e.relatedTarget);
      if (hv.byFocus && !to) { hv.byFocus = false; wantHover(null); }
    });
    window.addEventListener('resize', () => { if (S.open) layoutClass(); });
    /* ...and in the frame the size changes, before it is painted: the root is fixed to the viewport, so its own size is the
       window's. In a page resized by the page that holds it (a frame in the same process) the window's resize event comes
       only after that frame, and a slower one after that: the wide two-column window was painted at 740, its stage and
       Take the guided tour cut at the window's edge, for 0.3-1.8 s (FO-88). T3's sandbox, in its own process, had it at once */
    new ResizeObserver(() => { if (S.open) layoutClass(); }).observe(root);
    return root;
  }
  /* The window's brand mark is Pip (DL-235, DR-076: the one kit), still (the brand mark never animates) and drawn in the
     painted look, NieR's with its plain band (X3); the old marionette glyph is kept only for a page without the kit */
  function logo() {
    const K = window.PMLogo;
    if (K && typeof K.mark === 'function') { try { return `<span class="o55-logo o55-logo-pip" data-look="${U.esc(K.look())}">${K.mark({ px: 22, decorative: true })}</span>`; } catch (_) {} }
    return `<svg class="o55-logo" viewBox="0 0 32 32" width="22" height="22" aria-hidden="true"><path d="M5 9h22M16 4v14" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>`
      + `<path d="M8 9v9M24 9v9M16 18v5" stroke="currentColor" stroke-width="1.2" stroke-dasharray="1.6 2.2"/><circle cx="8" cy="21" r="2.6" fill="currentColor"/><circle cx="24" cy="21" r="2.6" fill="currentColor"/><circle cx="16" cy="26" r="2.6" fill="currentColor"/></svg>`;
  }
  /* the window's size from the viewport, by its own rule in 10-window.css (min(1080px, 100vw - 48px) by min(720px,
     100vh - 48px); 100vw - 16px by 100vh - 16px under 560 px), so opening it never forces a layout of the page in
     the middle of its build (films: 150 ms); measured only when the page is zoomed (Settings' interface scale) */
  function winSize() {
    const z = document.body ? Number.parseFloat(document.body.style.zoom) : NaN;
    if (Number.isFinite(z) && z > 0 && z !== 1) { const w = S.root.querySelector('.o55-win'); if (w) { const r = w.getBoundingClientRect(); return { width: r.width, height: r.height }; } }
    const vw = window.innerWidth, vh = window.innerHeight, small = vw <= 560;
    return { width: small ? vw - 16 : Math.min(1080, vw - 48), height: small ? vh - 16 : Math.min(720, vh - 48) };
  }
  function layoutClass() {
    if (!S.root.querySelector('.o55-win')) return;
    const r = winSize(), layout = r.width < 760 ? 'narrow' : r.height < 520 ? 'short' : 'wide';
    if (S.root.getAttribute('data-o55-layout') !== layout) { S.root.setAttribute('data-o55-layout', layout); if (S.open && S.sess) refresh(); }
    /* the concept demo pill folds into a slim tab beside a narrow window (12-components.css) */
    const demo = document.getElementById('o55-demo');
    if (demo && demo.hasAttribute('data-o55-narrow') !== (layout === 'narrow')) demo.toggleAttribute('data-o55-narrow', layout === 'narrow');
  }

  /* ---------------------------------------------------------------- theme */
  let lastLook = null;
  /* Stage colours, once per look. The art asks on every mount (O55.art.tokens). Walking each custom property with
     getPropertyValue forced a style pass per token (films M4: about 0.9 s under Reduced Motion, inside this
     function's remount). --o55-tokpack (20-motion.css) holds every colour. One getComputedStyle reads it, and the
     snapshot is kept until the theme, NieR Mode, its parts or the root's own variables change. A mount copies it.
     The art's own reader stays the fallback when the pack is missing. */
  const TOK_FIELDS = ['bg', 'surface', 'text', 'text2', 'muted', 'border', 'blue', 'magenta', 'lime', 'orange', 'warn', 'error', 'primary', 'raised', 'onInk'];
  const tokSnaps = new Map();
  /* The pack is one read, but that read while the click's scrim is coming down (the opening's syncTheme, before the
     window is held) leaves the new window's paint until the cold open lets the screen go: about half a second with
     no frame at 1600, both NieR themes. Until the first screen has been presented, a miss uses the art's own reader.
     A hit is free, so a later look change still pays one read. */
  let packReady = false;
  const PREVIEW_OK = /^(dark|light)$/;
  function tokenOwner(el) {
    const root = document.documentElement;
    return (el && el.closest && el.closest('[data-theme], [data-o55-nier-preview]')) || root;
  }
  function tokenKey(owner) {
    const root = document.documentElement;
    const pv = owner !== root ? owner.getAttribute('data-o55-nier-preview') : null;
    const preview = PREVIEW_OK.test(pv || '') ? pv : null;
    const nier = root.hasAttribute('data-o55-nier') ? 'nier:' + (root.getAttribute('data-o55-nier-parts') || '') + '|' : '';
    return (owner === root ? 'r|' : 'o|') + nier + (preview ? 'pv:' + preview + ':' + (owner.getAttribute('data-o55-nier-parts') || '') + '|' : '')
      + (owner.getAttribute('data-theme') || '') + '|' + (root.getAttribute('style') || '');
  }
  function tokenFlags(owner) {
    const root = document.documentElement;
    const pv = owner !== root ? owner.getAttribute('data-o55-nier-preview') : null;
    const preview = PREVIEW_OK.test(pv || '') ? pv : null;
    const partsAttr = (owner !== root && owner.getAttribute('data-o55-nier-parts')) || (root.hasAttribute('data-o55-nier') ? (root.getAttribute('data-o55-nier-parts') || '') : null);
    const nier = (root.hasAttribute('data-o55-nier') && owner === root) || !!preview;
    return {
      nier, nierPreview: preview, root: owner === root,
      nierParts: nier && partsAttr != null ? partsAttr.split(/\s+/).filter(Boolean) : null
    };
  }
  function readStageTokens(el) {
    const root = document.documentElement;
    el = el || (S.root && S.root.querySelector('.o55-stage')) || root;
    const owner = tokenOwner(el), key = tokenKey(owner), hit = tokSnaps.get(key);
    if (hit) return Object.assign({}, hit);
    /* a miss on a held screen would style it before it is shown and hand that paint to the release frame; on a screen
       still being built (Reduced Motion builds it shown) it styled the whole new screen inside the click, three times for
       the look screen's tiles: 168 + 85 + 24 ms on Nas1, where the art's own cache (warmed at idle) answers at no cost,
       as it does for a held one (P2-06, Welcome to Get Started) */
    if (!packReady || (el.closest && el.closest('.o55-hold, .o55-entering'))) return null;
    if (tokSnaps.size > 40) tokSnaps.clear();
    const raw = (getComputedStyle(el).getPropertyValue('--o55-tokpack') || '').trim();
    const parts = raw.split('|').map((s) => s.trim().replace(/^["']|["']$/g, ''));
    if (parts.length !== TOK_FIELDS.length || parts.some((s) => !s)) return null;
    const t = tokenFlags(owner);
    TOK_FIELDS.forEach((name, i) => { t[name] = parts[i]; });
    tokSnaps.set(key, t);
    return Object.assign({}, t);
  }
  /* every look already on the window, in one turn, before a remount replaces the nodes */
  function warmStageTokens() {
    if (!S.root) return;
    const nodes = [S.root.querySelector('.o55-stage') || document.documentElement];
    S.root.querySelectorAll('[data-theme], [data-o55-nier-preview]').forEach((n) => nodes.push(n));
    nodes.forEach((n) => { if (n) readStageTokens(n); });
  }
  /* after the screen's own frame has been presented, not in the task that shows it */
  function armStageTokens() {
    const warm = () => { packReady = true; warmStageTokens(); };
    if (packReady) { warm(); return; }
    O55.motion.real.raf(() => O55.motion.real.raf(warm));
  }
  (function hookStageTokens() {
    const art = O55.art;
    if (!art || !art.tokens || art.tokens._o55Packed) return;
    const orig = art.tokens.bind(art);
    function tokens(el) { return readStageTokens(el) || orig(el); }
    tokens._o55Packed = true;
    art.tokens = tokens;
  })();
  /* While the window owns the look preview (open and shown, read from flags only, no layout) and the draft names a look
     and Light or Dark, the Settings tome paints that look rather than the selected Project's stored one (tools/build.py,
     THEME_PREVIEW_PATCHES, inside PM7_SETTINGS_TOME.applyPaint). Create Project selects the new Project and reapplies
     its Settings, which painted the factory Basic Dark for a moment, and the look's save wrote its family before its
     mode, which painted the old mode for a moment; syncTheme put each back, but the wrong theme had been written. With
     the pair the theme never leaves the chosen look while the window is open. Nothing is stored here: the look is still
     saved at the end as before, NieR Mode's paint hook still applies, and once the window closes the selected Project
     paints the page again. */
  const PAINT_FAMILIES = ['basic', 'friendly', 'glass', 'retro', 'nier'];
  window.O55_PAINT_PAIR = function paintPair() {
    const root = S.root;
    if (!S.open || !root || root.hidden || root.getAttribute('data-open') !== 'true' || !document.documentElement.hasAttribute('data-o55-open')) return null;
    const d = S.sess && S.sess.drafts && S.sess.drafts.main;
    if (!d || PAINT_FAMILIES.indexOf(d.theme_family) < 0 || !['light', 'dark', 'auto'].includes(d.theme_mode)) return null;
    return [d.theme_family, d.theme_mode];
  };
  /* the family asked for (PM_THEME's): during NieR's moment the painted look still shows the old one, and comparing the
     paint with the pick put the pick back on every repaint, for ever (Q22) */
  function askedFamily(th) {
    try { const f = window.PM_THEME.getFamily(); if ((O55.LOOKS || []).includes(f)) return f; } catch (_) { /* the paint */ }
    return th.chosen;
  }
  function syncTheme(fromObserver) {
    let th = O55.theme();
    /* While the window is open its look is the one chosen here. Settings reapplies a Project's saved theme when a
       Project is selected (Creating selects the new one), which undid the preview until the look was saved at the
       end, so the look changed twice. Any change that is not the chosen look is put back in the same moment. */
    const want = S.sess && S.sess.drafts && S.sess.drafts.main;
    if (fromObserver && S.open && want && want.theme_family && (askedFamily(th) !== want.theme_family || th.selectedMode !== want.theme_mode)) {
      try { window.PM_THEME.setFamily(want.theme_family, { persist: false }); window.PM_THEME.setMode(want.theme_mode, { persist: false }); th = O55.theme(); } catch (_) {}
    }
    /* NieR Mode repaints Basic in ink without changing the painted family, so it is part of the look */
    const look = th.family + '-' + th.mode + (document.documentElement.hasAttribute('data-o55-nier') ? '-nier' : '');
    S.root.setAttribute('data-family', th.family); S.root.setAttribute('data-mode', th.mode);
    /* the brand's Pip follows the look (its drawing differs by family: Retro's pixels, NieR's band) */
    const lp = S.root.querySelector('.o55-brand .o55-logo-pip');
    if (lp && window.PMLogo && lp.getAttribute('data-look') !== window.PMLogo.look()) lp.outerHTML = logo();
    S.root.querySelector('.o55-stage').setAttribute('data-family', th.family);
    /* after the attributes, before any mount: one read of the colours the new look already computed */
    warmStageTokens();
    if (lastLook && lastLook !== look && fromObserver) {
      /* NieR Mode turned on or off on the look screen (O55.nierLook.busy(): its moment is playing under the reboot's
         cover): the new cast is mounted waiting in the wings (ensembleHold) and lowered in at the reveal. When only NieR
         Mode changed (the chosen look and mode are the same), the four look tiles keep their scenes: the stage, the
         rail, the look menu and the NieR row redraw, and the pane's morph leaves the tiles' hosts alone.
         Reduced Motion and a low-resource computer have no cover and no cross-fade: the old troupe is taken down in
         this same task and the new one is mounted already at its end state, so the pane and the stage change in one
         frame (the slice's first keyframe otherwise held the old troupe for a frame of its own). */
      const instantLook = O55.motion.reduced() || !!O55.motion.lowResource;
      const busy = !instantLook && !!(O55.nierLook && O55.nierLook.busy && O55.nierLook.busy());
      const stage = S.root.querySelector('.o55-stage');
      if (instantLook && stage) stage.querySelectorAll(':scope > .o55-scene-wrap').forEach((n) => n.remove());
      renderScene(true, false, { ensembleHold: busy });
      if (instantLook && stage) {
        const wrap = stage.querySelector(':scope > .o55-scene-wrap');
        if (wrap) { wrap.style.animation = 'none'; wrap.setAttribute('data-o55-entered', ''); }
      }
      renderRail(); refresh(); renderLook();
      /* into or out of NieR the window has no view transition (Q22): the colours its parts ease in from the old look
         (NieR's ink tile and menu row fading out over Glass for up to half a second, film q22-switch) end at once, as
         the page's look cover ends them (js/12-theme-transition.js finishColourTransitions) */
      if (lastLook.endsWith('-nier') !== look.endsWith('-nier') && !S.vt) {
        try { S.root.getAnimations({ subtree: true }).forEach((a) => { if (a.transitionProperty && /color|background|border|shadow|fill|stroke|outline/.test(a.transitionProperty)) a.finish(); }); } catch (_) { /* decoration only */ }
      }
    }
    lastLook = look;
  }
  /* Look reveal: a circular (Retro: stepped) reveal of the new world from the chosen tile. Browser View Transitions
     when available; otherwise the scene cross-fade already covers the change. Input never waits for it. */
  /* FO-243: the look a pick asked for whose reveal has not yet written it. A reveal writes the theme in its update, which
     the browser runs only after it has taken the old picture, a frame or more after the click (seconds on a slow GPU or a
     loaded machine), so until then the painted look is still the old one. A Light picked inside that time read the old
     family off the page and applied Basic Light instead of Glass Light. The pickers read the look through lookAsked():
     the pick still on its way when there is one, and the painted look otherwise, exactly as before. */
  let lookPending = null;
  function lookAsked() {
    if (lookPending) return { family: lookPending.family, mode: lookPending.mode };
    const th = O55.theme();
    return { family: th.chosen, mode: th.selectedMode };
  }
  function applyLook(family, mode, originEl) {
    /* (a look picked here is the person's choice: closed unfinished, the window saves it, FO-216) */
    S.lookPicked = true;
    const mine = { family, mode };
    const apply = () => {
      if (lookPending === mine) lookPending = null;
      try { if (typeof window.PM_THEME.setPair === 'function') window.PM_THEME.setPair(family, mode, { persist: false }); else { window.PM_THEME.setFamily(family, { persist: false }); window.PM_THEME.setMode(mode, { persist: false }); } }
      catch (_) { document.documentElement.setAttribute('data-theme', (typeof window.PM_THEME_PAINT_FAMILY === 'function' ? window.PM_THEME_PAINT_FAMILY(family) : family) + '-' + mode); }
      // Auto and an explicit mode can paint the same colours; the controls still changed.
      if (now.slug === O55.theme().slug) { refresh(); renderLook(); }
    };
    /* the look belongs to the whole onboarding, not to one journey's draft (it was lost at the end when it was picked
       while the Connect draft was active) */
    if (S.sess && S.sess.drafts) { Object.values(S.sess.drafts).forEach((d) => O55.draft.set(d, { theme_family: family, theme_mode: mode })); S.save(); }
    /* the look asked for already (PM_THEME's family: during NieR's moment the paint still shows the old look): nothing
       to reveal, and no Settings note, because nothing is saved here */
    const now = O55.theme(), asked = askedFamily(now);
    /* (against the pick still on its way when there is one: the page shows the look before it) */
    const cur = lookPending || { family: asked, mode: now.selectedMode };
    if (cur.family === family && cur.mode === mode) return;
    /* a later pick replaces one still on its way (this one's reveal, below, sets it again) */
    lookPending = null;
    /* repainting the page for a look is expected heavy work: it never counts toward low-resource mode */
    O55.motion.quiet(2500);
    /* the keys down are only the one that made this pick, if a key did (R36-1): a key whose key-up never reached the page
       (the window lost focus, another app took the key) stayed held, and its next fresh press ended no reveal */
    keysDown.clear(); if (keyNow) keysDown.add(keyNow);
    /* a pick ends a reveal still waiting or playing whichever way it goes on (R38-1): one made without a press or a key
       before it (O55.ui.act, Demo Studio's tools, a direct call) into NieR, or on the instant path, left it to play over
       the new look */
    skipLook();
    /* into or out of NieR (the fifth theme, Q22), also while its moment still plays: NieR's own moment plays inside the
       window (O55.nierLook.pick) */
    if ((family === 'nier') !== (asked === 'nier') && O55.nierLook && O55.nierLook.pick) { O55.nierLook.pick(family, mode, originEl); return; }
    const motionOff = () => O55.motion.reduced() || O55.motion.lowResource;
    if (!document.startViewTransition || motionOff()) { apply(); return; }
    const r = originEl ? originEl.getBoundingClientRect() : { left: innerWidth / 2, top: innerHeight / 2, width: 0, height: 0 };
    const x = r.left + r.width / 2, y = r.top + r.height / 2, end = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    document.documentElement.setAttribute('data-o55-vt', family);
    /* FO-188: the app beneath holds still from the theme's write to the reveal's end (PM_LOOK_HOLD, 11-motion-start.js):
       its after-layout work and the chat's redraw wait (variant B, below: it is not drawn in the new look until the reveal
       ends, so it starts no colour transitions inside the reveal either) */
    const release = window.PM_LOOK_HOLD && window.PM_LOOK_HOLD.begin ? window.PM_LOOK_HOLD.begin() : () => {};
    /* A look's fonts (123 embedded faces) load the first time the page uses them, and each one that arrived during the
       reveal laid the whole page out again: two passes of 3,895 objects inside a Friendly reveal (62 and 70 ms on the VM,
       layout invalidation "Fonts changed"). The update waits for the faces the new look asked for (its first layout runs
       in the window's own look observer, just before this), at most 300 ms, so that layout is done before the reveal's
       first frame. A look whose fonts are already in pays nothing. document.fonts is read only after that observer:
       its ready and status flush the page's style and layout, and read at once they took the new look's whole restyle
       ahead of the window's own attributes, which then restyled the window a second time (491 + 225 ms on the VM). */
    /* FO-188 variant B: the app beneath keeps its old picture through the reveal (20-motion.css data-o55-vt-b) and is
       not rendered while it plays (data-o55-vt-still, set in the update just after the theme's write, before anything
       reads the page): the new look styles and lays out the window and the ground only. When the reveal ends the app
       takes the new look in one go, and its held work follows (PM_LOOK_HOLD). Where the browser cannot give each part
       of the app its own picture (view-transition-name: match-element), the reveal runs as before. */
    const still = !!(window.CSS && CSS.supports && CSS.supports('view-transition-name', 'match-element') && CSS.supports('view-transition-class', 'o55-held'));
    /* (the app is shown for the new reveal's picture of it: skipLook, above, has ended a reveal still playing) */
    document.documentElement.removeAttribute('data-o55-vt-still');
    if (still) document.documentElement.setAttribute('data-o55-vt-b', '');
    /* The whole wait belongs to its transition (R33). One end, whatever ends it: finished, the next pick, a press, a key,
       close() (skipLook, below), or Reduced Motion or low-resource found on at ready. Its 900 ms cap and its frame chain
       stop, its circles and corner clips are cancelled, play() does nothing any more, the app is shown in the new look
       and the held work is released. An obsolete reveal's cap had played its old circles inside the next pick's reveal,
       and Escape closed the window beneath the old window's picture, which stayed on top until the reveal played out. */
    let vt, over = false, cap = 0;
    const made = [];
    const endWait = () => {
      if (over) return;
      over = true; clearTimeout(cap);
      made.forEach((a) => { try { a.cancel(); } catch (_) { /* gone */ } });
      if (S.vtEnd === endWait) S.vtEnd = null;
      if (still && S.vt === vt) { document.documentElement.removeAttribute('data-o55-vt-still'); document.documentElement.removeAttribute('data-o55-vt-b'); }
      release();
    };
    const update = () => {
      if (still && !over) document.documentElement.setAttribute('data-o55-vt-still', '');
      apply();
      if (!document.fonts) return undefined;
      return Promise.resolve().then(() => {
        const F = document.fonts;
        if (F.status !== 'loading') return undefined;
        return Promise.race([F.ready, new Promise((res) => setTimeout(res, 300))]);
      });
    };
    lookPending = mine;
    try { vt = S.vt = document.startViewTransition(update); S.vtEnd = endWait; }
    catch (_) { release(); S.vt = null; ['data-o55-vt', 'data-o55-vt-b', 'data-o55-vt-still'].forEach((a) => document.documentElement.removeAttribute(a)); apply(); return; }
    vt.ready.then(() => {
      if (over) return;
      /* Reduced Motion or low-resource switched on between the press and ready: the look shows at once, as it would
         have had either been on at the press */
      if (motionOff()) { try { vt.skipTransition(); } catch (_) { /* done */ } endWait(); return; }
      const retro = family === 'retro';
      /* (variant B: the window is a picture of its own, revealed by the same circle as the ground) */
      const timing = { duration: retro ? 520 : 760, easing: retro ? 'steps(8, end)' : O55.motion.familyCss[family] === 'steps(6, end)' ? 'ease' : 'cubic-bezier(0.2,0,0,1)' };
      const anims = ['root'].concat(still ? ['o55-win'] : []).map((name) => document.documentElement.animate({ clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${end}px at ${x}px ${y}px)`] },
        Object.assign({ pseudoElement: `::view-transition-new(${name})` }, timing)));
      /* (variant B: the window's old picture gives way where the circle has passed, 20-motion.css --o55-vt-r) */
      if (still) anims.push(document.documentElement.animate({ '--o55-vt-r': ['0px', end + 'px'], '--o55-vt-x': [x + 'px', x + 'px'], '--o55-vt-y': [y + 'px', y + 'px'] },
        Object.assign({ pseudoElement: '::view-transition-old(o55-win)', fill: 'forwards' }, timing)));
      /* FO-188 (c): the circle starts once the new look's frames flow. The first frame in a new look is a one-off cost: a
         task at the first frame, and on a look's first use a GPU pause of 165-592 ms while the new look is rastered
         (Alexis, t-b14); started at ready, the circle's fast first part was spent inside them, the part Jared misses. So the
         animations wait at their first keyframe (the circle at 0: the old picture stays on screen) and start together on
         the third of three frames on time in a row, or 900 ms after ready at the latest; at once on a hidden page (a
         low-resource computer, or Reduced Motion, found on at ready or at the start, skips the reveal). 'o55:reveal' is
         sent on window as they start (the kit check times the circle from it). */
      anims.forEach((a) => { try { a.pause(); } catch (_) { /* gone */ } });
      /* While it waits, the new picture is clipped to a path whose box is the whole viewport but which shows only two
         1-pixel squares in opposite corners: a picture closed to nothing is not drawn at all, and a look's first raster
         (the GPU pause) then came on the circle's first frame, 244-255 ms on a first Glass pick (Alexis, t-b16), however
         long it had waited; clipped this way the whole new look is drawn while the old picture still shows. Made after the
         circles, so it is the clip that applies until play() takes it away. Frames flow when three come on time in a row. */
      const W = innerWidth, H = innerHeight, corners = `path('M0 0h1v1h-1z M${W - 1} ${H - 1}h1v1h-1z')`;
      const holds = ['root'].concat(still ? ['o55-win'] : []).map((name) => document.documentElement.animate({ clipPath: [corners, corners] },
        { pseudoElement: `::view-transition-new(${name})`, duration: 60000 }));
      made.push(...anims, ...holds);
      let go = false, last = null, onTime = 0;
      const play = () => {
        if (go || over) return;
        if (motionOff()) { try { vt.skipTransition(); } catch (_) { /* done */ } endWait(); return; }
        go = true; clearTimeout(cap);
        holds.forEach((a) => { try { a.cancel(); } catch (_) { /* gone */ } });
        anims.forEach((a) => { try { a.play(); } catch (_) { /* gone */ } });
        try { window.dispatchEvent(new Event('o55:reveal')); } catch (_) { /* none */ }
      };
      const flowing = (now) => {
        if (go || over) return;
        onTime = last != null && now - last < 34 ? onTime + 1 : 0;
        if (onTime >= 2) { play(); return; }
        last = now; O55.motion.real.raf(flowing);
      };
      if (document.hidden) play();
      else { cap = setTimeout(play, 900); O55.motion.real.raf(flowing); }
      /* the window's own colour transitions end here too, as NieR's path ends them (syncTheme): about 500 of its elements
         eased from the old colours inside the circle and were restyled in every frame of the reveal (the rig's frames,
         25 ms each on the VM). At ready the new look's style is computed, so asking forces nothing. */
      try { S.root.getAnimations({ subtree: true }).forEach((a) => { if (a.transitionProperty && a.playState === 'running' && /color|background|border|shadow|fill|stroke|outline/.test(a.transitionProperty)) a.finish(); }); } catch (_) { /* decoration only */ }
    }).catch(() => {});
    /* what waited is still the look's repaint: it never counts toward low-resource mode either (it ran past the click's
       quiet and switched the VM to the instant path after two changes) */
    vt.finished.finally(() => {
      if (lookPending === mine) lookPending = null;
      O55.motion.quiet(2500);
      /* (variant B: the app takes the new look now, in the frame of the transition's own end restyle: endWait(), above) */
      endWait();
      if (S.vt === vt) { S.vt = null; document.documentElement.removeAttribute('data-o55-vt'); }
    });
  }
  /* The app beneath holds still while the window is open (README Performance rule 6). A theme written under the window
     (a Project's settings loading as it is selected, the look saved into it) has the app's own listeners announce a
     resize that never happened, and every resize listener of the page then re-measures it under the window (films M4:
     most of a second at Created). Such synthetic resizes wait while the window is open; one stands for them all once
     it has closed. A real resize (the browser's own, trusted) always passes. They are held where they are sent: the
     page's resize listeners are registered before this module, and a listener on the window itself cannot run ahead
     of them. */
  let heldResize = false;
  const sendEvent = window.dispatchEvent;
  window.dispatchEvent = function dispatchEvent(ev) {
    if (ev && ev.type === 'resize' && !ev.isTrusted && S.open && document.documentElement.hasAttribute('data-o55-open')) { heldResize = true; return true; }
    return sendEvent.call(this, ev);
  };
  /* Input never waits for the look reveal. While a view transition plays, the browser hands every click to the page
     root, and on a heavy page on a slow computer the reveal outlasted a second: an early Continue was lost. A press
     during the reveal ends it at once, and the click goes to whatever was under the pointer. A key ends it the same way
     wherever focus is (a deliberate key, below; a key-up never does: Space picks a look on its key-up), and so does
     close(): Escape, or the Close button by keyboard, closed the window beneath the old window's picture (R33).
     skipLook() is the one interruption: the transition is skipped and its wait's end (applyLook's endWait()) runs at
     once, in the same task. */
  function skipLook() {
    const vt = S.vt, endWait = S.vtEnd;
    if (!vt) return;
    try { vt.skipTransition(); } catch (_) { /* done */ }
    if (endWait) endWait();
  }
  document.addEventListener('pointerdown', (e) => {
    if (!S.vt) return;
    skipLook();
    S.vtPress = { x: e.clientX, y: e.clientY, t: performance.now() };
  }, true);
  /* FO-243: the click is judged from the press's release, not its start. On a slow machine the press's own work (the
     skipped reveal, the new look's restyle) held the release back for seconds, and a press 1.5 s old lost its click:
     Light picked just after Glass did nothing and the window stayed in Glass Dark. A press whose click never came is
     still let go 1.5 s after its release. Where it was released is kept too: the click is handed on only when the
     release is on the control that was pressed (below). */
  document.addEventListener('pointerup', (e) => { const k = S.vtPress; if (k && k.up == null) { k.up = performance.now(); k.ux = e.clientX; k.uy = e.clientY; } }, true);
  /* Only a deliberate key ends it (R35). A key held down is not pressed again: a look picked by keyboard (Enter on its
     row) began its reveal with that key, and its auto-repeat (flagged or not) is not new input; a key counts again once
     it has come up. Nor is a key that says nothing to the page: an IME's composition (isComposing, 'Process', keyCode
     229, the Enter that commits it), a dead key's accent, a modifier or lock (AltGr among them), the system's own keys
     (media, volume, brightness, launch, browser, power, PrintScreen) or one the browser cannot name. */
  const keysDown = new Set(), keyOf = (e) => e.code || e.key;
  /* (the key whose keydown is being handled, until its task ends: Enter on a look row picks it in that task) */
  let keyNow = null;
  const notInput = (e) => e.isComposing || e.keyCode === 229
    || /^(Process|Dead|Unidentified|Shift|Control|Alt|AltGraph|Meta|OS|Super|Hyper|CapsLock|NumLock|ScrollLock|Fn|FnLock|Symbol|SymbolLock|PrintScreen)$/.test(e.key)
    || /^(Audio|Media|Volume|Launch|Browser|Brightness|Mic|Power|WakeUp|Sleep|Standby|Eject|Hibernate|LogOff)/.test(e.key);
  document.addEventListener('keydown', (e) => {
    const k = keyOf(e), again = e.repeat || keysDown.has(k);
    keysDown.add(k);
    keyNow = k; O55.motion.real.setTimeout(() => { if (keyNow === k) keyNow = null; }, 0);
    if (S.vt && !again && !notInput(e)) skipLook();
  }, true);
  document.addEventListener('keyup', (e) => { keysDown.delete(keyOf(e)); }, true);
  window.addEventListener('blur', () => keysDown.clear());
  document.addEventListener('visibilitychange', () => keysDown.clear());
  document.addEventListener('click', (e) => {
    const k = S.vtPress; if (!k) return;
    S.vtPress = null;
    if (performance.now() - (k.up != null ? k.up : k.t) > 1500 || e.target !== document.documentElement) return;
    const el = document.elementFromPoint(k.x, k.y);
    if (!el || el === document.documentElement) return;
    /* FO-243: a press is cancelled, as on any button, when it is released somewhere else. Held on Continue (or on
       Light) through the reveal, dragged off and released on the heading, it still clicked Continue: the browser's click
       went to the page root, and the press point alone was hit. Both points are hit now, on the page as it is at the
       click, and each is taken up to the control it lies in; the click is handed on only when they are the same one. */
    const up = k.ux == null ? el : document.elementFromPoint(k.ux, k.uy);
    const c = pressControl(el);
    if (pressControl(up) !== c) return;
    /* FO-243: the click goes to the control the press resolved to, not the raw hit. Over a mode button's icon the hit
       is its svg or path, which has no click(): the call threw after the browser's click was already cancelled, and
       Light pressed on its icon during the Glass reveal was lost. An element with no click() is sent a click event. */
    e.stopPropagation(); e.preventDefault();
    if (typeof c.click === 'function') c.click();
    else c.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, composed: true, clientX: k.x, clientY: k.y }));
  }, true);
  const PRESSABLE = 'button, a[href], input, select, textarea, summary, label, [data-o55-do], [role="button"], [role="link"], '
    + '[role="menuitem"], [role="menuitemradio"], [role="menuitemcheckbox"], [role="option"], [role="radio"], [role="checkbox"], [role="switch"], [role="tab"]';
  const pressControl = (n) => (n && n.closest && n.closest(PRESSABLE)) || n;

  /* ---------------------------------------------------------------- rail */
  function renderRail() {
    const nav = S.root.querySelector('.o55-rail');
    const def = SCREENS.defs[S.sess.screen] || {};
    /* S.railHold: the skin holds the rail in its old state until its own beat moves it (NieR's rail walk on the act
       card's landing, the opening's header assembly) */
    const pr = S.railHold || O55.stages.progress(S, def);
    const fam = O55.theme().family, live = !S.railHold && canBack();
    /* a finished chapter's bead holds a check (HANDOFF W3: "The check marks sit inside their beads"), in the accent's own
       ink; NieR's headers draw theirs (11-window-nier.css). Sized from the bead itself, so no rule here keys on the bead
       (one did and slowed the app's chat drag, see resize_perf in the lane report). */
    const nierMark = O55.theme().nier && document.documentElement.matches('[data-o55-nier-parts~="headers"]');
    const tick = nierMark ? '' : '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false" style="display:block;width:100%;height:100%;color:var(--o55-on-accent)"><path d="M3.2 6.3l1.9 1.9 3.8-4.2" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    const items = pr.chapters.map((ch, i) => {
      const state = i < pr.index ? 'done' : i === pr.index ? 'current' : 'next', name = T('chapters.' + ch);
      /* a finished chapter's bead and name take you back to its first screen (railJump) */
      const back = state === 'done' && live && backTo(ch) >= 0;
      return `<li class="o55-railitem" data-state="${state}" data-chapter="${ch}" data-key="rail-${ch}"${state === 'current' ? ' aria-current="step"' : ''}>`
        + `<span class="o55-railstring" aria-hidden="true"></span><span class="o55-railnode" aria-hidden="true"${back ? ` data-o55-do="railJump" data-arg="${ch}"` : ''}>${state === 'done' ? tick : ''}</span>`
        + (back ? `<button type="button" class="o55-raillabel o55-railjump" data-o55-do="railJump" data-arg="${ch}" aria-label="${U.esc(T('pip.stage.rail.back', { name }))}" data-pm-hover-exempt="true"><span>${U.esc(name)}</span></button>`
          : `<span class="o55-raillabel">${U.esc(name)}</span>`) + '</li>';
    }).join('');
    const zip = O55.pipStage && O55.pipStage.h.kit() ? '<svg class="o55-railzip" aria-hidden="true" data-morph-skip></svg><span class="o55-railpip" aria-hidden="true" data-morph-skip></span>' : '';
    U.morph(nav, `${zip}<div class="o55-railbar o55-railbar-${fam}" aria-hidden="true"></div><ol class="o55-raillist" aria-label="${U.esc(pr.announce)}">${items}</ol>`);
    nav.setAttribute('data-count', pr.chapters.length);
    /* Pip rides the bar as the current chapter's marker (58-rig.js O55.pipStage.rail); the morph keeps its nodes */
    if (O55.pipStage && O55.pipStage.rail && O55.pipStage.h.kit()) { nav.setAttribute('data-o55-pip', ''); O55.pipStage.rail.mount(nav, pr.index, O55.pipStage.h.theme()); }
  }
  /* Back to a finished chapter from the rail (HANDOFF W3: "filled beads that jump back on a click"; the concept's rail):
     to the first screen of that chapter this run went through, as Back would walk there, and only while Back is
     allowed where you are (never across the commit: Creating, Protect, AI and Ready have no Back). */
  const chapterOf = (id) => { const d = SCREENS.defs[id]; return d ? (d.chapterFor ? d.chapterFor(S) : d.chapter) || 'welcome' : null; };
  function canBack() {
    const def = SCREENS.defs[S.sess.screen];
    if (!def || (def.onBack && def.onBack(S) === false) || S.ctx().committed) return false;
    const f = def.foot ? def.foot(S) : null;
    return !(f && f.back === false);
  }
  function backTo(ch) {
    const h = S.sess.history || [];
    let at = -1;
    for (let i = h.length - 1; i >= 0; i--) { const c = chapterOf(h[i]); if (c === ch) at = i; else if (at >= 0) break; }
    while (at >= 0 && at < h.length && chapterOf(h[at]) === ch && SCREENS.defs[h[at]].skipOnBack && SCREENS.defs[h[at]].skipOnBack(S)) at++;
    return at >= 0 && at < h.length && chapterOf(h[at]) === ch ? at : -1;
  }
  function railJump(ch) {
    flushOpen();
    if (!canBack()) return;
    txnDiscard();
    prune();
    const at = backTo(ch); if (at < 0) return;
    const id = S.sess.history[at];
    S.sess.history = S.sess.history.slice(0, at);
    go(id, { dir: 'back', noHistory: true, fromHistory: true });
  }
  /* A choice made: a helper in the scene cheers for it and the rail's marker for this chapter gives a small bump. The
     choice is still recorded per chapter. (Choices used to fly up and hang on the rail as small icons; people read
     them as meaningless symbols, so the rail shows only the chapters - Jared, 2026-09-27.) */
  function charm(fromEl, label, glyph) {
    /* a choice made: a helper in the scene cheers for it */
    if (O55.art.react) O55.motion.after(120, () => O55.art.react(S.root.querySelector('.o55-stage')));
    const def = SCREENS.defs[S.sess.screen] || {};
    const ch = (def.chapterFor ? def.chapterFor(S) : def.chapter) || 'welcome';
    const existing = S.sess.charms.findIndex((c) => c.chapter === ch && c.slot === (def.charmSlot || def.id));
    const entry = { chapter: ch, label, glyph, slot: def.charmSlot || def.id };
    if (existing >= 0) S.sess.charms[existing] = entry; else S.sess.charms.push(entry);
    S.save();
    renderRail();
    const n = S.root.querySelector(`.o55-railitem[data-chapter="${ch}"] .o55-railnode`);
    const th = O55.theme();
    if (n && !O55.motion.reduced()) O55.motion.play(n, th.family === 'retro' ? [{ opacity: 0.2 }, { opacity: 1 }] : [{ transform: 'scale(1.5)' }, { transform: 'scale(1)' }],
      { duration: 320, easing: th.family === 'retro' ? 'steps(2, end)' : th.nier ? 'steps(3, end)' : 'cubic-bezier(0.34,1.56,0.64,1)' });
  }

  /* ---------------------------------------------------------------- render */
  const val = (v) => (typeof v === 'function' ? v(S) : v);
  /* the footer's controls that have a ? of their own (Ready's Tour and Enter, Welcome's Skip): their explainer opens at
     the end of the screen's content, never inside the footer's row */
  let footTips = [];
  function footHtml(foot, def, choose) {
    foot = foot || {};
    footTips = [];
    const back = foot.back === false ? '' : `<button type="button" class="o55-btn o55-ghost o55-back" data-o55-do="back" data-pm-hover-exempt="true">${backIcon()}<span>${U.esc(T('chrome.back'))}</span></button>`;
    const secs = (foot.secondary || []).filter(Boolean), sec = secs.map((b) => btn(b, 'o55-secondary', true)).join('');
    const pri = foot.primary ? btn(foot.primary, 'o55-primary', true) : '';
    const note = foot.note ? `<span class="o55-footnote">${U.esc(foot.note)}</span>` : '';
    return `<footer class="o55-foot o55-st" style="--i:4">${back}${note}<span class="o55-footgrow">${secs.length || note ? '' : keysHtml(foot, choose)}</span>${sec}${pri}</footer>`;
  }
  /* The footer's own fit (Q4, Jared 2026-11-07: "A, do the change to only wrap when it doesn't fit"). Back gives up its
     word (its chevron stays, at least 40 px: 10-window.css) only when the footer's controls, laid out on one line at
     their own widths, no longer fit in the footer; the other labels then wrap, by the footer's flex, only if they still
     do not fit. So nothing wraps while it fits, and as the footer narrows no label returns to one line (group 6 hid the
     word below a fixed 520 px whatever the footer held: Basic's labels went from one line to two, back to one, then
     two). The one-line width is read once per footer, look and wording (the footer laid out at max-content for that one
     read) and compared whenever the screen's layer changes size, after layout and before that frame is painted. */
  const footNeed = new WeakMap();
  function footKey(foot) {
    const de = document.documentElement;
    return [S.root.getAttribute('data-family'), S.root.getAttribute('data-mode'), S.root.getAttribute('data-o55-layout'), de.getAttribute('data-o55-nier'),
      de.getAttribute('data-o55-nier-parts'), de.getAttribute('style'), document.body ? document.body.style.zoom : '', document.fonts ? document.fonts.status : '',
      foot.childElementCount, foot.textContent].join('|');
  }
  /* the footer's width as laid out, which no transform reaches: the first reading is taken before the first paint, under
     the window's opening keyframe, and a rotated box's bounding width grows with its height (Friendly's entrance turns
     the window 0.6 degrees, so the drawn footer, labels on two lines, read 0.1 px wider than its one-line width and
     kept Back's word at 1092 until the next resize; opus-recheck-look8b Q4-2) */
  const footW = (foot) => parseFloat(getComputedStyle(foot).width) || 0;
  function fitFoot(layer) {
    const foot = layer && layer.isConnected ? layer.querySelector(':scope > .o55-foot') : null;
    if (!foot) return;
    if (!foot.querySelector(':scope > .o55-back') || S.root.getAttribute('data-o55-layout') === 'narrow') { if (foot.hasAttribute('data-o55-fit')) foot.removeAttribute('data-o55-fit'); return; }
    const key = footKey(foot);
    let need = footNeed.get(foot);
    if (!need || need.key !== key || need.room == null) {
      const room = footW(foot), was = foot.getAttribute('data-o55-fit');
      foot.setAttribute('data-o55-fit', 'measure');
      need = { key, w: footW(foot), room };
      if (was === null) foot.removeAttribute('data-o55-fit'); else foot.setAttribute('data-o55-fit', was);
      footNeed.set(foot, need);
    }
    /* exactly: a footer even one layout unit (1/64 px) short of its one-line width shrinks its labels, which wrap, so
       Back's word must go there (a half-pixel allowance kept it while both labels wrapped, and a pixel narrower they went
       back to one line: Friendly Light 1092, NieR Dark 1086, Glass Light 1039; opus-recheck-look8 Q4-1). Both widths are
       the same element's used width, so equal layouts read equal and a unit short reads less, at any page zoom. */
    const fit = need.w <= need.room ? 'full' : 'chevron';
    if (foot.getAttribute('data-o55-fit') !== fit) foot.setAttribute('data-o55-fit', fit);
  }
  /* (the layer's width is the footer's; a size change re-reads the room, and the morph of a quiet redraw, which drops the
     attribute, is answered from what was read) */
  const footRoom = typeof ResizeObserver === 'function' ? new ResizeObserver((entries) => {
    for (const e of entries) {
      if (!e.target.isConnected) { footRoom.unobserve(e.target); continue; }
      const foot = e.target.querySelector(':scope > .o55-foot'), need = foot && footNeed.get(foot);
      if (need) need.room = null;
      fitFoot(e.target);
    }
  }) : null;
  /* NieR Mode's key prompts (hero spec Q7): the keys the window answers, between Back and the primary, as ink keycaps
     with mono words; only while NieR Mode is painted (shown under YoRHa headers on a wide window with a fine pointer,
     11-window-nier.css), never beside other buttons, and hidden from screen readers (the keys are the window's own) */
  function keysHtml(foot, choose) {
    if (!O55.theme().nier) return '';
    const k = (cap, word) => `<span class="o55nw-key"><b>${U.esc(cap)}</b>${U.esc(word)}</span>`;
    return `<span class="o55nw-keys" aria-hidden="true">${foot.primary ? k(T('nierWindow.keys.enterCap'), T('nierWindow.keys.enter')) : ''}`
      + `${k(T('nierWindow.keys.escCap'), T('nierWindow.keys.esc'))}${choose ? k('\u2190 \u2192', T('nierWindow.keys.choose')) : ''}</span>`;
  }
  const backIcon = () => U.nx('chevron-left', 16, 'control') || '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>';
  /* An action button with a tip of its own (Try again, Check again, Trust this device) has its ? beside it (b.tip: false
     for none, or another id); in the footer the ? stays beside the button and its explainer opens in the content */
  function btn(b, cls, inFoot) {
    /* (b.reasonFor: the control a refused press points to, brought into view with its reason: RV-19) */
    const dis = b.disabled ? ` aria-disabled="true" data-disabled-reason="${U.esc(b.reason || '')}"${b.reasonFor ? ` data-reason-for="${U.esc(b.reasonFor)}"` : ''}` : '';
    const tid = b.tip === false || !O55.tips ? null : b.tip || O55.tips.exact(b.do, b.arg);
    /* (b.by: a group's note that describes this button, its ? drawn beside the question it answers) */
    const by = tid || (b.by && O55.tips ? b.by : null);
    const html = `<button type="button" class="o55-btn ${cls}${b.cls ? ' ' + b.cls : ''}" data-o55-do="${U.esc(b.do)}"${b.arg != null ? ` data-arg="${U.esc(b.arg)}"` : ''}${dis}${by ? O55.tips.described(by) : ''} data-pm-hover-exempt="true"${b.id ? ` data-key="${U.esc(b.id)}"` : ''}>`
      + (b.icon ? U.icon(b.icon) : '') + `<span>${U.esc(b.label)}</span></button>`;
    if (!tid) return html;
    if (!inFoot) return O55.tips.opt(tid, html, 'o55-opt-inline', 'span', { note: b.note });
    const qh = O55.tips.q(tid); if (!qh) return html;
    footTips.push(tid);
    return `<span class="o55-opt o55-opt-inline o55-opt-foot" data-key="opt-${U.esc(tid)}">${html}${qh}</span>`;
  }
  O55.ui = { btn };

  function paneHtml(def) {
    const eyebrow = val(def.eyebrow), title = val(def.title), lead = val(def.lead), body = def.body ? def.body(S) : '';
    const foot = footHtml(def.foot ? def.foot(S) : {}, def, /o55-choices|o55-tiles/.test(body));
    const footNote = S.tip && footTips.includes(S.tip.id) ? O55.tips.explainer(S.tip.id) : '';
    return `<div class="o55-scroll" data-key="scroll"><div class="o55-content">`
      + (eyebrow ? `<p class="o55-eyebrow o55-st" style="--i:0">${U.esc(eyebrow)}</p>` : '')
      + `<h1 class="o55-title o55-st" style="--i:1" id="o55-h" tabindex="-1">${U.esc(title || '')}</h1>`
      + (lead ? `<p class="o55-lead o55-st" style="--i:2">${U.esc(lead)}</p>` : '')
      + `<div class="o55-main o55-st" style="--i:3" data-key="main">${resumedBanner(def)}${body}${footNote}</div></div></div>` + foot;
  }

  /* Reopening lands on the exact saved screen with a quiet "Picking up where you left off" and Start over; the banner
     stays until the person moves on. The welcome screen shows its own version. */
  function resumedBanner(def) {
    if (!S.resumed || S.resumedShownOn !== def.id || def.id === 'welcome') return '';
    return `<div class="o55-banner" data-key="resumed">${O55.c.small('history', 18)}<span>${U.esc(T('welcome.resumed'))}</span>${O55.c.link(T('welcome.startOver'), 'startOver')}</div>`;
  }
  /* ---------------------------------------------------------------- Pip's stage (DL-238)
     The window keeps one stage (O55.pipStage, 58-rig.js) for its life and directs it on every render: the screen's
     spec (O55.pipScenes, 55-scenes.js) from the session, what the pointer rests on, the field being typed into and
     what has gone wrong (O55.pipOops). The stage follows the painted look (NieR Mode is its own world), the window's
     layout (wide: the tall pane beside the screen; narrow: a strip above it; short: a short strip) and Reduced Motion. */
  const LAYOUT = { wide: 'portrait', narrow: 'banner', short: 'compact' };
  const stageLayout = () => LAYOUT[S.root.getAttribute('data-o55-layout')] || 'portrait';
  let lastOops = null, cheering = null, lastLine = null, holdLineT = null, holdCheerT = null, lastSuccess = null;
  /* every cheer Pip has said, for the kit's checks (a cheer's words can also be a screen's own line, so text alone can't tell) */
  const cheerLog = [];
  /* Pip's cheer means something succeeded (RV-11): an operation finished or an owner's answer was adopted
     (o55:succeeded, 62-flow.js F.op and 30-owners.js adopt), never an error leaving the screen */
  window.addEventListener('o55:succeeded', (e) => {
    const d = e.detail || {};
    lastSuccess = { at: performance.now(), startedAt: d.startedAt != null ? d.startedAt : performance.now(), screen: d.screen || (S.sess && S.sess.screen), key: d.kind === 'op' ? d.key : null };
    if (S.open) O55.motion.real.setTimeout(() => { if (S.open) renderScene(); }, 0);
  });
  function stageOf() {
    const host = S.root && S.root.querySelector('.o55-stage');
    if (!host || !O55.pipStage || !O55.pipStage.h.kit()) return null; /* the kit is the glyph system's head module */
    const H = O55.pipStage.h, st = O55.pipStage.ensure(host, { theme: H.theme(), layout: stageLayout(), reduced: O55.motion.reduced() });
    st.setReduced(O55.motion.reduced()); st.setLayout(stageLayout()); st.setTheme(H.theme());
    /* a block down on Creating's stack: Continue may now go on (O12 B, 72-screens-review.js landing) */
    if (!st.onLanded) st.onLanded = () => { if (S.open && S.sess.screen === 'creating' && (S.sess.commit || {}).state === 'done') refresh(); };
    return st;
  }
  function renderScene(force, hold, o) {
    const def = SCREENS.defs[S.sess.screen]; if (!def) return;
    const st = stageOf(); if (!st) return;
    if (hold) st.hold(true);
    st.setActive(!!S.open);
    const layer = S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out)');
    /* what has gone wrong, read off the screen; once it is put right, Pip cheers (pip.cheer.<key>) */
    let oops = layer && !(layer.classList.contains('o55-hold')) ? O55.pipOops.read(layer) : null;
    /* a press refused with its reason (Continue on an empty name): Pip says what is missing, and keeps saying so until
       the press would go through (Astra m02) */
    if (!oops && o && o.refused) oops = o.refused;
    const still = (r) => !!(r && layer && Array.from(layer.querySelectorAll('[aria-disabled="true"][data-o55-do]')).some((n) => n.getAttribute('data-o55-do') === r.do && (n.getAttribute('data-arg') || '') === r.arg && (r.reason == null || (n.getAttribute('data-disabled-reason') || '') === r.reason))) /* (p35: a reason that changed is not still refused) */;
    if (!oops && lastOops && lastOops.refused && lastOops.screen === S.sess.screen && still(lastOops.refused)) oops = { key: lastOops.key, face: lastOops.face, refused: lastOops.refused };
    /* a fault still shows that Pip has no line for: Pip stays on it (its general line) instead of cheering the one it
       replaced; a cheer comes only when the screen shows no fault at all (RV-6) */
    if (!oops && layer && !layer.classList.contains('o55-hold') && O55.pipOops.faultShown(layer)) oops = { key: null, face: 'oops' };
    const spec = O55.pipScenes.spec(S, { hover: S.pipHover, typing: S.pipTyping, oops, picked: o && o.picked });
    spec.screen = S.sess.screen;
    /* a look only looked at: Pip's bubble types its line without its voice (Jared's O6, "no sound on hover"); the line
       is voiced when the look is picked (picked()) */
    if (S.sess.screen === 'look' && S.pipHover && !(o && o.picked)) spec.mute = true;
    if (o && o.sayNow) spec.sayNow = true;
    /* (the screen plays its own soft warning; Pip only says so, at once) */
    if (oops && (!lastOops || lastOops.key !== oops.key || lastOops.screen !== S.sess.screen)) spec.sayNow = true;
    /* The cheer is for the owner's result, not for the error leaving the screen: while a retry is under way (an
       operation running, a wait's loader showing) Pip thinks with the screen, and cheers once it has succeeded; a
       second failure brings the oops back (Astra M01) */
    /* RV-11: the cheer needs a real success for the thing that failed. A fault read from a banner, a note or a row waits
       for an operation or an owner's answer that succeeded after it appeared (a retry); a field's error, for that field
       to be there again, filled and without it (or such a success); a refused press, for that press to go through. A
       fault that only left (another way chosen, a skip, a token instead of a sign-in) is no success: Pip goes quiet. */
    const now = performance.now();
    if (lastOops && lastOops.screen !== S.sess.screen) lastOops = null;
    let cheer = null, won = false;
    if (oops) {
      const same = lastOops && lastOops.key === oops.key;
      const fieldEl = oops.el && oops.el.closest && oops.el.closest('.o55-field[data-key]');
      /* (a success while the fault still shows did not put it right: it never counts later) */
      let since = same ? lastOops.since : now; if (lastSuccess && lastSuccess.at >= since) since = lastSuccess.at + 1;
      lastOops = { key: oops.key, face: oops.face, screen: S.sess.screen, refused: oops.refused || null, since, field: same ? lastOops.field : (fieldEl ? fieldEl.getAttribute('data-key') : null) };
    } else if (lastOops) {
      won = !!(lastSuccess && lastSuccess.at >= lastOops.since && lastSuccess.startedAt >= lastOops.since - 100 && lastSuccess.screen === S.sess.screen);
      let ok = won, gone = false;
      if (lastOops.refused) {
        const r = lastOops.refused, c = layer && Array.from(layer.querySelectorAll('[data-o55-do]')).find((n) => n.getAttribute('data-o55-do') === r.do && (n.getAttribute('data-arg') || '') === r.arg);
        ok = ok || !!(c && c.getAttribute('aria-disabled') !== 'true'); gone = !c;
      } else if (lastOops.field) {
        const f = layer && layer.querySelector(`.o55-field[data-key="${CSS.escape(lastOops.field)}"]`), i = f && f.querySelector('input, textarea');
        ok = ok || !!(f && i && i.type !== 'password' && String(i.value || '').trim() && !f.querySelector('.o55-err'));
        gone = !f;
      }
      /* typing over a taken name makes it free at its first letter, and bad/name? breaks the rule a letter later; a refused
         Continue goes through at the first letter of a new name or code too: a field's or a refused press's cheer waits
         until the typing stops and is said only if it is still right then (FA-9) */
      const typing = S.typedAt ? performance.now() - S.typedAt : Infinity;
      if (ok && !won && (lastOops.field || lastOops.refused) && typing < 1200) {
        ok = false;
        O55.motion.real.clearTimeout(holdCheerT); holdCheerT = O55.motion.real.setTimeout(() => { if (S.open) renderScene(); }, 1250 - typing);
      }
      /* (a field or a control away while something runs, such as a key being checked, is not the person moving on) */
      /* (some screens redraw into their waiting state a moment before the operation registers: the waiting pill or Pip's
         waiting line count too, 73-screens-ai.js keyCheck) */
      const running = Object.values(S.sess.ops || {}).some((x) => x && x.state === 'running') || !!(layer && layer.querySelector('[aria-busy="true"], .o55-ldwrap, [data-pip-loader], .o55-pill-wait'))
        || /^(signingIn|installing|testing|checking|working|waiting|looking|reading|connecting)$/.test(spec.lineId || '') || (spec.pip && spec.pip.mood === 'think');
      if (ok && lastOops.face === 'oops') { cheer = lastOops; lastOops = null; }
      else if (ok || (gone && !running) || now - lastOops.since > 30000) lastOops = null; /* put right without a cheer of its own, moved on, or long ago */
    }
    /* the cheer is said through, even while the screen settles around it (its line would otherwise be replaced by the
       next refresh's ordinary one). On a screen whose lines report an operation (spec.speech, 55-scenes.js) the cheer
       belongs to what it cheers: the operation that succeeded, for the inputs it ran with, or else where the screen
       stands now. It stands only while that is still what the screen shows: another account typed as it begins leaves
       no "In! The folder opened." over a check that is gone, and a success for inputs already changed is not cheered
       (FO-41). The stage drops a line whose owner is gone at once (58-rig.js direct). */
    const sp = spec.speech || null;
    const aiOwner = cheer && won && S.sess.screen === 'ai' && O55.ai ? O55.ai.speechOwner(S, lastSuccess.key) : null;
    const live = (owner) => !owner || (owner.kind === 'ai-account' ? O55.ai.speechLive(S, owner) : owner === (sp && sp.id));
    const owner = aiOwner || (!cheer || !sp ? null : won && lastSuccess.key ? sp.screen + '|' + lastSuccess.key + '|done' : sp.id);
    if (cheer && !live(owner)) cheer = null;
    if (cheer) { cheering = { text: O55.pipOops.cheer(cheer.key), until: performance.now() + 2600, screen: S.sess.screen, owner }; spec.sayNow = true; cheerLog.push({ at: Math.round(performance.now()), key: cheer.key, text: cheering.text, screen: S.sess.screen }); if (cheerLog.length > 40) cheerLog.shift(); }
    if (cheering && (oops || cheering.screen !== S.sess.screen || performance.now() > cheering.until)) cheering = null;
    /* (its happy face goes with it: the step it was for is no longer on show) */
    if (cheering && !live(cheering.owner)) { cheering = null; st.moodOverride = null; }
    if (cheering) { spec.say = cheering.text; spec.sayOwner = cheering.owner; spec.pip.mood = 'happy'; }
    /* Pick a look: hovering a look has Pip watch it and say its line, silently; the look itself (the window and Pip's
       world) changes only when it is picked (Jared, O6, 2026-10-30: "it shouldnt change the themes on hover, it should
       change on click. It is a little too busy with it changing on hover") */
    st.tryOn(null);
    /* while the person types, Pip keeps the line it said for typing: the screen's own line (looking, found) waits until the
       typing pauses, so the bubble does not flip at each key (m13, Connect: "Type it in. I'll go and knock." / "Looking f…"
       / "Type it in."). A fault or a cheer still speaks at once; a screen whose stage answers each letter (Name) is left be */
    const sdef = SCREENS.defs[S.sess.screen], typingNow = !!S.typedAt && performance.now() - S.typedAt < 1200;
    const singing = !!(sdef && sdef.typing && S.pipTyping && sdef.typing(S, S.pipTyping));
    /* (only a line nothing has taken away: one an operation said is held only while that operation still stands) */
    if (typingNow && !singing && !oops && !cheer && !cheering && lastLine && lastLine.screen === S.sess.screen && lastLine.lineId === 'typing' && spec.lineId !== 'typing'
      && (!lastLine.owner || lastLine.owner === (sp && sp.id))) {
      spec.say = lastLine.say; spec.lineId = 'typing'; spec.sayOwner = lastLine.owner; if (lastLine.mood) spec.pip.mood = lastLine.mood;
      if (!holdLineT) holdLineT = O55.motion.real.setTimeout(() => { holdLineT = null; if (S.open) renderScene(); }, 1250);
    }
    lastLine = { say: spec.say, lineId: spec.lineId, mood: spec.pip && spec.pip.mood, screen: S.sess.screen, owner: spec.sayOwner || null };
    /* a fault shown now wins over a feeling still held from a moment before (a cheer, a pick) */
    if (oops) st.moodOverride = null;
    st.direct(spec);
    if (cheer) st.cheer(spec.target, { mood: 'happy', hold: 1800 });
    /* the ? note on the stage, when the stage can hold it (a wide window); otherwise it opens in the form */
    const t = S.tip && holdsTip() ? O55.tips.of(S.tip.id) : null;
    /* (a switch of Plain English and Expert puts the other version in place at once: no retyping, no jump) */
    st.tip(t ? { id: S.tip.id, title: t.title, text: t.text } : null, !!S.talkSwitch);
  }
  /* the column's top, held from the moment the screen comes in (p76); a window resize centres it again */
  /* FO-206: the screen after this one, prepared while this one sits idle. The first Look screen's five tiles each carry
     their own look (data-theme), so Start used every look's fonts for the first time, and each face that arrived laid
     the whole app out again, 4,034 of its 4,800 objects in the frame after the press (19 ms on Alexis, 47 ms on the VM,
     invalidation "Fonts changed"). Here that screen's body is built once into a host that is laid out but never painted
     (visibility: hidden, contained, inert, its ids taken off), its fonts are asked for there, and the host goes once they
     have come: the whole-page layout they cost falls on this screen's quiet time instead of Start's frames. Once per
     page (a face once loaded stays); never while the screen asked for is already up, or once the window has closed. */
  /* FO-206 (G, the lead's ruling (a) in pieces): the same host then draws that screen once, a piece at a time, so a cold
     browser's GPU compiles the programs it needs while this screen sits idle. Start had them compiled at the Look
     screen's first raster: 27-30 programs, 362-535 ms on Alexis (ANGLE, 25-35 ms a rounded-rect program), one GPU task
     that stopped every frame right at the start of the entrance. The host is composited at opacity 0.001 (a pixel moves by
     less than half a level, so nothing on screen changes) and every element in it stays hidden until it is given
     data-pd: elements are shown in document order, one or two at a time (two while the frames that follow stay on time,
     one after a frame later than 34 ms: a program compiled), so a slice holds about one program. A single SVG shape can
     need two (a 58-75 ms stall on Alexis, a cold browser only); the lead's ruling C keeps these: three short stalls on
     Welcome's idle, not one of 240-620 ms at Start's entrance. It waits while the pointer moves or a key is down, never runs before this screen's own entrance has ended,
     is skipped on a low-resource computer, gives way at once when the person moves on (the rest is paid as before), and
     once done leaves nothing: the host, its listeners and its frames go. 'o55:predraw' on window says when it starts and
     how it ended; O55.ui.prewarm.state() is the kit check's view of it. */
  const prewarmed = new Set();
  /* (a check can hold the pre-draw at its boundary, ?o55pdhold=1: the host built and laid out for its fonts, not yet drawn in or
     composited (phase 'pending'), so the screen can be pictured as it is before the pre-draw; O55.ui.prewarm.release() lets it
     go, R49-T3. Held after it is composited, the picture already showed what a composited host changes: Welcome's rounded
     edges, K-AA) */
  let pdHold = (() => { try { return new URLSearchParams(location.search).get('o55pdhold') === '1'; } catch (_) { return false; } })();
  const NONPAINT = /^(defs|lineargradient|radialgradient|stop|clippath|mask|filter|pattern|symbol|title|desc|style|script|metadata|marker|fe[a-z]+)$/;
  const pd = { phase: 'none', listeners: 0, pieces: 0, filters: 0, slices: 0, worst: 0, builtAt: 0, startedAt: 0, firstSliceAt: 0, endedAt: 0, why: '', long: [] };
  function predraw(host, from) {
    const els = Array.from(host.querySelectorAll('*')).filter((n) => !NONPAINT.test(n.localName.toLowerCase()));
    /* (an SVG element with a filter draws that filter even with everything in it hidden: the Glass tile's Pip, its head's
       drop shadow, linked five GPU programs in the frame after the host was built, one raster of 113-129 ms on Alexis, the
       owner's PC's 117 ms, Welcome's Pip held for an eighth of a second. Start needs those programs (without them its
       first raster linked seven: 199 ms on Alexis), and a filter drawn over its content does not link them. 20-motion.css
       keeps every filter in the host off until it is given its turns here, just before its element is shown, a slice each
       with all of it still hidden: a drop shadow first as its blur alone (three of its five programs, which only come
       together: a one-way blur or an offset does not split them), then whole (the other two); any other filter whole. Its
       element and what is in it are then shown through it, as before) */
    const fx = [], seq = [];
    host.querySelectorAll('[filter]').forEach((el) => {
      const m = /url\(\s*["']?#([^"')\s]+)/.exec(el.getAttribute('filter') || '');
      const fl = m ? host.querySelector('#' + CSS.escape(m[1])) : null, ds = fl && fl.querySelector('feDropShadow');
      let st = null;
      const turns = [];
      if (ds) turns.push([el, () => {
        st = fl.cloneNode(false); st.id = fl.id + '-pdb';
        const b = st.appendChild(document.createElementNS('http://www.w3.org/2000/svg', 'feGaussianBlur'));
        b.setAttribute('stdDeviation', ds.getAttribute('stdDeviation') || '0');
        fl.after(st); el.style.filter = 'url(#' + st.id + ')'; el.setAttribute('data-pdf', '');
      }, 'as a blur']);
      turns.push([el, () => { el.style.removeProperty('filter'); el.setAttribute('data-pdf', ''); if (st) st.remove(); }, 'whole']);
      fx.push([el, turns]);
    });
    const turnsOf = new Map(fx);
    els.forEach((e) => { if (turnsOf.has(e)) { seq.push(...turnsOf.get(e)); turnsOf.delete(e); } seq.push(e); });
    turnsOf.forEach((turns) => seq.unshift(...turns));
    const down = new Set(); let moved = 0, stop = false, cap = 0;
    const onMove = () => { moved = performance.now(); };
    const onDown = (e) => { down.add(e.code || e.key); }, onUp = (e) => { down.delete(e.code || e.key); }, onBlur = () => down.clear();
    document.addEventListener('pointermove', onMove, true); document.addEventListener('keydown', onDown, true); document.addEventListener('keyup', onUp, true); window.addEventListener('blur', onBlur);
    Object.assign(pd, { phase: 'running', listeners: 4, pieces: els.length, filters: seq.length - els.length, slices: 0, worst: 0, startedAt: performance.now(), firstSliceAt: 0, endedAt: 0, why: '', long: [] });
    const desc = (e) => e.localName + (e.getAttribute('class') ? '.' + String(e.getAttribute('class')).trim().split(/\s+/)[0] : '') + (e.closest('[data-tile]') ? '@' + e.closest('[data-tile]').getAttribute('data-tile') : '');
    let batch = [], what = '';
    const tell = (type) => { try { window.dispatchEvent(new CustomEvent('o55:predraw', { detail: Object.assign({ type }, pd) })); } catch (_) { /* none */ } };
    const end = (why) => {
      if (stop) return;
      stop = true; O55.motion.real.clearTimeout(cap);
      document.removeEventListener('pointermove', onMove, true); document.removeEventListener('keydown', onDown, true); document.removeEventListener('keyup', onUp, true); window.removeEventListener('blur', onBlur);
      if (host.isConnected) host.remove();
      Object.assign(pd, { phase: 'done', listeners: 0, endedAt: performance.now(), why });
      tell('end');
    };
    const live = () => S.open && S.sess.screen === from && host.isConnected && !O55.motion.lowResource;
    const settled = () => { const l = S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out)'); return !S.root.classList.contains('o55-opening') && !!l && !l.classList.contains('o55-entering') && !l.classList.contains('o55-hold'); };
    let i = 0, n = 1, last = 0, watch = 0, gap = 0;
    const frame = (now) => {
      if (stop) return;
      if (!live()) { end('left'); return; }
      const dt = last ? now - last : 0; last = now;
      if (watch) {
        /* (a batch is judged on the three frames after it: its raster comes in the frame after its paint) */
        gap = Math.max(gap, dt);
        if (--watch === 0) { pd.worst = Math.max(pd.worst, gap); if (gap > 34 && pd.long.length < 40) pd.long.push([Math.round(gap), batch.map(desc).join(' ') + what]); n = gap > 34 ? 1 : Math.min(2, n * 2); }
      } else if (i >= seq.length) { end('done'); return; }
      else if (settled() && performance.now() - moved > 300 && !down.size) {
        if (Array.isArray(seq[i])) { const [el, go, how] = seq[i++]; batch = [el]; what = ' (its filter, ' + how + ', hidden)'; go(); }
        else { batch = []; what = ''; while (i < seq.length && batch.length < n && !Array.isArray(seq[i])) { seq[i].setAttribute('data-pd', ''); batch.push(seq[i++]); } }
        if (!pd.slices) pd.firstSliceAt = performance.now();
        pd.slices++; watch = 3; gap = 0;
      }
      O55.motion.real.raf(frame);
    };
    host.classList.add('o55-predraw');
    tell('start');
    O55.motion.real.raf(frame);
    /* (never longer than this: a page that never settles gives the rest to the screen itself) */
    cap = O55.motion.real.setTimeout(() => end('cap'), 20000);
  }
  function prewarm(id, delay) {
    if (prewarmed.has(id) || !SCREENS.defs[id] || typeof SCREENS.defs[id].body !== 'function') return;
    const run = () => {
      if (prewarmed.has(id) || !S.open || S.sess.screen === id) return;
      /* (a low-resource computer is spared both: the layout of the fonts and the drawing) */
      if (O55.motion.lowResource) { prewarmed.add(id); return; }
      const def = SCREENS.defs[id], pane = S.root && S.root.querySelector('.o55-pane');
      if (!pane) return;
      prewarmed.add(id);
      const from = S.sess.screen;
      const host = document.createElement('div');
      /* (pmed-prepared: Liquid Glass's lens switcher leaves strips under it alone, as it does the editor's prepared sheet; the
         copied Light / Dark control was adopted once the pre-draw showed it, and its lens drawn in the real window at full
         strength, a chip at the top of Welcome's pane in Glass for the whole pre-draw, R49-2) */
      pd.builtAt = performance.now();
      host.className = 'o55-prewarm pmed-prepared'; host.setAttribute('aria-hidden', 'true'); host.setAttribute('inert', ''); host.setAttribute('data-screen', id);
      try { host.innerHTML = def.body(S); } catch (_) { return; }
      host.querySelectorAll('[id]').forEach((n) => n.removeAttribute('id'));
      pane.appendChild(host);
      try { if (def.mounted) def.mounted(S, host, false); } catch (_) { /* a part it could not draw: its fonts are still asked */ }
      /* (document.fonts is read a frame later, after the frame's own layout has asked for the faces: its status getter
         flushes style and layout, FO-188) */
      /* (the test hold waits here, phase 'pending': the host built and laid out for its fonts, not yet drawn in or composited) */
      const next = () => {
        if (!host.isConnected) return;
        if (!(S.open && S.sess.screen === from && !O55.motion.lowResource)) { host.remove(); if (pd.phase === 'pending') Object.assign(pd, { phase: 'done', why: 'left' }); return; }
        if (pdHold) { pd.phase = 'pending'; O55.motion.real.setTimeout(next, 50); return; }
        predraw(host, from);
      };
      O55.motion.real.raf(() => O55.motion.real.raf(() => {
        const F = document.fonts;
        if (!F || F.status !== 'loading') { next(); return; }
        Promise.race([F.ready, new Promise((res) => O55.motion.real.setTimeout(res, 3000))]).then(() => O55.motion.real.raf(next));
      }));
    };
    const idle = () => (window.requestIdleCallback ? window.requestIdleCallback(run, { timeout: 1500 }) : O55.motion.real.setTimeout(run, 0));
    O55.motion.real.setTimeout(idle, delay == null ? 1500 : delay);
  }
  prewarm.state = () => Object.assign({ held: pdHold }, pd);
  prewarm.release = () => { pdHold = false; };
  function holdColumn(layer) {
    if (!layer) return;
    layer.removeAttribute('data-col-held');
    const c = layer.querySelector('.o55-scroll > .o55-content'), sc = c && c.parentElement;
    if (!c || !sc) return;
    const top = Math.max(0, Math.round(c.offsetTop - sc.offsetTop)); /* (layout offsets: the window's opening scale does not count) */
    /* (on the layer, outside what a same-screen refresh redraws: the column is morphed from paneHtml, which carries no
       style, and the top written on it was lost, R46-1. A registered property that does not inherit, 10-window.css: only the
       layer's scroller and its column take it, so writing it restyles those three, not the screen's every element, 459 on
       the Look screen, as an inherited one did, FO-206) */
    layer.style.setProperty('--o55-col-top', top + 'px'); layer.setAttribute('data-col-held', '');
    /* the held top is also an attribute: a new one moves the column, and the tab strips in it, inside a scroller whose size
       did not change, so Liquid Glass (glass.js, its page observer) syncs their chips after this frame's layout, in the
       frame they move; a resize that centres a column held off-centre (a device card's note came in since, or a look
       changed its metrics) left the SSH tabs' chip 3-54 px off them for 1-2 frames (SW-25) */
    layer.setAttribute('data-col-top', String(top));
  }
  window.addEventListener('resize', () => { const l = S.root && S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out)'); if (l) holdColumn(l); });
  /* the person chose another way, skipped or left the step: a success that follows is not this fault's (RV-11) */
  O55.ui.movedOn = function movedOn() { lastOops = null; cheering = null; };
  O55.ui.cheerLog = () => cheerLog.slice();
  /* another option of the same choice pressed after one was refused (a usable key after the too-old one): the refusal is
     over and nothing was put right, so Pip leaves it, with no cheer, and says the new pick's own line (FO-16; the old card
     stays refused in the list, which kept "That key is too old. Choose another." on) */
  const choseOther = (action, arg) => !!(lastOops && lastOops.refused && lastOops.refused.do === action && (lastOops.refused.arg || '') !== (arg == null ? '' : String(arg)));
  /* the presses that leave a failed thing for another way, a skip or a cancel: whatever succeeds after one is not the
     failed thing put right, so a waiting cheer goes (RV-11; the lead, 2026-11-01: every flow where the person moves on,
     such as RV-13's Use Tailscale instead, whose Tailscale step otherwise cheered the failed web address). A retry is
     never one of them. */
  const MOVED_ON = new Set(['another', 'elsewhere', 'useTailscale', 'useCode', 'useSsh', 'useSmb', 'useAlt', 'tokenOn', 'tokenOff',
    'manualOn', 'manualOff', 'otherAccount', 'cancelAdd', 'cancelSignin', 'skip', 'skipOnline', 'later']);
  /* (not while Adjust NieR's editor covers the stage: a ? then opens its note in the form, the look menu's own, as the
     narrow layout does; on the stage it lay under the editor, unseen, FO-81 recheck) */
  function holdsTip() { return !!(S.root && S.root.getAttribute('data-o55-layout') === 'wide' && O55.pipStage && O55.pipStage.h.kit() && !(O55.nierLook && O55.nierLook.panelOpen && O55.nierLook.panelOpen())); }
  O55.pipStage.holdsTip = holdsTip;

  /* Hover intent: a choice previews only once the pointer has rested on it for DWELL ms, so moving across the list to
     find your way, or pausing on the way past, changes nothing (Jared asked twice for more delay). A preview stays at
     least HOLD ms, and leaving a choice keeps it GRACE ms, so the gaps between rows never flicker. The keyboard is
     deliberate: focus previews at once. The previewed choice is highlighted (o55-previewing). */
  const STILL = 6, POLL = 60, DWELL = 420, HOLD = 900, GRACE = 600;
  const hv = { want: null, x: 0, y: 0, px: 0, py: 0, poll: null, leaveT: null, shownAt: 0, rest: 0, byFocus: false };
  /* a control's id, as its ? and its line know it: <data-o55-do>:<data-arg>, <data-o55-do>, or field:<bind> */
  function hoverOf(t) {
    const c = t && t.closest && t.closest('[data-o55-do], [data-o55-bind]');
    if (!c || c.closest('.o55-foot, .o55-rail') || c.classList.contains('o55-tipq') || c.classList.contains('o55-explainer-x')) return null;
    if (c.hasAttribute('data-o55-bind')) return null; /* a field is typed into, not previewed */
    const d = c.getAttribute('data-o55-do'), a = c.getAttribute('data-arg');
    return a != null && a !== '' ? d + ':' + a : d;
  }
  function stopHover() { if (hv.poll) { hv.poll.cancel(); hv.poll = null; } if (hv.leaveT) { hv.leaveT.cancel(); hv.leaveT = null; } }
  function setHover(h) {
    stopHover();
    if (h === S.pipHover) return;
    S.pipHover = h; hv.shownAt = performance.now();
    const layer = S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out)');
    if (layer) {
      layer.querySelectorAll('.o55-previewing').forEach((n) => n.classList.remove('o55-previewing'));
      const el = h && Array.from(layer.querySelectorAll('[data-o55-do]')).find((n) => hoverOf(n) === h);
      if (el) el.classList.add('o55-previewing');
    }
    const st = stageOf(); if (st && h) st.busy();
    renderScene();
  }
  function wantHover(h) {
    if (h === hv.want) return;
    hv.want = h;
    stopHover();
    /* (leaving keeps the preview GRACE ms, and never shows it for less than HOLD ms in all: Astra m01) */
    if (!h) { hv.leaveT = O55.motion.after(Math.max(GRACE, S.pipHover ? HOLD - (performance.now() - hv.shownAt) : 0), () => setHover(null)); return; }
    if (h === S.pipHover) return;
    hv.px = hv.x; hv.py = hv.y; hv.rest = 0;
    const tick = () => {
      const moved = Math.hypot(hv.x - hv.px, hv.y - hv.py);
      hv.px = hv.x; hv.py = hv.y;
      hv.rest = moved < STILL ? hv.rest + POLL : 0;
      if (hv.rest >= DWELL && performance.now() - hv.shownAt > HOLD) { hv.poll = null; setHover(hv.want); return; }
      hv.poll = O55.motion.after(POLL, tick);
    };
    hv.poll = O55.motion.after(POLL, tick);
  }
  /* a choice made: Pip says that choice's line at once, happy through it, and the chosen prop pops */
  function picked(id) {
    stopHover(); hv.want = null;
    const layer = S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out)');
    if (layer) layer.querySelectorAll('.o55-previewing').forEach((n) => n.classList.remove('o55-previewing'));
    S.pipHover = null;
    const st = stageOf(); if (!st) return;
    const spec = O55.pipScenes.spec(S, { hover: id, picked: true }); spec.screen = S.sess.screen; spec.sayNow = true; spec.pip.mood = 'happy';
    st.busy(); st.direct(spec); st.cheer(spec.target, { mood: 'happy', hold: 2600 });
  }


  /* Quiet in-screen update: morph the current layer; never replays the entrance. Removing a focused field mid-morph
     makes the browser report its last edit (change, blur) right then; a refresh asked for by that handler is not
     started inside the morph that is still removing nodes (a nested one removes them first: FO-63), it runs whole as
     soon as that morph ends, in the same turn. */
  let morphing = false, missed = false;
  function refresh() {
    if (morphing) { missed = true; return; }
    flushOpen();
    if (!S.open) return;
    if (!onBranch(S.sess.screen)) return transition(null);
    const def = SCREENS.defs[S.sess.screen]; if (!def) return;
    const layer = S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out)');
    if (!layer) return transition(null);
    const hadSheet = !!layer.querySelector('.o55-sheet[data-open="true"]');
    /* a refusal's reason still showing outlives a redraw (a screen's own 1 s refresh took it away mid-read: RV-19); it
       goes back where it was and its fade carries on from where it was */
    const rs = layer.querySelector('.o55-reason.o55-reason-show'), rsAt = rs ? +rs.dataset.at || 0 : 0, keepReason = rs && performance.now() - rsAt < 2600 ? rs : null;
    morphing = true;
    try { U.morph(layer, paneHtml(def)); } finally { morphing = false; }
    fitFoot(layer);
    if (keepReason && !keepReason.isConnected) { keepReason.style.animationDelay = -(performance.now() - rsAt) + 'ms'; layer.appendChild(keepReason); }
    O55.tips.write(layer); armLoaders(layer);
    /* a sheet that just opened is brought into view (it is drawn at the end of the content, often below the fold) */
    const sheet = !hadSheet && layer.querySelector('.o55-sheet[data-open="true"]');
    if (sheet) sheet.scrollIntoView({ block: 'nearest', behavior: O55.motion.reduced() || skin('stepped') ? 'auto' : 'smooth' });
    renderScene(); renderSound();
    if (onBranch(S.sess.screen)) def.mounted && def.mounted(S, layer, false); /* (off the branch: no checks or ops start) */
    skin('refresh', layer);
    if (missed) { missed = false; refresh(); }
  }

  function transition(dir) {
    settleBranch();
    const def = SCREENS.defs[S.sess.screen]; if (!def) return;
    O55.motion.quiet(1400);
    const pane = S.root.querySelector('.o55-pane');
    let old = pane.querySelector('.o55-layer:not(.o55-out)');
    /* a screen replaced while it was still held was never seen: it goes at once (its own release still lets the
       screen before it leave) */
    if (old && old.classList.contains('o55-hold')) { old.remove(); old = null; }
    /* the new screen is built held and released a frame later (O55.motion.release), so its entrance starts on a light
       frame instead of inside the long one that styles and lays out the new DOM; Reduced Motion has no entrance */
    const hold = !O55.motion.reduced();
    const leave = () => {
      if (!old) return;
      old.classList.add('o55-out-' + (dir || 'fwd'));
      const kill = () => old.remove();
      O55.motion.after(900, kill);
      old.addEventListener('animationend', (e) => { if (e.target === old) kill(); });
    };
    /* what the skin follows on the old screen (target brackets, the menu cursor) lets go now, before it leaves */
    if (old) skin('leaving', old, dir);
    if (old) {
      old.classList.add('o55-out');
      old.setAttribute('inert', ''); old.setAttribute('aria-hidden', 'true');
      old.querySelectorAll('[id]').forEach((n) => n.removeAttribute('id'));
    }
    const layer = document.createElement('div');
    layer.className = `o55-layer o55-entering o55-in-${dir || 'fwd'}${hold ? ' o55-hold' : ''}`;
    layer.setAttribute('data-screen', def.id);
    layer.innerHTML = paneHtml(def);
    /* (a card's ? sits beside it in its option and comes in with it, on its index: p75, the ? circles floated on empty
       space for 7-10 frames before their cards) */
    /* (given before the screen is in the page, FO-206: given after, these inherited properties restyled each card's whole
       subtree, and the next read of the page in the click's task paid it) */
    layer.querySelectorAll('.o55-card, .o55-row, .o55-tile').forEach((n, i) => {
      n.style.setProperty('--ci', i);
      const q = n.parentElement && n.parentElement.classList.contains('o55-opt') ? n.parentElement.querySelector(':scope > .o55-tipq') : null;
      if (q) q.style.setProperty('--ci', i);
    });
    pane.appendChild(layer);
    if (footRoom) footRoom.observe(layer); /* (its first report, before the first paint, fits the footer: fitFoot) */
    O55.tips.write(layer); armLoaders(layer);
    holdColumn(layer);
    /* the entrance classes leave once every entrance animation has finished (never cut short, even in slow motion) */
    O55.motion.settled(layer, { fallback: 2600 }).then(() => layer.classList.remove('o55-entering', 'o55-in-fwd', 'o55-in-back', 'o55-in-open'));
    renderScene(false, hold); renderRail(); renderSound();
    /* Welcome: Pip sleeps on slack strings until a real arrival (a key, or the pointer travelling) wakes it */
    if (def.id === 'welcome') { const st0 = stageOf(); if (st0) st0.wake(); }
    /* the end of an act: the skin may keep the old scene a moment longer (its troupe bows) before the new one shows */
    const stageWait = old && hold ? Math.max(0, +skin('stageDelay', dir) || 0) : 0;
    const stageTok = S.stageTok = (S.stageTok || 0) + 1;
    const releaseStage = () => { if (S.stageTok === stageTok) O55.art.release(S.root.querySelector('.o55-stage')); };
    const h = layer.querySelector('#o55-h');
    /* the scene heading takes programmatic focus when the screen settles, unless the person is already inside it */
    const focusHeading = () => O55.motion.after(60, () => { const a = document.activeElement; if (h && S.open && !(window.PipSoundMenu && window.PipSoundMenu.isOpen) && !(a && a !== layer && layer.contains(a))) h.focus({ preventScroll: true }); });
    U.announce(O55.stages.progress(S, def).announce + '. ' + (val(def.title) || ''), S.root.querySelector('.o55-win'));
    if (onBranch(S.sess.screen)) def.mounted && def.mounted(S, layer, true);
    if (!hold) { leave(); focusHeading(); skin('screen', layer, dir); O55.motion.real.setTimeout(armStageTokens, 1600); return; }
    O55.motion.release(() => {
      S.root.classList.remove('o55-hold');
      /* The opening may be the skin's to play first (NieR's cold open: the window opens empty, a boot log runs where the
         title will be and its line becomes the title's rule). The screen waits for the skin's promise, or for a key or
         a press, which shows it at once (a key also lands on its primary); the stage shows when the promise says
         (gate.stage, a promise: the cold open's set decodes in as the header assembles), or at once. */
      const gate = dir === 'open' && layer.isConnected ? skin('openGate', layer) : null;
      if (gate && gate.stage && typeof gate.stage.then === 'function') gate.stage.then(releaseStage, releaseStage);
      else if (stageWait) O55.motion.after(stageWait, releaseStage); else releaseStage();
      let shown = false;
      const show = (byKey) => {
        if (shown) return; shown = true;
        if (off) off();
        if (gate) releaseStage(); /* a gate shown early (a key, a press, the cap) shows the stage with it */
        /* a screen replaced while it was still held was never shown, but the screen before it still leaves now: the
           newer screen took this one's place, not its predecessor's, so nothing else would ever remove it (FO-85: a
           second change inside this one's two-frame hold left the old screen painted under the new one for good) */
        if (!layer.isConnected || layer.classList.contains('o55-out')) { leave(); return; }
        layer.classList.remove('o55-hold');
        /* the screen arrives showing an error (a refused password on the way back): Pip says so as it shows, the oops
           read off the screen that was held until now (Astra M08) */
        if (O55.pipOops && O55.pipOops.read(layer)) renderScene();
        /* The pack read is one style pass. Doing it in the same frames as this release made that
           paint the long one (about a third of a second, and the cold open's tap played at the
           start of it, over the frozen line). This screen already has its colours from the art's
           own cache. The pack is read once the release has been up for a moment, so a later look
           change still pays one read and this frame does not. */
        O55.motion.real.setTimeout(armStageTokens, 1600);
        leave();
        if (byKey) { const pri = layer.querySelector('.o55-primary'); O55.motion.after(0, () => { if (S.open && pri && pri.isConnected) pri.focus({ preventScroll: true }); }); }
        else focusHeading();
        skin('screen', layer, dir);
      };
      let off = null;
      if (gate && typeof gate.then === 'function') {
        const onKey = (e) => { if (!/^(Shift|Control|Alt|Meta|CapsLock|Fn)$/.test(e.key)) { skin('openSnap', e); show(true); } };
        const onPress = (e) => { skin('openSnap', e); show(false); };
        document.addEventListener('keydown', onKey, true); document.addEventListener('pointerdown', onPress, true);
        const cap = O55.motion.after(4200, () => show(false)); /* never longer than the opening itself */
        off = () => { document.removeEventListener('keydown', onKey, true); document.removeEventListener('pointerdown', onPress, true); cap.cancel(); };
        gate.then(() => show(false), () => show(false));
      } else show(false);
    });
  }

  /* the look menu beside the sound button (O55.lookMenu): open until a click lands outside it or Escape */
  function sizeLookMenu() {
    const slot = S.root && S.root.querySelector('.o55-lookslot');
    if (!slot) return;
    const win = S.root.querySelector('.o55-win');
    // Layout coordinates keep the bound correct during skin transforms and zoom.
    let slotTop = 0;
    for (let el = slot; el && el !== win; el = el.offsetParent) slotTop += el.offsetTop;
    const head = S.root.querySelector('.o55-head');
    const top = Math.max(slotTop + slot.offsetHeight, head.offsetTop + head.offsetHeight) + 8;
    slot.style.setProperty('--o55-look-top', (top - slotTop) + 'px');
    slot.style.setProperty('--o55-look-room', Math.max(0, win.clientHeight - top - 8) + 'px');
  }
  function renderLook() {
    const slot = S.root && S.root.querySelector('.o55-lookslot'); if (!slot || !O55.lookMenu) return;
    const html = O55.lookMenu.button('o55-iconbtn', 'data-o55-do', S.lookOpen) + (S.lookOpen ? O55.lookMenu.panel('data-o55-do') : '');
    if (slot.innerHTML === html) return;
    /* redrawing keeps focus where it was (the option just chosen), so keys still reach the window */
    const a = document.activeElement, had = a && slot.contains(a) ? (a.getAttribute('data-arg') || 'btn') : null;
    slot.innerHTML = html;
    sizeLookMenu();
    /* Menu notes live in the header, outside the pane's writer scope. */
    if (O55.tips) O55.tips.write(slot);
    if (had) { const el = had === 'btn' ? slot.querySelector('.o55-lookbtn') : slot.querySelector(`[data-arg="${had}"]`); if (el) el.focus({ preventScroll: true }); }
  }
  /* Plain English or Expert changed (here, in the tour or in Settings): the window's tips and help sections are drawn
     again in the other version, an open note in place */
  window.addEventListener('o55:talk', () => {
    if (!S.open || !S.root) return;
    S.talkSwitch = true;
    try { refresh(); } finally { S.talkSwitch = false; }
  });
  function renderSound() {
    const close = S.root.querySelector('.o55-close');
    if (close) close.title = closeTitle();
    renderLook();
    const slot = S.root.querySelector('.o55-soundslot');
    /* (the header's buttons have no room for a ?: their tips are their hover tags, Muse m3) */
    const isMenu = !!window.PipSoundMenu;
    const tip = O55.tips && O55.tips.of('sound'), html = O55.sound.buttonHtml('o55-iconbtn', tip ? tip.text : '', { menu: isMenu });
    const existing = slot.querySelector('.o55-sound');
    if (existing && isMenu && window.PipSoundMenu.isOpen && window.PipSoundMenu.anchor === existing) {
      slot._rawHtml = html;
    } else if (slot._rawHtml !== html) {
      slot._rawHtml = html;
      slot.innerHTML = html;
    }
    const sb = slot.querySelector('.o55-sound');
    if (sb && isMenu) {
      sb.setAttribute('data-o55-sound-menu', 'true');
      sb.removeAttribute('aria-haspopup');
      sb.setAttribute('aria-controls', 'psmMenu');
      sb.setAttribute('aria-expanded', String(!!(window.PipSoundMenu.isOpen && window.PipSoundMenu.anchor === sb)));
    }
    /* how the app talks to me (Plain English or Expert), beside the look menu and the sound (21-talk.js) */
    const ts = S.root.querySelector('.o55-talkslot');
    if (ts && O55.talk) { const th = O55.talk.buttonHtml('o55-iconbtn'); if (ts.innerHTML !== th) ts.innerHTML = th; }
  }

  /* ---------------------------------------------------------------- navigation */
  function go(id, opts) {
    flushOpen();
    opts = opts || {};
    if (!SCREENS.defs[id]) { console.warn('O55: unknown screen', id); return; }
    const from = SCREENS.defs[S.sess.screen];
    /* a step Review's Edit opened is left by going on from it (or away by the rail), not by entering a step inside it */
    const rt = S.sess.ui && S.sess.ui.returnTo;
    if (rt && rt.from === S.sess.screen && id !== rt.from && id !== rt.screen && !(O55.branch && O55.branch.hub && O55.branch.hub(id, S) === rt.from)) rt.left = true;
    const path = opts.path || (rt && rt.screen === id && !opts.fromHistory && Array.isArray(rt.path) ? rt.path : null), editFrom = opts.editFrom || (rt && rt.from);
    if (from && from.leave) from.leave(S);
    /* (a walk on from a step a jump opened carries what it picks there: nothing is reconciled until it reaches a step its
       answers lead to, Demo Studio's Open at one screen and its click-walk, FO-17) */
    const walking = !!S.openedAt && S.openedAt === S.sess.screen;
    if (S.openedAt && S.openedAt !== id) delete S.openedAt;
    if (O55.branch && !walking) O55.branch.reconcile(S);
    prune();
    if (!opts.replace && S.sess.screen !== id && !opts.noHistory) S.sess.history.push(S.sess.screen);
    if (!opts.fromHistory && O55.branch && !O55.branch.applies(id, S)) S.openedAt = id;
    S.resumedShownOn = null;
    if (S.tip) { S.tip = null; skin('tip', null); }
    stopHover(); hv.want = null; S.pipHover = null; S.pipTyping = null;
    S.sess.screen = id;
    if (path) { S.sess.history = (opts.exact ? path.slice() : rejoin(S.sess.history, path, editFrom, opts.editThen || id)).filter((x) => x !== id && SCREENS.defs[x]); prune(); }
    S.save();
    const def = SCREENS.defs[id];
    if (def.enter && onBranch(id)) def.enter(S, opts);
    txnOpen(id); S.save(); /* (the answers as this screen was reached, its own entry included) */
    /* the music follows the journey: the chapter's chord, and how far along the person is (the first forward sound
       after a chapter change becomes that chapter's own sting, O55.sound's chapterSting) */
    /* (a skin that plays this chapter's sting itself, on a beat of its own, claims it: NieR's act card lands on it and
       its curtain call resolves on it, so the move itself stays a plain one) */
    const claim = skin('claimSting', from, def, opts.dir || 'fwd') === true;
    O55.sound.setContext(Object.assign({ chapter: (def.chapterFor ? def.chapterFor(S) : def.chapter) || 'welcome', step: S.sess.history.length }, claim ? { sting: false } : {}));
    if (!opts.silent) O55.sound.play(opts.dir === 'back' ? 'back' : 'next');
    transition(opts.dir || 'fwd');
  }
  function back(o) {
    flushOpen();
    const def = SCREENS.defs[S.sess.screen];
    if (def && def.onBack && def.onBack(S) === false) return;
    if (o && o.discard) txnDiscard();
    /* on a step Review's Edit opened, before going on from it, Back returns to Review, which Back then leaves for the steps
       before it in the order they were walked (lead's Back ruling 1103011909, rule 2) */
    const rt = S.sess.ui && S.sess.ui.returnTo;
    if (rt && rt.screen && rt.screen !== S.sess.screen && rt.from === S.sess.screen && !rt.left && SCREENS.defs[rt.screen] && onBranch(rt.screen)) {
      const raw = S.sess.history || [], at = raw.lastIndexOf(rt.screen);
      const path = Array.isArray(rt.path) ? rt.path : at >= 0 ? raw.slice(0, at) : null;
      if (path) return go(rt.screen, { dir: 'back', noHistory: true, fromHistory: true, path, exact: true });
    }
    prune();
    let prev = S.sess.history.pop();
    /* (never back to the screen you are on: a resumed step that gave way to it, an entry a skipped step hid) */
    while (prev && (prev === S.sess.screen || (SCREENS.defs[prev] && SCREENS.defs[prev].skipOnBack && SCREENS.defs[prev].skipOnBack(S)))) prev = S.sess.history.pop();
    if (!prev) return;
    go(prev, { dir: 'back', noHistory: true, fromHistory: true });
  }
  /* ---------------------------------------------------------------- the active branch
     (canon FO-22: Back visits only steps that remain valid for the current choices, and going on never reinstates an
     abandoned branch, its source or its authorization). Whether a step applies is a pure function of the person's current
     answers, declared per step in 76-branch.js (O55.branch); nothing is recorded at navigation time, so a history from any
     build, a Review Edit or a jump is judged alike. The one exception is a step reached by a jump forward that its answers
     do not lead to (Demo Studio's Open at one screen and its click-walk on from there, a ?o55=screen= link, a scenario's
     direct go): that step applies while it is the screen on show, never once left, and never to Back or a resumed
     session. */
  function onBranch(id) {
    if (S.sess && S.openedAt === id && S.sess.screen === id) return true;
    return !O55.branch || O55.branch.applies(id, S);
  }
  /* a step that does not apply is never shown: what would show it (a history entry, a resumed session, a redraw after its
     answer went) shows the last step in the history that does apply, as FO-22's entry redirect does for an identity that
     does not resolve; so it never draws, and never writes even the defaults its drawing would fill */
  function settleBranch() {
    if (!S.sess || onBranch(S.sess.screen)) return;
    const h = S.sess.history || [];
    let to = null; while (h.length) { const id = h.pop(); if (onBranch(id) && SCREENS.defs[id]) { to = id; break; } }
    S.sess.screen = to || 'welcome';
  }

  /* An un-continued selection is not an answer (lead's ruling 1103040758). What a screen's picks and typed values changed
     is taken back when the person leaves it by Back or the rail before going on: the answers are kept as they were when
     the screen was reached, and any step on from it commits them. The steps whose own work is a check, a sign-in, a
     pairing, an install, a Server's setup or the plan's confirmation keep what that work verified: those are facts, not
     picks. The kept answers are part of the saved session, so Back after Close and Resume takes the picks back too. */
  /* (the key chosen, the user or token typed and the Server kind are picks like any other, the lead's ruling 1103074359:
     their steps keep answers too. What a verification completed is kept outside them: a signed-in account in
     forgeAccounts, a device's authorization and known host in the fixture world and the settled NAS facts, bound to the
     device, port, account and key) */
  const TXN_KEYS = ['drafts', 'active', 'nas', 'restore', 'online', 'backup', 'folder', 'folderInfo', 'like', 'ui', 'azureProjects', 'connect', 'signin', 'server'];
  /* Steps whose own work is a verification or an operation keep its result; what the person picks or types on them is
     still taken back (INPUTS, plus a screen's own discard for a value held outside the session). Each one, and why (the
     lead's audit of 1103-R4):
     - welcome: no answer. look: the look is the window's own, applied live and kept (a look switch is never undone).
     - nas-identity: its only actions are trusting the host, which goes on, or stopping. nas-install, r-preview: their
       actions are operations (install, retry, apply the restore); a step's Back never undoes an operation.
     - s-confirm: the Server's name, the self-match confirmation and the code typed are inputs; its claims are facts.
     - c-review: the pairing way picked is an input; the request it starts is an operation. c-pair: the code typed is an
       input (its own discard); the pairing is a fact. c-ready: the Project picked to open is an input.
     - nas-pmpair: the pairing way and the code typed are inputs; the pairing is a fact. r-unlock: the phrase typed is
       an input (the field keeps no value; its typed flag is restored); the unlock is a fact.
     - s-ready: a waiting guest's words ticked are an input (its own discard unticks them and gives up an approval still
       running); an approval that completed is a fact.
     - review, creating, protect, away-setup, ai, ai-all, ai-none, free, ready: Review's Create and the steps after it act
       only on committed answers, and once the plan is created Back is off (canBack) */
  const NO_TXN = new Set(['welcome', 'look', 'nas-identity', 'nas-install', 'nas-pmpair', 'r-unlock', 'r-preview',
    's-confirm', 's-ready', 'c-review', 'c-pair', 'c-ready', 'review', 'creating', 'protect', 'away-setup', 'ai', 'ai-all', 'ai-none', 'free', 'ready']);
  const INPUTS = { 's-confirm': [['server', 'name'], ['server', 'selfConfirmed'], ['server', 'codeEdited']], 'c-ready': [['connect', 'openProject']],
    'c-review': [['drafts', 'connect', 'connection_pairing']], 'nas-pmpair': [['nas', 'pairing']], 'r-unlock': [['restore', 'typed'], ['restore', 'bad']] };
  const getAt = (path) => path.reduce((o, k) => (o == null ? undefined : o[k]), S.sess);
  const copyOf = (v) => (v === undefined ? undefined : JSON.parse(JSON.stringify(v)));
  function txnOpen(id) {
    if (!S.sess) return;
    if (NO_TXN.has(id)) { S.sess.txn = INPUTS[id] ? { screen: id, inputs: INPUTS[id].map((p) => [p, copyOf(getAt(p))]) } : null; return; }
    const snap = {}; TXN_KEYS.forEach((k) => { snap[k] = copyOf(S.sess[k]); });
    S.sess.txn = { screen: id, snap };
  }
  function txnDiscard() {
    if (!S.sess) return false;
    const t = S.sess.txn, def = SCREENS.defs[S.sess.screen];
    let done = false;
    if (t && t.screen === S.sess.screen && t.inputs) {
      t.inputs.forEach(([path, v]) => { const o = path.slice(0, -1).reduce((x, k) => (x == null ? undefined : x[k]), S.sess), k = path[path.length - 1]; if (o && typeof o === 'object') { if (v === undefined) delete o[k]; else o[k] = copyOf(v); } });
      S.sess.txn = null; done = true;
    } else if (t && t.screen === S.sess.screen && t.snap) {
      /* (the look is the window's own: a look switch made while the screen was open stays, Sol R4 minor) */
      const look = S.sess.drafts && S.sess.drafts.main ? [S.sess.drafts.main.theme_family, S.sess.drafts.main.theme_mode] : null;
      TXN_KEYS.forEach((k) => { if (t.snap[k] === undefined) delete S.sess[k]; else S.sess[k] = copyOf(t.snap[k]); });
      if (look && S.sess.drafts) Object.values(S.sess.drafts).forEach((d) => { if (d && typeof d === 'object') { d.theme_family = look[0]; d.theme_mode = look[1]; } });
      S.sess.txn = null; done = true;
    }
    /* what the step started and did not finish (a pairing request, a sign-in wait, a claim), and a value it holds
       outside the session (a typed code), go with the pick: after the answers are restored, and on a step that keeps
       none as well (Sol R5: the code way rolled back left its request live; Muse: c-pair's hook was never reached) */
    if (def && def.discard) { try { def.discard(S); } catch (_) {} }
    return done;
  }

  /* the history keeps only the active branch, as a simple path: a step reached again cuts the path back to it, so a run of
     Back presses never shows a screen twice nor loops (final-onb FO22-Later: Review > Begin > Review after Later; Sol's Glass
     Ar Review > Safe > Review > Safe), and holds no entry for the screen on show. A step reached again after only the steps
     inside it (Safe after its online copy's steps) keeps them: its earlier entry goes instead (76-branch.js within) */
  function prune() {
    const out = [], inside = (tail, id) => tail.length > 0 && !!O55.branch && !!O55.branch.within && tail.every((x) => O55.branch.within(x, S) === id);
    (S.sess.history || []).forEach((id) => {
      if (!onBranch(id)) return;
      const at = out.indexOf(id);
      if (at < 0) out.push(id);
      else if (inside(out.slice(at + 1), id)) { out.splice(at, 1); out.push(id); }
      else out.length = at + 1;
    });
    /* the steps a hub owns (Safe's online copy, Name's files place on a NAS) are rebuilt from the current answers each time,
       not taken from what the last walk left: a forward walk with nothing changed goes from the hub straight on, and its
       steps must still be on the Back path (Sol R5's walker: the second Back run lost nas-find and nas-mounted). While
       the person is inside the chain, its own walk decides */
    Object.keys(HUB_CHAINS).forEach((owner) => {
      const chain = HUB_CHAINS[owner];
      /* (only from a step after the hub: on the hub itself, reached forward or by Back out of its chain, Back goes to the
         step before it, as walked; inside the chain, the chain's own walk decides) */
      if (chain.includes(S.sess.screen) || S.sess.screen === owner || !O55.branch || !O55.branch.within) return;
      const at0 = out.indexOf(owner); if (at0 < 0) return;
      const mine = chain.filter((x) => O55.branch.within(x, S) === owner && onBranch(x));
      for (let i = out.length - 1; i >= 0; i--) if (chain.includes(out[i]) && O55.branch.within(out[i], S) === owner) out.splice(i, 1);
      if (!mine.length) return;
      out.splice(out.indexOf(owner), 0, ...mine);
    });
    const here = out.indexOf(S.sess.screen);
    if (here >= 0) { if (inside(out.slice(here + 1), S.sess.screen)) out.splice(here, 1); else out.length = here; }
    S.sess.history = out;
  }
  const HUB_CHAINS = { safe: ['online-service', 'online-signin', 'online-details'], name: ['nas-find', 'nas-identity', 'nas-pmpair', 'nas-key', 'nas-signin', 'nas-install', 'nas-folder', 'nas-smb', 'nas-nfs', 'nas-mounted'] };
  /* Review reached again from a step its Edit opened (from), by going on toward a later step (then, where Review's Edit
     comes straight back): the walk since the Edit replaces the old path's part from that step up to then, keeping in their
     places the old part's steps it passed over (a completed Server's setup, Safe's online copy), and the old path goes on
     from then; prune() then drops what no longer applies. So Back from Review walks the current steps in forward order, and
     an Edit kept unchanged leaves the path exactly as it was */
  function rejoin(walked, path, from, then) {
    const f = walked.indexOf(from), pf = path.indexOf(from);
    if (f < 0 || pf < 0) { let k = -1; walked.forEach((x) => { const i = path.indexOf(x); if (i > k) k = i; }); return walked.concat(path.slice(k + 1).filter((x) => walked.indexOf(x) < 0)); }
    const pt = path.indexOf(then), seg = path.slice(pf, pt > pf ? pt : path.length), head = walked.slice(0, f), out = walked.slice(f);
    let prev = -1;
    seg.forEach((x) => { const i = out.indexOf(x); if (i >= 0) prev = i; else if (head.indexOf(x) < 0) { out.splice(prev + 1, 0, x); prev++; } });
    return head.concat(out, (pt > pf ? path.slice(pt) : []).filter((x) => head.indexOf(x) < 0 && out.indexOf(x) < 0));
  }

  /* the waits' loaders (L6) start once they are on the page (the loader owner, PM_PIP_LOADER) */
  const armLoaders = (layer) => { const P = window.PM_PIP_LOADER; if (P && typeof P.mount === 'function' && layer.querySelector('[data-pip-loader]')) try { P.mount(layer); } catch (_) {} };

  /* ---------------------------------------------------------------- ? tips */
  function tip(id, el) {
    const was = S.tip, open = !!(was && was.id === id && was.screen === S.sess.screen);
    const seg = !open && el && el.closest ? el.closest('[data-o55-seg]') : null;
    S.tip = open || !id ? null : { id, screen: S.sess.screen, seg: seg ? seg.getAttribute('data-o55-seg') : null };
    /* asking about a choice is looking at it: Pip previews it while it writes the answer */
    if (S.tip && !/^(field|group|copy|step|summary|provider):/.test(id)) { stopHover(); hv.want = id; S.pipHover = id; }
    refresh();
    skin('tip', S.tip, el);
    if (S.tip) {
      const t = O55.tips.of(id);
      /* Pip writes the answer with its small idea chime (its own kit; the window's reveal where Pip's sound is not) */
      if (!(O55.pipVoice && O55.pipVoice.play('tip'))) O55.sound.play('reveal');
      if (t) U.announce(t.title + '. ' + t.text, S.root.querySelector('.o55-win'));
      return;
    }
    O55.sound.play('unsheet');
    tipFocus(id);
  }
  /* focus back to the ? a closed note belonged to (the note's close button has gone with it) */
  function tipFocus(id) {
    const layer = S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out)');
    const qb = layer && Array.from(layer.querySelectorAll('.o55-tipq')).find((n) => n.getAttribute('data-arg') === id);
    if (qb) qb.focus({ preventScroll: true });
  }
  function closeTip(focus) { if (!S.tip) return false; const id = S.tip.id; S.tip = null; refresh(); skin('tip', null); if (focus) tipFocus(id); return true; }

  /* ---------------------------------------------------------------- events */
  function onClick(e) {
    const t = e.target.closest('[data-o55-do]'), acts = !!(t && S.root.contains(t));
    /* a click outside the look menu closes it; when nothing else answers the click, the menu's own close sound does */
    if (S.lookOpen && !e.target.closest('.o55-lookslot')) { S.lookOpen = false; renderLook(); if (!acts) O55.sound.play('unsheet'); }
    if (!acts) return;
    press(t, e);
  }
  /* a control pressed (a click, or O55.ui.act): e is the click, or null */
  function press(t, e) {
    const action = t.getAttribute('data-o55-do'), arg = t.getAttribute('data-arg');
    if (t.getAttribute('aria-disabled') === 'true') {
      if (e) e.preventDefault();
      const reason = t.getAttribute('data-disabled-reason');
      if (reason) U.announce(reason, S.root.querySelector('.o55-win'));
      O55.sound.play('warn'); /* a refusal with its reason is a soft warning, not a failure */
      if (!skin('refused', t)) O55.motion.play(t, [{ transform: 'translateX(0)' }, { transform: 'translateX(-4px)' }, { transform: 'translateX(4px)' }, { transform: 'translateX(0)' }], { duration: 260, easing: 'ease-out' });
      showReason(t, reason);
      const rf = t.getAttribute('data-reason-for'), rt = rf && t.closest('.o55-layer') && t.closest('.o55-layer').querySelector(rf);
      if (rt) rt.scrollIntoView({ block: 'center', behavior: O55.motion.reduced() || skin('stepped') ? 'auto' : 'smooth' });
      const said = reason && O55.pipOops && O55.pipOops.match(reason, S.sess.screen);
      if (said) renderScene(false, false, { refused: { key: said, face: O55.pipOops.face(said), refused: { do: t.getAttribute('data-o55-do'), arg: t.getAttribute('data-arg') || '', reason: reason || '' } } });
      return;
    }
    if (e) e.preventDefault();
    if (action === 'close') return close('close');
    if (action === 'back') return back({ discard: true });
    if (action === 'sound') {
      if (window.PipSoundMenu) { window.PipSoundMenu.toggle(t); return; }
      O55.sound.toggle('onboarding'); renderSound(); return;
    }
    if (action === 'talk') { if (O55.talk.toggle('onboarding')) O55.sound.play('select'); return; }
    /* the look menu is a small sheet: it opens and closes with the sheet sounds, as in the tour's bar */
    if (action === 'lookMenu') { S.lookOpen = !S.lookOpen; O55.sound.play(S.lookOpen ? 'sheet' : 'unsheet'); renderLook(); return; }
    if (action === 'lookFamily') { applyLook(arg, lookAsked().mode, t); return; }
    if (action === 'lookMode') { applyLook(lookAsked().family, arg, t); return; }
    if (action === 'lookNier' || action === 'lookNierAdjust') { if (O55.lookMenu && O55.lookMenu.nier) O55.lookMenu.nier(action, t); return; }
    if (action === 'go') return go(arg);
    const def = SCREENS.defs[S.sess.screen];
    const fn = def && def.do && def.do[action];
    if (!fn) { const g = O55.actions[action]; if (g) return g(S, arg, t, e); console.warn('O55: no action', action); return; }
    if (!onBranch(S.sess.screen)) { O55.sound.play('warn'); return; } /* (off the active branch: it applies nothing) */
    if (MOVED_ON.has(action) || choseOther(action, arg)) O55.ui.movedOn();
    /* the handler's own sound (a sheet opening, a finding, a screen change) is the click's one sound; otherwise the
       generic one answers by role. Controls whose handler always plays (a look tile) opt out with data-o55-sound. */
    const log = O55.sound.log, last = log[log.length - 1], checked = t.getAttribute('aria-checked'), open = t.getAttribute('aria-expanded');
    fn(S, arg, t, e);
    const role0 = t.getAttribute('role');
    if (S.open && (role0 === 'radio' || role0 === 'switch' || role0 === 'checkbox') && !t.closest('.o55-foot')) picked(hoverOf(t));
    if (t.classList.contains('o55-primary') || t.getAttribute('data-o55-sound') === 'self' || log[log.length - 1] !== last) return;
    const role = t.getAttribute('role');
    O55.sound.play(t.classList.contains('o55-card') || t.classList.contains('o55-tile') ? 'select'
      : role === 'switch' || role === 'checkbox' ? (checked === 'true' ? 'toggleOff' : 'toggleOn')
      : open != null ? (open === 'true' ? 'unsheet' : 'reveal') : 'tap');
  }
  function showReason(t, reason) {
    if (!reason) return;
    const layer = t.closest('.o55-layer'); if (!layer) return;
    let tip = layer.querySelector('.o55-reason');
    /* the layer's own, beside the scroller and the footer, never inside the footer (FO87-N1, 10-window.css .o55-reason) */
    if (!tip) { tip = document.createElement('div'); tip.className = 'o55-reason'; tip.setAttribute('role', 'note'); layer.appendChild(tip); }
    tip.textContent = reason; tip.style.animationDelay = ''; tip.dataset.at = String(performance.now()); tip.classList.remove('o55-reason-show'); void tip.offsetWidth; tip.classList.add('o55-reason-show');
  }
  /* typing ticks at most one per 120 ms, the chat's rate (ACD-475; O55.sound's RATE.type matches it) */
  const TYPE_MS = 120;
  let lastType = -1e9;
  function onInput(e) { const t = e.target.closest('[data-o55-bind]'); if (t) typed(t, e.type, e); }
  /* a bound field changed (typing, or O55.ui.fill): type is 'input' or 'change', e the event or null */
  function typed(t, type, e) {
    if (type === 'input') S.typedAt = performance.now(); /* (Pip keeps its typing line while this is recent: renderScene) */
    const def = SCREENS.defs[S.sess.screen];
    const key = t.getAttribute('data-o55-bind');
    /* typing ticks quietly in the family's material (never for a protected field); a screen whose stage answers each
       letter with a sound of its own says so (def.typing: the Name screen's sign sings the name) */
    if (type === 'input' && t.type !== 'password' && !t.hasAttribute('data-o55-protected') && !(def && def.typing && def.typing(S, key)) && performance.now() - lastType >= TYPE_MS) { lastType = performance.now(); O55.sound.play('type'); }
    const fn = def && def.bind && def.bind[key];
    const v = t.type === 'checkbox' ? t.checked : t.value;
    if (fn && onBranch(S.sess.screen)) fn(S, v, t, e);
  }
  function onKey(e) {
    e.stopPropagation(); /* shell trap: typed keys never reach the app's global shortcuts */
    if (e.type !== 'keydown') return;
    if (e.key === 'Escape') {
      if (S.lookOpen) { S.lookOpen = false; renderLook(); O55.sound.play('unsheet'); e.preventDefault(); const b = S.root.querySelector('.o55-lookbtn'); if (b) b.focus(); return; }
      /* an open ? note goes first, and focus returns to its ? */
      if (S.tip) { e.preventDefault(); O55.sound.play('unsheet'); closeTip(true); return; }
      const pop = S.root.querySelector('.o55-sheet[data-open="true"], .o55-popover[data-open="true"]');
      if (pop) { const c = pop.querySelector('[data-o55-do="sheet-close"]'); if (c) c.click(); e.preventDefault(); return; }
      e.preventDefault(); close('escape'); return;
    }
    if (e.key === 'Tab') return trapTab(e);
    if (e.key === 'Enter' && !e.shiftKey && !e.metaKey) {
      const tag = (e.target.tagName || '').toLowerCase();
      if (tag === 'textarea' || tag === 'button' || tag === 'a' || e.target.closest('[role="radio"],[role="option"]')) return;
      /* Adjust NieR look lies over the interior (O55.nierLook): Enter there never moves the screen hidden beneath it,
         and a primary inside an inert subtree is never pressed (a programmatic click would still reach it) */
      if (e.target.closest('.o55-nierpanel') || (O55.nierLook && O55.nierLook.panelOpen && O55.nierLook.panelOpen())) return;
      const pri = S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out) .o55-primary');
      if (pri && !pri.closest('[inert]')) { e.preventDefault(); pri.click(); }
      return;
    }
    if (['ArrowDown', 'ArrowUp', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
      const group = e.target.closest('.o55-choices, .o55-tiles'); if (!group) return;
      /* (only this list's own choices: a choice's sub-choices, under it, are a list of their own) */
      const items = Array.from(group.querySelectorAll('.o55-card:not([aria-disabled="true"]), .o55-tile')).filter((n) => n.closest('.o55-choices, .o55-tiles') === group);
      const i = items.indexOf(e.target.closest('.o55-card, .o55-tile')); if (i < 0) return;
      const n = items[(i + (e.key === 'ArrowDown' || e.key === 'ArrowRight' ? 1 : -1) + items.length) % items.length];
      if (n) { e.preventDefault(); n.focus(); O55.sound.play('move', { step: items.indexOf(n) }); }
    }
  }
  function trapTab(e) {
    const win = S.root.querySelector('.o55-win');
    const sm = window.PipSoundMenu;
    if (sm && sm.isOpen && sm.anchor && win.contains(sm.anchor) && document.activeElement === sm.anchor) {
      const mf = sm.focusables ? sm.focusables() : [];
      if (mf.length) {
        e.preventDefault();
        (e.shiftKey ? mf[mf.length - 1] : mf[0]).focus();
        return;
      }
    }
    const f = Array.from(win.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'))
      /* (nothing under [inert] either: the pre-draw's host, a laid-out copy of the next screen, made its last button the
         window's last stop while it was up, and Shift+Tab from the first control went nowhere, R49-1) */
      .filter((n) => !n.closest('.o55-out') && !n.closest('[inert]') && !n.hasAttribute('disabled') && n.getClientRects().length);
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
  /* "That didn't work": a failed submit that leaves the screen as it was still answers the click. The field shakes (a
     short flash under Reduced Motion, from the opacity the keyframes start at). */
  function shake(bind) {
    const el = S.root.querySelector(`.o55-pane > .o55-layer:not(.o55-out) [data-key="field-${bind}"]`);
    if (!el) return;
    const k = [{ transform: 'translateX(0)', opacity: 0.55 }, { transform: 'translateX(-6px)' }, { transform: 'translateX(5px)' }, { transform: 'translateX(-3px)' }, { transform: 'translateX(0)', opacity: 1 }];
    if (!skin('shake', el)) O55.motion.play(el, k, { duration: 300, easing: S.root.getAttribute('data-family') === 'retro' ? 'steps(4, end)' : 'ease-out', fill: 'none' });
    const i = el.querySelector('input, textarea'); if (i) { i.focus({ preventScroll: true }); i.select && i.select(); }
  }
  function nudge() { const w = S.root.querySelector('.o55-win'); O55.motion.play(w, [{ transform: 'scale(1)' }, { transform: 'scale(1.008)' }, { transform: 'scale(1)' }], { duration: 240 }); }

  /* ---------------------------------------------------------------- open / close */
  /* The app beneath is held while the window is open: every part of it is marked data-o55-held (the pause rules in
     10-window.css key on that, not on [inert]: a rule on any [inert] descendant made every inert toggle anywhere, the
     editor's sheet included, restyle that whole subtree, 86.8 ms on an editor open, B6 trace), and the parts not inert
     already are made inert, as before. */
  let returnFocus = null, inerted = [], held = [], boxless = [], boxed = [], boxWatch = [];
  /* An open while the window is already open (the demo's Open at one screen, Run Onboarding Again, an open before a
     close has finished) holds only what is new: it once read the app it had itself made inert as "inert already",
     recorded nothing, and the close then woke nothing, so the app stayed dead to clicks (QA2 hunter H5). */
  function setInert(on) {
    if (on) {
      /* which body children the window never holds is one list, 14-window-hold.js's FREE (its loop hold reads the same
         test), so a part of the page that must draw over the window is added there and nowhere else; the window itself is
         not free of the hold, it is the thing holding, so it is named here */
      const free = (window.PM_WINDOW_HOLD && window.PM_WINDOW_HOLD.free) || ((n) => n.tagName === 'SCRIPT');
      const add = Array.from(document.body.children).filter((n) => n !== S.root && !free(n) && !held.includes(n));
      add.forEach((n) => { n.setAttribute('data-o55-held', ''); if (!n.hasAttribute('inert')) { n.setAttribute('inert', ''); inerted.push(n); } });
      held = held.concat(add);
      /* A held part with no box of its own (display: contents: the 5.6 chat's #pm56-layers, NieR's #o55np-calm-host)
         is not hidden by the opacity and content-visibility the hide sets (10-window.css): its children draw for it.
         It is marked data-o55-contents (its own ::before and ::after are hidden by that) and each of its children
         data-o55-box, which the hide covers; children that come later (the calm cover) are marked as they come, and a
         child with no box either is taken the same way (FO-253 close round 2, neon-recheck-close F1: #pm56Fx stayed
         drawn and in Retro its pixel grid lay over the dim and the window). Marks, not a child selector: a rule ending
         in `> *` under the html state would restyle the whole page each time the hide is switched. */
      const box = (c) => {
        if (c.nodeType !== 1 || c.hasAttribute('data-o55-box')) return;
        c.setAttribute('data-o55-box', ''); boxed.push(c);
        if (getComputedStyle(c).display === 'contents') contents(c);
      };
      const contents = (n) => {
        if (n.hasAttribute('data-o55-contents')) return;
        n.setAttribute('data-o55-contents', ''); boxless.push(n);
        Array.from(n.children).forEach(box);
        const mo = new MutationObserver((recs) => recs.forEach((r) => r.addedNodes.forEach(box)));
        mo.observe(n, { childList: true }); boxWatch.push(mo);
      };
      add.forEach((n) => { if (getComputedStyle(n).display === 'contents') contents(n); });
    } else {
      inerted.forEach((n) => n.removeAttribute('inert'));
      held.forEach((n) => n.removeAttribute('data-o55-held'));
      boxWatch.forEach((mo) => mo.disconnect());
      boxless.forEach((n) => n.removeAttribute('data-o55-contents'));
      boxed.forEach((n) => n.removeAttribute('data-o55-box'));
      inerted = []; held = []; boxless = []; boxed = []; boxWatch = [];
    }
  }
  /* Run Onboarding Again (the Home menu, Settings, the demo pill) starts over for real: a new run, a clean fixture
     world, no operation of the old run left running or reporting, and the Guided Tour back at its first step. */
  function startOver() {
    S.epoch = (S.epoch || 0) + 1;
    O55.owners.resetOps(); O55.flow.clearInflight();
    S.env = O55.fixtures.make(O55.store.get('scenario', 'fresh'));
    O55.motion.setLowResource(!!S.env.lowResource, 'scenario');
    if (O55.tour && O55.tour.reset) O55.tour.reset({ silent: true, force: true });
  }
  /* Solid backdrop (FO-253, Jared 2026-11-28: "I decided on hide the live app behind the onboarding weeks ago. I said
     to hide it. Do that."; pm7-perf README decision 2). While the window is open the app beneath is not drawn at all,
     on every computer and in every look: the scrim lies over the page's own ground (10-window.css, data-o55-solid).
     Every redraw of Pip made Chrome re-sort the whole page's layers, three quarters of them the dimmed app's (about
     130-160 ms a second: Basic 680 -> 546, Glass 877 -> 721). This was the slow computers' path (no GPU, or a first
     opening drawn slower than about 48 fps); it is everyone's now, so nothing is measured. The app is not seen from the
     click's first frame on, under the click's full dim (covered by the page's own ground in that frame, hidden from
     the next: #o55-open-cover, round 3), and comes back unchanged as the window starts to close, under
     the full scrim, before the window leaves: it is only not drawn (opacity 0 and content-visibility: hidden on each held
     part, 10-window.css), so its layout, scroll and state stay. Giving it back restyles the held parts alone, so the
     close's first frame costs about what main's does (FO-253 close, 2026-11-30: as visibility, which is inherited, it
     restyled the whole app in that frame, and the exit waited 70-365 ms for it; kit check onboarding-close-cost).
     Checks only: O55.solid.set(false) shows the dimmed live app again (glass-frost-resize measures the frost over it);
     set(null) is the default, hidden. */
  const SOLID_DEFAULT = true;
  let SOLID = SOLID_DEFAULT;
  /* The hide is opacity, so a held part with an opacity transition of its own would fade instead of going and coming
     back at once: NieR's Pod (#o55np-pod, 180 ms in two steps) sits over the window (the NieR page effects are at
     2147482650) and was still drawn there after the mount, and came back late at the close. In the frames the switch is
     made in, the held parts take no transition (data-o55-unhide, 10-window.css), and the attribute goes two frames on. */
  let unhide = 0, solidOffTimer = 0;
  const setSolid = (on) => {
    const h = document.documentElement;
    if (h.hasAttribute('data-o55-solid') === !!on) return;
    if (solidOffTimer) { clearTimeout(solidOffTimer); solidOffTimer = 0; }
    h.setAttribute('data-o55-unhide', '');
    h.toggleAttribute('data-o55-solid', !!on);
    const n = ++unhide;
    O55.motion.real.raf(() => O55.motion.real.raf(() => {
      if (n !== unhide) return;
      h.removeAttribute('data-o55-unhide');
      if (!on && !h.hasAttribute('data-o55-solid')) {
        const emit = () => { solidOffTimer = 0; if (n === unhide && !h.hasAttribute('data-o55-solid')) try { window.dispatchEvent(new CustomEvent('o55:solid-off')); } catch (_) {} };
        /* During a normal close() (window mounted and exiting), let PM_START_ON_SHOWN clear frames 0-2 before flushing
           deferred app work so the close animation starts on time (onboarding-close-cost), while still catching up mid-fade. */
        if (!S.open && S.root && !S.root.hidden) solidOffTimer = setTimeout(emit, 100);
        else emit();
      }
    }));
  };
  O55.solid = { get: () => SOLID, set(v) { SOLID = v == null ? SOLID_DEFAULT : !!v; setSolid(!!SOLID && S.open); } };

  /* A new install's window opens by itself about 140 ms after the page has loaded (95-boot.js), and Settings paints the
     Project's stored theme as the page loads (DOMContentLoaded): the look a new install starts in, Basic Dark (the head
     painted it from the first frame, window.PM_O55_BOOT.install), is held until the window opens and its own look takes
     over (syncTheme). A paint of anything else is put back in the same task, so no frame shows it. */
  let installHold = null;
  if (window.PM_O55_BOOT && window.PM_O55_BOOT.install) {
    const html = document.documentElement;
    installHold = new MutationObserver(() => {
      if (S.open) { installHold.disconnect(); installHold = null; return; }
      if (O55.theme().selectedMode === 'auto') return;
      if (html.getAttribute('data-theme') !== 'basic-dark') {
        try { window.PM_THEME.setFamily('basic', { persist: false }); window.PM_THEME.setMode('dark', { persist: false }); }
        catch (_) { html.setAttribute('data-theme', 'basic-dark'); }
      }
      if (html.style.colorScheme && html.style.colorScheme !== 'dark') html.style.colorScheme = 'dark';
    });
    installHold.observe(html, { attributes: true, attributeFilter: ['data-theme', 'style'] });
  }
  let openGen = 0, pendingMount = null, coverBarZ = null;
  /* the click's cover and its scrim go together (FO-253 round 3): at the mount, when the window's own scrim has
     taken over, and when an open is given up before its window was built. The demo bar's own z-index goes back with
     the cover that outbid it (see open below). */
  function clearOpenScrim() {
    const n = document.getElementById('o55-open-scrim'); if (n) n.remove();
    const c = document.getElementById('o55-open-cover'); if (c) c.remove();
    const bar = document.getElementById('o55-demo');
    if (bar && coverBarZ != null) { bar.style.zIndex = coverBarZ; coverBarZ = null; }
  }
  /* A caller that opens the window and drives it in the same turn (go, back, refresh: the demo bar, the film and
     scenario tools) gets the window built first; close before the build cancels the open. */
  function flushOpen() { const m = pendingMount; if (m) { pendingMount = null; m(); } }
  /* Opened straight at a screen that follows the commit (Demo Studio's "open at one screen", the shot tools), the run is
     given what the earlier screens would have left: a Project made, as a done fixture commit for the name typed or a
     suggested one, published to the title bar as Creating publishes it, so the owners there (AI's detection, sign-in,
     key checks; Protect; Ready's summary) answer as in a full run. open({ screen, committed: false }) opts out. */
  const POSTCOMMIT = new Set(['ai', 'ai-all', 'ai-none', 'free', 'protect', 'ready']);
  function seedCommit() {
    const d = S.sess.drafts.main, sug = O55.tx('name.suggest');
    const name = String(d.project_name || '').trim() || (Array.isArray(sug) && sug[0]) || 'Book club website';
    O55.draft.set(d, { project_name: name, project_mode: d.project_mode && d.project_mode !== 'later' ? d.project_mode : 'new', review_confirmed: true });
    const id = 'p-' + U.slug(name).slice(0, 24) + '-' + Date.now().toString(36);
    S.sess.commit = { state: 'done', key: 'commit:' + d.project_draft_ref + ':r' + d.project_draft_revision, attempt: 1, revision: d.project_draft_revision,
      projectId: id, publishedVia: 'fixture', receipts: { project: 'fixture:project:' + id }, doneAt: Date.now(), seeded: true };
    if (S.sess.screen === 'protect' && !S.sess.backup.dest) S.sess.backup.dest = 'gdrive';
    if (O55.shell && O55.shell.selectProject) try { O55.shell.selectProject(id, name, { path: O55.review && O55.review.filesAt ? O55.review.filesAt(S) : '', branch: '' }); } catch (_) {}
  }
  function open(opts) {
    opts = opts || {};
    /* The scrim dims on the click, and the window is mounted frames later. Building it in the click's own
       turn held the first paint for most of a second, so the app sat undimmed (minor 14). The click adds the
       empty scrim (and the cover, FO-253) and returns; the hidden app, the build and the theme land on later
       frames, under that dim. A window already on screen (Start over) mounts where it is. */
    if (!opts._mount) {
      O55.motion.quiet(2200); /* building the window is expected to be heavy; it never counts as a slow computer */
      /* a new install started in the page (the demo's Reset) turns to Basic Dark in the click's own task, so the
         frame that dims for the window is already Basic Dark (a page load is Basic Dark from its first frame) */
      if (opts.install && opts.fresh) { const cur = S.sess || O55.store.get(KEY, null); if (!(cur && cur.commit && cur.commit.state === 'running')) installPaint(); }
      const wasShown = !!(S.open && S.root && !S.root.hidden);
      const focus = opts.returnFocus || document.activeElement;
      const gen = ++openGen;
      let mounted = false;
      const mount = () => { if (mounted || gen !== openGen) return; mounted = true; pendingMount = null; open(Object.assign({}, opts, { _mount: true, _wasShown: wasShown, returnFocus: focus })); };
      if (wasShown) { mount(); return true; }
      pendingMount = mount;
      /* The cover and the scrim go up in the click's own task, so its first frame paints them (FO-253 round 3): the
         page's own ground over the app, dimmed, which is what the open shows once the app is hidden. Neither is held
         (both are outside the held roots, 10-window.css). */
      if (SOLID && !document.getElementById('o55-open-cover')) {
        const cover = document.createElement('div');
        cover.id = 'o55-open-cover'; cover.setAttribute('aria-hidden', 'true');
        document.body.appendChild(cover);
        /* The demo bar is the one thing over the dim that the open leaves lit: setInert keeps it out of the held app,
           so the window is drawn over it too. The cover has to outbid the app's own top layers (the NieR page effects
           at 2147482650), so it is over the bar as well; the bar is lifted over it for the cover's two frames, as it
           sits at rest, and put back when the cover goes (clearOpenScrim). One inline property on one small element:
           the frame stays cheap, and the bar does not blink out and back. */
        const bar = document.getElementById('o55-demo');
        if (bar && coverBarZ == null) { coverBarZ = bar.style.zIndex; bar.style.zIndex = '2147483004'; }
      }
      if (!document.getElementById('o55-open-scrim')) {
        const flash = document.createElement('div');
        flash.id = 'o55-open-scrim'; flash.setAttribute('aria-hidden', 'true');
        document.body.appendChild(flash);
      }
      /* The first frame paints the cover and the scrim, and restyles nothing of the app: it answers the click as fast
         as a plain dim does (the frame callback here only waits for that frame to be the one on screen). The next
         frame hides the app under the cover, in a frame of its own (the whole app's restyle while the hide was visibility;
         the held parts' alone since FO-253 close); the one after builds the
         window, whose mount takes the cover away: the app is hidden by then, and the window's own scrim has taken the
         dim over. */
      O55.motion.real.raf(() => {
        if (gen !== openGen || mounted) return;
        O55.motion.real.raf(() => {
          if (gen !== openGen || mounted) return;
          if (SOLID) { setSolid(true); setInert(true); }
          O55.motion.real.raf(mount);
        });
      });
      return true;
    }
    const wasShown = !!opts._wasShown;
    build();
    /* a Project that is being created is never abandoned half-made: starting over waits for it, on its own screen */
    let waitNote = false;
    if (opts.fresh) {
      const cur = S.sess || O55.store.get(KEY, null);
      if (cur && cur.commit && cur.commit.state === 'running') { opts = Object.assign({}, opts, { fresh: false, screen: 'creating' }); waitNote = true; }
      else startOver();
    }
    S.env = S.env || O55.fixtures.make(O55.store.get('scenario', 'fresh'));
    const saved = opts.fresh ? null : O55.store.get(KEY, null);
    const resumable = saved && saved.v === 1 && saved.status !== 'done' && saved.status !== 'skipped';
    /* reopening the same run in the same page keeps the live session: operations still running (a Project being
       created, a key being added) report into the objects they started with */
    const live = resumable && S.sess && S.sess.started === saved.started;
    /* (a new run replaces the record: the Projects it names are kept in setup's own record first, R87-P2) */
    if ((opts.fresh || !resumable) && O55.shell && O55.shell.keepSetup) O55.shell.keepSetup();
    S.sess = live ? S.sess : resumable ? Object.assign(freshSession(), saved) : freshSession();
    if (opts.fresh || (saved && (saved.status === 'done' || saved.status === 'skipped'))) S.sess = freshSession();
    S.resumed = !!(saved && !opts.fresh && saved.status === 'closed');
    /* A new install (95-boot: ?o55=fresh or the first open; the demo's Reset) starts in Basic Dark whatever look the
       browser showed before (Jared, 2026-10-09). Run Onboarding Again (the Settings row, the Home menu, the demo's
       Restart) starts in the look on screen, NieR Mode included, and preselects it: its drafts take the painted look. */
    if (opts.install && (opts.fresh || !resumable)) installLook();
    /* facts the person established earlier (a trusted device, an installed key) are re-applied to the fixture world */
    (O55.onOpen || []).forEach((fn) => { try { fn(S); } catch (_) {} });
    S.sess.status = 'active';
    if (opts.screen && SCREENS.defs[opts.screen]) { S.sess.screen = opts.screen; S.openedAt = opts.screen; } else delete S.openedAt;
    if (!SCREENS.defs[S.sess.screen]) S.sess.screen = 'welcome';
    if (!opts.screen && O55.branch) O55.branch.reconcile(S);
    settleBranch(); prune();
    if (!S.sess.txn || S.sess.txn.screen !== S.sess.screen) txnOpen(S.sess.screen);
    if (opts.screen && opts.committed !== false && POSTCOMMIT.has(S.sess.screen) && !S.ctx().committed) seedCommit();
    /* a screen opened straight (Demo Studio's Open at one screen) gets what the screens before it would have left: the
       screen's own seed(S), which fills only what is missing (QA2 hunter H1; opt out with seed: false) */
    const sd = opts.screen && opts.seed !== false && SCREENS.defs[S.sess.screen].seed;
    if (sd) { try { sd(S); } catch (e) { console.warn('O55 seed', S.sess.screen, e); } }
    S.resumedShownOn = S.resumed ? S.sess.screen : null;
    S.lookPicked = false;
    returnFocus = opts.returnFocus || document.activeElement;
    S.open = true; S.save();
    if (installHold) { installHold.disconnect(); installHold = null; }
    const r = S.root; r.hidden = false; r.setAttribute('data-open', 'true');
    document.documentElement.setAttribute('data-o55-open', 'true');
    /* A same-turn caller can flush the pending mount before the scrim frame. Give it the same solid backdrop
       before syncTheme/layoutClass read style and layout. */
    if (SOLID && !wasShown) setSolid(true);
    if (window.PM_DEMO && window.PM_DEMO.clock && window.PM_DEMO.clock.pause) { try { window.PM_DEMO.clock.pause(); S.pausedClock = true; } catch (_) {} }
    if (S.env.lowResource) O55.motion.setLowResource(true, 'scenario');
    /* (the look chosen last wins, FO-216: one chosen since this run was closed is the run's now) */
    if (resumable && !opts.fresh && S.sess.lookLeft) { if (lookChosenSince(S.sess.lookLeft)) adoptLook(); delete S.sess.lookLeft; S.save(); }
    setInert(true); reapplyLook(); syncTheme(false); layoutClass();
    if (O55.talk) O55.talk.refresh(); /* (a Project chosen since, or a mode set in Settings, is read again) */
    r.setAttribute('data-o55-ambient', 'on');
    r.classList.remove('o55-closing'); r.classList.add('o55-opening', 'o55-scrim-lit');
    /* the whole window waits, unseen, through the frame that styles it and restyles the now inert app beneath; the
       first screen's release (transition below) lets the opening play from its first frame. The click's scrim
       stays until this root is on screen, so the dim never drops out between the two. */
    if (!wasShown && !O55.motion.reduced()) r.classList.add('o55-hold');
    clearOpenScrim();
    O55.motion.settled(r.querySelector('.o55-win'), { subtree: false, fallback: 2800 }).then(() => { if (S.open) { r.classList.remove('o55-opening', 'o55-scrim-lit'); if (SOLID) setSolid(true); if (window.PipSoundMenu && window.PipSoundMenu.isOpen && window.PipSoundMenu.place) window.PipSoundMenu.place(); } });
    const pane = r.querySelector('.o55-pane'); pane.innerHTML = '';
    /* a transient left in the reused window from an earlier run (a toast) would play again now: none carries over */
    r.querySelectorAll('.o55-win > .o55-toast').forEach((n) => n.remove());
    /* the stage lives with the window: reopening wakes it (Retro's tube powers on again) */
    const stage = r.querySelector('.o55-stage'), st0 = O55.pipStage.of(stage);
    if (st0) { st0.setActive(true); if (st0.tube) st0.powerOn(); } else { stage.innerHTML = ''; stage.removeAttribute('data-scene-key'); }
    /* a resumed run starts on its own chapter's chord */
    const cur = SCREENS.defs[S.sess.screen];
    /* (each onboarding run is a run of the score: its chapters sting once each, O55.sound) */
    O55.sound.setContext({ chapter: (cur.chapterFor ? cur.chapterFor(S) : cur.chapter) || 'welcome', step: S.sess.history.length, run: S.sess.started + '|' + (S.epoch || 0) });
    S.railHold = null;
    /* the skin may open with a silence of its own: the window's first sound then waits that many ms ('skin': the skin
       plays it) */
    const quietOpen = skin('open', { resumed: S.resumed, shown: wasShown, screen: S.sess.screen });
    transition('open');
    /* (or the skin plays the window's first sound itself, with its own picture: 'skin') */
    if (quietOpen === 'skin') { /* the skin's */ }
    else if (typeof quietOpen === 'number' && quietOpen > 0) O55.motion.after(quietOpen, () => { if (S.open) O55.sound.play('open'); });
    else O55.sound.play('open');
    const chip = document.getElementById('o55-resume'); if (chip) chip.remove();
    if (waitNote) O55.motion.after(700, () => O55.ui.toast(T('chrome.startOverWait')));
    window.dispatchEvent(new CustomEvent('o55:onboarding', { detail: { type: 'opened', screen: S.sess.screen, resumed: S.resumed } }));
    return true;
  }
  /* Basic Dark as the window's look preview (persist: false, as a pick on Pick a look), a NieR Mode that is on turned
     into an off preview at once (writes nothing; kit.d/18-nier.js already started a new install's page that way), and
     Basic Dark preselected on Pick a look, in both drafts and in the session's NieR choice */
  function installPaint() {
    if (O55.theme().selectedMode === 'auto') return;
    const n = window.PM_NIER;
    if (n && n.preview && (n.wanted ? n.wanted() : n.on())) { try { n.preview({ on: false }, { within: null, instant: true, sound: false }); } catch (_) {} }
    const th = O55.theme();
    if (askedFamily(th) !== 'basic' || th.mode !== 'dark') {
      try { window.PM_THEME.setFamily('basic', { persist: false }); window.PM_THEME.setMode('dark', { persist: false }); }
      catch (_) { document.documentElement.setAttribute('data-theme', 'basic-dark'); }
    }
  }
  function installLook() {
    if (O55.theme().selectedMode === 'auto') return;
    installPaint();
    const n = window.PM_NIER;
    Object.values(S.sess.drafts).forEach((d) => O55.draft.set(d, { theme_family: 'basic', theme_mode: 'dark' }));
    if (n && n.parts && n.background) S.sess.look = { nier: false, parts: n.parts().slice(), background: n.background() };
  }
  /* FO-216: the look chosen last wins. A run closed unfinished leaves its look on the page (an unsaved preview lingers,
     O55.nierLook.closed) and notes it (lookLeft): the look painted then, the look Settings had saved then, and the page
     load it was in. Resumed, it compares: in the same page a painted look that is no longer the one it left was chosen
     since (Settings, the title bar's look menu, another Project loaded); after a reload, which drops the lingering preview
     and is no choice, only a saved look that has changed was. Such a look is the run's now (adoptLook): its drafts, so
     Pick a look starts on it, and NieR in the session, so it is what reapplyLook paints and what closing again leaves.
     Otherwise the run's own look comes back, as before (a reload painted the saved theme while the drafts kept the pick).
     Lane Q's probe: Settings to NieR Light after a run in Basic Light, resumed, showed Basic Light, NieR off, and left it. */
  const PAGE_LOAD = String((window.performance && performance.timeOrigin) || Date.now());
  /* (NieR's parts and background are part of the look: a background changed alone in Settings is a choice too, R55 F2) */
  function paintedLook() {
    const th = O55.theme(), n = window.PM_NIER;
    let parts = '', bg = '';
    try { if (n && n.parts) parts = n.parts().slice().sort().join(','); if (n && n.background) bg = String(n.background() || ''); } catch (_) { /* not ready */ }
    return [askedFamily(th), th.selectedMode, !!(n && (n.wanted ? n.wanted() : n.on())), parts, bg].join('|');
  }
  function storedLook() {
    try {
      const P = window.PM51; if (!P || typeof P.value !== 'function') return null;
      const v = (id) => { const x = P.value(id); return Array.isArray(x) ? x.slice().sort().join(',') : String(x ?? ''); };
      return ['general.visual.theme', 'general.visual.theme-mode', 'general.visual.nier-mode', 'general.visual.nier-parts', 'general.visual.nier-background'].map(v).concat(window.PM_ACTIVE_PROJECT_ID || '').join('|');
    } catch (_) { return null; }
  }
  function lookChosenSince(left) {
    if (!left || typeof left !== 'object') return false;
    if (left.page === PAGE_LOAD) return paintedLook() !== left.painted;
    const now = storedLook();
    return now != null && left.stored != null && now !== left.stored;
  }
  /* FO-219: a run the page left with its window open (a reload, the tab closed) was still 'active' at the next load, and
     nothing offered it again: no window, no Resume chip, no bell entry. At load (95-boot.js) it is now what a run closed
     unfinished is: 'closed', noting the look the page shows then (lookLeft, so a look chosen before it is resumed wins, as
     FO-216 has it), offered by the Resume chip and the bell's entry, resumed on its step; it never opens by itself. The
     smaller change than reopening it: a reload brings no window up over the app, and the closed run's path (chip, bell,
     resume, the look's rules, Run Onboarding Again starting over) is the one already there. */
  function parkStale() {
    const saved = O55.store.get(KEY, null);
    if (S.open || !saved || saved.v !== 1 || saved.status !== 'active') return false;
    saved.status = 'closed';
    saved.lookLeft = { page: PAGE_LOAD, painted: paintedLook(), stored: storedLook() };
    return O55.store.set(KEY, saved);
  }
  function adoptLook() {
    const th = O55.theme(), n = window.PM_NIER, nier = !!(n && (n.wanted ? n.wanted() : n.on()));
    const family = nier ? 'nier' : askedFamily(th), mode = th.selectedMode;
    Object.values(S.sess.drafts).forEach((d) => O55.draft.set(d, { theme_family: family, theme_mode: mode }));
    if (n && n.parts && n.background) S.sess.look = { nier, parts: n.parts().slice(), background: n.background() };
  }
  /* a look picked in the window is the person's choice when the page goes away with the window still open too (a reload,
     the tab closed): saved then, as an unfinished close saves it, so the page and the run's drafts agree when it comes back
     (stream F's blind review R1 of FO-216); with nothing picked, nothing is written */
  window.addEventListener('pagehide', () => {
    if (!S.open || !S.lookPicked || !O55.shell || !O55.shell.commitLook) return;
    S.lookPicked = false;
    try { O55.shell.commitLook(S); } catch (_) { /* the page is going */ }
  });
  /* A reopened run shows its own look again (a reload painted the saved theme while the drafts kept the pick): the
     family and mode from the drafts, and NieR Mode from the session (O55.nierLook), still previews */
  function reapplyLook() {
    const d = S.sess.drafts && S.sess.drafts.main, th = O55.theme(), l = S.sess.look;
    /* a run saved before NieR was a theme (Q22) kept NieR as a switch over another look: it comes back as the NieR theme */
    if (d && l && l.nier === true && d.theme_family !== 'nier') { Object.values(S.sess.drafts).forEach((x) => O55.draft.set(x, { theme_family: 'nier' })); S.save(); }
    else if (d && l && l.nier === false && d.theme_family === 'nier') { l.nier = true; S.save(); }
    if (d && d.theme_family && (askedFamily(th) !== d.theme_family || th.selectedMode !== d.theme_mode)) {
      try { window.PM_THEME.setFamily(d.theme_family, { persist: false }); window.PM_THEME.setMode(d.theme_mode, { persist: false }); } catch (_) {}
    }
    if (O55.nierLook && O55.nierLook.reapply) O55.nierLook.reapply(S);
  }
  /* close(reason, {handoff}) — with handoff the window gives way at once, because the Guided Tour's first callout
     grows out of the same rectangle in the same frame (see O55.tour.start({from})) */
  function close(reason, o) {
    skipLook(); /* a look's reveal ends with the window (R33) */
    if (pendingMount) {
      pendingMount = null; openGen++; clearOpenScrim(); setSolid(false);
      /* A previous window may still be closing and owns the hold until its own finish. */
      if (!document.documentElement.hasAttribute('data-o55-open')) setInert(false);
    }
    if (!S.open) return;
    const handoff = !!(o && o.handoff);
    const def = SCREENS.defs[S.sess.screen];
    if (def && def.leave) def.leave(S);
    S.root.querySelectorAll('.o55-win > .o55-toast').forEach((n) => n.remove()); /* (a toast is this run's moment) */
    if (O55.nierLook && O55.nierLook.closed) O55.nierLook.closed(reason); /* an unsaved NieR preview lingers like the look's */
    S.sess.status = reason === 'skip' ? 'skipped' : reason === 'done' ? 'done' : 'closed';
    /* (the look it leaves, for a resume to tell a look chosen since: lookChosenSince, FO-216) */
    if (S.sess.status === 'closed') S.sess.lookLeft = { page: PAGE_LOAD, painted: paintedLook(), stored: storedLook() };
    /* the look chosen last wins wherever it was chosen (pm-fo-lead, FO-216): one picked in this window is saved as it closes
       unfinished, as the finished setup saves it (O55.shell.commitLook, written once the close has played: flushLook
       below), so the page keeps it and a reload shows it; a look the window only showed (a new install's Basic Dark, a
       resumed run's own) is not a choice and is left unsaved, as before */
    /* (once written, the saved look the close noted is the one after this save, not before it: a later Settings choice
       back to the look before it is then a choice, also over a reload, R57 F1; the save itself is no outside choice) */
    const keepLeft = () => { if (!S.open && S.sess && S.sess.status === 'closed' && S.sess.lookLeft) { S.sess.lookLeft.stored = storedLook(); S.sess.lookLeft.painted = paintedLook(); S.save(); } };
    if (S.sess.status === 'closed' && S.lookPicked && O55.shell && O55.shell.commitLook) O55.shell.commitLook(S, { defer: true, after: keepLeft });
    S.lookPicked = false;
    S.save();
    S.open = false; S.tip = null;
    const r = S.root;
    const st0 = O55.pipStage.of(r.querySelector('.o55-stage')); if (st0) { st0.powerOff(); st0.setActive(false); }
    r.classList.remove('o55-scrim-lit'); clearOpenScrim(); /* the close plays its own scrim */
    setSolid(false); /* the app is back under the scrim before the window leaves */
    r.classList.remove('o55-opening'); r.classList.add('o55-closing'); r.classList.toggle('o55-handoff', handoff); r.setAttribute('data-o55-ambient', 'off');
    /* the exit plays on frames that are shown: the close's own task (Enter puts the Wizard in place first) can hold the
       first frame for half a second on the P1000, and the timeline that frame draws at is from before that work, so the
       window and its scrim were already gone when it was drawn. They play on the frames that are shown
       (11-motion-start.js; final motion QA A1). */
    if (!handoff && window.PM_START_ON_SHOWN) window.PM_START_ON_SHOWN(() => (S.open ? [] :
      [r.querySelector('.o55-win'), r.querySelector('.o55-scrim')].flatMap((el) => (el ? el.getAnimations().filter((a) => Number.isFinite(a.effect.getComputedTiming().endTime)) : []))));
    if (!handoff) O55.sound.play(reason === 'done' ? 'finish' : 'close');
    /* the skin may keep the root (and its scrim) a while: NieR folds the window to a line that carries on into the
       Guided Tour, and the scrim stays until the tour's own has taken over, so the app never comes up lit between */
    const hold = skin('close', reason, handoff);
    S.railHold = null;
    /* a look waiting to be saved into the new Project is written once the window has gone (finish() times its own) */
    if (reason !== 'done' && O55.shell && O55.shell.flushLook) O55.shell.flushLook(400);
    const finish = () => {
      if (S.open) return; /* opened again before this close had finished (Run Onboarding Again): it stays */
      r.hidden = true; r.setAttribute('data-open', 'false'); r.classList.remove('o55-closing', 'o55-handoff', 'o55-accept');
      document.documentElement.removeAttribute('data-o55-open');
      setInert(false);
      if (S.pausedClock && window.PM_DEMO && window.PM_DEMO.clock && window.PM_DEMO.clock.resume) { try { window.PM_DEMO.clock.resume(); } catch (_) {} }
      if (reason !== 'done' && returnFocus && document.contains(returnFocus)) { try { returnFocus.focus(); } catch (_) {} }
      O55.boot && O55.boot.chip && O55.boot.chip();
      if (heldResize) { heldResize = false; window.dispatchEvent(new Event('resize')); }
      window.dispatchEvent(new CustomEvent('o55:onboarding-gone', { detail: { reason } }));
    };
    if (typeof hold === 'number' && hold > 0) O55.motion.after(hold, finish);
    /* the app wakes (inert off, its paused loops resumed: a restyle of the whole page) only once both the window and
       its scrim have finished leaving, and a frame later, so that restyle never holds a frame of the exit itself */
    /* Reduced Motion fades too (160 ms, no movement), on frames that are shown, and the app wakes after it: it closed
       at once, so the window went, the Wizard was drawn and the whole app woke in one long frame (P2-06) */
    /* the fallback allows for the moves being held for frames that are shown (up to 6, PM_START_ON_SHOWN): the P1000's
       dialog fade ended at +733 ms, past the 700 ms this once was, and finish() hid the window mid-exit (SH-5) */
    else Promise.all([O55.motion.settled(r.querySelector('.o55-win'), { subtree: false, fallback: 1200 }), O55.motion.settled(r.querySelector('.o55-scrim'), { subtree: false, fallback: 1200 })])
      .then(() => requestAnimationFrame(() => window.setTimeout(finish, 0)));
    window.dispatchEvent(new CustomEvent('o55:onboarding', { detail: { type: reason === 'skip' ? 'skipped' : reason === 'done' ? 'finished' : 'closed', screen: S.sess.screen } }));
  }

  /* shared actions any screen can use */
  O55.actions = {
    skip() { close('skip'); },
    /* a demo hint's ready choice (O55.flow.hint) */
    demoHint(S2, arg) { if (O55.flow.hintPick(arg)) O55.sound.play('tap'); },
    'sheet-close'(S2, arg, el) { const sh = el.closest('.o55-sheet'); if (sh) { sh.setAttribute('data-open', 'false'); S.sess.ui.sheet = null; S.save(); refresh(); O55.sound.play('unsheet'); } },
    details(S2, arg, el) { const k = 'details:' + (arg || S.sess.screen); S.sess.ui[k] = !S.sess.ui[k]; S.save(); refresh(); O55.sound.play(S.sess.ui[k] ? 'reveal' : 'unsheet'); },
    /* A ? (ui.onboarding.open_details, toggle_choice_explanation; O55.tips): one explainer at a time, for this screen
       only (S.tip is never saved: it is a look at a choice, not a choice). Opening it asks Pip about that choice; closing
       it, from the ? or the note's own close button, gives focus back to the ?. */
    tip(S2, id, el) { tip(id, el); },
    railJump(S2, ch) { railJump(ch); },
    startOver() { open({ fresh: true }); }
  };

  /* For Demo Studio (W8) and the tools: a screen's own action and a bound field, through the same owners a click and
     typing reach (no events are made up). act(do, arg) presses the control on screen that does it (its sounds, Pip's
     answer, a refusal with its reason), or runs the action itself when no such control is showing; fill(bind, value)
     puts the value in the field on screen and hands it to the screen's binding as typing does, with Pip watching the
     field in wonder (it keeps focus, as a typed field does). Each says whether it found something to do. */
  function act(action, arg) {
    if (!S.open) return false;
    const want = arg == null ? null : String(arg);
    const layer = S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out)');
    const el = Array.from(S.root.querySelectorAll('[data-o55-do]')).find((n) => n.getAttribute('data-o55-do') === action && (want == null || n.getAttribute('data-arg') === want)
      && !n.closest('[inert], .o55-out') && (!layer || layer.contains(n) || !n.closest('.o55-pane')));
    if (el) { press(el, null); return true; }
    const def = SCREENS.defs[S.sess.screen], fn = (def && def.do && def.do[action]) || O55.actions[action];
    if (!fn) return false;
    if (def && def.do && def.do[action] && !onBranch(S.sess.screen)) return false;
    if (MOVED_ON.has(action) || choseOther(action, want)) O55.ui.movedOn();
    fn(S, want, null, null);
    return true;
  }
  function fill(bind, value) {
    if (!S.open) return false;
    const layer = S.root.querySelector('.o55-pane > .o55-layer:not(.o55-out)');
    const el = layer && Array.from(layer.querySelectorAll('[data-o55-bind]')).find((n) => n.getAttribute('data-o55-bind') === bind);
    if (!el) return false;
    if (document.activeElement !== el) el.focus({ preventScroll: true });
    if (el.type === 'checkbox') { el.checked = !!value; typed(el, 'change', null); return true; }
    el.value = value == null ? '' : String(value);
    typed(el, 'input', null);
    return true;
  }

  Object.assign(O55.ui, { S, build, open, close, go, back, onBranch, refresh, transition, charm, applyLook, lookAsked, renderRail, renderScene, footHtml, shake, skin, tip, closeTip, act, fill, prewarm, parkStale });
})();
