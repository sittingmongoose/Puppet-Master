
/* ============================================================================
   Cozy Shelves behavior layer — ported from Concepts/rail-concepts (c2 winning
   concept + c2 files concept + _shared/{chrome,menu,icons}.js) per the
   2026-07-27 reconciliation, plus the Run & Debug Revival demo session store
   (Plans/FinalGUISpec.md F3-483 state machine, F3-491 handoff contract).
   Contracts: Concepts/ChatGuiUpdates2.md "Cozy Shelves rail concepts
   (2026-07-27)". All demo actions route through PM_DEMO.actions; toasts ride
   the engine's guard/router. Every feature no-ops safely when its DOM is absent.
   ============================================================================ */
(function () {
  'use strict';

  function byId(id) { return document.getElementById(id); }
  function argOf(ctx) { return (ctx && ctx.el && ctx.el.dataset ? (ctx.el.dataset.demoArg || '') : '') || (ctx && ctx.arg) || ''; }
  function reduce() { var de = document.documentElement; return (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) || de.getAttribute('data-reduced-motion') === '1' || de.getAttribute('data-motion') === 'reduced'; }
  function slotEl() { return byId('sidePanelSlot'); }

  /* ================= 1. icon registry bridge ================= */
  (function icons() {
    if (!window.PM_ICONS) window.PM_ICONS = {};
    function s(body) { return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + body + '</svg>'; }
    var doc = '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>';
    /* Cozy Shelves hardening additions (_shared/icons.js:75-83) + every c2 glyph the ported markup references */
    var add = {
      folder: s('<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>'),
      chevL: s('<path d="M15 18l-6-6 6-6"/>'),
      scissors: s('<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" y1="4" x2="8.12" y2="15.88"/><line x1="14.47" y1="14.48" x2="20" y2="20"/><line x1="8.12" y1="8.12" x2="12" y2="12"/>'),
      clipboard: s('<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><rect x="8" y="2" width="8" height="4" rx="1"/>'),
      eyeOff: s('<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/>'),
      compose: s('<rect x="3" y="4" width="7" height="7" rx="1"/><rect x="14" y="4" width="7" height="7" rx="1"/><rect x="3" y="15" width="7" height="6" rx="1"/><rect x="14" y="15" width="7" height="6" rx="1"/><path d="M10 7.5h4M10 18h4"/>'),
      chat: s('<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>'),
      files: s('<path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13c0 1.1.9 2 2 2Z"/>'),
      search: s('<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>'),
      source: s('<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 15V9a3 3 0 0 0-3-3H9"/><line x1="6" y1="9" x2="6" y2="15"/>'),
      actions: s('<path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"/>'),
      docker: s('<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/>'),
      tests: s('<circle cx="12" cy="12" r="9"/><path d="M8 12.2l2.8 2.8L16.4 9"/>'),
      agents: s('<rect x="5" y="8" width="14" height="11" rx="2.5"/><path d="M12 8V5"/><circle cx="12" cy="4" r="1"/><path d="M9 12.5h.01M15 12.5h.01" stroke-width="2.4"/><path d="M9.5 16h5"/><path d="M3 12v4M21 12v4"/>'),
      artifacts: s('<polyline points="21 8 21 21 3 21 3 8"/><rect x="1" y="3" width="22" height="5"/><line x1="10" y1="12" x2="14" y2="12"/>'),
      chevD: s('<path d="M6 9l6 6 6-6"/>'),
      chevR: s('<path d="M9 6l6 6-6 6"/>'),
      x: s('<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>'),
      plus: s('<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>'),
      minus: s('<line x1="5" y1="12" x2="19" y2="12"/>'),
      check: s('<path d="M20 6L9 17l-5-5"/>'),
      warn: s('<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'),
      info: s('<circle cx="12" cy="12" r="9"/><line x1="12" y1="11" x2="12" y2="16"/><line x1="12" y1="8" x2="12.01" y2="8"/>'),
      refresh: s('<polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>'),
      external: s('<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/>'),
      diff: s('<path d="M12 3v18"/><rect x="3" y="6" width="6" height="12" rx="1"/><rect x="15" y="6" width="6" height="12" rx="1"/>'),
      merge: s('<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M6 21V9a9 9 0 0 0 9 9"/>'),
      pr: s('<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M13 6h3a2 2 0 0 1 2 2v7"/><line x1="6" y1="9" x2="6" y2="21"/>'),
      trash: s('<polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>'),
      play: s('<polygon points="5 3 19 12 5 21 5 3"/>'),
      stop: s('<rect x="6" y="6" width="12" height="12" rx="1"/>'),
      eye: s('<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>'),
      copy: s('<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>'),
      terminal: s('<polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/>'),
      cog: s('<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>'),
      filter: s('<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>'),
      clock: s('<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/>'),
      layers: s('<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>'),
      flame: s('<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.07-2.14-.22-4.05 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.15.43-2.29 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>'),
      upload: s('<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>'),
      link: s('<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>'),
      user: s('<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>'),
      spark: s('<path d="M12 3l1.9 5.8L20 10l-6.1 1.2L12 17l-1.9-5.8L4 10l6.1-1.2L12 3z"/><path d="M19 15l.9 2.6L22 18.5l-2.1.4L19 21l-.9-2.1-2.1-.4 2.1-.9L19 15z"/>'),
      bell: s('<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>'),
      pull: s('<polyline points="8 17 12 21 16 17"/><line x1="12" y1="12" x2="12" y2="21"/><path d="M20.88 18.09A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 4 16.25"/>'),
      push: s('<polyline points="16 7 12 3 8 7"/><line x1="12" y1="3" x2="12" y2="12"/><path d="M20.88 18.09A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 4 16.25"/>'),
      fetch: s('<polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>'),
      branch: s('<line x1="6" y1="3" x2="6" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>'),
      stash: s('<path d="M21 8v13H3V8"/><path d="M1 3h22v5H1z"/><path d="M10 12h4"/>'),
      folderOpen: s('<path d="M6 14L3 21h18l-3-7"/><path d="M6 14V5a2 2 0 0 1 2-2h3.93a2 2 0 0 1 1.66.9l.82 1.2a2 2 0 0 0 1.66.9H18a2 2 0 0 1 2 2v2"/>'),
      globe: s('<circle cx="12" cy="12" r="9"/><line x1="3" y1="12" x2="21" y2="12"/><path d="M12 3a15.3 15.3 0 0 1 4 9 15.3 15.3 0 0 1-4 9 15.3 15.3 0 0 1-4 9 15.3 15.3 0 0 1-4-9z"/>'),
      monitor: s('<rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/>'),
      pin: s('<path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16h14v-.76a2 2 0 0 1-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V6h1a2 2 0 0 0 0-4H8a2 2 0 0 0 0 4h1z"/>'),
      key: s('<path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.78 7.78 5.5 5.5 0 0 1 7.78-7.78zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4"/>'),
      book: s('<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>'),
      camera: s('<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/>'),
      file: s('<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>'),
      arrowUp: s('<line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/>'),
      arrowDn: s('<line x1="12" y1="5" x2="12" y2="19"/><polyline points="19 12 12 19 5 12"/>'),
      grip: s('<circle cx="9" cy="6" r="1"/><circle cx="15" cy="6" r="1"/><circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/><circle cx="9" cy="18" r="1"/><circle cx="15" cy="18" r="1"/>'),
      rust: s(doc + '<path d="M9 13l2 2 4-4"/>'),
      ts: s(doc + '<path d="M9 12h3"/><path d="M10.5 12v4"/><path d="M15 12v2.2a1.3 1.3 0 0 0 2.6 0V12"/>'),
      js: s(doc + '<path d="M10 12v2.4a1.3 1.3 0 0 1-2.6 0"/><path d="M14 12v2.4a1.3 1.3 0 0 0 2.6 0"/>'),
      svelte: s(doc + '<path d="M11 11h2"/><path d="M12 9l-1.6 2.4L12 14"/>'),
      sql: s(doc + '<ellipse cx="12" cy="12" rx="3.4" ry="1.4"/><path d="M8.6 12v2.4c0 .8 1.5 1.4 3.4 1.4s3.4-.6 3.4-1.4V12"/>'),
      toml: s(doc + '<path d="M9.5 12h2.2"/><path d="M10.6 12v3.2"/><circle cx="15" cy="13.6" r="1.4"/>'),
      yml: s(doc + '<path d="M9 11l1.5 2v2.4"/><path d="M12 11l-1.5 2"/><path d="M14 11v4.4"/>'),
      xml: s(doc + '<path d="M10 11.4l-1.6 1.6 1.6 1.6"/><path d="M14 11.4l1.6 1.6-1.6 1.6"/>'),
      md: s(doc + '<path d="M8 15v-3l1.5 1.6L11 12v3"/><path d="M14 15v-3l2 1.8"/>'),
      edit: s('<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4z"/>'),
      filePlus: s('<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h6"/><polyline points="13 2 13 8 19 8"/><line x1="16" y1="13" x2="16" y2="19"/><line x1="13" y1="16" x2="19" y2="16"/>'),
      folderPlus: s('<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v3"/><path d="M3 7v11a2 2 0 0 0 2 2h7"/><line x1="18" y1="14" x2="18" y2="20"/><line x1="15" y1="17" x2="21" y2="17"/>'),
      boxMinus: s('<rect x="4" y="4" width="16" height="16" rx="2"/><line x1="9" y1="12" x2="15" y2="12"/>'),
      boxPlus: s('<rect x="4" y="4" width="16" height="16" rx="2"/><line x1="12" y1="9" x2="12" y2="15"/><line x1="9" y1="12" x2="15" y2="12"/>'),
      pause: s('<line x1="9" y1="5" x2="9" y2="19"/><line x1="15" y1="5" x2="15" y2="19"/>'),
      stepOver: s('<path d="M4 12a8 8 0 0 1 16 0"/><circle cx="12" cy="16" r="1.6"/><polyline points="9 8 12 5 15 8"/>'),
      stepInto: s('<line x1="12" y1="3" x2="12" y2="13"/><polyline points="7 9 12 14 17 9"/><path d="M5 17h14v4H5z"/>'),
      stepOut: s('<line x1="12" y1="16" x2="12" y2="7"/><polyline points="7 11 12 6 17 11"/><path d="M5 20h14"/>'),
      bpLine: s('<circle cx="12" cy="12" r="5"/>'),
      bpCond: s('<circle cx="12" cy="12" r="5"/><path d="M12 9.5v2.6l1.8 1.8"/>'),
      bpLog: s('<rect x="7.4" y="7.4" width="9.2" height="9.2" rx="1" transform="rotate(45 12 12)"/>')
    };
    add.tsx = add.ts; add.jsx = add.js; add.yaml = add.yml;
    Object.keys(add).forEach(function (k) { if (!window.PM_ICONS[k]) window.PM_ICONS[k] = add[k]; });
    window.PMIcon = window.PMIcon || function (name, cls) {
      var raw = window.PM_ICONS[name] || '';
      if (!raw) return '';
      /* every raw icon carries pm-isvg (beside the caller's class): hover, press and NieR cursor rules name it
         (`:where(.pm-isvg):is(svg)`) instead of the tag, which put every svg into Chrome's page-wide invalidation sets
         (lane J, 2026-11-11) */
      var head = raw.slice(0, raw.indexOf('>'));
      if (!cls && /\sclass="/.test(head)) raw = raw.replace(/(<svg\b[^>]*?\sclass=")/, '$1pm-isvg ');
      else raw = raw.replace('<svg ', '<svg class="' + (cls ? cls + ' ' : '') + 'pm-isvg" ');
      return raw;
    };
    /* hydrate <i data-ico> placeholders in the rail + bottom debug tab.
       Never copy host classes onto the nested svg (direct-child chevron rule). */
    window.PMCozeHydrate = function (root) {
      (root || document).querySelectorAll('i[data-ico]').forEach(function (el) {
        if (el.innerHTML.trim()) return;
        var raw = window.PMIcon(el.getAttribute('data-ico'));
        if (!raw) return;
        raw = raw.replace('<svg ', '<svg width="100%" height="100%" ');
        el.innerHTML = raw;
      });
    };
  })();

  /* ================= 2. menu layer (PMMenu port, rail/bottom-scoped) ================= */
  var PMMenu = (function () {
    var openMenus = [];
    function inScope(menu) {
      return !!(menu._pmRailHome || menu._pmBottomHome || (menu.closest && (menu.closest('#sidePanelSlot') || menu.closest('#bottomDebugHost'))));
    }
    function inBottom(menu) {
      return !!(menu._pmBottomHome || (!menu._pmRailHome && menu.closest && menu.closest('#bottomDebugHost')));
    }
    function clearRailStyles(menu) {
      ['position', 'inset', 'left', 'top', 'right', 'bottom', 'width', 'minWidth', 'maxWidth', 'zIndex'].forEach(function (p) { menu.style[p] = ''; });
    }
    function restoreHome(menu) {
      var home = menu._pmRailHome || menu._pmBottomHome;
      if (!home) return;
      if (home.next && home.next.parentNode === home.parent) home.parent.insertBefore(menu, home.next);
      else home.parent.appendChild(menu);
      menu._pmRailHome = null; menu._pmBottomHome = null;
      clearRailStyles(menu);
      var wrap = home.parent && home.parent.closest && home.parent.closest('.pm6-tb-menu-wrap');
      if (wrap) wrap.classList.remove('menu-open');
      var shelf = home.parent && home.parent.closest && home.parent.closest('.sh-shelf');
      if (shelf) shelf.classList.remove('menu-open');
      var acc = home.parent && home.parent.closest && home.parent.closest('[data-acc]');
      if (acc) acc.classList.remove('menu-open');
    }
    function markMenuOpen(menu, open) {
      var homeParent = ((menu._pmRailHome || menu._pmBottomHome) || {}).parent || menu.parentElement;
      if (!homeParent || !homeParent.closest) return;
      var shelf = homeParent.closest('.sh-shelf');
      if (shelf) shelf.classList.toggle('menu-open', open);
      var acc = homeParent.closest('[data-acc]');
      if (acc) acc.classList.toggle('menu-open', open);
      var wrap = (menu._pmTrigger && menu._pmTrigger.closest('.pm6-tb-menu-wrap')) || homeParent.closest('.pm6-tb-menu-wrap');
      if (wrap) wrap.classList.toggle('menu-open', open);
    }
    function portal(menu, bottom) {
      var key = bottom ? '_pmBottomHome' : '_pmRailHome';
      if (!menu[key]) {
        menu[key] = { parent: menu.parentNode, next: menu.nextSibling };
        document.body.appendChild(menu);
      }
    }
    function positionRail(menu) {
      var slot = slotEl();
      var trig = menu._pmTrigger;
      if (!slot || !trig) return;
      portal(menu, false);
      var sr = slot.getBoundingClientRect();
      var tr = trig.getBoundingClientRect();
      var wrap = trig.closest('.pm6-tb-menu-wrap');
      var fullW = wrap && (wrap.classList.contains('sh-bbranch') || wrap.classList.contains('sh-cfgwrap'));
      var avail = Math.max(80, sr.width - 8);
      menu.style.position = 'fixed';
      menu.style.inset = 'auto'; menu.style.bottom = 'auto'; menu.style.right = 'auto';
      menu.style.zIndex = '400';
      /* Icon-only / abbr triggers still need a readable menu floor (210px or slot). */
      var floor = Math.min(210, avail);
      var want = fullW ? Math.max(tr.width, floor) : Math.max(tr.width, Math.min(160, avail));
      var width = Math.min(want, avail);
      menu.style.minWidth = width + 'px';
      menu.style.maxWidth = avail + 'px';
      menu.style.width = fullW ? width + 'px' : '';
      var mw = Math.min(menu.offsetWidth || width, avail);
      var left = fullW ? tr.left : Math.max(sr.left + 4, Math.min(tr.left, sr.right - mw - 4));
      if (left + mw > sr.right - 4) left = Math.max(sr.left + 4, sr.right - mw - 4);
      menu.style.left = left + 'px';
      menu.style.top = (tr.bottom + 6) + 'px';
      menu.style.setProperty('--pm6-sprout-ox', '12%');
      menu.style.setProperty('--pm6-sprout-oy', '0%');
      markMenuOpen(menu, true);
    }
    function positionBottom(menu) {
      var trig = menu._pmTrigger;
      if (!trig) return;
      portal(menu, true);
      var tr = trig.getBoundingClientRect();
      menu.style.position = 'fixed';
      menu.style.inset = 'auto'; menu.style.right = 'auto'; menu.style.bottom = 'auto';
      menu.style.zIndex = '400';
      menu.style.minWidth = Math.max(tr.width, 180) + 'px';
      var mw = menu.offsetWidth || 200;
      var mh = menu.offsetHeight || 200;
      var left = Math.max(8, Math.min(tr.left, window.innerWidth - mw - 8));
      menu.style.left = left + 'px';
      menu.style.top = Math.max(8, tr.top - mh - 6) + 'px';
      menu.style.setProperty('--pm6-sprout-ox', '12%');
      menu.style.setProperty('--pm6-sprout-oy', '100%');
      markMenuOpen(menu, true);
    }
    function nearestCorner(menu, anchorRect) {
      var vw = window.innerWidth, vh = window.innerHeight;
      var cx = anchorRect.left + anchorRect.width / 2;
      var ox = cx < vw / 2 ? '12%' : '88%';
      var scoped = inScope(menu);
      var below = anchorRect.bottom + 6;
      var est = menu.offsetHeight || 180;
      var oy = (!scoped && below + est > vh - 8 && anchorRect.top - est - 6 > 8) ? '100%' : '0%';
      return { ox: ox, oy: oy, up: oy === '100%' };
    }
    function position(menu, anchorRect) {
      var c = nearestCorner(menu, anchorRect);
      menu.style.setProperty('--pm6-sprout-ox', c.ox);
      menu.style.setProperty('--pm6-sprout-oy', c.oy);
      if (c.up) { menu.style.top = 'auto'; menu.style.bottom = 'calc(100% + 6px)'; }
      else { menu.style.bottom = 'auto'; menu.style.top = 'calc(100% + 6px)'; }
    }
    /* the menus open and close through the menu sprout, PM6_SPROUT (base/script/pm7-sprout.js); this file places them
       and writes the corner each grows from (positionRail / positionBottom / position / openAt) */
    function close(menu, instant) {
      if (!menu.classList.contains('is-open') && !menu.classList.contains('is-closing')) return;
      var trig = menu._pmTrigger;
      if (trig) trig.setAttribute('aria-expanded', 'false');
      /* a menu that holds the focus gives it back to what opened it (openAt's returnTo), not to the page (FO-93) */
      var back = menu._pmReturn;
      menu._pmReturn = null;
      if (back && back.isConnected && menu.contains(document.activeElement)) back.focus({ preventScroll: true });
      markMenuOpen(menu, false);
      window.PM6_SPROUT.close(menu, function () { restoreHome(menu); }, { instant: !!instant });
      var i = openMenus.indexOf(menu);
      if (i !== -1) openMenus.splice(i, 1);
    }
    function open(menu, anchorRect, instant) {
      closeAll(instant);
      window.PM6_SPROUT.open(menu);
      if (inBottom(menu)) {
        positionBottom(menu);
        requestAnimationFrame(function () { positionBottom(menu); });
      } else if (inScope(menu)) {
        positionRail(menu);
        requestAnimationFrame(function () { positionRail(menu); });
      } else if (anchorRect) {
        position(menu, anchorRect);
      }
      var trig = menu._pmTrigger;
      if (trig) trig.setAttribute('aria-expanded', 'true');
      openMenus.push(menu);
    }
    function closeAll(instant) { openMenus.slice().forEach(function (m) { close(m, instant); }); }
    function toggle(trigger, menu) {
      if (menu.classList.contains('is-open')) { close(menu); return; }
      open(menu, trigger.getBoundingClientRect());
    }
    function upgradeWrap(wrap) {
      if (wrap._pmCozeUpgraded) return;
      wrap._pmCozeUpgraded = true;
      var trig = wrap.querySelector('.pm6-tb-menu-trigger');
      var menu = wrap.querySelector('.pm6-tb-menu, .pm6-chat-more-menu');
      if (!trig || !menu) return;
      menu._pmTrigger = trig;
      trig.setAttribute('aria-haspopup', 'menu');
      trig.setAttribute('aria-expanded', 'false');
      trig.addEventListener('click', function (ev) { ev.stopPropagation(); toggle(trig, menu); });
      trig.addEventListener('keydown', function (ev) {
        if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); toggle(trig, menu); }
        if (ev.key === 'ArrowDown' && !menu.classList.contains('is-open')) { ev.preventDefault(); open(menu, trig.getBoundingClientRect()); }
      });
      menu.addEventListener('click', function (ev) {
        var item = ev.target.closest('[role="menuitem"]');
        if (!item || item.hasAttribute('disabled') || item.getAttribute('aria-disabled') === 'true') return;
        /* no stopPropagation: the demo engine's delegated router must still see
           data-demo-action item clicks */
        if (menu.hasAttribute('data-pm-menu-select')) {
          menu.querySelectorAll('[role="menuitem"]').forEach(function (it) { it.classList.remove('is-selected'); });
          item.classList.add('is-selected');
          var label = wrap.querySelector('.pm6-tb-menu-label');
          if (label) label.textContent = item.getAttribute('data-label') || item.textContent.trim();
          var val = item.getAttribute('data-value');
          if (val != null) {
            wrap.setAttribute('data-value', val);
            wrap.dispatchEvent(new CustomEvent('pm-menu-change', { detail: { value: val }, bubbles: true }));
          }
        }
        menu.dispatchEvent(new CustomEvent('pm-menu-pick', { detail: { item: item, value: item.getAttribute('data-value') }, bubbles: true }));
        close(menu);
      });
      menu.addEventListener('keydown', function (ev) {
        var items = Array.prototype.slice.call(menu.querySelectorAll('[role="menuitem"]:not([disabled])'));
        var idx = items.indexOf(document.activeElement);
        if (ev.key === 'ArrowDown') { ev.preventDefault(); (items[idx + 1] || items[0]).focus(); }
        else if (ev.key === 'ArrowUp') { ev.preventDefault(); (items[idx - 1] || items[items.length - 1]).focus(); }
        else if (ev.key === 'Home') { ev.preventDefault(); items[0].focus(); }
        else if (ev.key === 'End') { ev.preventDefault(); items[items.length - 1].focus(); }
      });
    }
    /* the items the keys walk in a menu or one of its branches: its own menuitems, as a wrapper's menu walks them
       (only [disabled] is skipped; an aria-disabled item still takes focus and says why) */
    function keyItems(m) {
      return Array.prototype.filter.call(m.querySelectorAll('[role="menuitem"]'), function (it) {
        return it.closest('[role="menu"]') === m && !it.hasAttribute('disabled') && it.getClientRects().length;
      });
    }
    function firstEnabled(m) {
      return keyItems(m).filter(function (it) { return it.getAttribute('aria-disabled') !== 'true'; })[0] || null;
    }
    /* ArrowDown / ArrowUp / Home / End in a pointer-placed menu, as in a wrapper's menu, in whichever menu or branch
       holds the focus (FO-93) */
    function wireKeys(menu) {
      if (menu._pmKeys) return;
      menu._pmKeys = true;
      menu.addEventListener('keydown', function (ev) {
        if (['ArrowDown', 'ArrowUp', 'Home', 'End'].indexOf(ev.key) < 0) return;
        var m = ev.target.closest && ev.target.closest('[role="menu"]');
        if (!m || !menu.contains(m)) return;
        var items = keyItems(m);
        if (!items.length) return;
        var idx = items.indexOf(document.activeElement);
        ev.preventDefault();
        if (ev.key === 'ArrowDown') (items[idx + 1] || items[0]).focus();
        else if (ev.key === 'ArrowUp') (items[idx - 1] || items[items.length - 1]).focus();
        else if (ev.key === 'Home') items[0].focus();
        else items[items.length - 1].focus();
      });
    }
    /* openAt(menu, x, y, opts): a menu placed at a point (a context menu). opts.returnTo: what gets the focus back when
       the menu closes while holding it; opts.focus: opened by a key, so the focus moves to the first enabled item
       (a pointer-opened menu leaves the focus where it was, as a wrapper's menu does) (FO-93) */
    function openAt(menu, x, y, opts) {
      opts = opts || {};
      closeAll();
      menu.style.position = 'fixed';
      menu.style.left = '0px'; menu.style.top = '0px';
      menu.style.right = 'auto'; menu.style.bottom = 'auto';
      window.PM6_SPROUT.open(menu);
      var w = menu.offsetWidth || 210, h = menu.offsetHeight || 200;
      var vw = window.innerWidth, vh = window.innerHeight;
      var fx = Math.min(x, vw - w - 8);
      var fy = y + h > vh - 8 ? Math.max(8, y - h) : y;
      menu.style.left = fx + 'px';
      menu.style.top = fy + 'px';
      menu.style.setProperty('--pm6-sprout-ox', (x > vw / 2 ? '88%' : '12%'));
      menu.style.setProperty('--pm6-sprout-oy', (fy === y ? '0%' : '100%'));
      menu.style.setProperty('--pm6-sprout-ty', (fy === y ? '-10px' : '10px'));
      openMenus.push(menu);
      wireKeys(menu);
      menu._pmReturn = opts.returnTo || null;
      if (opts.focus) { var first = firstEnabled(menu); if (first) first.focus({ preventScroll: true }); }
    }
    document.addEventListener('click', function (ev) {
      if (!ev.target.closest('.pm6-tb-menu, .pm6-chat-more-menu, .pm6-tb-menu-trigger, .pm-ctx-menu')) closeAll();
    });
    /* An Escape that closes a menu is spent on it: marked handled (preventDefault, only when a menu was open) so a
       layer under the menu, such as the folded rail's overlay (home 44-narrow.js), stays for the next Escape (FO-84).
       No stopPropagation: every other document listener still hears the key. */
    document.addEventListener('keydown', function (ev) {
      /* an Escape a layer inside the menu already spent (a branch closing back to its item) closes only that (FO-93) */
      if (ev.key !== 'Escape' || ev.defaultPrevented || !openMenus.length) return;
      closeAll();
      ev.preventDefault();
    });
    window.addEventListener('resize', function () { closeAll(true); });
    window.addEventListener('scroll', function () {
      openMenus.forEach(function (m) { if (m._pmRailHome) positionRail(m); else if (m._pmBottomHome) positionBottom(m); });
    }, true);
    function init(root) {
      (root || document).querySelectorAll('.pm6-tb-menu-wrap').forEach(function (wrap) {
        if (wrap.closest('#sidePanelSlot') || wrap.closest('#bottomDebugHost')) upgradeWrap(wrap);
      });
    }
    /* what an open menu holding node belongs to: its trigger, else the home it was portalled from; null when node is in
       no open menu. The folded rail's overlay (home 44-narrow.js) asks it, so a press in one of the panel's menus is
       not a press outside the panel (FO-84b). */
    function ownerOf(node) {
      var m = null;
      openMenus.forEach(function (x) { if (!m && x.contains(node)) m = x; });
      if (!m) return null;
      var home = m._pmRailHome || m._pmBottomHome;
      return m._pmTrigger || (home && home.parent) || null;
    }
    return { init: init, open: open, close: close, closeAll: closeAll, openAt: openAt, upgradeWrap: upgradeWrap, ownerOf: ownerOf };
  })();
  window.PMCozeMenu = PMMenu;

  /* ================= 3. accordion + tabber + acc-inner wrap ================= */
  var ACC_BODY_SEL = '.cr-acc-b,.sh-wt-b,.sh-accb,.sr-wt-b,.st-wt-b,.bA-accb,.bB-accb,.dA-accb,.dB-accb,.aA-accb,.aB-accb';
  function wrapAccInners(root) {
    (root || document).querySelectorAll('[data-acc]').forEach(function (acc) {
      var body = acc.lastElementChild;
      if (body && body.matches && body.matches(ACC_BODY_SEL) && !body.querySelector(':scope > .pm-acc-inner')) {
        var inner = document.createElement('div');
        inner.className = 'pm-acc-inner';
        while (body.firstChild) inner.appendChild(body.firstChild);
        body.appendChild(inner);
      }
    });
  }
  function accToggle(head) {
    var acc = head.closest('[data-acc]');
    if (!acc) return;
    var open = acc.classList.toggle('open');
    head.setAttribute('aria-expanded', String(open));
    requestAnimationFrame(function () { if (typeof window.PMPillFit === 'function') window.PMPillFit(acc); });
  }
  function remeasureOpenAccordions() {
    var html = document.documentElement;
    if (html.hasAttribute('data-o55-solid') || html.hasAttribute('data-o55-open')) return;
    var slot = slotEl(); if (!slot || slot.classList.contains('hidden')) return;
    var activeView = slot.querySelector(':scope > .side-panel-view.active');
    if (!activeView) return;
    var items = [];
    activeView.querySelectorAll('[data-acc].open').forEach(function (acc) {
      var body = acc.querySelector(':scope > .sh-accb, :scope > .sh-wt-b, :scope > .cr-acc-b');
      if (!body) return;
      var inner = body.querySelector(':scope > .pm-acc-inner') || body;
      items.push({ body: body, inner: inner, h: 0 });
    });
    if (!items.length) return;
    for (var i = 0; i < items.length; i++) items[i].h = items[i].inner.scrollHeight;
    for (var j = 0; j < items.length; j++) items[j].body.style.gridTemplateRows = items[j].h + 'px';
    requestAnimationFrame(function () {
      for (var k = 0; k < items.length; k++) items[k].body.style.gridTemplateRows = '';
    });
  }
  function wireAccordion() {
    document.querySelectorAll('#sidePanelSlot [data-collapse], #bottomDebugHost [data-collapse]').forEach(function (head) {
      var acc = head.closest('[data-acc]');
      if (!acc) return;
      if (!head.hasAttribute('tabindex')) head.setAttribute('tabindex', '0');
      if (!head.hasAttribute('role')) head.setAttribute('role', 'button');
      head.setAttribute('aria-expanded', String(acc.classList.contains('open')));
    });
    document.addEventListener('click', function (ev) {
      var head = ev.target.closest('[data-collapse]');
      if (head && !ev.target.closest('button, a, input, .pm6-tb-menu-trigger, .pm-minibtn')) accToggle(head);
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key !== 'Enter' && ev.key !== ' ') return;
      var head = ev.target && ev.target.closest ? ev.target.closest('[data-collapse]') : null;
      if (head && !ev.target.closest('button, a, input, .pm6-tb-menu-trigger, .pm-minibtn')) { ev.preventDefault(); accToggle(head); }
    });
    document.addEventListener('mouseup', function () { remeasureOpenAccordions(); });
    window.addEventListener('resize', function () { remeasureOpenAccordions(); });
  }
  function wireTabber() {
    document.querySelectorAll('.side-panel-view [role="tab"][data-tab]').forEach(function (t) {
      t.setAttribute('aria-selected', String(t.classList.contains('active')));
    });
    document.querySelectorAll('.side-panel-view [data-pane]').forEach(function (p) {
      if (!p.hasAttribute('role')) p.setAttribute('role', 'tabpanel');
      p.setAttribute('aria-hidden', String(p.classList.contains('pm-hidden')));
    });
    document.addEventListener('click', function (ev) {
      var tab = ev.target.closest('[data-tab]');
      if (!tab) return;
      var panel = tab.closest('.side-panel-view');
      if (!panel) return;
      var name = tab.getAttribute('data-tab');
      panel.querySelectorAll('[data-tab]').forEach(function (t) {
        var on = t === tab;
        t.classList.toggle('active', on);
        if (t.getAttribute('role') === 'tab') t.setAttribute('aria-selected', String(on));
      });
      panel.querySelectorAll('[data-pane]').forEach(function (p) {
        var hide = p.getAttribute('data-pane') !== name;
        p.classList.toggle('pm-hidden', hide);
        p.setAttribute('aria-hidden', String(hide));
      });
    });
  }

  /* ================= 4. PMPillFit + wtier + one-shot panel enter ================= */
  (function pillFit() {
    var slot = slotEl(); if (!slot) return;
    var SELECT =
      '.pm-chip[data-narrow-chip],' +
      '.sh-bstatus[data-narrow],' +
      '.sh-hcount,' +
      '.sh-wtchips,' +
      '.pm-eqrow,' +
      '.pm-btnrow,' +
      '.sh-launchrow,' +
      '.sh-cfgwrap,' +
      '.sh-sesswrap,' +
      '.sh-bpedit,' +
      '.pm-segtab.fm-docktabs';
    var ROW = '.sh-name, .sh-run-h, .sh-ctr-h, .sh-chg-h, .sh-wt-h, .sh-head, .sh-banner, .sh-kvwrap, .sh-r1, .fm-changerow, .fm-openrow, .sh-launchrow, .sh-transport, .sh-ttrail';
    function overflows(el) {
      if (!el || el.getBoundingClientRect().width < 1) return false;
      return el.scrollWidth > el.clientWidth + 1;
    }
    function fitStyle(el, name, value) {
      if (el.style[name] !== value) el.style[name] = value;
    }
    function preferredWidths(elements) {
      var saved = elements.map(function (el) {
        return { width: el.style.width, flex: el.style.flex, maxWidth: el.style.maxWidth, minWidth: el.style.minWidth };
      });
      elements.forEach(function (el) {
        fitStyle(el, 'width', 'auto'); fitStyle(el, 'flex', '0 0 auto');
        fitStyle(el, 'maxWidth', 'none'); fitStyle(el, 'minWidth', '0px');
      });
      var widths = elements.map(function (el) { return Math.ceil(el.scrollWidth); });
      elements.forEach(function (el, i) {
        Object.keys(saved[i]).forEach(function (name) { fitStyle(el, name, saved[i][name]); });
      });
      return widths;
    }
    function preferredWidth(el) { return el ? preferredWidths([el])[0] : 0; }
    function bannerCrowded(st) {
      var banner = st.closest('.sh-banner');
      if (!banner || banner.getBoundingClientRect().width < 1) return false;
      if (overflows(banner)) return true;
      var title = banner.querySelector('.sh-title');
      var ico = banner.querySelector('.sh-bico');
      var gap = parseFloat(getComputedStyle(banner).columnGap || getComputedStyle(banner).gap) || 8;
      var pad = (parseFloat(getComputedStyle(banner).paddingLeft) || 0) + (parseFloat(getComputedStyle(banner).paddingRight) || 0);
      var icoW = ico ? Math.ceil(ico.getBoundingClientRect().width) : 0;
      var titleMin = 0;
      if (title) {
        var tw = getComputedStyle(title).minWidth;
        if (tw && tw.endsWith('%')) titleMin = banner.clientWidth * (parseFloat(tw) / 100);
        else titleMin = parseFloat(tw) || 0;
      }
      var titleW = Math.max(preferredWidth(title), Math.ceil(titleMin));
      var need = preferredWidth(st);
      var used = pad + icoW + titleW + gap * ((ico ? 1 : 0) + (title ? 1 : 0));
      return used + need > banner.clientWidth + 1;
    }
    function rowOverflows(el) {
      if (el.matches('.sh-bstatus[data-narrow]') && bannerCrowded(el)) return true;
      var row = el.closest(ROW);
      if (row && overflows(row)) return true;
      var sr = slot.getBoundingClientRect();
      var er = el.getBoundingClientRect();
      return er.right > sr.right + 1 || er.left < sr.left - 1;
    }
    function needsShort(el) { return overflows(el) || rowOverflows(el); }
    function needsShortSelf(el) {
      /* Measure the control itself — ignore parent toolbar row overflow
         (transport always overflows; that must not force sesspick to symbol). */
      if (overflows(el)) return true;
      var trig = el.querySelector('.pm6-tb-menu-trigger, .sh-sesspick, .sh-cfgbtn') || el;
      if (overflows(trig)) return true;
      if (el.matches('.sh-cfgwrap, .sh-sesswrap') && trig.clientWidth > 0) {
        var fit = el.getAttribute('data-fit');
        /* Abbr may ellipsize inside the pill — only drop to symbol when crushed. */
        if (fit === 'abbr' || fit === 'symbol') return trig.clientWidth < 72;
        /* Full label: escalate when intrinsic width exceeds allocation. */
        return preferredWidth(trig) > trig.clientWidth + 1;
      }
      return false;
    }
    function setFit(el, fit) {
      if (fit) { if (el.getAttribute('data-fit') !== fit) el.setAttribute('data-fit', fit); }
      else if (el.hasAttribute('data-fit')) el.removeAttribute('data-fit');
    }
    function isFittable(el) {
      if (el.matches('.pm-chip[data-narrow-chip], .sh-bstatus[data-narrow], .sh-wtchips, .pm-segtab.fm-docktabs, .sh-cfgwrap, .sh-sesswrap, .sh-launchrow, .sh-bpedit')) return true;
      if (el.matches('.sh-hcount') && el.querySelector('.hc-abbr')) return true;
      if (el.matches('.pm-eqrow, .pm-btnrow') && el.querySelector('.eq-abbr')) return true;
      return false;
    }
    function fitBpEdit(el) {
      if (el.hasAttribute('data-stack')) el.removeAttribute('data-stack');
      var gap = parseFloat(getComputedStyle(el).columnGap || getComputedStyle(el).gap) || 8;
      var kids = Array.prototype.filter.call(el.children, function (c) {
        return c.nodeType === 1 && getComputedStyle(c).display !== 'none';
      });
      var widths = preferredWidths(kids);
      var need = 0;
      for (var i = 0; i < kids.length; i++) {
        need += widths[i];
        if (i) need += gap;
      }
      if (need > el.clientWidth + 1) el.setAttribute('data-stack', '1');
      else el.removeAttribute('data-stack');
    }
    function scrubCfgTrigger(wrap) {
      var btn = wrap.querySelector('.sh-cfgbtn');
      if (!btn) return;
      fitStyle(btn, 'width', '');
      fitStyle(btn, 'minWidth', '');
      fitStyle(btn, 'maxWidth', '');
    }
    function segtabCrushed(el) {
      /* Dock-tab items are flex:1 1 0 with min-width:0: the bar's width is
         split EQUALLY, so full labels fit only when the widest item's
         natural width fits an equal share — a total-width comparison would
         miss per-item crush and let CSS ellipsize the long labels. Probe
         per item (releasing the label spans' max-width:100%, which would
         otherwise pin them to the previous crushed share) and compare the
         worst case against one share. */
      var items = el.querySelectorAll('.pm-segtab-item');
      if (!items.length || el.clientWidth < 1) return false;
      var probes = Array.prototype.slice.call(items);
      var spans = [], saved = [];
      probes.forEach(function (it) {
        Array.prototype.forEach.call(it.querySelectorAll('span'), function (s) {
          spans.push(s); saved.push(s.style.maxWidth); fitStyle(s, 'maxWidth', 'none');
        });
      });
      var widths = preferredWidths(probes);
      spans.forEach(function (s, i) { fitStyle(s, 'maxWidth', saved[i]); });
      var worst = Math.max.apply(Math, widths);
      return worst > el.clientWidth / items.length + 1;
    }
    function fitOne(el) {
      if (!isFittable(el)) return;
      /* No box (inactive view, collapsed accordion, hidden slot): every
         measurement would read 0 and rowOverflows would call that an
         overflow, trapping the pill at 'abbr'. Leave the fit alone — it is
         recomputed when the thing is next shown. */
      if (!el.getClientRects().length) return;
      if (el.matches('.pm-segtab.fm-docktabs')) {
        /* Fit ladder keyed off measurement (F3-480), never data-wtier:
           full -> abbr -> icon-only (data-fit removed). */
        setFit(el, 'full');
        if (!segtabCrushed(el)) return;
        setFit(el, 'abbr');
        if (segtabCrushed(el)) setFit(el, null);
        return;
      }
      if (el.matches('.sh-wtchips') || el.matches('.pm-eqrow') || el.matches('.pm-btnrow')) {
        setFit(el, 'full');
        if (!needsShort(el)) return;
        setFit(el, 'abbr');
        return;
      }
      if (el.matches('.sh-bpedit')) {
        fitBpEdit(el);
        return;
      }
      if (el.matches('.sh-sesswrap')) {
        setFit(el, 'full');
        if (!needsShortSelf(el)) return;
        setFit(el, 'abbr');
        if (needsShortSelf(el)) setFit(el, 'symbol');
        return;
      }
      if (el.matches('.sh-cfgwrap')) {
        scrubCfgTrigger(el);
        setFit(el, 'full');
        if (!needsShortSelf(el)) return;
        setFit(el, 'abbr');
        if (needsShortSelf(el)) setFit(el, 'symbol');
        scrubCfgTrigger(el);
        return;
      }
      if (el.matches('.sh-launchrow')) {
        setFit(el, 'full');
        if (!needsShort(el)) return;
        setFit(el, 'abbr');
        return;
      }
      if (el.matches('.sh-bstatus[data-narrow="extra"]')) {
        setFit(el, 'full');
        if (!needsShort(el)) return;
        setFit(el, 'abbr');
        return;
      }
      if (el.matches('.sh-bstatus[data-narrow="light"]') || el.matches('.sh-bstatus[data-narrow="symbol"]')) {
        setFit(el, 'full');
        if (!needsShort(el)) return;
        setFit(el, 'abbr');
        if (needsShort(el)) setFit(el, 'symbol');
        return;
      }
      if (el.matches('.sh-bstatus[data-narrow="short"]') || el.matches('.pm-chip[data-narrow-chip]') || el.matches('.sh-hcount')) {
        setFit(el, 'full');
        if (!needsShort(el)) return;
        setFit(el, 'abbr');
      }
    }
    var fittedInputs = new WeakMap(), fitFontEpoch = 0;
    function fitVisible(el) {
      return !el.closest('.side-panel-view:not(.active), [data-pane].pm-hidden') &&
        isFittable(el) && !!el.getClientRects().length;
    }
    function fitDocPrefix(slotBox) {
      var H = document.documentElement;
      return [
        H.getAttribute('data-theme'), H.getAttribute('data-o55-nier'),
        H.getAttribute('data-o55-nier-parts'), H.style.cssText,
        fitFontEpoch, window.devicePixelRatio, document.body.className, slot.className, slot.clientWidth, slotBox.width
      ].join('|');
    }
    function fitInput(el, slotBox, docKey) {
      var row = el.closest(ROW) || el.parentElement;
      var box = el.getBoundingClientRect(), cs = getComputedStyle(el);
      var view = el.closest('.side-panel-view'), pane = el.closest('[data-pane]');
      return docKey + '|' + [
        view && view.id, pane && pane.getAttribute('data-pane'),
        el.className, el.style.cssText, el.getAttribute('data-fit'), el.getAttribute('data-stack'),
        el.getAttribute('data-narrow'), el.innerHTML,
        cs.fontFamily, cs.fontSize, cs.fontWeight, cs.letterSpacing,
        el.clientWidth, el.scrollWidth, box.width, box.left - slotBox.left,
        row && row.clientWidth, row && row.scrollWidth, row && row.innerHTML
      ].join('|');
    }
    var solidFitPending = false;
    function run(scope) {
      if (!slotPageActive()) { if (document.documentElement.hasAttribute('data-o55-solid')) solidFitPending = true; return; }
      solidFitPending = false;
      var root = scope && slot.contains(scope) ? scope : slot;
      var elements = Array.prototype.filter.call(root.querySelectorAll(SELECT), fitVisible);
      if (!elements.length) return;
      var slotBox = slot.getBoundingClientRect();
      var docKey = fitDocPrefix(slotBox);
      var inputs = elements.map(function (el) { return fitInput(el, slotBox, docKey); });
      if (elements.every(function (el, i) { return fittedInputs.get(el) === inputs[i]; })) return;
      /* Preserve the original sequential dependencies and the complete second pass. All writes and reads below
         finish in this callback, before the pane's first paint; fitting never defers a newly shown label. */
      elements.forEach(function (w) {
        if (w.matches('.sh-cfgwrap')) { scrubCfgTrigger(w); setFit(w, 'full'); }
      });
      elements.forEach(fitOne);
      elements.filter(function (el) { return el.matches('.sh-launchrow'); }).forEach(fitOne);
      elements.filter(function (el) { return el.matches('.sh-cfgwrap, .sh-sesswrap, .sh-bpedit'); }).forEach(fitOne);
      slotBox = slot.getBoundingClientRect();
      docKey = fitDocPrefix(slotBox);
      elements.forEach(function (el) { fittedInputs.set(el, fitInput(el, slotBox, docKey)); });
    }
    if (document.fonts && document.fonts.addEventListener) {
      document.fonts.addEventListener('loadingdone', function () { fitFontEpoch++; schedule(); });
    }
    var scheduled = null, scheduledAfter = false, pendingScope = null;
    function slotPageActive() {
      if (document.documentElement.hasAttribute('data-o55-solid') || slot.classList.contains('hidden')) return false;
      var page = slot.closest && slot.closest('.primary-content > .page');
      return !page || page.classList.contains('active');
    }
    function flushSolidFit() { if (solidFitPending && !document.documentElement.hasAttribute('data-o55-solid')) { solidFitPending = false; schedule(); } }
    window.addEventListener('o55:solid-off', flushSolidFit);
    window.addEventListener('o55:onboarding-gone', flushSolidFit);
    function flushFit() {
      scheduled = null; scheduledAfter = false;
      var target = pendingScope;
      pendingScope = null;
      run(target === slot ? null : target);
    }
    function schedule(scope) {
      /* A hidden Home/side-panel fitter must not respond to Settings or other
         pages.  Its measurement ladder deliberately forces layout several
         times per control and used to steal the Settings animation frames. */
      if (!slotPageActive()) { if (document.documentElement.hasAttribute('data-o55-solid')) solidFitPending = true; return; }
      if (scope && slot.contains(scope)) {
        if (!pendingScope) pendingScope = scope;
        else if (pendingScope !== scope) pendingScope = slot;
      } else {
        pendingScope = slot;
      }
      if (typeof window.PM_AFTER_LAYOUT === 'function') {
        if (!scheduledAfter) { scheduledAfter = true; window.PM_AFTER_LAYOUT(flushFit); }
        return;
      }
      if (scheduled) cancelAnimationFrame(scheduled);
      scheduled = requestAnimationFrame(flushFit);
    }
    window.PMPillFit = schedule;
    var wtierLast = '';
    function wtier() {
      var w = slot.getBoundingClientRect().width;
      var t = w < 250 ? 'min' : (w <= 400 ? 'mid' : 'wide');
      if (t === wtierLast) return;          /* only write on a real band CHANGE */
      wtierLast = t;
      slot.setAttribute('data-wtier', t);
    }
    var resizePending = false;
    function onSlotResize() {
      /* The fit ladder forces a sync layout per candidate and per rung, and
         a drag fires this observer every frame — the single biggest slice of
         the left-panel drag cost. Defer it to dragend. The data-wtier
         attribute stays live: one attribute write, and the panel would look
         wrong without it. */
      if (document.body.classList.contains('pm-resizing')) { resizePending = true; wtier(); return; }
      wtier(); requestAnimationFrame(function () { schedule(); });
    }
    if (window.ResizeObserver) new ResizeObserver(onSlotResize).observe(slot);
    if (window.PM_ON_DRAGEND) window.PM_ON_DRAGEND(function () {
      if (!resizePending) return;
      resizePending = false;
      wtier(); schedule();
    });
    document.addEventListener('click', function (ev) {
      var control = ev.target && ev.target.closest && ev.target.closest('.pm-segtab-item, [data-tab]');
      if (!control || !slot.contains(control)) return;
      schedule(control.closest('.side-panel-view') || control);
    });
    wtier();
    schedule();
    /* one-shot panel enter + refit on switch (F3-480: never animate .active itself) */
    var views = slot.querySelectorAll('.side-panel-view');
    views.forEach(function (v) {
      new MutationObserver(function () {
        if (v.classList.contains('active') && !v._pmCozeEntered) {
          v._pmCozeEntered = true;
          if (!reduce()) {
            v.classList.add('pm-panel-enter');
            window.PM7_MOTION_FINISH(v, 'animation', 'railPanelIn', function () { v.classList.remove('pm-panel-enter'); });
          }
          schedule(v);
        } else if (!v.classList.contains('active')) {
          v._pmCozeEntered = false;
        }
      }).observe(v, { attributes: true, attributeFilter: ['class'] });
    });
  })();

  /* ================= 5. panel page behaviors ================= */
  function wireSearch() {
    var panel = byId('panel-search'); if (!panel) return;
    var t = byId('shIdxToggle'), p = byId('shIdxPanel');
    if (t && p) t.addEventListener('click', function () {
      var open = p.classList.toggle('open');
      t.classList.toggle('open', open);
      t.setAttribute('aria-expanded', String(open));
      p.setAttribute('aria-hidden', String(!open));
    });
    panel.querySelectorAll('.sh-fileh .sh-fp[data-demo-action]').forEach(function (sp) {
      sp.addEventListener('click', function (ev) { ev.stopPropagation(); });
    });
    function setAll(open) {
      panel.querySelectorAll('[data-pane="find"] .sh-file[data-acc]').forEach(function (f) {
        f.classList.toggle('open', open);
        var h = f.querySelector('[data-collapse]');
        if (h) h.setAttribute('aria-expanded', String(open));
      });
    }
    var c = byId('shResCollapse'), x = byId('shResExpand');
    if (c) c.addEventListener('click', function () { setAll(false); });
    if (x) x.addEventListener('click', function () { setAll(true); });
    var qF = panel.querySelector('[data-pane="find"] .pm-input input');
    var qR = panel.querySelector('[data-pane="replace"] .pm-input input');
    if (qF && qR) {
      qF.addEventListener('input', function () { qR.value = qF.value; });
      qR.addEventListener('input', function () { qF.value = qR.value; });
    }
    var fF = panel.querySelectorAll('[data-pane="find"] .sh-flags .sh-flag');
    var fR = panel.querySelectorAll('[data-pane="replace"] .sh-flags .sh-flag');
    function pair(a, b) {
      a.forEach(function (fa, i) {
        fa.addEventListener('click', function () {
          var tw = b[i]; if (!tw) return;
          var on = fa.classList.contains('on');
          tw.classList.toggle('on', on);
          tw.setAttribute('aria-pressed', String(on));
        });
      });
    }
    pair(fF, fR); pair(fR, fF);
    function mirrorScope(src, dst) {
      if (!src || !dst) return;
      src.addEventListener('pm-menu-pick', function (ev) {
        var it = ev.detail && ev.detail.item; if (!it) return;
        var v = it.getAttribute('data-value');
        dst.querySelectorAll('.pm6-tb-menu-item').forEach(function (x) { x.classList.toggle('is-selected', x.getAttribute('data-value') === v); });
        var wrap = dst.closest('.pm6-tb-menu-wrap');
        var lab = wrap && wrap.querySelector('.pm6-tb-menu-label');
        if (lab) lab.textContent = it.getAttribute('data-label') || it.textContent.trim();
      });
    }
    mirrorScope(byId('shScopeMenu'), byId('shReplScopeMenu'));
    mirrorScope(byId('shReplScopeMenu'), byId('shScopeMenu'));
    var ft = byId('shFilterToggle'), fp = byId('shFilterPanel');
    if (ft && fp) {
      ft.addEventListener('click', function () {
        var open = fp.classList.toggle('open');
        ft.classList.toggle('open', open);
        ft.setAttribute('aria-expanded', String(open));
        fp.setAttribute('aria-hidden', String(!open));
      });
      var inc = byId('shGlobInc'), exc = byId('shGlobExc'), ign = byId('shIgnoreToggle');
      var chips = panel.querySelectorAll('.js-filterchip');
      function upd() {
        var on = (inc && inc.value.trim() !== '') || (exc && exc.value.trim() !== '') || (ign && !ign.classList.contains('on'));
        chips.forEach(function (ch) { ch.style.display = on ? '' : 'none'; });
      }
      [inc, exc].forEach(function (el) { if (el) el.addEventListener('input', upd); });
      if (ign) ign.addEventListener('click', function () {
        ign.classList.toggle('on');
        ign.setAttribute('aria-pressed', String(ign.classList.contains('on')));
        upd();
      });
    }
    var dot = byId('shIdxDot'), label = byId('shIdxLabel');
    var strip = byId('shIdxState'), stext = byId('shIdxStateText'), sdot = byId('shIdxStateDot');
    var bCancel = byId('shIdxCancel'), bRefresh = byId('shIdxRefresh');
    if (dot && label && strip && stext && sdot) {
      var timers = [];
      function clearT() { timers.forEach(clearTimeout); timers = []; }
      function setIdxLabel(full, abbr) {
        var f = label.querySelector('.sh-idxfull');
        var a = label.querySelector('.sh-idxabbr');
        if (f && a) { f.textContent = full; a.textContent = abbr; }
        else label.textContent = full;
      }
      function state(name) {
        var toggle = byId('shIdxToggle');
        if (name === 'building') {
          dot.className = 'dot dot-run'; setIdxLabel('Indexing · 42%', '42%');
          sdot.className = 'dot dot-run'; stext.textContent = 'building search index — 42% (539 / 1,284 docs)';
          strip.hidden = false; if (bCancel) bCancel.hidden = false; if (bRefresh) bRefresh.hidden = true;
          if (toggle) toggle.setAttribute('title', 'Indexing · 42%');
        } else if (name === 'stale') {
          dot.className = 'dot dot-warn'; setIdxLabel('Stale · abc12ef', 'stale');
          sdot.className = 'dot dot-warn'; stext.textContent = 'stale — changes since abc12ef';
          strip.hidden = false; if (bCancel) bCancel.hidden = true; if (bRefresh) bRefresh.hidden = false;
          if (toggle) toggle.setAttribute('title', 'Stale · abc12ef');
        } else {
          dot.className = 'dot dot-ok'; setIdxLabel('Indexed · 1,284', '1,284');
          strip.hidden = true;
          if (toggle) toggle.setAttribute('title', 'Indexed · 1,284');
        }
        if (typeof window.PMPillFit === 'function') window.PMPillFit(toggle || label);
      }
      panel.addEventListener('click', function (ev) {
        var b = ev.target.closest('[data-demo-action="cmd.search.rebuild_index"]');
        if (!b) return;
        clearT();
        state('building');
        timers.push(setTimeout(function () { state('stale'); }, 1600));
        timers.push(setTimeout(function () { state('ok'); }, 3200));
      });
      if (bCancel) bCancel.addEventListener('click', function () {
        clearT();
        state('stale');
        timers.push(setTimeout(function () { state('ok'); }, 2200));
      });
    }
  }
  function wireSource() {
    var chips = document.querySelector('#panel-source .sh-wtchips');
    if (!chips) return;
    chips.addEventListener('click', function (ev) {
      var btn = ev.target.closest('.pm-chipbtn');
      if (!btn) return;
      chips.querySelectorAll('.pm-chipbtn').forEach(function (c) { c.classList.toggle('active', c === btn); });
      var f = btn.getAttribute('data-wtf') || 'all';
      document.querySelectorAll('#panel-source .sh-wt[data-owner]').forEach(function (wt) {
        wt.classList.toggle('pm-hidden', f !== 'all' && wt.getAttribute('data-owner') !== f);
      });
    });
  }
  function wireArtifacts() {
    var panel = byId('panel-artifacts');
    if (!panel) return;
    panel.addEventListener('click', function (ev) {
      var tab = ev.target.closest('.pm-segtab-item[data-tab]');
      if (!tab) return;
      var f = tab.getAttribute('data-tab');
      panel.querySelectorAll('.sh-card[data-fam]').forEach(function (c) {
        c.classList.toggle('pm-hidden', f !== 'all' && c.getAttribute('data-fam') !== f);
      });
    });
    var scroll = panel.querySelector('.sh-scroll');
    var anchor = scroll ? scroll.querySelector('.pm-empty') : null;
    var menu = panel.querySelector('#shArtSort');
    if (scroll && anchor && menu) {
      function ts(c) { var p = (c.getAttribute('data-ts') || '0:0:0').split(':'); return (+p[0]) * 3600 + (+p[1]) * 60 + (+p[2]); }
      var FAM = { web: 0, browser: 1, evidence: 2 };
      menu.addEventListener('click', function (ev) {
        var it = ev.target.closest('.pm6-tb-menu-item');
        if (!it) return;
        var mode = it.getAttribute('data-value');
        var cards = Array.prototype.slice.call(scroll.querySelectorAll(':scope > .sh-card'));
        cards.sort(function (a, b) {
          if (mode === 'old') return ts(a) - ts(b);
          if (mode === 'fam') { var d = (FAM[a.getAttribute('data-fam')] !== undefined ? FAM[a.getAttribute('data-fam')] : 9) - (FAM[b.getAttribute('data-fam')] !== undefined ? FAM[b.getAttribute('data-fam')] : 9); if (d) return d; }
          return ts(b) - ts(a);
        });
        cards.forEach(function (c) { scroll.insertBefore(c, anchor); });
      });
    }
  }
  function wireSegInk() {
    document.querySelectorAll('.side-panel-view .pm-segtab').forEach(function (st) {
      if (st.dataset.segInkWired === '1') return;
      /* Files owns #fmTabInk via fmInk() + liquid attach — leave it alone */
      if (st.querySelector('#fmTabInk')) { st.dataset.segInkWired = '1'; return; }
      var ink = st.querySelector('.pm-segtab-ink');
      if (!ink) {
        ink = document.createElement('span');
        ink.className = 'pm-segtab-ink';
        ink.setAttribute('aria-hidden', 'true');
        st.insertBefore(ink, st.firstChild);
      }
      st.dataset.segInkWired = '1';
      var ctl = window.PM6_LIQUID_INK && window.PM6_LIQUID_INK.attach({
        strip: st,
        ink: ink,
        axis: 'h',
        getActive: function () { return st.querySelector('.pm-segtab-item.active'); }
      });
      function moveInk(animate) {
        /* Match Files fmInk: liquid spring/glass morph via resync(animate).
           Skip measuring while the strip has no layout (inactive panel). */
        if (!st.offsetWidth) return;
        if (ctl) ctl.resync(!!animate);
        else {
          var act = st.querySelector('.pm-segtab-item.active');
          if (!act) { ink.style.width = '0px'; ink.style.height = '0px'; return; }
          ink.style.width = act.offsetWidth + 'px';
          ink.style.height = act.offsetHeight + 'px';
          ink.style.transform = 'translate3d(' + act.offsetLeft + 'px,' + act.offsetTop + 'px,0)';
        }
      }
      st.addEventListener('click', function () { requestAnimationFrame(function () { moveInk(true); }); });
      window.addEventListener('resize', function () { moveInk(false); });
      if (window.ResizeObserver) new ResizeObserver(function () { moveInk(false); }).observe(st);
      var inkSlot = typeof slotEl === 'function' ? slotEl() : document.getElementById('sidePanelSlot');
      if (inkSlot) inkSlot.addEventListener('transitionend', function (e) { if (e.propertyName === 'width') moveInk(false); });
      requestAnimationFrame(function () { moveInk(false); });
    });
  }
  /* The live counters on the Artifacts and Tests shelves keep counting, but write only while their row is drawn. A
     shelf that is not open has no box, and the write into it still restyled the page once a second each, woke the
     page's DOM watchers and drew a frame at rest (lane A, 2026-11-10: 2 of the 35-55 main frames a second at rest on
     Home and Settings). The row's ResizeObserver hears it get a box again and writes the count before that frame is
     painted, so a counter never shows a stale value. It starts unshown: the observer reports a row that is drawn at
     once and stays silent for one that is not. */
  function liveCounter(el, n) {
    var row = el.closest('div') || el.parentElement, shown = false, stale = true;
    function put() { stale = false; var v = n.toFixed(1) + 's'; if (el.textContent !== v) el.textContent = v; }
    if (window.ResizeObserver && row) {
      new ResizeObserver(function (en) {
        var r = en[en.length - 1].contentRect;
        shown = r.width > 0 || r.height > 0;
        if (shown && stale) put();
      }).observe(row);
    } else shown = true;
    setInterval(function () { if (document.hidden) return; n += 1; if (shown) put(); else stale = true; }, 1000);
  }
  function wireTickers() {
    var art = byId('artLiveElapsed');
    if (art) liveCounter(art, 18);
    var tst = byId('tstLiveElapsed');
    if (tst) liveCounter(tst, 41);
  }

  /* ================= 6. File Manager machinery ================= */
  function wireFiles() {
    var panel = byId('panel-files');
    if (!panel) return;
    var tree = byId('fmTree');
    var ctx = byId('fileContextMenu');
    if (!tree || !ctx) return;
    var ctxTarget = null;
    function rowOf(el) { return el && el.closest ? el.closest('.fm-row, .fm-changerow, .fm-openrow') : null; }
    /* the row File actions acts on: every file row carries its own full path in data-path (the tree's rows, and the
       Changed, Open editors and Recent rows: FO-103), so no row is named by its visible text, which the rail skin cuts in
       the middle to fit, nor by a bare file name, which two files can share. A row without one is named only by the file
       in its demo arg ('cmd.file.open -> image.rs (note)', the note dropped), which the Home shim looks up in the index. */
    function rowInfo(r) {
      var p = r.getAttribute('data-path') || '';
      var m = p ? null : /->\s*(.+?)(?:\s+\(.*\))?\s*$/.exec(r.getAttribute('data-demo-arg') || '');
      return { el: r, path: p, name: m ? m[1] : '', folder: r.getAttribute('data-kind') === 'folder' };
    }
    /* File actions for a row, by the pointer (focus stays on the row) or by a key (focus moves to the first enabled item);
       either way it gives the focus back to the row when it closes holding it (FO-93). This is the one place the row is
       known: pm-ctx-open carries it, for every input, to whatever else acts on the menu's commands (FO-93b: the Home
       shim's Open items, Copy path, Open with, Reveal in terminal). */
    function openFor(r, x, y, byKey) {
      ctxTarget = r;
      var paste = byId('fmCtxPaste');
      if (paste) paste.setAttribute('aria-disabled', r.getAttribute('data-kind') === 'folder' ? 'false' : 'true');
      ctx.dispatchEvent(new CustomEvent('pm-ctx-open', { detail: rowInfo(r) }));
      PMMenu.openAt(ctx, x, y, { returnTo: r, focus: byKey });
    }
    panel.addEventListener('contextmenu', function (ev) {
      var r = rowOf(ev.target);
      if (!r) return;
      ev.preventDefault();
      openFor(r, ev.clientX, ev.clientY, false);
    });
    panel.addEventListener('keydown', function (ev) {
      if (ev.key !== 'F10' && ev.key !== 'ContextMenu') return;
      var r = rowOf(ev.target);
      if (!r) return;
      if (ev.key === 'F10' && !ev.shiftKey) return;
      ev.preventDefault();
      var rc = r.getBoundingClientRect();
      openFor(r, rc.left + 16, rc.bottom, true);
    });
    /* a key's own contextmenu (Windows sends one on the Menu key's keyup, at the item now holding the focus) and a
       right press inside the menu raise no browser menu over it */
    ctx.addEventListener('contextmenu', function (ev) { ev.preventDefault(); });
    var rows = Array.prototype.slice.call(tree.querySelectorAll('.fm-row[data-path]'));
    var selected = new Set();
    var lastIdx = -1;
    var selBar = byId('fmSelBar'), selCount = byId('fmSelCount');
    function paintSel() {
      rows.forEach(function (r, i) { var on = selected.has(r); r.classList.toggle('selected', on); r.setAttribute('aria-selected', String(on)); r.dataset.idx = i; });
      if (selCount) selCount.textContent = selected.size;
      if (selBar) selBar.classList.toggle('show', selected.size > 1);
      var chip = byId('fmSelChip'), chipN = byId('fmSelChipN');
      if (chip) { chip.style.display = selected.size > 0 ? '' : 'none'; if (chipN) chipN.textContent = selected.size; }
      if (window.__fmToolbarFit) window.__fmToolbarFit();
      if (window.__fmUpdateHint) window.__fmUpdateHint();
    }
    function clearSel() { selected.clear(); paintSel(); }
    var selClear = byId('fmSelClear');
    if (selClear) selClear.addEventListener('click', clearSel);
    var selChip = byId('fmSelChip');
    if (selChip) selChip.addEventListener('click', clearSel);
    tree.addEventListener('click', function (ev) {
      if (ev.target.closest('.fm-quick') || ev.target.closest('[data-collapse]')) return;
      var r = rowOf(ev.target);
      if (!r || !r.getAttribute('data-path')) return;
      var i = rows.indexOf(r);
      if (ev.shiftKey && lastIdx >= 0) {
        var lo = Math.min(i, lastIdx), hi = Math.max(i, lastIdx);
        for (var k = lo; k <= hi; k++) if (rows[k].offsetParent !== null) selected.add(rows[k]);
      } else if (ev.metaKey || ev.ctrlKey) {
        if (selected.has(r)) selected.delete(r); else selected.add(r);
        lastIdx = i;
      } else {
        selected.clear(); selected.add(r); lastIdx = i;
      }
      paintSel();
    });
    tree.querySelectorAll('.fm-row[data-git]').forEach(function (r) {
      var g = r.getAttribute('data-git');
      if (g === 'M') r.classList.add('M');
      else if (g === 'A') r.classList.add('A');
      else if (g === 'D') r.classList.add('D');
      else if (g === 'C') r.classList.add('C');
      else if (g === '?' || g === 'Q') r.classList.add('Q');
    });
    (function folderInherit() {
      var RANK = { C: 4, Q: 3, '?': 3, A: 3, M: 2, D: 1 };
      var CLS = ['M', 'A', 'Q', 'D', 'C'];
      function statusOf(node) {
        var row = node.querySelector(':scope > .fm-row');
        var g = row ? row.getAttribute('data-git') : null;
        var best = g ? (RANK[g] || 0) : 0;
        node.querySelectorAll(':scope > .fm-children > .fm-node').forEach(function (ch) {
          if (ch.classList.contains('fm-folder')) best = Math.max(best, statusOf(ch));
          else { var cg = (ch.querySelector(':scope > .fm-row') || {}).getAttribute ? ch.querySelector(':scope > .fm-row').getAttribute('data-git') : null; best = Math.max(best, cg ? (RANK[cg] || 0) : 0); }
        });
        return best;
      }
      tree.querySelectorAll('.fm-folder').forEach(function (n) {
        var row = n.querySelector(':scope > .fm-row'); if (!row) return;
        CLS.forEach(function (c) { row.classList.remove(c); });
        var s = statusOf(n);
        if (s === 4) row.classList.add('C');
        else if (s === 3) row.classList.add('A');
        else if (s === 2) row.classList.add('M');
        else if (s === 1) row.classList.add('D');
      });
    })();
    (function buildTrails() {
      function btn(ico, title, action, arg) {
        return '<button class="pm-minibtn" title="' + title + '" aria-label="' + title + '" data-demo-action="' + action + '" data-demo-arg="' + arg + '"><i data-ico="' + ico + '" class="pm-ico sm"></i></button>';
      }
      tree.querySelectorAll('.fm-row').forEach(function (r) {
        r.querySelectorAll('.fm-quick').forEach(function (q) { q.remove(); });
        r.querySelectorAll(':scope > .fm-trail').forEach(function (t) { t.remove(); });
        var trail = document.createElement('span'); trail.className = 'fm-trail';
        var markers = document.createElement('span'); markers.className = 'fm-markers';
        var c = r.querySelector('.fm-count'); if (c) markers.appendChild(c);
        var b = r.querySelector('.fm-gitbadge'); if (b) markers.appendChild(b);
        trail.appendChild(markers);
        var quick = document.createElement('span'); quick.className = 'fm-quick';
        var path = r.getAttribute('data-path') || r.getAttribute('data-name') || '';
        var kind = r.getAttribute('data-kind');
        var q = '';
        if (kind === 'folder') {
          q = btn('filePlus', 'New file here', 'cmd.file.new_file', 'cmd.file.new_file -> parent ' + path) +
              btn('folderPlus', 'New folder here', 'cmd.file.new_folder', 'cmd.file.new_folder -> parent ' + path) +
              btn('terminal', 'Open in terminal', 'cmd.terminal.show', 'cmd.terminal.show -> cwd ' + path);
        } else if (r.getAttribute('data-git')) {
          q = btn('plus', 'Stage changes', 'cmd.git.stage_hunks', 'cmd.git.stage_hunks -> ' + path) +
              btn('diff', 'Open diff', 'cmd.git.diff_open', 'cmd.git.diff_open -> ' + path) +
              btn('x', 'Discard changes', 'cmd.git.discard_hunks', 'cmd.git.discard_hunks -> ' + path + ' (confirm)');
        } else if (r.getAttribute('data-readonly') === '1') {
          q = btn('arrowDn', 'Save local copy', 'cmd.file.save_local_copy', 'cmd.file.save_local_copy -> ' + path);
        } else {
          q = btn('chat', 'Add to chat', 'cmd.chat.add_file_reference', 'cmd.chat.add_file_reference -> ' + path) +
              btn('copy', 'Copy relative path', 'cmd.file.copy_path', 'cmd.file.copy_path -> ' + path + ' (relative)') +
              btn('terminal', 'Open in terminal', 'cmd.terminal.show', 'cmd.terminal.show -> ' + path);
        }
        quick.innerHTML = q;
        trail.appendChild(quick);
        r.appendChild(trail);
      });
      window.PMCozeHydrate(tree);
    })();
    function folderTipOf(row, open) {
      var name = row.getAttribute('data-name') || row.getAttribute('data-path') || '';
      var t = [name ? (name + ' (folder)') : 'Folder', open ? 'expanded' : 'collapsed'];
      if (row.getAttribute('data-ignored') === '1') t.push('ignored by .gitignore');
      return t.join(' · ');
    }
    var fmHintDirty = false;
    function updateToolbarHint() {
      if (document.documentElement.hasAttribute('data-o55-solid')) { fmHintDirty = true; return; }
      var hc = byId('fmHintCount'); if (!hc) return;
      var vis = tree.querySelectorAll('.fm-row[data-path]');
      var n = 0; vis.forEach(function (r) { if (r.offsetParent !== null) n++; });
      hc.textContent = selected.size > 0 ? selected.size : n;
      var hint = byId('fmToolbarHint');
      if (hint) hint.setAttribute('title', selected.size > 0 ? (selected.size + ' selected') : (n + ' items in view'));
    }
    function flushFmHint() { if (fmHintDirty && !document.documentElement.hasAttribute('data-o55-solid')) { fmHintDirty = false; updateToolbarHint(); } }
    window.addEventListener('o55:solid-off', flushFmHint);
    window.addEventListener('o55:onboarding-gone', flushFmHint);
    window.__fmUpdateHint = updateToolbarHint;
    (function tooltips() {
      var KIND = { rs: 'Rust source', ts: 'TypeScript', tsx: 'TypeScript (JSX)', js: 'JavaScript', jsx: 'JavaScript (JSX)', svelte: 'Svelte component', sql: 'SQL', toml: 'TOML config', yml: 'YAML', yaml: 'YAML', xml: 'XML', md: 'Markdown', docker: 'Docker file', generic: 'File', folder: 'Folder' };
      var GIT = { M: 'Modified (uncommitted)', A: 'Added (uncommitted)', Q: 'Untracked', '?': 'Untracked', D: 'Deleted', C: 'Conflict' };
      tree.querySelectorAll('.fm-row').forEach(function (r) {
        var name = r.getAttribute('data-name') || r.getAttribute('data-path') || '';
        var t = [];
        if (r.getAttribute('data-kind') === 'folder' && r.hasAttribute('data-collapse')) {
          r.setAttribute('title', folderTipOf(r, r.closest('.fm-node').classList.contains('open')));
        } else {
          if (name) t.push(name);
          var k = r.getAttribute('data-kind'); if (KIND[k]) t.push(KIND[k]);
          var g = r.getAttribute('data-git'); if (g && GIT[g]) t.push(GIT[g]);
          if (r.getAttribute('data-ignored') === '1') t.push('ignored by .gitignore');
          if (r.getAttribute('data-readonly') === '1') t.push('read-only');
        }
        if (t.length) r.setAttribute('title', t.join(' · '));
        var fi = r.querySelector('.fm-ficon'); if (fi) { var kk = r.getAttribute('data-kind'); fi.setAttribute('title', KIND[kk] || 'File'); }
      });
      updateToolbarHint();
    })();
    (function toolbarText() {
      var tb = byId('fmToolbar'); if (!tb) return;
      var chip = byId('fmSelChip');
      var chipLbl = chip ? chip.querySelector('.fm-selchip-lbl') : null;
      /* The labelled width is intrinsic (content/font/theme), not a function of the available width.
         Probing it by toggling the class and reading scrollWidth on every observer delivery forced a
         layout per rail-drag frame. Measure it once (an overflowing scrollWidth IS the intrinsic
         width), then decide from the cached value against the current width. */
      var fitCache = { key: null, labelled: 0 };
      function applyFit(labelled, avail) {
        tb.classList.toggle('txt', labelled <= avail);
        if (chip && chipLbl && chip.style.display !== 'none') chipLbl.style.display = labelled > avail ? 'none' : '';
      }
      function fit() {
        var avail = tb.clientWidth + 1;
        var key = tb.textContent + '|' + document.documentElement.getAttribute('data-theme') + '|' + (document.fonts ? document.fonts.status : '');
        if (fitCache.key === key && fitCache.labelled > 0) { applyFit(fitCache.labelled, avail); return; }
        if (chipLbl) chipLbl.style.display = '';
        tb.classList.add('txt');
        var sw = tb.scrollWidth;
        if (sw > tb.clientWidth) fitCache = { key: key, labelled: sw };
        applyFit(sw, avail);
      }
      fit();
      if ('ResizeObserver' in window) new ResizeObserver(fit).observe(tb);
      window.addEventListener('resize', fit);
      window.__fmToolbarFit = fit;
    })();
    (function fmInk() {
      var segtab = panel.querySelector('.pm-segtab');
      var ink = byId('fmTabInk');
      if (!segtab || !ink) return;
      var ctl = window.PM6_LIQUID_INK && window.PM6_LIQUID_INK.attach({
        strip: segtab,
        ink: ink,
        axis: 'h',
        getActive: function () { return segtab.querySelector('.pm-segtab-item.active'); }
      });
      function moveInk(animate) {
        if (ctl) ctl.resync(!!animate);
        else {
          var act = segtab.querySelector('.pm-segtab-item.active');
          if (!act) { ink.style.width = '0px'; ink.style.height = '0px'; return; }
          ink.style.width = act.offsetWidth + 'px';
          ink.style.height = act.offsetHeight + 'px';
          ink.style.transform = 'translate3d(' + act.offsetLeft + 'px,' + act.offsetTop + 'px,0)';
        }
      }
      segtab.addEventListener('click', function () { requestAnimationFrame(function () { moveInk(true); }); });
      window.addEventListener('resize', function () { moveInk(false); });
      if ('ResizeObserver' in window) new ResizeObserver(function () { moveInk(false); }).observe(segtab);
      var inkSlot = slotEl();
      if (inkSlot) inkSlot.addEventListener('transitionend', function (e) { if (e.propertyName === 'width') moveInk(false); });
      requestAnimationFrame(function () { moveInk(false); });
    })();
    (function collapseAnim() {
      function kidsOf(node) { return node.querySelector(':scope > .fm-children'); }
      tree.querySelectorAll('.fm-node[data-acc]').forEach(function (n) { n.removeAttribute('data-acc'); });
      function animate(node, open) {
        var c = kidsOf(node); if (!c) return;
        var row = node.querySelector(':scope > .fm-row');
        var st = node._fm || (node._fm = {});
        if (st.timer) { clearTimeout(st.timer); st.timer = null; }
        if (st.onEnd) { c.removeEventListener('transitionend', st.onEnd); st.onEnd = null; }
        if (row) {
          row.setAttribute('aria-expanded', String(open));
          if (row.getAttribute('data-kind') === 'folder') row.setAttribute('title', folderTipOf(row, open));
        }
        if (reduce()) { c.style.maxHeight = ''; c.style.opacity = ''; node.classList.toggle('open', open); return; }
        if (open) {
          var wasOpen = node.classList.contains('open');
          var fromH = wasOpen ? c.getBoundingClientRect().height : 0;
          var fromO = wasOpen ? (parseFloat(getComputedStyle(c).opacity) || 1) : 0.001;
          node.classList.add('open');
          c.style.transition = 'none'; c.style.maxHeight = fromH + 'px'; c.style.opacity = String(Math.max(0.001, fromO));
          void c.offsetHeight;
          c.style.transition = ''; c.style.maxHeight = c.scrollHeight + 'px'; c.style.opacity = '1';
        } else {
          c.style.transition = 'none'; c.style.maxHeight = c.scrollHeight + 'px'; c.style.opacity = '1';
          void c.offsetHeight;
          c.style.transition = ''; c.style.maxHeight = '0px'; c.style.opacity = '0';
        }
        st.onEnd = function (e) { if (e.propertyName !== 'max-height') return; finish(); };
        c.addEventListener('transitionend', st.onEnd);
        st.timer = setTimeout(finish, 340);
        function finish() {
          if (st.timer) { clearTimeout(st.timer); st.timer = null; }
          if (st.onEnd) { c.removeEventListener('transitionend', st.onEnd); st.onEnd = null; }
          if (open) { c.style.maxHeight = 'none'; c.style.opacity = ''; }
          else { node.classList.remove('open'); c.style.maxHeight = ''; c.style.opacity = ''; }
        }
      }
      window.__fmAnimate = animate;
      tree.querySelectorAll('.fm-folder').forEach(function (n) {
        var c = kidsOf(n); if (!c) return;
        if (n.classList.contains('open')) { c.style.maxHeight = 'none'; c.style.opacity = ''; }
      });
      (function revealActive() {
        var cur = tree.querySelector('.fm-row.active-file'); if (!cur) return;
        var n = cur.closest('.fm-node');
        while (n) {
          if (n.classList.contains('fm-folder') && !n.classList.contains('open')) {
            n.classList.add('open');
            var c = kidsOf(n); if (c) { c.style.maxHeight = 'none'; c.style.opacity = ''; }
            var row = n.querySelector(':scope > .fm-row');
            if (row) { row.setAttribute('aria-expanded', 'true'); row.setAttribute('title', folderTipOf(row, true)); }
          }
          n = n.parentElement ? n.parentElement.closest('.fm-node') : null;
        }
      })();
      tree.addEventListener('click', function (ev) {
        if (ev.target.closest('button, a, .pm6-tb-menu-trigger, .pm-minibtn, .fm-quick')) return;
        var head = ev.target.closest('[data-collapse]'); if (!head) return;
        var node = head.closest('.fm-folder'); if (!node) return;
        animate(node, !node.classList.contains('open'));
        if (window.__fmRefreshCollapse) window.__fmRefreshCollapse();
      });
    })();
    (function treeKeyboard() {
      tree.setAttribute('role', 'tree');
      tree.setAttribute('aria-label', 'Project files');
      tree.querySelectorAll('.fm-row').forEach(function (r) {
        var depth = 0, p = r.closest('.fm-node');
        while (p) { p = p.parentElement ? p.parentElement.closest('.fm-node') : null; if (p) depth++; }
        r.setAttribute('aria-level', String(depth + 1));
        if (!r.hasAttribute('aria-selected')) r.setAttribute('aria-selected', 'false');
      });
      var allRows = Array.prototype.slice.call(tree.querySelectorAll('.fm-row'));
      function visRows() { return allRows.filter(function (r) { return r.offsetParent !== null; }); }
      function nameOf(r) {
        var nm = (r.getAttribute('data-name') || r.getAttribute('data-path') || '').toLowerCase();
        return r.getAttribute('data-name') ? nm : nm.split('/').pop();
      }
      var taBuf = '', taTimer = null;
      tree.addEventListener('keydown', function (ev) {
        var r = ev.target && ev.target.closest ? ev.target.closest('.fm-row') : null;
        if (!r || ev.metaKey || ev.ctrlKey || ev.altKey) return;
        var node = r.closest('.fm-node');
        var isFolder = r.getAttribute('data-kind') === 'folder' && r.hasAttribute('data-collapse');
        if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
          ev.preventDefault();
          var v = visRows(), i = v.indexOf(r);
          var nx = v[i + (ev.key === 'ArrowDown' ? 1 : -1)];
          if (nx) nx.focus();
        } else if (ev.key === 'ArrowRight') {
          ev.preventDefault();
          if (isFolder && !node.classList.contains('open')) { window.__fmAnimate(node, true); if (window.__fmRefreshCollapse) window.__fmRefreshCollapse(); }
          else if (isFolder) { var first = node.querySelector(':scope > .fm-children .fm-row'); if (first && first.offsetParent !== null) first.focus(); }
        } else if (ev.key === 'ArrowLeft') {
          ev.preventDefault();
          if (isFolder && node.classList.contains('open')) { window.__fmAnimate(node, false); if (window.__fmRefreshCollapse) window.__fmRefreshCollapse(); }
          else { var pn = node.parentElement ? node.parentElement.closest('.fm-node') : null; var pr = pn ? pn.querySelector(':scope > .fm-row') : null; if (pr) pr.focus(); }
        } else if (ev.key === 'Enter' || ev.key === ' ') {
          ev.preventDefault();
          if (isFolder) { window.__fmAnimate(node, !node.classList.contains('open')); if (window.__fmRefreshCollapse) window.__fmRefreshCollapse(); }
          else r.click();
        } else if (ev.key.length === 1 && /\S/.test(ev.key)) {
          taBuf += ev.key.toLowerCase();
          if (taTimer) clearTimeout(taTimer);
          taTimer = setTimeout(function () { taBuf = ''; }, 700);
          var vv = visRows(), ii = Math.max(0, vv.indexOf(r));
          for (var k = 1; k <= vv.length; k++) {
            var cand = vv[(ii + k) % vv.length];
            if (nameOf(cand).indexOf(taBuf) === 0) { cand.focus(); break; }
          }
        }
      });
    })();
    (function collapseAllTb() {
      var btn = byId('fmCollapseAll');
      var lbl = byId('fmCollapseLbl');
      var ico = byId('fmCollapseIco');
      if (!btn) return;
      function activeFmPane() {
        var t = panel.querySelector('.pm-segtab-item.active');
        return t ? t.getAttribute('data-tab') : 'explorer';
      }
      function refresh() {
        var pane = activeFmPane();
        var anyOpen = pane === 'explorer'
          ? !!tree.querySelector('.fm-folder.open')
          : !!panel.querySelector('[data-pane="' + pane + '"] [data-acc].open');
        if (lbl) lbl.textContent = anyOpen ? 'Collapse all' : 'Expand all';
        if (ico) { ico.setAttribute('data-ico', anyOpen ? 'boxMinus' : 'boxPlus'); ico.innerHTML = window.PMIcon(ico.getAttribute('data-ico'), ico.className); }
        if (window.__fmUpdateHint) { window.__fmUpdateHint(); setTimeout(window.__fmUpdateHint, 380); }
      }
      window.__fmRefreshCollapse = refresh;
      btn.addEventListener('click', function () {
        var pane = activeFmPane();
        if (pane === 'explorer') {
          var folders = Array.prototype.slice.call(tree.querySelectorAll('.fm-folder'));
          var anyOpen = folders.some(function (n) { return n.classList.contains('open'); });
          folders.forEach(function (n) { window.__fmAnimate(n, !anyOpen); });
        } else {
          /* changed/open panes: collapse-all acts on that pane's expanders */
          var accs = Array.prototype.slice.call(panel.querySelectorAll('[data-pane="' + pane + '"] [data-acc]'));
          var anyAccOpen = accs.some(function (a) { return a.classList.contains('open'); });
          accs.forEach(function (a) {
            a.classList.toggle('open', !anyAccOpen);
            var h = a.querySelector('[data-collapse]');
            if (h) h.setAttribute('aria-expanded', String(!anyAccOpen));
          });
          if (typeof window.PMPillFit === 'function') window.PMPillFit(panel);
        }
        refresh();
      });
      refresh();
      /* keep the label honest across pane switches */
      panel.querySelector('.pm-segtab').addEventListener('click', function () { setTimeout(refresh, 60); });
    })();
    (function filterToggle() {
      var btn = byId('fmFilterToggle');
      var wrap = byId('fmFilterWrap');
      var input = byId('fmFilter');
      if (!btn || !wrap) return;
      function open() {
        wrap.classList.add('open');
        wrap.style.transition = 'none'; wrap.style.maxHeight = '0px'; wrap.style.opacity = '0';
        void wrap.offsetHeight; wrap.style.transition = '';
        wrap.style.maxHeight = wrap.scrollHeight + 12 + 'px'; wrap.style.opacity = '1';
        setTimeout(function () { wrap.style.maxHeight = 'none'; if (input) input.focus(); sync(); }, 320);
      }
      function close() {
        wrap.style.transition = 'none'; wrap.style.maxHeight = wrap.scrollHeight + 'px'; wrap.style.opacity = '1';
        void wrap.offsetHeight; wrap.style.transition = '';
        wrap.style.maxHeight = '0px'; wrap.style.opacity = '0';
        setTimeout(function () { wrap.classList.remove('open'); wrap.style.maxHeight = ''; sync(); }, 320);
      }
      function sync() {
        var on = !!(input && input.value.trim() !== '');
        btn.classList.toggle('on', on); btn.setAttribute('aria-pressed', String(on || wrap.classList.contains('open')));
      }
      btn.addEventListener('click', function () {
        if (wrap.classList.contains('open')) close();
        else open();
      });
      if (input) {
        input.addEventListener('input', function () {
          if (input.value.trim() && !wrap.classList.contains('open')) { wrap.classList.add('open'); wrap.style.maxHeight = 'none'; wrap.style.opacity = '1'; }
          sync();
        });
      }
      if (input && input.value.trim()) { wrap.classList.add('open'); wrap.style.maxHeight = 'none'; wrap.style.opacity = '1'; }
      sync();
    })();
    /* branchMenuPos intentionally NOT ported: the c2 clamp computed placement
       relative to offsetParent, which breaks once the rail menu portals to
       body. PMMenu.positionRail owns FM root menu placement. */
    (function submenus() {
      /* a submenu opens and closes through the menu sprout too, from the edge facing its row */
      function openSub(w) { w.classList.add('open'); var s = w.querySelector(':scope > .fm-ctx-sub'); if (s) window.PM6_SPROUT.open(s, null, w.querySelector(':scope > .fm-ctx-item')); }
      function closeSub(w) { w.classList.remove('open'); var s = w.querySelector(':scope > .fm-ctx-sub'); if (s) window.PM6_SPROUT.close(s); }
      function closeAllSub() { ctx.querySelectorAll('.fm-ctx-wrap.open').forEach(closeSub); }
      ctx.querySelectorAll('.fm-ctx-wrap[data-sub]').forEach(function (wrap) {
        var trig = wrap.querySelector(':scope > .fm-ctx-item');
        wrap.addEventListener('mouseenter', function () { closeAllSub(); openSub(wrap); });
        wrap.addEventListener('mouseleave', function () { closeSub(wrap); });
        if (trig) trig.addEventListener('click', function (ev) { ev.stopPropagation(); if (wrap.classList.contains('open')) closeSub(wrap); else openSub(wrap); });
      });
      ctx.addEventListener('keydown', function (ev) {
        if (ev.key === 'ArrowRight') { var w = ev.target.closest('.fm-ctx-wrap[data-sub]'); if (w) { if (!w.classList.contains('open')) { closeAllSub(); openSub(w); } var f = w.querySelector('.fm-ctx-sub .fm-ctx-item'); if (f) f.focus(); ev.preventDefault(); } }
        /* ArrowLeft or Escape inside a branch closes that branch, back on its item; from the menu's own items Escape
           closes the menu (a branch the pointer opened goes with it) (FO-93) */
        else if (ev.key === 'ArrowLeft' || ev.key === 'Escape') { var o = ev.target.closest && ev.target.closest('.fm-ctx-sub') ? ev.target.closest('.fm-ctx-wrap[data-sub]') : null; if (o) { closeSub(o); var t = o.querySelector(':scope > .fm-ctx-item'); if (t) t.focus(); ev.preventDefault(); } }
      });
      ctx.addEventListener('pm-ctx-open', closeAllSub);
      /* a pick closes File actions through PMMenu, as a wrapper's menu closes on its pick (FO-84c): an enabled item
         that is not a branch. No stopPropagation, so the demo router still runs the item. Enter or Space on a focused
         item picks it like a click, and a pick by key gives focus back to the row the menu was opened for. */
      ctx.addEventListener('click', function (ev) {
        var item = ev.target.closest('[role="menuitem"]');
        if (!item || item.hasAttribute('aria-haspopup') || item.hasAttribute('disabled') || item.getAttribute('aria-disabled') === 'true') return;
        closeAllSub();
        PMMenu.close(ctx);
      });
      ctx.addEventListener('keydown', function (ev) {
        if (ev.key !== 'Enter' && ev.key !== ' ') return;
        var item = ev.target.closest && ev.target.closest('[role="menuitem"]');
        if (!item || !ctx.contains(item)) return;
        ev.preventDefault();
        /* on a branch's item the key opens the branch with the focus on its first item, as ArrowRight does (FO-93) */
        var bw = item.getAttribute('aria-haspopup') && item.closest('.fm-ctx-wrap[data-sub]');
        if (bw) { closeAllSub(); openSub(bw); var bf = bw.querySelector('.fm-ctx-sub .fm-ctx-item'); if (bf) bf.focus(); return; }
        var back = ctxTarget;
        item.click();
        if (!ctx.classList.contains('is-open') && back && back.isConnected) back.focus();
      });
    })();
    var filter = byId('fmFilter');
    var fcount = byId('fmFilterCount');
    var fclear = byId('fmFilterClear');
    var revealNote = byId('fmRevealNote');
    var revealText = byId('fmRevealText');
    var hideBtn = byId('fmHideIgnored');
    function activeFmPane() {
      var t = panel.querySelector('.pm-segtab-item.active');
      return t ? t.getAttribute('data-tab') : 'explorer';
    }
    function applyListFilter(q) {
      /* changed/open panes: filter that pane's rows by filename */
      var pane = activeFmPane();
      var sel = pane === 'changed' ? '.fm-changerow' : '.fm-openrow';
      var rows = Array.prototype.slice.call(panel.querySelectorAll('[data-pane="' + pane + '"] ' + sel));
      var matches = 0;
      rows.forEach(function (r) {
        var hay = (r.textContent || '').toLowerCase();
        var hit = !q || hay.indexOf(q) !== -1;
        r.style.display = hit ? '' : 'none';
        if (q && hit) matches++;
      });
      if (fcount) fcount.textContent = !q ? '' : (matches ? matches + ' match' + (matches === 1 ? '' : 'es') : 'no matches');
      if (revealNote) revealNote.style.display = 'none';
    }
    function applyVisibility() {
      if (!filter || !hideBtn) return;
      var q = filter.value.trim().toLowerCase();
      if (fclear) fclear.style.display = q ? '' : 'none';
      if (activeFmPane() !== 'explorer') { applyListFilter(q); updateToolbarHint(); return; }
      if (fcount) fcount.textContent = '';
      var hideIgn = hideBtn.classList.contains('on');
      var nodes = Array.prototype.slice.call(tree.querySelectorAll('.fm-node'));
      nodes.forEach(function (n) {
        var row = n.querySelector(':scope > .fm-row');
        var hay = ((row.getAttribute('data-path') || '') + ' ' + (row.getAttribute('data-name') || '')).toLowerCase();
        n.dataset.match = (q && hay.indexOf(q) !== -1) ? '1' : '0';
      });
      var matches = 0;
      nodes.forEach(function (n) {
        var row = n.querySelector(':scope > .fm-row');
        var isFolder = row.getAttribute('data-kind') === 'folder';
        var ignHidden = hideIgn && row.getAttribute('data-ignored') === '1';
        var selfHit = !q || n.dataset.match === '1';
        var descHit = false;
        if (q) n.querySelectorAll('.fm-node[data-match="1"]').forEach(function (d) {
          var dr = d.querySelector(':scope > .fm-row');
          if (!(hideIgn && dr && dr.getAttribute('data-ignored') === '1')) descHit = true;
        });
        var show = !ignHidden && (selfHit || descHit);
        n.style.display = show ? '' : 'none';
        if (q && show && !isFolder && n.dataset.match === '1') matches++;
        if (q && isFolder && descHit && show && !n.classList.contains('open')) window.__fmAnimate(n, true);
      });
      if (fcount) fcount.textContent = !q ? '' : (matches ? matches + ' match' + (matches === 1 ? '' : 'es') : 'no matches');
      var cur = tree.querySelector('.fm-row.active-file');
      if (cur && revealNote && revealText) {
        var hidden = false, p = cur.closest('.fm-node');
        while (p) { if (p.style.display === 'none') { hidden = true; break; } p = p.parentElement ? p.parentElement.closest('.fm-node') : null; }
        if (hidden) {
          revealText.textContent = q ? 'Current file is hidden by this filter — clear it to reveal in the tree.' : 'Current file is hidden by Hide ignored — turn it off to reveal in the tree.';
          revealNote.style.display = '';
        } else { revealNote.style.display = 'none'; }
      }
      updateToolbarHint();
      if (window.__fmRefreshCollapse) window.__fmRefreshCollapse();
    }
    if (filter) filter.addEventListener('input', applyVisibility);
    if (fclear) fclear.addEventListener('click', function () { filter.value = ''; applyVisibility(); filter.focus(); });
    /* re-run the filter when the FM pane changes so each pane filters its own rows */
    panel.querySelector('.pm-segtab').addEventListener('click', function () { setTimeout(applyVisibility, 60); });
    if (hideBtn) hideBtn.addEventListener('click', function () {
      var on = hideBtn.classList.toggle('on');
      hideBtn.setAttribute('aria-pressed', String(on));
      hideBtn.setAttribute('title', on ? 'Show ignored files' : 'Hide ignored files');
      var ic = hideBtn.querySelector('i[data-ico]');
      if (ic) { ic.setAttribute('data-ico', on ? 'eyeOff' : 'eye'); ic.innerHTML = window.PMIcon(on ? 'eyeOff' : 'eye', ic.className); }
      applyVisibility();
    });
    var rootMenu = byId('fmRootMenu');
    var rootLabel = byId('fmRootLabel');
    var watchStat = byId('fmWatchStat');
    if (rootMenu && rootLabel && watchStat) {
      rootMenu.addEventListener('pm-menu-pick', function (ev) {
        var item = ev.detail && ev.detail.item;
        if (!item) return;
        var root = item.getAttribute('data-root') || item.getAttribute('data-label');
        rootLabel.textContent = root;
        var dot = watchStat.querySelector('.dot');
        if (dot) dot.style.background = root === 'main' ? 'var(--graph-passed)' : 'var(--accent-warning)';
      });
    }
    var indexChip = byId('fmIndexChip');
    var indexText = byId('fmIndexText');
    if (indexChip && indexText) {
      panel.addEventListener('click', function (ev) {
        var b = ev.target.closest('[data-demo-action="cmd.file.refresh"]');
        if (!b) return;
        indexText.textContent = 'Refreshing index…';
        indexChip.style.display = '';
        setTimeout(function () { indexText.textContent = 'Building search index — first build may take several minutes'; }, 700);
        setTimeout(function () { indexChip.style.display = 'none'; }, 2500);
      });
    }
    paintSel();
  }

  /* ================= 7. panel switching + bottom-tab reveal helpers ================= */
  function cozeSwitchPanel(viewId) {
    var slot = slotEl();
    var view = byId(viewId);
    if (!slot || !view) return false;
    document.querySelectorAll('.activity-bar .icon[data-target]').forEach(function (i) {
      i.classList.toggle('active', i.getAttribute('data-target') === viewId);
    });
    document.querySelectorAll('.side-panel-view').forEach(function (v) { v.classList.remove('active'); });
    view.classList.add('active');
    slot.classList.remove('hidden');
    return true;
  }
  var PANEL_TARGETS = {
    artifacts: 'panel-artifacts', source_control: 'panel-source', source: 'panel-source',
    testing: 'panel-testing', agents: 'panel-agents', files: 'panel-files',
    search: 'panel-search', repository_automation: 'panel-git', github_actions: 'panel-git', 'gh-actions': 'panel-git', git: 'panel-git',
    docker_manager: 'panel-docker', docker: 'panel-docker', run_debug: 'panel-run'
  };
  function revealBottomTab(tab) {
    var bp = byId('bottomPanel');
    if (bp && bp.classList.contains('collapsed')) {
      bp.classList.remove('collapsed');
      bp.style.height = ''; bp.style.flex = '';
      var cb = byId('collapseBottom');
      if (cb) cb.setAttribute('aria-expanded', 'true');
    }
    if (typeof window.switchBottomTab === 'function') window.switchBottomTab(tab);
  }

  /* ================= 8. command registrations ================= */
  function registerActions() {
    if (!window.PM_DEMO || !PM_DEMO.actions || !PM_DEMO.actions.register) return;
    var reg = PM_DEMO.actions.register;
    function toastReg(id) {
      if (PM_DEMO.actions.get && PM_DEMO.actions.get(id)) return;
      reg(id, function (ctx) { return { toast: argOf(ctx) || id }; });
    }
    var TOAST_IDS = [
      'cmd.search.rebuild_index', 'cmd.search.toggle_regex', 'cmd.search.toggle_case', 'cmd.search.toggle_word',
      'cmd.search.set_scope', 'cmd.search.replace_selected', 'cmd.search.replace_all', 'cmd.search.previous_result',
      'cmd.search.next_result', 'cmd.search.find_in_files',
      'cmd.source_control.branch.switch', 'cmd.source_control.branch.create', 'cmd.source_control.generate_commit_message',
      'cmd.source_control.history_open_commit', 'cmd.source_control.stash.create', 'cmd.source_control.stash.apply',
      'cmd.source_control.stash.pop', 'cmd.source_control.stash.drop',
      'cmd.git.stage_hunks', 'cmd.git.unstage_hunks', 'cmd.git.discard_hunks', 'cmd.git.commit',
      'cmd.git.pull', 'cmd.git.push', 'cmd.git.fetch', 'cmd.git.diff_set_compare_target',
      'cmd.git.worktree.create', 'cmd.git.worktree.lock', 'cmd.git.worktree.merge', 'cmd.git.worktree.remove',
      'cmd.git.worktree.recover', 'cmd.git.worktree.compare',
      'cmd.github.actions.rerun', 'cmd.github.actions.rerun_failed', 'cmd.github.actions.cancel',
      'cmd.github.actions.open_in_github', 'cmd.github.actions.compare_last_success', 'cmd.github.actions.dispatch',
      'cmd.github.connect', 'cmd.github.pr.create',
      'cmd.docker.context.select', 'cmd.docker.container.view_logs', 'cmd.docker.container.stop',
      'cmd.docker.container.restart', 'cmd.docker.container.start', 'cmd.docker.container.attach_shell',
      'cmd.docker.image.tag', 'cmd.docker.image.push', 'cmd.docker.image.inspect', 'cmd.docker.image.delete',
      'cmd.docker.compose.up', 'cmd.docker.compose.down', 'cmd.docker.compose.restart',
      'cmd.docker.compose.up_subset', 'cmd.docker.compose.down_subset',
      'cmd.docker.compose.scenario.run', 'cmd.docker.compose.scenario.edit', 'cmd.docker.compose.scenario.delete',
      'cmd.docker.browser_login', 'cmd.docker.save_pat', 'cmd.docker.build.image',
      'cmd.docker.template.commit', 'cmd.docker.template.push', 'cmd.docker.cleanup.scan',
      'cmd.testing.run', 'cmd.testing.watch_run', 'cmd.testing.open_receipt', 'cmd.testing.export_bundle',
      'cmd.testing.cancel_run', 'cmd.testing.quarantine', 'cmd.testing.quarantine.release',
      'cmd.testing.session.redaction.inspect',
      'cmd.artifacts.sort', 'cmd.artifacts.watch_recording', 'cmd.artifacts.play_recording', 'cmd.artifacts.show_sources',
      'cmd.chat.add_file_reference',
      'cmd.file.new_file', 'cmd.file.new_folder', 'cmd.file.copy_path', 'cmd.file.cut_nodes', 'cmd.file.copy_nodes',
      'cmd.file.paste_nodes', 'cmd.file.delete', 'cmd.file.rename', 'cmd.file.refresh', 'cmd.file.save_local_copy',
      'cmd.file.open_with', 'cmd.file.open_in_system_default', 'cmd.file.expand_capped', 'cmd.file.reveal',
      'cmd.editor.close_tab', 'cmd.panel.undock',
      'cmd.run_debug.start_no_debug', 'cmd.run_debug.attach', 'cmd.run_debug.pause', 'cmd.run_debug.continue',
      'cmd.run_debug.step_over', 'cmd.run_debug.step_into', 'cmd.run_debug.step_out',
      'cmd.run_debug.config.select', 'cmd.run_debug.config.edit', 'cmd.run_debug.config.delete',
      'cmd.run_debug.breakpoint.toggle', 'cmd.run_debug.breakpoint.edit', 'cmd.run_debug.breakpoint.add_function',
      'cmd.run_debug.breakpoint.remove_all', 'cmd.run_debug.breakpoint.toggle_activation',
      'cmd.run_debug.breakpoint.set_exception_filters',
      'cmd.run_debug.watch.add', 'cmd.run_debug.watch.edit', 'cmd.run_debug.watch.remove', 'cmd.run_debug.watch.remove_all',
      'cmd.run_debug.variables.set_value', 'cmd.run_debug.variables.copy_value', 'cmd.run_debug.variables.copy_expression',
      'cmd.run_debug.variables.add_to_watch', 'cmd.run_debug.callstack.restart_frame',
      'cmd.run_debug.console.evaluate', 'cmd.run_debug.console.clear'
    ];
    TOAST_IDS.forEach(toastReg);
    /* navigation-real */
    reg('cmd.panel.switch', function (ctx) {
      var arg = argOf(ctx);
      var target = (arg.split('->')[1] || '').trim().split('\u00b7')[0].trim().split(' ')[0];
      if (target === 'chat') {
        var chat = byId('chatPanel');
        if (chat) { chat.classList.toggle('hidden'); return { ok: true }; }
        return { toast: arg };
      }
      var view = PANEL_TARGETS[target];
      if (view && cozeSwitchPanel(view)) return { ok: true };
      return { toast: arg + (view ? '' : ' (no destination yet)') };
    });
    reg('cmd.run_debug.console.reveal', function () { revealBottomTab('debug'); return { ok: true }; });
    reg('cmd.run_debug.terminal.reveal', function () { revealBottomTab('debug'); return { ok: true }; });
    reg('cmd.terminal.show', function (ctx) {
      revealBottomTab('terminal');
      return { toast: argOf(ctx) || 'cmd.terminal.show' };
    });
    function editorToast(ctx, fallback) {
      if (window.PM_PAGES && PM_PAGES.go) { try { PM_PAGES.go('dashboard'); } catch (e) {} }
      return { toast: argOf(ctx) || fallback };
    }
    reg('cmd.run_debug.config.open_file', function (ctx) { return editorToast(ctx, 'cmd.run_debug.config.open_file -> .pm/launch.json'); });
    reg('cmd.run_debug.callstack.show_execution_point', function (ctx) { return editorToast(ctx, 'cmd.run_debug.callstack.show_execution_point'); });
    reg('cmd.run_debug.breakpoint.goto_source', function (ctx) { return editorToast(ctx, 'cmd.run_debug.breakpoint.goto_source'); });
    /* Real open, not a toast. The rail's file-manager rows carry data-path
       (12-html-side-panels) and the demo engine's filesFacade already does the
       whole job — push the tab, mark it active, unhide pane 1 and render the
       body through PM6_RENDER_FILE. It was never wired up when the rail panels
       replaced the old .file-tree, which is why clicking a file did nothing but
       flash a toast. Folder rows have no data-path, so they fall through. */
    reg('cmd.file.open', function (ctx) {
      var el = ctx && ctx.el;
      var path = el && el.dataset ? (el.dataset.path || '') : '';
      if (path) {
        var facade = window.PM_DEMO && window.PM_DEMO.files;
        if (facade && facade.open) {
          if (window.PM_PAGES && PM_PAGES.go) { try { PM_PAGES.go('dashboard'); } catch (e) {} }
          var res = facade.open(path);
          if (res && res.ok) {
            var host = el.closest('#panel-files');
            if (host) {
              host.querySelectorAll('.fm-row.active-file').forEach(function (r) { r.classList.remove('active-file'); });
              el.classList.add('active-file');
            }
            return { ok: true };
          }
          if (res && res.toast) return { toast: res.toast };
        }
      }
      return editorToast(ctx, 'cmd.file.open');
    });
    reg('cmd.search.open_result', function (ctx) { return editorToast(ctx, 'cmd.search.open_result'); });
    reg('cmd.docker.compose.open_file', function (ctx) { return editorToast(ctx, 'cmd.docker.compose.open_file'); });
    reg('cmd.docker.open_dockerfile', function (ctx) { return editorToast(ctx, 'cmd.docker.open_dockerfile'); });
    reg('cmd.git.diff_open', function (ctx) { return editorToast(ctx, 'cmd.git.diff_open'); });
    reg('cmd.git.worktree.open', function (ctx) { return editorToast(ctx, 'cmd.git.worktree.open'); });
    reg('cmd.agents.open_node', function (ctx) {
      if (window.PM_PAGES && PM_PAGES.go) { try { PM_PAGES.go('orchestrator'); } catch (e) {} }
      return { toast: argOf(ctx) || 'cmd.agents.open_node' };
    });
    reg('cmd.run_debug.callstack.select_frame', function (ctx) {
      var panel = byId('panel-run');
      if (panel && ctx.el && ctx.el.closest) {
        var frame = ctx.el.closest('.sh-frame');
        if (frame) panel.querySelectorAll('.sh-frame').forEach(function (f) { f.classList.toggle('is-active', f === frame); });
      }
      return { toast: argOf(ctx) || 'cmd.run_debug.callstack.select_frame' };
    });
    reg('cmd.chat.open', function () {
      var chat = byId('chatPanel');
      if (chat) { chat.classList.remove('hidden'); return { ok: true }; }
      return { toast: 'cmd.chat.open' };
    });
    reg('cmd.chat.open_thread', function (ctx) {
      var chat = byId('chatPanel');
      if (chat) chat.classList.remove('hidden');
      return { toast: argOf(ctx) || 'cmd.chat.open_thread' };
    });
  }

  /* ================= 9. PM_RD_DEMO — debug session store (F3-483 mirror) ================= */
  var PM_RD_DEMO = (function () {
    var sessions = [
      { id: 'rd-1', name: 'tastebook-api — cargo run', kind: 'launch', state: 'paused', where: 'import.rs:58', elapsed: 42 },
      { id: 'rd-2', name: 'attach — import worker', kind: 'attach', state: 'running', where: '', elapsed: 67 }
    ];
    var focusedId = 'rd-1';
    function sess(id) { return sessions.filter(function (s) { return s.id === (id || focusedId); })[0]; }
    function fmt(sec) {
      var m = Math.floor(sec / 60), s = sec % 60;
      return (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
    }
    function setDisabled(el, on, reason) {
      if (!el) return;
      if (on) { el.setAttribute('data-demo-disabled', '1'); if (reason) el.setAttribute('data-demo-reason', reason); el.setAttribute('aria-disabled', 'true'); }
      else { el.removeAttribute('data-demo-disabled'); el.removeAttribute('aria-disabled'); }
    }
    function render() {
      var f = sess();
      var st = byId('rdStatus');
      if (st) {
        var full = st.querySelector('.sh-bfull'), short = st.querySelector('.sh-bshort');
        var txt = f.state === 'paused' ? ('paused · ' + f.where) : (f.state === 'terminated' ? 'terminated · exit 0' : 'running');
        if (full) full.textContent = txt;
        if (short) short.textContent = f.state === 'terminated' ? 'ended' : f.state;
        st.style.setProperty('--cat', f.state === 'paused' ? 'var(--cat-amber)' : (f.state === 'running' ? 'var(--cat-green)' : 'var(--cat-neutral)'));
      }
      document.querySelectorAll('#panel-run .sh-sess').forEach(function (row) {
        var s = sess(row.getAttribute('data-sess'));
        if (!s) return;
        row.classList.toggle('is-active', s.id === focusedId);
        var line = row.querySelector('.sh-sessline');
        if (line) {
          var el = line.querySelector('.sh-elapsed');
          var label = (s.state === 'paused' ? 'paused · ' + s.where : s.state) + ' · ';
          if (el) { el.setAttribute('data-elapsed', s.elapsed); el.textContent = fmt(s.elapsed); line.textContent = label; line.appendChild(el); }
          else line.textContent = label + fmt(s.elapsed);
        }
        var dot = row.querySelector('.sh-sdot');
        if (dot) dot.className = 'sh-sdot is-' + (s.state === 'terminated' ? 'paused' : s.state);
      });
      var paused = f.state === 'paused', running = f.state === 'running', ended = f.state === 'terminated';
      function btns(a) { return document.querySelectorAll('#panel-run [data-demo-action="' + a + '"], #bottomDebugHost [data-demo-action="' + a + '"]'); }
      btns('cmd.run_debug.continue').forEach(function (b) { setDisabled(b, !paused, 'continue requires a paused session'); });
      btns('cmd.run_debug.pause').forEach(function (b) { setDisabled(b, !running, 'session not running'); });
      ['cmd.run_debug.step_over', 'cmd.run_debug.step_into', 'cmd.run_debug.step_out'].forEach(function (a) {
        btns(a).forEach(function (b) { setDisabled(b, !paused, 'steps require a paused session'); });
      });
      btns('cmd.run_debug.stop').forEach(function (b) { setDisabled(b, ended, 'session already terminated'); });
      btns('cmd.run_debug.disconnect').forEach(function (b) { setDisabled(b, f.kind !== 'attach' || ended, 'focused session is a launch session'); });
      var menu = byId('rdSessMenu');
      if (menu) menu.querySelectorAll('[role="menuitem"]').forEach(function (it) { it.classList.toggle('is-selected', it.getAttribute('data-value') === focusedId); });
      var cs = byId('rdChromeState');
      if (cs) { cs.textContent = f.state; cs.className = 'rd-state is-' + (f.state === 'terminated' ? 'paused' : f.state); }
      var ce = byId('rdChromeElapsed');
      if (ce) ce.textContent = fmt(f.elapsed);
      document.querySelectorAll('.rd-sestab').forEach(function (t) {
        var on = t.getAttribute('data-sess') === focusedId;
        t.classList.toggle('active', on);
        t.setAttribute('aria-selected', String(on));
      });
    }
    function focus(id) { if (sess(id)) { focusedId = id; render(); } }
    function hostState(name) {
      var host = byId('bottomDebugHost');
      if (host) host.setAttribute('data-rd-state', name);
    }
    function tick() {
      setInterval(function () {
        if (document.hidden) return;
        sessions.forEach(function (s) { if (s.state !== 'terminated') s.elapsed += 1; });
        var panel = document.getElementById('panel-run');
        if (panel && panel.classList.contains('active')) render();
      }, 1000);
    }
    return {
      sessions: sessions, sess: sess, focus: focus, render: render, hostState: hostState, tick: tick, fmt: fmt,
      get focusedId() { return focusedId; }
    };
  })();
  window.PM_RD_DEMO = PM_RD_DEMO;

  function registerRdActions() {
    if (!window.PM_DEMO || !PM_DEMO.actions || !PM_DEMO.actions.register) return;
    var reg = PM_DEMO.actions.register;
    reg('cmd.run_debug.session.select', function (ctx) {
      var arg = argOf(ctx);
      var id = (ctx.el && ctx.el.getAttribute && ctx.el.getAttribute('data-value')) || (ctx.el && ctx.el.getAttribute && ctx.el.getAttribute('data-sess')) || '';
      if (!id) id = arg.indexOf('import worker') !== -1 ? 'rd-2' : 'rd-1';
      PM_RD_DEMO.focus(id);
      return { toast: arg || 'cmd.run_debug.session.select' };
    });
    reg('cmd.run_debug.start', function (ctx) {
      PM_RD_DEMO.focus('rd-1');
      PM_RD_DEMO.sess('rd-1').state = 'paused';
      PM_RD_DEMO.render();
      PM_RD_DEMO.hostState('live');
      revealBottomTab('debug'); /* F3-491: reveal, never steal keyboard focus */
      return { toast: argOf(ctx) || 'cmd.run_debug.start' };
    });
    reg('cmd.run_debug.stop', function (ctx) {
      PM_RD_DEMO.sess().state = 'terminated';
      PM_RD_DEMO.render();
      PM_RD_DEMO.hostState('term'); /* scrollback retained (F3-490) */
      return { toast: argOf(ctx) || 'cmd.run_debug.stop' };
    });
    reg('cmd.run_debug.restart', function (ctx) {
      PM_RD_DEMO.sess().state = 'paused';
      PM_RD_DEMO.render();
      PM_RD_DEMO.hostState('live');
      return { toast: argOf(ctx) || 'cmd.run_debug.restart' };
    });
    reg('cmd.run_debug.config.add', function (ctx) {
      var form = byId('rdAddForm');
      if (form) {
        form.classList.toggle('pm-hidden');
        return { ok: true };
      }
      return { toast: argOf(ctx) || 'cmd.run_debug.config.add' };
    });
    reg('cmd.run_debug.console.clear', function (ctx) {
      var c = byId('rdConsole');
      if (c) c.querySelectorAll('.rd-line').forEach(function (l) { l.remove(); });
      return { toast: argOf(ctx) || 'cmd.run_debug.console.clear' };
    });
    reg('cmd.run_debug.console.evaluate', function (ctx) {
      var input = byId('rdReplInput');
      var c = byId('rdConsole');
      if (input && c && input.value.trim()) {
        var expr = input.value.trim();
        var vals = { 'qty.value': '11.5', 'servings_ratio': '1.0', 'raw': '"1 1/2 cup"', 'cfg.port': '4017' };
        var line = document.createElement('div');
        line.className = 'rd-line';
        line.innerHTML = '<span class="rd-tag rd-tag-repl">REPL</span><span class="rd-text"></span>';
        line.querySelector('.rd-text').textContent = '› ' + expr + ' → ' + (vals[expr] !== undefined ? vals[expr] : 'undefined');
        c.appendChild(line);
        c.scrollTop = c.scrollHeight;
        input.value = '';
      }
      return { toast: argOf(ctx) || 'cmd.run_debug.console.evaluate' };
    });
    var cancel = byId('rdAddCancel');
    if (cancel) cancel.addEventListener('click', function () {
      var form = byId('rdAddForm');
      if (form) form.classList.add('pm-hidden');
    });
    var repl = byId('rdReplInput');
    if (repl) repl.addEventListener('keydown', function (ev) {
      if (ev.key !== 'Enter') return;
      ev.preventDefault();
      if (window.PM_DEMO && PM_DEMO.guard) PM_DEMO.guard.attempt('cmd.run_debug.console.evaluate', { el: repl });
    });
  }

  /* ================= 10. boot ================= */
  /* hover titles on informative / interactive elements (ported c2 titles(),
     extended for the Debug & Run rows) */
  function wireTitles() {
    function set(el, txt) { if (el && !el.getAttribute('title') && txt) el.setAttribute('title', txt.trim().replace(/\s+/g, ' ')); }
    document.querySelectorAll('.side-panel-view .pm-segtab-item').forEach(function (el) { set(el, el.textContent); });
    document.querySelectorAll('.sh-hlabel, .sh-head[data-collapse]').forEach(function (el) {
      var head = el.classList.contains('sh-head') ? el : el.closest('.sh-head');
      var lab = head ? head.querySelector('.sh-hlabel') : el;
      var extra = head ? (head.querySelector('.sh-hcount, .sh-hstatus') || {}).textContent || '' : '';
      set(el, ((lab && lab.textContent) || el.textContent) + (extra ? ' · ' + extra : ''));
    });
    document.querySelectorAll('.sh-bstatus').forEach(function (el) { set(el, el.getAttribute('title') || el.textContent); });
    document.querySelectorAll('.pm-chip, .sh-fam, .sh-pill, .sh-valk, .sh-agtime, .dot').forEach(function (el) { set(el, el.textContent || el.className); });
    document.querySelectorAll('.sh-card, .fm-changerow, .fm-openrow, .fm-row, .sh-row[data-demo-action], .sh-commit, .sh-commit-h, .sh-wt-h, .sh-run-h, .sh-ctr-h, .sh-chg-h, .sh-stage-h, .sh-fileh, .pm-sumcard-h, .sh-frame, .sh-sess, .sh-bp, .sh-watch, .sh-var, .sh-scope-h, .rd-sestab, [data-collapse]').forEach(function (el) {
      var n = el.querySelector('.sh-rlabel, .sh-name, .fm-path, .fm-name, .sh-msg, .sh-branch, .sh-nm-txt, .sh-stage-l, .sh-fname, .sh-sessname, .sh-bploc, .sh-wexpr, .sh-vname');
      set(el, n ? n.textContent : el.textContent);
    });
    document.querySelectorAll('.pm6-tb-menu-trigger').forEach(function (el) { var l = el.querySelector('.pm6-tb-menu-label'); set(el, l ? l.textContent : el.textContent); });
    document.querySelectorAll('.pm6-tb-menu-item').forEach(function (el) { set(el, el.textContent); });
    document.querySelectorAll('.pm-btn, .pm-minibtn, .fm-tbtn, .sh-toggle, .pm-chipbtn, .ab-icon, .sb-preset, .tb-page-tab').forEach(function (el) { if (!el.getAttribute('title')) set(el, el.textContent || el.getAttribute('aria-label')); });
    document.querySelectorAll('.sh-k, .sh-title, .sh-bico, .sh-sha, .sh-age, .sh-meta, .sh-ds, .sh-portchip, .sh-modelmark').forEach(function (el) { set(el, el.textContent || el.getAttribute('aria-label')); });
    document.querySelectorAll('.pm-rmetric').forEach(function (el) { set(el, el.textContent || 'Timing'); });
    document.querySelectorAll('.sh-banner').forEach(function (el) {
      var ti = el.querySelector('.sh-title'); set(el, ti ? ti.textContent : el.textContent);
    });
  }

  function boot() {
    wrapAccInners(document);
    if (window.PMCozeHydrate) PMCozeHydrate(document);
    PMMenu.init(document);
    wireAccordion();
    wireTabber();
    wireSearch();
    wireSource();
    wireArtifacts();
    wireSegInk();
    wireTickers();
    wireFiles();
    wireTitles();
    registerActions();
    registerRdActions();
    PM_RD_DEMO.render();
    PM_RD_DEMO.tick();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
