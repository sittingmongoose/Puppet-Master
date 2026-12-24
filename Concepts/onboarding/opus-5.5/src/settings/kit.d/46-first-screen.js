/* O55 · a chapter arrives with its first screen; the rest of its page is filled before anyone reaches it (FO-196, the
   cost part; lane U, 2026-11-16). A chapter switch built the whole of the new page in one task and styled and laid it
   all out in the next frame, while the old chapter stayed on screen; only 8 to 19 % of what was built was on screen
   (Code & Tools: 195 of 2,472 elements). Now an arrival (another chapter, Home -> a chapter, a page that has to be
   drawn new) builds the page's sections down to two screens' height, always through the
   section it lands on and one more; every later section is drawn as itself, with its heading, owner line and id, and
   an empty row list (data-o55-fill="pending"). Its rows are filled:
   - when the list comes within a screen of the view (an IntersectionObserver on the page's scroller);
   - in idle slices once the arrival's entrance is over, one section a slice, in page order;
   - at once, before anything reads a far section: a jump to a section, a setting revealed (search, Details links,
     deep links), a page tab further down, the More options opening, End / Home / Ctrl+End, Tab / Shift+Tab, a press on
     the scroll bar, Find in page (Ctrl/Cmd+F), document Select All (Ctrl/Cmd+A), printing.
   A redraw in place (a changed setting) draws a filled section in full and a pending one as a shell again, so it never
   drops rows or builds them early. A fill only puts rows into a section's existing list: it replaces no layout, adds no
   page-enter and animates nothing, so the chapter's one entrance (pageIn) never plays twice. Manager pages are one
   section each and are drawn as before; so is the first page after load and every page mounted later.
   A scroll that lands on sections content-visibility still skips shows them before its frame is drawn (FO-245), so a
   fast wheel never shows the page's ground where rows are; the arrival's first frame still skips every far section.
   A wheel of half a view or more is scrolled by the main thread, so a composited scroller (macOS) cannot draw its
   destination before the frame that shows and paints it (FO-250).
   A wheel scroll that lands on a page of the chapter still unmounted mounts it before its frame (FO-245 r3, gated on a
   recent wheel in r6), and so does a PageDown, PageUp, Space or arrow key's scroll, one view ahead (FO-248P); the scroll
   bar, jump links and scripts mount exactly as before, through the observer. While pages are unmounted, the browser's own
   End / Home scroll of the document is completed in one step, at the end it was heading for (FO-248P, no key
   intercepted); once every page is mounted End / Home keep the browser's smooth scroll. */

const O55FS_ATTR = 'data-o55-fill';
const o55fs = {
  seq: 0,            // renderApp calls
  seen: -1,          // the render whose first section decided the budget
  ws: null,          // the page whose later sections may be shells
  budget: 0, used: 0, target: null, afterTarget: false, unsized: false, unchecked: false,
  pending: new Map(),  // section id -> { section, workspace, index }
  scroller: null, observer: null, idleTimer: 0, idleJob: null, ticket: 0
};
const o55fsSkipped = new Set();   /* sections content-visibility skips now (FO-245, below) */
const o55fsRows = s => (s && Array.isArray(s.settings) ? s.settings.length : 0);
const o55fsHeld = p => HEIGHTS.section(p.section, p.workspace);
const o55fsRowsTo = (p, top, foot) => {
  const held = o55fsHeld(p), count = o55fsRows(p.section);
  return held ? Math.min(count, HEIGHTS.rowAt(held.rows, (foot - top) / o55pZoom() - held.listTop) + 1) : count;
};
const o55fsRowsLeft = r => r.nodes.filter(n => n.nodeType === 1).length;
function o55fsTakes(section, workspace) {
  const page = HEIGHTS.known(workspace), held = page && page.sections.get(section.id), typical = page ? null : HEIGHTS.typical();
  if (!page) { o55fs.unchecked = true; o55fs.unsized = !typical; }
  return page ? (held ? held.height : 0) : typical ? typical.frame + o55fsRows(section) * typical.row : o55fs.budget;
}
function o55fsReset() {
  o55fs.ticket++;
  o55fs.pending.clear();
  if (o55fs.observer) { o55fs.observer.disconnect(); o55fs.observer = null; }
  clearTimeout(o55fs.idleTimer); o55fs.idleTimer = 0;
  if (o55fs.idleJob && o55fs.idleJob.cancel) o55fs.idleJob.cancel();
  o55fs.idleJob = null;
  o55fs.scroller = null;
  o55fsAfterFrame = null;
  o55fsClearWheelJump();
}
/* the section an arrival lands on: a jump's section, or the section of the setting it opens */
function o55fsTarget() {
  if (pendingScroll && pendingScroll.section) return pendingScroll.section;
  const id = state.detailSetting, placed = id && PM51.placement && PM51.placement.sectionOf ? PM51.placement.sectionOf(id) : null;
  if (placed && placed.id) return placed.id;
  const f = id ? findSettingGlobal(id) : null;
  return f && f.section ? f.section.id : null;
}

/* ---------- drawing: in full, or as a shell ------------------------------------------------------------------------- */
const o55fsKit = renderSettingsSection;
renderSettingsSection = function (section, workspace, index) {
  const plain = section && Array.isArray(section.settings) && workspace && workspace.type === 'settings' && !workspace.virtualAllSettings;
  if (!plain || HEIGHTS.measuring) return o55fsKit.apply(this, arguments);
  if (o55fs.seen !== o55fs.seq) {
    o55fs.seen = o55fs.seq;
    if (o55cMode === 'arrival' && !state.home) {
      o55fsReset();
      o55fs.ws = state.workspace;
      o55fs.budget = 2 * HEIGHTS.standIn();
      o55fs.used = 0; o55fs.target = o55fsTarget(); o55fs.afterTarget = false;
    } else if (o55cMode !== 'in-place' && o55cMode !== 'body') {
      o55fsReset(); o55fs.ws = null;   /* the first page after load: drawn in full, as before */
    }
  }
  if (o55cMode === 'arrival' && workspace.id === o55fs.ws) {
    const isTarget = section.id === o55fs.target, foot = o55fs.used + o55fsTakes(section, workspace), take = o55fs.used < o55fs.budget / 2 || foot <= o55fs.budget || isTarget || o55fs.afterTarget;
    if (o55fs.afterTarget) o55fs.afterTarget = false;
    if (isTarget) o55fs.afterTarget = true;
    o55fs.used = foot;
    if (take) return o55fsKit.apply(this, arguments);
    o55fs.pending.set(section.id, { section, workspace, index });
    return o55fsShell(section, workspace, index);
  }
  if (o55fs.pending.has(section.id) && workspace.id === o55fs.ws) {
    if (!o55fs.pending.get(section.id).rest) return o55fsShell(section, workspace, index);
    o55fs.pending.delete(section.id);
  }
  return o55fsKit.apply(this, arguments);
};
/* the section as drawn, without its rows: its own heading, owner line and id */
function o55fsShell(section, workspace, index) {
  const html = o55fsKit.call(this, Object.assign({}, section, { settings: [] }), workspace, index);
  const idle = section.settings.length > 0 && section.settings.every(st => (O55R[st.id] || {}).when && !PM51.relevant(st.id)), held = HEIGHTS.section(section, workspace);
  return html
    .replace(/^(\s*<section class="settings-section o55-group)/, idle ? '$1 o55-sec-off' : '$1')
    .replace('style="contain-intrinsic-size:auto ', 'style="contain-intrinsic-size:')
    .replace('<div class="setting-list">', `<div class="setting-list" ${O55FS_ATTR}="pending" style="min-height:${held ? held.list : HEIGHTS.standIn()}px">`);
}

/* ---------- filling ------------------------------------------------------------------------------------------------- */
const o55fsTake = (nodes, n) => { let i = 0; for (let k = 0; i < nodes.length && k < n; i++) if (nodes[i].nodeType === 1) k++; return nodes.splice(0, i); };
const o55fsHasRows = nodes => nodes.some(n => n.nodeType === 1);
const o55fsOwnHeight = list => { list.style.removeProperty('min-height'); if (!list.getAttribute('style')) list.removeAttribute('style'); };
const O55FS_HEAD = 'data-o55-fill-head';
function o55fsSpacer(rows) {
  const d = document.createElement('div');
  d.setAttribute(O55FS_HEAD, rows); d.setAttribute('aria-hidden', 'true');
  return d;
}
function o55fsSize(sec, held) {
  if (!held) return;
  const p = o55fs.pending.get(sec.dataset.sectionId), r = p && p.rest;
  sec.style.containIntrinsicSize = `${p ? '' : 'auto '}${held.inner}px`;
  if (!p) return;
  const list = r ? r.list : sec.querySelector(`:scope > .setting-list[${O55FS_ATTR}]`);
  if (list && (!r || o55fsHasRows(r.nodes))) list.style.minHeight = held.list + 'px';
  if (r && r.head) r.head.spacer.style.height = held.rows[r.head.spacer.getAttribute(O55FS_HEAD)] - held.rows[0] + 'px';
}
function o55fsFill(id, take = null) {
  const p = o55fs.pending.get(id);
  if (!p) return false;
  const sec = root.querySelector(`#section-${cssEscape(id)}`), rest = p.rest;
  if (rest && rest.list.isConnected && sec && sec.contains(rest.list)) {
    if (take != null) return false;
    o55fs.pending.delete(id);
    const head = rest.head;
    if (head && head.spacer.isConnected) head.spacer.replaceWith(...head.nodes); else if (head) rest.list.prepend(...head.nodes);
    rest.list.append(...rest.nodes.splice(0));
    o55fsOwnHeight(rest.list);
    o55fsSize(sec, o55fsHeld(p));
    try { o55ArmDisclosures(sec); } catch (e) {}
    if (!o55fs.pending.size) o55fsDone();
    return true;
  }
  p.rest = null;
  const list = sec && sec.querySelector(`:scope > .setting-list[${O55FS_ATTR}]`);
  if (!list) { o55fs.pending.delete(id); return false; }
  const html = o55fsKit.call(null, p.section, p.workspace, p.index);
  o55cKeep(html);
  const tpl = document.createElement('template'); tpl.innerHTML = html;
  const fresh = tpl.content.firstElementChild, rows = fresh && fresh.querySelector(':scope > .setting-list');
  if (o55fs.observer) o55fs.observer.unobserve(list);
  const nodes = rows ? [...rows.childNodes] : [];
  const count = nodes.filter(n => n.nodeType === 1).length, span = typeof take === 'number' ? { from: 0, to: take } : take || { from: 0, to: count };
  const from = Math.min(span.from, count), whole = span.to >= count;
  const head = from ? { spacer: o55fsSpacer(from), nodes: o55fsTake(nodes, from) } : null;
  const shown = whole ? nodes.splice(0) : o55fsTake(nodes, span.to - from);
  if (head || !whole) p.rest = { list, nodes, head }; else o55fs.pending.delete(id);
  list.replaceChildren(...(head ? [head.spacer] : []), ...shown);
  list.removeAttribute(O55FS_ATTR);
  if (whole) o55fsOwnHeight(list);
  o55fsSize(sec, o55fsHeld(p));
  if (fresh) sec.classList.toggle('o55-sec-off', fresh.classList.contains('o55-sec-off'));
  try { o55ArmDisclosures(sec); } catch (e) { /* cosmetic */ }
  if (!o55fs.pending.size) o55fsDone();
  return true;
}
/* every pending section of the page, in page order, up to and with `id` (all of them when id is not on the page) */
function o55fsFillTo(id) {
  if (!o55fs.pending.size) return;
  const ids = [...root.querySelectorAll(`#settings-document [data-section-id]`)].map(n => n.dataset.sectionId);
  const stop = ids.indexOf(id);
  for (const sid of ids) {
    if (o55fs.pending.has(sid)) o55fsFill(sid);
    if (stop >= 0 && sid === id) break;
  }
}
function o55fsFillThrough(id) { HEIGHTS.ask(id); o55fsFillTo(id); }
function o55fsFillAll() { if (o55fs.pending.size) o55fsFillThrough(null); }
/* Scroll events run before the frame's rAF/layout/paint. A fling can outrun IntersectionObserver delivery, so fill
   sections entering the view plus one viewport now (R93 #4). Read section boxes, retaining far content skipping. */
function o55fsFillNear(sc, margin = sc.clientHeight, part = false) {
  let filled = 0;
  for (let pass = 0; pass < 8 && o55fs.pending.size; pass++) {
    const view = sc.getBoundingClientRect(), near = [];
    for (const sec of sc.querySelectorAll('[data-section-id]')) {
      const p = o55fs.pending.get(sec.dataset.sectionId);
      if (!p || (part && p.rest) || sec.closest('details:not([open])')) continue;
      const box = sec.getBoundingClientRect();
      if (box.height && box.bottom >= view.top - margin && box.top <= view.bottom + margin)
        near.push([sec.dataset.sectionId, part && box.bottom > view.bottom ? o55fsRowsTo(p, box.top, view.bottom) : null]);
    }
    if (!near.length) break;
    for (const [id, take] of near) if (o55fsFill(id, take)) filled++;
  }
  return part ? filled + o55fsFillRestsInView(sc) : filled;
}
const o55fsHeadInView = (r, view) => !!r.head && o55fsInView(r.head.spacer.getBoundingClientRect(), view);
const o55fsRowsEnd = r => { const last = r.list.lastElementChild; return last ? last.getBoundingClientRect().bottom : r.list.getBoundingClientRect().top; };
function o55fsAddRows(id, r, n) {
  r.list.append(...o55fsTake(r.nodes, n));
  if (o55fsHasRows(r.nodes)) return;
  if (r.head) { r.list.append(...r.nodes.splice(0)); o55fsOwnHeight(r.list); } else o55fsFill(id);
}
function o55fsFillRestsInView(sc) {
  let added = 0;
  for (let pass = 0; pass < 8; pass++) {
    const view = sc.getBoundingClientRect(), heads = [], short = [];
    for (const [id, p] of o55fs.pending) {
      const r = p.rest;
      if (!r || !r.list.isConnected || r.list.closest('details:not([open])')) continue;
      if (o55fsHeadInView(r, view)) { heads.push(id); continue; }
      const edge = o55fsHasRows(r.nodes) ? o55fsRowsEnd(r) : Infinity;
      if (edge < view.bottom) short.push([id, r, Math.max(1, o55fsRowsTo(p, r.list.closest('[data-section-id]').getBoundingClientRect().top, view.bottom) - o55fsRows(p.section) + o55fsRowsLeft(r))]);
    }
    if (!heads.length && !short.length) break;
    for (const id of heads) o55fsFill(id);
    for (const [id, r, n] of short) o55fsAddRows(id, r, n);
    added += heads.length + short.length;
  }
  return added;
}
let o55fsWheelJump = null, o55fsJumpWatch = null, o55fsAfterFrame = null;
function o55fsClearWheelJump(release = false) {
  const jump = o55fsWheelJump;
  if (!jump) return;
  o55fsWheelJump = null;
  if (o55fsJumpWatch) o55fsJumpWatch.disconnect();
  if (release && jump.held && PLACE.mode === 'hold' && PLACE.anchor?.kind !== 'control') PLACE.user();
}
function o55fsTakeWheelJump(sc) {
  const jump = o55fsWheelJump;
  if (!jump) return null;
  if (jump.sc === sc) {
    if (!jump.consumed && Math.abs(sc.scrollTop - jump.top) < 1) {
      jump.consumed = true;
      return jump;
    }
    if (jump.held && PLACE.mode === 'hold' && Math.abs(sc.scrollTop - PLACE.own) < 1) return null;
  }
  o55fsClearWheelJump(true);
  return null;
}
function o55fsHoldWheelJump(jump) {
  if (PLACE.mode !== 'user' || o55fsEdgeHeld || o55fsLandStep) return;
  PLACE.hold('read');
  jump.held = true;
}
function o55fsHoldAfterLayout(jump) {
  if (typeof ResizeObserver !== 'function') return false;
  if (!o55fsJumpWatch) o55fsJumpWatch = new ResizeObserver(([{ target }]) => o55pInResize(() => {
    o55fsJumpWatch.disconnect();
    const current = o55fsWheelJump;
    if (!current?.consumed || current.sc !== target || target !== root.querySelector('#settings-document')) return;
    if (o55fsJumpMissed(target)) { o55fsFillAndShowInView(target); o55fsRevealInView(target); }
    o55fsScrollTops.set(target, target.scrollTop);
    o55fsHoldWheelJump(current);
  }));
  o55fsJumpWatch.observe(jump.sc);
  return true;
}
function o55fsFillNearAfterFrame(sc, jump) {
  if (!jump && o55fsAfterFrame?.sc === sc) return;
  const job = o55fsAfterFrame = { sc };
  requestAnimationFrame(() => setTimeout(() => {
    if (o55fsAfterFrame !== job) return;
    o55fsAfterFrame = null;
    if (sc !== root.querySelector('#settings-document')) return;
    const own = jump && o55fsWheelJump === jump;
    if (own) o55fsHoldWheelJump(jump);
    const filled = o55fs.pending.size && o55fsFillNear(sc);
    if (own && o55fsWheelJump === jump) {
      if (filled && jump.held && PLACE.anchor?.kind === 'read') PLACE.correct();
      o55fsClearWheelJump();
      pm51ReadOwnedLanding?.(sc);
    }
  }, 0));
}
function o55fsDone() {
  if (o55fs.observer) { o55fs.observer.disconnect(); o55fs.observer = null; }
  clearTimeout(o55fs.idleTimer); o55fs.idleTimer = 0;
  if (o55fs.idleJob && o55fs.idleJob.cancel) o55fs.idleJob.cancel();
  o55fs.idleJob = null;
  const sc = root.querySelector('#settings-document'), end = sc && sc.querySelector('.settings-end-space');
  if (sc && end) { try { sizeSettingsEndSpace(sc, end, [...sc.querySelectorAll('[data-section-id]')]); } catch (e) { /* cosmetic */ } }
}
/* after the commit: proximity, then idle slices once the entrance is over */
function o55fsArm() {
  const sc = root.querySelector('#settings-document'), ticket = o55fs.ticket;
  if (!sc || !o55fs.pending.size) return;
  o55fs.scroller = sc;
  if (o55fs.unchecked && o55fsFirstWatch) o55fsFirstWatch.observe(sc);
  if (typeof IntersectionObserver === 'function') {
    o55fs.observer = new IntersectionObserver(entries => {
      /* A queued notification can outlive disconnect(). It belongs only to this live chapter and scroller (R97 P2). */
      if (ticket !== o55fs.ticket || !sc.isConnected || sc !== root.querySelector('#settings-document')) return;
      for (const e of entries) if (e.isIntersecting && e.target.isConnected && sc.contains(e.target)) {
        const s = e.target.closest('[data-section-id]');
        if (s && o55fs.pending.has(s.dataset.sectionId)) o55fsFillTo(s.dataset.sectionId);
      }
    }, { root: sc, rootMargin: '100% 0px' });
    sc.querySelectorAll(`.setting-list[${O55FS_ATTR}]`).forEach(l => o55fs.observer.observe(l));
  }
  const slice = dl => {
    if (ticket !== o55fs.ticket || !o55fs.pending.size) return;
    o55fs.idleJob = null;
    if (!sc.isConnected || sc !== root.querySelector('#settings-document')) { o55fsReset(); return; }
    const parted = [...o55fs.pending.keys()].find(id => o55fs.pending.get(id).rest);
    const next = parted ? null : [...root.querySelectorAll(`#settings-document .setting-list[${O55FS_ATTR}]`)][0];
    const sec = next && next.closest('[data-section-id]');
    if (!parted && !sec) { o55fsReset(); return; }
    o55fsFill(parted || sec.dataset.sectionId);
    if (o55fs.pending.size) ask();
  };
  const ask = () => { o55fs.idleJob = window.PM_BUSY && PM_BUSY.idle ? PM_BUSY.idle(slice, 1000) : { cancel: (id => () => cancelIdleCallback(id))(requestIdleCallback(slice, { timeout: 1000 })) }; };
  /* the entrance (pageIn, 220 ms) runs first */
  o55fs.idleTimer = window.setTimeout(() => { o55fs.idleTimer = 0; if (ticket === o55fs.ticket) ask(); }, 450);
}
function o55fsFirst() {
  const sc = root.querySelector('#settings-document'), view = sc && sc.getBoundingClientRect();
  if (!view || !view.height) return;
  o55fs.unsized = false;
  const target = o55fs.target && sc.querySelector(`#section-${cssEscape(o55fs.target)}`), start = (target || sc).getBoundingClientRect().top;
  const all = [...sc.querySelectorAll('[data-section-id]')].filter(o55fsOpen), sections = all.slice(Math.max(0, all.indexOf(target)));
  const waits = sec => o55fs.pending.has(sec.dataset.sectionId), next = sections.findIndex(waits), rows = sections.slice(0, next).flatMap(sec => [...sec.querySelectorAll('.setting-row')]).length;
  if (next < 1 || !rows) return;
  const drawn = sections[next].getBoundingClientRect().top - start, fills = [];
  let left = 2 * view.height - drawn;
  for (const sec of sections.slice(next).filter(waits)) {
    if (left <= 0) break;
    fills.push([sec.dataset.sectionId, null]);
    left -= o55fsRows(o55fs.pending.get(sec.dataset.sectionId).section) * drawn / rows;
  }
  o55fsDraw({ fills });
}
const o55fsFirstWatch = typeof ResizeObserver === 'function' ? new ResizeObserver(([{ target }]) => {
  o55fsFirstWatch.disconnect();
  o55fs.unchecked = false;
  if (target === root.querySelector('#settings-document') && o55fsJumpMissed(target)) o55fsFillAndShowInView(target);
}) : null;
const o55fsRender = renderApp;
renderApp = function () {
  o55fs.seq++;
  const r = o55fsRender.apply(this, arguments);
  if (o55fs.unsized) o55fsFirst();
  /* Home and manager-only pages render no plain section, so their replacement must end the old job here. */
  if (o55fs.scroller && o55fs.scroller !== root.querySelector('#settings-document')) o55fsReset();
  if (o55fs.pending.size && !o55fs.observer && !o55fs.idleTimer && !o55fs.idleJob) o55fsArm();
  for (const s of o55fsSkipped) if (!s.isConnected) o55fsSkipped.delete(s);   /* a redraw's removed sections (FO-245) */
  /* INTEG4 fix 1 (A152 M4): the never-laid-out set lets go of a replaced chapter's sections here too; it held every
     retired chapter document (47 roots, +86 MiB after 48 chapter switches) */
  for (const s of o55fsUnseen) if (!s.isConnected) o55fsUnseen.delete(s);
  /* R153 L3: nor does the pressed-node memory keep a replaced chapter's node */
  if (o55fsPressed && !o55fsPressed.isConnected) o55fsPressed = null;
  return r;
};

/* ---------- whatever reads a far section fills first (these wrappers are the outermost: this file loads last) ------- */
const o55fsToSection = scrollToSection;
scrollToSection = function (sectionId) { o55fsFillThrough(sectionId); return o55fsToSection.apply(this, arguments); };
const o55fsJump = jumpToWorkspace;
jumpToWorkspace = function (wsId) {
  /* a page further down the chapter: the pending sections above it are filled first, so it lands exactly */
  if (o55fs.pending.size && o55fs.ws && wsId !== o55fs.ws) {
    const ids = getDomain().workspaces.map(w => w.id);
    if (ids.indexOf(wsId) > ids.indexOf(o55fs.ws)) o55fsFillAll();
  }
  return o55fsJump.apply(this, arguments);
};
const o55fsReveal = PM51.revealSetting;
PM51.revealSetting = function (id, opts) {
  if (o55fs.pending.size) {
    const placed = PM51.placement && PM51.placement.byId ? PM51.placement.byId[id] : null;
    const f = placed ? null : findSettingGlobal(id);
    const ws = placed ? placed.workspace : f && f.workspace ? f.workspace.id : null;
    /* Another page or an existing/requested About inspector makes navigate remount (R93 #3, R103 P1).
       Its destination owns the fill; never build shells that it is about to discard. */
    if (ws === o55fs.ws && !state.detailSetting && !(opts && opts.detail)) {
      const sid = placed ? placed.section : f && f.section ? f.section.id : null;
      if (sid) o55fsFillThrough(sid); else o55fsFillAll();
    }
  }
  return o55fsReveal.apply(this, arguments);
};
/* The summary's motion handler opens and measures in its click task; toggle arrives after that measurement (R92 P1).
   Fill before its own listener or the native Reduced Motion default opens it. Programmatic opens share the fill. */
PM51.fillDisclosure = d => {
  if (o55fs.pending.size && d) d.querySelectorAll('[data-section-id]').forEach(s => o55fsFill(s.dataset.sectionId));
};
root.addEventListener('click', e => {
  if (!o55fs.pending.size) return;
  const sum = e.target.closest && e.target.closest('details.pm51-advanced > summary');
  const d = sum && sum.parentElement;
  if (d && !d.open) PM51.fillDisclosure(d);
}, true);
root.addEventListener('toggle', e => {
  const d = e.target;
  if (d && d.open && d.matches && d.matches('details')) PM51.fillDisclosure(d);
}, true);
/* FO-248P keeps this fill while pages are unmounted too: skipping it (the key's frame was 190 ms shorter on the GTX 1070
   Ti) left the arrival page's rows to fill under a later Home, which then stopped 104 px below the top of General (4 of
   6 presses; main 0). The one-step End below reads the frame after it, so its length draws no blank. */
const O55FS_KEYS = new Set(['End', 'Home']);
root.addEventListener('keydown', e => {
  if (!o55fs.pending.size) return;
  const sc = root.querySelector('#settings-document');
  if (O55FS_KEYS.has(e.key) && sc && (e.target === sc || sc.contains(e.target)) && !(e.target.matches && e.target.matches('input, textarea, select, [contenteditable=""], [contenteditable="true"]'))) o55fsFillAll();
}, true);
root.addEventListener('pointerdown', e => {
  const sc = root.querySelector('#settings-document');
  if (sc && e.target === sc) o55fsFillThrough(null);   /* its scroll bar */
}, true);
/* FO-245: a section that content-visibility skipped is not painted in the frame a scroll brings it into view. Chrome
   decides that it is relevant only after that frame's layout, so a wheel that jumps past a screen showed the page's
   ground, without even the sections' own cards, for one to seven frames of a 60 fps film, rows filled or not (a fill on
   the wheel event changed nothing; content-visibility off removed every blank frame). The scroll event runs before that
   frame's style and layout: a skipped section that the new position puts in the view is shown now (content-visibility:
   visible, inline), so the frame that scrolls to it paints it, and two frames later it is handed back to
   content-visibility, which by then has found it relevant (no blank frame at the hand-back either). Only skipped
   sections in the view are touched, so an ordinary scroll, which content-visibility's own margin keeps ahead of, changes
   nothing, a shown section is never skipped again at the hand-back (no one-frame unlock), and an arrival's first frame
   still skips every far section (FO-196). */
const o55fsLaid = new WeakSet(), o55fsUnseen = new Set(), o55fsToldSkipped = new WeakSet();
root.addEventListener('contentvisibilityautostatechange', e => {
  const s = e.target;
  if (!s.matches || !s.matches('.settings-section')) return;
  o55fsToldSkipped[e.skipped ? 'add' : 'delete'](s);
  if (e.skipped) { o55fsSkipped.add(s); if (!o55fsLaid.has(s)) o55fsUnseen.add(s); }
  else { o55fsSkipped.delete(s); o55fsLaid.add(s); o55fsUnseen.delete(s); }
}, true);
/* shown now, handed back to content-visibility two frames later, by when it has found them relevant */
function o55fsShowFor(shown) {
  if (shown.length) requestAnimationFrame(() => requestAnimationFrame(() => shown.forEach(s => {
    s.style.removeProperty('content-visibility');
    if (!s.getAttribute('style')) s.removeAttribute('style');
    if (o55fsToldSkipped.has(s)) o55fsSkipped.add(s);
  })));
}
const o55fsInView = (box, view) => box.height > 0 && box.bottom > view.top && box.top < view.bottom;
const o55fsOpen = n => !n.closest('details:not([open])');
function o55fsUnjudged(sc) {
  for (const body of o55fsFresh) if (!body.isConnected) o55fsFresh.delete(body);
  return [...o55fsFresh].filter(body => sc.contains(body)).flatMap(body => [...body.querySelectorAll(':scope > .settings-section')])
    .filter(s => s.style.contentVisibility !== 'visible' && o55fsOpen(s));
}
function o55fsShowNow(s) {
  s.style.contentVisibility = 'visible';
  if (o55fsSkipped.delete(s)) { o55fsLaid.add(s); o55fsUnseen.delete(s); }
}
function o55fsShowNear(sc) {
  if (!o55fsSkipped.size && !o55fsFresh.size) return 0;
  const shown = [];
  for (let pass = 0; pass < 4; pass++) {
    const view = sc.getBoundingClientRect(), now = [];
    for (const s of o55fsSkipped) {
      if (!s.isConnected) { o55fsSkipped.delete(s); continue; }
      if (!sc.contains(s) || s.closest('details:not([open])')) continue;
      if (o55fsInView(s.getBoundingClientRect(), view)) now.push(s);
    }
    /* a page mounted in the last two frames: its sections have not been judged by content-visibility yet (r3, below) */
    for (const s of o55fsUnjudged(sc)) if (!now.includes(s) && o55fsInView(s.getBoundingClientRect(), view)) now.push(s);
    if (!now.length) break;
    now.forEach(o55fsShowNow);
    shown.push(...now);
  }
  o55fsShowFor(shown);
  return shown.length;
}
/* FO-245 r3: a page of the chapter that is still a lazy placeholder (data-workspace-mounted="false") is mounted by an
   IntersectionObserver whose mount waits for a later animation frame, so a long wheel, End or a fling that lands on it
   showed the empty placeholder for three to twenty-two frames (Code & Tools -> Containers, Astra A245). The scroll event
   runs before the frame: each placeholder the new position puts in the view is mounted now, in page order, and the
   sections of a page mounted in the last two frames that are in the view are shown like the skipped ones above, so the
   frame that scrolls there paints its rows. That frame costs the mount (one longer frame on the source view, never a
   blank one); placeholders outside the view stay as they are, and the observer's 360 px margin keeps mounting them
   ahead of an ordinary scroll, as before.
   FO-245 r6 (R145): only a wheel scroll mounts here. Chrome animates a keyboard End over 5 to 17 scroll events toward the
   end it measured at the key (scroll-behavior does not govern it), and a mount on the way grew the document 1,100 to
   1,700 px under that animation, which then stopped 630 to 1,270 px short of the new end (26 of 112 presses; main 0 of
   107). So a passive wheel listener (it never cancels or delays the wheel; no key listener is involved) notes the time of
   the last wheel event, and the scroll event mounts only while that wheel's smooth scroll can still be running
   (O55FS_WHEEL_MS; Chrome 158: a real wheel tick scrolls for 165-190 ms and its last scroll event comes at most 275 ms
   after the last tick; a single long wheel needs its mount 11-31 ms after the wheel). FO-248P adds the step keys'
   window (below); every other scroll mounts as on main: the observer, after the frame. */
const o55fsFresh = new Set();
const o55fsMount = mountContinuousWorkspace;
mountContinuousWorkspace = function (id) {
  const was = root.querySelector(`[data-continuous-workspace-body="${cssEscape(id)}"]`);
  const cold = !!(was && was.dataset.workspaceMounted === 'false');
  const body = o55fsMount.apply(this, arguments);
  if (cold && body && body.dataset.workspaceMounted === 'true') {
    o55fsFresh.add(body);
    requestAnimationFrame(() => requestAnimationFrame(() => o55fsFresh.delete(body)));
  }
  return body;
};
/* the placeholders in the view, and with `ahead` (1 down, -1 up) those within one more view that way, in page order */
function o55fsMountNear(sc, ahead = 0) {
  if (!sc.querySelector('[data-continuous-workspace-body][data-workspace-mounted="false"]')) return 0;
  const r = sc.getBoundingClientRect(), h = ahead ? sc.clientHeight : 0;
  const view = { top: r.top - (ahead < 0 ? h : 0), bottom: r.bottom + (ahead > 0 ? h : 0) };
  let n = 0;
  for (let guard = 0; guard < 64; guard++) {
    const cold = [...sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]')]
      .find(b => !b.closest('details:not([open])') && o55fsInView(b.getBoundingClientRect(), view));
    if (!cold) break;
    const body = mountContinuousWorkspace(cold.dataset.continuousWorkspaceBody);
    if (!body || body.dataset.workspaceMounted === 'false') break;
    n++;
  }
  return n;
}
const O55FS_WHEEL_MS = 400;
let o55fsWheelAt = -Infinity;
root.addEventListener('wheel', () => { o55fsWheelAt = performance.now(); }, { capture: true, passive: true });
const o55fsWheeling = () => performance.now() - o55fsWheelAt <= O55FS_WHEEL_MS;
/* FO-248P (2026-11-28): End / Home (and Ctrl+End / Ctrl+Home) over a chapter with unmounted pages, or with sections
   content-visibility has never laid out (o55fsUnlaid, above), land in one step, as pm7-build accepted for FO-245
   (decision A, 2026-11-27): the pages at that edge are mounted and the document lands there at once, instead of Chrome's 250-800 ms smooth scroll across empty placeholders (main and FO-245 r6: 13-26 blank frames
   per End). Chrome 158 animates keyboard End whatever scroll-behavior says (forced auto: 4-7 scroll events over 480-850
   ms, as with smooth), so CSS cannot do this. No key is intercepted:
   - a passive key listener on window (bubble phase, after every widget's own handler; passive, so it cannot cancel the
     key) only notes an End or Home that no handler took (defaultPrevented) and that no text field holds;
   - the browser then decides what the key scrolls, exactly as on main: a tab list, a list box, the AI & Providers roster,
     the wallpaper picker or a text field keep the key, and the document does not move;
   - only when the browser itself starts scrolling #settings-document toward that edge is that scroll completed in one
     step, before that frame is drawn: in the scroll event, or in the frame's rAF (after the frame's scroll animations
     have ticked), whichever comes first. After a long frame Chrome's End animation can reach its end in one tick, and that
     frame would draw the placeholders there before the next scroll event (GTX 1070 Ti: 7 blank frames, 0 to 20,155 px);
   - the note is dropped by another key, a wheel, a pointer press, a scroll of any other scroller, or O55FS_EDGE_MS
     without the document moving, so nothing but that key's own scroll of the document is taken. */
const O55FS_EDGE_MS = 600;
/* A152 M3: newer input wins over a landing's last smooth pixel (o55fsEdgeLand): a wheel, pointer press or touch ends it
   where the page is now, and any key (the note below) drops its settle to the edge. Such input during the landing's
   hold starts from the landed edge: the arrival's restore (PLACE.correct) writes the page back to the top a few ms after
   the landing, and a wheel handled before the hold's next re-land otherwise started there (T3 sandbox, RTX 3090: 3 of 6
   immediate notches left the page at the top, where main ends the End less the wheel). */
let o55fsLandStep = null;   /* { sc, end, n }: a landing's smooth last pixel still running */
const o55fsLandInput = e => {
  const st = o55fsLandStep, held = o55fsEdgeHeld;
  if (!e.isTrusted) return;
  PLACE.endScroller = null;
  if (!st && !held) return;
  o55fsLandStep = null;
  const sc = root.querySelector('#settings-document');
  if (!sc) return;
  const edge = (held ? held.end : st.end) ? sc.scrollHeight - sc.clientHeight : 0;
  sc.scrollTo({ top: held && Math.abs(sc.scrollTop - edge) > 2 ? edge : sc.scrollTop, behavior: 'instant' });
};
window.addEventListener('wheel', o55fsLandInput, { capture: true, passive: true });
window.addEventListener('pointerdown', o55fsLandInput, { capture: true, passive: true });
window.addEventListener('touchstart', o55fsLandInput, { capture: true, passive: true });
for (const type of ['wheel', 'keydown', 'pointerdown', 'touchstart'])
  window.addEventListener(type, () => o55fsClearWheelJump(true), { capture: true, passive: true });
const O55FS_EDGE_TEXT = 'input:not([type="checkbox"]):not([type="radio"]):not([type="button"]):not([type="submit"]):not([type="reset"]):not([type="color"]):not([type="file"]):not([type="image"]):not([type="range"]), textarea, select, [contenteditable]:not([contenteditable="false"]), [role="textbox"], [role="searchbox"]';
let o55fsEdge = null;       /* { at, end, top }: the last End / Home left to the browser */
let o55fsEdgeHeld = null;   /* { end, n }: a landing kept for n more frames */
/* Held PageDown (R143 medium): each page edge showed its placeholder for a frame or more before the observer mounted
   it (main 3-17 frames per hold). While a PageDown, PageUp, Space or arrow key's scroll can still be running (the wheel
   gate's window), the scroll event mounts the placeholders in the view and within one more view in the key's direction
   before the frame. These keys move the document by a step from where it is, so growth below the view cannot shorten
   them, and End / Home end the window, so nothing is mounted under an End animation (R145). */
const O55FS_STEP_KEYS = { PageDown: 1, PageUp: -1, ' ': 1, Spacebar: 1, ArrowDown: 1, ArrowUp: -1 };
let o55fsStepAt = -Infinity, o55fsStepDir = 0;
const o55fsStepping = () => performance.now() - o55fsStepAt <= O55FS_WHEEL_MS;
const o55fsCold = sc => !!(sc && sc.querySelector('[data-continuous-workspace-body][data-workspace-mounted="false"]'));
/* a section of the document content-visibility has never laid out (outside a closed disclosure) */
const o55fsUnlaid = sc => {
  for (const s of o55fsUnseen) {
    if (!s.isConnected) { o55fsUnseen.delete(s); continue; }
    if (sc.contains(s) && !s.closest('details:not([open])')) return true;
  }
  return false;
};
window.addEventListener('keydown', e => {
  if (e.isTrusted) PLACE.endScroller = null;
  o55fsEdge = null; o55fsEdgeHeld = null; o55fsStepAt = -Infinity; o55fsLandStep = null;
  /* cheapest tests first: any other key (typing) returns before a style read */
  const step = Object.prototype.hasOwnProperty.call(O55FS_STEP_KEYS, e.key) && !e.ctrlKey;
  const edge = (e.key === 'End' || e.key === 'Home') && !e.shiftKey;
  if ((!step && !edge) || e.defaultPrevented || e.altKey || e.metaKey) return;
  const t = e.target;
  if (t && t.nodeType === 1 && (t.isContentEditable || t.closest(O55FS_EDGE_TEXT))) return;
  const sc = root.querySelector('#settings-document');
  /* End / Home while the chapter still has unmounted pages or sections never laid out; a step key while pages are unmounted */
  const cold = o55fsCold(sc);
  if (!sc || (step ? !cold : !(cold || o55fsUnlaid(sc))) || !o55fsInteractive()) return;
  if (step) { o55fsStepAt = performance.now(); o55fsStepDir = e.key === ' ' && e.shiftKey ? -1 : O55FS_STEP_KEYS[e.key]; return; }
  /* INTEG4 fix 1 (A152 M2) and fix 2 (R153): a key the take-over's rule gives to anything but the document (a focused or
     pressed roster row or background, a widget, a node outside the document, Ctrl on macOS) gets no note, so a pending
     wheel's movement of the document is never landed as the key's; nor is 'unknown' (R155: a press the page removed) */
  if (o55fsEdgeOwner(e, sc, e.key === 'End') !== 'doc') return;
  const k = o55fsEdge = { at: performance.now(), end: e.key === 'End', top: sc.scrollTop };
  const watch = () => { if (o55fsEdge !== k) return; const s = root.querySelector('#settings-document'); if (s) o55fsEdgeScroll(s); if (o55fsEdge === k) requestAnimationFrame(watch); };
  requestAnimationFrame(watch);
}, { passive: true });
/* FO-251 (2026-11-28; pm7-build chose the take-over on every platform): where the settings document is a composited
   scroller (macOS always; Windows and Linux where Chrome gives up LCD text, e.g. at 150 % display scaling), Chrome runs a
   keyboard End / Home as a compositor animation that an instant scrollTo does not cancel.
   Mac M3 trace: the take-over above lands at 19,261 px 42 ms after End, and the compositor's animation keeps drawing its
   own offsets (594 px at 45 ms, 1,662 at 57 ms, 12,750 at 78 ms) until it ends 175 ms after the key: 1 to 7 blank frames
   per End or Home. Nothing passive stopped it (FO251-REPORT: mounting the edge on the key, a fixed background, an overflow
   toggle, a smooth no-op scroll, a 30-frame hold all left 4 to 15 blank frames in half the cells); a GTX 1070 Ti forced to
   scroll the document on the compositor blanked the same way (18 of 18 cells). A page cannot tell which way Chrome
   scrolls it, so on every platform an End / Home (Ctrl+End / Ctrl+Home off macOS; on macOS also Cmd+Down / Cmd+Up, the
   MacBook's own keys for them) that reaches window unhandled, in the bubble phase after every widget's own handler, is
   cancelled before the compositor is told, and lands in one step as the take-over above does, when the browser would
   scroll the document with it (where Chrome scrolls by repainting this changes nothing visible: the take-over above
   already lands such a key in one step there):
   - a trusted key (a script's synthetic End has no default action on main) outside an IME composition;
   - no handler took it (defaultPrevented), no text field holds it, Settings takes input, and the chapter still has
     unmounted pages or sections never laid out (the note's own conditions); no Shift or Alt, no Ctrl on macOS (Ctrl+End
     does not scroll there) and no Meta elsewhere (the Windows key);
   - the key's scroller is the document: the focused node, or for a focus on the page's body the last node pressed, is
     inside the document, inside no widget that owns these keys, and below no inner scroller that would take the key
     (o55fsInnerTakes, Chrome's own rule: one that can still move that way or contains its overscroll; R144's roster);
   - the document is not already at that edge. */
const O55FS_MAC = /^Mac/.test(navigator.platform || '');
const O55FS_EDGE_OWN = '[role="tablist"], [role="tab"], [role="listbox"], [role="option"], [role="menu"], [role="menubar"], [role="menuitem"], [role="menuitemradio"], [role="menuitemcheckbox"], [role="grid"], [role="treegrid"], [role="tree"], [role="treeitem"], [role="slider"], [role="spinbutton"], input[type="range"], [aria-expanded="true"], .wpk-row';
/* INTEG4 fix 3 (R154 M1): the latest press anywhere at the window, Settings or not. Pressed only in Settings, a click on
   its text followed by one in the app header left the paragraph as the key's scroller, so End was taken and the document
   landed 19,179 px down (19,214 in the sandbox) where main leaves it still. A press outside the document now reads
   'other' through the same rule below. Only a trusted press is one: a script's synthetic press has no default action. */
let o55fsPressed = null;   /* the last node pressed at the window: Chrome's scroller for a key with focus on the body */
window.addEventListener('pointerdown', e => { if (e.isTrusted) o55fsPressed = e.target; }, { capture: true, passive: true });
/* INTEG4 fix 2 (R153): one rule for who an End / Home belongs to, read by this take-over and by FO-248P's note, so the
   two can never disagree. 'doc': the browser would scroll the settings document with it. 'other': a modifier that does
   not scroll it, a text field, a node outside the document, a widget that owns these keys or an inner scroller that
   takes the key (Chrome's own rule). 'unknown': focus on the body with no live press, which the take-over leaves alone
   and the note may still complete. R153 M1: the note read only the key's target, so after a press on the roster's
   background (focus on the body) it was armed while Chrome gave End to the roster, and a pending wheel's move of the
   document was landed as End's (RTX 3090: the document went 5,235 px down in 7 of 9 trials; main 120 px). */
function o55fsKeyOwner(e, sc, dir, own) {
  const t = e.target;
  if (t && t.nodeType === 1 && (t.isContentEditable || t.closest(O55FS_EDGE_TEXT))) return 'other';
  const from = !t || t === document.body || t === document.documentElement ? o55fsPressed : t;
  if (!(from instanceof Node) || !from.isConnected) return 'unknown';
  if (!sc.contains(from)) return 'other';
  const el = from instanceof Element ? from : from.parentElement;
  if ((el && el.closest(own)) || o55fsInnerTakes(from, sc, dir)) return 'other';
  return 'doc';
}
function o55fsEdgeOwner(e, sc, end) {
  if (e.shiftKey || e.altKey || (O55FS_MAC ? e.ctrlKey : e.metaKey)) return 'other';
  return o55fsKeyOwner(e, sc, end ? 1 : -1, O55FS_EDGE_OWN);
}
window.addEventListener('keydown', e => {
  if (!e.isTrusted || e.isComposing || e.defaultPrevented) return;
  /* e.metaKey is reached only on macOS (o55fsEdgeOwner declines it elsewhere): Cmd+Down / Cmd+Up */
  const end = e.metaKey ? e.key === 'ArrowDown' : e.key === 'End';
  if (!end && !(e.metaKey ? e.key === 'ArrowUp' : e.key === 'Home')) return;
  const sc = root.querySelector('#settings-document');
  if (!sc || !(o55fsCold(sc) || o55fsUnlaid(sc)) || !o55fsInteractive()) return;
  if (o55fsEdgeOwner(e, sc, end) !== 'doc') return;
  if (end) HEIGHTS.through(sc, Infinity);
  if (end ? sc.scrollTop >= sc.scrollHeight - sc.clientHeight - 1 : sc.scrollTop <= 0) return;
  e.preventDefault();
  /* the note's take-over, as if the document had started toward that edge: the landing and its three-frame hold */
  o55fsEdge = { at: performance.now(), end, top: sc.scrollTop + (end ? -1 : 1) };
  o55fsEdgeScroll(sc);
});
const O55FS_PAGE_STEP = 0.875, O55FS_PAGE_OVERLAP = O55FS_MAC ? 40 : Infinity, O55FS_LINE_STEP = 40;
const O55FS_STEP_OWN = {
  page: O55FS_EDGE_OWN + ', select, [role="combobox"]',
  space: O55FS_EDGE_OWN + ', button, summary, select, input, audio, video, [role="button"], [role="checkbox"], [role="switch"], [role="radio"], [role="combobox"]',
  line: O55FS_EDGE_OWN + ', select, audio, video, input[type="radio"], [role="radio"], [role="radiogroup"], [role="combobox"], [role="toolbar"]'
};
let o55fsStepBusy = false, o55fsStepDone = -Infinity;
function o55fsStepDrawn() {
  requestAnimationFrame(() => {
    const ch = new MessageChannel();
    ch.port1.onmessage = () => { o55fsStepBusy = false; o55fsStepDone = performance.now(); };
    ch.port2.postMessage(0);
  });
}
window.addEventListener('keydown', e => {
  if (!e.isTrusted || e.isComposing || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
  if (!Object.prototype.hasOwnProperty.call(O55FS_STEP_KEYS, e.key)) return;
  const space = e.key === ' ' || e.key === 'Spacebar', line = e.key === 'ArrowDown' || e.key === 'ArrowUp';
  if (e.shiftKey && !space) return;
  const sc = root.querySelector('#settings-document');
  const queued = e.repeat && (o55fsStepBusy || e.timeStamp < o55fsStepDone);
  if (!sc || (!queued && !o55fsCold(sc)) || !o55fsInteractive()) return;
  const dir = space && e.shiftKey ? -1 : O55FS_STEP_KEYS[e.key];
  if (o55fsKeyOwner(e, sc, dir, space ? O55FS_STEP_OWN.space : line ? O55FS_STEP_OWN.line : O55FS_STEP_OWN.page) !== 'doc') return;
  const top = sc.scrollTop + (queued ? 0 : HEIGHTS.through(sc, dir * sc.clientHeight)), max = sc.scrollHeight - sc.clientHeight;
  if (dir > 0 ? top >= max - 1 : top <= 0) return;
  e.preventDefault();
  if (queued) return;
  const cs = getComputedStyle(sc), view = sc.clientHeight - (parseFloat(cs.scrollPaddingTop) || 0) - (parseFloat(cs.scrollPaddingBottom) || 0);
  const by = line ? O55FS_LINE_STEP : Math.max(1, Math.floor(Math.max(view * O55FS_PAGE_STEP, view - O55FS_PAGE_OVERLAP)));
  o55fsStepBusy = true;
  sc.scrollTo({ top: Math.max(0, Math.min(max, top + dir * by)), behavior: 'instant' });
  o55fsMountNear(sc, dir); o55fsFillNear(sc); o55fsShowNear(sc);
  o55fsStepDrawn();
});
root.addEventListener('wheel', () => { o55fsEdge = null; o55fsEdgeHeld = null; o55fsStepAt = -Infinity; }, { capture: true, passive: true });
root.addEventListener('pointerdown', () => { o55fsEdge = null; o55fsEdgeHeld = null; o55fsStepAt = -Infinity; }, { capture: true, passive: true });
/* the pages at the edge, down to two screens of them (FO-245 r4's o55fsMountEnd) */
function o55fsMountEdge(sc, end) {
  const bodies = [...sc.querySelectorAll('[data-continuous-workspace-body]')];
  if (end) bodies.reverse();
  let h = 0;
  const need = 2 * (sc.clientHeight || window.innerHeight || 900);
  for (const b of bodies) {
    if (h >= need) break;
    const body = b.dataset.workspaceMounted === 'false' ? mountContinuousWorkspace(b.dataset.continuousWorkspaceBody) : b;
    const block = (body || b).closest('[data-workspace-block]') || body || b;
    h += block.offsetHeight || 0;
  }
}
function o55fsEdgeLand(sc, end) {
  if (end) HEIGHTS.through(sc, Infinity);
  o55fsMountEdge(sc, end);
  if (end) {
    sc.scrollTo({ top: sc.scrollHeight - sc.clientHeight, behavior: 'instant' });
    o55fsFillNear(sc); o55fsShowNear(sc); PLACE.sizeEndNow(sc);
  }
  /* INTEG4 fix 1 (A152 M3): the landing is the page's own scroll, and its last pixel a smooth one. Chrome's keyboard
     End/Home animation keeps running after an instant landing and dragged a wheel up made as the bottom appeared back
     to the bottom (RTX 3090: 6 of 6 view-scale wheels and 6 of 6 120 px notches lost). A programmatic smooth scroll
     replaces it (the same reversals: 6 of 6 and 6 of 6 kept). That 1 px step is ended where the reader put the page by
     their next wheel, pointer press or touch (o55fsLandInput), or put exactly at the edge after four frames. */
  const edge = end ? sc.scrollHeight - sc.clientHeight : 0;
  PLACE.endScroller = end ? sc : null;
  sc.scrollTo({ top: end ? edge - 1 : 1, behavior: 'instant' });
  sc.scrollTo({ top: edge, behavior: 'smooth' });
  const step = o55fsLandStep = { sc, end, n: 0 };
  const settle = () => {
    if (o55fsLandStep !== step) return;
    if (++step.n < 4) { requestAnimationFrame(settle); return; }
    o55fsLandStep = null;
    sc.scrollTo({ top: end ? sc.scrollHeight - sc.clientHeight : 0, behavior: 'instant' });
  };
  requestAnimationFrame(settle);
  /* the landing's lists and freshly mounted sections are shown before this frame is drawn (from rAF too) */
  o55fsFillNear(sc); o55fsShowNear(sc);
}
/* the browser's own scroll of the document toward the noted edge, completed in one step */
function o55fsEdgeScroll(sc) {
  const k = o55fsEdge;
  if (!k) return false;
  if (performance.now() - k.at > O55FS_EDGE_MS) { o55fsEdge = null; return false; }
  const moved = sc.scrollTop - k.top;
  if (k.end ? moved <= 0 : moved >= 0) return false;
  o55fsEdge = null;
  o55fsEdgeLand(sc, k.end);
  /* An arrival's own restore puts the page back where it lands for two more frames (pm4's afterRender writes scrollTop
     now, in the next frame and in the one after), so an End pressed right after a chapter's click ended at the top
     (3 of 8 GTX cells). The landing is kept for three frames: a write that moves the page off the edge in them is
     undone before that frame is drawn. Another key, a wheel or a pointer press ends the hold. */
  const held = o55fsEdgeHeld = { end: k.end, n: 3 };
  const keep = () => {
    if (o55fsEdgeHeld !== held) return;
    const s = root.querySelector('#settings-document');
    if (s && Math.abs(s.scrollTop - (held.end ? s.scrollHeight - s.clientHeight : 0)) > 2) o55fsEdgeLand(s, held.end);
    if (--held.n > 0) requestAnimationFrame(keep); else o55fsEdgeHeld = null;
  };
  requestAnimationFrame(keep);
  return true;
}
const o55fsScrollTops = new WeakMap();
const o55fsJumpedSinceLastScroll = sc => Math.abs(sc.scrollTop - (o55fsScrollTops.get(sc) || 0)) >= sc.clientHeight * O55FS_JUMP;
function o55fsFillAndShowInView(sc) {
  for (let round = 0; round < 4; round++) {
    const filled = o55fsFillNear(sc, 0, true), shown = o55fsShowNear(sc);
    if (!filled && !shown) return;
  }
}
const o55fsHiddenBlocks = (sc, view) => [...sc.querySelectorAll('.section-block.will-reveal')].filter(s => o55fsOpen(s) && o55fsInView(s.getBoundingClientRect(), view));
function o55fsRevealBlocks(blocks) { for (const s of blocks) { s.classList.remove('will-reveal'); s.classList.add('is-revealed', 'pm51-instant'); } }
function o55fsRevealInView(sc) { o55fsRevealBlocks(o55fsHiddenBlocks(sc, sc.getBoundingClientRect())); }
function o55fsJumpPlan(sc) {
  const view = sc.getBoundingClientRect(), zoom = o55pZoom(), unjudged = o55fsUnjudged(sc), fills = [], adds = [], shows = [];
  for (const sec of sc.querySelectorAll('[data-section-id]')) {
    const id = sec.dataset.sectionId, p = o55fs.pending.get(id), hidden = o55fsSkipped.has(sec) || unjudged.includes(sec);
    if ((!p && !hidden) || !o55fsOpen(sec)) continue;
    const box = sec.getBoundingClientRect();
    if (!o55fsInView(box, view)) continue;
    if (hidden) shows.push(sec);
    if (!p) continue;
    const r = p.rest, held = o55fsHeld(p), count = o55fsRows(p.section), to = o55fsRowsTo(p, box.top, view.bottom);
    if (r && (hidden || o55fsHeadInView(r, view))) { fills.push([id, null]); continue; }
    if (r) { const more = to - count + o55fsRowsLeft(r); if (more > 0) adds.push([id, r, more]); continue; }
    const from = held ? HEIGHTS.rowAt(held.rows, (view.top - box.top) / zoom - held.listTop) : 0;
    if (to > from) fills.push([id, { from, to }]);
  }
  return { fills, adds, shows, reveals: o55fsHiddenBlocks(sc, view) };
}
function o55fsDraw({ fills = [], adds = [], shows = [], reveals = [] }) {
  for (const [id, span] of fills) o55fsFill(id, span);
  for (const [id, r, n] of adds) o55fsAddRows(id, r, n);
  shows.forEach(o55fsShowNow);
  o55fsShowFor(shows);
  o55fsRevealBlocks(reveals);
}
const o55fsJumpFill = sc => o55fsDraw(o55fsJumpPlan(sc));
function o55fsJumpMissed(sc) {
  const view = sc.getBoundingClientRect(), seen = n => o55fsOpen(n) && o55fsInView(n.getBoundingClientRect(), view);
  if ([...o55fsSkipped].some(s => sc.contains(s) && seen(s)) || o55fsUnjudged(sc).some(seen) || o55fsHiddenBlocks(sc, view).length) return true;
  return [...sc.querySelectorAll('[data-section-id]')].some(sec => {
    const p = o55fs.pending.get(sec.dataset.sectionId), r = p && p.rest;
    if (!p || !seen(sec)) return false;
    if (!r) return [...sec.querySelectorAll(`:scope > .setting-list[${O55FS_ATTR}]`)].some(seen);
    return r.list.isConnected && (o55fsHeadInView(r, view) || (o55fsHasRows(r.nodes) && seen(r.list) && o55fsRowsEnd(r) < view.bottom));
  });
}
root.addEventListener('scroll', e => {
  const sc = e.target;
  if (sc.id !== 'settings-document') { o55fsEdge = null; return; }
  const own = o55fsTakeWheelJump(sc);
  o55fsEdgeScroll(sc);
  const jumped = o55fsJumpedSinceLastScroll(sc);
  if (own || o55fsWheeling()) o55fsMountNear(sc);
  else if (o55fsStepping()) o55fsMountNear(sc, o55fsStepDir);
  if (own && o55fsHoldAfterLayout(own)) {
    o55fsScrollTops.set(sc, sc.scrollTop);
    o55fsJumpFill(sc);
    o55fsFillNearAfterFrame(sc, own);
    return;
  }
  if (own || jumped) {
    o55fsFillAndShowInView(sc);
    o55fsRevealInView(sc);
    o55fsFillNearAfterFrame(sc, own);
  }
  else { o55fsFillNear(sc); o55fsShowNear(sc); }
  o55fsScrollTops.set(sc, sc.scrollTop);
}, true);
/* FO-250: the show and mount above run in the scroll event, before the main thread's frame, which only helps when that
   frame is the first to draw the new position. Where the settings document is a composited scroller (macOS always,
   since it has no LCD text to keep; Windows and Linux only where Chrome gives that up), the compositor applies a
   wheel's delta itself and draws the new position from the last committed paint one or two frames before the main
   thread's frame reaches it, so a long wheel showed the destination's ground there (Mac M3: 5 of 8 R93 #4 flings, 1 or
   2 frames, in a trace the two draws come after the compositor's 4,894 px scroll delta and before the activation of
   the frame that ran the scroll event; a GTX 1070 Ti, where the document scrolls by repainting, drew none until that
   frame, and 9 to 16 when the document was forced to composite). Half a view is enough right after an arrival: the
   paint ends at the first view (FO-196), and a 456 px wheel showed a blank quarter. So a wheel that would move the
   document by half its view or more is scrolled by the main thread here, in one step, as the browser's own jump: a
   scroll the main thread makes reaches the screen only with the frame that paints it. The document already sends
   every wheel to the main thread first (the horizontal-strip wheel, passive: false), so this adds no wait; it runs
   after that listener (on window, bubbling) and leaves alone what it handled, zoom, horizontal and line or page
   wheels, wheels the browser no longer lets a page cancel (the rest of a trackpad gesture), a scroller inside the
   document that can still take the wheel or contains its overscroll, and a document already at that end. It acts only
   on one wheel event of that size: a fast spin of a real wheel reaches the page as a small cancelable first tick and
   larger steps it cannot cancel, which still go to the compositor (R149 H1, open). */
const O55FS_JUMP = 0.5;   /* of the document's view */
/* R149 M1: a scroller inside the document with overscroll containment (the AI & Providers and Memory rosters) keeps a
   wheel at its end too: the browser never hands it on to the document, so neither does this. */
function o55fsInnerTakes(target, sc, dy) {
  for (let n = target instanceof Element ? target : target && target.parentElement; n && n !== sc; n = n.parentElement) {
    const cs = getComputedStyle(n);
    if (!/^(auto|scroll|overlay)$/.test(cs.overflowY)) continue;
    /* INTEG4 fix 1 (A152 M1): containment before range: a contained scroller keeps the wheel even when it has nothing
       to scroll (a roster filtered to one row or none); main leaves the document still there */
    if ((cs.overscrollBehaviorY || cs.overscrollBehavior || 'auto').split(' ')[0] !== 'auto') return true;
    if (n.scrollHeight <= n.clientHeight + 1) continue;
    if (dy > 0 ? n.scrollTop + n.clientHeight < n.scrollHeight - 1 : n.scrollTop > 0) return true;
  }
  return false;
}
window.addEventListener('wheel', e => {
  if (!e.cancelable || e.defaultPrevented || e.ctrlKey || e.shiftKey || e.deltaMode !== 0 || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
  const sc = root.querySelector('#settings-document');
  if (!sc || !(e.target instanceof Node) || !sc.contains(e.target) || Math.abs(e.deltaY) < sc.clientHeight * O55FS_JUMP) return;
  if (o55fsInnerTakes(e.target, sc, e.deltaY)) return;
  const top = sc.scrollTop + HEIGHTS.through(sc, e.deltaY), to = Math.max(0, Math.min(sc.scrollHeight - sc.clientHeight, top + e.deltaY));
  if (Math.abs(to - top) < 1) return;
  e.preventDefault();
  sc.scrollTo({ top: to, behavior: 'instant' });
  const landed = sc.scrollTop;
  if (Math.abs(landed - top) >= 1) o55fsWheelJump = { sc, top: landed, consumed: false, held: false };
}, { passive: false });
/* These global keys belong to Settings only while its panel can receive input. Onboarding leaves the active class
   in place beneath its inert app; modal dialogs can cover Settings without changing either (R97 P1). */
function o55fsInteractive() {
  const panel = document.getElementById('panel-settings');
  if (!panel || !panel.classList.contains('active') || panel.closest('[inert], [hidden], [aria-hidden="true"]')) return false;
  if (document.documentElement.hasAttribute('data-o55-open') || document.getElementById('o55-open-scrim')) return false;
  if (!panel.getClientRects().length || getComputedStyle(panel).visibility !== 'visible') return false;
  return ![...document.querySelectorAll('[aria-modal="true"], dialog[open]')].some(d =>
    !d.closest('[hidden], [inert], [aria-hidden="true"]') && d.getClientRects().length && getComputedStyle(d).visibility === 'visible');
}
document.addEventListener('keydown', e => {
  const find = (e.ctrlKey || e.metaKey) && (e.key === 'f' || e.key === 'F');
  const next = e.key === 'F3' && !e.ctrlKey && !e.metaKey && !e.altKey;
  /* The native document selection must see every row before Copy (R106 P1). Editing controls keep their own
     Select All, including inherited/plaintext-only contenteditable and an editor's focusable descendants. */
  const editing = e.target && (e.target.isContentEditable || e.target.closest && e.target.closest('input, textarea, select, [contenteditable]:not([contenteditable="false"]), [role="textbox"], .cm-editor, .monaco-editor, .ace_editor, .CodeMirror'));
  const selectAll = (e.ctrlKey || e.metaKey) && !e.altKey && (e.key === 'a' || e.key === 'A') && !editing;
  if (o55fs.pending.size && (find || next || selectAll) && o55fsInteractive()) o55fsFillTo(null);
}, true);
/* Tab and Shift+Tab (F's L1, 2026-11-17): the browser picks the next control among those that exist, so focus put back
   without scrolling next to an unfilled section (a redraw's or a dialog's focus restore) would pass over it. Every
   pending section is filled before the key's default action, from any control, inputs too (Tab leaves an input), and
   from no control at all (the starting point of a click on text can sit anywhere). On window, so it runs first.
   Only the active Settings view participates: a Tab in Usage must not build its hidden chapter (R93 #8). */
window.addEventListener('keydown', e => { if (e.key === 'Tab' && o55fs.pending.size && !e.ctrlKey && !e.metaKey && !e.altKey && o55fsInteractive()) o55fsFillTo(null); }, true);
window.addEventListener('beforeprint', o55fsFillAll);
