/* PM51 Settings managers refresh — shared manager kit.
   Runs inside the Settings engine IIFE (after T49 and narrow v3), before boot().
   Outer engine bindings (state, D, root, renderApp, openDrawer, …) are reachable
   by closure; renderers are replaced by assignment, exactly as T49 does. */

const PM51 = {};
const h = escapeHtml;
const a = escAttr;
const DATA = PM51_DATA;
const managers = {};       // workspace type -> { render }
const actions = {};        // 'pm51-<name>' -> fn(el, event)
const changes = {};        // change handlers for select/toggle controls
const inputs = {};         // input handlers for text fields
PM51.on = (name, fn) => { actions[name] = fn; };
PM51.onChange = (name, fn) => { changes[name] = fn; };
PM51.onInput = (name, fn) => { inputs[name] = fn; };

/* ---------- state ------------------------------------------------------ */
function ensurePm51State() {
  if (!state.pm51 || typeof state.pm51 !== 'object') state.pm51 = {};
  const s = state.pm51;
  if (!s.tabs) s.tabs = {};
  if (!s.sel) s.sel = {};
  for (const [key, value] of Object.entries(DATA)) if (s[key] === undefined) s[key] = clone(value);
  pm51SeedCanonicalValues();
}
/* The engine seeds state.settings from the reference pages; those pages are deleted by the placement
   pass, so the same seeding runs here for every canonical row wherever it now renders. */
function pm51SeedCanonicalValues() {
  const reg = PM51.placement && PM51.placement.byId; if (!reg || !state.settings || typeof state.settings !== 'object') return;
  for (const entry of Object.values(reg)) {
    const s = entry.setting; if (!s || state.settings[s.id] !== undefined || s.value === undefined) continue;
    state.settings[s.id] = typeof s.value === 'object' && s.value !== null ? clone(s.value) : s.value;
  }
}
const pm51OriginalEnsureStateShape = ensureStateShape;
ensureStateShape = function () { pm51OriginalEnsureStateShape(); ensurePm51State(); };
ensurePm51State();
PM51.s = () => { ensurePm51State(); return state.pm51; };

/* ---------- plain-language status ------------------------------------- */
const TONE_BY_WORD = {
  ready: 'ready', connected: 'ready', working: 'ready', on: 'ready', running: 'ready', current: 'ready', passed: 'ready', verified: 'ready', saved: 'ready', 'in use': 'ready', tested: 'ready', enabled: 'ready',
  attention: 'attention', 'needs attention': 'attention', 'needs sign-in': 'attention', 'needs setup': 'attention', 'needs permission': 'attention', warning: 'attention', waiting: 'attention', 'update ready': 'attention', 'restart required': 'attention', 'not tested': 'attention', 'waiting for host': 'attention', paused: 'attention', '1 failure': 'attention',
  off: 'off', 'not set up': 'off', 'not installed': 'off', 'not connected': 'off', disabled: 'off', 'not run': 'off', none: 'off', available: 'off', complete: 'off', queued: 'off',
  checking: 'info', syncing: 'info', 'ready to resume here': 'info', recommended: 'info', info: 'info', locked: 'info', default: 'info',
  unavailable: 'blocked', blocked: 'blocked', failed: 'blocked', 'has problems': 'blocked', error: 'blocked', "can't reach the address": 'blocked'
};
const PLAIN_STATUS = {
  active: 'Ready', ready: 'Ready', ok: 'Ready', attention: 'Needs attention', 'needs-signin': 'Needs sign-in', 'not-installed': 'Not installed', setup: 'Not set up', 'not-connected': 'Not connected', disabled: 'Off', off: 'Off', unavailable: 'Unavailable', blocked: 'Unavailable', error: 'Has a problem', failed: 'Has a problem', running: 'Running', paused: 'Paused', checking: 'Checking'
};
PM51.plain = status => PLAIN_STATUS[String(status || '').toLowerCase()] || cap(String(status || ''));
PM51.tone = label => TONE_BY_WORD[String(label || '').toLowerCase()] || 'neutral';
/* NP-STATUS: every status dot lives in one uniform 1em slot (PM51.mark) so the neon glyph rollout can
   later fill each slot with PMG.status(key, 14, 'nx-still'). The KEY names the status vocabulary entry
   (status.json surfaces.settings, else by meaning); the dot's colour still comes from the old tone hook
   (carry-over rules in styles.d/91-no-pills.css), so re-keying a word never moves a pixel. */
const STATUS_KEY_BY_WORD = {
  'ok': 'complete',
  'error': 'failed', 'failed': 'failed', 'failed recently': 'failed', 'has problems': 'failed', 'has a problem': 'failed', 'limit reached': 'failed',
  'blocked': 'blocked', 'locked': 'blocked',
  'info': 'info', 'neutral': 'info', 'default': 'info', 'recommended': 'info', 'ready to resume here': 'info', 'example': 'info', 'example run': 'info', 'protected handoff': 'info', 'checked · example data': 'info',
  'active': 'working', 'in use': 'working', 'running': 'working', 'working': 'working', "active in this project's shell": 'working',
  'clean': 'idle', 'enabled': 'idle', 'ready': 'idle', 'on': 'idle', 'connected': 'idle', 'current': 'idle', 'built in': 'idle', 'without asking': 'idle',
  'verified': 'complete', 'passed': 'complete', 'passing': 'complete', 'manifest verified': 'complete', 'checked': 'complete', 'delivered': 'complete', 'complete': 'complete',
  'attention': 'warning', 'needs attention': 'warning', 'needs sign-in': 'warning', 'needs setup': 'warning', 'needs-sign-in': 'warning', 'needs-signin': 'warning', 'needs-setup': 'warning', 'problem': 'warning', 'restart': 'warning', 'restart required': 'warning', 'setup': 'warning',
  'warning': 'warning', 'not tested': 'warning', 'not checked yet': 'warning', 'not yet': 'warning', 'needs a look': 'warning', 'needs a key': 'warning', 'update ready': 'warning', 'file missing': 'warning', 'source missing': 'warning',
  '1 failure': 'warning', 'partial with gaps': 'warning', 'redacted': 'warning', 'last checkup: ready with warnings': 'warning',
  'needs permission': 'waiting', 'waiting': 'waiting', 'waiting for host': 'waiting', 'adjudication': 'waiting', 'needs-sign-in(remote-link)': 'waiting', 'asks first': 'waiting',
  'paused': 'paused', 'held': 'paused',
  'checking': 'reviewing', 'testing': 'reviewing',
  'retrying': 'recovering',
  'offline': 'offline', 'unavailable': 'offline', "can't reach the address": 'offline',
  'disabled': 'off', 'not installed': 'off', 'not set up': 'off', 'not connected': 'off', 'off': 'off', 'available': 'off', 'not run': 'off', 'none': 'off', 'queued': 'off',
  'no recording': 'off', 'rolled forward': 'off', 'can roll back': 'off', 'cleared': 'off', 'keeps local clock time': 'off', "in each chat's menu": 'off', 'kept while the chat exists': 'off', 'the latest 25 are kept': 'off'
};
const STATUS_KEY_BY_TONE = { ready: 'idle', attention: 'warning', off: 'off', neutral: 'off', info: 'info', blocked: 'failed' };
PM51.statusKey = (label, tone) => {
  const w = String(label || '').toLowerCase().trim();
  if (STATUS_KEY_BY_WORD[w]) return STATUS_KEY_BY_WORD[w];
  if (w.startsWith('clashes with ')) return 'warning';
  return STATUS_KEY_BY_TONE[tone] || 'off';
};
PM51.mark = (key, tone) => `<span class="pm-status-mark" data-status="${a(key)}" data-tone="${a(tone || '')}" aria-hidden="true"></span>`;
/* Status token: a slot plus text. No capsules anywhere in Settings (the user does not like pills);
   PM51.pill keeps its name so every manager converts without edits. */
PM51.status = (label, tone) => { const t = tone || PM51.tone(label); return `<span class="pm51-status tone-${a(t)}">${PM51.mark(PM51.statusKey(label, t), t)}<span>${h(label)}</span></span>`; };
PM51.pill = PM51.status;
/* A state that is a wait the person watches, in a single subject's header (a server's detail while it connects): the
   status token with the system loader in its slot instead of a mark (W5, DR-077; window.PM_PIP_LOADER), aria-busy on the
   token. The same word in a list row stays a status mark (PM51.status): an item's state there is not a loader (L1). */
PM51.waiting = (label, motion) => { const LD = window.PM_PIP_LOADER; if (!LD) return PM51.status(label, 'info'); return `<span class="pm51-status tone-info pm51-waiting" aria-busy="true">${LD.html({ motion: motion || 'swing', px: 14 })}<span>${h(label)}</span></span>`; };
PM51.statusPill = status => PM51.status(PM51.plain(status));
PM51.tag = (label, { icon: ic } = {}) => `<span class="pm51-tag">${ic ? icon(ic) : ''}${h(label)}</span>`;
PM51.kbd = key => `<kbd class="pm51-kbd">${h(key)}</kbd>`;
PM51.dot = (tone, label) => { const t = String(tone || ''); const cls = { ready: 'ready', attention: 'attention', off: 'disabled', info: 'info', blocked: 'error', neutral: 'disabled' }[t] || 'disabled'; return `<span class="status-dot ${cls} pm-status-mark" data-status="${a(label == null ? (STATUS_KEY_BY_TONE[t] || 'off') : PM51.statusKey(label, t))}" data-tone="${a(t)}" aria-hidden="true"></span>`; };

/* ---------- primitives -------------------------------------------------- */
const dataAttrs = data => Object.entries(data || {}).map(([k, v]) => `data-${a(k)}="${a(v == null ? '' : v)}"`).join(' ');

/* busy (true, or a motion name): the button is waiting on what it started. It holds the system loader in its icon's
   place at the icon's size (W5, DR-077; window.PM_PIP_LOADER), says aria-busy, and stays unavailable with its reason
   until the wait ends, without the disabled dimming; the manager draws it again un-busy when the result is in. */
PM51.btn = ({ label, action, data, icon: ic, primary, small, ghost, danger, disabled, reason, ui, cls, title, callback, busy }) => {
  const LD = busy ? window.PM_PIP_LOADER : null;
  if (busy) { disabled = true; reason = reason || 'Still working on it.'; }
  const dis = disabled ? `aria-disabled="true" data-pm51-disabled="1" data-disabled-reason="${a(reason || 'Not available in this concept preview.')}" data-pm-hover-label="${a(label || '')}" data-pm-hover-detail="${a(reason || 'Not available in this concept preview.')}"${busy ? ' aria-busy="true" data-pm51-busy="1"' : ''}` : '';
  const act = disabled ? 'data-action="pm51-disabled"' : (callback ? `data-callback="${a(registerAction(callback))}"` : `data-action="${a(action || 'pm51-noop')}"`);
  const lead = LD ? LD.html({ motion: typeof busy === 'string' ? busy : 'swing', px: 14 }) : (ic ? icon(ic) : '');
  return `<button type="button" class="btn pm51-btn${primary ? ' primary' : ''}${small ? ' small' : ''}${ghost ? ' ghost' : ''}${danger ? ' danger' : ''}${cls ? ' ' + cls : ''}" ${act} ${ui ? `data-ui-action-id="${a(ui)}"` : ''} ${dataAttrs(data)} ${dis} ${title ? `title="${a(title)}"` : ''}>${lead}${label ? `<span>${h(label)}</span>` : ''}</button>`;
};
PM51.iconBtn = ({ action, data, icon: ic, label, cls, callback, ui, disabled, reason, menu }) => {
  const act = disabled ? 'data-action="pm51-disabled"' : (callback ? `data-callback="${a(registerAction(callback))}"` : `data-action="${a(action || 'pm51-noop')}"`);
  const why = reason || 'Not available here.';
  const dis = disabled ? ` aria-disabled="true" data-pm51-disabled="1" data-disabled-reason="${a(why)}" data-pm-hover-detail="${a(why)}"` : '';
  /* menu: the button opens a menu (openMenu marks it expanded while the menu is open, popoutClose collapsed again) */
  const pop = menu && !disabled ? ' aria-haspopup="menu" aria-expanded="false"' : '';
  return `<button type="button" class="icon-btn pm51-icon-btn${cls ? ' ' + cls : ''}${disabled ? ' is-disabled' : ''}" ${act} ${ui ? `data-ui-action-id="${a(ui)}"` : ''} ${dataAttrs(data)} aria-label="${a(label || '')}" data-pm-hover-label="${a(label || '')}"${pop}${dis}>${icon(ic || 'more')}</button>`;
};
PM51.link = ({ label, action, data, callback, cls, ui }) => {
  const act = callback ? `data-callback="${a(registerAction(callback))}"` : `data-action="${a(action || 'pm51-noop')}"`;
  return `<button type="button" class="pm51-link${cls ? ' ' + cls : ''}" ${act} ${ui ? `data-ui-action-id="${a(ui)}"` : ''} ${dataAttrs(data)}>${h(label)}</button>`;
};
/* Dropdown: a hidden native <select> (keeps every change handler, FormData and querySelector('select')
   consumer working) beside a themed trigger; the option list is a chat-style sprout popout in body. */
const normOption = o => (o && typeof o === 'object' && !Array.isArray(o)) ? o : (Array.isArray(o) ? { value: o[0], label: o[1] } : { value: o, label: o });
PM51.dropdown = (value, options, { action, data, cls, label, name, id, search, width, placeholder, disabled, reason } = {}) => {
  const list = (options || []).map(normOption);
  const classes = `select-control pm51-select${cls ? ' ' + cls : ''}`;
  const attrs = `data-action="${a(action || 'pm51-noop')}" ${dataAttrs(data)} ${name ? `name="${a(name)}"` : ''} ${id ? `id="${a(id)}"` : ''} ${label ? `aria-label="${a(label)}"` : ''} ${search ? 'data-dd-search="1"' : ''} ${width ? `data-dd-width="${Number(width)}"` : ''} ${placeholder ? `data-dd-placeholder="${a(placeholder)}"` : ''} ${disabled ? `aria-disabled="true" data-disabled-reason="${a(reason || 'This cannot be changed here.')}"` : ''}`;
  const opts = list.map(o => `<option value="${a(o.value)}"${String(o.value) === String(value) ? ' selected' : ''}${o.meta ? ` data-meta="${a(o.meta)}"` : ''}${o.icon ? ` data-icon="${a(o.icon)}"` : ''}${o.group ? ` data-group="${a(o.group)}"` : ''}${o.disabled ? ' data-disabled="1"' : ''}${o.reason ? ` data-reason="${a(o.reason)}"` : ''}${o.why ? ' data-why="1"' : ''}>${h(o.label)}</option>`).join('');
  return upgradedDropdown({ value, list, classes, attrs, opts, data, label, width, placeholder, disabled, reason })
    ?? PM51.upgradeSelects(`<select class="${classes}" ${attrs}>${opts}</select>`);
};
PM51.select = (value, options, opts) => PM51.dropdown(value, options, opts || {});
/* Wrap every native <select> in an HTML string (engine rows, dialogs, facets) with the dropdown trigger. */
function upgradeSelectNode(sel) {
  if (sel.classList.contains('pm51-dd-native')) return;
  const wrap = document.createElement('span'); wrap.className = 'pm51-dd' + (sel.classList.contains('form-select') ? ' pm51-dd-form' : '');
  sel.parentNode.insertBefore(wrap, sel); wrap.appendChild(sel);
  sel.classList.add('pm51-dd-native'); sel.setAttribute('aria-hidden', 'true'); sel.setAttribute('tabindex', '-1');
  const disabled = sel.disabled || sel.getAttribute('aria-disabled') === 'true';
  if (sel.disabled) { sel.disabled = false; if (!sel.dataset.disabledReason) sel.dataset.disabledReason = 'This cannot be changed here.'; }
  const cur = sel.options[sel.selectedIndex];
  const btn = document.createElement('button'); btn.type = 'button'; btn.className = 'pm51-dd-trigger';
  btn.setAttribute('data-action', disabled ? 'pm51-disabled' : 'pm51-dd-open'); btn.setAttribute('role', 'combobox'); btn.setAttribute('aria-haspopup', 'listbox'); btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('data-pm-hover-exempt', 'dropdown');
  const label = sel.getAttribute('aria-label') || (sel.closest('label') && (sel.closest('label').querySelector('.form-label, .pm51-field-label') || {}).textContent) || '';
  if (label) btn.setAttribute('aria-label', String(label).trim());
  if (disabled) { btn.setAttribute('aria-disabled', 'true'); btn.setAttribute('data-disabled-reason', sel.dataset.disabledReason || 'This cannot be changed here.'); }
  if (sel.dataset.ddWidth) btn.style.width = Number(sel.dataset.ddWidth) + 'px';
  btn.innerHTML = `<span class="pm51-dd-value">${h(cur ? cur.textContent : (sel.dataset.ddPlaceholder || ''))}</span>${icon('down')}`;
  wrap.appendChild(btn);
}
const DROPDOWN_DATA_READ_BY_UPGRADE = ['action', 'disabled-reason', 'dd-width', 'dd-placeholder', 'dd-search'];
function upgradedDropdown({ value, list, classes, attrs, opts, data, label, width, placeholder, disabled, reason }) {
  if (!/^[\w -]*$/.test(classes)) return null;
  if (data && DROPDOWN_DATA_READ_BY_UPGRADE.some(k => Object.prototype.hasOwnProperty.call(data, k))) return null;
  const px = width ? Number(width) : 0;
  if (width && !(Number.isInteger(px) && px > 0 && px < 100000)) return null;
  const tokens = [...new Set(classes.split(' ').filter(Boolean))];
  if (tokens.includes('pm51-dd-native')) return null;
  let cur = -1;
  list.forEach((o, i) => { if (String(o.value) === String(value)) cur = i; });
  if (cur < 0 && list.length) cur = 0;
  const face = cur >= 0 ? h(list[cur].label) : h(String(placeholder || '').replace(/\0/g, '\uFFFD'));
  const named = label ? String(label) : '';
  const off = disabled ? ` aria-disabled="true" data-disabled-reason="${a(reason || 'This cannot be changed here.')}"` : '';
  const trigger = `<button type="button" class="pm51-dd-trigger" data-action="${disabled ? 'pm51-disabled' : 'pm51-dd-open'}" role="combobox" aria-haspopup="listbox" aria-expanded="false" data-pm-hover-exempt="dropdown"${named ? ` aria-label="${a(named.trim())}"` : ''}${off}${px ? ` style="width: ${px}px;"` : ''}><span class="pm51-dd-value">${face}</span>${icon('down')}</button>`;
  return `<span class="pm51-dd${tokens.includes('form-select') ? ' pm51-dd-form' : ''}"><select class="${tokens.concat('pm51-dd-native').join(' ')}" ${attrs} aria-hidden="true" tabindex="-1">${opts}</select>${trigger}</span>`;
}
PM51.upgradeSelects = html => {
  if (!html || typeof html !== 'string' || html.indexOf('<select') < 0) return html;
  const tpl = document.createElement('template'); tpl.innerHTML = html;
  tpl.content.querySelectorAll('select').forEach(upgradeSelectNode);
  return tpl.innerHTML;
};
PM51.toggle = (on, { action, data, label, disabled, reason, ui } = {}) => `<button type="button" class="toggle pm51-toggle${on ? ' on' : ''}" role="switch" aria-checked="${on ? 'true' : 'false'}" ${ui ? `data-ui-action-id="${a(ui)}"` : ''} data-action="${a(disabled ? 'pm51-disabled' : (action || 'pm51-noop'))}" ${dataAttrs(data)} aria-label="${a(label || 'Toggle')}" ${disabled ? `aria-disabled="true" data-pm51-disabled="1" data-disabled-reason="${a(reason || 'This cannot be changed here.')}" data-pm-hover-label="${a(label || 'Toggle')}" data-pm-hover-detail="${a(reason || 'This cannot be changed here.')}"` : ''}></button>`;
PM51.segmented = (value, options, { action, data, label } = {}) => `<div class="segmented pm51-seg" role="group" ${label ? `aria-label="${a(label)}"` : ''}>${options.map(o => { const v = Array.isArray(o) ? o[0] : o, l = Array.isArray(o) ? o[1] : o; return `<button type="button" class="${String(v) === String(value) ? 'active' : ''}" data-action="${a(action || 'pm51-noop')}" ${dataAttrs(data)} data-value="${a(v)}" aria-pressed="${String(v) === String(value)}">${h(l)}</button>`; }).join('')}</div>`;
PM51.input = (value, { action, data, placeholder, type, cls, label } = {}) => `<input class="text-control pm51-input${cls ? ' ' + cls : ''}" type="${a(type || 'text')}" value="${a(value == null ? '' : value)}" placeholder="${a(placeholder || '')}" data-action="${a(action || 'pm51-noop')}" ${dataAttrs(data)} ${label ? `aria-label="${a(label)}"` : ''}/>`;
PM51.chip = label => PM51.tag(label);
PM51.chipToggle = (label, on, { action, data, label: aria } = {}) => `<button type="button" class="pm51-chip pm51-chip-toggle${on ? ' is-on' : ''}" aria-pressed="${on ? 'true' : 'false'}" data-action="${a(action || 'pm51-noop')}" ${dataAttrs(data)}>${h(label)}</button>`;
PM51.tech = text => `<code class="pm51-tech">${h(text)}</code>`;

/* A manager's tabs are a tab list (role, aria-selected, the body as its tab panel); 20-motion.js adds the arrow keys. */
/* `owns`: the composed placement sections this manager draws itself, one item at a time (an ability's limits inside
   that ability). Their rows have a home in the manager whichever item is shown, so the fallback card of those rows is
   never added below an item that draws none of them (lane-aimore 8: a second "Web abilities" card of 11 rows under
   Browser, and the same for Documents on Media & Output). */
PM51.page = ({ id, key, tabs, active, body, quiet, cls, ui, owns }) => {
  const tabId = t => `pm51-tab-${a(id)}-${a(t)}`;
  const tabsHtml = tabs && tabs.length ? `<nav class="manager-tabs pm51-tabs" role="tablist" aria-label="Sections">${tabs.map(t => `<button type="button" role="tab" id="${tabId(t.id)}" aria-selected="${t.id === active ? 'true' : 'false'}" aria-controls="pm51-panel-${a(id)}" class="manager-tab${t.id === active ? ' active' : ''}" data-action="pm51-tab" data-manager="${a(id)}" data-tab="${a(t.id)}" ${t.ui || ui ? `data-ui-action-id="${a(t.ui || ui)}"` : ''}>${h(t.label)}</button>`).join('')}</nav>` : '';
  const panel = tabsHtml ? ` role="tabpanel" id="pm51-panel-${a(id)}" aria-labelledby="${tabId(active)}"` : '';
  return `<div class="manager-page pm51-mgr${tabsHtml ? ' has-manager-tabs' : ''}${cls ? ' ' + cls : ''}" data-manager-key="${a(key || '')}" data-pm51-manager="${a(id)}"${owns && owns.length ? ` data-pm51-owns="${a(owns.join(' '))}"` : ''}>${tabsHtml}<div class="manager-body manager-tab-body pm51-body"${panel}><div class="manager-scroll pm51-scroll">${body}${quiet && quiet.length ? PM51.quiet(quiet) : ''}</div></div></div>`;
};
PM51.section = ({ title, help, action, body, cls, id, tone, data }) => `<section class="panel-card pm51-section${cls ? ' ' + cls : ''}${tone ? ' tone-' + a(tone) : ''}" ${id ? `id="${a(id)}"` : ''} ${dataAttrs(data)}><div class="pm51-section-head"><div class="pm51-section-copy"><h3 class="pm51-section-title">${h(title)}</h3>${help ? `<p class="pm51-section-help">${h(help)}</p>` : ''}</div>${action ? (typeof action === 'string' ? action : PM51.btn(action)) : ''}</div>${body ? `<div class="pm51-section-body">${body}</div>` : ''}</section>`;
PM51.grid = (cols, ...parts) => `<div class="pm51-grid cols-${a(cols)}">${parts.join('')}</div>`;
/* a value with no space in it (a path, an address, a fingerprint): one word, placed by its whole width (FO-173) */
PM51.oneWord = v => v != null && v !== '' && !/\s/.test(String(v).trim());
PM51.rows = (rows, { cls } = {}) => `<div class="pm51-rows${cls ? ' ' + cls : ''}">${rows.filter(Boolean).map(r => `<div class="pm51-row${r.cls ? ' ' + r.cls : ''}" data-pm-pair ${r.id ? `data-row="${a(r.id)}"` : ''} ${dataAttrs(r.data)}${r.busy ? ' aria-busy="true"' : ''}><div class="pm51-row-copy"><div class="pm51-row-label" data-pm-name>${h(r.label)}${r.pill ? ' ' + r.pill : ''}</div>${r.help ? `<div class="pm51-row-help">${h(r.help)}</div>` : ''}</div><div class="pm51-row-control">${r.control || (r.value != null ? `<span class="pm51-row-value${r.muted ? ' is-muted' : ''}${PM51.oneWord(r.value) ? ' pm51-row-word' : ''}">${h(String(r.value))}</span>` : '')}${r.action ? (typeof r.action === 'string' ? r.action : PM51.btn(Object.assign({ small: true }, r.action))) : ''}</div></div>`).join('')}</div>`;
PM51.stats = items => `<div class="pm51-stats">${items.map(s => `<div class="pm51-stat${s.tone ? ' tone-' + a(s.tone) : ''}" data-pm-pair><div class="pm51-stat-label" data-pm-name>${h(s.label)}</div><div class="pm51-stat-value" data-pm-value>${h(String(s.value))}</div>${s.help ? `<div class="pm51-stat-help">${h(s.help)}</div>` : ''}</div>`).join('')}</div>`;
PM51.list = (items, { cls } = {}) => `<div class="pm51-list${cls ? ' ' + cls : ''}">${items.filter(Boolean).map(it => `<div class="pm51-item${it.cls ? ' ' + it.cls : ''}${it.action || it.callback ? ' is-clickable' : ''}" ${it.action ? `data-action="${a(it.action)}"` : ''} ${it.callback ? `data-callback="${a(registerAction(it.callback))}"` : ''} ${dataAttrs(it.data)} ${it.action || it.callback ? 'role="button" tabindex="0"' : ''}>${it.avatar ? `<span class="pm51-item-avatar">${it.avatar}</span>` : ''}<div class="pm51-item-copy"><div class="pm51-item-title">${h(it.title)}${it.pill ? ' ' + it.pill : ''}</div>${it.meta ? `<div class="pm51-item-meta">${h(it.meta)}</div>` : ''}${it.sub ? `<div class="pm51-item-sub">${h(it.sub)}</div>` : ''}${it.note ? `<div class="pm51-item-note">${h(it.note)}</div>` : ''}</div><div class="pm51-item-end">${it.end || ''}</div></div>`).join('')}</div>`;
PM51.steps = (items, { start = 1, cls } = {}) => `<ol class="pm51-steps${cls ? ' ' + cls : ''}">${items.filter(Boolean).map((s, i) => `<li class="pm51-step${s.tone ? ' tone-' + a(s.tone) : ''}${s.done ? ' is-done' : ''}"><span class="pm51-step-n">${s.done ? icon('check') : (i + start)}</span><div class="pm51-step-copy"><div class="pm51-step-title">${h(s.title)}</div>${s.desc ? `<div class="pm51-step-desc">${h(s.desc)}</div>` : ''}</div><div class="pm51-step-end">${s.status ? PM51.pill(s.status, s.tone) : ''}${s.action ? (typeof s.action === 'string' ? s.action : PM51.btn(Object.assign({ small: true }, s.action))) : ''}</div></li>`).join('')}</ol>`;
PM51.advanced = (body, { label, open, help } = {}) => `<details class="pm51-advanced" ${open ? 'open' : ''}><summary>${icon('chevron')}<span>${h(label || 'Advanced')}</span>${help ? `<small>${h(help)}</small>` : ''}</summary><div class="pm51-advanced-body">${body}</div></details>`;
PM51.quiet = items => `<div class="pm51-quiet">${items.filter(Boolean).map(i => PM51.link(i)).join('')}</div>`;
PM51.empty = (title, copy, action) => `<div class="empty-state pm51-empty"><div>${icon('info')}<div class="empty-title">${h(title)}</div>${copy ? `<div class="empty-copy">${h(copy)}</div>` : ''}${action ? `<div class="empty-actions">${PM51.btn(Object.assign({ primary: true }, action))}</div>` : ''}</div></div>`;
/* A value shown in a scoped row's control with the button that changes it (Media's "Saves to" and Change, a service's
   "Last check" and Check). The pair wraps on its own: the button drops under the value when both no longer fit on one
   line, so the value keeps room for its longest word (FO-173). The row's control itself does not wrap, so a dropdown
   and its neighbour elsewhere keep their one line. A one-word value is marked like PM51.rows' (pm51-row-word). */
PM51.valueWith = (text, btn, cls) => `<span class="o55-value-with"><span class="pm51-row-value${cls ? ' ' + a(cls) : ''}${PM51.oneWord(text) ? ' pm51-row-word' : ''}">${h(text)}</span>${btn ? PM51.btn(Object.assign({ small: true }, btn)) : ''}</span>`;
/* A value with no space in it (a path, an address, a fingerprint) is one word: it goes beside its key whole or takes a
   line of its own (FO-173: "Backups/Puppet-Master" broke after its hyphen in a 131px column with a 263px row). */
PM51.kv = pairs => `<div class="pm51-kv">${pairs.filter(Boolean).map(([k, v]) => { const t = v == null ? '—' : String(v); return `<div class="pm51-kv-row" data-pm-pair><span data-pm-name>${h(k)}</span><span data-pm-value${/\s/.test(t.trim()) ? '' : ' class="pm51-kv-word"'}>${h(t)}</span></div>`; }).join('')}</div>`;
PM51.note = (text, tone) => `<p class="pm51-note${tone ? ' tone-' + a(tone) : ''}">${icon(tone === 'attention' ? 'alert' : 'info')}<span>${h(text)}</span></p>`;
PM51.field = (label, control, help) => `<label class="pm51-field"><span class="pm51-field-label">${h(label)}</span>${control}${help ? `<span class="pm51-field-help">${h(help)}</span>` : ''}</label>`;
PM51.initials = name => String(name || '?').split(/\s+/).map(w => w[0]).join('').slice(0, 2).toUpperCase();
/* Usage meter: 4 px rounded track, label + "value" line; tone from the percentage unless given. */
PM51.meter = ({ label, pct, reset, tone, note, value }) => {
  const p = Math.max(0, Math.min(100, Number(pct) || 0));
  const t = tone || (p >= 100 ? 'blocked' : p >= 80 ? 'attention' : 'ready');
  const text = value || `${Math.round(p)}% used${reset ? ' · ' + reset : ''}`;
  return `<div class="pm51-meter tone-${a(t)}" data-pm-pair data-pct="${Math.round(p)}"><div class="pm51-meter-head"><span class="pm51-meter-label" data-pm-name>${h(label)}</span><span class="pm51-meter-value" data-pm-value>${h(text)}</span></div><div class="pm51-meter-track" role="img" aria-label="${a(`${label}: ${text}`)}"><i class="pm51-meter-fill" style="--fill:${Math.round(p)}%"></i></div>${note ? `<div class="pm51-meter-note">${h(note)}</div>` : ''}</div>`;
};
/* Order number (priority lists), a plain numeral; locked variant for a fixed first position. */
PM51.order = (n, { locked, label } = {}) => `<span class="pm51-order${locked ? ' is-locked' : ''}" aria-label="${a(label || (locked ? 'Always first' : 'Position ' + n))}">${locked ? icon('lock') : h(String(n))}</span>`;
/* Accordion: a head row with controls and a pop-down body; open state persists in PM51.s().open. */
PM51.accordion = (items, { cls } = {}) => `<div class="pm51-acc${cls ? ' ' + cls : ''}">${items.filter(Boolean).map(it => {
  const open = it.open != null ? !!it.open : !!(PM51.s().open || {})[it.id];
  return `<div class="pm51-acc-item${open ? ' is-open' : ''}" data-acc="${a(it.id)}" ${dataAttrs(it.data)}>
    <div class="pm51-acc-head" data-action="pm51-accordion" data-acc-id="${a(it.id)}">${it.badge || ''}${it.avatar ? `<span class="pm51-item-avatar">${it.avatar}</span>` : ''}<div class="pm51-acc-copy"><div class="pm51-acc-title">${h(it.title)}${it.tag ? ' ' + it.tag : ''}</div>${it.meta ? `<div class="pm51-acc-meta">${h(it.meta)}</div>` : ''}${it.note ? `<div class="pm51-acc-note">${h(it.note)}</div>` : ''}${it.meters ? `<div class="pm51-acc-meters">${it.meters}</div>` : ''}</div><div class="pm51-acc-end">${it.status || ''}${it.controls || ''}<button type="button" class="icon-btn pm51-acc-toggle" data-action="pm51-accordion" data-acc-id="${a(it.id)}" aria-expanded="${open ? 'true' : 'false'}" aria-controls="pm51-acc-${a(it.id)}" aria-label="${a(open ? 'Collapse' : 'Expand')}">${icon('chevron')}</button></div></div>
    <div class="pm51-acc-body" id="pm51-acc-${a(it.id)}" ${open ? '' : 'inert'}><div class="pm51-acc-inner">${it.body || ''}</div></div>
  </div>`; }).join('')}</div>`;
PM51.on('accordion', el => {
  const id = el.dataset.accId; const item = el.closest('.pm51-acc-item'); if (!id || !item) return;
  const s = PM51.s(); s.open = s.open || {}; const open = !item.classList.contains('is-open'); s.open[id] = open;
  item.classList.toggle('is-open', open);
  const body = item.querySelector('.pm51-acc-body'); if (body) { if (open) body.removeAttribute('inert'); else body.setAttribute('inert', ''); }
  item.querySelectorAll('.pm51-acc-toggle').forEach(b => { b.setAttribute('aria-expanded', open ? 'true' : 'false'); b.setAttribute('aria-label', open ? 'Collapse' : 'Expand'); });
  saveState();
});

PM51.listDetail = ({ id, rosterId, rosterTitle, count, add, filter, items, detail, selectAction, scroll }) => `<div class="split-manager pm51-split" ${scroll === false ? '' : 'data-roster-scroll="1"'}>
  <aside class="resource-roster pm51-roster" ${rosterId ? `id="${a(rosterId)}"` : ''}>
    <div class="roster-head"><div class="roster-title">${h(rosterTitle)}${count != null ? ` (${count})` : ''}</div>${add ? PM51.iconBtn(Object.assign({ icon: 'plus' }, add)) : ''}</div>
    ${filter ? `<div class="roster-search"><input placeholder="${a(filter.placeholder || 'Filter')}" aria-label="${a(filter.placeholder || 'Filter')}" data-action="${a(filter.action || 'pm51-filter')}" data-manager="${a(id)}" value="${a(filter.value || '')}"/></div>` : ''}
    <div class="roster-list">${items.map(it => `<button type="button" class="resource-row${it.selected ? ' active' : ''}" data-action="${a(it.action || selectAction || 'pm51-select')}" data-manager="${a(id)}" data-id="${a(it.id)}" ${dataAttrs(it.data)} aria-current="${it.selected ? 'true' : 'false'}"><span class="resource-avatar">${it.avatar || h(PM51.initials(it.title))}</span><span class="resource-row-copy"><span class="resource-row-name">${h(it.title)}</span><span class="resource-row-meta">${h(it.meta || '')}${it.pill ? ' ' + it.pill : ''}</span></span>${it.tone ? PM51.dot(it.tone) : ''}</button>`).join('')}</div>
  </aside>
  <section class="resource-detail pm51-detail">
    <div class="resource-head pm51-detail-head"><button type="button" class="icon-btn pm51-roster-toggle" data-action="pm51-toggle-roster" aria-label="Show list">${icon('menu')}</button><div class="resource-head-main"><div class="pm51-detail-title">${h(detail.title)}${detail.pill ? ' ' + detail.pill : ''}</div>${detail.subtitle ? `<div class="pm51-detail-sub">${h(detail.subtitle)}</div>` : ''}</div><div class="pm51-detail-actions${detail.primarySpace ? ' has-space' : ''}">${detail.primary ? PM51.btn(Object.assign({ primary: true }, detail.primary)) : detail.primarySpace ? `<span class="pm51-detail-space" aria-hidden="true" inert>${PM51.btn(Object.assign({ primary: true }, detail.primarySpace))}</span>` : ''}${detail.menu ? PM51.iconBtn({ icon: 'more', label: 'More actions', callback: detail.menu, menu: true }) : ''}</div></div>
    <div class="resource-content pm51-detail-content">${detail.body}</div>
  </section>
</div>`;

/* ---------- popout engine: dropdown lists, menus, pickers ------------------- */
/* Popouts live in document.body (position:fixed) so #pm-settings-portals' overflow:hidden and the
   root's contain never clip them. Nothing in body gets the engine's event routing (ownsEvent), so
   the engine owns its listeners here; the motion is PM6_SPROUT's, the one menu sprout (base/script/pm7-sprout.js,
   its classes in pm7-sprout.css: six --pm6-sprout-* vars, is-open / is-closing). In Glass each one is a floating glass
   sheet: data-lg-surface="menu" is the Liquid Glass layer's owner opt-in (its CONTRACT.md), so it blurs what is behind it
   like the app's other menus instead of showing the page through its thin plate (FO-144). */
let pmActive = null, popSeq = 0;
/* Where a popout's anchor was when it was placed: a scroll that leaves the anchor where it was does not touch the popout
   (FO-147). */
const anchorAt = anchor => { if (!anchor || !anchor.getBoundingClientRect) return null; const r = anchor.getBoundingClientRect(); return { left: r.left, top: r.top }; };
const POP_ID = () => 'pm51-pop-' + (++popSeq);
/* The corner a popout grows from, as Settings' popouts have always had it (the owner takes it as an input). The side is
   the one positionPopout put it on (data-sprout: t below its trigger, b above); across, it is the corner nearest the
   trigger's centre measured against the popout at its closed scale from its CSS corner (data-sprout's r or l), which is
   how the first sprout measured a popout already on the page: a dropdown under a row's trigger grows from its right
   corner, a wider search list from its left. A popout with no anchor grows from its top right. */
function sproutCorner(el, anchor) {
  const tag = el.dataset.sprout || 'tl', below = tag[0] !== 'b', ar = anchor && anchor.getBoundingClientRect ? anchor.getBoundingClientRect() : null;
  let right = true;
  if (ar && (ar.width || ar.height)) {
    const w = el.offsetWidth, placed = parseFloat(el.style.left), x0 = isFinite(placed) ? placed : el.offsetLeft, cx = tag[1] === 'r' ? 0.88 : 0.12;
    const sl = x0 + cx * w * (1 - 0.72), sw = w * 0.72;
    right = (ar.left + ar.width / 2 - sl) / sw >= 0.5;
  }
  return { ox: right ? '88%' : '12%', oy: below ? '0%' : '100%', tx: '0px', ty: below ? '-10px' : '10px', sx: '0.72', sy: '0.48', mark: (below ? 't' : 'b') + (right ? 'r' : 'l') };
}
function sproutOpen(el, anchor) { window.PM6_SPROUT.open(el, null, null, { origin: sproutCorner(el, anchor) }); }
function sproutClose(el, done) { window.PM6_SPROUT.close(el, done); }
function popoutFrame() {
  const vw = window.innerWidth, vh = window.innerHeight;
  let top = 8, bottom = vh - 8;
  /* The global status bar is position:fixed at z-index above every popout, 25px along the bottom. A box pinned to
     the viewport's edge draws under that bar, so its last rows cannot be hit (FO-123, the short preview pane). */
  const bar = document.querySelector('.pm7-statusbar');
  if (bar) {
    const b = bar.getBoundingClientRect();
    if (b.height > 0 && b.bottom > vh - 2 && b.top < vh) bottom = Math.min(bottom, Math.round(b.top) - 8);
  }
  return { vw, vh, top, bottom };
}
/* The width a menu needs so every item's label and hint are one full line. Children are width:100% and labels
   ellipsize, so the popout's own scrollWidth stays at the narrow box; each child's scrollWidth is the unclipped text. */
function menuContentWidth(pop) {
  let need = 210;
  pop.querySelectorAll('.pm51-menu-item, .pm51-popout-title').forEach(item => {
    if (item.classList.contains('pm51-popout-title')) { need = Math.max(need, Math.ceil(item.scrollWidth) + 8); return; }
    const cs = getComputedStyle(item);
    const pad = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0);
    const gap = parseFloat(cs.columnGap || cs.gap) || 0;
    const kids = [...item.children];
    const sum = kids.reduce((s, k) => s + Math.ceil(Math.max(k.scrollWidth, k.getBoundingClientRect().width)), 0);
    need = Math.max(need, Math.ceil(pad + gap * Math.max(0, kids.length - 1) + sum));
  });
  const pcs = getComputedStyle(pop);
  const pad = (parseFloat(pcs.paddingLeft) || 0) + (parseFloat(pcs.paddingRight) || 0);
  const border = (parseFloat(pcs.borderLeftWidth) || 0) + (parseFloat(pcs.borderRightWidth) || 0);
  return Math.ceil(need + pad + border + 2);
}
function positionPopout(pop, anchor, { align = 'left', width = 0 } = {}) {
  const { vw, vh, top: frameTop, bottom: frameBottom } = popoutFrame();
  const r = anchor && anchor.getBoundingClientRect ? anchor.getBoundingClientRect() : { left: vw - 240, right: vw - 16, top: 16, bottom: 16, width: 224 };
  pop.style.display = 'block'; pop.style.top = ''; pop.style.bottom = ''; pop.style.height = '';
  /* The stylesheet caps every popout at min(420px, 70vh). Measuring under that cap reports the clamped box, so a
     menu that fits the screen was then given that clamped height back and its last rows stayed cut (FO-123). */
  pop.style.maxHeight = 'none';
  /* FO-123, the words (Jared's screen 04): a menu was fixed at 210px, and at most 320px, so "Use the sign-in
     already on the server" ellipsized. The box follows the text, and stops at the viewport; only a line that
     cannot fit the viewport wraps, still in full. */
  const cap = vw - 16;
  let w;
  if (pop.classList.contains('pm51-menu') && !width) {
    const need = menuContentWidth(pop);
    pop.classList.toggle('is-wrapped', need > cap);
    w = Math.max(210, Math.min(cap, need));
    pop.style.maxWidth = cap + 'px';
  } else w = Math.min(cap, Math.max(width || 0, align === 'right' ? 210 : r.width, 200));
  pop.style.width = w + 'px';
  const ph = pop.offsetHeight;
  let left = align === 'right' ? r.right - w : r.left; left = Math.max(8, Math.min(vw - w - 8, left));
  const below = frameBottom - r.bottom, above = r.top - frameTop;
  const placeBelow = below >= Math.min(ph, 240) || below >= above;
  const fitsBelow = placeBelow && below - 6 >= ph, fitsAbove = !placeBelow && above - 6 >= ph;
  if (fitsBelow) { pop.style.top = Math.round(r.bottom + 6) + 'px'; pop.style.maxHeight = Math.max(120, Math.min(420, below - 6)) + 'px'; }
  else if (fitsAbove) { pop.style.bottom = Math.round(vh - r.top + 6) + 'px'; pop.style.maxHeight = Math.max(120, Math.min(420, above - 6)) + 'px'; }
  /* FO-123 (Jared 2026-11-09 #5, "adding accounts has the drop down cut off"): a short viewport with the trigger near
     its edge leaves neither side room for the whole box, and clamping the height to the room beside the trigger cut
     the last rows off a box that fits the screen. When the content fits the open area above the status bar, the box
     takes that room against the open area's edge, covering the trigger if it must, instead of cutting its rows;
     a box too tall for the screen at all still scrolls inside the clamp below. */
  else if (ph <= frameBottom - frameTop) {
    if (below >= above) pop.style.bottom = Math.round(vh - frameBottom) + 'px';
    else pop.style.top = frameTop + 'px';
    pop.style.maxHeight = ph + 'px';
  }
  else if (placeBelow) { pop.style.top = Math.round(r.bottom + 6) + 'px'; pop.style.maxHeight = Math.max(120, Math.min(420, below - 6)) + 'px'; }
  else { pop.style.bottom = Math.round(vh - r.top + 6) + 'px'; pop.style.maxHeight = Math.max(120, Math.min(420, above - 6)) + 'px'; }
  pop.style.left = Math.round(left) + 'px';
  pop.dataset.sprout = (placeBelow ? 't' : 'b') + (align === 'right' ? 'r' : 'l');
}
function popoutClose(opts = {}) {
  const p = pmActive; if (!p) return; pmActive = null;
  if (p.trigger && p.trigger.setAttribute && p.trigger.isConnected) { p.trigger.setAttribute('aria-expanded', 'false'); p.trigger.removeAttribute('aria-controls'); p.trigger.removeAttribute('aria-activedescendant'); }
  const el = p.el; sproutClose(el, () => { if (el.isConnected) el.remove(); });
  if (p.kind === 'menu') menuAnchorEl = null;
  if (opts.restoreFocus !== false) { const t = p.returnFocus || p.trigger; if (t && t.isConnected && typeof t.focus === 'function') { try { t.focus({ preventScroll: true }); } catch (e) { t.focus(); } } }
}
PM51.closePopouts = () => popoutClose({ restoreFocus: false });
const optionNodes = entry => [...entry.el.querySelectorAll('[role="option"]')];
const enabledVisible = entry => optionNodes(entry).filter(n => !n.hidden && n.getAttribute('aria-disabled') !== 'true');
function setActiveOption(entry, index, scroll) {
  optionNodes(entry).forEach(n => n.classList.toggle('is-active', Number(n.dataset.index) === index));
  entry.active = index;
  const node = entry.el.querySelector(`[role="option"][data-index="${index}"]`);
  const owner = entry.searchInput || entry.trigger;
  if (owner && owner.setAttribute && node) owner.setAttribute('aria-activedescendant', node.id);
  if (node && scroll) {
    const top = node.offsetTop, bottom = top + node.offsetHeight, pad = entry.searchInput ? entry.searchInput.parentNode.offsetHeight + 6 : 4;
    if (top - pad < entry.el.scrollTop) entry.el.scrollTop = Math.max(0, top - pad);
    else if (bottom > entry.el.scrollTop + entry.el.clientHeight) entry.el.scrollTop = bottom - entry.el.clientHeight + 4;
  }
}
function moveActive(entry, delta, edge) {
  const nodes = enabledVisible(entry); if (!nodes.length) return;
  let i = nodes.findIndex(n => Number(n.dataset.index) === entry.active);
  if (edge === 'home') i = 0; else if (edge === 'end') i = nodes.length - 1; else i = Math.max(0, Math.min(nodes.length - 1, (i < 0 ? (delta > 0 ? -1 : nodes.length) : i) + delta));
  setActiveOption(entry, Number(nodes[i].dataset.index), true);
}
function commitOption(entry, index) {
  const o = entry.options[index]; if (!o) return;
  if (o.disabled) { showToast('Not available', o.reason || 'Not available here.', 'info', 2600); return; }
  popoutClose({ restoreFocus: true });
  entry.onCommit(o.value, o, index);
}
function filterOptions(entry) {
  const q = String(entry.searchInput.value || '').trim().toLowerCase();
  const before = entry.el.offsetHeight;
  let any = false;
  optionNodes(entry).forEach(n => { const hit = !q || n.textContent.toLowerCase().includes(q); n.hidden = !hit; if (hit) any = true; });
  entry.el.querySelectorAll('.pm51-popout-group').forEach(g => { let sib = g.nextElementSibling, shown = false; while (sib && sib.getAttribute('role') === 'option') { if (!sib.hidden) shown = true; sib = sib.nextElementSibling; } g.hidden = !shown; });
  const empty = entry.el.querySelector('.pm51-popout-empty'); if (empty) empty.hidden = any;
  const first = enabledVisible(entry)[0]; if (first) setActiveOption(entry, Number(first.dataset.index), true); else entry.active = -1;
  positionPopout(entry.el, entry.anchor, { align: entry.align, width: entry.width });
  if (!motionReduced() && Math.abs(entry.el.offsetHeight - before) > 4) { entry.el.classList.remove('is-size-bounce'); void entry.el.offsetWidth; entry.el.classList.add('is-size-bounce'); }
}
function openListPopout({ anchor, trigger, options, current, search, title, width, onCommit, kind = 'dropdown' }) {
  popoutClose({ restoreFocus: false });
  const pop = document.createElement('div'); pop.className = 'pm51-popout pm51-dd-list'; pop.id = POP_ID(); pop.setAttribute('role', 'listbox'); pop.tabIndex = -1; pop.dataset.portalDisplay = 'block'; pop.setAttribute('data-lg-surface', 'menu');
  const groups = [], seen = new Map();
  /* a held-back choice that asks for it (why) says its reason under its name, once for a run held back for the same reason */
  options.forEach((o, i) => { const g = o.group || ''; if (!seen.has(g)) { seen.set(g, groups.length); groups.push({ name: g, items: [] }); } const prev = options[i - 1];
    const why = o.disabled && o.why && o.reason && !(prev && prev.disabled && prev.reason === o.reason) ? o.reason : '';
    groups[seen.get(g)].items.push(Object.assign({ index: i }, o, { why })); });
  const item = o => `<div class="pm51-popout-item${o.why ? ' has-why' : ''}" role="option" id="${pop.id}-${o.index}" data-index="${o.index}" aria-selected="${String(o.value) === String(current) ? 'true' : 'false'}" ${o.disabled ? `aria-disabled="true" data-disabled-reason="${a(o.reason || 'Not available.')}"` : ''}>${o.icon ? `<span class="pm51-popout-icon">${icon(o.icon)}</span>` : ''}<span class="pm51-popout-label">${h(o.label)}</span>${o.meta ? `<span class="pm51-popout-meta">${h(o.meta)}</span>` : ''}<span class="pm51-popout-check">${icon('check')}</span>${o.why ? `<span class="pm51-popout-why">${h(o.why)}</span>` : ''}</div>`;
  pop.innerHTML = (search ? `<div class="pm51-popout-search">${icon('search')}<input type="search" role="combobox" aria-autocomplete="list" aria-controls="${pop.id}" aria-expanded="true" aria-label="${a('Filter ' + (title || 'options'))}" placeholder="${a(title ? 'Search ' + String(title).toLowerCase() : 'Search')}"/></div>` : (title ? `<div class="pm51-popout-title">${h(title)}</div>` : ''))
    + groups.map(g => (g.name ? `<div class="pm51-popout-group" role="presentation">${h(g.name)}</div>` : '') + g.items.map(item).join('')).join('')
    + '<div class="pm51-popout-empty" hidden>No matches</div>';
  document.body.appendChild(pop);
  const entry = { kind, el: pop, trigger, anchor, options, current, onCommit, active: -1, searchInput: pop.querySelector('input'), typeBuf: '', typeAt: 0, returnFocus: trigger, align: 'left', width: Math.max(width || 0, search ? 280 : 220, anchor && anchor.getBoundingClientRect ? anchor.getBoundingClientRect().width : 0) };
  pmActive = entry;
  positionPopout(pop, anchor, { width: entry.width }); entry.at = anchorAt(anchor);
  sproutOpen(pop, anchor);
  if (trigger && trigger.setAttribute) { trigger.setAttribute('aria-expanded', 'true'); trigger.setAttribute('aria-controls', pop.id); }
  const selIdx = options.findIndex(o => String(o.value) === String(current));
  const firstOk = options.findIndex(o => !o.disabled);
  setActiveOption(entry, selIdx >= 0 ? selIdx : firstOk, true);
  pop.addEventListener('pointermove', e => { const it = e.target.closest('[role="option"]'); if (it && Number(it.dataset.index) !== entry.active) setActiveOption(entry, Number(it.dataset.index), false); });
  pop.addEventListener('click', e => { const it = e.target.closest('[role="option"]'); if (!it) return; e.preventDefault(); commitOption(entry, Number(it.dataset.index)); });
  if (entry.searchInput) { entry.searchInput.addEventListener('input', () => filterOptions(entry)); requestAnimationFrame(() => { if (pmActive === entry) entry.searchInput.focus({ preventScroll: true }); }); }
  else if (trigger && typeof trigger.focus === 'function') trigger.focus({ preventScroll: true });
  return pop;
}
function dropdownOpen(trigger) {
  const wrap = trigger.closest('.pm51-dd'), sel = wrap && wrap.querySelector('select'); if (!sel) return;
  if (pmActive && pmActive.trigger === trigger) { popoutClose({ restoreFocus: true }); return; }
  const options = [...sel.options].map(o => ({ value: o.value, label: o.textContent, meta: o.dataset.meta || '', icon: o.dataset.icon || '', group: o.dataset.group || '', disabled: o.dataset.disabled === '1', reason: o.dataset.reason || '', why: o.dataset.why === '1' }));
  const search = sel.dataset.ddSearch === '1' || options.length > 12;
  openListPopout({ anchor: trigger, trigger, options, current: sel.value, search, title: trigger.getAttribute('aria-label') || '', width: Number(sel.dataset.ddWidth) || 0, kind: 'dropdown',
    onCommit: (value, o, index) => {
      if (!sel.isConnected) return;
      const changed = sel.selectedIndex !== index; sel.selectedIndex = index;
      const v = trigger.querySelector('.pm51-dd-value'); if (v) v.textContent = o.label;
      if (changed) sel.dispatchEvent(new Event('change', { bubbles: true }));
    } });
}
PM51.on('dd-open', el => dropdownOpen(el));
/* Picker: a searchable listbox anchored to any button (used by the assistant model / persona pickers). */
PM51.pick = (anchor, { title = '', current = null, items = [], search = true, width = 0, onPick } = {}) => openListPopout({ anchor, trigger: anchor, options: items.map(normOption), current, search, title, width, kind: 'pick', onCommit: value => onPick && onPick(value) });
/* Engine menus: same signature, chat-style sprout menu in body. */
openMenu = function (anchor, items, title = '') {
  if (pmActive && pmActive.kind === 'menu' && anchor && pmActive.anchor === anchor) { popoutClose({ restoreFocus: true }); return null; }
  popoutClose({ restoreFocus: false });
  const pop = document.createElement('div'); pop.className = 'pm51-popout pm51-menu'; pop.id = POP_ID(); pop.setAttribute('role', 'menu'); pop.dataset.portalDisplay = 'block'; pop.setAttribute('data-lg-surface', 'menu');
  pop.innerHTML = (title ? `<div class="pm51-popout-title">${h(title)}</div>` : '') + (items || []).map((it, i) => {
    if (!it) return '';
    if (it.separator) return '<div class="pm51-popout-sep" role="separator"></div>';
    const off = !!(it.disabled || it.ariaDisabled);
    return `<button type="button" class="pm51-popout-item pm51-menu-item${it.danger ? ' is-danger' : ''}" role="menuitem" data-index="${i}" ${off ? `aria-disabled="true" data-disabled-reason="${a(it.meta || 'Unavailable')}" data-pm-hover-label="${a(it.label + ' unavailable')}" data-pm-hover-detail="${a(it.meta || 'Unavailable')}"` : 'data-pm-hover-exempt="menu-item"'}>${icon(it.icon || 'settings')}<span class="pm51-popout-label">${h(it.label)}</span>${it.meta ? `<span class="pm51-popout-meta">${h(it.meta)}</span>` : ''}</button>`;
  }).join('');
  document.body.appendChild(pop);
  const entry = { kind: 'menu', el: pop, trigger: anchor, anchor, items, returnFocus: captureTransientFocus(anchor) || anchor, align: 'right', width: 0 };
  pmActive = entry; menuAnchorEl = anchor || null;
  positionPopout(pop, anchor, { align: 'right' }); entry.at = anchorAt(anchor);
  /* the button says it opens a menu and that the menu is open (N-4: popoutClose wrote aria-expanded="false" on a button
     that had never said it was expanded, so the same button read differently before and after its first use) */
  if (anchor && anchor.setAttribute) { anchor.setAttribute('aria-haspopup', 'menu'); anchor.setAttribute('aria-expanded', 'true'); anchor.setAttribute('aria-controls', pop.id); }
  sproutOpen(pop, anchor);
  pop.addEventListener('click', e => {
    const b = e.target.closest('.pm51-menu-item'); if (!b) return; e.preventDefault();
    const it = items[Number(b.dataset.index)]; if (!it) return;
    if (b.getAttribute('aria-disabled') === 'true') { showToast('Not available', it.meta || 'Unavailable', 'info', 2600); return; }
    popoutClose({ restoreFocus: true }); if (typeof it.onClick === 'function') it.onClick();
  });
  requestAnimationFrame(() => { if (pmActive !== entry) return; const first = pop.querySelector('.pm51-menu-item:not([aria-disabled="true"])'); if (first) first.focus({ preventScroll: true }); });
  return pop;
};
const pm51OriginalClosePopover = closePopover;
closePopover = function (pop, restoreFocus = true) {
  if (pop && pop.classList && pop.classList.contains('pm51-popout')) { if (pmActive && pmActive.el === pop) popoutClose({ restoreFocus }); return; }
  return pm51OriginalClosePopover(pop, restoreFocus);
};
popupReaders.push(() => pmActive ? [{ el: pmActive.el, back: pmActive.returnFocus || pmActive.trigger, close: restore => popoutClose({ restoreFocus: restore }) }] : []);
assistantPick = function (anchor, kind, current, onPick) {
  const items = kind === 'model'
    ? [{ value: 'Default', label: 'Default model', meta: 'Resolver', icon: 'brain' }, ...assistantModelRoutes().map(r => ({ value: r.value, label: r.label, meta: r.providerLabel, icon: 'brain' }))]
    : assistantPersonas().map(name => ({ value: name, label: name, icon: 'user' }));
  PM51.pick(anchor, { title: kind === 'model' ? 'Model & account' : 'Persona', current, items, search: true, onPick });
};
(function installPopoutListeners() {
  const menuKeys = (entry, e) => {
    const items = [...entry.el.querySelectorAll('.pm51-menu-item:not([aria-disabled="true"])')]; if (!items.length) return false;
    let i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown') i = (i + 1) % items.length; else if (e.key === 'ArrowUp') i = (i - 1 + items.length) % items.length; else if (e.key === 'Home') i = 0; else if (e.key === 'End') i = items.length - 1; else return false;
    items[i].focus({ preventScroll: true }); return true;
  };
  document.addEventListener('keydown', e => {
    const p = pmActive; if (!p) return;
    const inside = p.el.contains(e.target) || e.target === p.trigger || (p.anchor && p.anchor.contains && p.anchor.contains(e.target));
    if (!inside) return;
    if (p.kind === 'menu') {
      if (menuKeys(p, e)) { e.preventDefault(); e.stopImmediatePropagation(); return; }
      if (e.key === 'Tab') { popoutClose({ restoreFocus: true }); e.preventDefault(); e.stopImmediatePropagation(); }
      return;
    }
    const inSearch = p.searchInput && e.target === p.searchInput;
    const stop = () => { e.preventDefault(); e.stopImmediatePropagation(); };
    switch (e.key) {
      case 'ArrowDown': moveActive(p, 1); stop(); return;
      case 'ArrowUp': moveActive(p, -1); stop(); return;
      case 'PageDown': moveActive(p, 8); stop(); return;
      case 'PageUp': moveActive(p, -8); stop(); return;
      case 'Home': moveActive(p, 0, 'home'); stop(); return;
      case 'End': moveActive(p, 0, 'end'); stop(); return;
      case 'Enter': if (p.active >= 0) commitOption(p, p.active); stop(); return;
      case ' ': if (!inSearch) { if (p.active >= 0) commitOption(p, p.active); stop(); } return;
      case 'Tab': {
        const selIdx = p.options.findIndex(o => String(o.value) === String(p.current));
        if (p.active >= 0 && p.active !== selIdx) { commitOption(p, p.active); if (inSearch) stop(); return; }
        popoutClose({ restoreFocus: inSearch }); if (inSearch) stop(); return;
      }
      default: {
        if (inSearch || e.ctrlKey || e.metaKey || e.altKey || e.key.length !== 1) return;
        const now = Date.now(); p.typeBuf = (now - p.typeAt < 500 ? p.typeBuf : '') + e.key.toLowerCase(); p.typeAt = now;
        const nodes = enabledVisible(p); const hit = nodes.find(n => n.textContent.trim().toLowerCase().startsWith(p.typeBuf));
        if (hit) setActiveOption(p, Number(hit.dataset.index), true);
        stop();
      }
    }
  }, true);
  document.addEventListener('pointerdown', e => { const p = pmActive; if (!p) return; if (p.el.contains(e.target) || (p.trigger && p.trigger.contains && p.trigger.contains(e.target)) || (p.anchor && p.anchor.contains && p.anchor.contains(e.target))) return; popoutClose({ restoreFocus: false }); }, true);
  /* A scroll closes a menu (or moves a popout) only when it can move what the popout hangs from: the page, or a scroller
     that holds the anchor. Another scroller elsewhere (the chat's transcript following its stream, a list beside it)
     moves nothing under the menu, and closing on it shut the Add account menu just after it opened (FO-123 / batch 10
     landing: the chat's dock auto-scrolled at that moment). FO-147: a list on a page that is not showing, or the Home
     editor laying itself out again about 1.5 s after load, closed a menu just opened in Settings the same way. Even a
     scroll that could move the anchor leaves the popout alone when the anchor stayed where it was placed (a button on
     a bar that stays put while the page under it scrolls); one that did move it closes a menu (it would float away
     from its button) and moves a list with it. */
  const pm51ScrollMoves = (p, t) => !p.anchor || t === document || t === document.documentElement || t === document.body || !t.contains || t.contains(p.anchor);
  document.addEventListener('scroll', e => {
    const p = pmActive; if (!p) return; if (p.el.contains(e.target)) return; if (!pm51ScrollMoves(p, e.target)) return;
    const anchor = p.anchor && p.anchor.isConnected ? p.anchor : null;
    if (anchor) { const now = anchorAt(anchor); if (p.at && now && Math.abs(now.left - p.at.left) < 0.5 && Math.abs(now.top - p.at.top) < 0.5) return; }
    if (p.kind === 'menu' || !anchor) { popoutClose({ restoreFocus: false }); return; }
    positionPopout(p.el, anchor, { align: p.align, width: p.width }); p.at = anchorAt(anchor);
  }, true);
  window.addEventListener('resize', () => popoutClose({ restoreFocus: false }));
  document.addEventListener('focusin', e => { const p = pmActive; if (!p) return; if (p.el.contains(e.target) || e.target === p.trigger || (p.anchor && p.anchor.contains && p.anchor.contains(e.target))) return; popoutClose({ restoreFocus: false }); });
})();
/* Every engine path that still emits a native <select> is upgraded on the way out. */
const pm51OriginalRenderControl = renderControl;
renderControl = function (setting, value) { return PM51.upgradeSelects(pm51OriginalRenderControl(setting, value)); };
const pm51OriginalFormField = formField;
formField = function () { return PM51.upgradeSelects(pm51OriginalFormField.apply(this, arguments)); };
const pm51OriginalInlineSelect = inlineSelect;
inlineSelect = function () { return PM51.upgradeSelects(pm51OriginalInlineSelect.apply(this, arguments)); };
const pm51OriginalOpenDialog = openDialog;
openDialog = function (opts) {
  const overlay = pm51OriginalOpenDialog(opts);
  requestAnimationFrame(() => requestAnimationFrame(() => {
    if (!overlay || !overlay.isConnected) return;
    const active = document.activeElement;
    if (overlay.contains(active) && !(active.closest && active.closest('.dialog-head'))) return;
    const t = overlay.querySelector('[data-autofocus], .dialog-body input:not([type="hidden"]):not(.pm51-dd-native), .dialog-body .pm51-dd-trigger, .dialog-body textarea, .dialog-body button, .dialog-footer .btn.primary, button');
    if (t) { try { t.focus({ preventScroll: true }); } catch (e) { t.focus(); } }
  }));
  return overlay;
};

/* Canonical setting rows inside a manager: the engine row renderer (Details button, id="setting-<id>",
   change-setting handlers) wrapped in a kit section. Wave S routes whole placement sections through
   renderSettingsSection; this primitive covers hand-picked ids (e.g. the Back Seat Driver rows), whose
   rows render as inline rows (first-sentence description) and whose section carries the placement
   section id (id="section-<id>" + data-section-id) when the ids belong to one composed section, so the
   page index, scrollToSection and the scroll spy treat it like any placed section.
   overrides[id].control may substitute a presentation control without changing the key. */
const pm51RowOverrides = {};
PM51.settingRows = (ids, { title, help, overrides = {}, cls, id: sectionId } = {}) => {
  const rows = (ids || []).map(id => {
    const f = findSettingGlobal(id); if (!f) return '';
    const override = overrides[id] || {};
    if (override.control || override.label) pm51RowOverrides[id] = override;
    let setting = f.setting;
    if (override.control) setting = Object.assign({}, setting, { control: override.control });
    if (override.label) setting = Object.assign({}, setting, { label: override.label, o55Label: override.label });
    const section = f.section && f.section.inline ? f.section : Object.assign({ inline: true }, f.section || { id: 'manual', label: title || '' });
    return renderSettingRow(setting, section, f.workspace);
  }).filter(Boolean).join('');
  if (!rows) return '';
  const body = `<div class="pm51-settings-inline pm51-setting-rows"><div class="setting-list">${rows}</div></div>`;
  if (!title) return body;
  const placed = PM51.placement ? PM51.placement.sectionOf((ids || [])[0]) : null;
  const sid = sectionId || (placed && placed.composed && (ids || []).every(id => { const p = PM51.placement.sectionOf(id); return p && p.id === placed.id; }) ? placed.id : '');
  return PM51.section({ title, help, body, cls, id: sid ? 'section-' + sid : '', data: sid ? { 'section-id': sid } : null });
};
/* The engine's refreshSettingRow re-renders a row from the inventory alone; rows drawn through
   PM51.settingRows with a presentation override get their override back (managers that own the
   row, like Back Seat Driver, still wrap this again for their stats).
   While the Details panel is open the engine re-rendered the whole of Settings instead (renderApp soft): the panel
   was torn down and sprang back in over a fading scrim, which read as the screen flashing black on every change made
   in it. Now only the row is swapped (focus stays on the control that was used), and the panel updates in place
   (PM51.syncInspector, kit.d/30-inspector.js). A row in All Settings keeps its list bookkeeping attributes.
   Every row the kit can draw again goes through PM51.swapRow, which patches the row in place (kit.d/28-in-place.js):
   the control that was used keeps focus and hover and runs its own transition (M4, 2026-10-14). */
const pm51OriginalRefreshSettingRow = refreshSettingRow;
let pm51SavedRowProjection = 0;
/* A bridge that already committed and saved a transaction only needs to draw its rows. Saving again for each row
   cloned the entire project repeatedly underneath Customize. The normal row path still persists, and this narrow
   synchronous scope cannot swallow a later input or an asynchronous save. Missing rows wait for their next mount;
   their open Details panel still refreshes, and manager presentation overrides keep their normal row path. */
PM51.refreshSavedRow = id => {
  pm51SavedRowProjection++;
  try { return refreshSettingRow(id); } finally { pm51SavedRowProjection--; }
};
const pm51FocusIndex = el => { const act = document.activeElement; if (!act || !el.contains(act)) return -1; return [...el.querySelectorAll('button, input, select, textarea, [tabindex]')].indexOf(act); };
PM51.swapRow = (el, next) => {
  if (!el || !next) return;
  const at = pm51FocusIndex(el);
  [...el.attributes].forEach(att => { if (att.name.startsWith('data-all-setting') && !next.hasAttribute(att.name)) next.setAttribute(att.name, att.value); });
  el.replaceWith(next);
  if (at >= 0) { const t = [...next.querySelectorAll('button, input, select, textarea, [tabindex]')][at]; if (t) { try { t.focus({ preventScroll: true }); } catch (e) { t.focus(); } } }
};
refreshSettingRow = function (id) {
  const override = pm51RowOverrides[id];
  const el = root.querySelector(`#setting-${cssEscape(id)}`);
  const inspecting = state.detailSetting === id || detailInspectorVisible;
  const own = !!(override && el && el.closest('.pm51-setting-rows'));
  if (!own && !inspecting && !(el && findSettingGlobal(id))) {
    if (pm51SavedRowProjection) return;
    return pm51OriginalRefreshSettingRow.apply(this, arguments);
  }
  if (!pm51SavedRowProjection) saveState();
  if (el) {
    const found = own ? null : findSettingGlobal(id);
    const tpl = document.createElement('template');
    tpl.innerHTML = own ? PM51.settingRows([id], { overrides: { [id]: override } }) : (found ? renderSettingRow(found.setting, found.section, found.workspace) : '');
    PM51.swapRow(el, tpl.content.querySelector('.setting-row'));
  }
  if (inspecting && PM51.syncInspector) PM51.syncInspector();
};
const pm51RefreshPageRow = refreshSettingRow;
refreshSettingRow = function (id) {
  const out = pm51RefreshPageRow.apply(this, arguments);
  const copies = portalRoot().querySelectorAll(`.drawer-wrap:not([data-closing]) [id="setting-${cssEscape(id)}"] > .setting-control`);
  const found = copies.length ? findSettingGlobal(id) : null;
  if (!found) return out;
  const tpl = document.createElement('template');
  tpl.innerHTML = renderSettingRow(found.setting, found.section, found.workspace);
  const fresh = tpl.content.querySelector('.setting-control');
  if (fresh) copies.forEach(control => PM51.swapRow(control, fresh.cloneNode(true)));
  return out;
};

/* A programmatic `select.value = …; dispatchEvent(change)` must keep the trigger label in step. */
document.addEventListener('change', e => {
  const sel = e.target; if (!sel || !sel.classList || !sel.classList.contains('pm51-dd-native')) return;
  const wrap = sel.closest('.pm51-dd'), v = wrap && wrap.querySelector('.pm51-dd-value'), o = sel.options[sel.selectedIndex];
  if (v && o && v.textContent !== o.textContent) v.textContent = o.textContent;
}, true);
/* ---------- side panel (drawer) anatomy ------------------------------- */
const PANEL_ICONS = { providers: 'brain', notifications: 'bell', personas: 'user', 'context-memory': 'memory', goals: 'rocket', servers: 'system', backup: 'archive', doctor: 'shield', updates: 'refresh', permissions: 'lock', 'source-manager': 'branch', skills: 'sliders', plugins: 'brackets', mcp: 'network', commands: 'terminal', testing: 'test', web: 'browser', media: 'image', bsd: 'eye', 'settings-transfer': 'upload', 'project-history': 'history', 'browser-scm': 'browser', toolchain: 'code', 'project-settings': 'settings', 'app-input': 'settings' };
const DOMAIN_ICONS = { general: 'settings', ai: 'brain', code: 'code', memory: 'memory', source: 'branch', projects: 'folder', safety: 'shield', system: 'system', planning: 'map' };
const PANEL_SIZES = { narrow: 420, default: 480, wide: 600 };
/* Hero sheet: identity header (icon tile, eyebrow, title, summary, status token, facts, progress
   rail), body cards that reveal in a stagger once the spring is under way, sticky footer. The
   drawer spring / backdrop fade / material close are the engine's and stay untouched. */
openDrawer = function ({ title, subtitle = '', pill = '', status = null, eyebrow = '', icon: ic = '', summary = '', facts = null, steps = null, tone = '', body = '', primaryLabel = '', onPrimary = null, secondaryLabel = '', onSecondary = null, width = 0, size = '', cls = '', closeLabel = 'Close', over = false, danger = false, mode = '', redraw = null }) {
  const returnTarget = captureTransientFocus();
  /* A sheet opened from another sheet (route Set Up -> sign-in, command -> dry run): the outgoing one stays
     still under the incoming spring instead of sliding away beside it. */
  const prev = over ? null : portalRoot().querySelector('.drawer-wrap.is-open:not([data-closing])');
  if (prev) prev.classList.add('pm51-handoff');
  if (over) closePopups(); else closeOverlay(false);
  const under = over ? topModal() : null;
  const wrap = document.createElement('div'); wrap.className = 'drawer-wrap pm51-drawer-wrap' + (prev ? ' pm51-handoff-in' : ''); wrap._pmReturnFocus = returnTarget; wrap._pmRedraw = redraw; wrap._pmUnder = under; wrap._pmPage = pm51PageOf(returnTarget);
  if (prev) window.setTimeout(() => { prev.remove(); wrap.classList.remove('pm51-handoff-in'); }, motionReduced() ? 0 : 270);
  const secondary = onSecondary ? `<button type="button" class="btn" data-callback="${registerAction(() => { const r = onSecondary(wrap); if (r !== false && wrap.isConnected) closeDrawerWrap(wrap); })}">${h(secondaryLabel || 'Continue')}</button>` : '';
  const primary = onPrimary ? `<button type="button" class="btn ${danger ? 'danger' : 'primary'}" data-callback="${registerAction(() => { const r = onPrimary(wrap); if (r !== false && wrap.isConnected) closeDrawerWrap(wrap); })}">${h(primaryLabel || 'Apply')}</button>` : '';
  const iconName = ic || PANEL_ICONS[state.workspace] || DOMAIN_ICONS[state.domain] || 'settings';
  const statusHtml = status ? (typeof status === 'string' ? PM51.status(status) : PM51.status(status.label, status.tone)) : (pill || '');
  const factsHtml = facts && facts.length ? `<dl class="pm51-hero-facts">${facts.slice(0, 4).map(f => `<div><dt>${h(f.label)}</dt><dd>${h(String(f.value == null ? '—' : f.value))}</dd></div>`).join('')}</dl>` : '';
  const railHtml = steps && steps.items && steps.items.length ? `<ol class="pm51-hero-rail" aria-label="Progress">${steps.items.map((label, i) => `<li class="${i < steps.current ? 'is-done' : i === steps.current ? 'is-current' : ''}" ${i === steps.current ? 'aria-current="step"' : ''}><span>${h(label)}</span></li>`).join('')}</ol>` : '';
  const panelMode = mode || (onPrimary ? 'edit' : 'read');
  const px = Number(width) || PANEL_SIZES[size] || 0;
  wrap.innerHTML = `<aside class="drawer pm51-panel${cls ? ' ' + cls : ''}${tone ? ' tone-' + a(tone) : ''}" tabindex="-1" role="dialog" aria-modal="true" aria-label="${a(title)}" data-mode="${a(panelMode)}" data-size="${a(size || 'default')}" ${px ? `style="width:${px}px"` : ''}>
    <header class="pm51-panel-head pm51-hero${tone ? ' tone-' + a(tone) : ''}">
      <div class="pm51-hero-top"><span class="pm51-hero-icon">${PM51.headGlyph ? PM51.headGlyph(iconName, 22) : icon(iconName)}</span><div class="pm51-panel-copy">${eyebrow ? `<div class="pm51-hero-eyebrow">${h(eyebrow)}</div>` : ''}<div class="pm51-panel-title">${h(title)}</div>${subtitle ? `<div class="pm51-panel-sub">${h(subtitle)}</div>` : ''}</div><button type="button" class="icon-btn pm51-panel-close" data-action="close-overlay" aria-label="Close">${icon('close')}</button></div>
      ${statusHtml ? `<div class="pm51-hero-status">${statusHtml}</div>` : ''}${summary ? `<p class="pm51-hero-summary">${h(summary)}</p>` : ''}${factsHtml}${railHtml}
    </header>
    <div class="pm51-panel-body">${body}</div>
    <footer class="pm51-panel-foot"><button type="button" class="btn" data-action="close-overlay">${h(closeLabel)}</button><span class="pm51-panel-foot-spacer"></span>${secondary}${primary}</footer>
  </aside>`;
  o55cKeep(wrap.innerHTML);
  wrap.querySelectorAll('.pm51-panel-body > *').forEach((n, i) => { n.classList.add('pm51-reveal'); n.style.setProperty('--pm51-i', String(i)); });
  const drawer = wrap.querySelector('.drawer');
  wrap.addEventListener('mousedown', e => { if (e.target === wrap) dismissTop(); });
  portalRoot().append(wrap); if (under) under.inert = true; void wrap.offsetWidth;
  requestAnimationFrame(() => requestAnimationFrame(() => {
    if (!wrap.isConnected) return; wrap.classList.add('is-open');
    if (motionReduced()) wrap.classList.add('is-settled');
    else { window.PM7_MOTION_FINISH(drawer, 'transition', 'transform', () => { if (wrap.isConnected && wrap.classList.contains('is-open')) wrap.classList.add('is-settled'); }); }
    const first = wrap.querySelector('[data-autofocus], .pm51-panel-body input:not(.pm51-dd-native), .pm51-panel-body .pm51-dd-trigger, .pm51-panel-body textarea, .pm51-panel-body button:not(.pm51-panel-close)') || wrap.querySelector('.pm51-panel-body') || wrap;
    if (!first.matches('input, textarea, button, select, [tabindex]')) first.tabIndex = -1;
    try { first.focus({ preventScroll: true }); } catch (e) { first.focus(); }
  }));
  return wrap;
};
PM51.panel = opts => openDrawer(opts);
/* A button already on screen that now waits on what it started (a drawer's primary while a sign-in finishes): the
   system loader at its start (W5; window.PM_PIP_LOADER.busy), aria-busy, unavailable until it ends, optional words
   for the wait; off puts its words back. */
PM51.waitOn = (btn, on, label) => {
  if (!btn) return;
  const LD = window.PM_PIP_LOADER;
  if (on) {
    if (btn.dataset.pm51Busy === '1') return;
    btn._pm51Words = btn.innerHTML;
    if (label) btn.textContent = label;
    btn.setAttribute('aria-disabled', 'true'); btn.dataset.pm51Busy = '1'; btn.dataset.pm51Disabled = '1'; btn.dataset.disabledReason = 'Still waiting.';
    if (LD) LD.busy(btn, true, { motion: 'swing', px: 14 }); else btn.setAttribute('aria-busy', 'true');
    return;
  }
  if (LD) LD.busy(btn, false); else btn.removeAttribute('aria-busy');
  if (btn._pm51Words != null) { btn.innerHTML = btn._pm51Words; btn._pm51Words = null; }
  btn.removeAttribute('aria-disabled'); delete btn.dataset.pm51Busy; delete btn.dataset.pm51Disabled; delete btn.dataset.disabledReason;
};
PM51.panelSection = (title, body, help, { icon: ic, tone } = {}) => `<section class="pm51-panel-card pm51-panel-section${tone ? ' tone-' + a(tone) : ''}"><div class="pm51-pc-head">${ic ? `<span class="pm51-pc-icon">${icon(ic)}</span>` : ''}<div class="pm51-ps-title">${h(title)}</div></div>${help ? `<p class="pm51-ps-help">${h(help)}</p>` : ''}<div class="pm51-pc-body">${body}</div></section>`;
PM51.menu = (anchor, items, title) => openMenu(anchor, items, title || '');
PM51.confirm = (title, message, label, onConfirm, danger) => confirmDialog(title, message, label, onConfirm, !!danger);
PM51.toast = (title, message, type) => showToast(title, message || '', type || 'success');
/* Honest "check" panel: steps with an outcome that never claims a real connection. */
PM51.check = ({ title, subtitle, steps, outcome, tone }) => openDrawer({
  title, subtitle: subtitle || 'Example data only. No real connection is made in this preview.', icon: 'test',
  status: { label: outcome || 'Checked · example data', tone: tone || 'info' },
  body: PM51.panelSection('What was checked', PM51.steps(steps.map(s => Object.assign({ tone: s.tone || 'ready', status: s.status || 'Checked' }, s)))) + PM51.note('This is a concept preview. Nothing was installed, sent, or changed.', 'info')
});
PM51.unavailable = (label, why) => showToast(label + ' is not available yet', why || 'This part of the concept has no live owner behind it.', 'info', 3200);
PM51.form = (fields, values = {}) => fields.map(f => formField(f.label, f.name, values[f.name] != null ? values[f.name] : (f.value != null ? f.value : ''), f)).join('');

/* ---------- action routing ---------------------------------------------- */
const pm51OriginalDispatch = dispatchAction;
dispatchAction = function (action, el, event) {
  if (el && el.dataset && el.dataset.pm51Disabled === '1') { showToast('Not available', el.dataset.disabledReason || 'Not available in this concept preview.', 'info', 2600); return; }
  if (typeof action === 'string' && action.startsWith('pm51-')) {
    if (el && el.getAttribute && el.getAttribute('aria-disabled') === 'true') { showToast('Not available', el.dataset.disabledReason || 'Not available in this concept preview.', 'info', 2600); return; }
    const fn = actions[action.slice(5)];
    if (fn) { fn(el, event); return; }
    if (action === 'pm51-noop') return;
    PM51.unavailable(humanize(action.slice(5)));
    return;
  }
  return pm51OriginalDispatch(action, el, event);
};
const pm51OriginalChange = handleChangeAction;
handleChangeAction = function (action, el) {
  if (typeof action === 'string' && action.startsWith('pm51-')) { const fn = changes[action.slice(5)] || actions[action.slice(5)]; if (fn) fn(el); return; }
  return pm51OriginalChange(action, el);
};
const pm51OriginalInput = handleInputAction;
handleInputAction = function (action, el) {
  if (typeof action === 'string' && action.startsWith('pm51-')) { const fn = inputs[action.slice(5)]; if (fn) fn(el); return; }
  return pm51OriginalInput(action, el);
};

/* ---------- managers registry & re-render ------------------------------ */
PM51.manager = (type, def) => { managers[type] = def; };
const pm51OriginalRenderWorkspace = renderWorkspace;
renderWorkspace = function (workspace, domain) {
  const m = managers[workspace.type];
  if (m) return pm51PlaceInline(workspace, m.render(workspace, domain));
  return pm51OriginalRenderWorkspace(workspace, domain);
};
renderWorkspaceBody = function (workspace, domain) {
  embedMode = true;
  try { const html = renderWorkspace(workspace, domain); return html.includes('pm51-mgr') ? html : narrowManagerMarkup(html); }
  finally { embedMode = false; }
};
pageHeader = function () { return ''; };
/* NP-STATUS: the rail health line and the home attention rows are base-page static markup; the slot is
   spliced in here (the established renderer-wrap pattern) instead of editing the base page. */
const pm51OriginalRenderDomainRail = renderDomainRail;
/* FO-135: the rail's "Project: … · concept fixture" line named the project a second time (the toolbar's project button
   names it and opens the project menu) and showed a demo word; it is left out. */
renderDomainRail = function () {
  return String(pm51OriginalRenderDomainRail.apply(this, arguments)).replace(
    '<div class="side-health">',
    `<div class="side-health pm-has-mark">${PM51.mark('warning', 'attention')}`).replace(/\s*<div class="rail-project">[^<]*<\/div>/, '');
};
const pm51OriginalRenderHome = renderHome;
renderHome = function () {
  /* each attention row's key is read from its own words (the row after the dot): a missing seat is waiting, a test
     that is retrying is recovering, anything else that needs attention is warning */
  const keyFor = (text) => /\bseat\b/i.test(text) ? 'waiting' : /retrying/i.test(text) ? 'recovering' : 'warning';
  return String(pm51OriginalRenderHome.apply(this, arguments)).replace(
    /<span class="status-dot attention"><\/span>/g,
    (m, at, all) => { const end = all.indexOf('</button>', at);
      return `<span class="status-dot attention pm-status-mark" data-status="${keyFor(all.slice(at, end < 0 ? at + 400 : end))}" data-tone="attention" aria-hidden="true"></span>`; });
};

PM51.tab = (id, fallback) => PM51.s().tabs[id] || fallback;
PM51.setTab = (id, tab) => { PM51.s().tabs[id] = tab; };
PM51.sel = (id, fallback) => PM51.s().sel[id] || fallback;
PM51.setSel = (id, value) => { PM51.s().sel[id] = value; };

/* How a manager's redraw lands its page body: replaced here; 28-in-place.js patches a mounted body in place instead, so a
   save (a switch, a choice) never replays the page's entrance (FO-130). */
PM51.commitBody = (body, html) => { body.innerHTML = html; };
PM51.refresh = function (wsId, { swap = true } = {}) {
  popoutClose({ restoreFocus: false });
  const body = root.querySelector(`[data-continuous-workspace-body="${cssEscape(wsId)}"]`);
  const domain = getDomain();
  const ws = body && domain.workspaces.find(w => w.id === wsId);
  if (!body || !ws) { saveState(); renderApp({ soft: !state.home }); return; }
  PM51.commitBody(body, renderContinuousWorkspaceBody(ws, domain));
  body.dataset.workspaceMounted = 'true';
  /* Reduced Motion, the system's or the app's own: a section is simply there (armSectionReveal leaves it so), never
     entered by a refresh (FO-130, astra-review-l1s); a section the commit kept is not entered in any mode (28-in-place.js) */
  const still = motionReduced() || document.documentElement.getAttribute('data-motion') === 'reduced';
  body.querySelectorAll('.manager-section').forEach(sec => { sec.classList.add('section-block', 'is-revealed'); if (still) sec.classList.add('pm51-instant'); });
  body.querySelectorAll('.pm51-settings-inline .settings-section').forEach(sec => sec.classList.add('section-block', 'is-revealed', 'pm51-instant'));
  PM51.applyFilters(body);
  try { syncDetailButtonStates(); } catch (e) { /* inspector chrome is cosmetic here */ }
  const mb = body.querySelector('.manager-body');
  if (mb && swap && !motionReduced()) { const phase = body.dataset.pm51Phase === 'a' ? 'b' : 'a'; body.dataset.pm51Phase = phase; mb.classList.add('tab-swap-' + phase); }
  requestAnimationFrame(() => moveTabInks(measureTabInks(true, body)));
  saveState();
};
PM51.refreshAll = () => { saveState(); renderApp({ soft: !state.home }); };
const pm51Behind = { pages: new Set(), drawing: false };
const pm51PageOf = el => el?.closest?.('.drawer-wrap')?._pmPage || el?.closest?.('[data-continuous-workspace-body]')?.dataset.continuousWorkspaceBody || null;
function pm51DrawPagesBehind() {
  const pages = [...pm51Behind.pages]; pm51Behind.pages.clear();
  pm51Behind.drawing = true;
  try {
    for (const id of pages) if (root.querySelector(`[data-continuous-workspace-body="${cssEscape(id)}"][data-workspace-mounted="true"]`)) PM51.refresh(id, { swap: false });
  } finally { pm51Behind.drawing = false; }
}
const pm51SaveState = saveState;
saveState = function () {
  pm51SaveState.apply(this, arguments);
  const panels = pm51Behind.drawing ? [] : portalRoot().querySelectorAll('.drawer-wrap');
  if (!panels.length) return;
  for (const panel of panels) pm51Behind.pages.add(panel._pmPage || state.workspace);
  if (window.event?.type !== 'input') queueMicrotask(pm51DrawPagesBehind);
};
const pm51CloseDrawerWrap = closeDrawerWrap;
closeDrawerWrap = function () {
  const result = pm51CloseDrawerWrap.apply(this, arguments);
  if (pm51Behind.pages.size) queueMicrotask(pm51DrawPagesBehind);
  return result;
};
document.addEventListener('change', () => { if (pm51Behind.pages.size) queueMicrotask(pm51DrawPagesBehind); });
PM51.go = (domain, workspace, options) => navigate(domain, workspace, options || {});

PM51.on('tab', el => { PM51.setTab(ds(el, 'manager'), ds(el, 'tab')); PM51.refresh(ds(el, 'manager')); });
PM51.on('select', el => { PM51.setSel(ds(el, 'manager'), ds(el, 'id')); state.resourceRosterOpen = false; PM51.refresh(ds(el, 'manager'), { swap: false }); });
PM51.on('go', el => { PM51.go(ds(el, 'domain'), ds(el, 'workspace'), ds(el, 'section') ? { section: ds(el, 'section') } : {}); });
PM51.on('open-detail', el => { openDetailSetting(ds(el, 'setting'), ds(el, 'workspace') || undefined, ds(el, 'section') || undefined); });
PM51.on('noop', () => {});
PM51.on('disabled', el => { showToast('Not available', el.dataset.disabledReason || 'This cannot be changed here.', 'info', 2600); });
/* Narrow hosts: the roster becomes an off-canvas list toggled from the detail head. */
PM51.on('toggle-roster', el => { state.resourceRosterOpen = !state.resourceRosterOpen; const body = el.closest('.manager-body'); if (body) body.classList.toggle('roster-open', state.resourceRosterOpen); });
const applyRosterFilter = el => {
  const roster = el.closest('.resource-roster'), list = roster?.querySelector('.roster-list'); if (!list) return;
  const q = String(el.value || '').toLowerCase(), rows = [...list.querySelectorAll('.resource-row')];
  rows.forEach(row => {
    const extra = row.dataset.filterText || '';
    row.hidden = !!q && !row.textContent.toLowerCase().includes(q) && !extra.toLowerCase().includes(q);
  });
  const empty = !!q && !rows.some(row => !row.hidden);
  let message = roster.querySelector('.pm51-filter-empty');
  if (!message) {
    message = document.createElement('div'); message.className = 'pm51-popout-empty pm51-filter-empty';
    message.textContent = el.placeholder === 'Filter services' ? 'No services match. Clear the filter to see everything.' : 'No matches. Clear the filter to see everything.';
    list.before(message);
  }
  message.hidden = !empty;
  const title = roster.querySelector('.roster-title'); if (title) title.hidden = empty;
};
PM51.applyFilters = scope => { (scope || root).querySelectorAll('input[data-action="pm51-filter"]').forEach(el => { const stored = (PM51.s().filters || {})[ds(el, 'manager')]; if (stored != null && el.value !== stored) el.value = stored; if (el.value) applyRosterFilter(el); }); };
PM51.onInput('filter', el => { PM51.s().filters = PM51.s().filters || {}; PM51.s().filters[ds(el, 'manager')] = el.value; applyRosterFilter(el); });

/* ---------- workspace registry changes -------------------------------- */
(function pm51Registry() {
  const find = id => D.domains.find(d => d.id === id);
  const code = find('code');
  if (code && !code.workspaces.some(w => w.id === 'skills')) {
    const idx = code.workspaces.findIndex(w => w.id === 'toolchain');
    const tool = code.workspaces[idx]; if (tool) tool.label = 'Toolchain';
    code.workspaces.splice(idx + 1, 0,
      { id: 'skills', label: 'Skills', type: 'skills' },
      { id: 'plugins', label: 'Plugins', type: 'plugins' },
      { id: 'mcp', label: 'MCP Servers', type: 'mcp' },
      { id: 'commands', label: 'Commands & Shortcuts', type: 'commands' });
    code.summary = 'Editor, terminal, toolchain, skills, plugins, MCP servers, commands, and testing.';
  }
  const sys = find('system');
  if (sys) {
    const srv = sys.workspaces.find(w => w.id === 'servers');
    if (srv) { srv.label = 'Servers & Remote Access'; srv.type = 'serverLocation'; }
    const backup = sys.workspaces.find(w => w.id === 'backup'); if (backup) backup.label = 'Backup & Restore';
    const doctor = sys.workspaces.find(w => w.id === 'doctor'); if (doctor) doctor.label = 'Readiness & Doctor';
    const order = ['settings-transfer', 'servers', 'backup', 'doctor', 'updates', 'advanced'];
    sys.workspaces.sort((x, y) => { const ix = order.indexOf(x.id), iy = order.indexOf(y.id); return (ix < 0 ? 99 : ix) - (iy < 0 ? 99 : iy); });
    sys.summary = 'Settings transfer, your server and project location, backups, readiness, and updates.';
  }
  const proj = find('projects');
  if (proj) { proj.workspaces = proj.workspaces.filter(w => w.id !== 'project-sync'); proj.summary = 'All project settings, history, and artifacts.'; }
  const mem = find('memory');
  /* FO-167 (2026-11-12): the quiet Memory page is called Memory (PACKET: the Context & Memory launcher, kept as Memory) */
  if (mem) { mem.workspaces = mem.workspaces.filter(w => w.id !== 'owners'); const cm = mem.workspaces.find(w => w.id === 'context-memory'); if (cm) cm.label = 'Memory'; mem.summary = 'Memory, Goals, personas, and crews.'; }
  const src = find('source');
  if (src) { const sm = src.workspaces.find(w => w.id === 'source-manager'); if (sm) sm.label = 'Source Control'; src.summary = 'Version history, code services, repositories, and safety.'; }
  const ai = find('ai'); if (ai) ai.summary = 'AI services, web and media abilities, and the Back Seat Driver.';
})();

const INTROS = {
  notifications: 'Choose where alerts go and what they sound like.',
  providers: 'Install or sign in to the AI services you want to use.',
  web: 'Pick which service searches, reads, and browses the web for you.',
  media: 'Pick which service makes images, speech, video, and documents.',
  bsd: 'A second opinion that watches your work and speaks up when it matters.',
  toolchain: 'Language helpers and formatters that make code easier to write.',
  skills: 'Reusable know-how the assistant can pick up for specific jobs.',
  plugins: 'Add-ons that give the assistant new tools and connections.',
  mcp: 'Connect outside tools and services the assistant can call.',
  commands: 'Type / commands and press keys to do things faster.',
  testing: 'Decide how your work gets checked and how you debug it.',
  'context-memory': 'What Puppet Master remembers between chats.',
  goals: 'Templates and rules for jobs the assistant runs on its own.',
  personas: 'The characters the assistant can play, alone or as a team.',
  'source-manager': 'Keep version history and connect the code services you use.',
  'browser-scm': 'How the built-in browser and code tools rely on each other.',
  'project-settings': 'Every setting for this workspace, in one searchable list.',
  servers: 'Where your workspace lives, where work runs, and which devices reach it.',
  'project-history': 'What happened in this workspace and the files it produced.',
  permissions: 'What the assistant may do on its own, and when it must ask.',
  'settings-transfer': 'Copy settings from another workspace, or save them to a file.',
  backup: 'Protect your work so it can be recovered if something goes wrong.',
  doctor: 'Is everything ready? See what needs attention and fix it.',
  updates: 'Keep Puppet Master current, and go back if you need to.'
};
const pm51OriginalWorkspaceMeta = workspaceMeta;
workspaceMeta = function (workspace, domain) {
  const meta = pm51OriginalWorkspaceMeta(workspace, domain);
  if (INTROS[workspace.id]) meta.description = INTROS[workspace.id];
  return meta;
};
const pm51OriginalAudit = runCompletenessAudit;
runCompletenessAudit = function () {
  const report = pm51OriginalAudit();
  report.unknownWorkspaceTypes = (report.unknownWorkspaceTypes || []).filter(w => !managers[w.type]);
  report.pm51 = { managers: Object.keys(managers), actions: Object.keys(actions).length };
  return report;
};

/* ---------- wave S: canonical settings render inside their managers ------------ */
/* PM51_PLACEMENT (settings_refresh/placement.json, validated at build time) says where each of the
   892 canonical settings lives. The reference pages the engine generated from window.PM12_REFERENCE
   are deleted (two survive, relabelled), the T49 Assistant page is retired, and every manager
   workspace gains synthetic `sections[]` (engine section objects with inline/tab/advanced/composed
   flags) so the engine's own walkers (findSetting, allSettingsCatalog, buildSearchIndex) keep
   finding every id. The manager renderer output is post-processed by pm51PlaceInline, which
   renders those sections through renderSettingsSection inside .pm51-settings-inline. */
const PLACEMENT = typeof PM51_PLACEMENT === 'object' && PM51_PLACEMENT ? PM51_PLACEMENT : null;
const pm51ById = {};          // id -> { id, setting, workspace, domain, section, tab, advanced, composed, page, hand }
const pm51SectionMeta = {};   // section id -> { id, label, workspace, domain, tab, tabLabel, advanced, composed, page }
const pm51SectionObjects = new Map();
const pm51DefaultTabs = {};
const pm51TabOrder = {};
const pm51Report = { ids: 0, placed: 0, built: 0, unplaced: [], deleted: [], retired: [], retiredIds: [], sections: 0 };
let pm51InlineDepth = 0;
const pm51FirstSentence = text => { const m = /\S.*?(?:[.!?](?=\s|$))/.exec(String(text || '')); return m ? m[0].trim() : String(text || '').trim(); };
const pm51GlobRe = glob => new RegExp('^' + String(glob).split('*').map(s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('.*') + '$');
const pm51FindWs = id => { for (const d of D.domains) { const w = d.workspaces.find(x => x.id === id); if (w) return { ws: w, domain: d }; } return null; };

(function pm51Placement() {
  const P = PLACEMENT; const ref = window.PM12_REFERENCE;
  if (!P || !ref || !ref.byCat) return;
  const rows = Object.values(ref.byCat).flatMap(c => c.settings || []);
  const rowById = new Map(rows.map(r => [r.id, r]));
  pm51Report.ids = rows.length;
  const rules = (P.overrides || []).map(r => ({ section: r.section, set: new Set(r.ids || []), re: r.glob ? pm51GlobRe(r.glob) : null }));
  const isReferencePage = w => /-reference$/.test(w.id) && !P.pages[w.id];
  const retired = new Set(P.retire_workspaces || []);
  /* retired rows (P.retire_ids, validated at build time): drawn nowhere, so no search or walker finds them */
  const retiredIds = new Set(P.retire_ids || []);
  /* 1. existing setting objects: reference objects (preferred; the T49 page's copies have no
     description), then retired-page copies for anything the reference pages lack, and the
     hand-rendered rows on the surviving hand pages (those win the placement outright). */
  const refObjects = new Map(), retiredObjects = new Map(), handObjects = new Map();
  for (const d of D.domains) for (const w of d.workspaces) {
    if (!Array.isArray(w.sections)) continue;
    const page = P.pages[w.id];
    for (const s of w.sections) for (const st of s.settings || []) {
      if (!rowById.has(st.id)) continue;
      if (page && page.hand) { if (!handObjects.has(st.id)) handObjects.set(st.id, { setting: st, workspace: w.id, domain: d.id, section: s.id }); }
      else if (w.reference || isReferencePage(w)) { if (!refObjects.has(st.id)) refObjects.set(st.id, st); }
      else if (retired.has(w.id) && !retiredObjects.has(st.id)) retiredObjects.set(st.id, st);
    }
  }
  for (const [id, st] of retiredObjects) if (!refObjects.has(id)) refObjects.set(id, st);
  /* 2. resolve every canonical id: hand-rendered -> first matching rule -> subgroup -> page default */
  const resolve = row => { for (const r of rules) if (r.set.has(row.id) || (r.re && r.re.test(row.id))) return r.section; return P.subgroups[row.cat + '.' + row.sub] || P.page_defaults[row.cat] || null; };
  const bySection = new Map();
  for (const row of rows) {
    if (retiredIds.has(row.id)) { pm51Report.retiredIds.push(row.id); continue; }
    const hand = handObjects.get(row.id);
    if (hand) { pm51ById[row.id] = { id: row.id, setting: hand.setting, hand: true, page: true, workspace: hand.workspace, domain: hand.domain, section: hand.section, tab: null, advanced: false, composed: false }; continue; }
    const sid = resolve(row);
    if (!sid || !P.sections[sid]) { pm51Report.unplaced.push(row.id); continue; }
    let obj = refObjects.get(row.id);
    if (!obj) { obj = typeof D.referenceRow === 'function' ? D.referenceRow(row) : null; if (!obj) { pm51Report.unplaced.push(row.id); continue; } pm51Report.built++; }
    if (!bySection.has(sid)) bySection.set(sid, []);
    bySection.get(sid).push(obj);
  }
  /* 3. hand sections / rows that move into managers */
  const moved = new Map();
  for (const mv of P.hand_moves || []) {
    const f = pm51FindWs(mv.workspace); if (!f || !Array.isArray(f.ws.sections)) continue;
    const add = list => moved.set(mv.to_section, (moved.get(mv.to_section) || []).concat(list));
    if (mv.section) { const i = f.ws.sections.findIndex(s => s.id === mv.section); if (i >= 0) add(f.ws.sections.splice(i, 1)[0].settings || []); }
    for (const id of mv.ids || []) for (const s of f.ws.sections) { const i = (s.settings || []).findIndex(x => x.id === id); if (i >= 0) { add(s.settings.splice(i, 1)); break; } }
  }
  /* 4. synthetic sections */
  for (const [sid, def] of Object.entries(P.sections)) {
    const settings = (moved.get(sid) || []).concat(bySection.get(sid) || []);
    if (!settings.length) continue;
    const manager = P.managers[def.to], page = P.pages[def.to];
    if (!manager && !page) { settings.forEach(st => pm51Report.unplaced.push(st.id)); continue; }
    const domain = manager ? manager.domain : page.domain;
    if (page && def.hand_section) {
      const f = pm51FindWs(def.to); const host = f && (f.ws.sections || []).find(s => s.id === def.hand_section);
      if (host) { if (def.title) host.label = def.title; if (def.help) host.description = def.help; host.settings = (host.settings || []).concat(settings); settings.forEach(st => { if (rowById.has(st.id)) pm51ById[st.id] = { id: st.id, setting: st, hand: false, page: true, workspace: def.to, domain, section: host.id, tab: null, advanced: false, composed: false }; }); continue; }
    }
    const tabLabel = manager && def.tab ? (manager.tabs || {})[def.tab] || def.tab : '';
    const section = { id: sid, label: def.title, eyebrow: manager ? (tabLabel || def.title) : (page.label || ''), description: def.help || '', settings, tab: def.tab || null, tabLabel, inline: !!manager, advanced: !!def.advanced, composed: !!def.composed, order: Number(def.order) || 0, placement: true };
    pm51SectionObjects.set(sid, section);
    pm51SectionMeta[sid] = { id: sid, label: def.title, workspace: def.to, domain, tab: def.tab || null, tabLabel, advanced: !!def.advanced, composed: !!def.composed, page: !manager };
    settings.forEach(st => { if (rowById.has(st.id)) pm51ById[st.id] = { id: st.id, setting: st, hand: false, page: !manager, workspace: def.to, domain, section: sid, tab: def.tab || null, advanced: !!def.advanced, composed: !!def.composed }; });
  }
  pm51Report.sections = pm51SectionObjects.size;
  /* 5. delete reference pages and retired workspaces; rebuild surviving pages; attach manager sections */
  for (const d of D.domains) {
    d.workspaces = d.workspaces.filter(w => { const gone = isReferencePage(w), old = retired.has(w.id); if (gone) pm51Report.deleted.push(w.id); if (old) pm51Report.retired.push(w.id); return !gone && !old; });
    for (const w of d.workspaces) {
      const page = P.pages[w.id], manager = P.managers[w.id];
      const mine = [...pm51SectionObjects.values()].filter(s => P.sections[s.id].to === w.id).sort((x, y) => x.order - y.order);
      if (page) { if (page.label) w.label = page.label; w.sections = (page.hand ? (w.sections || []) : []).concat(mine); }
      else if (manager) { if (mine.length) w.sections = mine; pm51DefaultTabs[w.id] = manager.defaultTab || null; pm51TabOrder[w.id] = Object.keys(manager.tabs || {}); }
    }
    if (!d.workspaces.some(w => w.id === d.defaultWorkspace) && d.workspaces[0]) d.defaultWorkspace = d.workspaces[0].id;
  }
  for (const [id, meta] of Object.entries(P.domain_labels || {})) { const d = D.domains.find(x => x.id === id); if (!d) continue; if (meta.label) d.label = meta.label; if (meta.summary) d.summary = meta.summary; }
  pm51Report.placed = Object.keys(pm51ById).length;
  allSettingsCatalogCache = null; searchIndexDirty = true;
})();

PM51.placement = {
  byId: pm51ById,
  sectionOf: id => { const e = pm51ById[id]; return e && !e.hand ? pm51SectionObjects.get(e.section) || null : null; },
  tabOf: id => { const e = pm51ById[id]; return e ? e.tab : null; },
  sectionMeta: sid => pm51SectionMeta[sid] || null,
  defaultTab: ws => pm51DefaultTabs[ws] || null,
  sectionsFor: (ws, tab, { advanced = null, composed = null } = {}) => [...pm51SectionObjects.values()].filter(s => s.inline && PLACEMENT.sections[s.id].to === ws && (!s.tab || !tab || s.tab === tab) && (advanced === null || !!s.advanced === !!advanced) && (composed === null || !!s.composed === !!composed)).sort((x, y) => x.order - y.order),
  audit: () => {
    const seen = new Map(), duplicates = [], missingTabs = [], perWorkspace = {};
    for (const d of D.domains) for (const w of d.workspaces) for (const s of w.sections || []) for (const st of s.settings || []) {
      if (!pm51ById[st.id]) continue;
      if (seen.has(st.id)) duplicates.push(st.id + ' (' + seen.get(st.id) + ' + ' + w.id + ')'); else seen.set(st.id, w.id);
      perWorkspace[w.id] = (perWorkspace[w.id] || 0) + 1;
      if (s.inline && s.tab && pm51TabOrder[w.id] && !pm51TabOrder[w.id].includes(s.tab)) missingTabs.push(s.id + ' -> ' + w.id + '/' + s.tab);
    }
    const unplaced = pm51Report.unplaced.concat(Object.keys(pm51ById).length ? [] : ['placement did not run']);
    return { ids: pm51Report.ids, placed: seen.size, unplaced, duplicates, missingTabs, sections: pm51Report.sections, built: pm51Report.built, deleted: pm51Report.deleted.slice(), retired: pm51Report.retired.slice(), retiredIds: pm51Report.retiredIds.slice(), perWorkspace };
  }
};
pm51SeedCanonicalValues();

/* Inline rows keep the first sentence of the description (narrow v3 strips it for plain pages). */
const pm51NarrowSettingRow = renderSettingRow;
const pm51PlainSettingRow = typeof narrowOriginalSettingRow === 'function' ? narrowOriginalSettingRow : renderSettingRow;
renderSettingRow = function (setting, section, workspace) {
  if (!(pm51InlineDepth > 0 || (section && section.inline))) return pm51NarrowSettingRow(setting, section, workspace);
  const brief = pm51FirstSentence(setting.description);
  return pm51PlainSettingRow(brief === setting.description ? setting : Object.assign({}, setting, { description: brief }), section, workspace);
};
function pm51RenderInline(ws, sections, { advanced = false } = {}) {
  pm51InlineDepth++;
  try { return `<div class="pm51-settings-inline${advanced ? ' is-advanced' : ''}" data-pm51-inline="${a(ws.id)}">${sections.map((s, i) => renderSettingsSection(s, ws, i)).join('')}</div>`; }
  finally { pm51InlineDepth--; }
}
PM51.settingsSections = (wsId, tab, { advanced = false } = {}) => {
  const f = pm51FindWs(wsId); if (!f) return '';
  const secs = PM51.placement.sectionsFor(wsId, tab || null, { advanced: !!advanced, composed: false });
  return secs.length ? pm51RenderInline(f.ws, secs, { advanced: !!advanced }) : '';
};
/* A manager that wants its own sections after the placed ones leaves PM51.slot() where the placed ones go. */
PM51.slot = () => '<div class="pm51-slot" hidden></div>';
/* Post-process a manager's markup: inline sections go before the view's own slot, else its direct-child Advanced (else
   before the quiet row, else at the end of .pm51-scroll; listDetail views therefore get full-width
   sections below the split); advanced placements become the first child of that Advanced (the view's own
   one, else one Advanced is created). Pages marked
   data-pm51-placed="manual" compose their rows themselves; only composed sections whose ids the
   manager did not render fall back into its Advanced so every id still renders exactly once.
   A view shows one More options: in a list/detail view whose view already has one, the selected item's own More
   options joins it as its first group, under the item's name (pm51OneMore; PM51.swapDetail swaps that group along
   with the detail). Before this, a list/detail view whose only disclosure was the item's got a second one created
   for its project-wide rows (Permissions, Toolchain, Testing, Personas). */
function pm51PlaceInline(workspace, html) {
  const all = (workspace.sections || []).filter(s => s.inline);
  if (typeof html !== 'string' || html.indexOf('pm51-mgr') < 0 || (!all.length && html.indexOf('pm51-advanced') < 0)) return html;
  const tpl = document.createElement('template'); tpl.innerHTML = html;
  const page = tpl.content.querySelector('.pm51-mgr'); if (!page) return html;
  const scroll = page.querySelector('.pm51-scroll'); if (!scroll) return html;
  if (!all.length) { pm51OneMore(scroll); return tpl.innerHTML; }
  const manual = page.dataset.pm51Placed === 'manual';
  const activeBtn = page.querySelector('.pm51-tabs .manager-tab.active');
  const activeTab = activeBtn ? activeBtn.dataset.tab : (PM51.tab(workspace.id, pm51DefaultTabs[workspace.id]) || null);
  const present = id => !!tpl.content.querySelector(`#setting-${cssEscape(id)}, [data-setting-id="${cssEscape(id)}"]`);
  const owns = (page.dataset.pm51Owns || '').split(' ').filter(Boolean);
  const forTab = all.filter(s => !s.tab || !activeTab || s.tab === activeTab).filter(s => !s.composed || !(owns.includes(s.id) || s.settings.some(x => present(x.id))));
  const visible = manual ? [] : forTab.filter(s => !s.advanced);
  const advanced = forTab.filter(s => s.advanced || (manual && s.composed));
  const children = () => [...scroll.children];
  if (visible.length) {
    const holder = document.createElement('template'); holder.innerHTML = pm51RenderInline(workspace, visible, { advanced: false });
    const block = holder.content.firstElementChild;
    const anchor = children().find(n => n.matches('.pm51-slot')) || children().find(n => n.matches('details.pm51-advanced')) || children().find(n => n.matches('.pm51-quiet'));
    if (anchor) scroll.insertBefore(block, anchor); else scroll.appendChild(block);
  }
  children().filter(n => n.matches('.pm51-slot')).forEach(n => n.remove());
  if (advanced.length) {
    /* only the view's own disclosure (a direct child); a selected item's More options inside a list/detail is that
       item's, and project-wide rows must not move with the selection */
    let host = children().find(n => n.matches('details.pm51-advanced'));
    if (!host) {
      const holder = document.createElement('template'); holder.innerHTML = PM51.advanced('');
      host = holder.content.firstElementChild;
      const anchor = children().find(n => n.matches('.pm51-quiet'));
      if (anchor) scroll.insertBefore(host, anchor); else scroll.appendChild(host);
    }
    const body = host.querySelector('.pm51-advanced-body') || host;
    const holder = document.createElement('template'); holder.innerHTML = pm51RenderInline(workspace, advanced, { advanced: true });
    body.insertBefore(holder.content.firstElementChild, body.firstChild);
  }
  pm51OneMore(scroll);
  if (!manual) page.dataset.pm51Placed = 'auto';
  return tpl.innerHTML;
}
/* The selected item's More options (a direct child of its detail) becomes the first group of the view's own, titled
   with the item's name; without a view disclosure it stays where the manager drew it. */
function pm51OneMore(scroll) {
  const view = [...scroll.children].find(n => n.matches('details.pm51-advanced'));
  const own = view && scroll.querySelector('.pm51-split .pm51-detail-content > details.pm51-advanced');
  if (!own) return;
  const titleEl = scroll.querySelector('.pm51-split .pm51-detail-title');
  const first = titleEl && titleEl.firstChild;
  const name = String(first && first.nodeType === 3 ? first.nodeValue : titleEl ? titleEl.textContent : '').trim();
  const ownBody = own.querySelector(':scope > .pm51-advanced-body');
  const group = document.createElement('section');
  group.className = 'panel-card pm51-section o55-item-more'; group.setAttribute('data-o55-item-more', '');
  group.innerHTML = `<div class="pm51-section-head"><div class="pm51-section-copy"><h3 class="pm51-section-title">${h(name || 'This item')}</h3><p class="pm51-section-help">${h(name ? `These apply to ${name} only.` : 'These apply to the chosen item only.')}</p></div></div><div class="pm51-section-body"></div>`;
  const into = group.querySelector('.pm51-section-body');
  while (ownBody && ownBody.firstChild) into.appendChild(ownBody.firstChild);
  own.remove();
  const body = view.querySelector(':scope > .pm51-advanced-body') || view;
  body.insertBefore(group, body.firstChild);
}

/* Engine walkers: any workspace with sections holds settings now. */
findSettingInDomain = function (id, domain) {
  if (!id) return null;
  for (const workspace of domain.workspaces) { if (!Array.isArray(workspace.sections)) continue; const found = findSetting(id, workspace); if (found) return { ...found, workspace }; }
  return null;
};
findSettingGlobal = function (id) {
  if (!id) return null;
  for (const domain of D.domains) for (const workspace of domain.workspaces) { if (!Array.isArray(workspace.sections)) continue; const found = findSetting(id, workspace); if (found) return { ...found, workspace, domain }; }
  return null;
};
const pm51OriginalContinuousSections = continuousWorkspaceSections;
continuousWorkspaceSections = function (workspace) {
  if (workspace.type === 'settings' || !Array.isArray(workspace.sections)) return pm51OriginalContinuousSections(workspace);
  const order = pm51TabOrder[workspace.id] || [];
  const inline = workspace.sections.filter(s => s.inline && !s.advanced)
    .sort((x, y) => ((x.tab ? order.indexOf(x.tab) : -1) - (y.tab ? order.indexOf(y.tab) : -1)) || (x.order - y.order))
    .map(s => ({ id: s.id, label: s.label, tab: s.tab || null, tabLabel: s.tabLabel || '' }));
  return [{ id: `${workspace.id}:main`, label: workspace.label }].concat(inline);
};
renderPageIndexCard = function (workspaces, activeWsId, activeSection) {
  const groups = workspaces.map(w => {
    const sections = domainSectionMap[w.id] || [];
    const title = `<button type="button" class="page-index-title ${w.id === activeWsId ? 'is-current' : ''}" data-action="jump-workspace" data-workspace="${escAttr(w.id)}">${escapeHtml(w.label)}</button>`;
    const main = `${w.id}:main`;
    const tabIds = pm51TabOrder[w.id] || [];
    if (w.type !== 'settings' && !sections.some(s => s.id !== main) && tabIds.length > 1) return title + pm51IndexTabs(w.id, activeWsId, activeSection);
    if (w.type === 'settings' || !sections.some(s => s.id !== main)) {
      return title + sections.filter(s => !(sections.length === 1 && s.id === main)).map(s => `<button type="button" class="index-link ${s.id === activeSection ? 'is-active' : ''}" data-action="scroll-section" data-section="${escAttr(s.id)}" data-workspace="${escAttr(w.id)}">${escapeHtml(s.label)}</button>`).join('');
    }
    const activeTab = PM51.tab(w.id, pm51DefaultTabs[w.id] || null);
    let html = title, lastTab;
    for (const s of sections) {
      if (s.id === main) continue;
      if (s.tab !== lastTab) { lastTab = s.tab; if (s.tab) html += `<div class="pm51-index-caption">${escapeHtml(s.tabLabel || s.tab)}</div>`; }
      const active = s.id === activeSection && (!s.tab || s.tab === activeTab);
      html += `<button type="button" class="index-link ${active ? 'is-active' : ''}" data-action="scroll-section" data-section="${escAttr(s.id)}" data-workspace="${escAttr(w.id)}"${s.tab ? ` data-tab="${escAttr(s.tab)}"` : ''}>${escapeHtml(s.label)}</button>`;
    }
    return html;
  }).join('');
  return `<aside class="page-index" aria-label="On this page"><div class="page-index-card" data-page-index-links>${groups}</div></aside>`;
};
/* A manager with no placed sections (Backup & Restore) had only its title in the page index. It lists its tabs; one
   opens that tab and lands on the manager. The link for the tab on show carries the manager's section id, so the scroll
   spy lights it like any other entry. */
function pm51IndexTabs(wsId, activeWsId, activeSection) {
  const labels = ((PLACEMENT && PLACEMENT.managers[wsId]) || {}).tabs || {}, main = `${wsId}:main`, cur = PM51.tab(wsId, pm51DefaultTabs[wsId] || (pm51TabOrder[wsId] || [])[0]);
  return (pm51TabOrder[wsId] || []).map(t => `<button type="button" class="index-link pm51-index-tab${t === cur && wsId === activeWsId && activeSection === main ? ' is-active' : ''}" data-action="pm51-index-tab" data-workspace="${escAttr(wsId)}" data-tab="${escAttr(t)}" data-section="${t === cur ? escAttr(main) : ''}">${escapeHtml(labels[t] || humanize(t))}</button>`).join('');
}
PM51.syncIndexTabs = wsId => {
  const cur = PM51.tab(wsId, pm51DefaultTabs[wsId] || (pm51TabOrder[wsId] || [])[0]), main = `${wsId}:main`, lit = state.workspace === wsId && state.activeSection[wsId] === main;
  root.querySelectorAll(`.pm51-index-tab[data-workspace="${cssEscape(wsId)}"]`).forEach(b => { const on = b.dataset.tab === cur; b.dataset.section = on ? main : ''; b.classList.toggle('is-active', on && lit); });
};
PM51.on('index-tab', el => {
  const ws = ds(el, 'workspace'), tab = ds(el, 'tab');
  const shown = root.querySelector(`[data-continuous-workspace-body="${cssEscape(ws)}"] .pm51-mgr`);
  if (shown && PM51.tab(ws, pm51DefaultTabs[ws] || null) !== tab) PM51.switchTab(ws, tab); else PM51.setTab(ws, tab);
  state.activeSection[ws] = `${ws}:main`;
  jumpToWorkspace(ws);
  PM51.syncIndexTabs(ws);
});
const pm51OriginalEstimatedHeight = estimatedWorkspaceHeight;
estimatedWorkspaceHeight = function (workspace) {
  const base = pm51OriginalEstimatedHeight(workspace);
  if (workspace.type === 'settings' || !Array.isArray(workspace.sections)) return base;
  const tab = PM51.tab(workspace.id, pm51DefaultTabs[workspace.id] || null);
  const rows = workspace.sections.filter(s => s.inline && !s.advanced && !s.composed && (!s.tab || !tab || s.tab === tab)).reduce((n, s) => n + 64 + (s.settings || []).length * (hostIsNarrow() ? 84 : 47), 0);
  return base + rows;
};
flashSearchHit = function (settingId) {
  const deadline = performance.now() + 1600;
  let lastTop = null, still = 0, centered = false;
  const glow = row => { row.classList.add('is-flash'); window.setTimeout(() => row.classList.remove('is-flash'), 3600); };
  const find = () => root.querySelector(`#setting-${cssEscape(settingId)}`) || root.querySelector(`[data-setting-id="${cssEscape(settingId)}"]`);
  const step = () => {
    const scroller = root.querySelector('#settings-document');
    const row = find();
    const top = scroller ? scroller.scrollTop : 0;
    still = lastTop !== null && Math.abs(top - lastTop) < 1 ? still + 1 : 0;
    lastTop = top;
    if (row && !centered) {
      centered = true;
      const rect = row.getBoundingClientRect(), sc = scroller ? scroller.getBoundingClientRect() : null;
      if (scroller && sc && (rect.top < sc.top || rect.bottom > sc.bottom)) {
        if (PM51.stopLanding) PM51.stopLanding(); /* the row is the target now, not its section */
        const abs = rect.top - sc.top + scroller.scrollTop;
        scroller.scrollTo({ top: Math.max(0, abs - (scroller.clientHeight - rect.height) / 2), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
        still = 0;
      }
    }
    if (row && centered && (still >= 2 || !scroller)) { glow(row); return; }
    if (performance.now() > deadline) { if (row) glow(row); return; }
    window.setTimeout(step, 90);
  };
  window.setTimeout(step, 120);
};
const pm51OriginalAuditWithPlacement = runCompletenessAudit;
runCompletenessAudit = function () { const report = pm51OriginalAuditWithPlacement(); report.placement = PM51.placement.audit(); return report; };
/* Plain pages carry their intro in placement `pages` (a placement.d patch may change it with the page's name). */
Object.entries(PLACEMENT.pages || {}).forEach(([id, p]) => { if (p && p.intro) INTROS[id] = p.intro; });

/* Navigation: a section or setting on another tab switches the tab before the mount; scrolling to a
   section on a tab that is not rendered switches and re-renders synchronously first. */
const pm51OpenAdvancedFor = node => {
  const d = node && node.closest('details.pm51-advanced');
  if (d && !d.open) { if (PM51.fillDisclosure) PM51.fillDisclosure(d); d.open = true; }
};
const pm51OriginalNavigate = navigate;
navigate = function (domainId, workspaceId, options = {}) {
  const meta = options && options.section ? pm51SectionMeta[options.section] : null;
  if (meta && meta.tab && meta.workspace === workspaceId) PM51.setTab(meta.workspace, meta.tab);
  else if (options && options.detailSetting && pm51ById[options.detailSetting]) { const e = pm51ById[options.detailSetting]; if (e.tab && e.workspace === workspaceId) PM51.setTab(e.workspace, e.tab); }
  return pm51OriginalNavigate(domainId, workspaceId, options);
};
const pm51OriginalScrollToSection = scrollToSection;
scrollToSection = function (sectionId, smooth = true) {
  const meta = pm51SectionMeta[sectionId];
  if (meta && !meta.page) {
    const body = mountContinuousWorkspace(meta.workspace);
    /* "not rendered" is the drawn page's tab, not only a missing anchor: an anchor of this group on another tab's page
       (a row of it drawn there) left the page on that tab while the index opened this one (neon-max-16) */
    const drawn = body && [...body.querySelectorAll('.pm51-mgr > .pm51-tabs .manager-tab.active')].find(b => !b.closest('.o55-leaving'));
    if (meta.tab && PM51.tab(meta.workspace, pm51DefaultTabs[meta.workspace] || null) !== meta.tab) PM51.setTab(meta.workspace, meta.tab);
    if (body && ((meta.tab && drawn && drawn.dataset.tab !== meta.tab) || !body.querySelector(`#section-${cssEscape(sectionId)}`))) PM51.refresh(meta.workspace, { swap: false });
    pm51OpenAdvancedFor(root.querySelector(`#section-${cssEscape(sectionId)}`));
  }
  return pm51OriginalScrollToSection(sectionId, smooth);
};
PM51.revealSetting = (id, { detail = false } = {}) => {
  const e = pm51ById[id];
  const f = !e ? findSettingGlobal(id) : null;
  if (!e && !f) return false;
  const domain = e ? e.domain : f.domain.id, workspace = e ? e.workspace : f.workspace.id, section = e ? e.section : f.section.id;
  if (e && e.tab) PM51.setTab(workspace, e.tab);
  navigate(domain, workspace, Object.assign({ section }, detail ? { detailSetting: id } : {}));
  let tries = 0;
  const reveal = () => { const row = root.querySelector(`#setting-${cssEscape(id)}`) || root.querySelector(`[data-setting-id="${cssEscape(id)}"]`); if (row) { pm51OpenAdvancedFor(row); return true; } return ++tries > 24; };
  if (!reveal()) { const timer = window.setInterval(() => { if (reveal()) window.clearInterval(timer); }, 60); }
  flashSearchHit(id);
  return true;
};
const pm51OriginalApplySearchSelection = applySearchSelection;
applySearchSelection = function (p) {
  if (p && p.kind === 'setting' && p.id && PM51.revealSetting(p.id)) return;
  if (p && p.kind === 'provider-model' && p.providerId && p.id) {
    PM51.s().searchExactTarget = { kind: p.kind, providerId: p.providerId, id: p.id };
    if (PM51.revealProviderModel && PM51.revealProviderModel(p.providerId, p.id)) return;
    infoDrawer('Model unavailable', 'The exact model is no longer in the current service list.', [['Service ID', p.providerId], ['Model ID', p.id]]);
    return;
  }
  if (p && (p.kind === 'history-session' || p.kind === 'artifact') && p.id) {
    PM51.s().searchExactTarget = { kind: p.kind, id: p.id };
    if (PM51.revealHistoryObject && PM51.revealHistoryObject(p.kind, p.id)) return;
    infoDrawer('History item unavailable', 'The exact item is no longer in the current workspace history.', [['Kind', p.kind], ['Stable ID', p.id]]);
    return;
  }
  if (p && (p.kind === 'sync-client' || p.kind === 'sync-location') && p.id) {
    PM51.s().searchExactTarget = { kind: p.kind, id: p.id };
    infoDrawer('Project Sync item unavailable', 'This search record has no verified identity in the current Servers & Project view. Refresh the owner list before opening it.',
      [['Stable ID', p.id], ['Kind', p.kind], ['Status', 'Unavailable']]);
    return;
  }
  return pm51OriginalApplySearchSelection(p);
};

/* ---------- exact landings: hydrate everything above the target first -- */
/* Workspaces above the target are lazy placeholders with estimated heights. A smooth scroll to
   an estimated offset then drifted while those blocks hydrated mid-flight (measured: Doctor landed
   ~870 px low and the scroll spy lit the wrong tab). Mount the preceding blocks synchronously so the
   offset is exact; blocks below stay lazy. Cross-domain landings (behavior 'auto') are instant. */
const pm51MountPreceding = wsId => {
  const domain = getDomain(); const ids = domain.workspaces.map(w => w.id); const idx = ids.indexOf(wsId);
  for (let i = 0; i < idx; i++) mountContinuousWorkspace(ids[i]);
};
const pm51OriginalJump = jumpToWorkspace;
jumpToWorkspace = function (wsId, behavior) {
  pm51MountPreceding(wsId);
  const scroller = root.querySelector('#settings-document');
  if (behavior === 'auto' && scroller) {
    const prev = scroller.style.scrollBehavior; scroller.style.scrollBehavior = 'auto';
    try { return pm51OriginalJump(wsId, 'auto'); } finally { requestAnimationFrame(() => { scroller.style.scrollBehavior = prev; }); }
  }
  return pm51OriginalJump(wsId, behavior);
};

/* ---------- re-renders keep the reader's place ------------------------ */
/* A redraw that is not a navigation updates the page in place (kit.d/28-in-place.js), and the reader's place, the end
   space and the active section have one owner, kit.d/27-place.js. (This block used to render softly and put the
   active workspace back at its old offset by number, three times, before late rows had arrived: M4, 2026-10-14.) */
/* Sticky rosters need the scroller height as a CSS variable (the settings host is only an
   inline-size container, so cqh is unavailable). */
let pm51RosterFitObserver = null, pm51RosterFitTarget = null;
function installRosterFit() {
  const scroller = root.querySelector('#settings-document'); if (!scroller) return;
  if (pm51RosterFitTarget === scroller || typeof ResizeObserver !== 'function') return;
  if (pm51RosterFitObserver) pm51RosterFitObserver.disconnect();
  /* The document has no border or padding. Its delivered content box is the client height without a forced layout.
     Keep the prior height across chapter replacement; an unchanged value must not restyle every Settings row. */
  pm51RosterFitObserver = new ResizeObserver(entries => {
    const entry = entries.find(e => e.target === scroller); if (!entry || !scroller.isConnected) return;
    const height = Math.round(entry.contentRect.height) + 'px';
    if (root.style.getPropertyValue('--pm51-doc-h') !== height) root.style.setProperty('--pm51-doc-h', height);
  });
  pm51RosterFitObserver.observe(scroller); pm51RosterFitTarget = scroller;
}
const pm51OriginalAfterRender = afterRender;
afterRender = function () {
  popoutClose({ restoreFocus: false });
  try { installRosterFit(); } catch (e) { /* cosmetic */ }
  return pm51OriginalAfterRender.apply(this, arguments);
};
if (window.PM12_KIMI && typeof window.PM12_KIMI === 'object') window.PM12_KIMI.renderApp = (...args) => renderApp(...args);
const pm51OriginalBoot = boot;
boot = function () { const r = pm51OriginalBoot.apply(this, arguments); if (window.PM12_KIMI && typeof window.PM12_KIMI === 'object') window.PM12_KIMI.renderApp = (...args) => renderApp(...args); return r; };

/* ---------- motion: no blank frames ----------------------------------- */
let pm51ClassifyReveal = null;
armSectionReveal = function () {
  if (pm51ClassifyReveal) { pm51ClassifyReveal.disconnect(); pm51ClassifyReveal = null; }
  if (revealObserver) { revealObserver.disconnect(); revealObserver = null; }
  try { PM51.applyFilters(root); } catch (e) { /* filters are a convenience; never block reveal */ }
  /* reduced motion, the system's or the app's own Reduce motion: every section is simply there */
  if (o55Still()) {
    root.querySelectorAll('.will-reveal').forEach(node => { node.classList.remove('will-reveal'); node.classList.add('is-revealed', 'pm51-instant'); });
    return;
  }
  const nodes = root.querySelectorAll('.section-block, .settings-section, .manager-section');
  if (!nodes.length) return;
  const scroller = root.querySelector('#settings-document');
  /* Intersection entries carry the positions from the completed layout. Reading every section's rectangle in a
     ResizeObserver still forced a second layout after another observer's write, and rendered distant contained
     sections just to classify them. Initially visible sections stay fully painted; the same 260 ms reveal arms
     only sections beyond the viewport, before the reader can reach them. */
  const shown = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add('is-revealed'); entry.target.classList.remove('will-reveal'); shown.unobserve(entry.target);
    }
  }, { threshold: 0.04 });
  revealObserver = shown;
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      const node = entry.target;
      observer.unobserve(node);
      if (!node.isConnected) continue;
      node.classList.add('section-block');
      if (entry.boundingClientRect.top < (entry.rootBounds ? entry.rootBounds.bottom : window.innerHeight + 120)) {
        node.classList.add('is-revealed', 'pm51-instant'); node.classList.remove('will-reveal');
      } else {
        node.classList.add('will-reveal'); shown.observe(node);
      }
    }
  }, { root: scroller, rootMargin: '0px 0px 120px 0px', threshold: 0.04 });
  /* The 120 px margin is only the initial classification, as before. Later scroll reveals keep the original
     viewport threshold, so their full motion is visible instead of finishing before the section enters view. */
  pm51ClassifyReveal = observer;
  nodes.forEach(node => { if (!node.classList.contains('is-revealed')) observer.observe(node); });
};

/* ---------- setting Details inspector ---------------------------------- */
function pm51ValueText(setting) {
  const v = settingValue(setting);
  if (v === true) return 'On'; if (v === false) return 'Off';
  if (v == null || v === '') return 'Not set';
  if (Array.isArray(v)) return v.length ? v.map(x => typeof x === 'object' ? JSON.stringify(x) : String(x)).join(', ') : 'None';
  if (typeof v === 'object') return JSON.stringify(v);
  return String(v);
}
renderDetailInspectorBody = function (setting, section, workspace) {
  const d = setting.detail || {};
  const block = (title, text) => text ? `<section class="pm51-panel-section"><div class="pm51-ps-title">${h(title)}</div><p class="pm51-ps-text">${h(text)}</p></section>` : '';
  const changed = state.changed[setting.id];
  return `<div class="detail-head pm51-panel-head"><div class="pm51-panel-copy"><div class="pm51-panel-title">${h(setting.label)}</div><div class="pm51-panel-sub">${h(section.label)}${changed ? ' · Changed in this project' : ''}</div></div><button type="button" class="icon-btn pm51-panel-close" data-action="close-details" aria-label="Close explanation">${icon('close')}</button></div>
    <div class="detail-body pm51-panel-body">
      <section class="pm51-panel-section pm51-current"><div class="pm51-ps-title">Current value</div><div class="pm51-current-value">${h(pm51ValueText(setting))}</div>${d.recommended || setting.recommended ? `<div class="pm51-ps-help">Recommended: ${h(String(d.recommended || setting.recommended))}</div>` : ''}</section>
      ${block('What it does', d.what)}
      ${block('Why you might change it', d.why)}
      ${d.example ? `<section class="pm51-panel-section"><div class="pm51-ps-title">Example</div><div class="pm51-example">${h(d.example)}</div></section>` : ''}
      ${block('Applies to', d.applies)}
      ${d.notes ? block('Good to know', d.notes) : ''}
      ${d.related && d.related.length ? `<section class="pm51-panel-section"><div class="pm51-ps-title">Related settings</div><div class="related-links pm51-related">${d.related.map(r => `<button type="button" data-action="search-related" data-query="${a(r)}">${h(r)}</button>`).join('')}</div></section>` : ''}
      <div class="pm51-panel-quiet"><button type="button" class="btn small" data-action="reset-setting" data-setting="${a(setting.id)}">${icon('restore')}<span>Reset to default</span></button><span class="pm51-tech-inline">${h(setting.id)}</span></div>
    </div>`;
};

/* ---------- All Project Settings: virtualized, page-scrolled ----------- */
/* 892 rows drawn one after another made a page over 100,000px tall: History & Artifacts, the page after it, could only
   be reached by the index, and the list jumped while scrolling, because rows not measured yet were counted at 116px
   and every redraw of the visible window moved the rows above it by the difference. Now:
   - while nothing is searched or filtered, each category is one line (its name and how many settings it holds) that
     opens in place; a search, a filter or "Changed only" shows every match, opened;
   - rows not measured yet are counted at the average height of the rows measured so far;
   - each redraw keeps the row at the top of the view exactly where it was (a clicked category heading stays under the
     pointer), so nothing moves unless you scroll. */
const CATEGORY_TITLES = () => new Map((window.PM12_REFERENCE && window.PM12_REFERENCE.categories || []).map(c => [c.id, c.title]));
const pm51AllOpen = () => { const s = PM51.s(); if (!Array.isArray(s.allOpen)) s.allOpen = []; return s.allOpen; };
const pm51AllFiltering = () => !!(String(allSettingsView.query || '').trim() || allSettingsView.changedOnly || ['category', 'exposure', 'control', 'applicability', 'ownerStatus', 'resultType'].some(k => allSettingsView[k] && allSettingsView[k] !== 'all'));
function pm51AllRows() {
  const order = new Map((window.PM12_REFERENCE && window.PM12_REFERENCE.categories || []).map((c, i) => [c.id, i]));
  const entries = allSettingsFiltered().filter(e => !allSettingsView.changedOnly || state.changed[e.setting.id]);
  if (!allSettingsView.query.trim()) entries.sort((x, y) => ((order.has(x.category) ? order.get(x.category) : 99) - (order.has(y.category) ? order.get(y.category) : 99)) || x.setting.label.localeCompare(y.setting.label));
  else entries.sort((x, y) => ((order.has(x.category) ? order.get(x.category) : 99) - (order.has(y.category) ? order.get(y.category) : 99)));
  const rows = []; let current = null; const titles = CATEGORY_TITLES();
  const counts = new Map(); entries.forEach(e => counts.set(e.category, (counts.get(e.category) || 0) + 1));
  const filtering = pm51AllFiltering(), open = new Set(pm51AllOpen());
  for (const e of entries) {
    const shown = filtering || open.has(e.category);
    if (e.category !== current) { current = e.category; rows.push({ header: true, key: '#' + current, category: current, title: titles.get(current) || humanize(current), count: counts.get(current), open: shown, fixed: filtering }); }
    if (shown) rows.push(e);
  }
  return rows;
}
let pm51AvgRow = { sum: 0, n: 0 };
function pm51Height(row) {
  if (row.header) return allSettingsView.heights.get(row.key) || (row.open ? 58 : 50);
  const measured = allSettingsView.heights.get(row.setting.id); if (measured) return measured;
  return pm51AvgRow.n >= 4 ? pm51AvgRow.sum / pm51AvgRow.n : allSettingsEstimatedHeight(row);
}
function pm51Prefix(rows) { const p = [0]; for (const r of rows) p.push(p[p.length - 1] + pm51Height(r)); return p; }
function pm51RowHtml(row, index, workspace) {
  if (row.header) {
    const inner = `${row.fixed ? '' : icon('chevron')}<span class="pm51-cat-title">${h(row.title)}</span><span class="pm51-cat-count">${row.count} ${row.count === 1 ? 'setting' : 'settings'}</span>`;
    return row.fixed
      ? `<div class="pm51-cat-head is-open is-fixed" data-all-setting-key="${a(row.key)}" data-all-setting-index="${index}">${inner}</div>`
      : `<button type="button" class="pm51-cat-head${row.open ? ' is-open' : ''}" data-action="pm51-all-cat" data-cat="${a(row.category)}" aria-expanded="${row.open ? 'true' : 'false'}" data-all-setting-key="${a(row.key)}" data-all-setting-index="${index}">${inner}</button>`;
  }
  return allSettingsRowHtml(row, index, workspace);
}
renderAllSettingsSection = function (workspace) {
  const rows = pm51AllRows(), prefix = pm51Prefix(rows), end = Math.min(rows.length, 24);
  const catalog = allSettingsCatalog(), titles = CATEGORY_TITLES();
  const facet = (values, current, label, filter, aria, format = humanize) => PM51.dropdown(current || 'all', [{ value: 'all', label }].concat([...new Set(values)].sort().map(v => ({ value: v, label: format(v) }))), { action: 'all-settings-filter', data: { filter }, label: aria, width: 170 });
  const categories = facet(catalog.map(x => x.category), allSettingsView.category, 'All categories', 'category', 'Category', v => titles.get(v) || humanize(v));
  const show = PM51.dropdown(allSettingsView.exposure || 'all', [['all', 'Show: All'], ['simple', 'Show: Common'], ['advanced', 'Show: Advanced']], { action: 'all-settings-filter', data: { filter: 'exposure' }, label: 'Show', width: 150 });
  const more = allSettingsView.moreFilters ? `<div class="pm51-facets-more">
      ${facet(catalog.map(x => x.control), allSettingsView.control, 'All control types', 'control', 'Control type')}
      ${facet(catalog.flatMap(x => x.applicability), allSettingsView.applicability, 'All applicability', 'applicability', 'Applicability')}
      ${facet(catalog.map(x => x.ownerStatus), allSettingsView.ownerStatus, 'All owner statuses', 'ownerStatus', 'Owner status')}
      ${facet(catalog.map(x => x.resultType), allSettingsView.resultType, 'All result types', 'resultType', 'Result type')}
      <label class="pm51-facet-check"><input type="checkbox" data-action="pm51-all-show-ids" ${allSettingsView.showIds ? 'checked' : ''}/> Show setting IDs</label>
    </div>` : '';
  return `<section class="settings-section all-settings-catalog pm51-all${allSettingsView.showIds ? ' pm51-show-ids' : ''}" id="section-all-settings" data-section-id="all-settings">
    <div class="pm51-facets" data-pm51-facets>
      <div class="pm51-facets-main">
        <label class="pm51-facet-search">${icon('search')}<input class="text-control all-settings-query" data-action="all-settings-query" value="${a(allSettingsView.query)}" placeholder="Search settings" aria-label="Search settings"/></label>
        ${categories}
        ${show}
        <label class="pm51-facet-check"><input type="checkbox" data-action="pm51-all-changed" ${allSettingsView.changedOnly ? 'checked' : ''}/> Changed only</label>
        <button type="button" class="pm51-link" data-action="pm51-all-more">${allSettingsView.moreFilters ? 'Fewer filters' : 'More filters'}</button>
      </div>${more}
      <div class="pm51-facets-count"><span data-all-settings-count aria-live="polite">${pm51AllCountText(rows)}</span><span class="pm51-facets-current" data-pm51-current-group></span><button type="button" class="pm51-link" data-action="pm51-all-cats" data-pm51-all-cats ${pm51AllFiltering() ? 'hidden' : ''}>${pm51AllOpen().length ? 'Close every category' : 'Open every category'}</button></div>
    </div>
    <div class="all-settings-viewport pm51-all-viewport" data-all-settings-viewport><div class="all-settings-spacer" data-all-settings-spacer><div class="all-settings-window" data-all-settings-window>${renderAllSettingsWindow(rows, 0, end, prefix, workspace)}</div></div></div>
    ${rows.length ? '' : '<div class="all-settings-empty">No settings match. Clear the filters to see everything.</div>'}
    <div class="pm51-quiet"><button type="button" class="pm51-link" data-action="clear-all-settings-filters">Clear filters</button><button type="button" class="pm51-link" data-action="pm51-all-reset">Reset all to defaults</button><button type="button" class="pm51-link" data-action="pm51-all-export">Export list</button></div>
  </section>`;
};
function pm51AllCountText(rows) {
  const n = rows.filter(r => r.header).reduce((t, r) => t + (r.count || 0), 0), cats = rows.filter(r => r.header).length;
  return pm51AllFiltering() ? `${n} of ${allSettingsCatalog().length} settings match` : `${n} settings in ${cats} categories`;
}
renderAllSettingsWindow = function (rows, start, end, prefix, workspace) {
  const top = Math.max(0, prefix[start] || 0), bottom = Math.max(0, (prefix[rows.length] || 0) - (prefix[end] || 0));
  return `<div class="all-settings-virtual-pad" aria-hidden="true" style="height:${top}px"></div>${rows.slice(start, end).map((row, i) => pm51RowHtml(row, start + i, workspace)).join('')}<div class="all-settings-virtual-pad" aria-hidden="true" style="height:${bottom}px"></div>`;
};
/* The row at the top of the view (or a given one) and where it sits, before a redraw; put back exactly after it. */
const pm51AllKey = n => n.dataset.allSettingKey || n.dataset.allSettingId;
function pm51AllAnchor(windowEl, scroller, key) {
  const top = scroller.getBoundingClientRect().top;
  const nodes = [...windowEl.querySelectorAll('.setting-row, .pm51-cat-head')];
  const n = key ? nodes.find(x => pm51AllKey(x) === key) : nodes.find(x => x.getBoundingClientRect().bottom > top + 1);
  return n ? { key: pm51AllKey(n), at: n.getBoundingClientRect().top } : null;
}
function pm51AllRestore(windowEl, scroller, anchor) {
  if (!anchor) return;
  const n = [...windowEl.querySelectorAll('.setting-row, .pm51-cat-head')].find(x => pm51AllKey(x) === anchor.key); if (!n) return;
  const delta = n.getBoundingClientRect().top - anchor.at;
  if (Math.abs(delta) < .5) return;
  const prev = scroller.style.scrollBehavior; scroller.style.scrollBehavior = 'auto';
  scroller.scrollTop += delta; scroller.style.scrollBehavior = prev;
}
let pm51AllScroller = null, pm51AllScrollHandler = null, pm51AllFrame = 0, pm51AllHold = null;
refreshAllSettingsVirtual = function (resetScroll = false) {
  const viewport = root.querySelector('[data-all-settings-viewport]'), scroller = root.querySelector('#settings-document');
  if (!viewport || !scroller) return;
  const generation = ++allSettingsView.generation;
  const windowEl = viewport.querySelector('[data-all-settings-window]'), count = root.querySelector('[data-all-settings-count]'), current = root.querySelector('[data-pm51-current-group]');
  const rows = pm51AllRows(), prefix = pm51Prefix(rows);
  const viewportTop = viewport.getBoundingClientRect().top - scroller.getBoundingClientRect().top + scroller.scrollTop;
  if (resetScroll) { allSettingsView.start = -1; allSettingsView.end = -1; pm51AllHold = null; if (scroller.scrollTop > viewportTop) scroller.scrollTop = Math.max(0, viewportTop - 120); }
  const offset = Math.max(0, scroller.scrollTop - viewportTop);
  const visibleStart = allSettingsIndexAt(prefix, offset), start = Math.max(0, visibleStart - 4), end = Math.min(rows.length, allSettingsIndexAt(prefix, offset + scroller.clientHeight) + 6);
  const workspace = getWorkspace(getDomain(), 'project-settings');
  if (windowEl && (start !== allSettingsView.start || end !== allSettingsView.end || resetScroll)) {
    const anchor = resetScroll ? null : pm51AllAnchor(windowEl, scroller, pm51AllHold);
    allSettingsView.start = start; allSettingsView.end = end; windowEl.innerHTML = renderAllSettingsWindow(rows, start, end, prefix, workspace);
    pm51AllRestore(windowEl, scroller, anchor);
    requestAnimationFrame(() => {
      if (generation !== allSettingsView.generation || !windowEl.isConnected) return;
      let changed = false;
      for (const node of windowEl.querySelectorAll('.setting-row, .pm51-cat-head')) {
        const style = getComputedStyle(node), height = node.getBoundingClientRect().height + (parseFloat(style.marginTop) || 0) + (parseFloat(style.marginBottom) || 0);
        const key = pm51AllKey(node);
        if (!key || !Number.isFinite(height) || height <= 0) continue;
        const was = allSettingsView.heights.get(key) || 0;
        if (Math.abs(was - height) > .5) {
          if (!node.classList.contains('pm51-cat-head')) { if (was) pm51AvgRow.sum -= was; else pm51AvgRow.n++; pm51AvgRow.sum += height; }
          allSettingsView.heights.set(key, height); changed = true;
        }
      }
      if (changed) { allSettingsView.start = -1; requestAnimationFrame(() => { if (generation === allSettingsView.generation) refreshAllSettingsVirtual(false); }); }
      else pm51AllHold = null;
    });
  }
  if (count) count.textContent = pm51AllCountText(rows);
  const cats = root.querySelector('[data-pm51-all-cats]'); if (cats) { cats.hidden = pm51AllFiltering(); cats.textContent = pm51AllOpen().length ? 'Close every category' : 'Open every category'; }
  if (current) { let title = ''; for (const r of rows.slice(0, visibleStart + 1)) if (r.header) title = r.title; current.textContent = title && offset > 0 ? 'In: ' + title : ''; }
};
setupAllSettingsVirtual = function () {
  const viewport = root.querySelector('[data-all-settings-viewport]'), scroller = root.querySelector('#settings-document');
  if (!viewport || !scroller) return;
  if (pm51AllScroller && pm51AllScrollHandler) pm51AllScroller.removeEventListener('scroll', pm51AllScrollHandler);
  pm51AllScrollHandler = () => { if (pm51AllFrame) return; pm51AllFrame = requestAnimationFrame(() => { pm51AllFrame = 0; refreshAllSettingsVirtual(false); }); };
  pm51AllScroller = scroller; scroller.addEventListener('scroll', pm51AllScrollHandler, { passive: true });
  if (allSettingsResizeObserver) allSettingsResizeObserver.disconnect();
  if (typeof ResizeObserver === 'function') {
    let priorWidth = viewport.clientWidth;
    allSettingsResizeObserver = new ResizeObserver(() => { const next = viewport.clientWidth; if (next !== priorWidth) { priorWidth = next; allSettingsView.heights.clear(); pm51AvgRow = { sum: 0, n: 0 }; allSettingsView.start = -1; requestAnimationFrame(() => refreshAllSettingsVirtual(false)); } });
    allSettingsResizeObserver.observe(viewport);
  }
  allSettingsView.start = -1; refreshAllSettingsVirtual(false);
};
/* A category heading opens or closes its rows in place and stays under the pointer. */
PM51.on('all-cat', el => {
  const cat = ds(el, 'cat'), list = pm51AllOpen(), i = list.indexOf(cat);
  if (i >= 0) list.splice(i, 1); else list.push(cat);
  saveState(); pm51AllHold = '#' + cat; allSettingsView.start = -1; refreshAllSettingsVirtual(false);
  const again = root.querySelector(`.pm51-cat-head[data-cat="${cssEscape(cat)}"]`); if (again) { try { again.focus({ preventScroll: true }); } catch (e) { again.focus(); } }
});
PM51.on('all-cats', () => {
  const s = PM51.s(); s.allOpen = pm51AllOpen().length ? [] : [...new Set(allSettingsCatalog().map(x => x.category))];
  saveState(); refreshAllSettingsVirtual(true);
});
PM51.on('all-more', () => { allSettingsView.moreFilters = !allSettingsView.moreFilters; PM51.refresh('project-settings', { swap: false }); });
PM51.on('all-changed', el => { allSettingsView.changedOnly = !!el.checked; refreshAllSettingsVirtual(true); });
PM51.on('all-show-ids', el => { allSettingsView.showIds = !!el.checked; root.querySelector('.pm51-all')?.classList.toggle('pm51-show-ids', allSettingsView.showIds); });
/* The restore transaction owns its outcome message, including the accepted receipt. A caller must never add a
   success after a refusal, or a second success after the owner has already reported the completed restore. */
PM51.on('all-reset', () => confirmDialog('Reset every setting to its default?', 'Every project setting goes back to its default value. You can change them again afterwards.', 'Reset all', () => o55AfterPaint(restoreAllProjectDefaults), true));
PM51.on('all-export', () => { const rows = allSettingsCatalog(); infoDrawer('Export settings list', 'A secret-free list of every setting and its current value, ready to save.', [['Settings', String(rows.length)], ['Format', 'JSON · no secrets'], ['Scope', 'This project']], { intro: 'Exporting stays local. Credentials are never included.' }); });

/* Manager-scoped CSS: each manager file may add a few rules without touching styles.css. */
const pm51StyleChunks = [];
PM51.style = css => { pm51StyleChunks.push(css); let el = document.getElementById('pm51-managers-css'); if (!el) { el = document.createElement('style'); el.id = 'pm51-managers-css'; document.head.appendChild(el); } el.textContent = pm51StyleChunks.join('\n'); };
PM51.icon = icon;
PM51.h = h; PM51.a = a;
window.PM51 = PM51;
