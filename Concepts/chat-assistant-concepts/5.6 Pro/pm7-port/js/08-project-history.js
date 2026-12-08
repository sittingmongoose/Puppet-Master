(function (W) {
  'use strict';
  const PJX = W.PM_PROJECTS;
  if (!PJX) return;
  const D = W.document, { h, icon, tip } = PJX;
  const w = (key, vars) => PJX.w(key, vars);
  const chat = () => W.PM56_PROJECT_CHAT;

  let FM = null;
  function flyMenuClose(refocus) {
    if (!FM) return;
    const a = FM.anchor; FM.el.remove(); D.removeEventListener('pointerdown', FM.out, true); a.setAttribute('aria-expanded', 'false'); FM = null;
    if (refocus && a.isConnected) a.focus({ preventScroll: true });
  }
  function flyMenu(anchor, items, label) {
    if (FM && FM.anchor === anchor) { flyMenuClose(true); return; }
    flyMenuClose();
    const fl = anchor.closest('.history-flyout, .history-panel') || D.body;
    const el = h('div.pjx-flymenu.pmw-scope', { role: 'menu', 'aria-label': label });
    const btns = items.map((it, i) => {
      const b = h('button.pjx-flymenu-item', { type: 'button', role: 'menuitem', tabindex: '-1', 'data-c-key': 'npg:mi:' + i }, h('span.pjx-flymenu-ico', { html: icon(it.icon || 'chat', 14), 'aria-hidden': 'true' }), h('span.pjx-flymenu-text', null, h('b', { text: it.label }), it.meta ? h('span', { text: it.meta }) : null));
      b.addEventListener('click', (e) => { e.stopPropagation(); flyMenuClose(); it.run(); });
      return b;
    });
    btns.forEach((b) => el.appendChild(b));
    el.addEventListener('keydown', (e) => {
      const i = btns.indexOf(D.activeElement);
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); e.stopPropagation(); btns[(i + (e.key === 'ArrowDown' ? 1 : btns.length - 1)) % btns.length].focus(); }
      else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); flyMenuClose(true); }
      else if (e.key === 'Tab') flyMenuClose();
    });
    fl.appendChild(el);
    const fixed = fl === D.body || getComputedStyle(fl).position === 'static';
    const fr = fixed ? { left: 0, top: 0, bottom: D.documentElement.clientHeight } : fl.getBoundingClientRect(), ar = anchor.getBoundingClientRect(), mw = el.offsetWidth, mh = el.offsetHeight;
    let top = ar.bottom - fr.top + 4;
    if (ar.bottom + 4 + mh > fr.bottom - 6) top = ar.top - fr.top - mh - 4;
    el.style.position = fixed ? 'fixed' : 'absolute';
    el.style.left = Math.max(6, ar.right - fr.left - mw) + 'px';
    el.style.top = Math.max(6, top) + 'px';
    anchor.setAttribute('aria-expanded', 'true');
    const out = (e) => { if (!el.contains(e.target) && e.target !== anchor) flyMenuClose(); };
    D.addEventListener('pointerdown', out, true);
    FM = { el, anchor, out };
    btns[0].focus({ preventScroll: true });
  }

  /* ------------------------------------------------------------------ History: the No project group */
  function groupNode(L) {
    // PMConcept7's own section material (History's section head and label), so the group reads as one of its sections
    const sec = h('section.history-section.pjx-npg', { 'aria-label': w('nc.group') });
    const nb = h('button.icon-button.pjx-npg-new', { type: 'button', 'data-c-key': 'npg:new', html: icon('plus', 14) });
    tip(nb, w('nc.group.new'), w('nc.group.newTip'));
    nb.addEventListener('click', () => chat().newDraft());
    sec.appendChild(h('div.section-head.pjx-npg-head', null, h('span.section-label.pjx-npg-cap', { text: w('nc.group') }), h('span.pjx-npg-count', { text: String(L.length) }), h('span.pjx-grow'), nb));
    if (!L.length) sec.appendChild(h('div.pjx-npg-empty', { text: w('nc.group.empty') }));
    L.forEach((c) => {
      const row = h('button.pjx-npg-row', { type: 'button', 'data-chat': c.id, 'data-c-key': 'npg:row:' + c.id, 'aria-current': chat().view()?.id === c.id ? 'true' : null },
        h('span.pjx-npg-ico', { html: icon(c.talkOnly ? 'chat' : 'folder', 14), 'aria-hidden': 'true' }),
        h('span.pjx-npg-text', null, h('span.pjx-npg-title', null, h('span.pjx-npg-when', { text: c.when + ' ' }), h('b', { text: c.title })), h('span.pjx-npg-sub', { text: c.last })));
      row.addEventListener('click', () => chat().openChat(c.id));
      const more = h('button.icon-button.pjx-npg-more', { type: 'button', 'data-c-key': 'npg:more:' + c.id, 'aria-haspopup': 'menu', html: icon('more', 14) });
      tip(more, w('nc.more.label'), c.title);
      more.addEventListener('click', (e) => { e.stopPropagation(); flyMenu(more, [{ label: w('nc.open'), icon: 'chat', run: () => chat().openChat(c.id) }].concat(chat().named(c.id)), w('nc.more.menu', { chat: c.title })); });
      sec.appendChild(h('div.pjx-npg-item', null, row, more));
    });
    return sec;
  }

  function sync() {
    if (!chat()) return;
    if (FM && !FM.anchor.isConnected) flyMenuClose();
    const hosts = D.querySelectorAll('#pmRoot .pjx-history-slot, #pmOverlayRoot .pjx-history-slot');
    if (!hosts.length) return;
    const chats = chat().list(), active = chat().view()?.id;
    hosts.forEach((host) => {
      const q = host.dataset.query || '';
      const matches = q ? chats.filter(c => [c.title, c.last, ...(c.transcript || []).map(([, text]) => text)].join(' ').toLowerCase().includes(q)) : chats;
      const sig = JSON.stringify([q, matches.map((c) => [c.id, c.when, c.title, c.last]), active]);
      if (host.dataset.sig === sig || (host.firstChild && chat().deferHistory())) return;
      if (FM && host.contains(FM.anchor)) flyMenuClose();
      host.replaceChildren(groupNode(matches));
      host.dataset.sig = sig;
    });
  }

  W.PM56_PROJECT_HISTORY = { sync, closeMenu: flyMenuClose };
})(window);
