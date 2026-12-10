/* O55 · the page index (the "On this page" column between the chapter rail and the page).
   It was one long list of every placed group of every page in the chapter, with a manager's tabs as captions: on a
   page with tabs most entries pointed at groups that are not on screen (they live on another tab, so you could not
   scroll to them), groups a manager draws itself had nothing to land on, and in a long chapter (Memory & Automation)
   the highlighted entry scrolled out of the index as you read down the page. Now:
   - a page with tabs lists its tabs; each tab is an entry that opens that tab, and only the tab on show unfolds to list
     its groups. A page without tabs lists its groups as before;
   - a page that is on screen lists what is really drawn on it, in the order it is drawn (a group a manager draws
     itself is found by its first row and lands on the card it sits in; groups under a closed "More options" of a
     manager are left out). Pages further down, not drawn yet, list their groups from placement until they are;
   - the entry for what you are reading is highlighted (the open tab when you are above its first group) and the
     index scrolls itself to keep that entry in view;
   - the scroll spy decides "what you are reading" with the same offset a jump lands at (below a manager's sticky tab
     strip), skips groups hidden in a closed disclosure or switched off, and after a jump keeps the target lit until
     you scroll yourself, so a click lands and lights exactly the entry clicked. */

const pm51IndexStill = () => (typeof o55Still === 'function' ? o55Still() : motionReduced());
const pm51IsMain = (ws, id) => id === `${ws}:main`;
const pm51IndexCurTab = ws => PM51.tab(ws, PM51.placement.defaultTab(ws) || (pm51TabOrder[ws] || [])[0]);
const pm51HasTabs = w => w && w.type !== 'settings' && (pm51TabOrder[w.id] || []).length > 1;
const pm51TabLabel = (ws, t) => (((PLACEMENT && PLACEMENT.managers[ws]) || {}).tabs || {})[t] || humanize(t);

/* A group the manager draws itself (a composed placement section) has no anchor of its own. Its first drawn row
   names the card it sits in; that card becomes the group's anchor, so the index, a jump and the scroll spy all see it.
   A group the manager draws one item at a time (PM51.page's `owns`: Media abilities, Web abilities) is its list and
   the shown item's details, so its anchor is that list/detail block: its first row sits in the details' Defaults card,
   far below the list's top, and "For the whole project" stayed lit while the list filled the screen (Jared,
   2026-11-21: "the highlight on the submenu doesnt work properly ... still not fixed"). The copy a tab switch is
   morphing out (.o55-leaving) is not the page: an anchor left on it no longer counts, and none is adopted into it, or
   the arriving copy got no anchors and the open tab listed no groups once the leaving copy was gone.
   Only the open tab's groups are adopted, as pm51PlaceInline places only its groups and the index lists only its
   entries: a row of another tab's group can be drawn on this one (Image Generation's Defaults card shows "Saves to",
   media.io.artifacts-location, of Pictures & files' "Where results go"), and adopting it there lit "Where results go"
   over the last third of the abilities list and listed it under Abilities, where a click set the tab without redrawing
   the page (neon-max-16, 2026-11-22; Services listed Limits & switching's "Moving between accounts" the same way).
   An adopted anchor counts only while it still holds its group. A redraw in place (28-in-place.js, which keeps
   data-o55-adopted on the nodes it reuses) after Settings Search or Delivery history changed the tab left the old tab's
   anchors on the new tab's cards: Commands listed Shortcuts' "Keyboard shortcuts" and "Hints and clashes", Events
   listed Destinations' "Notifications", and a click on one sent the page back (neon-p-recheck-r2 F1). So an anchor of
   another tab, or one whose card no longer holds a row of its group (nor is its owner's list/detail block), is
   dropped before the open tab's groups are adopted. */
const pm51Live = (scope, sel) => [...scope.querySelectorAll(sel)].find(el => !el.closest('.o55-leaving'));
const pm51RowSel = s => (s.settings || []).map(st => `#setting-${cssEscape(st.id)}, [data-setting-id="${cssEscape(st.id)}"]`).join(', ');
const pm51OwnerOf = (scope, id) => [...scope.querySelectorAll('[data-pm51-owns]')].find(p => (p.dataset.pm51Owns || '').split(' ').includes(id));
function pm51DropStaleAnchors(w, body, cur) {
  const byId = new Map(w.sections.map(s => [s.id, s]));
  body.querySelectorAll('[data-o55-adopted]').forEach(el => {
    if (el.closest('.o55-leaving')) return;
    const id = el.dataset.sectionId, s = byId.get(id);
    if (s && !(cur && s.tab && s.tab !== cur)) {
      const owner = el.matches('.pm51-split') && pm51OwnerOf(body, id);
      const sel = pm51RowSel(s);
      if ((owner && owner.contains(el)) || (sel && (el.matches(sel) || el.querySelector(sel)))) return;
    }
    if (el.id === `section-${id}`) el.removeAttribute('id');
    el.removeAttribute('data-section-id'); el.removeAttribute('data-o55-adopted');
  });
}
function pm51AdoptAnchors(ws, body) {
  const w = getDomain().workspaces.find(x => x.id === ws);
  if (!w || !body || !Array.isArray(w.sections)) return;
  const cur = pm51HasTabs(w) ? pm51IndexCurTab(ws) : null;
  pm51DropStaleAnchors(w, body, cur);
  for (const s of w.sections) {
    if (!s.inline || s.advanced || (cur && s.tab && s.tab !== cur) || pm51Live(body, `[data-section-id="${cssEscape(s.id)}"]`)) continue;
    const owner = pm51OwnerOf(body, s.id);
    const split = owner && pm51Live(owner, '.pm51-split:not([data-section-id])');
    /* the group's first row as drawn, not as listed: Search services lists web.providers.provider-order first, drawn in
       its second card ("When an ability has no order of its own", ~580 px down), while provider-status heads the
       services accordion it is named after (neon-max-16, low) */
    const row = split ? null : (s.settings || []).map(st => pm51Live(body, `#setting-${cssEscape(st.id)}, [data-setting-id="${cssEscape(st.id)}"]`))
      .reduce((a, b) => (b && (!a || (b.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING)) ? b : a), null);
    if (!split && !row) continue;
    const card = split || row.closest('.pm51-section, .settings-section');
    const host = card && !card.hasAttribute('data-section-id') ? card : (row.hasAttribute('data-section-id') ? null : row);
    if (!host) continue;
    host.setAttribute('data-section-id', s.id); host.setAttribute('data-o55-adopted', '');
    if (!host.id) host.id = `section-${s.id}`;
  }
}
/* What the index can honestly list for a drawn page: anchors in drawing order, not hidden, not switched off, not in a
   manager's closed More options (a plain page's More options is listed: its groups open on the way there).
   FO-185: a manager's More options that is open is listed too (it was left out open or closed, so the index lit
   nothing while you read How models answer, Models' last group); opening or closing it redraws the page's entries. */
const pm51AnchorShown = el => !el.closest('[hidden], .o55-sec-off, .o55-leaving') && !(el.closest('details.pm51-advanced:not([open])') && !el.closest('.o55-page-more'));
root.addEventListener('toggle', e => {
  const d = e.target; if (!d || !d.matches || !d.matches('details.pm51-advanced')) return;
  const body = d.closest('[data-continuous-workspace-body]'); if (body && PM51.syncIndex) PM51.syncIndex(body.dataset.continuousWorkspaceBody);
}, true);
function pm51IndexEntries(w) {
  const statics = (domainSectionMap[w.id] || []).filter(s => !pm51IsMain(w.id, s.id));
  const body = root.querySelector(`[data-continuous-workspace-body="${cssEscape(w.id)}"][data-workspace-mounted="true"]`);
  const tabbed = pm51HasTabs(w), cur = tabbed ? pm51IndexCurTab(w.id) : null;
  if (!body) return statics.filter(s => !tabbed || !s.tab || s.tab === cur).map(s => ({ id: s.id, label: s.label }));
  pm51AdoptAnchors(w.id, body);
  const label = new Map(statics.map(s => [s.id, s.label]));
  const seen = new Set(), out = [];
  body.querySelectorAll('[data-section-id]').forEach(el => {
    const id = el.dataset.sectionId;
    if (pm51IsMain(w.id, id) || seen.has(id) || !pm51AnchorShown(el)) return;
    const head = el.querySelector(':scope > .pm51-section-head .pm51-section-title, :scope > .o55-group-head .o55-group-title, :scope > header h3, :scope h3');
    const text = label.get(id) || (head ? head.textContent.trim() : '');
    if (!text) return;
    seen.add(id); out.push({ id, label: text });
  });
  return out;
}
const pm51IndexLink = (w, s, active) => `<button type="button" class="index-link${s.id === active ? ' is-active' : ''}" data-action="scroll-section" data-section="${escAttr(s.id)}" data-workspace="${escAttr(w.id)}">${escapeHtml(s.label)}</button>`;
function pm51IndexGroupInner(w, activeWsId, activeSection) {
  const entries = pm51IndexEntries(w);
  const active = w.id === activeWsId ? activeSection : null;
  let html = `<button type="button" class="page-index-title ${w.id === activeWsId ? 'is-current' : ''}" data-action="jump-workspace" data-workspace="${escAttr(w.id)}">${escapeHtml(w.label)}</button>`;
  if (!pm51HasTabs(w)) return html + entries.map(s => pm51IndexLink(w, s, active)).join('');
  const cur = pm51IndexCurTab(w.id), main = `${w.id}:main`;
  for (const t of pm51TabOrder[w.id]) {
    const open = t === cur;
    html += `<button type="button" class="index-link pm51-index-tab${open ? ' is-open' : ''}${open && active === main ? ' is-active' : ''}" data-action="pm51-index-tab" data-workspace="${escAttr(w.id)}" data-tab="${escAttr(t)}" data-section="${open ? escAttr(main) : ''}" aria-expanded="${open}"><span class="pm51-index-tab-label">${escapeHtml(pm51TabLabel(w.id, t))}</span>${icon('chevron')}</button>`;
    if (open && entries.length) html += `<div class="pm51-index-sub" role="group" aria-label="${escAttr(pm51TabLabel(w.id, t))}">${entries.map(s => pm51IndexLink(w, s, active)).join('')}</div>`;
  }
  return html;
}
renderPageIndexCard = function (workspaces, activeWsId, activeSection) {
  const groups = workspaces.map(w => `<div class="pm51-index-group" data-index-ws="${escAttr(w.id)}">${pm51IndexGroupInner(w, activeWsId, activeSection)}</div>`).join('');
  return `<aside class="page-index" aria-label="On this page"><nav class="page-index-card" data-page-index-links>${groups}</nav></aside>`;
};
/* Redraw one page's entries after it is drawn, redrawn or changes tab; the highlight is put back and kept in view. */
const pm51IndexDrawn = new WeakMap();
PM51.syncIndex = function (ws) {
  const group = root.querySelector(`.pm51-index-group[data-index-ws="${cssEscape(ws)}"]`);
  const w = group && getDomain().workspaces.find(x => x.id === ws);
  if (!w) return;
  /* compared with what was last drawn, not with the live markup (the highlight, pm51MarkIndex, and the browser's own
     serialisation always differ from it), and patched in place: every save rebuilt the index and replayed the open of
     each tab's entries (pm51IndexOpen). An entry list that is new still opens as before (FO-130). */
  const html = pm51IndexGroupInner(w, state.workspace, state.activeSection[state.workspace]);
  if (pm51IndexDrawn.get(group) !== html) { pm51IndexDrawn.set(group, html); if (PM51.patchInner) PM51.patchInner(group, html); else group.innerHTML = html; }
  pm51MarkIndex();
};
PM51.syncIndexTabs = ws => PM51.syncIndex(ws);
const pm51SyncMounted = () => root.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="true"]').forEach(b => PM51.syncIndex(b.dataset.continuousWorkspaceBody));

/* ---------- highlight: the entry you are reading, and its tab ---------------------------------------------------- */
let pm51IndexShown = '';
function pm51MarkIndex() {
  const card = root.querySelector('.page-index-card'); if (!card) return;
  const ws = state.workspace, id = state.activeSection[ws];
  card.querySelectorAll('.index-link').forEach(l => l.classList.toggle('is-active', !!id && l.dataset.section === id && l.dataset.workspace === ws));
  card.querySelectorAll('.pm51-index-tab').forEach(t => { const sub = t.nextElementSibling; t.classList.toggle('has-active', !!(sub && sub.classList.contains('pm51-index-sub') && sub.querySelector('.index-link.is-active'))); });
  pm51RevealIndex();
}
/* The index scrolls itself so the highlighted entry stays in view (with a little of what is around it). */
let pm51IndexRevealReady = null, pm51IndexRevealBox = null, pm51IndexRevealFrame = 0;
function pm51RevealIndex() {
  const box = root.querySelector('.page-index'); if (!box) return;
  if (pm51IndexRevealReady || pm51IndexRevealFrame) {
    if (pm51IndexRevealBox === box) return;
    if (pm51IndexRevealReady) pm51IndexRevealReady.disconnect();
    if (pm51IndexRevealFrame) cancelAnimationFrame(pm51IndexRevealFrame);
    pm51IndexRevealReady = null; pm51IndexRevealFrame = 0;
  }
  /* Rebuilding the index also changes the manager body. Measuring scrollHeight here used to force that entire
     layout inside the switch. Coalesce requests and read after layout; the selected entry is already highlighted. */
  pm51IndexRevealBox = box;
  pm51IndexRevealFrame = requestAnimationFrame(() => {
    pm51IndexRevealFrame = 0;
    if (!box.isConnected) { pm51IndexRevealBox = null; return; }
    if (typeof ResizeObserver !== 'function') { pm51IndexRevealBox = null; pm51RevealIndexNow(); return; }
    const ready = new ResizeObserver(() => {
      ready.disconnect(); pm51IndexRevealReady = null; pm51IndexRevealBox = null;
      if (box.isConnected) pm51RevealIndexNow();
    });
    pm51IndexRevealReady = ready; ready.observe(box);
  });
}
function pm51RevealIndexNow() {
  const box = root.querySelector('.page-index'); if (!box) return;
  const card = box.querySelector('.page-index-card');
  const horizontal = card && card.scrollWidth > card.clientWidth + 1 && getComputedStyle(card).flexDirection === 'row';
  if (!horizontal && box.scrollHeight <= box.clientHeight + 1) return;
  const hit = box.querySelector('.index-link.is-active') || box.querySelector('.page-index-title.is-current'); if (!hit) return;
  if (horizontal) {
    const width = card.clientWidth;
    const left = card.getBoundingClientRect().left + card.clientLeft;
    const r = hit.getBoundingClientRect();
    const room = Math.max(0, width - r.width);
    const pad = Math.min(72, width * .2, room / 2);
    if (r.left >= left + pad && r.right <= left + width - pad) return;
    const inset = Math.min(width * .35, room - pad);
    const want = card.scrollLeft + r.left - left - inset;
    card.scrollTo({ left: Math.max(0, Math.min(card.scrollWidth - width, want)), behavior: pm51IndexStill() ? 'instant' : 'smooth' });
    return;
  }
  const key = (hit.dataset.workspace || '') + '|' + (hit.dataset.section || hit.dataset.tab || '');
  const b = box.getBoundingClientRect(), r = hit.getBoundingClientRect(), pad = Math.min(72, box.clientHeight * .2);
  if (r.top >= b.top + pad && r.bottom <= b.bottom - pad && key === pm51IndexShown) return;
  pm51IndexShown = key;
  if (r.top >= b.top + pad && r.bottom <= b.bottom - pad) return;
  const want = box.scrollTop + (r.top - b.top) - box.clientHeight * .35;
  box.scrollTo({ top: Math.max(0, Math.min(box.scrollHeight - box.clientHeight, want)), behavior: pm51IndexStill() ? 'auto' : 'smooth' });
}
const pm51IndexSetActive = setActiveLocalSection;
setActiveLocalSection = function (workspaceId, sectionId, persist = true) {
  const r = pm51IndexSetActive.apply(this, arguments);
  pm51MarkIndex();
  return r;
};

/* ---------- scroll spy ------------------------------------------------------------------------------------------- */
/* An anchor counts as reached when the page has scrolled to where a jump to it lands (scrollOffsetWithin, which
   allows for a manager's sticky tab strip), give or take 4 px (FO-185). A jump pins its target: it stays lit while it is
   on screen until you scroll, type or click yourself. */
let pm51SpyPin = null;
let pm51ReadOwnedLanding = null;
const pm51LandTop = (scroller, el) => scrollOffsetWithin(scroller, el) - 26;
const pm51SpyShown = el => el.getClientRects().length > 0 && !el.closest('details:not([open]), [hidden], [inert], .o55-sec-off, .o55-leaving');
['wheel', 'touchstart', 'keydown'].forEach(n => root.addEventListener(n, () => { pm51SpyPin = null; }, { capture: true, passive: true }));
root.addEventListener('pointerdown', e => { if (e.target && e.target.id === 'settings-document') pm51SpyPin = null; }, { capture: true, passive: true });
setupScrollSpy = function () {
  const scroller = root.querySelector('#settings-document');
  if (!scroller) return;
  let raf = 0, ready = null;
  /* Initial chapter layout must include the index writes made later in afterRender. Reading synchronously here
     forced that first layout early (283 ms on P1000), then the completed index forced another. Scroll updates use
     the same after-layout read batch; all active-state writes follow the geometry reads. */
  const schedule = () => {
    if (raf || ready) return;
    raf = requestAnimationFrame(() => {
      raf = 0;
      if (!scroller.isConnected) return;
      if (typeof ResizeObserver !== 'function') { update(); return; }
      ready = new ResizeObserver(() => {
        ready.disconnect(); ready = null;
        if (scroller.isConnected) update();
      });
      ready.observe(scroller);
    });
  };
  const update = (ownedLanding = false) => {
    /* an update in place never changes the active section: the tracker judges only a scroll or a landing (27-place.js) */
    if (!ownedLanding && PM51.place && !PM51.place.spyMay()) return;
    if (!scroller.getClientRects().length) return;
    if (!ownedLanding && performance.now() < suppressScrollSpyUntil) { schedule(); return; }
    const blocks = [...scroller.querySelectorAll('[data-workspace-block]')];
    if (!blocks.length) return;
    /* FO-185 (Jared, 2026-11-13 #6: "When you scroll in settings, the highlight on the submenu doesnt work properly"):
       a section is the one in view once its heading has reached the top of the page's view, where a jump to it lands
       (pm51LandTop), not 140 px before it gets there. The old reading allowance lit the next section about 180 px early
       and passed over a short section (Answers, the last of Providers & Accounts) altogether, since the next page's
       top passed the same early line right after it. 4 px absorbs a landing's rounding. */
    const top = scroller.scrollTop, line = top + 4;
    const sc = scroller.getBoundingClientRect();
    const pinEl = pm51SpyPin ? root.querySelector(`[data-section-id="${cssEscape(pm51SpyPin)}"]`) : null;
    const pinOn = pinEl && pm51SpyShown(pinEl) && (() => { const r = pinEl.getBoundingClientRect(); return r.bottom > sc.top + 20 && r.top < sc.bottom - 40; })();
    if (pm51SpyPin && !pinOn) pm51SpyPin = null;
    let block = blocks[0];
    if (pinOn) block = pinEl.closest('[data-workspace-block]') || block;
    else for (const b of blocks) if (pm51LandTop(scroller, b) <= line) block = b;
    const ws = block.getAttribute('data-workspace-block');
    const chooseWorkspace = () => { if (ws && ws !== state.workspace) { chooseSettingsWorkspace(ws); syncWorkspaceChrome(ws); updateHash(); } };
    const anchors = [...block.querySelectorAll('[data-section-id]')].filter(pm51SpyShown);
    if (!anchors.length) { chooseWorkspace(); return; }
    let active = anchors[0].getAttribute('data-section-id');
    if (pinOn) active = pm51SpyPin;
    else {
      const max = scroller.scrollHeight - scroller.clientHeight;
      const atEnd = max > 0 && top >= max - 4;
      for (const a of anchors) {
        const reached = pm51LandTop(scroller, a) <= line;
        const inUpperView = atEnd && a.getBoundingClientRect().top < sc.top + scroller.clientHeight * .5;
        if (reached || inUpperView) active = a.getAttribute('data-section-id');
      }
    }
    chooseWorkspace();
    setActiveLocalSection(ws || state.workspace, active, false);
  };
  pm51ReadOwnedLanding = sc => { if (sc === scroller) update(true); };
  const onScroll = schedule;
  scroller.addEventListener('scroll', onScroll, { passive: true });
  schedule();
  scrollCleanup = () => {
    scroller.removeEventListener('scroll', onScroll);
    if (raf) cancelAnimationFrame(raf);
    if (ready) ready.disconnect();
    pm51ReadOwnedLanding = null;
  };
};

/* ---------- jumps ------------------------------------------------------------------------------------------------ */
const pm51IndexScrollTo = scrollToSection;
scrollToSection = function (sectionId, smooth = true) {
  const meta = pm51SectionMeta[sectionId];
  const ws = meta ? meta.workspace : Object.keys(domainSectionMap).find(k => (domainSectionMap[k] || []).some(s => s.id === sectionId));
  if (ws) {
    const body = mountContinuousWorkspace(ws);
    if (body && !root.querySelector(`[data-section-id="${cssEscape(sectionId)}"]`)) pm51AdoptAnchors(ws, body);
  }
  const target = root.querySelector(`[data-section-id="${cssEscape(sectionId)}"]`);
  if (!target && ws && !(meta && meta.tab)) { pm51SpyPin = null; return jumpToWorkspace(ws); }
  pm51SpyPin = sectionId;
  const r = pm51IndexScrollTo.call(this, sectionId, smooth);
  const again = root.querySelector(`[data-section-id="${cssEscape(sectionId)}"]`);
  if (again && typeof o55OpenAround === 'function' && again.closest('.pm51-acc-item:not(.is-open), details:not([open])')) o55OpenAround(`[data-section-id="${cssEscape(sectionId)}"]`);
  if (ws) PM51.syncIndex(ws);
  return r;
};
const pm51IndexJump = jumpToWorkspace;
jumpToWorkspace = function (wsId, behavior) { pm51SpyPin = null; const r = pm51IndexJump.apply(this, arguments); PM51.syncIndex(wsId); return r; };
PM51.on('index-tab', el => {
  const ws = ds(el, 'workspace'), tab = ds(el, 'tab');
  const shown = root.querySelector(`[data-continuous-workspace-body="${cssEscape(ws)}"] .pm51-mgr`);
  if (shown && pm51IndexCurTab(ws) !== tab) PM51.switchTab(ws, tab); else PM51.setTab(ws, tab);
  state.activeSection[ws] = `${ws}:main`;
  jumpToWorkspace(ws);
  PM51.syncIndex(ws);
});

/* ---------- keep the index in step with what is drawn ------------------------------------------------------------ */
const pm51IndexMount = mountContinuousWorkspace;
mountContinuousWorkspace = function (id) {
  const was = root.querySelector(`[data-continuous-workspace-body="${cssEscape(id)}"]`);
  const fresh = !!(was && was.dataset.workspaceMounted === 'false');
  const body = pm51IndexMount.apply(this, arguments);
  if (fresh && body) PM51.syncIndex(id);
  return body;
};
const pm51IndexRefresh = PM51.refresh;
PM51.refresh = function (wsId) { const r = pm51IndexRefresh.apply(this, arguments); PM51.syncIndex(wsId); return r; };
const pm51IndexAfter = afterRender;
afterRender = function () {
  const r = pm51IndexAfter.apply(this, arguments);
  pm51IndexShown = '';
  if (!state.home) pm51SyncMounted();
  return r;
};
