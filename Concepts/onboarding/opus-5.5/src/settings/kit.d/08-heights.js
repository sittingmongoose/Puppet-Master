const HEIGHTS = PM51.heights = { pages: new Map(), standing: new Map(), measuring: false, entering: false, visit: -1, size: '', view: 0, fonts: 0, job: null };
PM51.rowOwners = {};

const o55hBody = workspace => root.querySelector(`[data-continuous-workspace-body="${cssEscape(workspace.id)}"]`);
const o55hDomain = workspace => D.domains.find(domain => domain.workspaces.some(w => w.id === workspace.id));
const O55H_PASSING = 'data-pm-page-transition';
const o55hAttributes = node => node.getAttributeNames().filter(name => name !== O55H_PASSING).map(name => name + '=' + node.getAttribute(name)).join(' ');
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
const o55hOwned = ids => o55hSign(ids.map(id => PM51.rowOwners[id]().outerHTML));
function o55hContent() {
  const { home, domain, workspace, activeSection, detailSetting, railOpen, resourceRosterOpen, ...content } = state;
  return o55hSign([JSON.stringify([content, transferTarget])]);
}

function o55hDraw(workspace) {
  const mode = o55cMode;
  HEIGHTS.measuring = true; o55cMode = 'measure';
  try {
    const html = renderContinuousWorkspaceBody(workspace, o55hDomain(workspace));
    for (const [, id] of html.matchAll(/ data-callback="([^"]*)"/g)) actionCallbacks.delete(id);
    return html;
  } finally { HEIGHTS.measuring = false; o55cMode = mode; }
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
function o55hRead(body, px) {
  const page = { height: px(body.getBoundingClientRect().height), sections: new Map() };
  page.last = page.height;
  for (const section of body.querySelectorAll('[data-section-id]')) {
    if (section.parentElement.closest('[data-section-id]') || section.closest('details:not([open])') || !section.getBoundingClientRect().height) continue;
    const held = o55hSection(section, px);
    page.sections.set(section.dataset.sectionId, held);
    page.last = held.height;
  }
  return page;
}
function o55hMeasure(workspace, html, owned) {
  const copy = o55hCopy(workspace, html, owned), zoom = o55pZoom();
  root.querySelector('#workspace-stage').append(copy);
  try { return o55hRead(copy.querySelector('.workspace-block-body'), v => Math.round(v / zoom * 64) / 64); } finally { copy.remove(); }
}
HEIGHTS.learn = workspace => {
  const html = o55hDraw(workspace), owned = Object.keys(PM51.rowOwners).filter(id => html.includes(`id="${id}"`));
  const look = o55hLook(), content = o55hContent(), rows = o55hOwned(owned), sign = o55hSign([o55hPlain(html)]), held = HEIGHTS.pages.get(workspace.id);
  const same = held && held.look === look && held.sign === sign && held.rows === rows;
  HEIGHTS.pages.set(workspace.id, same ? { ...held, content } : { look, content, owned, rows, sign, ...o55hMeasure(workspace, html, owned) });
  return HEIGHTS.pages.get(workspace.id);
};

const o55hWaiting = () => HEIGHTS.size ? getDomain().workspaces.filter(workspace => !HEIGHTS.standing.has(workspace.id) && o55hBody(workspace)) : [];
HEIGHTS.known = workspace => {
  if (o55cMode === 'arrival' && HEIGHTS.visit !== o55fs.seq) {
    const look = o55hLook(), content = o55hContent(), held = getDomain().workspaces.map(page => [page.id, HEIGHTS.pages.get(page.id)]);
    HEIGHTS.visit = o55fs.seq; HEIGHTS.entering = true;
    HEIGHTS.standing = new Map(held.filter(([, page]) => page && page.look === look && page.content === content && page.rows === o55hOwned(page.owned)));
    if (HEIGHTS.job) HEIGHTS.job.cancel();
    HEIGHTS.job = null;
    HEIGHTS.owe();
  }
  const page = HEIGHTS.standing.get(workspace.id);
  if (!page) HEIGHTS.owe();
  return page || null;
};
HEIGHTS.section = (section, workspace) => {
  if (HEIGHTS.measuring || !workspace || workspace.type !== 'settings' || workspace.virtualAllSettings) return null;
  const page = HEIGHTS.known(workspace);
  return page && page.sections.get(section.id) || null;
};
HEIGHTS.standIn = () => HEIGHTS.view || window.innerHeight;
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
  const laidOutWhileUnknown = [];
  for (const [workspace, page] of learned) {
    const body = o55hBody(workspace);
    HEIGHTS.standing.set(workspace.id, page);
    if (body.dataset.workspaceMounted === 'false') { body.style.minHeight = page.height + 'px'; continue; }
    for (const section of body.querySelectorAll(':scope > .settings-section[data-section-id]')) {
      o55fsSize(section, page.sections.get(section.dataset.sectionId));
      if (o55fs.pending.has(section.dataset.sectionId)) laidOutWhileUnknown.push(section);
    }
  }
  laidOutWhileUnknown.forEach(o55fsShowNow);
  o55fsShowFor(laidOutWhileUnknown);
  if (learned.length) PLACE.sizeEnd();
};
HEIGHTS.owe = () => {
  if (HEIGHTS.job) return;
  const job = HEIGHTS.job = { cancel: () => { job.gone = true; } };
  requestAnimationFrame(() => {
    const painted = new MessageChannel();
    painted.port1.onmessage = () => { if (!job.gone) { HEIGHTS.entering = false; HEIGHTS.step(); } };
    painted.port2.postMessage(0);
  });
};
HEIGHTS.step = () => {
  HEIGHTS.job = null;
  const waiting = o55hWaiting(), pages = getDomain().workspaces, open = pages.findIndex(workspace => workspace.id === state.workspace);
  const next = waiting.find(workspace => pages.indexOf(workspace) >= open) || waiting[0];
  if (next) HEIGHTS.place([[next, HEIGHTS.learn(next)]]);
  if (waiting.length > 1) HEIGHTS.job = PM_BUSY.idle(HEIGHTS.step, 200);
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

if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', () => { HEIGHTS.fonts++; });
if (typeof ResizeObserver === 'function') new ResizeObserver(entries => {
  const box = entries[entries.length - 1].contentRect, size = box.width && box.height ? box.width + 'x' + box.height : '';
  if (size === HEIGHTS.size) return;
  HEIGHTS.size = size;
  if (size) HEIGHTS.view = box.height;
  if (o55fs.unsized) o55fsFirst();
  if (o55hWaiting().length) HEIGHTS.owe();
}).observe(root);
