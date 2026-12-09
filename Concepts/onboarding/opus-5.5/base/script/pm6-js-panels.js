
/* pm6-js-panels -- shell chrome wiring: activity-bar page navigation +
   Ctrl+1..9, activity-bar customization (reorder / hide / More tray),
   theme + project title-bar sprout menus, the title-bar density ladder,
   and the depth-background pointer parallax. The legacy side-panel render
   JS (git / docker / artifacts / notifications / agents mirror / worktree
   row expansion / file filter) was removed in the 2026-07-29 deferred-
   cleanup wave: the PM6 panels it served were replaced by the Cozy Shelves
   panels, whose behavior lives in pm6-js-cozy-shelves. */
(function () {
  'use strict';
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function byId(id) { return document.getElementById(id); }
  function demo() { return window.PM_DEMO || null; }

  /* ================= activity bar: page icons + Ctrl+1..8 ================= */
  function wireActivityBar() {
    var bar = byId('activityBar');
    if (!bar) return;
    /* capture stage: page-nav icons must not fall through to the legacy
       data-target toggle (which would hide the side panel on second click). */
    document.addEventListener('click', function (e) {
      var icon = e.target && e.target.closest ? e.target.closest('.activity-bar .icon[data-demo-action="page.go"]') : null;
      if (!icon) return;
      e.stopPropagation();
      e.preventDefault();
      var D = demo();
      var arg = icon.dataset.demoArg || '';
      var a = arg.split(':');
      try {
        if (D && D.guard && D.guard.attempt) D.guard.attempt('page.go', { el: icon, arg: arg });
        else if (window.PM_PAGES) window.PM_PAGES.go(a[0], a[1]);
      } catch (err) {}
    }, true);

    /* FO-96: every icon and More is a button in the tab order (role="button" tabindex="0" and its name in shell.html),
       as each of the product's other bars puts each of its buttons in the tab order; none of them roves with arrow
       keys. Enter and Space click the focused one, as they click a native button. A key its own control already took
       is left alone: More's PMR menu answers Enter, Space and ArrowDown itself (PMR.menu.keys, 41-more.js). Without
       that menu, ArrowDown opens the shell's own More tray when it is shut. */
    bar.addEventListener('keydown', function (e) {
      if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.repeat) return;
      var icon = e.target;
      if (!icon || !icon.matches || !icon.matches('#activityBar .icon[data-ab-id]')) return;
      var down = e.key === 'ArrowDown' && icon.id === 'abMoreBtn';
      if (e.key !== 'Enter' && e.key !== ' ' && !down) return;
      e.preventDefault();
      if (down && document.querySelector('.pm-ab-tray:not(.pm-ab-ctx)')) return;
      icon.click();
    });

    /* FO-98: each icon says whether what it opens is open, as the chat's own Activity strip does (aria-expanded and
       aria-controls on each .activity-item). A panel icon (data-target) is expanded while its view is the side panel's
       active view and that view is on screen; Chat, while the chat is on screen: Home's PMW.chatCol.isOpen() (shown,
       and docked, popped out or opened over the centre; folded to its strip it is not, and the strip's own button
       says "Open the chat", as the folded rail's overlay is not open while its icon stays lit; round 2, F98-1), else
       its .active (the legacy toggle keeps it in step with the column). Several owners open and
       close panels (the legacy rail toggle in script-038, Cozy Shelves' cozeSwitchPanel, Home's folded-rail overlay in
       44-narrow.js, and the media rule that hides the slot below 1180 px), so the state is read from what reaches the
       screen: the view's .active and whether it is displayed, once per frame after any of them changes it (the read
       falls in the frame's own style pass), and only a change is written. More is a menu button: its menu keeps its
       aria-expanded. */
    var openQueued = 0;
    function shown(el) { return typeof el.checkVisibility === 'function' ? el.checkVisibility() : el.getClientRects().length > 0; }
    function syncOpenState() {
      openQueued = 0;
      $all('.icon[data-ab-id]', bar).forEach(function (icon) {
        if (icon.id === 'abMoreBtn') return;
        var target = icon.getAttribute('data-target'), view = target ? byId(target) : null;
        var chat = !view && icon.getAttribute('data-ab-id') === 'chat';
        if (!view && !chat) return;
        var col = chat && window.PMW && window.PMW.chatCol && typeof window.PMW.chatCol.isOpen === 'function' ? window.PMW.chatCol : null;
        var open = view ? view.classList.contains('active') && shown(view) : col ? !!col.isOpen() : icon.classList.contains('active');
        var controls = view ? target : 'chatPanel', v = open ? 'true' : 'false';
        if (icon.getAttribute('aria-controls') !== controls) icon.setAttribute('aria-controls', controls);
        if (icon.getAttribute('aria-expanded') !== v) icon.setAttribute('aria-expanded', v);
      });
    }
    function queueOpenState() { if (!openQueued) openQueued = requestAnimationFrame(syncOpenState); }
    if (typeof MutationObserver === 'function') {
      var openMo = new MutationObserver(queueOpenState);
      openMo.observe(bar, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
      var slot = byId('sidePanelSlot');
      if (slot) {
        openMo.observe(slot, { attributes: true, attributeFilter: ['class', 'style', 'data-pm-rail-fold'] });
        $all('.side-panel-view', slot).forEach(function (v) { openMo.observe(v, { attributes: true, attributeFilter: ['class'] }); });
      }
      var area = bar.closest ? bar.closest('.main-area') : null;
      if (area) openMo.observe(area, { attributes: true, attributeFilter: ['data-pmw-rail', 'data-pmw-rail-peek', 'data-pmw-chat', 'data-pmw-chat-peek', 'data-pmw-chat-float'] });
      var chatCol = byId('chatPanel');
      if (chatCol) openMo.observe(chatCol, { attributes: true, attributeFilter: ['class'] });
    }
    window.addEventListener('resize', queueOpenState);
    queueOpenState();

    document.addEventListener('keydown', function (e) {
      if (!e.ctrlKey || e.shiftKey || e.altKey || e.metaKey) return;
      var n = parseInt(e.key, 10);
      if (!(n >= 1 && n <= 9)) return;
      var icons = $all('.activity-bar .icon[data-target]');
      var icon = icons[n - 1];
      if (icon) { e.preventDefault(); icon.click(); }
    });
  }

  /* ================= activity bar customization (reorder / hide / More tray) =================
     Persistence: single key pm.activity_bar_order:v2 — one JSON array of
     data-ab-id strings containing the "__more__" sentinel; ids after the
     sentinel are the hidden (tray) set. This is FinalGUISpec's
     "ordered list of activity bar item IDs + separator position" contract.
     Hotkeys: the Ctrl+1..8 handler in wireActivityBar live-queries
     '.activity-bar .icon[data-target]' per keydown, so DOM order == hotkey
     order — hotkeys follow the VISUAL order automatically and hidden icons
     drop out of the numbering; zero code needed here.
     Boot flattens the decorative .pm6-ab-group wrappers (any future
     group-scoped CSS goes inert — the separator rules in pm6-css-panels
     already are). Icon nodes are MOVED, never cloned: the delegated
     Chat/Dashboard title-matched handlers (js-terminal-demo) keep working. */
  function initActivityBarCustomization() {
    var LS_KEY = 'pm.activity_bar_order:v2';
    var SENTINEL = '__more__';
    var bar = byId('activityBar');
    var moreBtn = byId('abMoreBtn');
    if (!bar || !moreBtn) return;

    function lsGet(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
    function lsSet(k, v) { try { window.localStorage.setItem(k, v); } catch (e) {} }

    var hidden = [];   /* [{ id, node }] — detached icon nodes, in tray order */
    var drag = null;   /* active gesture state */

    function visibleIcons() {
      return $all('#activityBar > .icon[data-ab-id]').filter(function (i) { return i !== moreBtn; });
    }
    function syncMore() { moreBtn.setAttribute('data-empty', hidden.length ? '0' : '1'); }
    function persist() {
      var order = visibleIcons().map(function (i) { return i.getAttribute('data-ab-id'); });
      order.push(SENTINEL);
      hidden.forEach(function (h) { order.push(h.id); });
      lsSet(LS_KEY, JSON.stringify(order));
    }
    function killTray() {
      var t = document.querySelector('.pm-ab-tray:not(.pm-ab-ctx)');
      if (t && t.parentNode) t.parentNode.removeChild(t);
    }

    /* ---- boot: flatten groups, apply persisted order, detach hidden ---- */
    (function bootOrder() {
      var domIcons = $all('.icon[data-ab-id]', bar).filter(function (i) { return i !== moreBtn; });
      var map = {};
      domIcons.forEach(function (i) { map[i.getAttribute('data-ab-id')] = i; });
      var saved = null;
      try { saved = JSON.parse(lsGet(LS_KEY) || 'null'); } catch (e) { saved = null; }
      if (!saved || Object.prototype.toString.call(saved) !== '[object Array]') saved = null;
      var migratedLegacyActivityOrder = false;
      if (saved) saved = saved.map(function (id) { var canonical = id === 'gh-actions' || id === 'github_actions' || id === 'git' ? 'repository_automation' : id; if (canonical !== id) migratedLegacyActivityOrder = true; return canonical; });
      var visIds = [], hidIds = [], seen = {}, past = false;
      (saved || []).forEach(function (id) {
        if (id === SENTINEL) { past = true; return; }
        if (!map[id] || seen[id]) return;          /* persisted id missing from DOM: dropped */
        seen[id] = true;
        (past ? hidIds : visIds).push(id);
      });
      domIcons.forEach(function (i) {              /* unknown new ids: visible, at the end */
        var id = i.getAttribute('data-ab-id');
        if (!seen[id]) { seen[id] = true; visIds.push(id); }
      });
      visIds.forEach(function (id) { bar.insertBefore(map[id], moreBtn); });   /* moved, not cloned */
      hidIds.forEach(function (id) {
        var n = map[id];
        if (n.parentNode) n.parentNode.removeChild(n);
        hidden.push({ id: id, node: n });
      });
      $all('.pm6-ab-group', bar).forEach(function (g) {                        /* remove emptied wrappers */
        if (!g.querySelector('.icon') && g.parentNode) g.parentNode.removeChild(g);
      });
      syncMore();
      if (migratedLegacyActivityOrder) persist();
    })();

    /* ---- shared pointer-drag engine (bar icons + tray rows) ---- */
    function suppressNextClick() {
      /* one-shot window-CAPTURE suppressor: it runs before the document
         capture-stage page.go handler in wireActivityBar AND before the
         legacy body-level bubble handler (js-terminal-demo), so a drop
         never doubles as a click on either path. */
      var fn = function (e) {
        e.stopPropagation();
        e.preventDefault();
        window.removeEventListener('click', fn, true);
      };
      window.addEventListener('click', fn, true);
      setTimeout(function () { window.removeEventListener('click', fn, true); }, 0);
    }
    function computeSlots() {
      /* midpoints of the visible icons — pure vertical-list math, identical
         at 36px collapsed and 72px expanded */
      return visibleIcons().map(function (i) {
        var r = i.getBoundingClientRect();
        return { top: r.top, bottom: r.bottom, mid: r.top + r.height / 2 };
      });
    }
    function armGesture(e, node, id, fromTray, captureEl) {
      if (e.button !== 0) return;
      drag = { node: node, id: id, fromTray: !!fromTray, started: false, sx: e.clientX, sy: e.clientY, pid: e.pointerId };
      try { captureEl.setPointerCapture(e.pointerId); } catch (err) {}
      window.addEventListener('pointermove', onPointerMove);
      window.addEventListener('pointerup', onPointerUp);
      window.addEventListener('pointercancel', onPointerCancel);
    }
    function beginDrag() {
      drag.started = true;
      document.body.classList.add('pm-ab-dragging');   /* shows the More target + disables jiggle/hover-scale */
      killTray();
      var g = drag.node.cloneNode(true);               /* ghost is a throwaway clone; the real node moves at drop */
      g.classList.add('pm-ab-ghost');
      g.classList.remove('active');
      g.removeAttribute('tabindex'); g.removeAttribute('role'); g.setAttribute('aria-hidden', 'true');   /* a picture, not a control */
      var w = drag.fromTray ? moreBtn.getBoundingClientRect().width : drag.node.getBoundingClientRect().width;
      g.style.width = Math.max(32, Math.round(w)) + 'px';
      document.body.appendChild(g);
      drag.ghost = g;
      if (!drag.fromTray) drag.node.classList.add('pm-ab-drag-src');
      var ind = document.createElement('div');
      ind.className = 'pm-ab-drop-indicator';
      var br = bar.getBoundingClientRect();
      ind.style.left = (br.left + 4) + 'px';
      ind.style.width = (br.width - 8) + 'px';
      ind.style.display = 'none';
      document.body.appendChild(ind);
      drag.indicator = ind;
      drag.moreRect = moreBtn.getBoundingClientRect(); /* after the body class: More is visible now */
      drag.slots = computeSlots();
    }
    function onPointerMove(e) {
      if (!drag || e.pointerId !== drag.pid) return;
      if (!drag.started) {
        if (Math.abs(e.clientX - drag.sx) < 4 && Math.abs(e.clientY - drag.sy) < 4) return;   /* 4px threshold */
        beginDrag();
      }
      drag.ghost.style.left = (e.clientX + 6) + 'px';
      drag.ghost.style.top = (e.clientY - 12) + 'px';
      var mr = drag.moreRect;
      drag.overMore = !drag.fromTray &&
        e.clientX >= mr.left && e.clientX <= mr.right && e.clientY >= mr.top && e.clientY <= mr.bottom;
      moreBtn.classList.toggle('pm-ab-drop-hot', !!drag.overMore);
      if (drag.overMore) { drag.indicator.style.display = 'none'; drag.insertAt = -1; return; }
      var idx = drag.slots.length;
      for (var i = 0; i < drag.slots.length; i++) {
        if (e.clientY < drag.slots[i].mid) { idx = i; break; }
      }
      drag.insertAt = idx;
      var y = idx < drag.slots.length
        ? drag.slots[idx].top - 1
        : (drag.slots.length ? drag.slots[drag.slots.length - 1].bottom + 1 : mr.top - 4);
      drag.indicator.style.top = y + 'px';
      drag.indicator.style.display = 'block';
    }
    function onPointerUp(e) { if (drag && e.pointerId === drag.pid) endDrag(false); }
    function onPointerCancel(e) { if (drag && e.pointerId === drag.pid) endDrag(true); }
    function endDrag(cancelled) {
      var d = drag;
      drag = null;
      window.removeEventListener('pointermove', onPointerMove);
      window.removeEventListener('pointerup', onPointerUp);
      window.removeEventListener('pointercancel', onPointerCancel);
      if (!d || !d.started) return;                    /* below threshold: plain click proceeds */
      document.body.classList.remove('pm-ab-dragging');
      moreBtn.classList.remove('pm-ab-drop-hot');
      if (d.ghost && d.ghost.parentNode) d.ghost.parentNode.removeChild(d.ghost);
      if (d.indicator && d.indicator.parentNode) d.indicator.parentNode.removeChild(d.indicator);
      d.node.classList.remove('pm-ab-drag-src');
      if (!cancelled) applyDrop(d);
      suppressNextClick();
    }
    function applyDrop(d) {
      if (!d.fromTray && d.overMore) {                 /* drop-to-hide */
        if (d.node.parentNode) d.node.parentNode.removeChild(d.node);
        hidden.push({ id: d.id, node: d.node });
        syncMore();
        persist();
        return;
      }
      if (d.insertAt == null || d.insertAt < 0) return;
      var vis = visibleIcons();
      var ref = d.insertAt < vis.length ? vis[d.insertAt] : moreBtn;
      if (ref === d.node) return;
      if (d.fromTray) {
        for (var i = 0; i < hidden.length; i++) {
          if (hidden[i].id === d.id) { hidden.splice(i, 1); break; }
        }
        syncMore();
      }
      bar.insertBefore(d.node, ref);                   /* positioned restore / reorder */
      persist();
    }

    bar.addEventListener('pointerdown', function (e) {
      var icon = e.target && e.target.closest ? e.target.closest('#activityBar > .icon[data-ab-id]') : null;
      if (!icon || icon === moreBtn) return;
      armGesture(e, icon, icon.getAttribute('data-ab-id'), false, icon);
    });

    /* ---- FO-98: reorder and hide by keys ----
       The drag above is the pointer's way; every icon also has its own menu with Move up, Move down and Hide in More:
       a right click, Shift+F10 or the Menu key opens it (as the Home tab strip's tab menu opens), and Alt+ArrowUp /
       Alt+ArrowDown move the focused icon at once. The bar keeps its pattern (each icon a button in the tab order, no
       roving; Ctrl+1..9 follow the order as they always did). A move keeps the focus on the icon; a hide gives it to
       the next icon (the one before it when it was last; More when none is left). Each one is announced. A hidden
       icon comes back from More's menu, at the end of the bar, and moves from there. The shell owns the moves and the
       hide; a rail skin may draw the menu itself (PM_ACTIVITY_BAR.drawMenu, concept D's 41-more.js), else the shell
       draws a small one in its tray's look. */
    function iconName(node) { return node.getAttribute('aria-label') || node.getAttribute('data-pm-hover-label') || node.getAttribute('data-ab-id'); }
    function say(text) { try { if (window.PM_HOME && typeof window.PM_HOME.announce === 'function') window.PM_HOME.announce(text); } catch (e) {} }
    function moveIcon(node, delta, focus) {
      var vis = visibleIcons(), i = vis.indexOf(node), j = i + delta;
      if (i < 0 || j < 0 || j >= vis.length) return false;
      var hadFocus = document.activeElement === node;
      bar.insertBefore(node, delta < 0 ? vis[j] : (vis[j + 1] || moreBtn));   /* moved, not cloned */
      persist();
      if ((focus || hadFocus) && document.activeElement !== node) node.focus();   /* a moved node loses the focus */
      say(iconName(node) + ' moved ' + (delta < 0 ? 'up' : 'down') + ', ' + (j + 1) + ' of ' + vis.length);
      return true;
    }
    function hideIcon(node, focus) {
      var vis = visibleIcons(), i = vis.indexOf(node);
      if (i < 0) return false;
      var hadFocus = node.contains(document.activeElement);
      var next = vis[i + 1] || vis[i - 1] || moreBtn;
      node.parentNode.removeChild(node);
      hidden.push({ id: node.getAttribute('data-ab-id'), node: node });
      syncMore();
      persist();
      if (focus || hadFocus) next.focus();
      say(iconName(node) + ' hidden in More');
      return true;
    }
    function iconActions(node) {
      var vis = visibleIcons(), i = vis.indexOf(node);
      return [
        { id: 'up', label: 'Move up', key: 'Alt+↑', disabled: i <= 0 ? 'It is first on the bar' : null },
        { id: 'down', label: 'Move down', key: 'Alt+↓', disabled: i >= vis.length - 1 ? 'It is last on the bar' : null },
        { id: 'hide', label: 'Hide in More', key: null, disabled: null }
      ];
    }
    /* focus: the action came from the keys (Alt+arrows, a menu row picked by a key, or a menu the keys opened), so
       the focus lands on the bar */
    function runAction(node, id, focus) {
      if (!node.isConnected || node.parentNode !== bar) return false;
      if (id === 'up' || id === 'down') return moveIcon(node, id === 'up' ? -1 : 1, focus);
      if (id === 'hide') return hideIcon(node, focus);
      return false;
    }
    /* the shell's own menu (no skin drew one): the tray's look, rows as menu items, arrows and Home/End between them,
       Escape back to the icon, Tab on from the icon, a press outside closes it */
    function closeCtx(returnTo) {
      document.querySelectorAll('.pm-ab-ctx').forEach(function (m) { if (m.parentNode) m.parentNode.removeChild(m); });
      document.removeEventListener('pointerdown', ctxOutside, true);
      if (returnTo && returnTo.isConnected) returnTo.focus();
    }
    function ctxOutside(e) { var m = document.querySelector('.pm-ab-ctx'); if (m && !m.contains(e.target)) closeCtx(null); }
    function shellMenu(node, d) {
      closeCtx(null);
      killTray();
      var m = document.createElement('div');
      m.className = 'pm-ab-tray pm-ab-ctx';
      m.setAttribute('role', 'menu');
      m.setAttribute('aria-label', d.name + ' on the Activity bar');
      d.items.forEach(function (it) {
        var row = document.createElement('button');
        row.type = 'button';
        row.className = 'pm-ab-tray-row';
        row.setAttribute('role', 'menuitem');
        row.tabIndex = -1;
        row.textContent = it.label;
        if (it.key) row.setAttribute('aria-keyshortcuts', it.key === 'Alt+↑' ? 'Alt+ArrowUp' : 'Alt+ArrowDown');
        if (it.disabled) { row.setAttribute('aria-disabled', 'true'); row.title = it.disabled; }
        row.addEventListener('click', function (ev) {
          ev.stopPropagation();
          if (it.disabled) return;
          closeCtx(null);
          d.run(it.id);
        });
        m.appendChild(row);
      });
      m.addEventListener('keydown', function (ev) {
        var rows = $all('.pm-ab-tray-row', m), i = rows.indexOf(document.activeElement);
        var go = ev.key === 'ArrowDown' ? i + 1 : ev.key === 'ArrowUp' ? i - 1 : ev.key === 'Home' ? 0 : ev.key === 'End' ? rows.length - 1 : null;
        if (go != null) { ev.preventDefault(); rows[(go + rows.length) % rows.length].focus(); return; }
        if (ev.key === 'Escape') { ev.preventDefault(); ev.stopPropagation(); closeCtx(node); return; }
        if (ev.key === 'Tab') closeCtx(node);   /* back on the icon first, so Tab goes on from there */
      });
      /* the Menu key's own contextmenu comes on its keyup in Windows Chrome, to the row that now holds the focus */
      m.addEventListener('contextmenu', function (ev) { ev.preventDefault(); });
      document.body.appendChild(m);
      var r = node.getBoundingClientRect();
      var x = d.keyboard || d.x == null ? r.right + 8 : d.x, y = d.keyboard || d.y == null ? r.top : d.y;
      m.style.left = Math.min(x, window.innerWidth - m.offsetWidth - 8) + 'px';
      m.style.top = Math.min(y, Math.max(8, window.innerHeight - m.offsetHeight - 8)) + 'px';
      var first = $all('.pm-ab-tray-row', m).filter(function (b) { return b.getAttribute('aria-disabled') !== 'true'; })[0];
      if (first) first.focus();
      setTimeout(function () { document.addEventListener('pointerdown', ctxOutside, true); }, 0);
    }
    /* FO-98 round 4. Which input a menu's action came from is read when the action runs, not taken from the input that
       opened the menu: a right click's menu finished by End and Enter is a keyboard action, so a hide gives the focus
       to the next icon and a move keeps it on the icon, never on the menu's anchor (B). A menu the keys opened still
       lands the focus on the bar when a click finishes it, as before.
       The key that opens an icon's menu may send a contextmenu of its own as well; that one is swallowed (the menu also
       cancels one that reaches it), and no other. A real right click starts with a press, which ends the watch at once,
       as the focus coming back to the bar does (the menu dismissed, or its action done); it ends after a second
       anyway (C). */
    var keyMenuAt = -1e9, lastInputKey = false;
    document.addEventListener('keydown', function () { lastInputKey = true; }, true);
    window.addEventListener('pointerdown', function () { lastInputKey = false; keyMenuAt = -1e9; }, true);
    bar.addEventListener('focusin', function () { keyMenuAt = -1e9; });
    function openIconMenu(node, x, y, keyboard) {
      var d = { id: node.getAttribute('data-ab-id'), name: iconName(node), x: x, y: y, keyboard: !!keyboard, items: iconActions(node),
        run: function (a) { return runAction(node, a, !!keyboard || lastInputKey); } };
      var draw = window.PM_ACTIVITY_BAR && window.PM_ACTIVITY_BAR.drawMenu;
      if (typeof draw === 'function') { try { if (draw(node, d)) return; } catch (err) {} }
      shellMenu(node, d);
    }
    bar.addEventListener('keydown', function (e) {
      if (e.defaultPrevented || e.repeat) return;
      var icon = e.target;
      if (!icon || !icon.matches || !icon.matches('#activityBar > .icon[data-ab-id]') || icon === moreBtn) return;
      if ((e.key === 'F10' && e.shiftKey && !e.altKey && !e.ctrlKey && !e.metaKey) || e.key === 'ContextMenu') {
        e.preventDefault();
        openIconMenu(icon, null, null, true);
        keyMenuAt = performance.now();   /* after the open: the focus has left the bar for the menu */
        return;
      }
      if (e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) {
        e.preventDefault();
        runAction(icon, e.key === 'ArrowUp' ? 'up' : 'down', true);
      }
    });
    bar.addEventListener('contextmenu', function (e) {
      var icon = e.target && e.target.closest ? e.target.closest('#activityBar > .icon[data-ab-id]') : null;
      if (!icon || icon === moreBtn) return;
      e.preventDefault();
      if (performance.now() - keyMenuAt < 1000) { keyMenuAt = -1e9; return; }   /* the companion of the key that opened its menu */
      openIconMenu(icon, e.clientX, e.clientY, false);
    });
    window.PM_ACTIVITY_BAR = Object.assign(window.PM_ACTIVITY_BAR || {}, {
      actions: iconActions, run: runAction, openMenu: openIconMenu, drawMenu: (window.PM_ACTIVITY_BAR && window.PM_ACTIVITY_BAR.drawMenu) || null
    });

    /* ---- More tray popover (cloned from the terminal overflow-menu
       pattern: body-appended, outside-click close) ---- */
    function restoreHidden(id, beforeNode) {
      for (var i = 0; i < hidden.length; i++) {
        if (hidden[i].id !== id) continue;
        var h = hidden.splice(i, 1)[0];
        bar.insertBefore(h.node, beforeNode || moreBtn);   /* default: end of the visible list */
        syncMore();
        persist();
        return h;
      }
      return null;
    }
    function buildTrayRow(h) {
      var row = document.createElement('button');
      row.type = 'button';
      row.className = 'pm-ab-tray-row';
      row.setAttribute('data-ab-id', h.id);
      var ico = document.createElement('span');
      ico.className = 'pm-ab-tray-ico';
      var svg = h.node.querySelector('svg');
      if (svg) ico.appendChild(svg.cloneNode(true));   /* display clone only; the real node stays in the map */
      row.appendChild(ico);
      var label = document.createElement('span');
      /* the hover tags move an icon's title to data-pm-hover-native-title (pm-hover-tags-js), so the row reads its
         name there, then its hover label or its own name, never a raw id while it has one (FO-96) */
      label.textContent = h.node.getAttribute('title') || h.node.getAttribute('data-pm-hover-native-title') ||
        h.node.getAttribute('data-pm-hover-label') || h.node.getAttribute('aria-label') || h.id;
      row.appendChild(label);
      row.addEventListener('click', function (ev) {    /* click = restore to end of visible */
        ev.stopPropagation();
        restoreHidden(h.id, null);
        refreshTray();
      });
      row.addEventListener('pointerdown', function (ev) {   /* drag back onto the bar = positioned restore */
        armGesture(ev, h.node, h.id, true, row);
      });
      return row;
    }
    function refreshTray() {
      var tray = document.querySelector('.pm-ab-tray:not(.pm-ab-ctx)');
      if (!tray) return;
      if (!hidden.length) { killTray(); return; }
      while (tray.firstChild) tray.removeChild(tray.firstChild);
      hidden.forEach(function (h) { tray.appendChild(buildTrayRow(h)); });
    }
    document.addEventListener('click', function (e) {
      var btn = e.target && e.target.closest ? e.target.closest('#abMoreBtn') : null;
      if (!btn) return;
      e.stopPropagation();       /* keep the legacy .icon body handler from claiming More */
      e.preventDefault();
      var existing = document.querySelector('.pm-ab-tray:not(.pm-ab-ctx)');
      if (existing) { killTray(); return; }
      if (!hidden.length) return;
      var m = document.createElement('div');
      m.className = 'pm-ab-tray';
      hidden.forEach(function (h) { m.appendChild(buildTrayRow(h)); });
      document.body.appendChild(m);
      var r = moreBtn.getBoundingClientRect();
      m.style.left = (r.right + 8) + 'px';
      m.style.top = Math.min(r.top, Math.max(8, window.innerHeight - m.offsetHeight - 8)) + 'px';
      setTimeout(function () {
        function close(ev) {
          if (m.contains(ev.target)) return;
          if (m.parentNode) m.parentNode.removeChild(m);
          document.removeEventListener('click', close);
        }
        document.addEventListener('click', close);
      }, 0);
    }, true);
  }

  /* ================= theme + project title-bar sprout menus =================
     Theme model: family (friendly|glass|retro|basic|nier) x mode (light|dark|auto). NieR is the fifth family
     (PM7 build Q22, 2026-10-30): it paints over Basic's tokens (PM_THEME_PAINT_FAMILY answers 'basic' for it, and the
     NieR engine, settings kit.d/18-nier.js, writes html[data-o55-nier] and runs its own transition), so data-theme
     still carries one of the 8 painted slugs.
     Persistence: pm.themeFamily + pm.themeMode, plus the resolved slug kept in
     the legacy pm.theme key for older readers. Auto follows the OS via
     prefers-color-scheme and re-resolves live on scheme change.
     data-theme on <html> ALWAYS carries one of the 8 resolved slugs, so every
     [data-theme…] CSS block and the /-light$/ glass-alpha clamps keep working. */
  var PM_THEME_FAMILIES = { basic: 'Basic', friendly: 'Friendly', glass: 'Glass', retro: 'Retro', nier: 'NieR' };
  var PM_THEME_MODES = ['light', 'dark', 'auto'];
  var PM_THEME_SLUGS = {
    'friendly-dark': 'Friendly Dark',
    'friendly-light': 'Friendly Light',
    'glass-dark': 'Glass Dark',
    'glass-light': 'Glass Light',
    'retro-dark': 'Retro Dark',
    'retro-light': 'Retro Light',
    'basic-dark': 'Basic Dark',
    'basic-light': 'Basic Light',
    'nier-dark': 'NieR Dark',
    'nier-light': 'NieR Light'
  };
  var PM_THEME_SLUG_RE = /^(friendly|glass|retro|basic|nier)-(light|dark)$/;
  var themeState = { family: 'friendly', mode: 'dark' };

  function themeLsGet(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
  function themeLsSet(k, v) { try { window.localStorage.setItem(k, v); } catch (e) {} }

  function themeResolveScheme(mode) {
    if (mode === 'light') return 'light';
    if (mode === 'dark') return 'dark';
    try {
      if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) return 'dark';
    } catch (e) {}
    return 'light';
  }

  function themeReadState() {
    var fam = themeLsGet('pm.themeFamily');
    var mode = themeLsGet('pm.themeMode');
    var leg = PM_THEME_SLUG_RE.exec(themeLsGet('pm.theme') || '');
    if (!PM_THEME_FAMILIES[fam]) fam = leg ? leg[1] : 'friendly';
    if (PM_THEME_MODES.indexOf(mode) < 0) mode = leg ? leg[2] : 'dark';
    return { family: fam, mode: mode };
  }

  function themeApply(family, mode, opts) {
    opts = opts || {};
    if (!PM_THEME_FAMILIES[family]) family = 'friendly';
    if (PM_THEME_MODES.indexOf(mode) < 0) mode = 'dark';
    themeState.family = family;
    themeState.mode = mode;
    var slug = (function(f){var q=f==='nier'?'basic':f;try{var p=typeof window.PM_THEME_PAINT_FAMILY==='function'?window.PM_THEME_PAINT_FAMILY(f):q;return /^(friendly|glass|retro|basic)$/.test(p)?p:q;}catch(e){return q;}})(family) + '-' + themeResolveScheme(mode);
    var prev = document.documentElement.getAttribute('data-theme');
    if (prev !== slug) document.documentElement.setAttribute('data-theme', slug);
    if (opts.persist !== false) {
      themeLsSet('pm.themeFamily', family);
      themeLsSet('pm.themeMode', mode);
      themeLsSet('pm.theme', slug);
    }
    themeSyncChrome();
    if (opts.dispatch !== false && prev !== slug) {
      var btn = byId('themeSelect');
      if (btn) {
        try { btn.dispatchEvent(new Event('change', { bubbles: true })); } catch (e0) {}
      }
    }
    if (window.PM_GLASS_LOCK_REFRESH) {
      try { window.PM_GLASS_LOCK_REFRESH(); } catch (e1) {}
    }
    return slug;
  }

  function themeSyncChrome() {
    var family = themeState.family;
    var mode = themeState.mode;
    var scheme = themeResolveScheme(mode);
    var slug = family + '-' + scheme;
    var btn = byId('themeSelect');
    var label = byId('themeMenuLabel');
    var menu = byId('themeMenu');
    if (btn) {
      btn.setAttribute('data-value', slug);
      btn.setAttribute('data-mode-icon', mode === 'light' ? 'sun' : (mode === 'dark' ? 'moon' : 'auto'));
      var paintLabel = typeof window.PM_THEME_PAINT_LABEL === 'function' ? window.PM_THEME_PAINT_LABEL() : '';
      var title = paintLabel ? 'Theme: ' + paintLabel + (mode === 'auto' ? ' (Auto)' : ' (' + (scheme === 'light' ? 'Light' : 'Dark') + ')') :
        'Theme: ' + PM_THEME_FAMILIES[family] +
        (mode === 'auto' ? ' (Auto)' : ' (' + PM_THEME_SLUGS[slug] + ')');
      btn.setAttribute('title', title);
      if (btn.hasAttribute('aria-label')) btn.setAttribute('aria-label', title);
      try { btn.value = slug; } catch (e0) {}
    }
    if (label) label.textContent = (typeof window.PM_THEME_PAINT_LABEL === 'function' && window.PM_THEME_PAINT_LABEL()) || PM_THEME_FAMILIES[family] || family;
    if (menu) {
      menu.querySelectorAll('.pm6-tt-mode').forEach(function (b) {
        b.setAttribute('aria-checked', b.getAttribute('data-mode-value') === mode ? 'true' : 'false');
      });
      menu.querySelectorAll('.pm6-tt-family').forEach(function (row) {
        var on = row.getAttribute('data-family') === family;
        row.classList.toggle('is-selected', on);
        row.setAttribute('aria-checked', on ? 'true' : 'false');
        row.querySelectorAll('.pm6-tt-chip').forEach(function (chip) {
          chip.classList.toggle('is-active', chip.getAttribute('data-chip') === family + '-' + scheme);
        });
      });
    }
  }

  /* the bar's menus open and close through the menu sprout, PM6_SPROUT (base/script/pm7-sprout.js) */
  function tbMenuIsOpen(menu) { return window.PM6_SPROUT.isOpen(menu); }
  /* A title-bar menu hangs below the bar over the page, and the bar is a stacking context (z-index 50) beneath the
     panels' resize strips (z-index 100; it stays there so the switcher's chips, at 51, are drawn over it). The strips are
     clear, so a menu over one looked whole but gave the strip its clicks: the project menu's rows, which reach the left
     panel's edge, started a resize drag instead of a pick (Retro at full width). While one of the bar's menus is open
     the strips take no pointer (style-002.css, .app-shell[data-tb-menu-open]). */
  function tbMenuShield() {
    var shell = document.querySelector('.app-shell');
    if (!shell) return;
    var open = false;
    document.querySelectorAll('.title-bar .pm6-tb-menu').forEach(function (m) { if (!open && tbMenuIsOpen(m)) open = true; });
    if (open !== shell.hasAttribute('data-tb-menu-open')) { if (open) shell.setAttribute('data-tb-menu-open', ''); else shell.removeAttribute('data-tb-menu-open'); }
  }
  function tbMenuOpen(menu, btn) {
    if (window.PipSoundMenu && window.PipSoundMenu.isOpen) window.PipSoundMenu.close();
    window.PM6_SPROUT.open(menu, null, btn);
    tbMenuShield();
  }
  function tbMenuClose(menu) {
    window.PM6_SPROUT.close(menu);
    tbMenuShield();
  }
  function tbCloseAllMenus(except) {
    if (except !== 'pipsound' && window.PipSoundMenu && window.PipSoundMenu.isOpen) window.PipSoundMenu.close();
    document.querySelectorAll('.pm6-tb-menu').forEach(function (m) {
      if (except && m === except) return;
      if (tbMenuIsOpen(m)) {
        tbMenuClose(m);
        /* the project menu's close is a declared local action on every path (outside click, page Esc, another menu
           opening), not only its own keys and picks (Muse review m2) */
        if (m.id === 'projectMenu') projectNote('ui', 'ui.project_switcher.close');
      }
      var wrap = m.closest('.pm6-tb-menu-wrap');
      var btn = wrap && wrap.querySelector('.pm6-tb-menu-trigger');
      if (btn && btn.getAttribute('aria-expanded') !== 'false') btn.setAttribute('aria-expanded', 'false');   /* O55: only a change (T8) */
    });
  }

  window.PM_THEME = {
    get: function () {
      return document.documentElement.getAttribute('data-theme') ||
        (themeState.family + '-' + themeResolveScheme(themeState.mode));
    },
    getFamily: function () { return themeState.family; },
    getMode: function () { return themeState.mode; },
    setFamily: function (f, opts) {
      return themeApply(f, themeState.mode, opts || {});
    },
    setPair: function (f, m, opts) {
      return themeApply(f, m, opts || {});
    },
    setMode: function (m, opts) {
      return themeApply(themeState.family, m, opts || {});
    },
    /* legacy/settings path: full slug ('retro-light') parses into
       family + EXPLICIT mode (a slug pick can never mean auto) */
    set: function (t, opts) {
      var m = PM_THEME_SLUG_RE.exec(t || '');
      if (!m) return themeApply(themeState.family, themeState.mode, opts || {});
      return themeApply(m[1], m[2], opts || {});
    },
    syncChrome: function () { themeSyncChrome(); }
  };

  function wireTheme() {
    var btn = byId('themeSelect');
    var menu = byId('themeMenu');
    if (!btn || !menu) return;

    /* boot: adopt the head-snippet state (already migrated + resolved pre-paint);
       re-persist so a legacy-only profile gains the family/mode keys. */
    var st = { family: 'basic', mode: 'dark' };
    themeApply(st.family, st.mode, { dispatch: false, persist: false });

    btn.addEventListener('click', function (ev) {
      ev.preventDefault();
      ev.stopPropagation();
      if (window.PM_TB_SEARCH && window.PM_TB_SEARCH.close) window.PM_TB_SEARCH.close();
      var open = tbMenuIsOpen(menu);
      tbCloseAllMenus(open ? null : menu);
      if (open) {
        tbMenuClose(menu);
        btn.setAttribute('aria-expanded', 'false');
      } else {
        tbMenuOpen(menu, btn);
        btn.setAttribute('aria-expanded', 'true');
      }
    });

    menu.addEventListener('click', function (ev) {
      var seg = ev.target && ev.target.closest ? ev.target.closest('.pm6-tt-mode[data-mode-value]') : null;
      if (seg) {
        ev.preventDefault();
        var modeValue = seg.getAttribute('data-mode-value');   /* O55: the radio answers first (B4) */
        menu.querySelectorAll('.pm6-tt-mode').forEach(function (b) { b.setAttribute('aria-checked', b === seg ? 'true' : 'false'); });
        if (window.PM_THEME_TRANSITION) window.PM_THEME_TRANSITION(function () { window.PM7_SETTINGS_TOME.setChromeThemeMode(modeValue); }, { mode: modeValue });
        else window.PM7_SETTINGS_TOME.setChromeThemeMode(modeValue);
        return; /* mode is a filter, not a final pick: menu stays open */
      }
      var row = ev.target && ev.target.closest ? ev.target.closest('.pm6-tt-family[data-family]') : null;
      if (!row) return;
      ev.preventDefault();
      var familyValue = row.getAttribute('data-family');   /* O55: the row answers first (B4) */
      menu.querySelectorAll('.pm6-tt-family').forEach(function (r) { var on = r === row; r.classList.toggle('is-selected', on); r.setAttribute('aria-checked', on ? 'true' : 'false'); });
      /* O55 Q22: a switch into or out of NieR plays NieR's own transition (settings kit.d/18-nier.js), so it is not covered twice */
      var nierSide = familyValue === 'nier' || document.documentElement.getAttribute('data-o55-nier') === 'on';
      if (window.PM_THEME_TRANSITION && !nierSide) window.PM_THEME_TRANSITION(function () { window.PM7_SETTINGS_TOME.setChromeThemeFamily(familyValue); }, { family: familyValue });
      else window.PM7_SETTINGS_TOME.setChromeThemeFamily(familyValue);
      tbMenuClose(menu);
      btn.setAttribute('aria-expanded', 'false');
    });

    /* auto mode: re-resolve + reapply when the OS color scheme flips */
    try {
      if (window.matchMedia) {
        var mq = window.matchMedia('(prefers-color-scheme: dark)');
        var onSchemeChange = function () {
          if (themeState.mode !== 'auto') return;
          themeApply(themeState.family, themeState.mode, {});
        };
        if (mq.addEventListener) mq.addEventListener('change', onSchemeChange);
        else if (mq.addListener) mq.addListener(onSchemeChange);
      }
    } catch (e) {}
  }

  /* ================= the project box (option A "Tab"; F3-661, DL-236) =================
     One of the title bar's tabs: the page tabs' height, type and resting ink, a folder from PMG, a drawn chevron, the
     project's badge, and the chosen tab's chip while its menu is open (style-002.css with the switcher tokens). The menu
     lists every project in two-line rows: renderProjectRow is the one row renderer, and onboarding adds its project through
     PM_PROJECT_BOX.add (O55.shell.selectProject). The badge and each row's state read the work projection,
     PM_WORK.project(id), which keeps B5's order; the box passes it the active project's unsaved shell state. A pick
     dispatches cmd.project.switch_active_tab (B1), Ctrl/Cmd+Enter or Ctrl/Cmd+click cmd.project.open_in_new_workspace_tab
     (B6), and Ctrl+Shift+P opens the menu (ui.project_switcher.open, B2). #projectMenuLabel keeps the bare project name:
     Home, Settings, the dashboard and the sound binding read it. The chosen tab's chip follows the box's width in the same
     frame (glass.js, the #projectMenuWrap observer), and the density ladder runs again whenever the box changes width. */
  /* B5: needs you > blocked > working > unsaved > calm (calm has no mark) */
  var PROJECT_STATES = {
    waiting: { rank: 4, word: 'Needs you' },
    blocked: { rank: 3, word: 'Blocked' },
    working: { rank: 2, word: 'Working' },
    'change-modified': { rank: 1, word: 'Unsaved' }
  };
  var projectLog = [];
  function projectEsc(v) { return String(v == null ? '' : v).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function projectIcon(name, px) { var G = window.PMG; return G && G.icon ? G.icon(name, px) : ''; }
  /* one state for a project: the highest-ranked key the projection reports, with its phrase */
  function projectNormalize(v) {
    if (!v) return { key: '', say: '' };
    if (typeof v === 'string') return PROJECT_STATES[v] ? { key: v, say: '' } : { key: '', say: '' };
    var keys = Array.isArray(v.keys) ? v.keys.slice() : [v.key], best = '';
    keys.forEach(function (k) { if (PROJECT_STATES[k] && (!best || PROJECT_STATES[k].rank > PROJECT_STATES[best].rank)) best = k; });
    return { key: best, say: best ? String(v.say || '') : '' };
  }
  /* FinalGUISpec 3.4's "unsaved shell state": a Home tab with unsaved changes, read from the layout Home has bound to
     that project (Home keys projects by name: PMW.unsaved). Right after a pick Home still holds the old project's layout,
     so the new one reads calm until Home has loaded it; Home fires pm7.home.unsaved whenever the bound project or its
     unsaved state changes (a dirty mark, a close, a restore) */
  function projectUnsaved(id) {
    var P = window.PMW;
    if (!P || typeof P.unsaved !== 'function') return false;
    var row = projectRows().filter(function (r) { return r.getAttribute('data-project') === id; })[0];
    try { return !!P.unsaved(row ? projectInfo(row).name : id); } catch (e) { return false; }
  }
  function projectState(id) {
    var W = window.PM_WORK;
    if (!W || typeof W.project !== 'function') return { key: '', say: '' };
    try { return projectNormalize(W.project(id, { unsaved: projectUnsaved(id) })); } catch (e) { return { key: '', say: '' }; }
  }
  function projectInfo(item) {
    var id = item.getAttribute('data-project') || '';
    return {
      id: id, name: item.getAttribute('data-project-name') || id, path: item.getAttribute('data-project-path') || '',
      branch: item.getAttribute('data-project-branch') || '', stack: item.getAttribute('data-project-stack') || ''
    };
  }
  /* the path summary (FinalGUISpec 3.4, B3): the hover tag and the rows carry it, the box shows the name */
  function projectWhere(info, on) { return info.path ? info.path + (info.branch ? (on ? ' on ' : ' · ') + info.branch : '') : info.branch; }
  function projectMonogram(name) { var m = /[A-Za-z0-9]/.exec(name || ''); return m ? m[0].toUpperCase() : '?'; }
  function projectRows() { var menu = byId('projectMenu'); return menu ? $all('.pm6-tb-menu-item[data-project]', menu) : []; }
  function projectSelected() {
    var rows = projectRows();
    for (var i = 0; i < rows.length; i++) if (rows[i].classList.contains('is-selected')) return rows[i];
    return rows[0] || null;
  }
  /* the one row renderer: a monogram tile, the name, the path and branch, and the state in words beside its mark */
  function renderProjectRow(item) {
    var info = projectInfo(item), st = projectState(info.id), where = projectWhere(info, false), G = window.PMG;
    var cur = item.classList.contains('is-selected');
    var word = st.key ? PROJECT_STATES[st.key].word : '', sig = [info.name, where, st.key, !!G, cur].join('|');
    if (item.__pmProjectRow === sig) return item;
    item.__pmProjectRow = sig;
    /* the chosen row tells assistive tech it is the current project (Muse review m1), not only by its material */
    if (cur) item.setAttribute('aria-current', 'true'); else item.removeAttribute('aria-current');
    item.setAttribute('data-state', st.key || 'idle');
    item.setAttribute('aria-label', info.name + (cur ? ', current project' : '') + (where ? ', ' + projectWhere(info, true) : '') + (word ? ', ' + word : ''));
    item.innerHTML = '<span class="pm6-tb-project-tile" aria-hidden="true">' + projectEsc(projectMonogram(info.name)) + '</span>' +
      '<span class="pm6-tb-project-text"><b class="pm6-tb-project-name">' + projectEsc(info.name) + '</b>' +
      (where ? '<small class="pm6-tb-project-path">' + projectEsc(where) + '</small>' : '') + '</span>' +
      '<span class="pm6-tb-project-state" aria-hidden="true">' + (st.key && G && G.calm ? G.calm(st.key, 12) + '<span class="pm6-tb-project-state-word">' + projectEsc(word) + '</span>' : '') + '</span>';
    return item;
  }
  function renderProjectAll(item) {
    if (!item || item.__pmProjectRow === 'all' || !window.PMG) return;
    item.__pmProjectRow = 'all';
    item.innerHTML = '<span class="pm6-tb-project-tile" aria-hidden="true">' + projectIcon('grid', 14) + '</span>' +
      '<span class="pm6-tb-project-text"><b class="pm6-tb-project-name">All projects</b></span>' +
      '<span class="pm6-tb-project-state" aria-hidden="true">' + projectIcon('arrow-right', 13) + '</span>';
  }
  /* the box: its folder and chevron once, its badge whenever the state changes, its hover tag (the name, then the path
     summary, the stack and the state: B3) and its name for assistive tech (the folded box keeps the name) */
  function paintProjectButton() {
    var btn = byId('projectMenuBtn'), label = byId('projectMenuLabel'), wrap = byId('projectMenuWrap');
    if (!btn || !label) return false;
    var item = projectSelected(), info = item ? projectInfo(item) : { id: label.textContent.trim(), name: label.textContent.trim(), path: '', branch: '', stack: '' };
    var name = label.textContent.trim() || info.name, st = projectState(info.id), G = window.PMG, widthMoved = false;
    var ico = btn.querySelector('.pm6-tb-project-ico'), chev = btn.querySelector('.pm6-tb-project-chevron'), badge = btn.querySelector('.pm6-tb-project-badge');
    if (G && ico && !ico.firstChild) ico.innerHTML = projectIcon('folder', 15);
    if (G && chev && !chev.firstChild) chev.innerHTML = projectIcon('chevron-down', 12);
    if (badge && G && badge.getAttribute('data-k') !== (st.key || 'idle')) {
      badge.setAttribute('data-k', st.key || 'idle');
      if (badge.hidden !== !st.key) widthMoved = true;
      badge.innerHTML = st.key ? (st.key === 'change-modified' ? G.calm(st.key, 12) : G.status(st.key, 12)) : '';
      badge.hidden = !st.key;
    }
    if (btn.getAttribute('data-state') !== (st.key || 'idle')) btn.setAttribute('data-state', st.key || 'idle');
    var word = st.key ? PROJECT_STATES[st.key].word : '', say = st.say || word;
    var detail = [projectWhere(info, true), info.stack, say].filter(Boolean).join(' · ') + '. Switch project: Ctrl+Shift+P';
    if (btn.getAttribute('data-pm-hover-label') !== name) btn.setAttribute('data-pm-hover-label', name);
    if (btn.getAttribute('data-pm-hover-detail') !== detail) btn.setAttribute('data-pm-hover-detail', detail);
    var folded = wrap && wrap.getAttribute('data-mode') === 'icon';
    var aria = folded || say ? 'Project: ' + name + (say ? ', ' + say : '') : '';
    if (aria) { if (btn.getAttribute('aria-label') !== aria) btn.setAttribute('aria-label', aria); }
    else if (btn.hasAttribute('aria-label')) btn.removeAttribute('aria-label');
    return widthMoved;
  }
  function refreshProjectBox() {
    var menu = byId('projectMenu');
    projectRows().forEach(renderProjectRow);
    if (menu) {
      renderProjectAll(menu.querySelector('.pm6-tb-project-all'));
      var P = window.PM_PROJECTS, subtitle = menu.querySelector('.pjx-tb-noproj-s');
      if (subtitle && P?.chat) {
        var text = P.w('nc.tb.sub', { n: P.chat.list().length });
        if (subtitle.textContent !== text) subtitle.textContent = text;
      }
    }
    if (paintProjectButton() && window.PM_TB_DENSITY) window.PM_TB_DENSITY.apply();
  }
  function projectNote(kind, id, payload) {
    var row = { kind: kind, id: id, payload: payload || {}, at: Date.now() };
    projectLog.push(row); if (projectLog.length > 50) projectLog.shift();
    try { window.dispatchEvent(new CustomEvent(kind === 'command' ? 'pm7.project.command' : 'pm7.project.ui_action', { detail: row })); } catch (e) {}
  }
  /* the shell state controller's answer in this concept: the chosen row, the label, the box */
  function selectProjectRow(item) {
    var label = byId('projectMenuLabel');
    if (!item) return false;
    var info = projectInfo(item);
    /* onboarding names its project in PM_ACTIVE_PROJECT_ID, which Settings and the sound binding read before the chosen
       row (pm4-settings-js.js projectRecord): a pick keeps it in step, before the label changes, so the reload they run on
       that change reads the picked project (Astra W2 review, integration note) */
    if (typeof window.PM_ACTIVE_PROJECT_ID === 'string' && window.PM_ACTIVE_PROJECT_ID !== info.id) window.PM_ACTIVE_PROJECT_ID = info.id;
    projectRows().forEach(function (el) { if (el.classList.contains('is-selected') !== (el === item)) { el.classList.toggle('is-selected', el === item); renderProjectRow(el); } });
    if (label && label.textContent !== info.name) label.textContent = info.name;
    paintProjectButton();
    window.dispatchEvent(new CustomEvent('pm7.project.selected', { detail: { id: info.id } }));
    return true;
  }
  function projectMenuOpen(focusRow) {
    var btn = byId('projectMenuBtn'), menu = byId('projectMenu');
    if (!btn || !menu) return;
    if (!tbMenuIsOpen(menu)) {
      if (window.PM_TB_SEARCH && window.PM_TB_SEARCH.close) window.PM_TB_SEARCH.close();
      tbCloseAllMenus(menu);
      refreshProjectBox();
      tbMenuOpen(menu, btn);
      btn.setAttribute('aria-expanded', 'true');
      projectNote('ui', 'ui.project_switcher.open');
    }
    if (focusRow) { var row = projectSelected(); if (row) try { row.focus({ preventScroll: true }); } catch (e) { row.focus(); } }
  }
  function projectMenuClose(refocus) {
    var btn = byId('projectMenuBtn'), menu = byId('projectMenu');
    if (!btn || !menu) return;
    var had = menu.contains(document.activeElement);
    if (tbMenuIsOpen(menu)) { tbMenuClose(menu); projectNote('ui', 'ui.project_switcher.close'); }
    if (btn.getAttribute('aria-expanded') !== 'false') btn.setAttribute('aria-expanded', 'false');
    if (refocus || had) try { btn.focus({ preventScroll: true }); } catch (e) {}
  }
  function pickProject(item, newTab, viaKey) {
    window.PM_PROJECTS?.chat?.close();
    var info = projectInfo(item);
    projectNote('command', newTab ? 'cmd.project.open_in_new_workspace_tab' : 'cmd.project.switch_active_tab', { project_id: info.id, source: 'title_bar_project_box' });
    selectProjectRow(item);
    projectMenuClose(viaKey);
  }

  function wireProjectMenu() {
    var btn = byId('projectMenuBtn');
    var menu = byId('projectMenu');
    if (!btn || !menu) return;

    btn.addEventListener('click', function (ev) {
      ev.preventDefault();
      ev.stopPropagation();
      if (tbMenuIsOpen(menu)) projectMenuClose(false);
      else projectMenuOpen(ev.detail === 0);
    });
    btn.addEventListener('keydown', function (ev) {
      if (ev.key !== 'ArrowDown' || ev.altKey || ev.ctrlKey || ev.metaKey) return;
      ev.preventDefault();
      projectMenuOpen(true);
    });

    menu.addEventListener('click', function (ev) {
      var t = ev.target && ev.target.closest ? ev.target : null;
      if (t && t.closest('.pjx-tb-noproj')) {
        ev.preventDefault();
        projectMenuClose(false);
        window.PM_PROJECTS?.chat?.openCurrent();
        return;
      }
      if (t && t.closest('.pm6-tb-project-all')) {
        ev.preventDefault();
        projectNote('ui', 'ui.project_switcher.all_projects', { tab_id: 'projects' });
        projectMenuClose(false);
        try { if (window.PM_PAGES && window.PM_PAGES.go) window.PM_PAGES.go('projects'); } catch (e0) {}
        return;
      }
      var item = t ? t.closest('.pm6-tb-menu-item[data-project]') : null;
      if (!item) return;
      ev.preventDefault();
      pickProject(item, ev.ctrlKey || ev.metaKey, ev.detail === 0);
    });
    /* the menu's keys: arrows, Home and End move between rows; Ctrl/Cmd+Enter opens a row in a new workspace tab;
       Escape closes and hands focus back to the box (the page-wide Escape closes every other menu) */
    menu.addEventListener('keydown', function (ev) {
      var items = $all('.pm6-tb-menu-item', menu), i = items.indexOf(document.activeElement);
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp' || ev.key === 'Home' || ev.key === 'End') {
        ev.preventDefault();
        var n = ev.key === 'Home' ? 0 : ev.key === 'End' ? items.length - 1 : ev.key === 'ArrowDown' ? (i + 1) % items.length : (i - 1 + items.length) % items.length;
        if (items[n]) items[n].focus({ preventScroll: true });
      } else if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) {
        var row = document.activeElement && document.activeElement.closest ? document.activeElement.closest('.pm6-tb-menu-item[data-project]') : null;
        if (!row || !menu.contains(row)) return;
        ev.preventDefault();
        pickProject(row, true, true);
      } else if (ev.key === 'Escape') {
        projectMenuClose(true);
      } else if (ev.key === 'Tab') {
        /* Tab and Shift+Tab close the menu and hand focus back to the box, as the theme menu does; walking out of an
           open menu left it open with focus on the page tabs (Muse review M1) */
        ev.preventDefault();
        projectMenuClose(true);
      }
    });
    /* Ctrl+Shift+P (FinalGUISpec's keyboard table; F3-058): open the menu on the chosen row. Never under the onboarding
       window or the tour, which cover the title bar. */
    document.addEventListener('keydown', function (ev) {
      if (!(ev.ctrlKey || ev.metaKey) || !ev.shiftKey || ev.altKey || ev.code !== 'KeyP' || ev.repeat) return;
      var root = document.documentElement;
      if (root.hasAttribute('data-o55-open') || root.hasAttribute('data-o55-tour')) return;
      ev.preventDefault();
      ev.stopPropagation();
      projectMenuOpen(true);
    }, true);

    refreshProjectBox();
    /* PMG and the work projection are head modules, so both are here first; the projection says when its states change
       (also as the window event, which is all this listens to), and Home when a tab gains or loses unsaved changes */
    window.addEventListener('pm7.work.changed', refreshProjectBox);
    window.addEventListener('pm7.home.unsaved', refreshProjectBox);

    window.PM_PROJECT_BOX = {
      /* the one row renderer: a row element with data-project (and data-project-name, -path, -branch, -stack) */
      row: renderProjectRow,
      /* a project the menu does not list yet: a row from the renderer, first in the list. A listed project takes the
         name, path, branch and stack given (onboarding's draft can add them after the row exists) */
      add: function (id, info) {
        info = info || {};
        var found = projectRows().filter(function (r) { return r.getAttribute('data-project') === id; })[0];
        if (found) {
          if (info.name && info.name !== id) found.setAttribute('data-project-name', info.name);
          ['path', 'branch', 'stack'].forEach(function (k) { if (info[k]) found.setAttribute('data-project-' + k, info[k]); });
          renderProjectRow(found);
          if (found.classList.contains('is-selected')) paintProjectButton();
          return found;
        }
        var item = document.createElement('button');
        item.type = 'button'; item.className = 'pm6-tb-menu-item'; item.setAttribute('role', 'menuitem');
        item.setAttribute('data-project', id);
        if (info.name && info.name !== id) item.setAttribute('data-project-name', info.name);
        ['path', 'branch', 'stack'].forEach(function (k) { if (info[k]) item.setAttribute('data-project-' + k, info[k]); });
        item.setAttribute('data-command-id', 'cmd.project.switch_active_tab');
        item.setAttribute('data-binding-id', 'shell.project.pick');
        var first = projectRows()[0];
        menu.insertBefore(renderProjectRow(item), first || menu.querySelector('.pm6-tb-project-sep'));
        return item;
      },
      select: function (id) { return selectProjectRow(projectRows().filter(function (r) { return r.getAttribute('data-project') === id; })[0] || null); },
      remove: function (id) {
        var row = projectRows().find(function (r) { return r.getAttribute('data-project') === id; });
        if (!row || row.classList.contains('is-selected') || row.hasAttribute('data-o55-added')) return false;
        row.remove();
        return true;
      },
      state: projectState,
      states: function () { return Object.keys(PROJECT_STATES); },
      refresh: refreshProjectBox,
      open: function () { projectMenuOpen(false); },
      close: function () { projectMenuClose(false); },
      log: function () { return projectLog.slice(); }
    };
  }

  function wireTitleBarMenusDismiss() {
    window.PM_TB_CLOSE_MENUS = tbCloseAllMenus;
    document.addEventListener('click', function (ev) {
      var t = ev.target;
      if (t && t.closest && (t.closest('.pm6-tb-menu-wrap') || t.closest('.pm6-tb-search-wrap') || t.closest('#pmSoundWrap') || t.closest('#psmMenu') || t.closest('.o55-sound'))) return;
      tbCloseAllMenus(null);
      if (window.PM_TB_SEARCH && window.PM_TB_SEARCH.close) window.PM_TB_SEARCH.close();
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape') {
        tbCloseAllMenus(null);
        if (window.PM_TB_SEARCH && window.PM_TB_SEARCH.close) window.PM_TB_SEARCH.close();
      }
    });
  }

  /* ================= title-bar density: theme → search → notify → project → page ▼ ===== */
  function wireProjectChatSearch(inputs) {
    const P = window.PM_PROJECTS;
    if (!P) return;
    const D = document, { h } = P, w = (key, vars) => P.w(key, vars);
    let pal = null, palSel = 0;
    function palItems(q) {
      q = String(q || '').toLowerCase().trim(); if (q.length < 3 || !/proj|chat|move|convert/.test(q)) return [];
      const chat = P.chat; if (!chat) return [];
      const v = chat.view(), c = (v && !v.draft && chat.chatOf(v.id)) || chat.list()[0];
      const out = [{ label: w('nc.group.new'), sub: w('nc.new.noneMeta', { computer: 'This computer' }), run: chat.newDraft }];
      if (c) out.push({ label: w('nc.makeFrom') + '…', sub: '“' + c.title + '”', run: () => chat.go('new', c.id) }, { label: w('nc.moveInto') + '…', sub: '“' + c.title + '”', run: () => chat.go('move', c.id) });
      return out.filter((x) => (x.label + ' ' + x.sub).toLowerCase().split(/\W+/).some((wd) => wd && q.split(/\s+/).some((t) => wd.indexOf(t) === 0)) || /project|chat/.test(q));
    }
    let anchor = null;
    function palClose() {
      if (pal) { pal.remove(); pal = null; }
      if (anchor) {
        ['aria-expanded', 'aria-controls', 'aria-activedescendant'].forEach((name) => anchor.removeAttribute(name));
        anchor = null;
      }
    }
    function palPaint(inp) {
      const items = palItems(inp.value);
      if (!items.length) { palClose(); return; }
      if (anchor !== inp) { palClose(); anchor = inp; }
      if (!pal) { pal = h('div.pjx-pal.pmw-scope', { role: 'listbox', id: 'pjx-pal', 'aria-label': w('nc.pal') }); D.body.appendChild(pal); }
      palSel = Math.min(palSel, items.length - 1);
      const r = inp.getBoundingClientRect(), limit = D.documentElement.clientWidth, width = Math.min(limit - 16, Math.max(r.width, 300));
      pal.style.left = Math.round(Math.max(8, Math.min(r.left, limit - width - 8))) + 'px';
      pal.style.top = Math.round(r.bottom + 6) + 'px';
      pal.style.width = Math.round(width) + 'px';
      pal.replaceChildren(h('div.pjx-pal-cap', { text: w('nc.pal') }), ...items.map((it, i) => {
        const b = h('div.pjx-pal-item', { role: 'option', id: 'pjx-pal-' + i, 'aria-selected': String(i === palSel) }, h('b', { text: it.label }), h('span', { text: it.sub }));
        b.addEventListener('mousedown', (e) => { e.preventDefault(); palClose(); inp.value = ''; it.run(); });
        return b;
      }));
      inp.setAttribute('aria-expanded', 'true'); inp.setAttribute('aria-controls', 'pjx-pal'); inp.setAttribute('aria-activedescendant', 'pjx-pal-' + palSel);
      pal._items = items;
    }
    function palWire(inp) {
      if (!inp) return;
      inp.addEventListener('input', () => { palSel = 0; palPaint(inp); });
      inp.addEventListener('focus', () => palPaint(inp));
      inp.addEventListener('blur', () => setTimeout(() => { if (anchor === inp && D.activeElement !== inp) palClose(); }, 120));
      inp.addEventListener('keydown', (e) => {
        if (!pal || anchor !== inp) return;
        const n = (pal._items || []).length;
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); palSel = (palSel + (e.key === 'ArrowDown' ? 1 : n - 1)) % n; palPaint(inp); }
        else if (e.key === 'Enter') { e.preventDefault(); e.stopImmediatePropagation(); const it = pal._items[palSel]; palClose(); inp.value = ''; if (it) it.run(); }
        else if (e.key === 'Escape') { e.stopImmediatePropagation(); palClose(); }
      });
    }

    inputs.forEach(palWire);
  }

  function wireTitleBarDensity() {
    var bar = document.querySelector('.title-bar');
    var wrap = byId('tbSearchWrap');
    var inline = byId('tbSearchInput');
    var btn = byId('tbSearchBtn');
    var pop = byId('tbSearchPop');
    var popInput = byId('tbSearchPopInput');
    var notify = byId('notifySlot');
    var themeWrap = byId('themeMenuWrap');
    var projectWrap = byId('projectMenuWrap');
    if (!bar || !wrap || !inline || !btn || !pop || !notify || !themeWrap || !projectWrap) return;
    wireProjectChatSearch([inline, popInput]);

    function searchMaxPx() {
      try {
        if (wrap.style.getPropertyValue('--tb-search-w')) wrap.style.removeProperty('--tb-search-w');
        var raw = getComputedStyle(wrap).getPropertyValue('--tb-search-w').trim();
        var n = parseFloat(raw);
        if (isFinite(n) && n > 0) return n;
      } catch (e) {}
      return 170;
    }
    var SEARCH_MIN = 112;
    var NOTIFY_MAX = 248;
    var NOTIFY_MIN = 120;
    var THEME_ICON = 32;
    var PROJECT_ICON = 32;
    var BRAND_MARK = 24;   /* the brand folded to Pip's mark (W1) */
    var brand = bar.querySelector('.app-name');
    var fullBrandW = 0;
    var popOpen = false;
    var raf = null;
    var fullThemeW = 0;
    var fullProjectW = 0;
    /* T36: set after responsive title-bar geometry changes, or when
       page.changed selects a tab currently in the overflow menu. Normal
       wide-tab page-change spring motion stays intact. */
    var pageInkResyncPending = false;

    function reduced() {
      try {
        return document.documentElement.getAttribute('data-motion') === 'reduced' ||
          (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
      } catch (e) { return false; }
    }

    /* the search pop opens and closes through the menu sprout, PM6_SPROUT (base/script/pm7-sprout.js), from the corner
       nearest its button (style-002.css's corner while the button is folded away); a reopen cancels a close still running */
    function openPop() {
      popOpen = true;
      window.PM6_SPROUT.open(pop, null, btn);
      btn.setAttribute('aria-expanded', 'true');
      if (popInput) {
        popInput.value = inline.value || '';
        try { popInput.focus(); popInput.select(); } catch (e0) {}
      }
    }
    /* Escape and clicks on nonfocusable page areas return to the opener. A click on
       another control keeps its focus; a wider bar returns to the inline field. */
    function closePop() {
      if (!popOpen && !window.PM6_SPROUT.isOpen(pop)) return;
      var active = document.activeElement;
      var had = pop.contains(active) || !active || active === document.body || active === document.documentElement;
      popOpen = false;
      btn.setAttribute('aria-expanded', 'false');
      if (popInput && inline) inline.value = popInput.value || inline.value;
      window.PM6_SPROUT.close(pop);
      if (had) try { (btn.hidden ? inline : btn).focus({ preventScroll: true }); } catch (e0) {}
    }

    window.PM_TB_SEARCH = {
      open: openPop,
      close: closePop,
      isOpen: function () { return popOpen; }
    };

    btn.addEventListener('click', function (ev) {
      ev.preventDefault();
      ev.stopPropagation();
      tbCloseAllMenus(null);
      if (popOpen) closePop();
      else openPop();
    });

    if (popInput) {
      popInput.addEventListener('input', function () {
        inline.value = popInput.value;
      });
      popInput.addEventListener('keydown', function (ev) {
        if (ev.key === 'Escape') { ev.stopPropagation(); closePop(); }
      });
    }

    function setSearchW(px) {
      wrap.style.setProperty('--tb-search-w', px + 'px');
    }
    function setNotifyW(px) {
      notify.style.setProperty('--rs-stack-w', px + 'px');
      notify.style.width = px + 'px';
    }
    function setSearchMode(mode) {
      wrap.setAttribute('data-mode', mode);
      if (mode === 'icon') {
        btn.hidden = false;
        inline.setAttribute('aria-hidden', 'true');
      } else {
        btn.hidden = true;
        inline.removeAttribute('aria-hidden');
        closePop();
      }
    }
    function setThemeMode(mode) {
      themeWrap.setAttribute('data-mode', mode);
      var trig = byId('themeSelect');
      if (trig) {
        if (mode === 'icon') trig.setAttribute('aria-label', 'Theme');
        else trig.removeAttribute('aria-label');
      }
    }
    function setProjectMode(mode) {
      if (projectWrap.getAttribute('data-mode') === mode) return;
      projectWrap.setAttribute('data-mode', mode);
      paintProjectButton();   /* the folded box keeps the project's name for assistive tech */
    }

    var pageStrip = document.querySelector('.title-bar .page-tabs');
    var moreWrap = byId('pageTabsMoreWrap');
    var moreBtn = byId('pageTabsMoreBtn');
    var moreMenu = byId('pageTabsMoreMenu');
    var PAGE_ICONS = {
      dashboard: 'home',
      projects: 'folder',
      wizard: 'wand',
      orchestrator: 'layers',
      usage: 'dial',
      settings: 'gear'
    };

    function pageTabs() {
      if (!pageStrip) return [];
      return Array.prototype.slice.call(pageStrip.querySelectorAll('.page-tab[data-page]'));
    }
    function resetPageTabsOverflow() {
      pageTabs().forEach(function (t) { t.classList.remove('is-overflow'); });
      if (moreWrap) moreWrap.hidden = true;
      if (moreMenu) moreMenu.innerHTML = '';
      if (moreBtn) moreBtn.setAttribute('aria-expanded', 'false');
      if (moreMenu && tbMenuIsOpen(moreMenu)) tbMenuClose(moreMenu);
      bar.removeAttribute('data-tb-tabs');
    }
    function rebuildPageOverflowMenu(hiddenTabs) {
      if (!moreMenu || !moreWrap) return;
      moreMenu.innerHTML = '';
      if (!hiddenTabs.length) {
        moreWrap.hidden = true;
        return;
      }
      moreWrap.hidden = false;
      var icons = window.PM_ICONS || {};
      hiddenTabs.forEach(function (t) {
        var page = t.getAttribute('data-page') || '';
        var label = (t.textContent || page).trim();
        var btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'pm6-tb-menu-item pm6-tb-pages-more-item';
        btn.setAttribute('role', 'menuitem');
        btn.setAttribute('data-page', page);
        if (t.classList.contains('active')) btn.classList.add('is-selected');
        var icoKey = PAGE_ICONS[page];
        var icoHtml = (icoKey && icons[icoKey]) ? icons[icoKey] : '';
        btn.innerHTML = icoHtml + '<span></span>';
        var span = btn.querySelector('span');
        if (span) span.textContent = label;
        moreMenu.appendChild(btn);
      });
    }
    function fitPageTabsOverflow() {
      if (!pageStrip || !moreWrap) return;
      resetPageTabsOverflow();
      void bar.offsetWidth;
      if (naturalOverflow() <= 0) return;

      moreWrap.hidden = false;
      void moreWrap.offsetWidth;
      var guard = 12;
      while (naturalOverflow() > 0 && guard-- > 0) {
        var tabs = pageTabs().filter(function (t) {
          return !t.classList.contains('is-overflow');
        });
        var hide = null;
        for (var i = tabs.length - 1; i >= 0; i--) {
          if (!tabs[i].classList.contains('active')) { hide = tabs[i]; break; }
        }
        if (!hide && tabs.length > 1) hide = tabs[tabs.length - 1];
        if (!hide) break;
        hide.classList.add('is-overflow');
      }
      var hidden = pageTabs().filter(function (t) {
        return t.classList.contains('is-overflow');
      });
      rebuildPageOverflowMenu(hidden);
      if (hidden.length) bar.setAttribute('data-tb-tabs', 'overflow');
    }

    if (moreBtn && moreMenu) {
      moreBtn.addEventListener('click', function (ev) {
        ev.preventDefault();
        ev.stopPropagation();
        if (window.PM_TB_SEARCH && window.PM_TB_SEARCH.close) window.PM_TB_SEARCH.close();
        var open = tbMenuIsOpen(moreMenu);
        tbCloseAllMenus(open ? null : moreMenu);
        if (open) {
          tbMenuClose(moreMenu);
          moreBtn.setAttribute('aria-expanded', 'false');
        } else {
          tbMenuOpen(moreMenu, moreBtn);
          moreBtn.setAttribute('aria-expanded', 'true');
        }
      });
      moreMenu.addEventListener('click', function (ev) {
        var item = ev.target && ev.target.closest ? ev.target.closest('.pm6-tb-menu-item[data-page]') : null;
        if (!item) return;
        ev.preventDefault();
        var page = item.getAttribute('data-page');
        tbMenuClose(moreMenu);
        moreBtn.setAttribute('aria-expanded', 'false');
        try {
          if (window.PM_PAGES && window.PM_PAGES.go) window.PM_PAGES.go(page);
        } catch (e0) {}
        schedule();
      });
    }

    function measureThemeFull() {
      setThemeMode('full');
      void themeWrap.offsetWidth;
      fullThemeW = Math.max(themeWrap.offsetWidth || 0, themeWrap.scrollWidth || 0, THEME_ICON + 40);
      return fullThemeW;
    }
    function measureProjectFull() {
      setProjectMode('full');
      void projectWrap.offsetWidth;
      fullProjectW = Math.max(projectWrap.offsetWidth || 0, projectWrap.scrollWidth || 0, PROJECT_ICON + 40);
      return fullProjectW;
    }

    /* the brand: Pip's mark and the wordmark, or the mark only (W1: "mark only when the bar is squeezed") */
    function setBrandMode(mode) {
      if (!brand || brand.getAttribute('data-mode') === mode) return;
      brand.setAttribute('data-mode', mode);
    }

    function naturalOverflow() {
      var gap = 0;
      var pad = 0;
      try {
        var cs = window.getComputedStyle(bar);
        gap = parseFloat(cs.gap) || 0;
        pad = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0);
      } catch (e1) {}
      function hMargins(el) {
        if (el === notify) return 0;
        try {
          var m = window.getComputedStyle(el);
          var ml = m.marginLeft;
          var mr = m.marginRight;
          var left = (ml === 'auto') ? 0 : (parseFloat(ml) || 0);
          var right = (mr === 'auto') ? 0 : (parseFloat(mr) || 0);
          return left + right;
        } catch (e2) { return 0; }
      }
      var kids = Array.prototype.slice.call(bar.children);
      var sum = 0;
      var visKids = 0;
      kids.forEach(function (el) {
        if (el.hidden) return;
        try {
          var ecs = window.getComputedStyle(el);
          if (ecs.display === 'none' || ecs.position === 'absolute' || ecs.position === 'fixed') return;
        } catch (e0) {}
        if (visKids++) sum += gap;
        var w = 0;
        if (el === wrap) {
          var mode = wrap.getAttribute('data-mode');
          if (mode === 'icon') w = Math.max(32, btn.offsetWidth || 0);
          else w = parseFloat(wrap.style.getPropertyValue('--tb-search-w')) || searchMaxPx();
          try {
            var wcs = window.getComputedStyle(wrap);
            w += (parseFloat(wcs.paddingLeft) || 0) + (parseFloat(wcs.paddingRight) || 0);
          } catch (e3) {}
          w = Math.max(w, el.offsetWidth || 0);
        } else if (el === notify) {
          w = Math.max(parseFloat(notify.style.getPropertyValue('--rs-stack-w')) || NOTIFY_MAX, el.offsetWidth || 0);
        } else if (el === themeWrap) {
          if (themeWrap.getAttribute('data-mode') === 'icon') w = Math.max(THEME_ICON, el.offsetWidth || 0);
          else w = fullThemeW || Math.max(el.offsetWidth || 0, el.scrollWidth || 0);
        } else if (el === brand) {
          w = brand.getAttribute('data-mode') === 'mark' ? Math.max(BRAND_MARK, el.offsetWidth || 0) : (fullBrandW || Math.max(el.offsetWidth || 0, el.scrollWidth || 0));
        } else if (el === projectWrap) {
          if (projectWrap.getAttribute('data-mode') === 'icon') w = Math.max(PROJECT_ICON, el.offsetWidth || 0);
          else w = fullProjectW || Math.max(el.offsetWidth || 0, el.scrollWidth || 0);
        } else if (el === pageStrip) {
          var tw = 0;
          var pgap = 0;
          var ppad = 0;
          try {
            var pcs = window.getComputedStyle(el);
            pgap = parseFloat(pcs.gap) || 0;
            ppad = (parseFloat(pcs.paddingLeft) || 0) + (parseFloat(pcs.paddingRight) || 0);
          } catch (e4) {}
          var visTabs = 0;
          pageTabs().forEach(function (t) {
            if (t.classList.contains('is-overflow')) return;
            if (visTabs++) tw += pgap;
            tw += Math.max(t.offsetWidth || 0, t.scrollWidth || 0);
          });
          if (moreWrap && !moreWrap.hidden) {
            if (visTabs++) tw += pgap;
            tw += (moreWrap.offsetWidth || 0) + hMargins(moreWrap);
          }
          w = Math.max(tw + ppad, el.offsetWidth || 0);
        } else {
          w = el.offsetWidth || 0;
        }
        sum += w;
        sum += hMargins(el);
      });
      return sum - (bar.clientWidth - pad);
    }

    var densityDirty = false;
    function applyDensity() {
      if (document.documentElement.hasAttribute('data-o55-solid')) { densityDirty = true; return; }
      densityDirty = false;
      var prevSearchW = wrap ? wrap.style.getPropertyValue('--tb-search-w') : '';
      var SEARCH_MAX = searchMaxPx();
      var alreadyFull = !bar.hasAttribute('data-tb-compact') &&
        !bar.hasAttribute('data-tb-tabs') &&
        !popOpen &&
        (!wrap || (wrap.getAttribute('data-mode') === 'full' && (!prevSearchW || prevSearchW === SEARCH_MAX + 'px') && btn.hidden)) &&
        (!themeWrap || themeWrap.getAttribute('data-mode') === 'icon') &&
        (!brand || brand.getAttribute('data-mode') === 'full') &&
        (!projectWrap || projectWrap.getAttribute('data-mode') === 'full') &&
        (!notify || (notify.style.getPropertyValue('--rs-stack-w') === NOTIFY_MAX + 'px' && notify.style.width === NOTIFY_MAX + 'px')) &&
        (!moreWrap || moreWrap.hidden) &&
        (!pageStrip || !pageStrip.querySelector('.page-tab.is-overflow'));
      if (alreadyFull) {
        if (projectWrap) fullProjectW = Math.max(projectWrap.offsetWidth || 0, projectWrap.scrollWidth || 0, PROJECT_ICON + 40);
        if (brand) fullBrandW = brand.offsetWidth || fullBrandW;
      } else {
        setSearchMode('full');
        setThemeMode('icon');
        setBrandMode('full');
        setProjectMode('full');
        setNotifyW(NOTIFY_MAX);
        bar.removeAttribute('data-tb-compact');
        resetPageTabsOverflow();
        void bar.offsetWidth;
        measureProjectFull();
        if (brand) fullBrandW = brand.offsetWidth || fullBrandW;
      }

      var need = naturalOverflow();
      if (need <= 0) return;

      var cut = Math.min(need, SEARCH_MAX - SEARCH_MIN);
      setSearchW(SEARCH_MAX - cut);
      void bar.offsetWidth;
      need = naturalOverflow();
      if (need <= 0) return;

      setSearchMode('icon');
      void bar.offsetWidth;
      need = naturalOverflow();
      if (need <= 0) return;

      var ncut = Math.min(need, NOTIFY_MAX - NOTIFY_MIN);
      setNotifyW(NOTIFY_MAX - ncut);
      void bar.offsetWidth;
      need = naturalOverflow();
      if (need <= 0) return;

      if (brand) {
        setBrandMode('mark');
        void bar.offsetWidth;
        if (naturalOverflow() <= 0) return;
      }

      setProjectMode('icon');
      void bar.offsetWidth;
      if (naturalOverflow() <= 0) return;

      bar.setAttribute('data-tb-compact', '1');
      void bar.offsetWidth;
      if (naturalOverflow() <= 0) return;

      bar.setAttribute('data-tb-compact', '2');
      void bar.offsetWidth;
      if (naturalOverflow() <= 0) return;

      fitPageTabsOverflow();
    }

    function schedule() {
      if (raf) cancelAnimationFrame(raf);
      raf = requestAnimationFrame(function () {
        raf = null;
        applyDensity();
        if (pageInkResyncPending) {
          pageInkResyncPending = false;
          if (window.PM7_PAGE_TAB_INK && typeof window.PM7_PAGE_TAB_INK.resync === 'function') {
            window.PM7_PAGE_TAB_INK.resync();
          }
        }
      });
    }

    setSearchW(searchMaxPx());
    setNotifyW(NOTIFY_MAX);
    setSearchMode('full');
    setThemeMode('icon');
    setProjectMode('full');
    resetPageTabsOverflow();
    schedule();

    /* The project box changes width with the project's name and its badge, not only with the bar: the ladder runs
       again at once, in the task that changed it (a label written anywhere: a pick, onboarding, Demo Studio), so the
       frame that draws the new name already draws the fold that fits it, and the tabs and their chip (glass.js) move
       once, together. */
    function applyNow() {
      if (raf) { cancelAnimationFrame(raf); raf = null; }
      applyDensity();
      if (window.PM7_PAGE_TAB_INK && typeof window.PM7_PAGE_TAB_INK.resync === 'function' && bar.getAttribute('data-tb-tabs') === 'overflow') window.PM7_PAGE_TAB_INK.resync();
    }
    var projectLabel = byId('projectMenuLabel');
    if (projectLabel && typeof MutationObserver === 'function') {
      new MutationObserver(applyNow).observe(projectLabel, { childList: true, characterData: true, subtree: true });
    }
    if (typeof MutationObserver === 'function') {
      new MutationObserver(schedule).observe(bar, { childList: true });
    }
    function flushDensity() { if (densityDirty && !document.documentElement.hasAttribute('data-o55-solid')) { densityDirty = false; schedule(); } }
    window.addEventListener('o55:solid-off', flushDensity);
    window.addEventListener('o55:onboarding-gone', flushDensity);
    window.PM_TB_DENSITY = { apply: applyNow, schedule: schedule };

    if (typeof ResizeObserver !== 'undefined') {
      var lastBarWidth = bar.getBoundingClientRect().width;
      var ro = new ResizeObserver(function (entries) {
        var width = entries.length ? entries[entries.length - 1].contentRect.width : lastBarWidth;
        if (Math.abs(width - lastBarWidth) < .5) return;
        lastBarWidth = width;
        /* the fold runs here, after this frame's layout and before its paint, so the frame that draws the new width also
           draws the fold that fits it, and the tabs' chip is placed after it in the same frame (PM_LG.syncScope: the
           brand's fold or a gap step moves the tabs without the box's width changing, which glass.js watches). Deferred
           to the next frame, an iframe resized from 1390 to 860 px painted the chip 10 px off its tab until the fold
           landed (Astra W2 review M2) */
        if (raf) { cancelAnimationFrame(raf); raf = null; }
        applyDensity();
        pageInkResyncPending = false;
        if (!(window.PM_LOOK_COVERED && window.PM_LOOK_COVERED())) {
          coverResyncDirty = false;
          if (window.PM_LG && typeof window.PM_LG.syncScope === 'function' && pageStrip) window.PM_LG.syncScope(pageStrip);
          if (window.PM7_PAGE_TAB_INK && typeof window.PM7_PAGE_TAB_INK.resync === 'function') window.PM7_PAGE_TAB_INK.resync();
        } else {
          coverResyncDirty = true;
        }
      });
      var coverResyncDirty = false;
      window.addEventListener('pm-idle', function () {
        if (!coverResyncDirty || (window.PM_LOOK_COVERED && window.PM_LOOK_COVERED())) return;
        coverResyncDirty = false;
        if (window.PM_LG && typeof window.PM_LG.syncScope === 'function' && pageStrip) window.PM_LG.syncScope(pageStrip);
        if (window.PM7_PAGE_TAB_INK && typeof window.PM7_PAGE_TAB_INK.resync === 'function') window.PM7_PAGE_TAB_INK.resync();
      });
      ro.observe(bar);
    } else {
      window.addEventListener('resize', function () {
        pageInkResyncPending = true;
        schedule();
      });
    }
    try {
      if (window.PM_DEMO && typeof window.PM_DEMO.on === 'function') {
        window.PM_DEMO.on('page.changed', function (payload) {
          var pageId = payload && payload.page;
          var activeTab = pageId && pageStrip
            ? pageStrip.querySelector('.page-tab[data-page="' + pageId + '"]')
            : null;
          if (activeTab && activeTab.classList.contains('is-overflow')) {
            pageInkResyncPending = true;
            schedule();
          } else if (moreMenu) {
            moreMenu.querySelectorAll('.pm6-tb-pages-more-item[data-page]').forEach(function (item) {
              item.classList.toggle('is-selected', item.getAttribute('data-page') === pageId);
            });
          }
        });
      }
    } catch (e3) {}
  }

  /* ================= boot ================= */
  function boot() {
    try { wireActivityBar(); } catch (e) { console.warn('[pm6] wireActivityBar', e); }
    try { initActivityBarCustomization(); } catch (e) { console.warn('[pm6] initActivityBarCustomization', e); }
    try { wireTheme(); } catch (e) {}
    try { wireProjectMenu(); } catch (e) {}
    try { wireTitleBarMenusDismiss(); } catch (e) {}
    try { wireTitleBarDensity(); } catch (e) {}
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
