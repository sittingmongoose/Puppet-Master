"""Hosted-only patches for what the chat writes on the page's root (the port's fix lane, 2026-10-22).

chat56_layer.py applies HOSTED_CSS_PATCHES to the chat's stylesheets before scoping and HOSTED_JS_PATCHES to its scripts
before bundling, in the hosted build only, and fails the build when an `old` string does not occur exactly `count`
times; the standalone (5.6 Pro/build.py) never reads this file. pm7-port/js/05-page-root.js is the other half.

1. Rules on body:has(...): a divider drag (styles.css) and an editor revealed beside History (transcript-records.css);
   the two for a transient Activity Detail (activity-panel.css) went with that small form (DL-254). A :has() on
   <body> is checked again on every insertion anywhere in the page, and in PMConcept7 each check restyled the chat's
   hosts (about 890 elements, 50-70 ms a time, several times a second while a reply streams: chat patches, the
   hover-tag census, the dashboard's live widgets). Hosted they read body[data-pm56-drag] and
   [data-pm56-editor-revealed], which 05-page-root.js keeps current; the scoper keeps body state on body, so they stay
   body[...] .pm56-host ...
2. Custom properties written on <html>: --tx-hold-min (every frame of a turn's room hold, turn-stream.js), History's
   --ph-x, -y, -h, -pane and --ph-user-w (history.js), the Ask Card's --qs-ask-room (questions.js) and the dividers'
   --editor-w, --history-w, --activity-w (app.js). Every element of PMConcept7 inherits them, so each write restyled
   the whole page, and PMConcept7's Usage board re-fits every card whenever <html>'s style changes (its look key reads
   html[style]): 2.9 s of a 24 s live turn. Hosted they go to PM56_ROOT_STYLE, which writes them on the chat's hosts.
3. The Ask Card's dock height (questions.js setAskDock): --decision-h is read only by .chat-float, but trackAskDock wrote it
   on .chat-stage on every frame of a card's open or close morph (up to 1.2 s), and an inherited custom property
   changed on the stage restyled all of it each frame (about 900 elements, ~60 ms a frame hosted), so the close that
   clears the question ran ~1.2 s instead of ~0.5 s (Questions C*c / Q9 read it at 1.22 s). Hosted, the per-frame value
   goes on .chat-float alone and the settled one on the stage (PM56_DOCK_H, 05-page-root.js).
4. History's close (history.js closeDrawer) removed the drawer on a fixed timer (its motion time + 30 ms). Hosted, the
   first frame of the exit commits about 400 ms after the click (the click's own sync() and the next heartbeat force
   ~95 ms style and layout flushes each against PMConcept7's tree), so the timer fired with the transform transition
   still pending and the drawer vanished without moving. Hosted, the close finishes on the drawer's own transform
   transitionend, with the timer as a fallback (motion time + 600 ms; 30 ms when motion is off), and only while that
   same close is still the drawer's current one.

Entries: (file, old, new, count).
"""
from __future__ import annotations

_ROOT = 'window.PM56_ROOT_STYLE'

HOSTED_CSS_PATCHES = [
    ('styles.css', 'body:has(.resizer.dragging), body:has(.panel-resize.dragging) {', 'body[data-pm56-drag] {', 1),
    ('transcript-records.css', 'body:has(.workspace.editor-revealed) .history-flyout{',
     'body[data-pm56-editor-revealed] .history-flyout{', 1),
]

HOSTED_JS_PATCHES = [
    ('turn-stream.js', "document.documentElement.style.removeProperty('--tx-hold-min')",
     _ROOT + ".removeProperty('--tx-hold-min')", 1),
    ('turn-stream.js', "document.documentElement.style.setProperty('--tx-hold-min'",
     _ROOT + ".setProperty('--tx-hold-min'", 1),
    ('history.js', 'var s = document.documentElement.style;', 'var s = ' + _ROOT + ';', 1),
    ('history.js', "document.documentElement.style.setProperty('--ph-user-w'", _ROOT + ".setProperty('--ph-user-w'", 2),
    ('questions.js', "if (root.style.getPropertyValue('--qs-ask-room') !== v) root.style.setProperty('--qs-ask-room', v);",
     'if (' + _ROOT + ".getPropertyValue('--qs-ask-room') !== v) " + _ROOT + ".setProperty('--qs-ask-room', v);", 1),
    ('app.js', "document.documentElement.style.setProperty('--", _ROOT + ".setProperty('--", 3),
    ('app.js', "getComputedStyle(document.documentElement).getPropertyValue('--ph-user-w')",
     _ROOT + ".getPropertyValue('--ph-user-w')", 1),
    ('questions.js', '  function setAskDock(shell) {', '  function setAskDock(shell, frame) {', 1),
    ('questions.js', "    stage.style.setProperty('--decision-h', Math.round(h) + 'px');",
     "    window.PM56_DOCK_H(stage, Math.round(h) + 'px', frame);", 1),
    ('questions.js', '      setAskDock(shell);\n      if (shell[flag] && performance.now() - start < limit) requestAnimationFrame(tick);',
     '      setAskDock(shell, true);\n      if (shell[flag] && performance.now() - start < limit) requestAnimationFrame(tick);', 1),
    ('history.js', '    closeTimer = setTimeout(finishClose, ms + 30);',
     "    (function (fl) {\n"
     "      var my = fl.__pm56Close = (fl.__pm56Close || 0) + 1, done = false;\n"
     "      var fin = function (e) {\n"
     "        if (e && (e.target !== fl || e.propertyName !== 'transform')) return;\n"
     "        if (done) return; done = true;\n"
     "        fl.removeEventListener('transitionend', fin);\n"
     "        if (fl.__pm56Close !== my || !closing) return;\n"
     "        clearTimeout(closeTimer); finishClose();\n"
     "      };\n"
     "      fl.addEventListener('transitionend', fin);\n"
     "      closeTimer = setTimeout(fin, ms ? ms + 600 : 30);\n"
     "    })(el);", 1),
    ('chat-sound.js', "  EXT.slot('headerExtras', function (ctx) {",
     "  EXT.slot('headerExtras', function (ctx) {\n    if (window.PM56_HOST) return '';", 1),
    # Hosted performance patches (keep standalone untouched while eliminating forced reflows and hidden-app reads in PM7):
    # 5. turn-stage.js: schedule spine redraws after layout, skip while hidden under
    #    html[data-o55-solid] or zero-sized, and batch all DOM/style reads before all SVG writes.
    ('turn-stage.js', '  function schedule() { if (!raf) raf = requestAnimationFrame(draw); }',
     "  var solidSpineDirty = false;\n"
     "  function schedule() {\n"
     "    if (document.documentElement.hasAttribute('data-o55-solid')) { solidSpineDirty = true; return; }\n"
     "    solidSpineDirty = false;\n"
     "    if (raf) return;\n"
     "    raf = requestAnimationFrame(function () {\n"
     "      if (typeof window.PM_AFTER_LAYOUT === 'function') window.PM_AFTER_LAYOUT(draw);\n"
     "      else draw();\n"
     "    });\n"
     "  }\n"
     "  function flushSolidSpine() { if (solidSpineDirty && !document.documentElement.hasAttribute('data-o55-solid')) { solidSpineDirty = false; schedule(); } }\n"
     "  window.addEventListener('o55:solid-off', flushSolidSpine);\n"
     "  window.addEventListener('o55:onboarding-gone', flushSolidSpine);", 1),
    ('turn-stage.js',
     "  function dispose(st) {\n"
     "    if (st.ro) st.ro.disconnect();\n"
     "    if (st.mo) st.mo.disconnect();\n"
     "    roots.delete(st.inner);\n"
     "  }",
     "  function dispose(st) {\n"
     "    st._disposed = true;\n"
     "    st._plan = null;\n"
     "    if (st.ro) st.ro.disconnect();\n"
     "    if (st.mo) st.mo.disconnect();\n"
     "    roots.delete(st.inner);\n"
     "  }", 1),
    ('turn-stage.js',
     "  function drawRoot(st) {\n"
     "    var tr = st.tr, inner = st.inner, layer = st.layer, nodes = st.nodes;\n"
     "    if (tr.getAttribute('data-variant') !== '16') { if (layer.firstChild) { layer.textContent = ''; nodes.clear(); } return; }\n"
     "    var svg = layer.firstChild;\n"
     "    if (!svg || String(svg.tagName).toLowerCase() !== 'svg') {\n"
     "      layer.textContent = ''; nodes.clear(); svg = el('svg', 'sp-svg'); layer.appendChild(svg);\n"
     "      group(svg, 'sp-lines'); group(svg, 'sp-ticks'); group(svg, 'sp-marks');   /* paint order: lines, ticks, marks */\n"
     "    }\n"
     "    var tR = tr.getBoundingClientRect(), sT = tr.scrollTop;\n"
     "    var gutter = parseFloat(getComputedStyle(inner).getPropertyValue('--tx-gutter')) || 26;\n"
     "    /* The SVG is 1px tall and draws everything as paint overflow: paint\n"
     "       overflow never counts as scrollable area. A layer sized to the content\n"
     "       was one frame stale whenever the content shrank (a card folding), and\n"
     "       for that frame it held the scroll height up, then let it drop at once. */\n"
     "    layer.style.height = '';\n"
     "    if (svg.hasAttribute('viewBox')) svg.removeAttribute('viewBox');\n"
     "    /* 1x1 in both axes: everything is drawn as paint overflow. Any width it\n"
     "       took from the transcript was one frame stale whenever the pane narrowed\n"
     "       (a panel opening beside the chat), and in that frame it overflowed the\n"
     "       transcript sideways by the difference (measured 37-120px). */\n"
     "    set(svg, { width: 1, height: 1 });\n"
     "    nodes.forEach(function (n) { n.__seen = false; });\n"
     "    var turns = {}, order = [];\n"
     "    var kids = inner.children;\n"
     "    for (var i = 0; i < kids.length; i++) {\n"
     "      var k = kids[i], pos = k.getAttribute('data-turn-pos');\n"
     "      if (!pos || pos === 'user') continue;\n"
     "      var t = k.getAttribute('data-turn') || '0';\n"
     "      if (!turns[t]) { turns[t] = []; order.push(t); }\n"
     "      turns[t].push(k);\n"
     "    }\n"
     "    order.forEach(function (t) {\n"
     "      var list = turns[t];\n"
     "      var r0 = list[0].getBoundingClientRect();\n"
     "      var x = Math.round(r0.left - tR.left - gutter + 9) + 0.5;\n"
     "      var yMark = r0.top - tR.top + sT + 10;\n"
     "      var last = list[list.length - 1], rl = last.getBoundingClientRect();\n"
     "      var yEnd = rl.top - tR.top + sT + 17;\n"
     "      var live = null, pending = false;\n"
     "      list.forEach(function (it) {\n"
     "        var s = it.getAttribute('data-streaming');\n"
     "        if (s === 'pending') pending = true;\n"
     "        if ((s && s !== 'pending') || (it.classList.contains('working-card') && !it.classList.contains('is-done')) || it.querySelector(':scope > .working-card:not(.is-done)')) live = it;\n"
     "      });\n"
     "      /* A working child's feed has no streaming item. The mark still reads live\n"
     "         and the comet runs to the latest item. */\n"
     "      if (!live && tr.hasAttribute('data-feed-live')) live = list[list.length - 1];\n"
     "      var mk = markNode(nodes, svg, 'm' + t);\n"
     "      set(mk, { transform: 'translate(' + x + ' ' + yMark.toFixed(1) + ')', 'data-state': pending ? 'pending' : live ? 'live' : 'rest' });\n"
     "      if (list.length > 1) {\n"
     "        var line = node(nodes, svg, 'l' + t, 'path', 'sp-line');\n"
     "        set(line, { d: 'M' + x + ' ' + (yMark + 9).toFixed(1) + 'V' + yEnd.toFixed(1) });\n"
     "        var end = node(nodes, svg, 'e' + t, 'circle', 'sp-end');\n"
     "        set(end, { cx: x, cy: yEnd.toFixed(1), r: 2.4 });\n"
     "      }\n"
     "      list.forEach(function (it, j) {\n"
     "        if (j === 0) return;\n"
     "        var fam = it.getAttribute('data-family');\n"
     "        if (!TICKED[fam]) return;\n"
     "        var r = it.getBoundingClientRect();\n"
     "        var tk = node(nodes, svg, 't' + t + ':' + (it.getAttribute('data-k') || j), 'circle', 'sp-tick');\n"
     "        var attrs = { cx: x, cy: (r.top - tR.top + sT + 17).toFixed(1), r: 3.4, 'data-f': fam };\n"
     "        if (fam === 'work') { var src = it.classList.contains('working-card') ? it : (it.querySelector('.working-card') || it); var c = getComputedStyle(src).getPropertyValue('--pm-step').trim(); attrs.style = c ? 'fill:' + c : ''; }\n"
     "        set(tk, attrs);\n"
     "      });\n"
     "      /* the comet: light running from the mark down to what is live */\n"
     "      if (live) {\n"
     "        /* a streaming reply's live point is its caret (the writing edge), not\n"
     "           its box, whose foot is the hover row's reserved space. A comet only\n"
     "           once it has real length: a few pixels under the ring read as a glyph\n"
     "           (a ring with a tail), not as light travelling. */\n"
     "        var rL = live.getBoundingClientRect(), yLive;\n"
     "        if (live.getAttribute('data-streaming')) {\n"
     "          var cr = live.querySelector('.tx-caret'), rc = cr && cr.getBoundingClientRect();\n"
     "          yLive = rc && rc.height ? rc.top + rc.height / 2 - tR.top + sT : rL.bottom - tR.top + sT - 34;\n"
     "        } else yLive = rL.top - tR.top + sT + 17;\n"
     "        if (yLive - yMark > 40) {\n"
     "          var cm = node(nodes, svg, 'c' + t, 'path', 'sp-comet');\n"
     "          set(cm, { d: 'M' + x + ' ' + (yMark + 9).toFixed(1) + 'V' + yLive.toFixed(1), pathLength: 100 });\n"
     "        }\n"
     "      }\n"
     "    });\n"
     "    nodes.forEach(function (n, key) { if (!n.__seen) { if (n.parentNode) n.parentNode.removeChild(n); nodes.delete(key); } });\n"
     "  }",
     "  function drawRoot(st) {\n"
     "    if (document.documentElement.hasAttribute('data-o55-solid')) { solidSpineDirty = true; return; }\n"
     "    var tr = st.tr, inner = st.inner, layer = st.layer, nodes = st.nodes;\n"
     "    if (tr.getAttribute('data-variant') !== '16') { st._plan = null; if (layer.firstChild) { layer.textContent = ''; nodes.clear(); } return; }\n"
     "    /* Phase 1: all layout/style reads before any SVG DOM writes */\n"
     "    var tR = tr.getBoundingClientRect();\n"
     "    if (!tR.width || !tR.height) return;\n"
     "    var sT = tr.scrollTop;\n"
     "    var gutter = parseFloat(getComputedStyle(inner).getPropertyValue('--tx-gutter')) || 26;\n"
     "    var turns = {}, order = [], kids = inner.children;\n"
     "    for (var i = 0; i < kids.length; i++) {\n"
     "      var k = kids[i], pos = k.getAttribute('data-turn-pos');\n"
     "      if (!pos || pos === 'user') continue;\n"
     "      var t = k.getAttribute('data-turn') || '0';\n"
     "      if (!turns[t]) { turns[t] = []; order.push(t); }\n"
     "      turns[t].push(k);\n"
     "    }\n"
     "    var feedLive = tr.hasAttribute('data-feed-live');\n"
     "    var plan = order.map(function (t) {\n"
     "      var list = turns[t], r0 = list[0].getBoundingClientRect();\n"
     "      var x = Math.round(r0.left - tR.left - gutter + 9) + 0.5;\n"
     "      var yMark = r0.top - tR.top + sT + 10;\n"
     "      var rl = list.length > 1 ? list[list.length - 1].getBoundingClientRect() : r0;\n"
     "      var yEnd = rl.top - tR.top + sT + 17;\n"
     "      var live = null, pending = false, ticks = [];\n"
     "      for (var j = 0; j < list.length; j++) {\n"
     "        var it = list[j], s = it.getAttribute('data-streaming');\n"
     "        if (s === 'pending') pending = true;\n"
     "        if ((s && s !== 'pending') || (it.classList.contains('working-card') && !it.classList.contains('is-done')) || it.querySelector(':scope > .working-card:not(.is-done)')) live = it;\n"
     "        if (j > 0) {\n"
     "          var fam = it.getAttribute('data-family');\n"
     "          if (TICKED[fam]) {\n"
     "            var r = it.getBoundingClientRect(), fill = '';\n"
     "            if (fam === 'work') { var src = it.classList.contains('working-card') ? it : (it.querySelector('.working-card') || it); fill = getComputedStyle(src).getPropertyValue('--pm-step').trim(); }\n"
     "            ticks.push({ key: 't' + t + ':' + (it.getAttribute('data-k') || j), cy: (r.top - tR.top + sT + 17).toFixed(1), fam: fam, fill: fill });\n"
     "          }\n"
     "        }\n"
     "      }\n"
     "      if (!live && feedLive) live = list[list.length - 1];\n"
     "      var yLive = null;\n"
     "      if (live) {\n"
     "        var rL = live.getBoundingClientRect();\n"
     "        if (live.getAttribute('data-streaming')) {\n"
     "          var cr = live.querySelector('.tx-caret'), rc = cr && cr.getBoundingClientRect();\n"
     "          yLive = rc && rc.height ? rc.top + rc.height / 2 - tR.top + sT : rL.bottom - tR.top + sT - 34;\n"
     "        } else yLive = rL.top - tR.top + sT + 17;\n"
     "      }\n"
     "      return { t: t, multi: list.length > 1, x: x, yMark: yMark, yEnd: yEnd, state: pending ? 'pending' : live ? 'live' : 'rest', ticks: ticks, yLive: yLive };\n"
     "    });\n"
     "    st._plan = plan;\n"
     "    if (!st._apply) st._apply = function () {\n"
     "      var pl = st._plan; st._plan = null;\n"
     "      if (!pl) return;\n"
     "      if (document.documentElement.hasAttribute('data-o55-solid')) { solidSpineDirty = true; return; }\n"
     "      if (st._disposed || roots.get(inner) !== st || !tr.isConnected || !layer.isConnected || !inner.isConnected) return;\n"
     "      if (tr.getAttribute('data-variant') !== '16') { if (layer.firstChild) { layer.textContent = ''; nodes.clear(); } return; }\n"
     "      var svg = layer.firstChild;\n"
     "      if (!svg || String(svg.tagName).toLowerCase() !== 'svg') {\n"
     "        layer.textContent = ''; nodes.clear(); svg = el('svg', 'sp-svg'); layer.appendChild(svg);\n"
     "        group(svg, 'sp-lines'); group(svg, 'sp-ticks'); group(svg, 'sp-marks');\n"
     "      }\n"
     "      if (layer.style.height) layer.style.height = '';\n"
     "      if (svg.hasAttribute('viewBox')) svg.removeAttribute('viewBox');\n"
     "      set(svg, { width: 1, height: 1 });\n"
     "      nodes.forEach(function (n) { n.__seen = false; });\n"
     "      pl.forEach(function (p) {\n"
     "        var mk = markNode(nodes, svg, 'm' + p.t);\n"
     "        set(mk, { transform: 'translate(' + p.x + ' ' + p.yMark.toFixed(1) + ')', 'data-state': p.state });\n"
     "        if (p.multi) {\n"
     "          set(node(nodes, svg, 'l' + p.t, 'path', 'sp-line'), { d: 'M' + p.x + ' ' + (p.yMark + 9).toFixed(1) + 'V' + p.yEnd.toFixed(1) });\n"
     "          set(node(nodes, svg, 'e' + p.t, 'circle', 'sp-end'), { cx: p.x, cy: p.yEnd.toFixed(1), r: 2.4 });\n"
     "        }\n"
     "        p.ticks.forEach(function (tk0) {\n"
     "          var attrs = { cx: p.x, cy: tk0.cy, r: 3.4, 'data-f': tk0.fam };\n"
     "          if (tk0.fam === 'work') attrs.style = tk0.fill ? 'fill:' + tk0.fill : '';\n"
     "          set(node(nodes, svg, tk0.key, 'circle', 'sp-tick'), attrs);\n"
     "        });\n"
     "        if (p.yLive != null && p.yLive - p.yMark > 40) {\n"
     "          set(node(nodes, svg, 'c' + p.t, 'path', 'sp-comet'), { d: 'M' + p.x + ' ' + (p.yMark + 9).toFixed(1) + 'V' + p.yLive.toFixed(1), pathLength: 100 });\n"
     "        }\n"
     "      });\n"
     "      nodes.forEach(function (n, key) { if (!n.__seen) { if (n.parentNode) n.parentNode.removeChild(n); nodes.delete(key); } });\n"
     "    };\n"
     "    if (window.PM_AFTER_LAYOUT && typeof window.PM_AFTER_LAYOUT.write === 'function' && window.PM_AFTER_LAYOUT.inPass && window.PM_AFTER_LAYOUT.inPass()) window.PM_AFTER_LAYOUT.write(st._apply, { noLayout: true });\n"
     "    else st._apply();\n"
     "  }", 1),
    # 6. turn-stream.js: skip room measurements under html[data-o55-solid] and read naturalH(inner) once per roomFrame.
    ('turn-stream.js',
     "  function roomTick(ts) {\n"
     "    if (rest.on) { room.raf = 0; return; }   /* (lane C2: a frame asked for as the window opened; wire() wakes it) */",
     "  function roomTick(ts) {\n"
     "    if (rest.on || document.documentElement.hasAttribute('data-o55-solid')) { room.raf = 0; return; }", 1),
    ('turn-stream.js',
     "  function roomFrame(ts) {\n"
     "    room.raf = 0;\n"
     "    var inner = roomInner();\n"
     "    if (!room.on || !inner || inner !== room.inner) { dropRoom(); return; }\n"
     "    if (room.transient && !room.rel && room.relAt === Infinity && (!runHoldsRoom() || room.h0 - naturalH(inner) > RUN_ROOM_MAX)) room.relAt = now() + SHRINK_HOLD;\n"
     "    if (room.transient && !room.rel && now() >= room.relAt) releaseRoom();\n"
     "    var still = false;\n"
     "    if (!room.rel && !roomQuiet()) {\n"
     "      /* after the fold the floor only ratchets up: a follow into content past\n"
     "         it can then never be clamped back when something above shrinks */\n"
     "      var grown = naturalH(inner);",
     "  function roomFrame(ts) {\n"
     "    room.raf = 0;\n"
     "    if (document.documentElement.hasAttribute('data-o55-solid')) return;\n"
     "    var inner = roomInner();\n"
     "    if (!room.on || !inner || inner !== room.inner) { dropRoom(); return; }\n"
     "    var natOnce = naturalH(inner);\n"
     "    if (room.transient && !room.rel && room.relAt === Infinity && (!runHoldsRoom() || room.h0 - natOnce > RUN_ROOM_MAX)) room.relAt = now() + SHRINK_HOLD;\n"
     "    if (room.transient && !room.rel && now() >= room.relAt) releaseRoom();\n"
     "    var still = false;\n"
     "    if (!room.rel && !roomQuiet()) {\n"
     "      var grown = natOnce;", 1),
    # 7. app.js: deduplicate transcriptAwayFromBottom/tAtBottom scroll reads, skip hidden-app reads under data-o55-solid,
    #    and hold glideStep / guardFlip layout reads under look covers.
    ('app.js',
     "  function tAtBottom(el){\n"
     "    el=el||tEl(); if(!el) return true;\n"
     "    const limit=el.scrollHeight-el.clientHeight;",
     "  function tAtBottom(el, preLimit){\n"
     "    if(document.documentElement.hasAttribute('data-o55-solid')) return true;\n"
     "    el=el||tEl(); if(!el) return true;\n"
     "    const limit=preLimit!=null?preLimit:(el.scrollHeight-el.clientHeight);", 1),
    ('app.js',
     "  function transcriptAwayFromBottom(){\n"
     "    const el=tEl();\n"
     "    if(!el) return false;\n"
     "    const max=el.scrollHeight-el.clientHeight;\n"
     "    if(max<=4) return false;\n"
     "    return !tAtBottom(el);\n"
     "  }\n"
     "  var jumpBtnNode=null;\n"
     "  function syncJumpBottom(){\n"
     "    const on=transcriptAwayFromBottom();\n"
     "    jumpBottomVisible=on;\n"
     "    /* pm7-perf lane C: kept while it stays in the page (a whole-document query each call; see tEl) */\n"
     "    const btn=jumpBtnNode&&jumpBtnNode.isConnected?jumpBtnNode:(jumpBtnNode=document.querySelector('.jump-bottom'));\n"
     "    if(btn) btn.classList.toggle('is-visible', on);\n"
     "  }",
     "  function transcriptAwayFromBottom(){\n"
     "    if(document.documentElement.hasAttribute('data-o55-solid')) return false;\n"
     "    const el=tEl();\n"
     "    if(!el) return false;\n"
     "    const max=el.scrollHeight-el.clientHeight;\n"
     "    if(max<=4) return false;\n"
     "    return !tAtBottom(el, max);\n"
     "  }\n"
     "  var jumpBtnNode=null;\n"
     "  function syncJumpBottom(){\n"
     "    if(document.documentElement.hasAttribute('data-o55-solid')) return;\n"
     "    const on=transcriptAwayFromBottom();\n"
     "    jumpBottomVisible=on;\n"
     "    const btn=jumpBtnNode&&jumpBtnNode.isConnected?jumpBtnNode:(jumpBtnNode=document.querySelector('.jump-bottom'));\n"
     "    if(btn && btn.classList.contains('is-visible') !== on) btn.classList.toggle('is-visible', on);\n"
     "  }", 1),
    ('app.js',
     "  function glideStep(ts){\n"
     "    glideRAF=0;\n"
     "    const el=tEl(); if(!el||!tStick){ glideTs=0; return; }\n"
     "    if(followHoldFn&&followHoldFn()){ glideTs=0; return; }",
     "  function glideStep(ts){\n"
     "    glideRAF=0;\n"
     "    if(document.documentElement.hasAttribute('data-o55-solid') || (window.PM_LOOK_COVERED && window.PM_LOOK_COVERED())){ glideTs=0; return; }\n"
     "    const el=tEl(); if(!el||!tStick){ glideTs=0; return; }\n"
     "    if(followHoldFn&&followHoldFn()){ glideTs=0; return; }", 1),
    ('app.js',
     "    const tick=()=>{\n"
     "      if(!el.isConnected){ a.cancel(); letGo(); return; }\n"
     "      const moved=content()-at0;",
     "    const tick=()=>{\n"
     "      if(!el.isConnected || document.documentElement.hasAttribute('data-o55-solid') || (window.PM_LOOK_COVERED && window.PM_LOOK_COVERED())){ a.cancel(); letGo(); return; }\n"
     "      const moved=content()-at0;", 1),
    # 8. app.js: skip syncChatChrome layout reads under html[data-o55-solid] and schedule runChromeSync after layout.
    ('app.js',
     "  function syncChatChrome(){\n"
     "    syncComposerCompact();\n"
     "    syncChatDock();\n"
     "    syncActivityCompact();\n"
     "    syncJumpBottom();\n"
     "  }",
     "  var chromeSolidDirty=false;\n"
     "  function syncChatChrome(){\n"
     "    if(document.documentElement.hasAttribute('data-o55-solid')){ chromeSolidDirty=true; return; }\n"
     "    chromeSolidDirty=false;\n"
     "    syncComposerCompact();\n"
     "    syncChatDock();\n"
     "    syncActivityCompact();\n"
     "    syncJumpBottom();\n"
     "  }\n"
     "  function flushChatChrome(){ if(chromeSolidDirty && !document.documentElement.hasAttribute('data-o55-solid')){ chromeSolidDirty=false; if(typeof window.PM_AFTER_LAYOUT==='function') window.PM_AFTER_LAYOUT(syncChatChrome); else requestAnimationFrame(syncChatChrome); } }\n"
     "  window.addEventListener('o55:solid-off', flushChatChrome);\n"
     "  window.addEventListener('o55:onboarding-gone', flushChatChrome);", 1),
    ('app.js',
     "      if(chromeSyncFrame!==null)return;\n"
     "      chromeSyncFrame=requestAnimationFrame(runChromeSync);",
     "      if(document.documentElement.hasAttribute('data-o55-solid')){ chromeSolidDirty=true; return; }\n"
     "      if(chromeSyncFrame!==null)return;\n"
     "      if(typeof window.PM_AFTER_LAYOUT==='function'){ chromeSyncFrame=1; window.PM_AFTER_LAYOUT(runChromeSync); }\n"
     "      else chromeSyncFrame=requestAnimationFrame(runChromeSync);", 1),
    # 9. app.js: schedule invalidateComposerMeasure chrome sync after layout (and defer under data-o55-solid).
    ('app.js',
     "    if(chromeSyncFrame===null) chromeSyncFrame=requestAnimationFrame(runChromeSync);",
     "    if(document.documentElement.hasAttribute('data-o55-solid')){ chromeSolidDirty=true; return; }\n"
     "    if(chromeSyncFrame===null){\n"
     "      if(typeof window.PM_AFTER_LAYOUT==='function'){ chromeSyncFrame=1; window.PM_AFTER_LAYOUT(runChromeSync); }\n"
     "      else chromeSyncFrame=requestAnimationFrame(runChromeSync);\n"
     "    }", 1),
    ('module-shell.js',
     "    var size = num(o.size, 22), look = pipLook(), tone = PIP_TONES[o.tone] ? ' style=\"--pmx-pip-tone:var(--' + o.tone + ')\"' : '';\n"
     "    return '<svg class=\"' + cls('pmx-pip-mk', o.cls) + '\"' + k(o.key) + ' viewBox=\"0 0 28 28\" width=\"' + size + '\" height=\"' + size + '\"' + (look.indexOf('retro') === 0 ? ' shape-rendering=\"crispEdges\"' : '') +\n"
     "      tone + (o.label ? ' role=\"img\" aria-label=\"' + esc(o.label) + '\"' : ' aria-hidden=\"true\" focusable=\"false\"') + '>' +\n"
     "      '<g class=\"pmx-pip\" data-pip=\"1\" data-pip-phase=\"' + pipPhase((o.prop || '') + '|' + (o.mood || '') + '|' + (o.key || '')) + '\">' + inner + '</g></svg>';",
     "    var size = num(o.size, 22), look = pipLook(), tone = PIP_TONES[o.tone] ? ' style=\"--pmx-pip-tone:var(--' + o.tone + ')\"' : '';\n"
     "    var spec = [o.prop || '', o.mood || 'idle', size, o.kettle ? '1' : '0', o.bust == null ? '' : (o.bust ? '1' : '0'), o.detail == null ? '' : (o.detail ? '1' : '0')].join('|');\n"
     "    return '<svg class=\"' + cls('pmx-pip-mk', o.cls) + '\"' + k(o.key) + ' data-pmx-pip=\"' + esc(spec) + '\" viewBox=\"0 0 28 28\" width=\"' + size + '\" height=\"' + size + '\"' + (look.indexOf('retro') === 0 ? ' shape-rendering=\"crispEdges\"' : '') +\n"
     "      tone + (o.label ? ' role=\"img\" aria-label=\"' + esc(o.label) + '\"' : ' aria-hidden=\"true\" focusable=\"false\"') + '>' +\n"
     "      '<g class=\"pmx-pip\" data-pip=\"1\" data-pip-phase=\"' + pipPhase((o.prop || '') + '|' + (o.mood || '') + '|' + (o.key || '')) + '\">' + inner + '</g></svg>';", 1),
    ('module-shell.js',
     "    pmxPip: pmxPip, pmxStatusFace: pmxStatusFace, pmxEmpty: pmxEmpty, pmxPipHost: pmxPipHost, pmxPipLook: pipLook, pmxPipMood: pipMoodOf, pmxPipOn: pipOn",
     "    pmxPip: pmxPip, pmxStatusFace: pmxStatusFace, pmxEmpty: pmxEmpty, pmxPipHost: pmxPipHost, pmxPipLook: pipLook, pmxPipMood: pipMoodOf, pmxPipOn: pipOn,\n"
     "    reskinMarks: function (root, patchNode) {\n"
     "      if (!root || !root.querySelectorAll) return;\n"
     "      var look = pipLook(), isRetro = look.indexOf('retro') === 0;\n"
     "      var tpl = document.createElement('template');\n"
     "      var copyAttrs = function (src, dst) {\n"
     "        for (var a = 0; a < src.attributes.length; a++) dst.setAttribute(src.attributes[a].name, src.attributes[a].value);\n"
     "      };\n"
     "      var marks = root.querySelectorAll('.pmx-mark');\n"
     "      for (var i = 0; i < marks.length; i++) {\n"
     "        var sp = marks[i], svg = sp.firstElementChild;\n"
     "        if (!svg || String(svg.tagName).toLowerCase() !== 'svg') continue;\n"
     "        var oldG = svg.querySelector('g.pmx-pip'), oldPhase = oldG ? oldG.getAttribute('data-pip-phase') : null;\n"
     "        var role = sp.getAttribute('data-role') || '';\n"
     "        var sil = sp.getAttribute('data-sil') || silOf(role);\n"
     "        var state = sp.getAttribute('data-state') || 'idle';\n"
     "        var size = num(sp.getAttribute('data-size'), 22);\n"
     "        var standin = sp.getAttribute('data-standin') === '1';\n"
     "        var grill = sp.getAttribute('data-grill') === '1';\n"
     "        var st = sp.getAttribute('style') || '', mSeat = /--pmx-seat-fill-(\\d+)/.exec(st);\n"
     "        var seat = mSeat ? Number(mSeat[1]) : 1;\n"
     "        tpl.innerHTML = '<svg>' + markInner(sil, seat, state, standin, role || sil, size, grill) + '</svg>';\n"
     "        var nextSvg = tpl.content.firstElementChild;\n"
     "        if (!nextSvg) continue;\n"
     "        copyAttrs(svg, nextSvg);\n"
     "        if (oldPhase != null) { var newG = nextSvg.querySelector('g.pmx-pip'); if (newG) newG.setAttribute('data-pip-phase', oldPhase); }\n"
     "        if (svg.isEqualNode(nextSvg)) continue;\n"
     "        if (typeof patchNode === 'function') patchNode(svg, nextSvg);\n"
     "        else svg.innerHTML = nextSvg.innerHTML;\n"
     "      }\n"
     "      var pips = root.querySelectorAll('svg.pmx-pip-mk[data-pmx-pip]');\n"
     "      for (var j = 0; j < pips.length; j++) {\n"
     "        var ps = pips[j], g = ps.querySelector('g.pmx-pip');\n"
     "        if (!g) continue;\n"
     "        var parts = (ps.getAttribute('data-pmx-pip') || '').split('|');\n"
     "        var inner = pipInner(parts[0] || null, parts[1] || 'idle', num(parts[2], 22), {\n"
     "          kettle: parts[3] === '1',\n"
     "          bust: parts[4] === '' ? undefined : parts[4] === '1',\n"
     "          detail: parts[5] === '' ? undefined : parts[5] === '1'\n"
     "        });\n"
     "        if (!inner) continue;\n"
     "        if (isRetro) { if (ps.getAttribute('shape-rendering') !== 'crispEdges') ps.setAttribute('shape-rendering', 'crispEdges'); }\n"
     "        else if (ps.hasAttribute('shape-rendering')) ps.removeAttribute('shape-rendering');\n"
     "        tpl.innerHTML = '<svg><g>' + inner + '</g></svg>';\n"
     "        var nextG = tpl.content.firstElementChild && tpl.content.firstElementChild.firstElementChild;\n"
     "        if (!nextG) continue;\n"
     "        copyAttrs(g, nextG);\n"
     "        if (g.isEqualNode(nextG)) continue;\n"
     "        if (typeof patchNode === 'function') patchNode(g, nextG);\n"
     "        else g.innerHTML = inner;\n"
     "      }\n"
     "    }", 1),
    ('app.js',
     "    HOST.onTheme(()=>{ state.theme=HOST.theme(); renderApp(); });",
     "    let themeRenderDirty=false, themeBoxRaf=0, themeFullRaf=0;\n"
     "    function runThemeBoxes(){\n"
     "      themeBoxRaf=0;\n"
     "      if(document.documentElement.hasAttribute('data-o55-solid')){ themeRenderDirty=true; return; }\n"
     "      const overlayRoot=document.getElementById('pmOverlayRoot');\n"
     "      if(state.dialog || state.menu || state.hover || (overlayRoot && overlayRoot.firstElementChild)) renderOverlays();\n"
     "      fitActivityTabs();\n"
     "      if(state.hover) retainHoverAfterRender();\n"
     "      if(HOSTED) hostedSyncTabs();\n"
     "      if(HOSTED){ window.PM56_PROJECT_HISTORY?.sync(); window.PM56_PROJECT_CHAT?.sync(); }\n"
     "      runAfterRender('app', {flips:[]});\n"
     "    }\n"
     "    function syncThemeInPlace(){\n"
     "      state.theme=HOST.syncTheme();\n"
     "      const S=window.PM56_SHELL, pmRoot=document.getElementById('pmRoot');\n"
     "      const inRO=!!(window.PM_AFTER_LAYOUT && window.PM_AFTER_LAYOUT.inDelivery && window.PM_AFTER_LAYOUT.inDelivery());\n"
     "      const runFull=()=>{\n"
     "        if(themeBoxRaf){ cancelAnimationFrame(themeBoxRaf); themeBoxRaf=0; }\n"
     "        if(!inRO){ renderApp(); return; }\n"
     "        if(themeFullRaf) return;\n"
     "        themeFullRaf=requestAnimationFrame(()=>{\n"
     "          themeFullRaf=0;\n"
     "          if(document.documentElement.hasAttribute('data-o55-solid')){ themeRenderDirty=true; return; }\n"
     "          renderApp();\n"
     "        });\n"
     "      };\n"
     "      if(!S || typeof S.reskinMarks!=='function' || !pmRoot || !pmRoot.firstElementChild){ runFull(); return; }\n"
     "      const overlayRoot=document.getElementById('pmOverlayRoot');\n"
     "      const tabHosts=Array.from(document.querySelectorAll('.pm56-tab-host'));\n"
     "      const checkHosts=[pmRoot, overlayRoot, ...tabHosts].filter(Boolean);\n"
     "      for(let i=0;i<checkHosts.length;i++){\n"
     "        if(checkHosts[i].querySelector('.pmx-p-seat, .pmx-p-you, .demo-dialog, .pmx-pip-host, svg.pmx-pip-mk:not([data-pmx-pip])')){ runFull(); return; }\n"
     "      }\n"
     "      const voice=motionVoice();\n"
     "      pmRoot.querySelectorAll('.transcript[data-voice], .tx-feed[data-voice]').forEach(el=>{\n"
     "        if(el.getAttribute('data-voice')!==voice) el.setAttribute('data-voice', voice);\n"
     "      });\n"
     "      S.reskinMarks(pmRoot, pmPatchNode);\n"
     "      if(inRO){ if(!themeBoxRaf) themeBoxRaf=requestAnimationFrame(runThemeBoxes); }\n"
     "      else runThemeBoxes();\n"
     "    }\n"
     "    function flushThemeRender(){\n"
     "      if(!themeRenderDirty || document.documentElement.hasAttribute('data-o55-solid')) return;\n"
     "      themeRenderDirty=false;\n"
     "      syncThemeInPlace();\n"
     "    }\n"
     "    window.addEventListener('o55:solid-off', flushThemeRender);\n"
     "    window.addEventListener('o55:onboarding-gone', flushThemeRender);\n"
     "    HOST.onTheme(()=>{\n"
     "      state.theme=HOST.theme();\n"
     "      if(document.documentElement.hasAttribute('data-o55-solid')){ themeRenderDirty=true; return; }\n"
     "      themeRenderDirty=false;\n"
     "      syncThemeInPlace();\n"
     "    });", 1),
    # 11. app.js: pause workTick while a look-change veil covers the page so it never stalls the theme transition.
    ('app.js',
     "    if(document.body && document.body.classList.contains('pm-resizing')) return;",
     "    if((document.body && document.body.classList.contains('pm-resizing')) || (window.PM_LOOK_COVERED && window.PM_LOOK_COVERED())) return;", 1),
]
