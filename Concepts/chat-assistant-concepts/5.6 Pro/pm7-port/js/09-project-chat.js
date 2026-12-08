(function (W) {
  'use strict';
  const PJX = W.PM_PROJECTS;
  if (!PJX || PJX.chat) return;
  const D = W.document, { h, icon, tip, ENV } = PJX;
  const w = (k, v) => PJX.w(k, v);
  const F = () => PJX.S.world.facts;
  const ROOT = () => D.getElementById('pmw-chat56');
  const comp = (id) => ENV.computers.find((c) => c.id === id) || ENV.computers[0];
  const projectName = () => { const l = D.getElementById('projectMenuLabel'); return (l && l.textContent.trim()) || 'this project'; };

  const allChats = () => (ENV.chats || []).concat((F() && F().chats) || []);
  const chatOf = (id) => allChats().find((c) => c.id === id) || null;
  const gone = (c) => !!((F().converted || {})[c.id] || (F().moved || {})[c.id]);
  const list = () => allChats().filter((c) => !gone(c));

  /* ------------------------------------------------------------------ going to a conversion (concept C draws both paths) */
  function go(kind, id) {
    if (!id) return;
    W.PM56_PROJECT_HISTORY?.closeMenu();
    closeFlyout();
    if (W.PM_PAGES?.current !== 'projects') W.PM_PAGES?.go('projects');
    PJX.mount();
    PJX.emit('need-chat', { id, kind });
  }
  const named = (id) => [
    { label: w('nc.makeFrom'), icon: 'folder-plus', meta: w('nc.makeFromMeta'), run: () => go('new', id) },
    { label: w('nc.moveInto'), icon: 'move', meta: w('nc.moveIntoMeta'), run: () => go('move', id) }
  ];

  /* ------------------------------------------------------------------ New: this Project, No project or another Project */
  function newThreadHere() {
    close();
    showChat();
    const b = ROOT() && ROOT().querySelector('#pmRoot .chat-stage > .chat-header [data-action="new-thread"]');
    if (b) b.click();
  }
  function newMenu(anchor) {
    const here = projectName(), id = W.PM_ACTIVE_PROJECT_ID || D.querySelector('#projectMenu .is-selected[data-project]')?.dataset.project;
    const others = PJX.listed().filter((p) => p.id !== id && !PJX.projectOpenBlock(p)).slice(0, 4);
    PJX.menu(anchor, [
      { label: w('nc.new.cap'), items: [
        { label: w('nc.new.here', { project: here }), icon: 'folder', meta: w('nc.new.hereMeta'), run: () => newThreadHere() },
        { label: w('nc.new.none'), icon: 'chat', meta: w('nc.new.noneMeta', { computer: comp('here').name }), run: () => newDraft() }] },
      { label: w('nc.new.other'), items: others.map((p) => ({ label: p.name, icon: p.glyph || 'folder', meta: p.where.label, run: () => openOther(p) })) }
    ], { label: w('nc.new.menu'), align: 'start' });
  }

  /* (ACD-508) another Project: switch to it through PMConcept7's own project switcher, then its own New thread opens an
     empty chat there (the concept has one project tab, the title-bar box, so the switch happens in it) */
  function openOther(p) {
    if (!PJX.setActive(p.id)) return;
    close();
    setTimeout(() => {
      showChat();
      const b = ROOT() && ROOT().querySelector('#pmRoot .chat-stage > .chat-header [data-action="new-thread"]');
      if (b) b.click();
      PJX.toast(w('nc.new.otherDone', { project: p.name }), w('nc.new.otherDoneText', { project: p.name }), 'success');
    }, 250);
  }

  const ZONE = '.pjx-npc, .pjx-npg, .pjx-flymenu, .pjx-home-new, .pjx-tb-noproj, .pjx-newsplit';
  const P = { on: false, id: 0, held: false, heldGroup: false, cap: 0 };
  function pressStart(e) {
    const t = e.target && e.target.closest ? e.target.closest(ZONE) : null;
    if (!t) return;
    P.on = true; P.id++;
    clearTimeout(P.cap); P.cap = setTimeout(pressEnd, 2000);
  }
  function pressEnd() {
    if (!P.on) return;
    const id = P.id;
    setTimeout(() => {
      if (P.id !== id || !P.on) return;   // a new press started meanwhile: it holds the redraw on
      P.on = false; clearTimeout(P.cap);
      const draw = P.held, group = P.heldGroup; P.held = false; P.heldGroup = false;
      if (draw) paint();
      if (group) W.PM56_PROJECT_HISTORY?.sync();
    }, 0);
  }
  W.addEventListener('pointerdown', pressStart, true);
  W.addEventListener('pointerup', pressEnd, true);
  W.addEventListener('pointercancel', pressEnd, true);
  W.addEventListener('keydown', (e) => { if (e.key === ' ' && !e.repeat && e.target && e.target.closest && e.target.closest('button, [role="button"], [role="menuitem"]')) pressStart(e); }, true);
  W.addEventListener('keyup', (e) => { if (e.key === ' ') pressEnd(); }, true);
  W.addEventListener('blur', pressEnd);

  let V = null;   // { id, draft, comp, notice, text }
  function openChat(id) { if (!chatOf(id)) return; V = { id, draft: false, notice: null, text: '' }; showChat(); closeFlyout(); paint(); later(() => focusIn('.pjx-npc-title')); }
  /* (ACD-511) a chat that was made a project or moved into one opens in its new place: a message or an edited message
     there ends Undo, as the report says */
  function openMoved(id) { if (!chatOf(id)) return; V = { id, draft: false, moved: true, notice: null, text: '' }; showChat(); closeFlyout(); paint(); later(() => focusIn('.pjx-npc-input')); }
  const movedRec = (id) => { const m = (F().moved || {})[id]; if (m) return { rec: m, project: PJX.get(m.into) }; const pid = (F().converted || {})[id], p = pid && PJX.get(pid); return p && p.fromChatRec ? { rec: p.fromChatRec, project: p } : null; };
  function newDraft() { V = { id: null, draft: true, comp: 'here', notice: null, text: '' }; showChat(); closeFlyout(); paint(); later(() => focusIn('.pjx-npc-input')); }
  /* History is a flyout in the chat's overlay layer: it closes when a chat is chosen from it, unless it is pinned */
  const flyout = () => D.querySelector('#pmOverlayRoot .history-flyout');
  function closeFlyout() {
    const fl = flyout(); if (!fl || fl.getBoundingClientRect().width < 10) return;
    const grid = ROOT() && ROOT().querySelector('.assistant-grid');
    if (grid && /history-pinned/.test(grid.className)) return;
    const x = Array.from(fl.querySelectorAll('button')).find((b) => /close/i.test((b.getAttribute('aria-label') || '') + (b.getAttribute('data-pm-hover-label') || '') + (b.title || '')));
    if (x) x.click(); else { const t = ROOT() && ROOT().querySelector('#pmRoot .chat-stage > .chat-header [data-action="toggle-history"]'); if (t) t.click(); }
  }
  function close() { if (!V) return; V = null; paint(); W.PM56_PROJECT_HISTORY?.sync(); }
  const later = (fn) => setTimeout(fn, 40);
  function focusIn(sel) { const r = ROOT(), el = r && r.querySelector('.pjx-npc ' + sel); if (el) { try { el.focus({ preventScroll: true }); } catch (e) { /* gone */ } } }
  /* the chat panel shows (it can be closed or popped out): PMConcept7's own toggle, when it is hidden */
  function showChat() {
    const r = ROOT(); if (r && r.getBoundingClientRect().width > 40) return;
    // PMConcept7's own chat column owner shows it (a narrow window or a look may have folded it away)
    try { if (W.PMW && W.PMW.chatCol && W.PMW.chatCol.show) W.PMW.chatCol.show(); } catch (e) { /* not there */ }
    setTimeout(() => paint(), 120);
  }
  function placeWord(c) { return w('nc.place', { computer: comp(c ? c.runsOn : V.comp).name }); }
  function placeMenu(anchor) {
    const c = V.draft ? null : chatOf(V.id);
    if (V.draft) {
      PJX.menu(anchor, [
        { label: w('nc.where.goes'), items: [
          { label: w('nc.new.here', { project: projectName() }), icon: 'folder', meta: w('nc.new.hereMeta'), run: () => newThreadHere() },
          { label: w('nc.new.none'), icon: 'chat', meta: w('nc.where.chosen'), run: () => {} }] },
        { label: w('nc.where.computer'), items: ENV.computers.map((x) => ({ label: x.name, icon: x.glyph, meta: (x.id === V.comp ? w('nc.where.chosen') + ' · ' : '') + x.detail, run: () => { V.comp = x.id; paint(); } })) }
      ], { label: w('nc.where.menu'), align: 'start' });
      return;
    }
    PJX.menu(anchor, [
      { label: w('nc.where.cap', { computer: comp(c.runsOn).name }), items: named(c.id) },
      { items: [{ label: w('nc.where.continue'), icon: 'swap', meta: w('nc.where.continueMeta'), disabled: true, run: () => {} }] }
    ], { label: w('nc.where.menu'), align: 'start' });
  }
  function moreMenu(anchor, c) {
    PJX.menu(anchor, [
      { items: named(c.id) },
      { items: [{ label: w('nc.chooser'), icon: 'help', meta: w('nc.chooserMeta'), run: () => go('chooser', c.id) }] },
      { items: [{ label: w('nc.more.rename'), icon: 'edit', disabled: true, meta: w('nc.more.demo'), run: () => {} }, { label: w('nc.more.archive'), icon: 'archive', disabled: true, meta: w('nc.more.demo'), run: () => {} }] }
    ], { label: w('nc.more.menu', { chat: c.title }) });
  }
  function msg(role, text) {
    if (role === 'system') return h('div.pjx-npc-divider', { role: 'note' }, h('span', { text }));
    return h('article', { class: ['message', role === 'user' ? 'message-user' : 'message-assistant', 'pjx-npc-msg'], 'data-role': role },
      h('div.message-surface', null, role === 'assistant' ? h('div.message-role', { text: 'Assistant' }) : null, h('div.message-body', null, h('p', { text }))));
  }
  /* a waiting approval in the chat: it must settle before a conversion can run (ACD-510 "Existing approvals settle first") */
  function approvalCard(c, a) {
    const st = (F().approvals || {})[a.id] || a.state;
    if (st !== 'waiting') return h('div.pjx-npc-divider', { role: 'note' }, h('span', { text: st === 'allowed' ? w('nc.ap.allowed', { what: a.what }) : w('nc.ap.denied', { what: a.what }) }));
    const set = (v) => { F().approvals[a.id] = v; PJX.emit('change', { why: 'approval' }); paint(); };
    const b1 = h('button.pjx-btn.is-primary', { type: 'button', 'data-c-key': 'npc:ap:once', text: w('nc.ap.once') }), b2 = h('button.pjx-btn', { type: 'button', 'data-c-key': 'npc:ap:no', text: w('nc.ap.no') });
    b1.addEventListener('click', () => set('allowed')); b2.addEventListener('click', () => set('denied'));
    return h('div.pjx-npc-approval', { role: 'group', 'aria-label': w('nc.ap.title') }, h('span.pjx-st-mark', { html: PJX.calm('waiting', 14), 'aria-hidden': 'true' }),
      h('div.pjx-npc-aptext', null, h('b', { text: w('nc.ap.title') }), h('span', { text: a.what })), h('div.pjx-npc-apacts', null, b1, b2));
  }
  /* Needs a project: the three workflows that keep it (Planning Wizard, PRD Builder, Orchestrator), each with both choices */
  const NEEDS = [['plan', 'plan', 'nc.need.plan'], ['prd', 'notebook', 'nc.need.prd'], ['orch', 'workflow', 'nc.need.orch']];
  function needsRow(c) {
    const row = h('div.pjx-npc-needs', { role: 'group', 'aria-label': w('nc.need.cap') }, h('span.pjx-npc-needcap', { text: w('nc.need.cap') }));
    NEEDS.forEach(([id, glyph, key]) => {
      const b = h('button.pjx-npc-chip', { type: 'button', 'data-c-key': 'npc:need:' + id, 'aria-pressed': String(V.notice === id) }, h('span', { html: icon(glyph, 13), 'aria-hidden': 'true' }), h('span', { text: w(key) }), h('span.pjx-npc-needtag', { text: w('nc.need.tag') }));
      b.addEventListener('click', () => { V.notice = V.notice === id ? null : id; paint(); later(() => focusIn('.pjx-npc-notice .pjx-btn')); });
      row.appendChild(b);
    });
    if (!V.notice || !c) return row;
    const which = w(NEEDS.find((x) => x[0] === V.notice)[2]);
    const acts = named(c.id).map((it, i) => { const b = h('button', { type: 'button', class: ['pjx-btn'], 'data-c-key': 'npc:need:go:' + i }, h('span.pjx-np-bico', { html: icon(it.icon, 15), 'aria-hidden': 'true' }), h('span', { text: it.label })); b.addEventListener('click', it.run); return b; });
    const not = h('button.pjx-btn.is-quiet', { type: 'button', 'data-c-key': 'npc:need:not', text: w('nc.need.not') }); not.addEventListener('click', () => { V.notice = null; paint(); });
    return h('div', null, row, h('div.pjx-notice.pjx-npc-notice', { 'data-tone': 'attention', role: 'status' },
      h('span.pjx-notice-mark', { html: PJX.calm('waiting', 16), 'aria-hidden': 'true' }),
      h('div.pjx-notice-title', { text: w('nc.need.title', { what: which }) }),
      h('div.pjx-notice-text', { text: w('nc.need.text', { chat: c.title, what: which.charAt(0).toLowerCase() + which.slice(1) }) }),
      h('div.pjx-notice-acts', null, ...acts, not)));
  }
  function send() {
    if (!V || V.sending) return;
    const inp = D.querySelector('.pjx-npc .pjx-npc-input');
    const t = String(V.text != null && V.text !== '' ? V.text : (inp && inp.value) || '').trim(); if (!t) return;
    // cleared before anything redraws, so the words can't come back and can't be sent twice
    V.sending = true; V.text = ''; if (inp) inp.value = '';
    if (V.draft) {
      // the first message mints the chat and fixes its Computer (ACD-508); talk-only, so no folder yet
      const n = (F().chats || []).length + 1, title = t.split(/\s+/).slice(0, 5).join(' ').replace(/[.?!,]+$/, '');
      const c = { id: 'chat-new-' + n, title, slug: title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''), folder: null, files: 0, sample: '', runsOn: V.comp, when: 'just now', talkOnly: true, mine: true,
        messages: 2, attachments: 0, first: t, last: w('nc.reply', { computer: comp(V.comp).name }), fileList: [], workedIn: null, outside: [], folders: [], prefs: { mode: 'Agent', persona: 'Product Manager', model: 'Claude Sonnet 4.6' }, accounts: ['claude'], grants: [], goals: [], schedules: [], approvals: [],
        transcript: [['user', t], ['assistant', w('nc.reply', { computer: comp(V.comp).name })]] };
      F().chats = (F().chats || []).concat([c]);
      V = { id: c.id, draft: false, notice: null, text: '', focusInput: true };
      PJX.emit('change', { why: 'chat-new' });
    } else {
      const c = chatOf(V.id), editing = V.editIdx != null;
      if (editing) { c.transcript = c.transcript.slice(0, V.editIdx).concat([['user', t], ['assistant', w('nc.replyMore')]]); V.editIdx = null; }
      else { c.transcript = (c.transcript || []).concat([['user', t], ['assistant', w('nc.replyMore')]]); c.messages = (c.messages || 0) + 2; }
      c.last = t; c.when = 'just now';
      // in its project, the first new message (or an edited one) ends Undo, enforced here and shown on the report (ACD-511)
      const mr = V.moved && movedRec(c.id);
      if (mr && !mr.rec.ended) { mr.rec.ended = editing ? w('cv.undo.editMsg', { chat: c.title }) : w('cv.undo.newMsg', { chat: c.title }); PJX.emit('change', { why: 'undo-ended' }); }
      V.sending = false; V.focusInput = true;
    }
    paint(); later(() => focusIn('.pjx-npc-input'));
  }
  function paint() {
    if (P.on) { P.held = true; return; }   // (B-press) the press under way gets its click first
    const r = ROOT(), stage = r?.querySelector('#pmRoot .chat-stage');
    const dock = stage?.querySelector(':scope > .pjx-npc-dock');
    if (!dock) return;
    let el = D.querySelector('.pjx-npc');
    const c = V && !V.draft ? chatOf(V.id) : null;
    if (!V || (!V.draft && !c) || (c && gone(c) && !V.moved)) {
      if (el) el.remove();
      r.removeAttribute('data-pjx-npc');
      stage.removeAttribute('data-project-chat-open');
      V = null;
      W.PM56_PROJECT_HISTORY?.sync();
      return;
    }
    if (c && V.moved && !gone(c)) V.moved = false;
    const mr = c && V.moved ? movedRec(c.id) : null;
    const floating = r.getBoundingClientRect().width < 300, host = floating ? D.body : dock;
    narrow = floating;
    stage.toggleAttribute('data-project-chat-open', !floating);
    if (el && el.parentElement !== host) { host.appendChild(el); }
    if (el) { el.classList.toggle('is-floating', floating); el.classList.toggle('pm56-host', floating); }
    if (!el) {
      // the Projects layer's tokens (Usage's and Home's) reach its buttons and notices here too, as in its dialogs
      el = h('div.pjx-npc.pmw-scope', { role: 'region', 'data-pmu-host': 'no-project-chat' });
      // typing in this chat never reaches PMConcept7's own shortcuts
      el.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !/textarea|input/i.test(e.target.tagName)) { e.stopPropagation(); close(); later(() => { const b = ROOT() && ROOT().querySelector('#pmRoot .chat-stage > .chat-header [data-action="toggle-history"]'); if (b) b.focus(); }); return; } e.stopPropagation(); });
      el.classList.toggle('is-floating', floating);
      el.classList.toggle('pm56-host', floating);
      host.appendChild(el);
    }
    const scope = V.draft ? 'draft' : 'chat';
    if (r.getAttribute('data-pjx-npc') !== scope) r.setAttribute('data-pjx-npc', scope);
    if (floating) {
      const theme = D.getElementById('pmRoot')?.getAttribute('data-theme');
      if (theme && el.getAttribute('data-theme') !== theme) el.setAttribute('data-theme', theme);
    }
    el.setAttribute('aria-label', c ? w('nc.region', { chat: c.title }) : w('nc.draftTitle'));
    const back = h('button.icon-button.pjx-npc-back', { type: 'button', 'data-c-key': 'npc:back', html: icon('chevron-left', 16) });
    tip(back, w('nc.back', { project: projectName() }), 'Esc');
    back.addEventListener('click', () => close());
    const place = h('button.pjx-npc-place', { type: 'button', 'data-c-key': 'npc:place', 'aria-haspopup': mr ? null : 'menu', 'data-cmd': V.draft ? 'cmd.chat.place.select (ACD-508)' : 'Where: the two conversions (ACD-510)' },
      h('span', { html: icon(mr ? 'folder' : 'chat', 13), 'aria-hidden': 'true' }), h('span', { text: mr && mr.project ? w('nc.placeIn', { project: mr.project.name, computer: comp(mr.project.home || 'here').name }) : placeWord(c) }), mr ? null : h('span', { html: icon('chevron-down', 12), 'aria-hidden': 'true' }));
    tip(place, w('nc.whereTip'), mr ? w('nc.whereMoved') : V.draft ? w('nc.whereDraft') : w('nc.whereFixed', { computer: comp(c.runsOn).name }));
    place.addEventListener('click', () => { if (mr && mr.project) { if (W.PM_PAGES) W.PM_PAGES.go('projects'); setTimeout(() => PJX.emit('need-chat', { id: c.id, kind: 'project', project: mr.project.id }), 60); } else placeMenu(place); });
    // History stays one press away while a no-project chat is open (its flyout opens over this view)
    const hist = h('button.icon-button.pjx-npc-history', { type: 'button', 'data-c-key': 'npc:history', html: icon('history', 16) });
    tip(hist, w('nc.history'), w('nc.historyTip'));
    hist.addEventListener('click', () => { const t = ROOT() && ROOT().querySelector('#pmRoot .chat-stage > .chat-header [data-action="toggle-history"]'); if (t) t.click(); });
    const split = h('button.icon-button.pjx-newsplit', { type: 'button', 'data-c-key': 'npc:newsplit', 'aria-haspopup': 'menu', html: icon('chevron-down', 12) });
    tip(split, w('nc.new.menu'), w('nc.new.menuTip'));
    split.addEventListener('click', () => newMenu(split));
    const kids = [back, hist, split, h('div.chat-title.pjx-npc-titles', null, h('span.pmx-chat-title.pjx-npc-title', { tabindex: '-1', text: c ? c.title : w('nc.draftTitle') }), place), h('span.chat-head-spacer')];
    if (c && !mr) {
      const make = h('button.pjx-btn.pjx-npc-make', { type: 'button', 'data-c-key': 'npc:make', 'aria-label': w('nc.chooser'), 'data-cmd': 'ACD-510 chooser (neither preselected)' }, h('span.pjx-np-bico', { html: icon('folder-plus', 14), 'aria-hidden': 'true' }), h('span', { text: w('nc.chooser') }));
      tip(make, w('nc.chooser'), w('nc.chooserTip'));
      make.addEventListener('click', () => go('chooser', c.id));
      const more = h('button.icon-button.pjx-npc-more', { type: 'button', 'data-c-key': 'npc:more', 'aria-haspopup': 'menu', html: icon('more', 16) });
      tip(more, w('nc.more.label'), w('nc.more.tip'));
      more.addEventListener('click', () => moreMenu(more, c));
      kids.push(make, more);
    }
    const head = h('div.chat-header.pjx-npc-head', null, ...kids);
    const folder = mr ? h('div.pjx-npc-folder', { 'data-undo': mr.rec.ended ? 'ended' : 'open' }, h('span', { html: icon('history', 13), 'aria-hidden': 'true' }), h('span', { text: mr.rec.ended ? w('cv.undo.ended', { reason: mr.rec.ended }) : w('nc.movedLine', { until: mr.rec.until }) }))
      : c ? (c.folder ? h('div.pjx-npc-folder', null, h('span', { html: icon('folder', 13), 'aria-hidden': 'true' }), h('span.pjx-np-code', { text: c.folder, 'data-pmh-tag': 'literal' }), h('span', { text: ' · ' + w('nc.files', { n: c.files, computer: comp(c.runsOn).name }) }))
      : h('div.pjx-npc-folder', null, h('span', { html: icon('chat', 13), 'aria-hidden': 'true' }), h('span', { text: w('nc.talkOnly', { slug: c.slug, computer: comp(c.runsOn).name }) })))
      : h('div.pjx-npc-folder', null, h('span', { html: icon('info', 13), 'aria-hidden': 'true' }), h('span', { text: w('nc.draftLine', { computer: comp(V.comp).name }) }));
    const inner = h('div.transcript-inner.pjx-npc-inner');
    if (c) {
      const lastUser = (c.transcript || []).map((x) => x[0]).lastIndexOf('user');
      (c.transcript || []).forEach(([role, text], i) => {
        const m = msg(role, text);
        // an edit of your last message, in the moved chat: it ends Undo too
        if (mr && i === lastUser) { const eb = h('button.pjx-link.pjx-npc-edit', { type: 'button', 'data-c-key': 'npc:edit', text: w('nc.edit') }); eb.addEventListener('click', () => { V.editIdx = i; V.text = text; V.focusInput = true; paint(); }); m.appendChild(eb); }
        inner.appendChild(m);
      });
      (c.approvals || []).forEach((a) => inner.appendChild(approvalCard(c, a)));
      (c.goals || []).forEach((g) => inner.appendChild(h('div.pjx-npc-divider', { role: 'note' }, h('span', { text: w('nc.goal', { goal: g.title }) }))));
      (c.schedules || []).forEach((s) => inner.appendChild(h('div.pjx-npc-divider', { role: 'note' }, h('span', { text: w('nc.schedule', { what: s.title, when: s.when }) }))));
      if (mr) inner.appendChild(msg('system', w('cv.rep.divider', { project: mr.project ? mr.project.name : '', when: mr.rec.at || '' }).replace(/^In the chat: |[“”]/g, '')));
      if (c.back) inner.appendChild(msg('system', c.back));
    } else inner.appendChild(h('div.pjx-npc-empty', null, h('b', { text: w('nc.draftEmpty') }), h('span', { text: w('nc.draftEmptySub', { computer: comp(V.comp).name }) })));
    const tx = h('div.transcript.pjx-npc-tx', null, inner);
    // (its own classes: PMConcept7's chat claims its composer classes for its own state)
    const ta = h('textarea.pjx-npc-input', { 'data-c-key': 'npc:input', rows: '2', 'aria-label': w('nc.composer'), placeholder: c ? w('nc.composerPh', { chat: c.title }) : w('nc.composerDraft') });
    ta.value = V.text || '';
    // (B-press) a field that is swapped out or closed reports blur on its way out: by then the chat may be closed (V null)
    ta.addEventListener('input', () => { if (V) V.text = ta.value; });
    ta.addEventListener('focus', () => { if (V) V.focusInput = true; });
    ta.addEventListener('blur', () => { if (V && ta.isConnected) V.focusInput = false; });
    ta.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); } });
    const sendB = h('button.pjx-btn.is-primary.pjx-npc-send', { type: 'button', 'data-c-key': 'npc:send' }, h('span.pjx-np-bico', { html: icon('send', 14), 'aria-hidden': 'true' }), h('span', { text: w('nc.send') }));
    sendB.addEventListener('click', () => send());
    const composer = h('div.pjx-npc-comp', null, c && !mr ? needsRow(c) : null, h('div.pjx-npc-box', null, h('div.pjx-npc-field', null, ta), h('div.pjx-npc-tools', null, h('span.pjx-npc-hint', { text: c ? w('nc.composerHint', { computer: comp(c.runsOn).name }) : w('nc.composerHintDraft') }), sendB)));
    // (B-press) what has the focus, and the field's caret, are read before the swap: a focused field that is swapped out
    // may report blur on its way out, which would otherwise leave the focus nowhere and lose the next keys and Enter
    const act = D.activeElement, hadFocus = el.contains(act) && act.getAttribute && act.getAttribute('data-c-key');
    const caret = hadFocus === 'npc:input' && act.value === ta.value ? [act.selectionStart, act.selectionEnd] : null;
    el.replaceChildren(h('div.pmu-shell.pjx-npc-shell', null, head, folder, tx, composer));
    // the words and the caret survive a redraw (and a re-mount, when PMConcept7 redraws its chat stage)
    W.PM56_PROJECT_HISTORY?.sync();
    if (V.focusInput || hadFocus === 'npc:input') { try { ta.focus({ preventScroll: true }); const c0 = caret || [ta.value.length, ta.value.length]; ta.setSelectionRange(c0[0], c0[1]); } catch (e) { /* not focusable yet */ } }
    else if (hadFocus) { const f = el.querySelector('[data-c-key="' + hadFocus + '"]'); if (f) f.focus({ preventScroll: true }); }
    tx.scrollTop = tx.scrollHeight;
  }

  let narrow = null;
  function sync() {
    const r = ROOT();
    const dock = r?.querySelector('#pmRoot .chat-stage > .pjx-npc-dock');
    if (!dock || !V) return;
    const floating = narrow ?? r.getBoundingClientRect().width < 300;
    const el = D.querySelector('.pjx-npc');
    if (!el || floating !== el.classList.contains('is-floating') || (!floating && el.parentElement !== dock)) paint();
    else if (floating) {
      const theme = D.getElementById('pmRoot')?.getAttribute('data-theme');
      if (theme && el.getAttribute('data-theme') !== theme) el.setAttribute('data-theme', theme);
    }
  }

  function openCurrent() {
    const c = list()[0];
    if (c) openChat(c.id);
    else newDraft();
  }

  function blockWorkflow(page, subtab, context) {
    if (!V || V.moved || D.documentElement.matches('[data-o55-open], [data-o55-tour]')) return false;
    const kind = page === 'wizard' && subtab === 'prd_builder' ? 'prd' : { wizard: 'plan', prd: 'prd', orchestrator: 'orch' }[page];
    if (!kind) return false;
    if (context?.projectId && PJX.get(context.projectId)?.active) {
      if (V.notice) { V.notice = null; paint(); }
      return false;
    }
    showChat();
    if (V.draft) {
      PJX.toast(w('nc.need.tag'), 'Send a first message before making this draft a project.', 'info');
      return true;
    }
    V.notice = kind;
    paint();
    later(() => focusIn('.pjx-npc-notice .pjx-btn'));
    return true;
  }

  PJX.on('change', (e) => {
    if (V && ['active', 'approval', 'send', 'convert', 'move', 'undo', 'undo-move', 'undo-chat'].some((k) => String(e?.why).includes(k))) paint();
    W.PM56_PROJECT_HISTORY?.sync();
  });

  const controller = {
    list, chatOf, named, openChat, openMoved, openCurrent, newDraft, close, go, newMenu, sync, blockWorkflow,
    view: () => V,
    docked: () => !!V && narrow === false,
    deferHistory() {
      if (!P.on) return false;
      P.heldGroup = true;
      return true;
    },
    attach() {
      const r = ROOT();
      if (r && W.ResizeObserver) {
        const ro = new W.ResizeObserver(([entry]) => {
          const next = entry.contentRect.width < 300;
          if (narrow !== next) { narrow = next; sync(); }
        });
        ro.observe(r);
      }
    }
  };
  W.PM56_PROJECT_CHAT = PJX.chat = controller;
})(window);
