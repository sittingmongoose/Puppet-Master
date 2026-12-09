/* PMH: the merged hover engine for PMConcept7 (2026-10-09; Jared's items 10 and 11). It replaces the PM8 magnet and
   spotlight (pm6-js-globals, turned off by build.py's 'pmh: pm8 engine off' patch) for every hoverable card, row,
   tile and icon, the new Usage cards included. The look lives in src/css/22-hover.css; this file only measures and
   writes state, so a design is shipped by editing CSS tokens and rules, not this file.

   Targets (the outermost match of SEL; a target inside another target resolves to the outer box)
     the PM8 set, every .pm-sheen, the Usage .pmu-card (not the band, nor while it is pending, leaving, lifted,
     resized, settling after a drop, morphing or flying), and any element with [data-pmh] (an opt-in for future
     panels; its value names the kind: card | row | tile | icon | ctl, empty = card; data-pmh="off" takes an element out of
     the set). Tabs (except those the ctl kind names), text surfaces (inputs, editors, terminals) and resize dividers are never targets, and a pointer on a
     [data-pm-hover-exempt] surface inside a target (the home terminal's input and text) hovers nothing; a target that
     carries the attribute itself, or sits inside an exempt container, still hovers.
   Kinds: every target gets data-pmh-kind="card|row|tile|icon|ctl" once for its lifetime, ahead of time at idle (a few per
     idle callback, after load, after a look change and after a frame met a new target), so CSS and tokens can differ
     per kind and no hover frame writes it; a frame stamps only a target that appeared since.
   CSS contract (written only on the hovered target and its lit neighbours, only on a visible change)
     class .pmh-on    the hovered target              class .pmh-near  a neighbour inside the bleed (i > 0)
     class .pmh-out   for --pmh-out-ms after the pointer left the target, then removed
     class .pmh-mv    while the magnet holds a translate (CSS keeps `translate` out of the target's transitions)
     style translate  the magnet offset; the standalone property, never `transform`
     --pmh-i          intensity 0..1, continuous: 0 at --pmh-bleed px outside a box, --pmh-edge at its edge, 1 at
                      --pmh-ramp px inside (registered inherits:false in 22-hover.css; pseudo-elements take it with
                      an explicit `inherit`)
     --pmh-x/-y       pointer in the box, px   --pmh-px/-py the same in %   --pmh-dx/-dy offset from the centre -1..1
                      (which of them are written: --pmh-pos bits 1 = px, 2 = %, 4 = d)
   Proxies (fixed, made on first use, each with data-pmh-family = basic|friendly|glass|retro|nier and data-pmh-kind)
     #pmh-glow        holds two <i> layers that take turns, so one fades out where it was while the next fades in.
                      A layer sits at the hovered target's REST rect (it never follows the magnet), is clipped to the
                      target's visible part inside scroll containers (slack --pmh-glow-reach px on open sides), takes
                      the target's border-radius, and gets .pmh-glow-on: CSS pre-paints its shadow and animates only
                      its opacity.
     #pmh-frame       one overlay with four <i> corners, over the target's rest rect (or following the magnet with
                      --pmh-frame-follow: 1), travelling between targets on a spring or in discrete steps
                      (--pmh-frame-hz > 0) no farther than --pmh-frame-max px; .pmh-frame-on while shown,
                      .pmh-frame-travel while it moves, .pmh-frame-new from a placement (not a travel) until it next
                      travels, .pmh-frame-press while the primary button is held on its target. NieR's reticle on cards
                      and the control marker of Basic, Friendly, Retro and NieR on icon and ctl kinds (2026-10-13).
   Tokens: read from #pmh-probe (one <i data-pmh-kind> per kind, so family rows on <html> and kind rows both apply) at
     the first frame and at the frame after a change of data-theme, data-motion, data-o55-nier, data-o55-nier-parts or
     data-pmh-soft (never inside the observer itself). Names and defaults: TOKENS below.
   Rests: body.pm-resizing / pm-ab-dragging / pmu-pointer-op / pm7u-pointer-op / pmw-dragging, html[data-pmu-moment],
     html[data-pm-page-transition] (a page sliding in) and a Usage board with [data-op] drop the hover and let the
     magnet settle to 0; a held pointer button keeps the state but calms the magnet to 0 and freezes the field. When a
     rest ends, and after a click, a key, a pointerdown or a pointerup, one frame looks again at what is under the
     pointer, so a resting pointer gets its hover back without a move (a page switched by keyboard, the Usage room's
     entrance over).
   Reduced Motion (O55.motion.reduced(): the Settings switch or the system setting): no magnet, no frame travel, no
     pointer-following field; the hovered target gets --pmh-i: 1 and its classes at once.
   Software-rendered (O55.motion.softwareRendered(), asked off the main thread): html[data-pmh-soft], so CSS can drop
     its expensive layers and turn the field off (tokens are re-read).
   Cost rules: one hook on window.PM7_PMOVE (no pointermove listener of its own, canon F3-446); rects (with each
     proxy target's radius, clipping ancestors and visible part) are read after a frame, when style and layout are
     clean, and an enter inside a scope whose rects are known reads nothing at all, so its :hover restyle and the
     engine's writes share the frame's one recalc; a target never measured (a new scope) gets its classes in its first
     frame and its light, plate, magnet and reticle one frame later, once the read after that frame has measured it; a
     frame reads rects itself only after a scroll around the scope, a resize, an element added or removed inside the
     scope, a gesture rest or a look change (a known box may have moved); every
     frame reads first, then writes; the proxies are made at idle and keep their layers; the rAF loop stops as soon as no
     spring, travel or pointer change is pending, so a pointer resting on a card stops it once the spring has settled,
     and nothing runs at idle.
   Test API: window.PMH = { sel, kinds, state(), retoken(), stats(), resolve(el), kindOf(el) }; stats().enters counts
     how enters met their rects (cached = read nothing in the frame). ?pmh=off leaves the
     engine out (for A/B measurements). */
(function () {
  'use strict';
  try { pmh(); } catch (err) { try { console.warn('[pmh] hover engine not started:', err); } catch (_) {} }

  function pmh() {
    var root = document.documentElement;
    if (/(?:^|[?&])pmh=off(?:&|$)/.test(location.search)) { window.PMH = { off: true }; return; }

    /* ---- targets and kinds ---- */
    var KINDS = {
      icon: '.activity-bar .icon,.pm-term-icon-btn,.pm6-dash-iconbtn,.browser-action-btn,' +
        '.pm-minibtn,.fm-tbtn,.pmw-tb-btn,#pm-home-more-btn',
      /* controls that are not icon buttons (2026-10-13 hover polish): the shell's tabs, the rail's segments and rows and
         the title bar's text buttons (the stand-in chat's text buttons left with that chat on 2026-10-23, DL-233). Like
         icons they never move; the looks that draw a control marker (#pmh-frame on icon and ctl kinds) give them its
         plate. A tab is never a target otherwise (BOUNDARY); one named here is. Inside a card they resolve to the card,
         as icons do. */
      ctl: '.page-tab,.pmw-tab,.pm-segtab-item,#projectMenuBtn,#themeSelect,' +
        '#sidePanelSlot :is(.fm-row,.sh-row,.tree-item,.pmr-row)',
      tile: '.pm6-dash-catalog-item,.pm6-orch-ctl,.pm6-orch-pc-stat,.pm6-orch-hist-state',
      row: '.pm6-sp-row,.pm6-art-row,.pm6-search-hit',
      card: '.pm6-dash-card,.pm6-proj-card,.project-card-bento,.pm6-wiz-choice-card,.pm6-wiz-attach-card,' +
        '.pm6-wiz-disc-card,.pm6-wiz-topic-card,.pm6-orch-widget,.pm6-chat-card,.pm6-usage-acct-status,.pmu-card,.pm7u-card'
    };
    var KIND_ORDER = ['icon', 'ctl', 'tile', 'row', 'card'];
    var SEL = '[data-pmh],.pm-sheen,' + KIND_ORDER.map(function (k) { return KINDS[k]; }).join(',');
    var BOUNDARY = '[role="tab"],.page-tab,[class*="resizer"],[class*="-divider"],.xterm,textarea,input,select,' +
      '[contenteditable=""],[contenteditable="true"]';
    /* [data-pm-hover-exempt] marks surfaces that must not hover (the home terminal's input and text) and, in the page's
       hover-tag controller, containers and plates whose tags are off. PMH honours it only where it sits INSIDE the
       target under the pointer (a text surface in a card): a target that carries it itself, or sits inside an
       exempt container (a focus landmark, the Usage board), still hovers. */
    var EXEMPT = '[data-pm-hover-exempt]';
    /* An open menu or popover is drawn over the cards: while one shows, nothing hovers (the fixed frame and glow proxies
       sit above the page and would cross its rows), and a pointer on one hovers nothing. Checked only after a click,
       a key or a pointerdown (when menus open and close), never per frame. */
    var POPUP = '.pmu-menu,.pmu-pop,[role="menu"]';
    /* Usage plates: the whole head is a move handle and seven resize zones sit 4 px outside the edge, so the magnet
       stays off there (light and glow only); a plate is not a target while the board runs an operation on it, nor
       while it settles into its slot after a drop (a transform animation: a rect read then is not where it lands). */
    var PMU_SKIP = '[data-head="band"],[data-pending],[data-leaving],[data-lifted],[data-resizing],[data-settling],[data-morphing]';
    var NOMAG = '.pmu-card,[data-pmh-mag="0"]';
    var REST_BODY = ['pm-resizing', 'pm-ab-dragging', 'pmu-pointer-op', 'pm7u-pointer-op', 'pmw-dragging'];   /* pmw-dragging: home panels' tab or panel drag */

    var TOKENS = [
      /* magnet: max px, fraction of min(w,h), kind gain, spring, quantum (px, 0 = smooth), write cadence (Hz, 0 = every frame) */
      ['mag', '--pmh-mag', 3], ['magK', '--pmh-mag-k', 0.03], ['gain', '--pmh-mag-gain', 1],
      ['stiff', '--pmh-stiff', 220], ['damp', '--pmh-damp', 28], ['step', '--pmh-step', 0], ['hz', '--pmh-hz', 0],
      /* field: on/off, neighbours on/off, bleed px, edge intensity, ramp px, which positions to write */
      ['field', '--pmh-field', 1], ['near', '--pmh-near', 1], ['bleed', '--pmh-bleed', 10], ['edge', '--pmh-edge', 0.45],
      ['ramp', '--pmh-ramp', 16], ['pos', '--pmh-pos', 7],
      ['outMs', '--pmh-out-ms', 240],
      /* glow proxy */
      ['glow', '--pmh-glow', 0], ['glowReach', '--pmh-glow-reach', 40],
      /* frame proxy: on/off, follow the magnet, stepped cadence (Hz) and the share of the way each step covers,
         spring, how long the frame may be hidden and still travel (ms), clip slack */
      ['frame', '--pmh-frame', 0], ['follow', '--pmh-frame-follow', 0], ['fhz', '--pmh-frame-hz', 0],
      ['fk', '--pmh-frame-k', 0.5], ['fstiff', '--pmh-frame-stiff', 520], ['fdamp', '--pmh-frame-damp', 44],
      ['fsnap', '--pmh-frame-snap-ms', 180], ['freach', '--pmh-frame-reach', 12],
      /* the longest way the frame travels between two targets, px (0 = any): a farther target is met by a new frame
         (.pmh-frame-new), so a control marker glides along a toolbar but never flies across the window */
      ['fmax', '--pmh-frame-max', 0],
      /* proxies on whole device pixels (0 = off): edges rounded the way Blink snaps the target's own border box, so a
         1 px line drawn on a proxy lands on the target's border instead of smearing over two half-intensity pixels at
         a fractional rect (NieR's hairline brackets) */
      ['snap', '--pmh-snap', 0],
      /* edge hold, px (0 = off): over no other target and within this band around the hovered box's edge, the hover
         stays. A look that moves its box on hover (Retro's 2 px raise) would otherwise toggle while a slow pointer
         crosses the strip the box moved off; deep inside a box it never holds, so an overlay still occludes */
      ['hold', '--pmh-hold', 0]
    ];

    var T = {}, probe = null, tokensDirty = true, tokenFrame = 0;
    var stats = { frames: 0, rects: 0, writes: 0, scopes: 0, tokenReads: 0, lastFrameMs: 0, maxFrameMs: 0, errors: 0, slow: [], totalMs: 0, enters: { cached: 0, deferred: 0, noRect: 0, old: 0, dirty: 0 }, hist: { lt1: 0, lt2: 0, lt4: 0, lt8: 0, ge8: 0 } };
    var phase = { tokens: false, scope: false, rects: 0 };   /* what the current frame did, for stats.slow */
    var raf = window.requestAnimationFrame.bind(window);
    var M = window.O55 && window.O55.motion;
    var reduceMq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
    function isReduced() {
      if (M && typeof M.reduced === 'function') { try { return !!M.reduced(); } catch (_) {} }
      return root.getAttribute('data-motion') === 'reduced' || !!(reduceMq && reduceMq.matches);
    }
    function family() {
      if (root.hasAttribute('data-o55-nier')) return 'nier';
      var f = (root.getAttribute('data-theme') || 'basic-dark').split('-')[0];
      return /^(basic|friendly|glass|retro)$/.test(f) ? f : 'basic';
    }

    var kindCache = new WeakMap();
    function kindOf(el) {
      var k = kindCache.get(el);
      if (k) return k;
      var v = el.getAttribute('data-pmh');
      if (v && KINDS[v]) k = v;
      else {
        k = 'card';
        for (var i = 0; i < KIND_ORDER.length; i++) { if (el.matches(KINDS[KIND_ORDER[i]])) { k = KIND_ORDER[i]; break; } }
      }
      kindCache.set(el, k);
      if (el.getAttribute('data-pmh-kind') !== k) kindQueue.push(el);   /* written in the frame's write phase */
      return k;
    }
    var kindQueue = [];
    function flushKinds() {
      for (var i = 0; i < kindQueue.length; i++) {
        var el = kindQueue[i], k = kindCache.get(el);
        if (k && el.getAttribute('data-pmh-kind') !== k) { el.setAttribute('data-pmh-kind', k); stats.writes++; }
      }
      kindQueue.length = 0;
    }
    function valid(el) {
      var v = el.getAttribute('data-pmh');
      if (v === 'off' || v === 'none') return false;
      if (el.matches(BOUNDARY) && !el.matches(KINDS.ctl)) return false;
      if (el.classList.contains('pmu-card') &&
          (el.matches(PMU_SKIP) || el._pmuLeaving || el.closest('.pmu-ghostboard,#pmuFlight,.pmu-board[data-op]'))) return false;
      return true;
    }
    function resolve(start) {
      var t = start && start.closest ? start.closest(SEL) : null, best = null;
      while (t) {
        if (valid(t)) best = t;
        var p = t.parentElement;
        t = p ? p.closest(SEL) : null;
      }
      var ex = best && start.closest(EXEMPT);
      if (ex && ex !== best && best.contains(ex)) return null;   /* the pointer is on an exempt surface inside the target */
      return best;
    }

    /* ---- per-element state ---- */
    var ST = new WeakMap();
    function st(el) {
      var s = ST.get(el);
      if (!s) {
        s = { el: el, kind: kindOf(el), nomag: el.matches(NOMAG), x: 0, y: 0, vx: 0, vy: 0, wx: 0, wy: 0, acc: 0,
          fi: 0, fx: NaN, fy: NaN, near: false, mv: false, outTimer: 0, radius: null, clippers: null, vis: null, box: null };
        ST.set(el, s);
      }
      return s;
    }

    /* ---- pointer state (written by the hook, applied by the frame) ---- */
    var px = 0, py = 0, have = false, buttons = 0, hit = null, want = null, moved = false;
    var lastHitEl = null, lastHitT = null, lastHitAt = 0;
    var hover = null, springs = new Set(), lit = new Set();
    var running = false, lastT = 0, wasRest = false, bodyRest = false, visCache = null;
    var recheck = false, popupOpen = false;
    /* A popup open anywhere holds the hover. The popups are kept as a set: found once, then from the elements the
       document gains and the role attributes it changes (the popup classes are only ever given at creation), so a look
       after a click or key never walks the page: a search of the whole ~21k-element document cost 3.2 ms per look on
       Nas1 (8-40 ms with its forced reads, T8 speed team), and a live collection's length walks it again after any DOM
       change (Glass lane). The same popups answer, in the same frame. */
    var popups = new Set(), popWatch = false;
    function addPopups(n) {
      if (!n || n.nodeType !== 1) return;
      if (n.matches(POPUP)) popups.add(n);
      if (n.firstElementChild) { var l = n.querySelectorAll(POPUP); for (var i = 0; i < l.length; i++) popups.add(l[i]); }
    }
    try {
      Array.prototype.forEach.call(document.querySelectorAll(POPUP), function (e) { popups.add(e); });
      new MutationObserver(function (muts) {
        for (var i = 0; i < muts.length; i++) {
          var m = muts[i];
          if (m.type === 'attributes') { if (m.target.matches(POPUP)) popups.add(m.target); else popups.delete(m.target); }
          else for (var j = 0; j < m.addedNodes.length; j++) addPopups(m.addedNodes[j]);
        }
      }).observe(document, { childList: true, subtree: true, attributes: true, attributeFilter: ['role'] });
      popWatch = true;
    } catch (_) { popWatch = false; }
    /* A popup inside the parked chat root (21-shell-perf.css: content-visibility hidden outside the Guided Tour) is never
       drawn, and a rect read there lays out the whole locked root: the chat's more menus did, 2 reads at +100-140 ms
       after a Settings click on the 3090 (T9b). The selector match reads no style. */
    var PARKED = 'html:not([data-o55-tour]) #chatPanel[data-pm56="on"] > .float-content.pm6-chat-root';
    function solidHeld(e) { return !!(e && root.hasAttribute('data-o55-solid') && e.closest && e.closest('body > [data-o55-held], [data-o55-box]')); }
    function drawn(e) { return !solidHeld(e) && !e.closest(PARKED) && e.getClientRects().length > 0; }
    function anyPopup() {
      var open = false;
      if (!popWatch) { var l = document.querySelectorAll(POPUP); for (var i = 0; i < l.length && !open; i++) open = drawn(l[i]); return open; }
      popups.forEach(function (e) {
        if (!e.isConnected) { popups.delete(e); return; }   /* gone (put back, it is found again as an added node) */
        if (!open && drawn(e)) open = true;
      });
      return open;
    }
    /* after a click, a key or a pointerdown the page may have changed under a resting pointer (a menu opened, a page
       switched): the next frame looks again at what is under the pointer. The loop is started even when nothing hovers:
       an idle engine runs no frame, so the look would otherwise wait for the next pointer move (a page switched by
       keyboard over a page that had nothing hovered never lit the card under the resting pointer) */
    function recheckSoon() { recheck = true; moved = true; start(); }
    /* when a rest ends (a page transition, the Usage room's entrance moment, a gesture), boxes may have moved and a look
       taken during the rest found nothing: re-measure and look again (a page switch slides the new page in while the
       outgoing page stays hit-testable, and the Usage room plays its entrance after it, both rests) */
    function restEnded() { scopeDirty = rectsDirty = geomDirty = true; recheckSoon(); setTimeout(afterFrameSoon, 400); }
    /* Usage's wheel pause (PERF-USAGE-HOVER, usage 42-cards.js bindTools) ends without a body class or a pointer move */
    document.addEventListener('pmu-op-end', restEnded);
    /* Clear this board's light on its first wheel-driven scroll. Fixed layers still carry the old viewport rect,
       including layers that already started their ordinary fade. Other boards keep their light. */
    document.addEventListener('pmu-op-start', function (event) {
      var board = event.detail && event.detail.board;
      if (!board) return;
      if (hover && board.contains(hover)) { swapHover(hover, null, isReduced()); hover = null; }
      lit.forEach(function (s) { if (board.contains(s.el)) { unlight(s); lit.delete(s); } });
      hideBoardProxies(board);
      recheckSoon();
    });

    function gestureRest() {
      var b = document.body;
      if (b) for (var i = 0; i < REST_BODY.length; i++) { if (b.classList.contains(REST_BODY[i])) return true; }
      if (root.hasAttribute('data-pmu-moment') || root.hasAttribute('data-pm-page-transition')) return true;
      return !!(hit && hit.closest && hit.closest('.pmu-board[data-op]'));
    }

    function onMove(e) {
      if (e.pointerType === 'touch') return;
      px = e.clientX; py = e.clientY; have = true; buttons = e.buttons | 0; hit = e.target;
      var now = e.timeStamp || performance.now();
      if (e.target === lastHitEl && now - lastHitAt < 400) want = lastHitT;
      else {
        want = e.target && e.target.closest && e.target.closest(POPUP) ? null : resolve(e.target);
        lastHitEl = e.target; lastHitT = want; lastHitAt = now;
      }
      moved = true;
      start();
    }
    function onLeave(e) {
      if (e.relatedTarget) return;
      have = false; hit = null; want = null; lastHitEl = null; moved = true;
      start();
    }

    /* ---- scope: the targets the field may light, with cached rects ---- */
    /* rectsDirty: the scope's rects must be read; geomDirty: boxes may have moved since they were read (scroll, resize,
       elements added or removed in the scope, a gesture, a look change), so a known rect may be wrong */
    var scopeEl = null, scopeScan = null, scopeMode = '', cands = [], scopeDirty = true, rectsDirty = true, geomDirty = false, rectsAt = 0, mo = null;
    var CAP = 160;
    /* The outermost valid targets of a querySelectorAll list (document order): a match inside the last kept target is
       nested and belongs to it. No target sits above the container (in hover mode the container is above the resolved,
       outermost target; in gap mode the pointer's element resolved to none), so the whole parent chain of every match
       is never walked again (it was a closest(SEL) per level per candidate, 2-6 ms per scope). */
    function outermostIn(list, c) {
      var out = [], outer = null;
      for (var i = 0; i < list.length && out.length < CAP; i++) {
        var el = list[i];
        if (outer && outer.contains(el)) continue;   /* nested: the outer box owns it */
        if (solidHeld(el)) continue;
        if (valid(el)) { out.push(el); outer = el; }
      }
      return out;
    }
    function hasEl(list) { for (var i = 0; i < list.length; i++) if (list[i].nodeType === 1) return true; return false; }
    function buildScope(anchor, gap) {
      var c, found, scan = null;
      if (gap) { c = anchor; scan = c; found = c && c.querySelectorAll ? outermostIn(c.querySelectorAll(SEL), c) : []; }
      else {
        /* climb from the hovered box until its neighbours are in view (at most four levels, never to <body>) */
        c = anchor.parentElement; found = [anchor];
        for (var lv = 0; c && c !== document.body && lv < 4; lv++) {
          found = outermostIn(c.querySelectorAll(SEL), c); scan = c;
          if (found.length >= 4) break;
          var up = c.parentElement;
          if (!up || up === document.body || up === root) break;
          c = up;
        }
        if (found.indexOf(anchor) < 0) found.push(anchor);
      }
      stats.scopes++; phase.scope = true;
      var prev = new Map();
      for (var i = 0; i < cands.length; i++) prev.set(cands[i].el, cands[i]);
      cands = found.map(function (el) { return prev.get(el) || { el: el, kind: kindOf(el), l: 0, t: 0, w: 0, h: 0 }; });
      if (scopeEl !== c) {
        scopeEl = c;
        if (mo) mo.disconnect();
        if (c && typeof MutationObserver === 'function') {
          /* only elements added, removed, moved or shown/hidden count: a live widget that rewrites its text (the
             dashboard's counters, a few times a second) cannot add a target, and a box its new text moves is caught by
             the read after the next frame. A structural change can put another box under a resting pointer (a search
             field filtering the Projects grid re-appends the cards and hides some, from a typed character that starts
             no frame of its own): re-measure and look again under the pointer */
          mo = mo || new MutationObserver(function (ms) {
            for (var i = 0; i < ms.length; i++) {
              if (ms[i].type === 'attributes' || hasEl(ms[i].addedNodes) || hasEl(ms[i].removedNodes)) {
                scopeDirty = rectsDirty = geomDirty = true;
                if (have || proxyShown()) recheckSoon();
                return;
              }
            }
          });
          mo.observe(c, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden'] });
        }
      }
      scopeMode = gap ? 'gap' : 'hover'; scopeScan = scan;
      scopeDirty = false; rectsDirty = true;
      for (var j = 0; j < cands.length; j++) if (!cands[j].el.hasAttribute('data-pmh-kind')) { stampSoon(); break; }
    }
    /* the translate a box shows on top of its rest position: the magnet's (written by this engine), else a hover form's
       own (Retro's raise on .pmh-on / .pmh-out), read from the computed style only for those two states */
    function shiftOf(el, s) {
      if (s && (s.wx || s.wy)) return [s.wx, s.wy];
      if (!el.classList.contains('pmh-on') && !el.classList.contains('pmh-out')) return null;
      var tr = getComputedStyle(el).translate;
      if (!tr || tr === 'none') return null;
      var p = tr.split(' '), x = parseFloat(p[0]) || 0, y = parseFloat(p[1]) || 0;
      return x || y ? [x, y] : null;
    }
    /* returns whether any rest rect moved by half a pixel or more */
    function readRects() {
      var changed = false;
      for (var i = 0; i < cands.length; i++) {
        var c = cands[i];
        if (solidHeld(c.el)) continue;
        var r = c.el.getBoundingClientRect(), s = ST.get(c.el), d = shiftOf(c.el, s), dx = d ? d[0] : 0, dy = d ? d[1] : 0;
        stats.rects++;
        /* the rest rect: the rendered rect less the translate on top of it */
        var l = r.left - dx, t = r.top - dy;
        if (Math.abs(l - c.l) >= 0.5 || Math.abs(t - c.t) >= 0.5 || Math.abs(r.width - c.w) >= 0.5 || Math.abs(r.height - c.h) >= 0.5) changed = true;
        c.l = l; c.t = t; c.w = r.width; c.h = r.height;
        if (s && s.box) {   /* the proxies' box (an activity icon's .symbol) */
          var b = s.box.getBoundingClientRect(); stats.rects++;
          s.boxR = { l: b.left - dx, t: b.top - dy, w: b.width, h: b.height };
        }
      }
      rectsDirty = geomDirty = false; rectsAt = performance.now();
      return changed;
    }
    /* What a frame would otherwise read on enter (rects, the target's radius, its clipping ancestors and their rects) is
       read after the frame instead, when style and layout are clean and a read costs no recalc: from a message posted in
       the frame, which runs after its rendering. Then the next enter inside this scope reads nothing, so its :hover
       restyle and the engine's class writes share one recalc instead of a forced one plus another. If a rect or the
       visible part moved, the next frame applies it. */
    var post = typeof MessageChannel === 'function' ? new MessageChannel() : null, postWanted = false;
    function afterFrameSoon() {
      if (postWanted) return;
      postWanted = true;
      if (post) post.port2.postMessage(0); else setTimeout(afterFrame, 0);
    }
    function afterFrame() {
      postWanted = false;
      if (!cands.length || gestureRest()) return;
      var changed = readRects(), memo = new Map();
      for (var i = 0; i < cands.length; i++) {
        var s = st(cands[i].el);
        if (proxyWanted(s.kind)) { prefetch(s); s.vis = visibleRect(s, memo); }
      }
      if (hover && hover.isConnected) {
        var hs = ST.get(hover), v = hs && hs.vis;
        if (v && (!visCache || v.l !== visCache.l || v.t !== visCache.t || v.r !== visCache.r || v.b !== visCache.b)) { visCache = v; changed = true; }
      }
      if (changed && (hover || lit.size)) { moved = true; start(); }
    }
    if (post) post.port1.onmessage = afterFrame;
    /* the hovered target's own size is watched: an app that answers a click late (the left rail's segment grows to show
       its label some 300 ms after the press) or a target that grows on its own moves the marker with it, after the
       frame that resized it, without waiting for the pointer to move (2026-10-28 review, astra R3/R4) */
    var roEl = null, hoverRO = typeof ResizeObserver === 'function' ? new ResizeObserver(function () { if (hover) afterFrameSoon(); }) : null;
    /* ...and so is the end of its own movement: a dropped home tab settles into its slot on a 160 ms transition after the
       gesture's rest has ended, and the rects read at the rest's end (above) found it still where it was let go, so the
       marker stayed there, beside the tab, until the pointer moved (Jared, 2026-10-29: "where you leave the mouse after a
       drag the shadow stays"). A size change is the observer's; a move is this. The rest's end reads again 400 ms on too,
       for a settle that is not a transition of the target itself. */
    function moveEnded(e) { if (hover && e.target === hover && (e.type === 'animationend' || /^(transform|translate|left|top|right|bottom|margin|width|height|inset|all)/.test(e.propertyName || ''))) afterFrameSoon(); }
    document.addEventListener('transitionend', moveEnded, { capture: true, passive: true });
    document.addEventListener('animationend', moveEnded, { capture: true, passive: true });
    /* what the proxies need of a target, read once: its box, radius and clipping ancestors */
    /* A target may give its proxies a shape of its own (CSS, on the target): --pmh-radius replaces its border-radius and
       --pmh-inset (top right bottom left, px) shrinks the box they sit on (negative grows it), --pmh-variant names a
       variant of the marker for CSS (#pmh-frame[data-pmh-variant]), so a control whose chosen state is drawn as
       a chip of another shape (the home panels' tabs: a folder crown for the tab, a rounded chip 2 px above the strip's
       foot for the choice) is hovered in the chip's shape, not its own (Jared, 2026-10-28). Both are looks' values, so
       they are read again after a look change (lookGen): the radius was read once per target for its lifetime, and a
       control first hovered in Basic kept Basic's corners in Friendly. */
    var lookGen = 0;
    function prefetch(s) {
      if (s.kind === 'icon' && s.box === null) s.box = s.el.matches('.activity-bar .icon') ? s.el.querySelector('.symbol') || false : false;
      if (!proxyWanted(s.kind)) return;
      if (s.radius === null || s.gen !== lookGen) {
        var cs = getComputedStyle(s.box || s.el), ownR = cs.getPropertyValue('--pmh-radius').trim(), ins = cs.getPropertyValue('--pmh-inset').trim();
        s.radius = ownR || cs.borderRadius || '';
        s.variant = cs.getPropertyValue('--pmh-variant').trim() || null;   /* the marker's data-pmh-variant on this target */
        s.inset = null;
        if (ins) { var q = ins.split(/\s+/).map(parseFloat); if (q.length === 4 && q.every(isFinite) && (q[0] || q[1] || q[2] || q[3])) s.inset = q; }
        s.contain = cs.getPropertyValue('--pmh-contain').trim() === '1';   /* the marker's travel stops at this target's edges */
        s.gen = lookGen;
      }
      if (!s.clippers) s.clippers = clippersOf(s.el);
    }
    function candOf(el) { for (var i = 0; i < cands.length; i++) if (cands[i].el === el) return cands[i]; return null; }

    /* ---- tokens ---- */
    function ensureProbe() {
      if (probe || !document.body) return;
      probe = document.createElement('div');
      probe.id = 'pmh-probe'; probe.setAttribute('aria-hidden', 'true');
      for (var i = 0; i < KIND_ORDER.length; i++) {
        var p = document.createElement('i'); p.setAttribute('data-pmh-kind', KIND_ORDER[i]); probe.appendChild(p);
      }
      document.body.appendChild(probe);
    }
    function readTokens() {
      ensureProbe();
      if (!probe) return;
      stats.tokenReads++; phase.tokens = true;
      var kids = probe.children;
      for (var i = 0; i < kids.length; i++) {
        var cs = getComputedStyle(kids[i]), o = {};
        for (var j = 0; j < TOKENS.length; j++) {
          var v = parseFloat(cs.getPropertyValue(TOKENS[j][1]));
          o[TOKENS[j][0]] = isNaN(v) ? TOKENS[j][2] : v;
        }
        T[kids[i].getAttribute('data-pmh-kind')] = o;
      }
      tokensDirty = false;
      var fam = family();
      if (glowEl) glowEl.setAttribute('data-pmh-family', fam);
      if (frameEl) frameEl.setAttribute('data-pmh-family', fam);
    }
    function tk(kind) { return T[kind] || T.card; }
    /* The look's tokens are read after the frame's layout (the shell's PM_AFTER_LAYOUT, before its paint), where its
       style is already computed, and once the app is still again (PM_BUSY, js/11-motion-start.js): read in an
       animation frame callback, before that frame's style, the probe was the first reader of a look change's
       whole-page restyle (880 ms forced on a Glass Light NieR switch, P1000, Settings lane B5 trace; 703 ms on the
       frozen 25b13069be). Only the onboarding window does not hold it: the window shows the hover, and stays open for
       minutes. Until then a frame that needs the tokens reads them itself; the moves wait only while a cover hides the
       page (PM_LOOK_COVERED, tick), so no hover is held while it shows. */
    function covered() { var f = window.PM_LOOK_COVERED; try { return typeof f === 'function' && !!f(); } catch (_) { return false; } }
    function busy() {
      var f = window.PM_BUSY;
      try { if (typeof f === 'function') { var why = f(); return !!why && why !== 'onboarding'; } } catch (_) { /* below */ }
      return covered();
    }
    function retokenNextFrame() {
      tokensDirty = true; rectsDirty = geomDirty = true;   /* a look change can change every box's size */
      lookGen++;                                           /* ...and every target's own proxy shape (prefetch) */
      if (tokenFrame) return;
      var retokenFrame = function () {
        if (busy()) { raf(function () { window.PM_AFTER_LAYOUT(retokenFrame); }); return; }
        tokenFrame = 0;
        if (tokensDirty) readTokens();
        if (isReduced()) snapMagnets();
        stampSoon(300);
        if (hover || springs.size || lit.size) { moved = true; start(); }
      };
      /* (the window shows the hover: a look's reveal over it never holds this read, PM_AFTER_LAYOUT.own) */
      if (typeof window.PM_AFTER_LAYOUT === 'function') { if (window.PM_AFTER_LAYOUT.own) window.PM_AFTER_LAYOUT.own(retokenFrame); tokenFrame = 1; window.PM_AFTER_LAYOUT(retokenFrame); }
      else tokenFrame = raf(retokenFrame);
    }

    /* ---- the loop ---- */
    function start() { if (!running) { running = true; lastT = performance.now(); raf(tick); } }

    function tick(now) {
      /* under a look's cover, or while a look change's post-layout retoken is already queued for this frame, hold reads
         until layout finishes so we never force a whole-page restyle before the browser's own pass */
      if (covered() || root.hasAttribute('data-o55-vt-still') || root.hasAttribute('data-pm-page-transition')) { lastT = now; raf(tick); return; }
      if (tokensDirty && tokenFrame) { lastT = now; running = false; return; }
      var t0 = performance.now();
      phase.tokens = phase.scope = false; phase.rects = stats.rects;
      try { frame(now); } catch (err) {
        stats.errors++;
        if (stats.errors < 4) { try { console.warn('[pmh] frame failed:', err); } catch (_) {} }
        running = false; return;
      }
      var ms = performance.now() - t0;
      stats.frames++; stats.lastFrameMs = Math.round(ms * 1000) / 1000; stats.totalMs += ms;
      stats.hist[ms < 1 ? 'lt1' : ms < 2 ? 'lt2' : ms < 4 ? 'lt4' : ms < 8 ? 'lt8' : 'ge8']++;
      if (ms > stats.maxFrameMs) stats.maxFrameMs = stats.lastFrameMs;
      /* the last few frames over 4 ms, with what they did (a token read or a rect read flushes style the page had
         left dirty, so that cost is the page's pending style, met early in the frame) */
      if (ms > 4) {
        stats.slow.push({ ms: stats.lastFrameMs, tokens: phase.tokens, scope: phase.scope, rects: stats.rects - phase.rects, cands: cands.length });
        if (stats.slow.length > 6) stats.slow.shift();
      }
    }

    function frame(now) {
      var dt = Math.min(1 / 30, Math.max(1 / 240, (now - lastT) / 1000 || 1 / 60));
      lastT = now;
      var reduced = isReduced(), rest = gestureRest(), calm = !rest && buttons !== 0;
      var wasMoved = moved; moved = false;

      /* READ ------------------------------------------------------------ */
      if (tokensDirty) readTokens();
      if (recheck) {
        recheck = false;
        popupOpen = anyPopup();
        if (have && !popupOpen) {
          var under = document.elementFromPoint(px, py);
          /* resolved again even when the element is the one met before: a look taken during a rest (plates still
             entering, pending or settling) may have resolved nothing for it */
          if (under) { hit = under; want = under.closest && under.closest(POPUP) ? null : resolve(under); lastHitEl = under; lastHitT = want; lastHitAt = now; }
        }
        /* the target under the pointer comes from elementFromPoint above; a resolved target without a box (its page
           went away while the pointer was outside or over a menu) never stays: only the wanted one is tested, so a hover
           left on a box that was hidden never cancels the new target that took its place */
        if (want && !want.getClientRects().length) want = null;
      }
      var next = rest || !have || popupOpen ? null : (calm ? hover : want);
      if (!next && hover && have && !rest && hover.isConnected && inHoldBand(hover)) next = hover;
      if (next && !next.isConnected) next = null;
      var enter = next !== hover;
      if (next) {
        if (enter || scopeDirty || scopeMode !== 'hover' || !candOf(next)) {
          /* the scope already holds the target (the gap scope of its container, or a neighbour's scope): keep it */
          if (!scopeDirty && candOf(next) && scopeEl && scopeEl.contains(next)) scopeMode = 'hover';
          else buildScope(next, false);
        }
      } else if (have && !rest && hit && hit.isConnected && (scopeDirty || scopeMode !== 'gap' || scopeScan !== hit) && !calm) {
        if (!scopeDirty && scopeScan === hit) scopeMode = 'gap';   /* the gap of the container the hover scope scanned: the same list */
        else if (!scopeDirty && scopeScan && scopeScan.contains(hit) && cands.length < CAP) {
          /* a gap inside the scanned container (the grid between two cards): its targets are the list's own subset, with
             their rects (the scope element and its observer stay) */
          cands = cands.filter(function (c) { return hit.contains(c.el); });
          scopeScan = hit; scopeMode = 'gap';
        } else buildScope(hit, true);
      }
      var cached = false, defer = false;
      if (next && enter) {
        var ns = st(next), nc = candOf(next);
        /* rects read within the last five seconds (and again after every frame that runs) are used as they are: an
           enter reads nothing, and the read after this frame corrects a box that moved without a scroll, resize or DOM
           change in the scope (each of those marks the rects dirty, and a dirty rect is read in the frame as before) */
        cached = !rectsDirty && !!nc && nc.w > 0 && now - rectsAt < 5000 && (ns.kind !== 'icon' || ns.box !== null) &&
          (!proxyWanted(ns.kind) || (ns.radius !== null && ns.gen === lookGen && !!ns.clippers && !!ns.vis));
        /* a target never measured (a new scope) while nothing moved: this frame writes its classes only and the read after
           the frame measures it, so this frame's :hover restyle is not forced early and then repeated; the light, plate,
           magnet and reticle start on the next frame. A box that may have moved (geomDirty) is read here, as before. */
        if (!cached) {
          defer = !geomDirty && (!nc || !nc.w);
          if (!defer) { prefetch(ns); rectsDirty = true; }
        }
        /* test API: how enters met their rects (cached = read nothing in the frame) */
        stats.enters[cached ? 'cached' : defer ? 'deferred' : !nc || !nc.w ? 'noRect' : now - rectsAt >= 5000 ? 'old' : 'dirty']++;
      }
      var reread = rectsDirty && !defer;
      if (reread) readRects();
      var hc = next ? candOf(next) : null;
      if (hc && !hc.w) hc = null;   /* not measured yet: no magnet, light or proxy until it is */
      /* the visible part (clipping ancestors' rects) is read with the rects, never on its own in a frame */
      var nst = next ? st(next) : null;
      if (!next || !hc || !proxyWanted(nst.kind)) visCache = null;
      else if (reread || !nst.vis) visCache = nst.vis = visibleRect(nst);
      else if (enter || !visCache) visCache = nst.vis;
      var vis = visCache;

      /* WRITE ----------------------------------------------------------- */
      if (kindQueue.length) flushKinds();
      if (enter) swapHover(hover, next, reduced);
      hover = next;
      if (hoverRO && roEl !== hover) { if (roEl) hoverRO.unobserve(roEl); roEl = hover; if (hover) hoverRO.observe(hover); }
      if (hover && (wasMoved || enter) && !st(hover).nomag) springs.add(st(hover));
      if (calm && hover) springs.add(st(hover));
      if (rest) { if (lit.size) clearField(); }
      else if (!calm && (wasMoved || enter || rest !== wasRest)) field(reduced);
      wasRest = rest;
      magnets(dt, reduced, calm);
      glowUpdate(hc, vis);
      var travelling = frameUpdate(hc, vis, dt, reduced, now);

      /* Do not immediately re-read every candidate rect via MessageChannel when this frame just ran readRects()
         (eliminates duplicate 2x getBoundingClientRect bursts during animations and look switches). */
      if (cached || defer || (!reread && enter) || (!reread && wasMoved && now - rectsAt > 1000)) afterFrameSoon();
      if (springs.size || travelling || moved) raf(tick); else running = false;
    }

    function inHoldBand(el) {
      var s = ST.get(el), h = s ? tk(s.kind).hold : 0, c = h > 0 ? candOf(el) : null;
      if (!c || !c.w) return false;
      return px >= c.l - h && px <= c.l + c.w + h && py >= c.t - h && py <= c.t + c.h + h &&
        !(px > c.l + h && px < c.l + c.w - h && py > c.t + h && py < c.t + c.h - h);
    }
    function swapHover(prev, next, reduced) {
      if (prev && prev.isConnected) {
        var ps = st(prev);
        prev.classList.remove('pmh-on'); stats.writes++;
        var out = tk(ps.kind).outMs;
        if (!reduced && out > 0) {
          prev.classList.add('pmh-out');
          clearTimeout(ps.outTimer);
          ps.outTimer = setTimeout(function () { ps.outTimer = 0; prev.classList.remove('pmh-out'); }, out);
        }
        springs.add(ps);
      }
      if (next) {
        var s = st(next);
        if (s.outTimer) { clearTimeout(s.outTimer); s.outTimer = 0; next.classList.remove('pmh-out'); }
        next.classList.add('pmh-on'); stats.writes++;
      }
    }

    /* ---- field ---- */
    function setI(s, i) {
      if (Math.abs(i - s.fi) >= 0.01 || (i === 0 && s.fi !== 0)) {
        if (i === 0) s.el.style.removeProperty('--pmh-i'); else s.el.style.setProperty('--pmh-i', i.toFixed(2));
        s.fi = i; stats.writes++;
      }
    }
    function setPos(s, c, x, y, mask) {
      if (Math.abs(x - s.fx) < 0.5 && Math.abs(y - s.fy) < 0.5) return;
      var es = s.el.style;
      if (mask & 1) { es.setProperty('--pmh-x', x.toFixed(1) + 'px'); es.setProperty('--pmh-y', y.toFixed(1) + 'px'); }
      if (mask & 2) {
        es.setProperty('--pmh-px', Math.min(100, Math.max(0, x / c.w * 100)).toFixed(1) + '%');
        es.setProperty('--pmh-py', Math.min(100, Math.max(0, y / c.h * 100)).toFixed(1) + '%');
      }
      if (mask & 4) {
        es.setProperty('--pmh-dx', Math.max(-1, Math.min(1, (x - c.w / 2) / (c.w / 2))).toFixed(3));
        es.setProperty('--pmh-dy', Math.max(-1, Math.min(1, (y - c.h / 2) / (c.h / 2))).toFixed(3));
      }
      s.fx = x; s.fy = y; stats.writes++;
    }
    function unlight(s) {
      var es = s.el.style;
      if (s.fi !== 0 || !isNaN(s.fx)) {
        ['--pmh-i', '--pmh-x', '--pmh-y', '--pmh-px', '--pmh-py', '--pmh-dx', '--pmh-dy'].forEach(function (n) { es.removeProperty(n); });
        stats.writes++;
      }
      s.fi = 0; s.fx = s.fy = NaN;
      if (s.near) { s.el.classList.remove('pmh-near'); s.near = false; stats.writes++; }
    }
    function clearField() { lit.forEach(unlight); lit.clear(); }
    function field(reduced) {
      var now = new Set();
      if (have) {
        for (var k = 0; k < cands.length; k++) {
          var c = cands[k];
          if (!c.w || !c.h) continue;
          var tok = tk(c.kind);
          if (!tok.field) continue;
          var isHover = c.el === hover;
          if (reduced && !isHover) continue;
          var s0 = ST.get(c.el), ox = s0 ? s0.wx : 0, oy = s0 ? s0.wy : 0;
          var l = c.l + ox, t = c.t + oy, r = l + c.w, b = t + c.h, i;
          if (isHover) {
            if (reduced) i = 1;
            else {
              var depth = Math.min(px - l, r - px, py - t, b - py);
              i = tok.edge + (1 - tok.edge) * Math.min(1, Math.max(0, depth) / Math.max(1, tok.ramp));
            }
          } else {
            if (!tok.near || tok.bleed <= 0) continue;
            if (px < l - tok.bleed || px > r + tok.bleed || py < t - tok.bleed || py > b + tok.bleed) continue;
            var dx = Math.max(l - px, 0, px - r), dy = Math.max(t - py, 0, py - b), d = Math.sqrt(dx * dx + dy * dy);
            i = d >= tok.bleed ? 0 : tok.edge * (tok.bleed - d) / tok.bleed;
          }
          if (i <= 0.004) continue;
          var s = st(c.el);
          now.add(s);
          setI(s, i);
          if (!reduced && tok.pos) setPos(s, c, px - l, py - t, tok.pos);
          var nearNow = !isHover;
          if (nearNow !== s.near) { s.el.classList.toggle('pmh-near', nearNow); s.near = nearNow; stats.writes++; }
        }
      }
      lit.forEach(function (s) { if (!now.has(s)) unlight(s); });
      lit = now;
    }

    /* ---- magnet ---- */
    function snapMagnets() {
      springs.forEach(function (s) {
        s.x = s.y = s.vx = s.vy = 0;
        if (s.wx || s.wy) { s.el.style.translate = ''; s.wx = s.wy = 0; stats.writes++; }
        if (s.mv) { s.el.classList.remove('pmh-mv'); s.mv = false; }
      });
      springs.clear();
    }
    function magnets(dt, reduced, calm) {
      springs.forEach(function (s) {
        var tok = tk(s.kind), tx = 0, ty = 0;
        if (s.el === hover && have && !reduced && !calm && !s.nomag && s.el.isConnected) {
          var c = candOf(s.el);
          if (c && c.w && c.h) {
            var m = Math.min(tok.mag, Math.min(c.w, c.h) * tok.magK) * tok.gain;
            if (m > 0) {
              tx = Math.max(-1, Math.min(1, (px - (c.l + c.w / 2)) / (c.w / 2))) * m;
              ty = Math.max(-1, Math.min(1, (py - (c.t + c.h / 2)) / (c.h / 2))) * m;
            }
          }
        }
        if (reduced) { s.x = tx; s.y = ty; s.vx = s.vy = 0; }
        else {
          s.vx += (tok.stiff * (tx - s.x) - tok.damp * s.vx) * dt;
          s.vy += (tok.stiff * (ty - s.y) - tok.damp * s.vy) * dt;
          s.x += s.vx * dt; s.y += s.vy * dt;
        }
        var settled = Math.abs(tx - s.x) < 0.05 && Math.abs(ty - s.y) < 0.05 && Math.abs(s.vx) < 0.5 && Math.abs(s.vy) < 0.5;
        if (settled) { s.x = tx; s.y = ty; s.vx = s.vy = 0; }
        var writeNow = true;
        if (tok.hz > 0 && !settled) { s.acc += dt; if (s.acc < 1 / tok.hz) writeNow = false; else s.acc = 0; }
        if (writeNow) {
          var q = tok.step > 0 ? tok.step : 0.05;
          var wx = Math.round(s.x / q) * q, wy = Math.round(s.y / q) * q;
          if (wx !== s.wx || wy !== s.wy) {
            if (!s.mv && (wx || wy)) { s.el.classList.add('pmh-mv'); s.mv = true; }
            s.el.style.translate = (wx || wy) ? wx.toFixed(2) + 'px ' + wy.toFixed(2) + 'px' : '';
            s.wx = wx; s.wy = wy; stats.writes++;
          }
        }
        if (settled) {
          if (!tx && !ty) {
            if (s.wx || s.wy) { s.el.style.translate = ''; s.wx = s.wy = 0; stats.writes++; }
            if (s.mv) { s.el.classList.remove('pmh-mv'); s.mv = false; stats.writes++; }
          }
          springs.delete(s);
        }
      });
    }

    /* ---- proxies ---- */
    var glowEl = null, GL = [], glowCur = -1, glowLastOff = 1;
    var frameEl = null, FR = { fresh: false, press: false, on: false, x: 0, y: 0, w: 0, h: 0, vx: 0, vy: 0, vw: 0, vh: 0, acc: 0, offAt: -1e9, travel: false, clip: '', host: null, variant: null };
    function proxyWanted(kind) { var t = tk(kind); return !!(t.glow || t.frame); }
    function proxyShown() { return !!(glowCur >= 0 || FR.on); }
    var clipMemo = new WeakMap();   /* ancestor -> 1 clips, 2 clips and is fixed, 3 is fixed, 0 neither (siblings share them) */
    function clippersOf(el) {
      var out = [];
      for (var a = el.parentElement; a && a !== document.body && a !== root; a = a.parentElement) {
        var m = clipMemo.get(a);
        if (m === undefined) {
          var cs = getComputedStyle(a), clips = /(hidden|auto|scroll|clip)/.test(cs.overflowX + cs.overflowY), fx = cs.position === 'fixed';
          m = (clips ? 1 : 0) + (fx ? 2 : 0); clipMemo.set(a, m);
        }
        if (m & 1) out.push(a);
        if (m & 2) break;
      }
      return out;
    }
    function visibleRect(s, memo) {
      var v = { l: -1e9, t: -1e9, r: 1e9, b: 1e9 };
      var list = s.clippers || [];
      for (var i = 0; i < list.length; i++) {
        var r = memo && memo.get(list[i]);
        if (!r) { r = list[i].getBoundingClientRect(); stats.rects++; if (memo) memo.set(list[i], r); }
        if (r.left > v.l) v.l = r.left; if (r.top > v.t) v.t = r.top;
        if (r.right < v.r) v.r = r.right; if (r.bottom < v.b) v.b = r.bottom;
      }
      return v;
    }
    function boxFor(c) {
      var s = ST.get(c.el), b = s && s.boxR ? s.boxR : { l: c.l, t: c.t, w: c.w, h: c.h }, q = s && s.inset;
      return q ? { l: b.l + q[3], t: b.t + q[0], w: Math.max(0, b.w - q[1] - q[3]), h: Math.max(0, b.h - q[0] - q[2]) } : b;
    }
    function clipFor(b, v, reach) {
      if (!v) return '';
      if (v.r <= v.l || v.b <= v.t || v.r <= b.l - reach || v.l >= b.l + b.w + reach || v.b <= b.t - reach || v.t >= b.t + b.h + reach) return 'hide';
      var it = Math.max(-reach, v.t - b.t), ir = Math.max(-reach, b.l + b.w - v.r), ib = Math.max(-reach, b.t + b.h - v.b), il = Math.max(-reach, v.l - b.l);
      if (it === -reach && ir === -reach && ib === -reach && il === -reach) return '';
      return 'inset(' + it.toFixed(0) + 'px ' + ir.toFixed(0) + 'px ' + ib.toFixed(0) + 'px ' + il.toFixed(0) + 'px)';
    }
    function placeBox(el, memo, b, radius, clip, snap) {
      var es = el.style;
      if (snap) {
        var d = window.devicePixelRatio || 1, sl = Math.round(b.l * d) / d, sr = Math.round(b.t * d) / d;
        b = { l: sl, t: sr, w: Math.round((b.l + b.w) * d) / d - sl, h: Math.round((b.t + b.h) * d) / d - sr };
      }
      /* the standalone translate, never transform: a look may scale a proxy (the control marker's press), and the
         scale property composes inside translate, around the proxy's own centre, but outside transform */
      var tr = b.l.toFixed(1) + 'px ' + b.t.toFixed(1) + 'px';
      if (memo.tr !== tr) { es.translate = tr; memo.tr = tr; stats.writes++; }
      var w = Math.round(b.w * 2) / 2, h = Math.round(b.h * 2) / 2;
      if (memo.w !== w) { es.width = w + 'px'; memo.w = w; stats.writes++; }
      if (memo.h !== h) { es.height = h + 'px'; memo.h = h; stats.writes++; }
      if (radius !== undefined && memo.radius !== radius) { es.borderRadius = radius; memo.radius = radius; stats.writes++; }
      if (memo.clip !== clip) { es.clipPath = clip; memo.clip = clip; stats.writes++; }
    }
    function ensureGlow() {
      if (glowEl || !document.body) return glowEl;
      glowEl = document.createElement('div');
      glowEl.id = 'pmh-glow'; glowEl.setAttribute('aria-hidden', 'true');
      glowEl.setAttribute('data-pmh-family', family()); glowEl.setAttribute('data-pmh-kind', 'card');
      for (var i = 0; i < 2; i++) {
        var l = document.createElement('i'); l.setAttribute('data-pmh-kind', 'card'); glowEl.appendChild(l);
        GL.push({ el: l, host: null, on: false, memo: {} });
      }
      document.body.appendChild(glowEl);
      return glowEl;
    }
    function hideBoardProxies(board) {
      GL.forEach(function (layer, i) {
        if (!layer.host || !board.contains(layer.host)) return;
        layer.el.classList.add('pmh-proxy-cut');
        glowOn(layer, false);
        layer.host = null;
        if (glowCur === i) { glowLastOff = i; glowCur = -1; }
        stats.writes++;
      });
      if (FR.host && board.contains(FR.host)) {
        frameEl.classList.add('pmh-proxy-cut');
        frameOff(-Infinity);
        FR.host = null; FR.offAt = -Infinity;
        stats.writes++;
      }
    }
    function glowOn(L, on) {
      if (L.on === on) return;
      if (on) L.el.classList.remove('pmh-proxy-cut');
      L.el.classList.toggle('pmh-glow-on', on); L.on = on; stats.writes++;
    }
    function glowUpdate(hc, vis) {
      var s = hover ? st(hover) : null, tok = s ? tk(s.kind) : null;
      var target = s && tok.glow && hc ? hover : null;
      var cur = glowCur >= 0 ? GL[glowCur] : null;
      if (cur && cur.host !== target) {
        /* the old layer fades out where it is (its host is kept, so a quick return re-lights the same layer) */
        glowOn(cur, false); glowLastOff = glowCur; glowCur = -1; cur = null;
      }
      if (!target || !ensureGlow()) return;
      if (!cur) {
        glowCur = GL[0].host === target ? 0 : GL[1].host === target ? 1 : 1 - glowLastOff;
        cur = GL[glowCur]; cur.host = target;
        if (cur.el.getAttribute('data-pmh-kind') !== s.kind) { cur.el.setAttribute('data-pmh-kind', s.kind); glowEl.setAttribute('data-pmh-kind', s.kind); }
        /* the layer takes its host's variant too: Retro's afterimage on a switcher's item is the chip's phosphor */
        if (cur.el.getAttribute('data-pmh-variant') !== (s.variant || null)) { if (s.variant) cur.el.setAttribute('data-pmh-variant', s.variant); else cur.el.removeAttribute('data-pmh-variant'); }
      }
      var b = boxFor(hc), clip = clipFor(b, vis, tok.glowReach);
      placeBox(cur.el, cur.memo, b, s.radius, clip === 'hide' ? '' : clip, tok.snap);
      glowOn(cur, clip !== 'hide');
    }
    function ensureFrame() {
      if (frameEl || !document.body) return frameEl;
      frameEl = document.createElement('div');
      frameEl.id = 'pmh-frame'; frameEl.setAttribute('aria-hidden', 'true');
      frameEl.setAttribute('data-pmh-family', family()); frameEl.setAttribute('data-pmh-kind', 'card');
      for (var i = 0; i < 4; i++) frameEl.appendChild(document.createElement('i'));
      document.body.appendChild(frameEl);
      return frameEl;
    }
    var frameMemo = {};
    /* one discrete step of the way (whole pixels, at least one), landing exactly once it is within 1.5 px */
    function stepTo(cur, goal, k) {
      var d = goal - cur;
      if (Math.abs(d) < 1.5) return goal;
      var m = Math.round(d * k);
      return cur + (Math.abs(m) >= 1 ? m : (d > 0 ? 1 : -1));
    }
    function frameOff(now) {
      if (!FR.on) return;
      frameEl.classList.remove('pmh-frame-on', 'pmh-frame-travel', 'pmh-frame-press');
      FR.on = FR.travel = FR.press = false; FR.offAt = now; stats.writes++;
    }
    function frameUpdate(hc, vis, dt, reduced, now) {
      var s = hover ? st(hover) : null, tok = s ? tk(s.kind) : null;
      var target = s && tok.frame && hc ? hover : null;
      if (!target) {
        frameOff(now); // Keep its last host while the frame's opacity can still be visible.
        return false;
      }
      ensureFrame();
      if (!frameEl) return false;
      var b = boxFor(hc), gx = b.l + (tok.follow ? s.wx : 0), gy = b.t + (tok.follow ? s.wy : 0), gw = b.w, gh = b.h;
      var far = false;
      if (!FR.on || FR.host !== target) {
        if (frameEl.getAttribute('data-pmh-kind') !== s.kind) frameEl.setAttribute('data-pmh-kind', s.kind);
        far = tok.fmax > 0 && Math.max(Math.abs(gx - FR.x), Math.abs(gy - FR.y)) > tok.fmax;
        FR.host = target;
      }
      /* the variant is the look's (prefetch reads it again after a look change), so it is checked on every frame, not
         only when the frame meets a new target: a tab hovered through a look change kept the last look's variant */
      if ((s.variant || null) !== FR.variant) {
        FR.variant = s.variant || null;
        if (FR.variant) frameEl.setAttribute('data-pmh-variant', FR.variant); else frameEl.removeAttribute('data-pmh-variant');
        stats.writes++;
      }
      var snap = reduced || far || !FR.on && now - FR.offAt > tok.fsnap;
      /* .pmh-frame-new: the frame met this target anew (placed, not travelled), so a look can play an arrival there;
         it stays until the frame next travels */
      if (snap !== FR.fresh && (snap || FR.x !== gx || FR.y !== gy)) { frameEl.classList.toggle('pmh-frame-new', snap); FR.fresh = snap; stats.writes++; }
      if (!FR.on) { FR.on = true; frameEl.classList.remove('pmh-proxy-cut'); frameEl.classList.add('pmh-frame-on'); stats.writes++; }
      if (snap) { FR.x = gx; FR.y = gy; FR.w = gw; FR.h = gh; FR.vx = FR.vy = FR.vw = FR.vh = 0; }
      else if (tok.fhz > 0) {
        FR.acc += dt;
        if (FR.acc >= 1 / tok.fhz) {
          FR.acc = 0;
          var k = Math.max(0.05, Math.min(1, tok.fk));
          FR.x = stepTo(FR.x, gx, k); FR.y = stepTo(FR.y, gy, k); FR.w = stepTo(FR.w, gw, k); FR.h = stepTo(FR.h, gh, k);
        }
      } else {
        var ks = tok.fstiff, kd = tok.fdamp, p0 = s.contain ? [FR.x, FR.y, FR.x + FR.w, FR.y + FR.h] : null;
        FR.vx += (ks * (gx - FR.x) - kd * FR.vx) * dt; FR.vy += (ks * (gy - FR.y) - kd * FR.vy) * dt;
        FR.vw += (ks * (gw - FR.w) - kd * FR.vw) * dt; FR.vh += (ks * (gh - FR.h) - kd * FR.vh) * dt;
        FR.x += FR.vx * dt; FR.y += FR.vy * dt; FR.w += FR.vw * dt; FR.h += FR.vh * dt;
        /* --pmh-contain (FO-194): each edge comes in on the spring and stops at the target's edge when it reaches it instead
           of overshooting it, so the marker never passes the box it travels to (Friendly's page tabs, 2 px apart: the
           overshoot lay over the next tab). Only an edge that crossed its target in this step stops: one still moving away
           from a target that has just changed behind it (a quick reversal, Home -> Projects -> Home) turns on the spring as
           before; stopping it by the sign of its speed put every edge on the new target at once (34.6 px in one frame,
           FO-194 round 2) */
        if (p0) {
          var e0 = [FR.x, FR.y, FR.x + FR.w, FR.y + FR.h], v0 = [FR.vx, FR.vy, FR.vx + FR.vw, FR.vy + FR.vh], g0 = [gx, gy, gx + gw, gy + gh];
          for (var ei = 0; ei < 4; ei++) if ((p0[ei] - g0[ei]) * (e0[ei] - g0[ei]) < 0) { e0[ei] = g0[ei]; v0[ei] = 0; }
          FR.x = e0[0]; FR.y = e0[1]; FR.w = e0[2] - e0[0]; FR.h = e0[3] - e0[1]; FR.vx = v0[0]; FR.vy = v0[1]; FR.vw = v0[2] - v0[0]; FR.vh = v0[3] - v0[1];
        }
        if (Math.abs(gx - FR.x) < 0.3 && Math.abs(gy - FR.y) < 0.3 && Math.abs(gw - FR.w) < 0.3 && Math.abs(gh - FR.h) < 0.3 &&
            Math.abs(FR.vx) + Math.abs(FR.vy) + Math.abs(FR.vw) + Math.abs(FR.vh) < 2) {
          FR.x = gx; FR.y = gy; FR.w = gw; FR.h = gh; FR.vx = FR.vy = FR.vw = FR.vh = 0;
        }
      }
      var travel = FR.x !== gx || FR.y !== gy || FR.w !== gw || FR.h !== gh;
      if (travel !== FR.travel) { frameEl.classList.toggle('pmh-frame-travel', travel); FR.travel = travel; stats.writes++; }
      var clip = clipFor({ l: gx, t: gy, w: gw, h: gh }, vis, tok.freach);
      placeBox(frameEl, frameMemo, { l: FR.x, t: FR.y, w: FR.w, h: FR.h }, s.radius, clip === 'hide' ? 'inset(50%)' : (travel ? '' : clip), tok.snap);
      return travel;
    }

    /* ---- listeners ---- */
    var PM = window.PM7_PMOVE;
    if (!PM || typeof PM.push !== 'function') {
      /* the shared dispatcher (pm6-js-globals, kept by build.py's patch) is missing: make it, once */
      PM = window.PM7_PMOVE = [];
      document.addEventListener('pointermove', function (e) {
        var hooks = window.PM7_PMOVE;
        for (var i = 0; i < hooks.length; i++) { try { hooks[i](e); } catch (err) {} }
      });
    }
    PM.push(onMove);
    document.addEventListener('pointerout', onLeave);
    /* the press: .pmh-frame-press on the frame while the primary button is held on the target it marks (a look draws its
       control marker pressed in), dropped on release, cancel, or when the frame leaves */
    function pressFrame(on) {
      if (on === FR.press || !frameEl) return;
      if (on && !FR.on) return;
      frameEl.classList.toggle('pmh-frame-press', on); FR.press = on; stats.writes++;
    }
    document.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'touch') return;
      if (e.button === 0 && FR.on && FR.host && e.target && FR.host.contains(e.target)) pressFrame(true);
      buttons = e.buttons | 0 || 1;
      if (hover) { springs.add(st(hover)); start(); }
      recheckSoon();
    }, { capture: true, passive: true });
    document.addEventListener('pointerup', function (e) { pressFrame(false); buttons = e.buttons | 0; recheckSoon(); }, { capture: true, passive: true });
    document.addEventListener('pointercancel', function () { pressFrame(false); }, { capture: true, passive: true });
    /* A click's answer can move or resize the boxes under a resting pointer: a long home tab chosen grows to its whole
       label and its neighbours give way, a rail tab chosen shows its label. The app draws that a frame or two after the
       click, and some answers animate, so the scope's rects are read again the frame after next and once more when a
       short transition has ended (afterFrame moves the marker only if a box changed). The marker stayed on the tab's old
       box until the pointer moved (2026-10-28 review, astra). */
    document.addEventListener('click', function () {
      recheckSoon();
      if (!hover && !proxyShown()) return;
      requestAnimationFrame(function () { requestAnimationFrame(afterFrameSoon); });
      setTimeout(afterFrameSoon, 450);
    }, { capture: true, passive: true });
    /* a character typed into a text field (the terminal's input, a search box) cannot change what is under the pointer:
       no frame for it, so typing costs the engine nothing; Enter, Escape, Tab, shortcuts and keys on anything else
       look again */
    document.addEventListener('keydown', function (e) {
      var t = e.target;
      if (e.key && e.key.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey && t &&
          (t.isContentEditable || t.tagName === 'INPUT' || t.tagName === 'TEXTAREA')) return;
      recheckSoon();
    }, { capture: true, passive: true });
    window.addEventListener('scroll', function (e) {
      /* only a scroller around the scope moves its boxes (the demo chat stream scrolls on its own all the time) */
      var t = e.target;
      if (scopeEl && t && t !== document && t !== root && t !== document.body && !(t.contains && t.contains(scopeEl))) return;
      rectsDirty = geomDirty = true;   /* also with nothing lit: the cached rects of the scope are stale now */
      if (!hover && !lit.size && !proxyShown()) return;
      moved = true; start();
    }, { capture: true, passive: true });
    window.addEventListener('resize', function () {
      scopeDirty = rectsDirty = geomDirty = true;
      clipMemo = new WeakMap();
      cands.forEach(function (c) { var s = ST.get(c.el); if (s) s.clippers = null; });
      if (hover || lit.size) { moved = true; start(); }
    }, { passive: true });
    if (typeof MutationObserver === 'function') {
      /* every record in a batch counts: a look attribute written in the same task as a page change ending (or a Usage
         moment) once returned before the rest's end was seen, so the card under a resting pointer was never looked
         at again after the page came back (hover14 bug 1, intermittent: F1-cover on the M3, Nas1 under load) */
      new MutationObserver(function (muts) {
        var look = false, rest = false;
        for (var i = 0; i < muts.length; i++) {
          var an = muts[i].attributeName;
          if (an === 'data-pmu-moment' || an === 'data-pm-page-transition') rest = true; else look = true;
        }
        if (look) retokenNextFrame();
        if (rest) {
          if (!gestureRest()) restEnded();
          else if (hover || springs.size || lit.size) { moved = true; start(); }
        }
      }).observe(root, { attributes: true, attributeFilter: ['data-theme', 'data-motion', 'data-o55-nier', 'data-o55-nier-parts', 'data-pmh-soft', 'data-pmu-moment', 'data-pm-page-transition'] });
      if (document.body) {
        new MutationObserver(function () {
          var r = gestureRest();
          var ended = bodyRest && !r;
          if (r !== bodyRest) { bodyRest = r; rectsDirty = geomDirty = true; }   /* a resize or drag gesture moves boxes */
          if (ended && !r) restEnded();
          else if (r !== wasRest && (hover || springs.size || lit.size)) { moved = true; start(); }
        }).observe(document.body, { attributes: true, attributeFilter: ['class'] });
      }
    }
    if (reduceMq) {
      var mqChange = function () { retokenNextFrame(); };
      if (reduceMq.addEventListener) reduceMq.addEventListener('change', mqChange); else if (reduceMq.addListener) reduceMq.addListener(mqChange);
    }

    /* Ahead of time, at idle: every outermost target gets its data-pmh-kind (and the kind cache its value), a few per idle
       callback so the restyle a kind attribute brings (the per-kind pseudo-element appears) is spread over idle frames
       instead of landing in the first hover frame near a box; and the proxies the look uses are made, so their layers
       exist before the first hover. Again after a look change and whenever a frame meets a target not stamped yet (new
       DOM). */
    var stampTimer = 0, stampNext = null, stampWalk = null, stampBusy = false, stampLast = null, stampLastSkip = false, stampUp = null;
    var stampRegion = null, stampRegionTimes = 0;
    function stampSoon(ms) {
      if (stampTimer || stampBusy) return;
      stampTimer = setTimeout(function () { stampTimer = 0; idle(stampRun); }, ms || 700);
    }
    /* In idle slices of at most ~4 ms, as a walk of the page in document order that can stop and go on: the look's
       tokens and the glow and frame layers in the first slice, then each element tried against the targets, the
       inside of a target stamped (or one already stamped) skipped whole. One search of the whole ~21k-element page
       ran in a single idle callback, 28 ms on Nas1, and a click landing in it waited (F2 idle-slice census). The same
       outermost targets get the same kinds, in the same order. */
    function stampAfter(el) {   /* the next element after el and everything inside it */
      var w = stampWalk;
      w.currentNode = el;
      var s = w.nextSibling();
      if (s) return s;
      w.currentNode = el;
      while (w.parentNode()) { s = w.nextSibling(); if (s) return s; }
      return null;
    }
    /* where a walk goes on when the element it stopped at has been taken out of the page: after the last element it
       looked at, or else from the stopped element's nearest ancestor still in the page (what is stamped there already is
       passed over). It started again from the top, and under steady churn (a streaming terminal, Usage's live beats) it
       could keep starting again (landing review SH5-1). A region replaced under the walk again and again (a list drawn
       anew each frame) is walked twice at most and then passed, so every walk ends; a target missed by a move or a
       passed region is still stamped when a frame meets it. */
    function stampResume() {
      var w = stampWalk;
      stats.stampResumes = (stats.stampResumes || 0) + 1;
      if (stampLast && stampLast.isConnected) { w.currentNode = stampLast; return stampLastSkip ? stampAfter(stampLast) : w.nextNode(); }
      for (var i = 0; stampUp && i < stampUp.length; i++) {
        var a = stampUp[i];
        if (!a.isConnected) continue;
        if (a !== stampRegion) { stampRegion = a; stampRegionTimes = 0; }
        if (++stampRegionTimes > 2 && a !== document.body && a !== document.documentElement) { stats.stampPassed = (stats.stampPassed || 0) + 1; stampRegion = null; return stampAfter(a); }
        w.currentNode = a; return w.nextNode();
      }
      w.currentNode = document.documentElement; return w.nextNode();
    }
    function stampRun(dl) {
      if (!document.body) return;
      var t0 = performance.now();
      var spent = function () { return performance.now() - t0 > 4 || (dl && dl.timeRemaining && dl.timeRemaining() < 2); };
      if (!stampBusy) {
        if (tokensDirty) readTokens();
        var g = false, f = false;
        for (var k in T) { if (T[k].glow) g = true; if (T[k].frame) f = true; }
        if (g) ensureGlow();
        if (f) ensureFrame();
        stampBusy = true; solidSkipped = false; stampLast = null; stampUp = null; stampRegion = null;
        stampWalk = document.createTreeWalker(document.documentElement, NodeFilter.SHOW_ELEMENT);
        stampNext = stampWalk.nextNode();
        if (spent()) { idle(stampRun); return; }
      } else if (stampNext && !stampNext.isConnected) stampNext = stampResume();
      var n = 0, el = stampNext;
      while (el) {
        var next, skip = false;
        if (solidHeld(el)) { solidSkipped = true; next = stampAfter(el); skip = true; }
        else if (el.matches(SEL) && valid(el)) {
          if (!el.hasAttribute('data-pmh-kind')) { el.setAttribute('data-pmh-kind', kindOf(el)); stats.writes++; stats.stamped = (stats.stamped || 0) + 1; n++; }
          next = stampAfter(el); skip = true;
        } else { stampWalk.currentNode = el; next = stampWalk.nextNode(); }
        stampLast = el; stampLastSkip = skip;
        el = next;
        if (n >= 12 || spent()) break;
      }
      stampNext = el;
      stampUp = null;
      if (el) { stampUp = []; for (var up = el.parentElement; up; up = up.parentElement) stampUp.push(up); }
      for (var q = kindQueue.length - 1; q >= 0; q--) if (kindQueue[q].hasAttribute('data-pmh-kind')) kindQueue.splice(q, 1);
      if (el) idle(stampRun); else { stampBusy = false; stampWalk = null; stampLast = null; stampUp = null; stats.stampRuns = (stats.stampRuns || 0) + 1; if (solidSkipped && !root.hasAttribute('data-o55-solid')) { solidSkipped = false; stampSoon(300); } }
    }

    /* software rendering: asked twice, late and off the main thread (the worker answers within a few seconds; where no
       worker can ask, the main-thread probe would cost about 210 ms, so it is not asked at all) */
    function askSoft() {
      try {
        if (!M || typeof M.softwareRendered !== 'function' || typeof Worker !== 'function' || typeof OffscreenCanvas !== 'function') return;
        var soft = !!M.softwareRendered();
        if (soft !== root.hasAttribute('data-pmh-soft')) { if (soft) root.setAttribute('data-pmh-soft', ''); else root.removeAttribute('data-pmh-soft'); }
      } catch (_) {}
    }
    /* idle work goes through the page's one admission (PM_BUSY.idle, 11-motion-start.js): never inside a held drag (F3-3) */
    var solidSkipped = false;
    var idle = function (fn) {
      var B = window.PM_BUSY;
      if (B && typeof B.idle === 'function') { B.idle(fn, 1500, { onb: true }); return; }
      if (window.requestIdleCallback) window.requestIdleCallback(fn, { timeout: 1500 }); else setTimeout(fn, 0);
    };
    var flushSolidStamp = function () { if (solidSkipped && !root.hasAttribute('data-o55-solid') && !stampBusy && !stampTimer) { solidSkipped = false; stampSoon(300); } };
    window.addEventListener('o55:solid-off', flushSolidStamp);
    window.addEventListener('o55:onboarding-gone', flushSolidStamp);
    stampSoon(1200);
    setTimeout(function () { idle(askSoft); }, 2500);
    setTimeout(function () { idle(askSoft); }, 6500);

    /* ---- test API ---- */
    function desc(el) {
      if (!el) return null;
      return { tag: el.tagName.toLowerCase(), id: el.id || '', cls: String(el.className || '').slice(0, 80), kind: kindOf(el) };
    }
    window.PMH = {
      sel: SEL,
      kinds: JSON.parse(JSON.stringify(KINDS)),
      resolve: resolve,
      kindOf: function (el) { return el ? kindOf(el) : null; },
      retoken: function () { readTokens(); return JSON.parse(JSON.stringify(T)); },
      stamp: function () { return { busy: stampBusy, timer: !!stampTimer, stamped: stats.stamped || 0, resumes: stats.stampResumes || 0, passed: stats.stampPassed || 0, runs: stats.stampRuns || 0 }; },
      popups: function () { return { open: anyPopup(), kept: popups.size, watched: popWatch }; },
      stats: function () { var o = {}; for (var k in stats) o[k] = stats[k]; o.slow = stats.slow.slice(); o.hist = Object.assign({}, stats.hist); o.enters = Object.assign({}, stats.enters); o.totalMs = Math.round(stats.totalMs * 100) / 100; o.running = running; o.springs = springs.size; o.lit = lit.size; return o; },
      state: function () {
        var hs = hover ? ST.get(hover) : null;
        return {
          hover: desc(hover), translate: hs ? [hs.wx, hs.wy] : null, intensity: hs ? hs.fi : 0,
          near: Array.from(lit).filter(function (s) { return s.near; }).map(function (s) { return desc(s.el); }),
          running: running, springs: springs.size, scope: { mode: scopeMode, size: cands.length },
          rest: gestureRest(), calm: buttons !== 0, reduced: isReduced(), soft: root.hasAttribute('data-pmh-soft'),
          family: family(), glow: glowCur >= 0 && GL[glowCur].on, frame: FR.on, travelling: FR.travel, tokens: T
        };
      }
    };
  }
})();
