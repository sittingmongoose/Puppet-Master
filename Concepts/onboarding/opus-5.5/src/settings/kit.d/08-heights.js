const HEIGHTS = PM51.heights = { pages: new Map(), standing: new Map(), measuring: false, entering: false, visit: -1, size: '', view: 0, fonts: 0, look: '', version: 0, text: '', near: null, passed: null, work: null, job: null };
PM51.rowOwners = {};

const o55hBody = workspace => root.querySelector(`[data-continuous-workspace-body="${cssEscape(workspace.id)}"]`);
const o55hDomain = workspace => D.domains.find(domain => domain.workspaces.some(w => w.id === workspace.id));
const O55H_PASSING = /^data-(pm-page-transition|pm-still|ab-.+)$/;
const o55hAttributes = node => node.getAttributeNames().filter(name => !O55H_PASSING.test(name)).map(name => name + '=' + node.getAttribute(name)).join(' ');
const o55hLook = () => [HEIGHTS.size, HEIGHTS.fonts, o55ScaleKey, o55hAttributes(document.documentElement), o55hAttributes(document.body)].join('|');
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

function o55hDraw(workspace) {
  const mode = o55cMode;
  o55hContent();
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
function o55hRead(node, px) {
  const sections = [];
  for (const section of [...(node.matches('[data-section-id]') ? [node] : []), ...node.querySelectorAll('[data-section-id]')]) {
    if (section.parentElement.closest('[data-section-id]') || section.closest('details:not([open])') || !section.getBoundingClientRect().height) continue;
    sections.push([section.dataset.sectionId, o55hSection(section, px)]);
  }
  return { height: px(node.getBoundingClientRect().height), sections };
}
function o55hMeasure({ copy, body, parts }, take) {
  const zoom = o55pZoom(), px = v => Math.round(v / zoom * 64) / 64;
  const aside = parts.filter(part => part !== body && !take.includes(part)).map(part => { const held = document.createDocumentFragment(); held.append(...part.childNodes); return [part, held]; });
  root.querySelector('#workspace-stage').append(copy);
  try {
    const around = px(body.getBoundingClientRect().height) - parts.reduce((sum, part) => sum + px(part.getBoundingClientRect().height), 0);
    return { around, read: take.map(part => o55hRead(part, px)) };
  } finally { copy.remove(); aside.forEach(([part, held]) => part.append(held)); }
}
function o55hStart(workspace) {
  const html = o55hDraw(workspace), owned = Object.keys(PM51.rowOwners).filter(id => html.includes(`id="${id}"`));
  const work = { workspace, look: o55hLook(), content: o55hContent(), owned, rows: o55hOwned(owned), sign: o55hSign([o55hPlain(html)]), around: 0, read: new Map(), left: [] }, held = HEIGHTS.pages.get(workspace.id);
  if (held && held.look === work.look && held.sign === work.sign && held.rows === work.rows) return { ...work, held };
  const copy = o55hCopy(workspace, html, owned), body = copy.querySelector('.workspace-block-body'), sections = [...body.children].filter(node => node.matches('[data-section-id]')), parts = sections.length > 1 ? sections : [body];
  return { ...work, copy, body, parts, left: [...parts] };
}
function o55hTake(work, count) {
  const take = work.left.splice(0, count);
  if (!take.length) return;
  const { around, read } = o55hMeasure(work, take);
  work.around = around;
  take.forEach((part, n) => work.read.set(part, read[n]));
}
function o55hKeep({ workspace, look, content, owned, rows, sign, held, around, parts, read }) {
  const all = held ? [] : parts.map(part => read.get(part)), sections = new Map(all.flatMap(part => part.sections)), height = all.reduce((sum, part) => sum + part.height, around);
  const page = held ? { ...held, content } : { look, content, owned, rows, sign, height, last: [...sections.values()].at(-1)?.height ?? height, sections };
  HEIGHTS.pages.set(workspace.id, page);
  return page;
}
const o55hStands = held => !!held && held.look === o55hLook() && held.content === o55hContent();
HEIGHTS.learn = workspace => {
  const going = HEIGHTS.work && HEIGHTS.work.workspace === workspace ? HEIGHTS.work : null;
  if (going) HEIGHTS.work = null;
  const work = going && o55hStands(going) ? going : o55hStart(workspace);
  o55hTake(work, work.left.length);
  return o55hKeep(work);
};

const o55hWaiting = () => HEIGHTS.size ? getDomain().workspaces.filter(workspace => !HEIGHTS.standing.has(workspace.id) && o55hBody(workspace)) : [];
const o55hStanding = () => {
  const look = HEIGHTS.look = o55hLook(), content = o55hContent();
  return new Map(getDomain().workspaces.map(page => [page.id, HEIGHTS.pages.get(page.id)]).filter(([, page]) => page && page.look === look && page.content === content && page.rows === o55hOwned(page.owned)));
};
HEIGHTS.known = workspace => {
  if (o55cMode === 'arrival' && HEIGHTS.visit !== o55fs.seq) {
    HEIGHTS.visit = o55fs.seq; HEIGHTS.entering = true;
    HEIGHTS.standing = o55hStanding();
    if (HEIGHTS.job) HEIGHTS.job.cancel();
    HEIGHTS.job = null;
    HEIGHTS.owe();
  }
  const page = HEIGHTS.standing.get(workspace.id);
  if (!page) HEIGHTS.owe();
  return page || null;
};
HEIGHTS.check = () => {
  if (o55hLook() === HEIGHTS.look) return;
  HEIGHTS.standing = o55hStanding();
  HEIGHTS.go();
};
HEIGHTS.section = (section, workspace) => {
  if (HEIGHTS.measuring || !workspace || workspace.type !== 'settings' || workspace.virtualAllSettings) return null;
  const page = HEIGHTS.known(workspace);
  return page && page.sections.get(section.id) || null;
};
HEIGHTS.standIn = () => HEIGHTS.view || window.innerHeight;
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

HEIGHTS.place = learned => {
  const drawn = [];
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
  if (learned.length) PLACE.sizeEnd();
};
HEIGHTS.owe = () => {
  if (HEIGHTS.job) return;
  const job = HEIGHTS.job = { cancel: () => { job.gone = true; } };
  requestAnimationFrame(() => {
    const painted = new MessageChannel();
    painted.port1.onmessage = () => { if (!job.gone) { HEIGHTS.entering = false; HEIGHTS.job = null; o55hView(HEIGHTS.view); HEIGHTS.go(); } };
    painted.port2.postMessage(0);
  });
};
const O55H_OPEN = [200], O55H_AHEAD = [1000, { quiet: 300 }];
HEIGHTS.go = () => {
  if (HEIGHTS.job) return;
  HEIGHTS.job = PM_BUSY.idle(HEIGHTS.step, ...(o55hWaiting().length ? O55H_OPEN : O55H_AHEAD));
};
const o55hNext = () => {
  const waiting = o55hWaiting(), pages = getDomain().workspaces, open = pages.findIndex(workspace => workspace.id === state.workspace);
  if (waiting.length) return waiting.find(workspace => pages.indexOf(workspace) >= open) || waiting[0];
  const here = D.domains.indexOf(getDomain()), away = domain => domain.id === HEIGHTS.near ? 0 : Math.abs(D.domains.indexOf(domain) - here);
  return [...D.domains].sort((a, b) => away(a) - away(b)).flatMap(domain => domain.workspaces).find(workspace => !o55hStands(HEIGHTS.pages.get(workspace.id)));
};
HEIGHTS.step = () => {
  HEIGHTS.job = null;
  if (!HEIGHTS.size || document.hidden) return;
  const next = o55hNext(), going = HEIGHTS.work;
  if (!next) {
    HEIGHTS.work = null;
    const state = o55hContent() + '|' + o55hLook();
    if (HEIGHTS.passed !== state) { HEIGHTS.passed = state; window.dispatchEvent(new Event('pm-settings-heights-ready')); }
    return;
  }
  const work = HEIGHTS.work = going && going.workspace === next && going.look === o55hLook() ? going : o55hStart(next);
  if (work === going) o55hTake(work, 1);
  if (!work.left.length) {
    HEIGHTS.work = null;
    if (o55hStands(work)) { const page = o55hKeep(work); if (HEIGHTS.standing.get(next.id)?.sections !== page.sections && o55hBody(next)) HEIGHTS.place([[next, page]]); }
  }
  HEIGHTS.go();
};
HEIGHTS.ask = sectionId => {
  const waiting = HEIGHTS.entering ? [] : o55hWaiting(), pages = getDomain().workspaces;
  const last = pages.findIndex(workspace => (workspace.sections || []).some(section => section.id === sectionId));
  HEIGHTS.place(waiting.filter(workspace => last < 0 || pages.indexOf(workspace) <= last).map(workspace => [workspace, HEIGHTS.learn(workspace)]));
};
const o55hMark = (sc, top) => [...sc.querySelectorAll('.workspace-separator, [data-section-id], .setting-row')].find(node => { const box = node.getBoundingClientRect(); return box.height && box.top >= top; }) || sc.querySelector('.settings-end-space');
HEIGHTS.through = (sc, by) => {
  const waiting = o55hWaiting();
  if (!waiting.length) return 0;
  const zoom = o55pZoom(), view = sc.getBoundingClientRect(), down = by > 0, mark = o55hMark(sc, view.top), from = mark.getBoundingClientRect().top;
  const boxes = waiting.map(workspace => [workspace, o55hBody(workspace).getBoundingClientRect()]).filter(([, box]) => down ? box.bottom >= view.top : box.top < view.top);
  const learned = [];
  let grown = 0;
  for (const [workspace, box] of down ? boxes : boxes.reverse()) {
    if (down ? box.top + grown > view.bottom + by * zoom : box.bottom - grown < view.top + by * zoom) break;
    const page = HEIGHTS.learn(workspace);
    learned.push([workspace, page]);
    grown += page.height * zoom - box.height;
  }
  HEIGHTS.place(learned);
  return (mark.getBoundingClientRect().top - from) / zoom;
};
const o55hMount = mountContinuousWorkspace;
mountContinuousWorkspace = function (id) {
  const workspace = HEIGHTS.entering ? null : o55hWaiting().find(page => page.id === id);
  if (workspace && o55hBody(workspace).dataset.workspaceMounted === 'false') HEIGHTS.place([[workspace, HEIGHTS.learn(workspace)]]);
  return o55hMount.apply(this, arguments);
};

const o55hRender = renderApp;
renderApp = function () { const drawn = o55hRender.apply(this, arguments); HEIGHTS.check(); HEIGHTS.go(); return drawn; };
for (const type of ['pointerover', 'focusin']) root.addEventListener(type, e => {
  const link = e.target.closest && e.target.closest('[data-domain]');
  HEIGHTS.near = link ? link.dataset.domain : HEIGHTS.near;
}, { capture: true, passive: true });
document.addEventListener('visibilitychange', HEIGHTS.go);
if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', () => { HEIGHTS.fonts++; HEIGHTS.check(); });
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
