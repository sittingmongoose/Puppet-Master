
    /* pm6 boot: apply persisted theme prefs BEFORE first CSS paint (defaults: Basic Dark; Glass always uses Liquid Glass).
       Theme model: pm.themeFamily (friendly|glass|retro|basic) x pm.themeMode (light|dark|auto);
       auto follows prefers-color-scheme. The legacy pm.theme slug migrates on first read and is
       kept in sync (resolved slug) for older readers.
       Also stamps a critical solid canvas color + color-scheme so the 2.5MB stylesheet
       (and render-blocking webfonts) cannot flash the browser's default white twice. */
    (function () {
      'use strict';
      var d = document.documentElement;
      var BGS = {
        'friendly-dark': '#211E26',
        'friendly-light': '#FBF7F3',
        'retro-dark': '#10120e',
        'retro-light': '#F5F0E8',
        'basic-dark': '#121212',
        'basic-light': '#EAECEF',
        'glass-dark': '#04060d',
        'glass-light': '#eef1f6'
      };
      try {
        var fams = ['friendly', 'glass', 'retro', 'basic'];
        var tmodes = ['light', 'dark', 'auto'];
        var fam = 'basic';
        var tmode = 'dark';
        var leg = null;
        /* O55 first paint (tools/build.py): the look stored for the Project the page opens on, read and never
           written (T44: project-scoped Settings owns persistence; nothing here stores a theme). A new install's
           onboarding (?o55=fresh, or no onboarding record yet) always starts in Basic Dark. */
        var o55b = { project: '', install: false, nier: false, parts: '', wallpaper: '', glassN: NaN, reduced: false, boot: false };
        try {
          var o55sw = new URLSearchParams(location.search).get('o55') || '', o55rec = null;
          try { o55rec = JSON.parse(window.localStorage.getItem("pm.o55.onboarding.v1") || 'null'); } catch (e3) { o55rec = null; }
          o55b.install = o55sw === 'fresh' || (!o55rec && o55sw !== 'off' && o55sw !== 'tour' && o55sw.indexOf('screen=') !== 0);
          /* (the Project the person was last in, as the shell keeps it, is the page's Project from here on, so Settings loads
             it first too; a new install opens in the page's own Project: FO-222, 74-screens-ready.js) */
          var o55last = window.localStorage.getItem("pm7:shell:active-project:v1");
          if (o55last && !o55b.install && typeof window.PM_ACTIVE_PROJECT_ID !== 'string') window.PM_ACTIVE_PROJECT_ID = o55last;
          var o55pid = typeof window.PM_ACTIVE_PROJECT_ID === 'string' ? window.PM_ACTIVE_PROJECT_ID.trim() : "tastebook";
          o55b.project = o55pid && !/^(none|no-project)$/i.test(o55pid) ? o55pid : '';
          var o55p = o55b.project && !o55b.install ? JSON.parse(window.localStorage.getItem("pm7:settings:tome-tabs:v1:" + encodeURIComponent(o55b.project)) || 'null') : null;
          var o55s = o55p && o55p.settings && typeof o55p.settings === 'object' ? o55p.settings : null;
          if (o55s) {
            var o55sel = String(o55s['general.visual.theme'] || 'Basic Dark').trim().toLowerCase().replace(/\s+/g, '-').split('-');
            /* NieR is the fifth theme (Q22): it paints Basic's tokens plus the NieR marker; an old save with NieR Mode on
               loads as the NieR theme */
            var o55nierTheme = o55sel[0] === 'nier';
            fam = fams.indexOf(o55sel[0]) === -1 ? 'basic' : o55sel[0];
            tmode = String(o55s['general.visual.theme-mode'] || o55sel[1] || 'dark').toLowerCase();
            if (tmodes.indexOf(tmode) === -1) { tmode = o55sel[1] === 'light' ? 'light' : 'dark'; }
            var o55on = o55s['general.visual.nier-mode'], o55pl = o55s['general.visual.nier-parts'];
            if (o55nierTheme || o55on === true || o55on === 'true' || o55on === 'On') {
              var o55all = [["Square hairlines", "square"], ["Menu cursor", "cursor"], ["YoRHa headers", "headers"], ["Parchment ground", "ground"], ["Target brackets", "brackets"], ["Diamond loaders", "diamonds"], ["Reboot moment", "reboot"], ["Slice open", "slice"], ["Text decode", "decode"], ["Page wipe", "wipe"], ["Drifting particles", "particles"], ["Scan sweep", "sweep"], ["Alert glitch", "glitch"], ["Menu sounds", "sounds"], ["Pod voice", "voice"], ["Pod companion", "pod"], ["Square pointer", "pointer"], ["Boot sequence", "boot"], ["Unit readouts", "readouts"], ["Block progress", "blocks"], ["Ink charts", "charts"], ["Map ticks", "ticks"], ["Machine glyphs", "glyphs"], ["Intel tooltips", "intel"], ["Square icon strokes", "icons"], ["Pod 042 in Chat", "pod042"], ["Quest banners", "quests"], ["Ink empty states", "empty"], ["Save signal", "save"]], o55k = [];
              for (var o55i = 0; o55i < o55all.length; o55i++) { if (!Array.isArray(o55pl) || o55pl.indexOf(o55all[o55i][0]) !== -1) { o55k.push(o55all[o55i][1]); } }
              o55b.nier = true; o55b.parts = o55k.join(' '); fam = 'basic';
            }
            o55b.wallpaper = typeof o55s['general.visual.wallpaper'] === 'string' ? o55s['general.visual.wallpaper'] : '';
            var o55a = Number(o55s['general.visual.glass-transparency'] == null ? 0.55 : o55s['general.visual.glass-transparency']);
            if (o55a > 1) { o55a /= 100; }
            o55b.glassN = isFinite(o55a) ? o55a : 0.55;
            o55b.reduced = !!o55s['general.visual.reduce-animations'];
          }
        } catch (eo55) { fam = 'basic'; tmode = 'dark'; o55b.nier = false; o55b.parts = ''; o55b.wallpaper = ''; o55b.glassN = NaN; o55b.reduced = false; }
        window.PM_O55_BOOT = o55b;
        if (fams.indexOf(fam) === -1) { fam = leg ? leg[1] : 'friendly'; }
        if (tmodes.indexOf(tmode) === -1) { tmode = leg ? leg[2] : 'dark'; }
        var scheme = tmode === 'light' ? 'light' : 'dark';
        if (tmode === 'auto') {
          try { scheme = (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) ? 'dark' : 'light'; }
          catch (e2) { scheme = 'dark'; }
        }
        var t = fam + '-' + scheme;
        /* T44: project-scoped Settings owns persistence; no global theme write. */
        if (fam === 'glass') { d.setAttribute('data-lg', 'on'); d.setAttribute('data-lg-wall', !o55b.wallpaper || o55b.wallpaper === 'look' ? 'ribbons' : o55b.wallpaper); }
        d.setAttribute('data-theme', t);
        if (o55b.nier) { d.setAttribute('data-o55-nier', 'on'); d.setAttribute('data-o55-nier-parts', o55b.parts); }
        if (o55b.reduced) { d.setAttribute('data-motion', 'reduced'); }
        var o55still = o55b.reduced; try { o55still = o55still || window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e4) {}
        o55b.boot = o55b.nier && (' ' + o55b.parts + ' ').indexOf(' boot ') !== -1 && !o55still && document.visibilityState !== 'hidden';
        if (o55b.boot) {
          d.setAttribute('data-o55-boot-wait', '');
          window.addEventListener('load', function () { setTimeout(function () { d.removeAttribute('data-o55-boot-wait'); }, 400); });
        }
        var a = NaN;
        if (o55b.glassN === o55b.glassN) { d.style.setProperty('--glass-alpha', String(Math.max(/-light$/.test(t) ? 0.45 : 0.35, Math.min(1, o55b.glassN)))); }
        if (!isNaN(a)) {
          var light = /-light$/.test(t);
          var lo = light ? 0.45 : 0.35;
          var hi = light ? 0.88 : 0.85;
          d.style.setProperty('--glass-alpha', String(Math.min(hi, Math.max(lo, a))));
        }
        var bg = (o55b.nier && {"light": "#ccc8b1", "dark": "#2f2d26"}[scheme]) || BGS[t] || '#211E26';
        var isDark = /-dark$/.test(t);
        d.style.background = bg;
        d.style.colorScheme = isDark ? 'dark' : 'light';
        var s = document.createElement('style');
        s.id = 'pm-boot-paint';
        s.textContent = 'html,body{background:' + bg + ';color-scheme:' + (isDark ? 'dark' : 'light') + ';}'
          + 'html[data-o55-boot-wait] body::after{content:"";position:fixed;inset:0;z-index:2147483399;pointer-events:none;background:' + bg + ';}';
        (document.head || d).appendChild(s);
      } catch (e) { /* storage unavailable - keep markup defaults */ }
    })();
window.PMLayers = (() => {
  const layers = new Map(), held = new Set();
  const root = () => {
    let host = document.getElementById('pm-window-layers');
    if (!host) {
      host = document.createElement('div');
      host.id = 'pm-window-layers';
      host.style.display = 'contents';
      document.body.append(host);
    }
    return host;
  };
  const order = ['detail', 'page', 'editor', 'notice', 'prompt', 'tour', 'onboarding', 'cover'];
  const height = { editor: '2147482050', notice: '2147482100' };
  const list = () => [...layers.values()].sort((a, b) => a.rank - b.rank);
  const contains = (layer, node) => layer.el.contains(node) || layer.anchor?.contains(node);
  const top = () => list().findLast(layer => !layer.passive);
  const focus = node => node?.isConnected && node.focus({ preventScroll: true });
  let search, hover, pressed, placeNotices;
  const watch = new MutationObserver(reconcile);
  function reconcile() {
    for (const layer of list().reverse()) {
      if (!layer.el.isConnected || layer.anchor && !layer.anchor.isConnected) {
        if (layers.has(layer.el)) {
          const active = layer.el.contains(document.activeElement);
          forget(layer.el);
          if (layer.detached) layer.detached(active); else layer.close?.(false);
        }
      }
    }
    sync();
  }
  function sync() {
    if (watch.takeRecords().some(record => record.removedNodes.length)) queueMicrotask(reconcile);
    watch.disconnect();
    const next = new Set(), stack = list(), paths = new Set();
    const modal = stack.findLast(layer => layer.scope);
    placeNotices?.(modal?.scope === document.body && modal.rank < order.indexOf('notice'), height.notice);
    for (const layer of stack) {
      for (const node of [layer.el, layer.anchor]) {
        for (let p = node?.parentElement; p && !paths.has(p); p = p.parentElement) paths.add(p);
      }
    }
    for (const p of paths) watch.observe(p, { childList: true });
    if (modal) {
      const allowed = stack.slice(stack.indexOf(modal)).flatMap(layer => [layer.el, layer.input].filter(Boolean));
      const scope = modal.scope;
      const split = node => {
        for (const child of node.children) {
          if (allowed.includes(child) || modal.free?.(child) || child.matches('style,script,link,template')) continue;
          if (allowed.some(el => child.contains(el))) split(child);
          else next.add(child);
        }
      };
      if (scope !== modal.el) split(scope);
      for (const layer of stack.slice(0, stack.indexOf(modal))) {
        if (scope.contains(layer.el) && !allowed.some(el => layer.el.contains(el))) next.add(layer.el);
      }
    }
    for (const layer of stack) if (layer.hold) next.add(layer.hold);
    for (const node of held) if (!next.has(node)) { node.inert = false; held.delete(node); }
    for (const node of next) if (!node.inert) { node.inert = true; held.add(node); }
  }
  function forget(el) {
    const last = layers.get(el);
    if (!layers.delete(el)) return;
    if (last.passive && el.contains(document.activeElement)) {
      const under = top();
      const back = last.back;
      focus(back?.isConnected && !back.closest('[inert]') ? back : under?.el.querySelector('button:not([disabled]),input:not([disabled])') || last.fallback);
    }
    for (const child of list().reverse()) if (child.parent === el) dismiss(child, false);
    try { last.releases?.forEach(release => release()); }
    finally { sync(); }
  }
  function dismiss(layer, restore = true, why = 'escape') {
    if (!layer || !layers.has(layer.el)) return;
    if (why === 'escape' && layer.escape) { layer.escape(); return; }
    forget(layer.el);
    layer.close?.(restore, why);
  }
  function open(el, options) {
    if (!options.anchor?.nodeType) options = { ...options, anchor: null };
    const parent = options.parent === undefined ? list().findLast(item => item.el !== el && item.el.contains(options.anchor || el))?.el : options.parent;
    const rank = Math.max(order.indexOf(options.level || 'page'), layers.get(parent)?.rank || 0);
    const layer = { el, parent, rank, releases: layers.get(el)?.releases, ...options };
    if (layer.passive) layer.back = layers.get(el)?.back || document.activeElement;
    if (options.level === 'editor') el.style.zIndex = height[options.level];
    layers.set(el, layer);
    sync();
    return layer;
  }
  const stop = e => { e.preventDefault(); e.stopImmediatePropagation(); };
  function key(e) {
    if (e.defaultPrevented || e.isComposing) return;
    const layer = top();
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k' && search?.owns(e.target, layer)) {
      stop(e);
      search.run();
    } else if (e.key === 'Escape') {
      hover?.();
      if (layer) { stop(e); if (!e.repeat) dismiss(layer); }
    } else if (e.key === 'Tab' && layer) {
      if (layer.tab === 'close') { stop(e); dismiss(layer, true, 'tab'); return; }
      if (layer.tab?.(e)) { stop(e); return; }
      const modal = layer.trap ? layer : list().findLast(candidate => candidate.scope);
      if (!modal || !modal.el.contains(e.target) && layer !== modal) return;
      const stops = [...modal.el.querySelectorAll('button,input,select,textarea,summary,[href],[tabindex]')].filter(n =>
        n.tabIndex >= 0 && !n.disabled && !n.closest('[inert],[aria-hidden="true"]') && n.getClientRects().length && getComputedStyle(n).visibility !== 'hidden');
      if (!stops.length) { stop(e); return; }
      const at = stops.indexOf(document.activeElement);
      if (at < 0 || at === (e.shiftKey ? 0 : stops.length - 1)) { stop(e); focus(e.shiftKey ? stops.at(-1) : stops[0]); }
      else e.stopImmediatePropagation();
    }
  }
  const outside = (layer, node) => layer.outside && !contains(layer, node) && (typeof layer.outside !== 'function' || layer.outside(node));
  function press(e) {
    pressed = null;
    const layer = top();
    if (!layer || e.button !== 0 || list().some(item => item.passive && item.rank >= layer.rank && item.el.contains(e.target))) return;
    if (list().some(item => item.backdrop === e.target)) {
      const own = layer.backdrop === e.target;
      if (!own && !outside(layer, e.target)) return;
      pressed = e.pointerId;
      stop(e);
      if (own && layer.nudge) layer.nudge();
      else dismiss(layer, true, 'outside');
      return;
    }
    for (const item of list().reverse()) {
      if (item.passive) continue;
      if (!outside(item, e.target)) break;
      dismiss(item, false, 'outside');
    }
  }
  window.addEventListener('keydown', key, true);
  window.addEventListener('pointerdown', press, true);
  window.addEventListener('pointercancel', () => { pressed = null; }, true);
  window.addEventListener('click', e => {
    if (pressed != null && e.detail && (e.pointerId === pressed || !e.pointerId)) { pressed = null; stop(e); }
    else if (!e.detail && top()?.backdrop === e.target) press(e);
  }, true);
  window.addEventListener('focusin', e => {
    const entered = list().findLast(item => item.passive && item.el.contains(e.target));
    if (entered && e.relatedTarget && !entered.el.contains(e.relatedTarget)) entered.back = e.relatedTarget;
    const layer = top();
    if (layer?.blur && !contains(layer, e.target)) dismiss(layer, false, 'blur');
  }, true);
  return { root, open, forget, list, top, dismiss, holds: node => held.has(node), get: el => layers.get(el),
    onRelease(el, release) {
      const layer = layers.get(el);
      if (!layer) { release(); return; }
      (layer.releases ||= new Set()).add(release);
    },
    mount(el, options, host = root()) { host.append(el); return open(el, options); },
    notices(handler) { placeNotices = handler; }, search(handler) { search = handler; }, hover(handler) { hover = handler; } };
})();
