const HEIGHTS = PM51.heights = { pages: new Map(), standing: new Map(), begun: new Map(), measuring: false, entering: false, visit: -1, size: '', view: 0, look: '', version: 0, text: '', near: null, passed: null, job: null, going: null };
PM51.rowOwners = {};

const o55hBody = workspace => root.querySelector(`[data-continuous-workspace-body="${cssEscape(workspace.id)}"]`);
const o55hDomain = workspace => D.domains.find(domain => domain.workspaces.some(w => w.id === workspace.id));
const O55H_PASSING = /^data-(pm-page-transition|pm-still|pm-switch|pm-switch-layer|lg-inactive|lg-tbmenu|lg-frost|lg-wall-hold|ab-.+)$/;
const o55hAttributes = node => node.getAttributeNames().filter(name => !O55H_PASSING.test(name)).map(name => name + '=' + node.getAttribute(name)).join(' ');
const o55hFontsComing = () => !!document.fonts && document.fonts.status === 'loading';
const o55hLook = () => [HEIGHTS.size, document.fonts && document.fonts.size, o55ScaleKey, o55hAttributes(document.documentElement), o55hAttributes(document.body)].join('|');
const o55hPlain = html => html.replace(/ data-callback="[^"]*"/g, '');
function o55hSign(texts) {
  let a = 5381, b = 52711, length = 0;
  for (const text of texts) {
    length += text.length;
    for (let i = 0; i < text.length; i++) { const c = text.charCodeAt(i); a = Math.imul(a, 33) ^ c; b = Math.imul(b, 31) + c | 0; }
  }
  return [length, a, b].join(':');
}
const o55hOwned = ids => ids.map(id => PM51.rowOwners[id]().outerHTML).join('');
function o55hText() {
  const { home, domain, workspace, activeSection, detailSetting, railOpen, resourceRosterOpen, ...content } = state;
  return JSON.stringify([content, transferTarget]);
}
function o55hContent() {
  const text = o55hText();
  if (text !== HEIGHTS.text) { HEIGHTS.text = text; HEIGHTS.version++; }
  return HEIGHTS.version;
}

const o55hNow = () => ({ look: o55hLook(), content: o55hContent() });
const o55hStands = (held, now) => !!held && held.look === now.look && held.content === now.content;
const o55hTask = fn => { const channel = new MessageChannel(); channel.port1.onmessage = fn; channel.port2.postMessage(0); };

function o55hDraw(workspace) {
  const mode = o55cMode;
  HEIGHTS.measuring = true; o55cMode = 'measure';
  try {
    const html = renderContinuousWorkspaceBody(workspace, o55hDomain(workspace));
    for (const [, id] of html.matchAll(/ data-callback="([^"]*)"/g)) actionCallbacks.delete(id);
    return html;
  } finally { HEIGHTS.measuring = false; o55cMode = mode; HEIGHTS.text = o55hText(); }
}
function o55hCopy(workspace, html, owned) {
  const copy = document.createElement('div');
  copy.className = 'document-layout';
  copy.style.cssText = 'position:absolute;inset:0;height:auto;visibility:hidden;contain:strict;pointer-events:none';
  copy.innerHTML = `<aside class="page-index"></aside><div class="document-main"><div class="document-toolbar"></div><div class="document-scroll"><main class="domain-document"><section class="workspace-block ${workspace.type === 'settings' ? '' : 'is-full-bleed'}"><div class="workspace-block-body">${html}</div></section></main></div></div>`;
  for (const id of owned) copy.querySelector('#' + cssEscape(id)).replaceWith(PM51.rowOwners[id]());
  for (const section of copy.querySelectorAll('.workspace-block-body > .settings-section')) section.style.contentVisibility = 'visible';
  copy.querySelectorAll('.manager-page').forEach(page => page.classList.toggle('has-manager-tabs', !!page.querySelector(':scope > .manager-tabs')));
  return copy;
}
function o55hRows(boxes, top, px) {
  const at = [];
  let end = null;
  for (const box of boxes) {
    at.push(box.width || box.height ? px(box.top - top) : end);
    if (box.width || box.height) end = px(box.bottom - top);
  }
  const first = at.find(y => y !== null) ?? 0;
  return [...at, end].map(y => y ?? first);
}
function o55hSection(section, px) {
  const box = section.getBoundingClientRect(), style = getComputedStyle(section), list = section.querySelector(':scope > .setting-list'), held = list && list.getBoundingClientRect();
  const frame = ['paddingTop', 'paddingBottom', 'borderTopWidth', 'borderBottomWidth'].reduce((sum, name) => sum + (parseFloat(style[name]) || 0), 0);
  return { height: px(box.height), inner: px(box.height) - frame, list: list ? px(held.height) : 0, listTop: list ? px(held.top - box.top) : 0, rows: list ? o55hRows([...list.children].map(row => row.getBoundingClientRect()), held.top, px) : [0] };
}
const O55H_NODES = 120, O55H_LIST = '[data-section-id] > .setting-list';
const o55hNodes = node => node.querySelectorAll('*').length + 1;
const o55hParts = node => node.children.length && (o55hNodes(node) > O55H_NODES || node.matches(O55H_LIST)) ? [...node.children].flatMap(o55hParts) : [node];
function o55hShares(body) {
  const shares = [];
  let room = 0;
  for (const part of o55hParts(body)) {
    const nodes = o55hNodes(part);
    if (nodes > room) { shares.push([]); room = O55H_NODES; }
    shares.at(-1).push(part);
    room -= nodes;
  }
  return shares;
}
function o55hSize(part, zoom) {
  const { width, height } = part.getBoundingClientRect(), style = getComputedStyle(part);
  const inner = (outer, edges) => edges.reduce((left, edge) => left - (parseFloat(style['padding' + edge]) || 0) - (parseFloat(style['border' + edge + 'Width']) || 0), (outer + 1 / 256) / zoom);
  const wide = inner(width, ['Left', 'Right']), tall = inner(height, ['Top', 'Bottom']), least = style.boxSizing === 'border-box' ? inner(height, []) : tall;
  return { width, height, open: part.matches(O55H_LIST), inline: style.display.startsWith('inline'), inner: `${Math.max(0, wide)}px ${Math.max(0, tall)}px`, least: `${Math.max(0, least)}px` };
}
function o55hShow(node, { live, sizes, held, open }) {
  const known = sizes.get(node), whole = live.includes(node) || known && known.inline;
  if (whole || live.some(part => node.contains(part)) || known && known.open) {
    node.style.contentVisibility = 'visible';
    if (whole) return;
    [...node.children].forEach(child => o55hShow(child, { live, sizes, held, open }));
    open.push(node);
    return;
  }
  node.style.contentVisibility = 'hidden';
  node.style.containIntrinsicSize = known ? known.inner : '0px';
  if (!known) return;
  node.style.minHeight = known.least;
  held.push(node);
}
function o55hMeasure({ copy, body, sizes }, live) {
  const zoom = o55pZoom(), px = v => Math.round(v / zoom * 64) / 64, held = [], open = [], done = [...live];
  o55hShow(body, { live, sizes, held, open });
  for (const node of open) if (!sizes.has(node) && [...node.children].every(child => sizes.has(child) || done.includes(child))) done.push(node);
  root.querySelector('#workspace-stage').append(copy);
  try {
    const sections = [...body.querySelectorAll('[data-section-id]')].filter(section => (done.includes(section) || live.some(part => part.contains(section)))
      && !section.parentElement.closest('[data-section-id]') && !section.closest('details:not([open])') && section.getBoundingClientRect().height);
    const read = sections.map(section => [section.dataset.sectionId, o55hSection(section, px)]), stand = [body, ...open.flatMap(node => [...node.children])], boxes = () => stand.map(node => node.getBoundingClientRect());
    const height = px(body.getBoundingClientRect().height), same = (box, was, sides) => sides.every(side => Math.abs(box[side] - was[side]) < 1 / 128);
    const fits = held.every(node => same(node.getBoundingClientRect(), sizes.get(node), ['width', 'height']));
    if (!fits || done.includes(body)) return { height, read, fits };
    const before = boxes();
    for (let next = done; next.length;) {
      for (const node of next) sizes.set(node, o55hSize(node, zoom));
      const closed = next.filter(node => !sizes.get(node).inline);
      for (const node of closed) node.style.contain = 'layout';
      const loose = closed.filter(node => !same(node.getBoundingClientRect(), sizes.get(node), ['height']));
      for (const node of loose) { sizes.get(node).open = true; node.style.contain = ''; }
      next = loose.flatMap(node => [...node.children]).filter(child => !sizes.has(child));
    }
    return { height, read, fits: boxes().every((box, n) => same(box, before[n], ['top', 'left', 'width', 'height'])) };
  } finally { copy.remove(); }
}
function o55hStart(workspace, now) {
  const html = o55hDraw(workspace), owned = Object.keys(PM51.rowOwners).filter(id => html.includes(`id="${id}"`));
  const work = { workspace, ...now, html, owned, rows: o55hOwned(owned), sign: o55hSign([o55hPlain(html)]), early: o55ThemeNumbersPending, parted: true }, held = HEIGHTS.pages.get(workspace.id);
  return held && held.look === work.look && held.sign === work.sign && held.rows === work.rows ? { ...work, held } : work;
}
function o55hBegin(workspace, now) {
  const begun = HEIGHTS.begun.get(workspace.id), work = o55hStands(begun, now) ? begun : o55hStart(workspace, now);
  HEIGHTS.begun.set(workspace.id, work);
  return work;
}
const o55hDone = work => !!(work.held || work.copy && !work.left.length);
function o55hForward(work, most = 1) {
  if (!work.copy) {
    const copy = o55hCopy(work.workspace, work.html, work.owned), body = copy.querySelector('.workspace-block-body');
    Object.assign(work, { copy, body, left: work.parted ? o55hShares(body) : [[body]], sizes: new Map(), read: new Map() });
    return;
  }
  const { height, read, fits } = o55hMeasure(work, work.sizes.size || most < work.left.length ? work.left.slice(0, most).flat() : [work.body]);
  work.early = work.early || o55hFontsComing();
  if (!fits) { work.parted = false; work.copy = null; return; }
  work.height = height;
  work.left = work.left.slice(most);
  for (const [id, section] of read) work.read.set(id, section);
}
function o55hKeep({ workspace, look, content, owned, rows, sign, early, held, body, height, read }) {
  const sections = held ? held.sections : new Map([...body.querySelectorAll('[data-section-id]')].map(node => node.dataset.sectionId).filter(id => read.has(id)).map(id => [id, read.get(id)]));
  const page = held ? { ...held, content } : { look, content, owned, rows, sign, early, height, last: [...sections.values()].at(-1)?.height ?? height, sections };
  HEIGHTS.begun.delete(workspace.id);
  HEIGHTS.pages.set(workspace.id, page);
  return page;
}
const o55hReady = (workspace, now, arriving = false) => {
  const page = HEIGHTS.pages.get(workspace.id);
  if (arriving && page && page.look === now.look && page.content !== now.content) {
    const work = o55hBegin(workspace, now);
    return work.held ? o55hKeep(work) : null;
  }
  return o55hStands(page, now) && page.rows === o55hOwned(page.owned) ? page : null;
};
function o55hPiece(workspace, now, most) {
  const ready = o55hReady(workspace, now), going = HEIGHTS.begun.has(workspace.id), work = ready || o55hBegin(workspace, now);
  if (ready) return ready;
  if (going && !o55hDone(work)) o55hForward(work, most);
  return o55hDone(work) ? o55hKeep(work) : null;
}
HEIGHTS.learn = (workspace, now) => {
  let page;
  while (!(page = o55hPiece(workspace, now, Infinity)));
  return page;
};

const o55hWaiting = () => HEIGHTS.size ? getDomain().workspaces.filter(workspace => !HEIGHTS.standing.has(workspace.id) && o55hBody(workspace)) : [];
const o55hStanding = (arriving = false) => {
  const now = o55hNow();
  HEIGHTS.look = now.look;
  return new Map(getDomain().workspaces.map(workspace => [workspace.id, o55hReady(workspace, now, arriving)]).filter(([, page]) => page));
};
HEIGHTS.known = workspace => {
  if (o55cMode === 'arrival' && HEIGHTS.visit !== o55fs.seq) {
    HEIGHTS.visit = o55fs.seq; HEIGHTS.entering = true; HEIGHTS.going = null;
    HEIGHTS.standing = o55hStanding(true);
    if (HEIGHTS.job) HEIGHTS.job.cancel();
    HEIGHTS.job = null;
    HEIGHTS.owe();
  }
  const page = HEIGHTS.standing.get(workspace.id);
  if (!page) HEIGHTS.owe();
  return page || null;
};
HEIGHTS.check = () => {
  if (!HEIGHTS.size || o55hLook() === HEIGHTS.look) return;
  HEIGHTS.standing = o55hStanding();
  HEIGHTS.go();
};
HEIGHTS.section = (section, workspace) => {
  if (HEIGHTS.measuring || !workspace || workspace.type !== 'settings' || workspace.virtualAllSettings) return null;
  const page = HEIGHTS.known(workspace);
  return page && page.sections.get(section.id) || null;
};
HEIGHTS.standIn = () => HEIGHTS.measuring ? 0 : HEIGHTS.view || window.innerHeight;
const o55hView = tall => { HEIGHTS.view = root.querySelector('#settings-document')?.clientHeight || tall; };
HEIGHTS.typical = () => {
  const held = [...HEIGHTS.pages.values()].flatMap(page => [...page.sections.values()]).filter(section => section.list), sum = read => held.reduce((all, section) => all + read(section), 0);
  return held.length ? { row: sum(section => section.list) / sum(section => section.rows.length - 1), frame: sum(section => section.height - section.list) / held.length } : null;
};
HEIGHTS.rowAt = (rows, y) => {
  let low = 0, high = rows.length - 1;
  while (low < high) { const middle = (low + high + 1) >> 1; if (rows[middle] <= y) low = middle; else high = middle - 1; }
  return low;
};

const o55hReading = () => PLACE.mode === 'user' && !pendingScroll && !o55Landing && !HEIGHTS.going && !o55fsEdge && !o55fsEdgeHeld && !o55fsLandStep;
HEIGHTS.place = (learned, crossing) => {
  if (!learned.length) return 0;
  const sc = crossing || (o55hReading() && root.querySelector('#settings-document'));
  const mark = crossing ? o55hMark(sc, sc.getBoundingClientRect().top) : sc && o55pPick(sc);
  const from = mark && mark.getBoundingClientRect().top, drawn = [];
  for (const [workspace, page] of learned) {
    const body = o55hBody(workspace);
    HEIGHTS.standing.set(workspace.id, page);
    if (body.dataset.workspaceMounted === 'false') { body.style.minHeight = page.height + 'px'; continue; }
    for (const section of body.querySelectorAll(':scope > .settings-section[data-section-id]')) {
      o55fsSize(section, page.sections.get(section.dataset.sectionId));
      drawn.push(section);
    }
  }
  drawn.forEach(o55fsShowNow);
  o55fsShowFor(drawn);
  PLACE.sizeEnd();
  if (!mark) return 0;
  const shift = (mark.getBoundingClientRect().top - from) / o55pZoom();
  if (crossing) return shift;
  if (shift) o55pWrite(sc, sc.scrollTop + shift);
};
HEIGHTS.owe = () => {
  if (HEIGHTS.job) return;
  const job = HEIGHTS.job = { cancel: () => { job.gone = true; } };
  requestAnimationFrame(() => o55hTask(() => { if (!job.gone) { HEIGHTS.entering = false; HEIGHTS.job = null; o55hView(HEIGHTS.view); HEIGHTS.go(); } }));
};
const O55H_OPEN = [200], O55H_AHEAD = [1000, { quiet: 300 }];
HEIGHTS.go = () => {
  if (HEIGHTS.job || document.readyState === 'loading') return;
  HEIGHTS.job = PM_BUSY.idle(HEIGHTS.step, ...(o55hWaiting().length ? O55H_OPEN : O55H_AHEAD));
};
const o55hNext = now => {
  const waiting = o55hWaiting(), pages = getDomain().workspaces, open = pages.findIndex(workspace => workspace.id === state.workspace);
  if (waiting.length) return waiting.find(workspace => pages.indexOf(workspace) >= open) || waiting[0];
  const here = D.domains.indexOf(getDomain()), away = domain => domain.id === HEIGHTS.near ? 0 : Math.abs(D.domains.indexOf(domain) - here);
  return [...D.domains].sort((a, b) => away(a) - away(b)).flatMap(domain => domain.workspaces).find(workspace => !o55hStands(HEIGHTS.pages.get(workspace.id), now));
};
HEIGHTS.step = () => {
  HEIGHTS.job = null;
  if (!HEIGHTS.size || document.hidden || o55hFontsComing() || o55fs.idleJob || HEIGHTS.going) return;
  if (!o55ThemeNumbersReady()) return;
  const now = o55hNow(), next = o55hNext(now);
  for (const [id, work] of HEIGHTS.begun) if (!o55hStands(work, now)) HEIGHTS.begun.delete(id);
  if (!next) {
    const state = now.content + '|' + now.look;
    if (HEIGHTS.passed !== state) { HEIGHTS.passed = state; window.dispatchEvent(new Event('pm-settings-heights-ready')); }
    return;
  }
  const page = o55hPiece(next, now);
  if (page && HEIGHTS.standing.get(next.id)?.sections !== page.sections && o55hBody(next)) HEIGHTS.place([[next, page]]);
  HEIGHTS.go();
};
HEIGHTS.ask = sectionId => {
  const waiting = HEIGHTS.entering ? [] : o55hWaiting(), pages = getDomain().workspaces, now = waiting.length && o55hNow();
  const last = pages.findIndex(workspace => (workspace.sections || []).some(section => section.id === sectionId));
  HEIGHTS.place(waiting.filter(workspace => last < 0 || pages.indexOf(workspace) <= last).map(workspace => [workspace, HEIGHTS.learn(workspace, now)]));
};
const o55hMark = (sc, top) => [...sc.querySelectorAll('.workspace-separator, [data-section-id], .setting-row')].find(node => { const box = node.getBoundingClientRect(); return box.height && box.top >= top; }) || sc.querySelector('.settings-end-space');
function o55hWay(sc, by) {
  const waiting = o55hWaiting();
  if (!waiting.length) return [];
  const zoom = o55pZoom(), view = sc.getBoundingClientRect(), end = by === Infinity, boxes = waiting.map(workspace => [workspace, o55hBody(workspace).getBoundingClientRect()]);
  const foot = end ? sc.querySelector('.settings-end-space').getBoundingClientRect().top : view.top;
  return by > 0 && !end ? boxes.filter(([, box]) => box.bottom >= view.top).map(([workspace, box]) => [workspace, (box.top - view.bottom) / zoom, box.height / zoom])
    : boxes.filter(([, box]) => end || box.top < foot).map(([workspace, box]) => [workspace, (foot - box.bottom) / zoom, box.height / zoom]).reverse();
}
HEIGHTS.edge = sc => 2 * (sc.clientHeight || window.innerHeight || 900);
function o55hCross(sc, way, by, learn) {
  const learned = [], far = by === Infinity ? HEIGHTS.edge(sc) : Math.abs(by);
  let grown = 0;
  for (const [workspace, away, height] of way) {
    if (away + grown > far) break;
    const page = learn(workspace);
    if (!page) return null;
    learned.push([workspace, page]);
    grown += page.height - height;
  }
  return learned;
}
HEIGHTS.through = (sc, by) => {
  const way = o55hWay(sc, by);
  if (!way.length) return 0;
  const now = o55hNow();
  return HEIGHTS.place(o55hCross(sc, way, by, workspace => HEIGHTS.learn(workspace, now)), sc);
};
HEIGHTS.reach = (sc, by, land) => {
  const way = o55hWay(sc, by), now = o55hNow();
  if (o55hCross(sc, way, by, workspace => o55hReady(workspace, now))) return false;
  o55hUrgent(o55hGoOn, HEIGHTS.going = { sc, by, land, way, ...now, pages: new Map() });
  return true;
};
const O55H_TASK = 80, O55H_SHARES = 12;
const o55hUrgent = (fn, going) => window.scheduler && window.scheduler.postTask ? window.scheduler.postTask(() => fn(going), { priority: 'user-blocking' }) : o55hTask(() => fn(going));
function o55hGoOn(going) {
  if (HEIGHTS.going !== going) return;
  const until = performance.now() + O55H_TASK, late = () => performance.now() >= until, now = o55hNow();
  if (!o55hStands(going, now)) return HEIGHTS.land();
  let measured = false;
  const known = o55hCross(going.sc, going.way, going.by, workspace => {
    while (!going.pages.get(workspace) && !late()) { measured = true; going.pages.set(workspace, o55hPiece(workspace, now, O55H_SHARES)); }
    return going.pages.get(workspace);
  });
  if (known && !measured) HEIGHTS.land(); else o55hUrgent(o55hGoOn, going);
}
HEIGHTS.land = () => {
  const going = HEIGHTS.going;
  if (!going) return;
  HEIGHTS.going = null;
  if (going.sc === root.querySelector('#settings-document')) going.land(going.by);
  HEIGHTS.go();
};
for (const type of ['wheel', 'keydown', 'pointerdown', 'touchstart']) window.addEventListener(type, e => {
  if (e.isTrusted && !(HEIGHTS.going && e.deltaY * HEIGHTS.going.by > 0)) HEIGHTS.land();
}, { capture: true, passive: true });
const o55hMount = mountContinuousWorkspace;
mountContinuousWorkspace = function (id) {
  const workspace = HEIGHTS.entering ? null : o55hWaiting().find(page => page.id === id);
  if (workspace && o55hBody(workspace).dataset.workspaceMounted === 'false') HEIGHTS.place([[workspace, HEIGHTS.learn(workspace, o55hNow())]]);
  return o55hMount.apply(this, arguments);
};

const o55hRender = renderApp;
renderApp = function () { const drawn = o55hRender.apply(this, arguments); HEIGHTS.check(); HEIGHTS.go(); return drawn; };
for (const type of ['pointerover', 'focusin']) root.addEventListener(type, e => {
  const link = e.target.closest && e.target.closest('[data-domain]');
  HEIGHTS.near = link ? link.dataset.domain : HEIGHTS.near;
}, { capture: true, passive: true });
for (const type of ['visibilitychange', 'DOMContentLoaded']) document.addEventListener(type, HEIGHTS.go);
HEIGHTS.textReady = () => {
  const early = [...HEIGHTS.pages.keys()].filter(id => HEIGHTS.pages.get(id).early);
  for (const [id, work] of HEIGHTS.begun) if (work.early) HEIGHTS.begun.delete(id);
  if (early.length) {
    early.forEach(id => HEIGHTS.pages.delete(id));
    HEIGHTS.standing = o55hStanding();
    HEIGHTS.passed = null;
  }
  HEIGHTS.check();
  HEIGHTS.go();
};
if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', HEIGHTS.textReady);
if (typeof MutationObserver === 'function') {
  const looks = new MutationObserver(HEIGHTS.check);
  for (const node of [document.documentElement, document.body]) looks.observe(node, { attributes: true });
}
if (typeof ResizeObserver === 'function') new ResizeObserver(entries => {
  const box = entries[entries.length - 1].contentRect, size = box.width && box.height ? box.width + 'x' + box.height : '';
  if (size === HEIGHTS.size) return;
  HEIGHTS.size = size;
  if (!size) return;
  o55hView(box.height);
  if (o55fs.unsized) o55fsFirst();
  HEIGHTS.check();
  HEIGHTS.go();
}).observe(root);
