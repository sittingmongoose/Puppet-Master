/* O55 · settings that a manager draws itself. Many inventory rows are not preferences that belong in a list of rows:
   they are the manager's own search box, sort menu, "show" filter, a per-item switch, a toolbar button, or a field of
   one account. A manager draws those where they belong, bound to the same setting id, so search, Details, reset and
   All Project Settings keep working, and the row is not drawn a second time underneath (its placement section is
   `composed`, and the kit's placement pass skips a composed section whose ids the manager already drew).
   - PM51.bound.* draw bound controls; each carries data-setting-id so search can point at it;
   - PM51.watch(id, fn) lets a manager react when a bound value changes (re-sort, re-filter, redraw);
   - rows.json `when` shows a row only when another setting makes it matter, and hides it (by height) otherwise. */

const o55Watchers = {};
PM51.watch = (id, fn) => { (o55Watchers[id] = o55Watchers[id] || []).push(fn); };
function o55Notify(id, value) {
  (o55Watchers[id] || []).forEach(fn => { try { fn(value); } catch (e) { /* a watcher never blocks a save */ } });
  o55SyncDependents(id);
}
PM51.value = id => { const f = findSettingGlobal(id); return f ? settingValue(f.setting) : undefined; };
PM51.adoptValue = (id, saved) => {
  const s = PM51.setting(id);
  if (!s || saved === undefined || (state.changed || {})[id] || String(saved) === String(settingValue(s))) return true;
  return !!window.PM7_SETTINGS_TOME.shellProject() && commitSettingValue(id, saved);
};
PM51.setting = id => { const f = findSettingGlobal(id); return f ? f.setting : null; };
PM51.bound = {
  /* a compact dropdown, e.g. a list's Sort or Show menu */
  select(id, { label, prefix, width, choices } = {}) {
    const s = PM51.setting(id); if (!s) return '';
    const v = settingValue(s);
    const opts = (choices || o55Options(s)).slice(); if (!opts.map(String).includes(String(v))) opts.unshift(v);
    return `<span class="o55-bound o55-bound-select" data-setting-id="${a(id)}">${prefix ? `<span class="o55-bound-prefix">${h(prefix)}</span>` : ''}${PM51.dropdown(v, opts.map(o => { const why = PM51.choiceReason(id, o, v); return Object.assign({ value: o, label: PM51.valueLabel(id, o), meta: PM51.valueHint(id, o) }, why ? { disabled: true, reason: why, why: true } : {}); }), { action: 'change-setting', data: { setting: id }, label: label || PM51.rowLabel(s), width })}</span>`;
  },
  toggle(id, { label } = {}) {
    const s = PM51.setting(id); if (!s) return '';
    const on = !!settingValue(s) && settingValue(s) !== 'off';
    return `<span class="o55-bound" data-setting-id="${a(id)}">${`<button type="button" class="toggle pm51-toggle ${on ? 'on' : ''}" role="switch" aria-checked="${on}" data-action="toggle-setting" data-setting="${a(id)}" aria-label="${a(label || PM51.rowLabel(s))}"></button>`}</span>`;
  },
  search(id, { placeholder, label } = {}) {
    const s = PM51.setting(id); if (!s) return '';
    return `<label class="o55-bound o55-bound-search" data-setting-id="${a(id)}">${icon('search')}<input type="search" value="${a(settingValue(s) || '')}" placeholder="${a(placeholder || 'Search')}" aria-label="${a(label || PM51.rowLabel(s))}" data-action="input-setting" data-setting="${a(id)}"/></label>`;
  },
  /* busy: the action is running; the button holds the system loader and stays unavailable, as PM51.btn's busy does */
  action(id, { label, icon: ic, small = true, primary, ghost, busy, reason } = {}) {
    const s = PM51.setting(id); if (!s) return '';
    const LD = busy ? window.PM_PIP_LOADER : null;
    const wait = busy ? ` aria-disabled="true" aria-busy="true" data-pm51-busy="1" data-pm51-disabled="1" data-disabled-reason="${a(reason || 'Still working on it.')}"` : '';
    return `<button type="button" class="btn${small ? ' small' : ''}${primary ? ' primary' : ''}${ghost ? ' ghost' : ''} pm51-btn o55-bound" data-setting-id="${a(id)}" data-action="${busy ? 'pm51-disabled' : 'run-setting-action'}" data-setting="${a(id)}"${wait}>${LD ? LD.html({ motion: typeof busy === 'string' ? busy : 'swing', px: 14 }) : ic ? icon(ic) : ''}<span>${h(label || (PM51.rowMeta(id).actionLabel) || PM51.rowLabel(s))}</span></button>`;
  },
  /* an ordinary row, drawn inside a manager card (e.g. inside an account or a skill) */
  row(id, { label, help } = {}) {
    const f = findSettingGlobal(id); if (!f) return '';
    const s = label || help ? Object.assign({}, f.setting, label ? { label, o55Label: label } : {}, help ? { description: help, o55Help: help } : {}) : f.setting;
    return renderSettingRow(s, f.section, f.workspace);
  },
  rows(ids, opts) { return `<div class="setting-list o55-bound-rows">${(ids || []).map(id => PM51.bound.row(id, opts)).join('')}</div>`; }
};
/* Mark an element as the home of a setting drawn some other way (a per-item switch list, a whole list). */
PM51.home = (id, html, tag = 'div', cls = '') => `<${tag} class="o55-home${cls ? ' ' + cls : ''}" data-setting-id="${a(id)}">${html}</${tag}>`;

/* input-setting on a bound search updates as you type; watchers get the value (debounced) */
const o55BoundInput = handleInputAction;
let o55InputTimer = 0;
handleInputAction = function (action, el) {
  if (action === 'o55-scaled-input' && el && el.dataset && el.dataset.setting) {
    const id = el.dataset.setting, n = Number.parseFloat(el.value), scale = Number(el.dataset.scale) || 1;
    if (!Number.isFinite(n)) return;
    /* a fraction shown as a percentage (scale below 1) keeps its decimals; a larger stored unit is whole */
    const v = scale >= 1 ? Math.round(n * scale) : +(n * scale).toFixed(6);
    if (commitSettingValue(id, v)) { saveState(); o55MarkChanged(id); clearTimeout(o55InputTimer); o55InputTimer = window.setTimeout(() => o55Notify(id, v), 120); }
    return;
  }
  if (action === 'o55-path-input' && el && el.dataset && el.dataset.setting) {
    const id = el.dataset.setting, v = (el.dataset.base || '') + el.value.replace(/^\/+/, '');
    if (commitSettingValue(id, v)) { saveState(); o55MarkChanged(id); clearTimeout(o55InputTimer); o55InputTimer = window.setTimeout(() => o55Notify(id, v), 240); }
    return;
  }
  const r = o55BoundInput.apply(this, arguments);
  if (action === 'input-setting' && el && el.dataset && el.dataset.setting) {
    const id = el.dataset.setting; clearTimeout(o55InputTimer);
    o55InputTimer = window.setTimeout(() => o55Notify(id, el.value), 120);
  }
  return r;
};

/* ---------- dependents ("when") -------------------------------------------------------------------------------- */
const o55DepsOf = {}; /* parent id -> [child id] */
for (const [id, meta] of Object.entries(O55R)) if (meta && meta.when && meta.when.id) (o55DepsOf[meta.when.id] = o55DepsOf[meta.when.id] || []).push(id);
/* FO-220: a when-condition may name the picture route instead of a setting. media.image.provider is retired
   (FO-217): the chosen picture service lives in the image-generation route, r.primary.picture, the same source
   the manager's primaryOf reads. The route is not a setting, so PM51.value cannot answer for it; this hook reads
   it for the route id and falls through to the stored value for every other id. The media manager redraws its
   rows on every route save, so the condition is re-read where the row is drawn. */
PM51.whenValue = id => {
  if (id === 'media.image.picture-route') {
    const r = (state.mediaRoutes || []).find(x => x.id === 'image-generation');
    return r && r.primary ? r.primary.picture : undefined;
  }
  return PM51.value(id);
};
/* Relevance follows the chain: a row that waits on a row which is itself hidden is hidden too (Retro scanline
   strength waits on Retro textures, which only shows while a Retro theme is chosen). A condition's value comes from
   PM51.whenValue: while NieR Mode is painted the theme reads as Basic (kit.d/18-nier.js). */
PM51.relevant = (id, depth = 0) => {
  const w = (O55R[id] || {}).when; if (!w || !w.id) return true;
  if (depth < 4 && w.id !== id && !PM51.relevant(w.id, depth + 1)) return false;
  const v = typeof PM51.whenValue === 'function' ? PM51.whenValue(w.id) : PM51.value(w.id);
  if (Array.isArray(w.in)) return w.in.map(String).includes(String(v));
  if (w.not !== undefined) return String(v) !== String(w.not);
  if (w.truthy) return !!v && v !== 'off' && v !== 'none';
  return !!v;
};
/* A placed section whose every row waits on a switch that is off steps aside with its rows. */
const o55SectionIdle = sec => { const rows = [...sec.querySelectorAll('.setting-list > .setting-row[id^="setting-"]')]; return rows.length > 0 && rows.every(r => !PM51.relevant(r.id.slice(8))); };
function o55SyncSections(parent) {
  const secs = new Set();
  (o55DepsOf[parent] || []).forEach(child => root.querySelectorAll(`[id="setting-${cssEscape(child)}"]`).forEach(row => { const sec = row.closest('.settings-section.o55-group'); if (sec) secs.add(sec); }));
  secs.forEach(sec => {
    const idle = o55SectionIdle(sec); if (idle === sec.classList.contains('o55-sec-off')) return;
    if (o55Still()) { sec.classList.toggle('o55-sec-off', idle); return; }
    if (!idle) { sec.classList.remove('o55-sec-off'); sec.animate([{ opacity: 0, transform: 'translateY(-4px)' }, { opacity: 1, transform: 'none' }], { duration: 240, easing: o55Ease() }); }
    else sec.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, easing: o55Ease() }).finished.then(() => sec.classList.add('o55-sec-off'), () => sec.classList.add('o55-sec-off'));
  });
}
function o55SyncDependents(parent, depth = 0) {
  o55SyncSections(parent);
  (o55DepsOf[parent] || []).forEach(child => {
    if (depth < 4 && child !== parent) o55SyncDependents(child, depth + 1);
    root.querySelectorAll(`[id="setting-${cssEscape(child)}"]`).forEach(row => {
      const on = PM51.relevant(child), hidden = row.classList.contains('o55-dep-off');
      if (on === !hidden) return;
      if (o55Still()) { row.classList.toggle('o55-dep-off', !on); return; }
      if (on) {
        row.classList.remove('o55-dep-off');
        const hgt = row.scrollHeight;
        row.animate([{ height: '0px', opacity: 0, paddingTop: '0px', paddingBottom: '0px' }, { height: hgt + 'px', opacity: 1 }], { duration: 260, easing: o55Ease() });
      } else {
        const hgt = row.offsetHeight;
        const an = row.animate([{ height: hgt + 'px', opacity: 1 }, { height: '0px', opacity: 0, paddingTop: '0px', paddingBottom: '0px' }], { duration: 220, easing: o55Ease() });
        an.finished.then(() => row.classList.add('o55-dep-off'), () => row.classList.add('o55-dep-off'));
      }
    });
  });
}
const o55BoundRow = renderSettingRow;
renderSettingRow = function (setting, section, workspace) {
  const html = o55BoundRow.apply(this, arguments);
  if (!setting || !(O55R[setting.id] || {}).when || PM51.relevant(setting.id)) return html;
  return html.replace('class="setting-row o55-row', 'class="setting-row o55-row o55-dep-off');
};
/* every commit path in 10-values/30-inspector ends in o55Changed; notify watchers and dependents from there */
const o55BoundChanged = o55Changed;
o55Changed = function (setting, raw) { const r = o55BoundChanged.apply(this, arguments); o55Notify(setting.id, raw); return r; };
/* One word for the one disclosure in each view: "More options" (a few managers said Advanced, others More options). */
const o55AdvancedKit = PM51.advanced;
PM51.advanced = (body, opts = {}) => o55AdvancedKit(body, Object.assign({}, opts, { label: opts.label && !/^advanced$/i.test(opts.label) ? opts.label : 'More options' }));

/* A `when` row follows every write of the setting it depends on, whoever writes it: Settings' own rows and managers
   (o55Notify), and also the title-bar theme menu and other surfaces that write through the host path
   (PM12_KIMI.setSettingFromHost). Before, a theme picked from the title-bar menu left Glass's transparency row (and every
   other theme-dependent row) as it was drawn, shown or hidden, until the page was drawn again (QA round 2 sweep).
   The sync is idempotent, so a write that also notifies changes nothing twice. */
const o55BoundCommit = commitSettingValue;
commitSettingValue = function (id) {
  const ok = o55BoundCommit.apply(this, arguments);
  if (ok && o55DepsOf[id]) o55SyncDependents(id);
  return ok;
};
const o55BoundCommitMany = commitSettingValues;
commitSettingValues = function (values) {
  const ok = o55BoundCommitMany.apply(this, arguments);
  if (ok && values && typeof values === 'object') Object.keys(values).forEach(id => { if (o55DepsOf[id]) o55SyncDependents(id); });
  return ok;
};
