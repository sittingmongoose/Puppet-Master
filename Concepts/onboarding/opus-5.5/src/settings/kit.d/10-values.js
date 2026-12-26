/* O55 · values and controls. Every stored value reads as plain words, and every row's control does what it says.
   The stored value never changes (commitSettingValue still receives the raw option), only what a person reads:
   - option labels and hints come from O55S.labels (global words, per-setting meanings, one-line hints);
   - a select whose current value is not one of its options gets that value as a visible first choice instead of
     silently showing the first option as if it were chosen;
   - number fields show their unit or nothing (the engine printed the word "number"); a number that follows a default
     until someone sets it reads "Automatic" with a quiet "Set a number"; a number whose 0 means none reads as that
     word (rows.d `zero`: a Spending cap of 0 is "No cap");
   - lists and key/value settings open a real editor (rows you add, remove and reorder) instead of a JSON box;
   - action rows run what they name (O55S.rows[id].route / .open), never the engine's generic three-step preview;
   - secret rows open a key panel that never shows the key, or send you to the manager that owns the secret.
   Per-row wording and control choices live in O55S.rows (see src/settings/o55/rows.json). */

Object.assign(iconPaths, {
  spark: '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
  cloud: '<path d="M7 18h10a4 4 0 0 0 .6-7.96A6 6 0 0 0 6.1 9.2 4.5 4.5 0 0 0 7 18Z"/>',
  server: '<rect x="4" y="4" width="16" height="7" rx="2"/><rect x="4" y="13" width="16" height="7" rx="2"/><path d="M8 7.5h.01M8 16.5h.01"/>',
  plug: '<path d="M9 3v5M15 3v5M7 8h10v3a5 5 0 0 1-10 0V8ZM12 16v5"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3Z"/>',
  minus: '<path d="M5 12h14"/>',
  filter: '<path d="M4 5h16l-6 7.5V19l-4-2v-4.5L4 5Z"/>',
  sort: '<path d="M7 4v16M4 17l3 3 3-3M17 20V4M14 7l3-3 3 3"/>',
  gauge: '<path d="M4.5 16a8 8 0 1 1 15 0"/><path d="M12 13l4-4"/><circle cx="12" cy="13" r="1.2"/>',
  layers: '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 13 9 5 9-5"/>',
  wand: '<path d="m4 20 11-11M14 4l1 2 2 1-2 1-1 2-1-2-2-1 2-1 1-2ZM19 10l.6 1.4L21 12l-1.4.6L19 14l-.6-1.4L17 12l1.4-.6L19 10Z"/>',
  list: '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>',
  star: '<path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8L3.5 9.7l5.9-.9L12 3.5Z"/>',
  bolt: '<path d="M13 3 5 13.5h6L10 21l8-10.5h-6L13 3Z"/>',
  help: '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.3a2.5 2.5 0 0 1 4.8.9c0 1.7-2.4 2.2-2.4 3.8M12 17h.01"/>'
});

const O55L = Object.assign({ global: {}, bySetting: {}, hints: {} }, (typeof O55S === 'object' && O55S && O55S.labels) || {});
const O55R = (typeof O55S === 'object' && O55S && O55S.rows && O55S.rows.rows) || {};
const O55_OPTION_WORDS = (typeof O55S === 'object' && O55S && O55S.optionWords) || {};
PM51.rowMeta = id => O55R[id] || {};
const o55Has = (obj, k) => !!obj && Object.prototype.hasOwnProperty.call(obj, k);
/* An identifier-looking token ("os_keychain", "round-robin", "meta_only") becomes words; anything already written for
   people ("Basic Dark", "System Default", "5h and 7d") is left alone. */
function o55Humanize(raw) {
  const s = String(raw == null ? '' : raw);
  if (/^[a-z0-9]+(?:[_-][a-z0-9]+)+$/.test(s) || /^[a-z]{3,}$/.test(s)) { const t = s.replace(/[_-]+/g, ' '); return t.charAt(0).toUpperCase() + t.slice(1); }
  return s;
}
PM51.valueLabel = (id, raw) => {
  const k = String(raw == null ? '' : raw);
  const row = O55R[id];
  if (row && o55Has(row.options, k)) return row.options[k];
  const per = O55L.bySetting[id];
  if (o55Has(per, k)) return per[k];
  if (o55Has(O55_OPTION_WORDS[id], k)) return O55_OPTION_WORDS[id][k];
  if (o55Has(O55L.global, k)) return O55L.global[k];
  if (o55Has(o55MoreLabels, k)) return o55MoreLabels[k];
  if (k === '') return (row && row.empty) || 'Not set';
  return o55Humanize(k);
};
PM51.valueHint = (id, raw) => { const row = O55R[id], k = String(raw); return (row && row.hints && row.hints[k]) || ((O55L.hints[id] || {})[k]) || o55MoreHints[id + '|' + k] || ''; };
const o55Unit = setting => { const u = (O55R[setting.id] || {}).unit || setting.unit || ''; return u === 'ms' ? 'ms' : u; };
/* The value as a sentence fragment: On, Off, "Ask me first", "3 items: Claude, Codex, Copilot", "500 MB". */
PM51.valueText = (setting, v) => {
  if (v === true) return 'On';
  if (v === false) return 'Off';
  if (v == null || v === '') return (O55R[setting.id] || {}).empty || 'Not set';
  if (Array.isArray(v)) return v.length ? v.map(x => (x && typeof x === 'object') ? o55ObjectLine(x) : PM51.valueLabel(setting.id, x)).join(', ') : ((O55R[setting.id] || {}).emptyList || 'None');
  /* a map's keys read in words when rows.d names them (`keys`), and its numbers carry `valueUnit` */
  if (typeof v === 'object') { const r = O55R[setting.id] || {}; const e = Object.entries(v); return e.length ? e.slice(0, 4).map(([k, x]) => `${(r.keys && r.keys[k]) || o55Humanize(k)}: ${(x && typeof x === 'object') ? '…' : PM51.valueLabel(setting.id, x)}${r.valueUnit && typeof x === 'number' ? ' ' + r.valueUnit : ''}`).join(', ') + (e.length > 4 ? ` and ${e.length - 4} more` : '') : 'None'; }
  const unit = o55Unit(setting);
  const scale = Number((O55R[setting.id] || {}).scale) || 1;
  /* a number whose 0 means "none" says so (rows.d `zero`: a Spending cap of 0 reads "No cap", not "0 $ per run") */
  if ((O55R[setting.id] || {}).zero && Number(v) === 0 && String(v).trim() !== '') return O55R[setting.id].zero;
  /* a percent sits on its number ("80%", "50% meaning"), as the rows print it; other units keep their space */
  if (typeof v === 'number' || /^-?\d+(\.\d+)?$/.test(String(v))) { const n = scale === 1 ? v : +(Number(v) / scale).toFixed(2); return unit ? `${n}${unit[0] === '%' ? '' : ' '}${unit}` : String(n); }
  return PM51.valueLabel(setting.id, v);
};
function o55ObjectLine(o) { const name = o.name || o.label || o.title || o.id; if (name) return String(name); const e = Object.entries(o); return e.slice(0, 2).map(([k, x]) => `${o55Humanize(k)} ${typeof x === 'object' ? '…' : x}`).join(', '); }

/* ---------- controls ------------------------------------------------------------------------------------------ */
/* Choices that come from what is connected (the models on your signed-in accounts, say) are added by the manager
   that knows them: PM51.moreChoices(id, () => [{ value, label, meta }]). The inventory's own choices stay first. */
const o55More = {}, o55MoreLabels = {}, o55MoreHints = {};
PM51.moreChoices = (id, fn) => { o55More[id] = fn; };
function o55Extra(id) {
  if (!o55More[id]) return [];
  let list = []; try { list = o55More[id]() || []; } catch (e) { list = []; }
  list.forEach(x => { o55MoreLabels[x.value] = x.label; if (x.meta) o55MoreHints[id + '|' + x.value] = x.meta; });
  return list.map(x => x.value);
}
const o55Options = setting => {
  const row = O55R[setting.id] || {};
  const base = (row.choices || setting.options || []).map(o => (o && typeof o === 'object' && !Array.isArray(o)) ? o.value : (Array.isArray(o) ? o[0] : o));
  const seen = new Set(base.map(String));
  return base.concat(o55Extra(setting.id).filter(v => !seen.has(String(v))));
};
/* A choice the owner would not store as picked is shown but cannot be picked, and says why (Settings_System section 8:
   the shared switch level at or past a warn level, or the shared warn level at or below a switch level, "is disabled
   with the reason, the shared choice included"). The manager that owns the rule registers it:
   PM51.choiceBlock(id, value => reason or ''). The current value is never held back. */
const o55Blocks = {};
PM51.choiceBlock = (id, fn) => { o55Blocks[id] = fn; };
PM51.choiceReason = (id, value, current) => {
  const fn = o55Blocks[id]; if (!fn || String(value) === String(current == null ? '' : current)) return '';
  try { return fn(value) || ''; } catch (e) { return ''; }
};
const o55SegmentFits = (setting, opts) => opts.length <= 4 && opts.reduce((n, o) => n + PM51.valueLabel(setting.id, o).length, 0) <= 34;
function o55Select(setting, value, opts) {
  const list = opts.slice();
  const cur = value == null ? '' : String(value);
  if (!list.map(String).includes(cur)) list.unshift(cur); /* never pretend the first choice is the current one */
  return PM51.dropdown(cur, list.map(o => { const why = PM51.choiceReason(setting.id, o, cur); return Object.assign({ value: o, label: PM51.valueLabel(setting.id, o), meta: PM51.valueHint(setting.id, o) }, why ? { disabled: true, reason: why, why: true } : {}); }), { action: 'change-setting', data: { setting: setting.id }, label: PM51.rowLabel(setting), search: list.length > 10 });
}
function o55Segmented(setting, value, opts) {
  return `<div class="segmented o55-seg" role="radiogroup" aria-label="${a(PM51.rowLabel(setting))}">${opts.map(o => { const on = String(o) === String(value); return `<button type="button" role="radio" class="${on ? 'active' : ''}" aria-checked="${on}" data-action="set-setting" data-setting="${a(setting.id)}" data-value="${a(o)}">${h(PM51.valueLabel(setting.id, o))}</button>`; }).join('')}</div>`;
}
function o55Multi(setting, value, opts) {
  const on = Array.isArray(value) ? value.map(String) : [];
  return `<div class="chip-select o55-chips" role="group" aria-label="${a(PM51.rowLabel(setting))}">${opts.map(o => { const sel = on.includes(String(o)); return `<button type="button" class="${sel ? 'active' : ''}" aria-pressed="${sel}" data-action="toggle-multi-setting" data-setting="${a(setting.id)}" data-value="${a(o)}">${sel ? icon('check') : ''}<span>${h(PM51.valueLabel(setting.id, o))}</span></button>`; }).join('')}</div>`;
}
/* A bound may follow another setting (rows.d `maxFrom` / `minFrom`, an id or {id, offset}): tabs reopened next time
   can't exceed the tabs allowed open, and the fewest questions per topic stays below the most. */
function o55Bound(row, setting, side) {
  const own = row[side] ?? (setting || {})[side], from = row[side + 'From'];
  if (!from || typeof PM51.value !== 'function') return own;
  const v = Number(PM51.value(typeof from === 'string' ? from : from.id)); if (!Number.isFinite(v)) return own;
  const lim = v + (typeof from === 'object' ? Number(from.offset) || 0 : 0);
  return Number.isFinite(own) ? (side === 'max' ? Math.min(own, lim) : Math.max(own, lim)) : lim;
}
function o55Number(setting, value) {
  const raw = String(value == null ? '' : value), n = Number.parseFloat(raw), suffix = raw.replace(/^[-+]?\d*\.?\d+\s*/, '');
  const unit = o55Unit(setting) || suffix;
  const row = O55R[setting.id] || {};
  const lo = o55Bound(row, setting, 'min'), hi = o55Bound(row, setting, 'max');
  const bounds = `${Number.isFinite(lo) ? ` min="${lo}"` : ''}${Number.isFinite(hi) ? ` max="${hi}"` : ''}`;
  /* a stored unit people do not think in (milliseconds, seconds of cache life) is shown in one they do: rows.d
     `scale` divides for display and multiplies back when saving */
  const scale = Number(row.scale) || 1;
  const shown = Number.isFinite(n) && !(row.zero && n === 0) ? (scale === 1 ? n : +(n / scale).toFixed(2)) : '';
  return `<label class="o55-num"><input class="text-control" type="number" inputmode="${row.whole ? 'numeric' : 'decimal'}" step="${a(row.step || 'any')}"${bounds} value="${a(shown)}" placeholder="${a(row.placeholder || '')}" data-action="${scale === 1 ? 'input-setting' : 'o55-scaled-input'}" data-setting="${a(setting.id)}" data-scale="${scale}" data-value-suffix="${a(suffix)}" aria-label="${a(PM51.rowLabel(setting))}">${unit ? `<span class="o55-unit">${h(unit)}</span>` : ''}</label>`;
}
/* A count that takes whole numbers only (rows.d `whole`): a fractional entry is refused with a short reason and the
   box keeps the last saved value, as the number dialog refuses an out-of-range entry (FO-208). The stored value is
   never fractional. */
const o55WholeInput = handleInputAction;
handleInputAction = function (action, el) {
  if (action === 'input-setting' && el && el.dataset && el.dataset.setting && (O55R[el.dataset.setting] || {}).whole) {
    const raw = String(el.value == null ? '' : el.value).trim();
    if (raw !== '' && !/^[+-]?\d+$/.test(raw)) {
      const row = O55R[el.dataset.setting], s = findSettingGlobal(el.dataset.setting);
      const lo = o55Bound(row, s && s.setting, 'min'), hi = o55Bound(row, s && s.setting, 'max');
      showToast('Whole numbers only', Number.isFinite(lo) && Number.isFinite(hi) ? `Between ${lo} and ${hi}.` : 'This count takes whole numbers.', 'info');
      if (s) el.value = settingValue(s.setting);
      return;
    }
  }
  return o55WholeInput(action, el);
};
function o55Inherited(setting, value) {
  const n = Number(value);
  if (Number.isFinite(n) && value !== '' && value != null) return `<span class="o55-inherit">${o55Number(Object.assign({}, setting), n)}<button type="button" class="o55-textbtn" data-action="o55-auto-number" data-setting="${a(setting.id)}" aria-label="${a(`Use automatic: ${PM51.rowLabel(setting)}`)}">Use automatic</button></span>`;
  const shown = value == null || value === '' ? 'Automatic' : PM51.valueLabel(setting.id, value);
  return `<span class="o55-inherit"><span class="o55-auto">${icon('spark')}<span>${h(/default/i.test(shown) ? cap(shown) : shown)}</span></span><button type="button" class="o55-textbtn" data-action="set-slider-override" data-setting="${a(setting.id)}" aria-label="${a(`Set a number: ${PM51.rowLabel(setting)}`)}">Set a number</button></span>`;
}
/* A fine-tuning number the theme decides (Border width, Corner roundness, Scrollbar width; rows.d `themeOwn`) reads
   as the theme's own value until a number is set, and "Use the theme's" hands it back. The inventory default is
   the Retro value, which was shown as if it were in use on every theme. */
const o55ThemeNumbers = new Map();
let o55ThemeNumbersKey = '', o55ThemeNumbersPending = false;
const o55ThemeNumberRows = () => Object.entries(O55R).filter(([, row]) => row.themeOwn && row.themeToken);
const o55ThemeNumberKey = () => JSON.stringify([
  ...['data-theme', 'data-o55-nier', 'data-contrast'].map(name => document.documentElement.getAttribute(name)),
  ...o55ThemeNumberRows().map(([id]) => typeof o55LookChosen === 'function' ? o55LookChosen(id) : state.settings && state.settings[id])
]);
function o55ReadThemeNumbers() {
  if (o55ThemeNumbersPending) return;
  o55ThemeNumbersPending = true;
  const read = () => {
    o55ThemeNumbersPending = false;
    const style = getComputedStyle(document.documentElement);
    /* Read all three tokens before touching their labels. A manager's string renderer must never force style
       just to reproduce these unchanged numbers (85 ms on the P1000 after a tab selection). */
    const values = o55ThemeNumberRows().map(([, row]) => [row.themeToken, style.getPropertyValue(row.themeToken).trim()]);
    o55ThemeNumbersKey = o55ThemeNumberKey();
    values.forEach(([token, value]) => o55ThemeNumbers.set(token, value));
    root.querySelectorAll('[data-o55-theme-token]').forEach(label => {
      const value = o55ThemeNumbers.get(label.dataset.o55ThemeToken) || '';
      const text = "The theme's own" + (value ? ' · ' + value : '');
      if (label.textContent !== text) label.textContent = text;
    });
  };
  if (typeof ResizeObserver === 'function') {
    const ready = new ResizeObserver(() => { ready.disconnect(); read(); }); ready.observe(document.documentElement);
  } else requestAnimationFrame(read);
}
function o55ThemeNumber(token) {
  const key = o55ThemeNumberKey();
  if (key !== o55ThemeNumbersKey) { o55ThemeNumbers.clear(); o55ThemeNumbersKey = key; }
  if (!o55ThemeNumbers.has(token)) o55ReadThemeNumbers();
  return o55ThemeNumbers.get(token) || '';
}
new MutationObserver(() => { o55ThemeNumbers.clear(); o55ReadThemeNumbers(); }).observe(document.documentElement,
  { attributes: true, attributeFilter: ['data-theme', 'data-o55-nier', 'data-contrast'] });
function o55ThemeOwn(setting, value) {
  const row = O55R[setting.id] || {};
  const chosen = typeof o55LookChosen === 'function' ? o55LookChosen(setting.id) : value;
  if (chosen == null) {
    const now = row.themeToken ? o55ThemeNumber(row.themeToken) : '';
    return `<span class="o55-inherit"><span class="o55-auto">${icon('spark')}<span${row.themeToken ? ` data-o55-theme-token="${a(row.themeToken)}"` : ''}>${h("The theme's own")}${now ? ` · ${h(now)}` : ''}</span></span><button type="button" class="o55-textbtn" data-action="set-slider-override" data-setting="${a(setting.id)}" aria-label="${a(`Set a number: ${PM51.rowLabel(setting)}`)}">Set a number</button></span>`;
  }
  return `<span class="o55-inherit">${o55Number(setting, chosen)}<button type="button" class="o55-textbtn" data-action="o55-auto-number" data-setting="${a(setting.id)}" aria-label="${a(`Use the theme's: ${PM51.rowLabel(setting)}`)}">Use the theme's</button></span>`;
}
/* Swatches with names people can hear and a first choice that keeps the theme's own accent. The chosen swatch wears a
   ring in its own color (so the ring is always the accent in use); the theme's own is drawn half filled, the usual
   sign for "automatic", instead of with an inner ring that looked like a selection left behind in the old color. */
const O55_SWATCH = { Violet: '#8b5cf6', Cyan: '#39bfe6', Rose: '#e96a9d', Amber: '#e9aa52', Emerald: '#43c78b' };
function o55Swatches(setting, value) {
  return `<div class="swatches o55-swatches" role="radiogroup" aria-label="${a(PM51.rowLabel(setting))}">${(setting.options || []).map(o => {
    const on = String(o) === String(value), label = PM51.valueLabel(setting.id, o), theme = o === 'Theme';
    return `<button type="button" class="swatch o55-sw${on ? ' active' : ''}${theme ? ' is-theme' : ''}" role="radio" aria-checked="${on}" aria-label="${a(label)}" data-pm-hover-label="${a(label)}" style="--sw:${theme ? 'var(--o55-theme-accent, var(--accent-primary))' : (O55_SWATCH[o] || '#888')}" data-action="set-setting" data-setting="${a(setting.id)}" data-value="${a(o)}"></button>`;
  }).join('')}</div>`;
}
/* a list's noun in the plural: the row's own "nouns" when it has one (category -> categories), else a regular plural.
   The row button, the list editor's empty line and its Saved toast all say it this one way (B11 D3: "No categorys yet."). */
function o55Plural(row, noun) {
  if (row && row.nouns) return row.nouns;
  return /[^aeiou]y$/i.test(noun) ? noun.slice(0, -1) + 'ies' : /(s|x|ch|sh)$/i.test(noun) ? noun + 'es' : noun + 's';
}
function o55Structured(setting, value) {
  const list = setting.control === 'list';
  const count = Array.isArray(value) ? value.length : (value && typeof value === 'object' ? Object.keys(value).length : 0);
  const row = O55R[setting.id] || {};
  const noun = row.noun || (list ? 'item' : 'entry');
  const plural = o55Plural(row, noun);
  const preview = count ? PM51.valueText(setting, value) : '';
  const text = count ? `${count} ${count === 1 ? noun : plural}` : (row.empty || `No ${plural} yet`);
  return `<button type="button" class="o55-struct" data-action="open-structured-setting" data-setting="${a(setting.id)}" aria-label="${a(`${PM51.rowLabel(setting)}: ${text}. Edit`)}"><span class="o55-struct-copy"><span class="o55-struct-count">${h(text)}</span>${preview ? `<span class="o55-struct-preview">${h(preview)}</span>` : ''}</span>${icon(count ? 'edit' : 'plus')}</button>`;
}
function o55Credential(setting) {
  const saved = !!(PM51.s().o55Keys || {})[setting.id];
  const row = O55R[setting.id] || {};
  if (row.route) return `<button type="button" class="btn small o55-routebtn" data-action="o55-go-owner" data-setting="${a(setting.id)}">${icon('key')}<span>${h(row.routeLabel || 'Set up where it is used')}</span>${icon('arrowRight')}</button>`;
  return `<span class="o55-key ${saved ? 'is-saved' : ''}">${saved ? `<span class="o55-key-state">${icon('lock')}<span>Saved securely</span></span>` : ''}<button type="button" class="btn small" data-action="manage-credential-reference" data-setting="${a(setting.id)}">${icon(saved ? 'refresh' : 'key')}<span>${saved ? 'Replace' : 'Add key'}</span></button></span>`;
}
function o55Action(setting) {
  const row = O55R[setting.id] || {};
  const label = row.actionLabel || setting.label;
  const go = row.route && !row.run;
  return `<button type="button" class="btn small o55-actionbtn${row.danger ? ' danger' : ''}" data-action="run-setting-action" data-setting="${a(setting.id)}">${row.icon ? icon(row.icon) : ''}<span>${h(label)}</span>${go ? icon('arrowRight') : ''}</button>`;
}
/* A stored default that is really words ("(default project location)") reads as the placeholder (rows.d
   `wordsDefault`), so the box shows what it means instead of a value nobody typed. */
const o55Shown = (setting, value) => { const row = O55R[setting.id] || {}; return row.wordsDefault && row.placeholder && value === setting.value ? '' : value; };
function o55Text(setting, value) {
  const row = O55R[setting.id] || {}; value = o55Shown(setting, value);
  return `<input class="text-control" value="${a(value == null ? '' : value)}" placeholder="${a(row.placeholder || '')}" data-action="input-setting" data-setting="${a(setting.id)}" aria-label="${a(PM51.rowLabel(setting))}"${row.wide ? ' data-wide="1"' : ''}/>`;
}
const O55_PROJECT_BASE = '${PROJECT_ROOT}/';
function o55Path(setting, value) {
  const row = O55R[setting.id] || {}; value = o55Shown(setting, value);
  /* a folder whose stored default names the execution host's home (the inventory's {kind, relative_path}) reads as
     the path it resolves to, "~/…", the way every other path row reads; the stored value stays as it is (FO-207) */
  if (typeof value === 'string' && value.startsWith('{')) {
    try { const d = JSON.parse(value); if (d && d.kind === 'execution_host_home_relative' && typeof d.relative_path === 'string') value = '~/' + d.relative_path; } catch (e) { /* not a structured default */ }
  }
  /* a path kept relative to the project reads as "project/…"; typing keeps the ${PROJECT_ROOT}/ part */
  const base = typeof value === 'string' && value.startsWith(O55_PROJECT_BASE) ? O55_PROJECT_BASE : '';
  const shown = base ? value.slice(base.length) : value;
  return `<div class="path-control o55-path${base ? ' has-base' : ''}">${base ? `<span class="o55-path-base" title="Inside your project folder">project/</span>` : ''}<input class="text-control" value="${a(shown == null ? '' : shown)}" placeholder="${a(row.placeholder || 'Automatic')}" data-action="${base ? 'o55-path-input' : 'input-setting'}" data-setting="${a(setting.id)}"${base ? ` data-base="${a(base)}"` : ''} aria-label="${a(PM51.rowLabel(setting))}"><button type="button" class="btn small" data-action="browse-setting-path" data-setting="${a(setting.id)}">${icon('folder')}<span>Choose</span></button></div>`;
}
function o55Status(setting, value) {
  const row = O55R[setting.id] || {};
  /* a policy that is not a choice reads as one fixed sentence (rows.d `readout`); a readout of something the app
     detects maps each value to its sentence ({"true": "Active", "false": "Not active"}) */
  const ro = row.readout && typeof row.readout === 'object' ? row.readout[String(value)] : row.readout;
  const text = ro || PM51.valueText(setting, value);
  return `<span class="o55-readout">${PM51.status(text, row.tone || PM51.tone(text))}</span>`;
}
const o55KitControl = renderControl;
renderControl = function (setting, value) {
  if (!setting) return o55KitControl(setting, value);
  const row = O55R[setting.id] || {};
  const control = row.control || setting.control;
  if (row.themeOwn) return o55ThemeOwn(setting, value);
  const opts = o55Options(setting);
  switch (control) {
    case 'swatches': return o55Swatches(setting, value);
    case 'select': return opts.length ? o55Select(setting, value, opts) : o55Text(setting, value);
    case 'segmented': return opts.length && o55SegmentFits(setting, opts) && opts.map(String).includes(String(value)) ? o55Segmented(setting, value, opts) : o55Select(setting, value, opts);
    case 'multiselect': return opts.length ? o55Multi(setting, value, opts) : o55Structured(Object.assign({}, setting, { control: 'list' }), value);
    case 'number': return o55Number(setting, value);
    case 'number-inherited': case 'slider-inherited': return o55Inherited(setting, value);
    case 'list': case 'keyvalue': return o55Structured(Object.assign({}, setting, { control }), value);
    case 'credential': return o55Credential(setting);
    case 'action': return o55Action(setting);
    case 'text': return o55Text(setting, value);
    case 'path': return o55Path(setting, value);
    case 'status': return o55Status(setting, value);
    case 'toggle': return `<button type="button" class="toggle ${value ? 'on' : ''}" role="switch" aria-checked="${!!value}" data-action="toggle-setting" data-setting="${a(setting.id)}" aria-label="${a(PM51.rowLabel(setting))}"></button>`;
    default: return o55KitControl(Object.assign({}, setting, { control }), value);
  }
};

/* ---------- rows ---------------------------------------------------------------------------------------------- */
/* One row everywhere (manager sections, plain pages, composed rows): label, one plain sentence, the control, and a
   small "About" button that opens the Details panel. Changed values carry a quiet dot, not a badge. */
const o55FirstSentence = text => { const m = /\S.*?(?:[.!?](?=\s|$))/.exec(String(text || '')); return m ? m[0].trim() : String(text || '').trim(); };
/* A label rows.d does not decide falls back to the inventory's, in sentence case: "Keep Running In System Tray" reads
   "Keep running in system tray". Names keep their capitals: product and tool names, words with an inner capital
   (GitHub, BrainStorm), all-caps words (MB, AI) and a few fixed phrases (Deep Plan, Grill Me, Docker Hub). */
const O55_LABEL_PHRASES = ['Claude Code', 'Gemini CLI', 'Grok Build', 'Muse Code', 'OpenCode Go', 'OpenCode Zen', 'VS Code', 'Visual Studio Code', 'Docker Hub', 'Docker Manager', 'Puppet Master', 'Deep Plan', 'Deep Research', 'Grill Me', 'Back Seat Driver', 'Planning Wizard', 'Community Apps', 'Guided Tour', 'Assistant Chat', 'File Manager', 'Command Palette', 'Git HEAD', 'Code Mode'];
const O55_LABEL_KEEP = new Set(('I Basic Glass Retro Docker Kubernetes Helm Unraid Gemini Mermaid Git Markdown Ctrl Enter Shift Alt Cmd Esc Claude Codex Copilot Cursor '
  + 'Jujutsu Windows Linux Podman Grok Kimi Qwen DeepSeek Ollama Anthropic OpenAI Google Microsoft Apple Chrome Chromium Firefox Safari Playwright Rust Python '
  + 'TypeScript JavaScript Node Slack Discord Teams Telegram Jira Linear Notion Figma Wayland Tauri Tailscale Bitwarden Keychain Obsidian Zed Vim Emacs Neovim '
  + 'Kiro Warp Amp Droid Cline Aider Goose Muse Mistral Groq Cerebras OpenRouter Bedrock Vertex Azure AWS').split(' '));
const o55LabelCache = new Map();
function o55SentenceCase(label) {
  if (!label || !/\s/.test(label)) return label;
  if (o55LabelCache.has(label)) return o55LabelCache.get(label);
  let s = String(label); const prot = [];
  O55_LABEL_PHRASES.forEach((ph, k) => { if (s.includes(ph)) { s = s.split(ph).join(`\u0000${k}\u0000`); prot.push([k, ph]); } });
  /* the pronoun keeps its capital in its contractions too: "Dim Terminals I'm Not In" reads "Dim terminals I'm not in"
     (it read "i'm", lane-code 2026-11-11) */
  const low = x => (!x || O55_LABEL_KEEP.has(x) || /^I['’](?:m|ve|ll|d)$/.test(x) || /[A-Z]/.test(x.slice(1)) || /\d/.test(x) || x[0] !== x[0].toUpperCase() || x.slice(1) !== x.slice(1).toLowerCase()) ? x : x[0].toLowerCase() + x.slice(1);
  let out = s.split(' ').map((w, n) => {
    if (w.includes('\u0000')) return w;
    const m = w.match(/^([^A-Za-z0-9]*)(.*?)([^A-Za-z0-9]*)$/), core = m ? m[2] : '';
    if (!core || /^[A-Z0-9]{2,}s?$/.test(core)) return w;
    return m[1] + core.split('-').map((p, i) => (n === 0 && i === 0) ? p : low(p)).join('-') + m[3];
  }).join(' ');
  prot.forEach(([k, ph]) => { out = out.split(`\u0000${k}\u0000`).join(ph); });
  o55LabelCache.set(label, out);
  return out;
}
/* A caller's own label for a row (PM51.bound.row(id, {label}), PM51.settingRows(ids, {overrides: {id: {label}}})) is the
   row's visible label and its control's name alike (R6: it changed only the control's aria-label, the visible label
   still came from rows.json). */
PM51.rowLabel = setting => setting.o55Label || (O55R[setting.id] || {}).label || o55SentenceCase(setting.label);
PM51.rowHelp = setting => { if (setting.o55Help != null) return setting.o55Help; const r = O55R[setting.id] || {}; return r.help != null ? r.help : o55FirstSentence(setting.description); };
renderSettingRow = function (setting, section, workspace) {
  const current = settingValue(setting);
  const changed = !!state.changed[setting.id];
  const row = O55R[setting.id] || {};
  const label = PM51.rowLabel(setting), help = PM51.rowHelp(setting);
  let control = renderControl(setting, current);
  /* a choice named "Custom" gets the field it needs right under it (rows.d `custom`: which option, the field's
     label and an example); what is typed is kept per setting */
  if (row.custom && String(current) === String(row.custom.option)) control = `<div class="o55-custom">${control}<input class="text-control o55-custom-in" type="text" data-o55-custom="${a(setting.id)}" value="${a(((PM51.s().o55Custom || {})[setting.id]) || '')}" placeholder="${a(row.custom.placeholder || '')}" aria-label="${a(row.custom.label || 'Custom value')}" autocomplete="off" spellcheck="false"></div>`;
  /* rows.d `needed`: an empty value that another switch depends on (the Unraid listing while templates are made
     after each publish) is marked like a change, in the attention color */
  const empty = current == null || current === '' || (Array.isArray(current) && !current.length) || (typeof current === 'object' && !Array.isArray(current) && !Object.keys(current).length);
  const needed = !!row.needed && empty && typeof PM51.value === 'function' && !!PM51.value(row.needed);
  const wide = row.layout === 'wide' || ['multiselect'].includes(row.control || setting.control) && o55Options(setting).length > 4;
  return `<div class="setting-row o55-row${changed ? ' is-changed' : ''}${wide ? ' is-wide' : ''}${row.risk ? ' is-risky' : ''}" id="setting-${a(setting.id)}" data-o55-kind="${a(row.control || setting.control || '')}">
      <div class="setting-copy"><div class="setting-label">${h(label)}${changed ? `<span class="o55-changed" title="Changed from the default">${PM51.mark('change-modified', 'changed')}<span>Changed</span></span>` : ''}${needed ? `<span class="o55-changed o55-needed" title="Needed before publishing">${PM51.mark('waiting', 'needed')}<span>Needed</span></span>` : ''}${row.risk ? `<span class="o55-risk">${icon('alert')}<span>${h(row.risk)}</span></span>` : ''}</div>${help ? `<div class="setting-description">${h(help)}</div>` : ''}</div>
      <div class="setting-control">${control}</div>
      <button type="button" class="icon-btn details-btn o55-about" aria-expanded="${state.detailSetting === setting.id ? 'true' : 'false'}" data-action="setting-details" data-setting="${a(setting.id)}" data-workspace="${a(workspace ? workspace.id : '')}" data-section="${a(section ? section.id : '')}" aria-label="${a('About ' + label)}" data-pm-hover-label="${a('About ' + label)}" data-pm-hover-detail="What it does, your choices, and the default.">${icon('help')}</button>
    </div>`;
};
/* Placed sections inside managers: a titled group, no kicker, no "Section guide" button (each row has About). */
const o55KitSection = renderSettingsSection;
/* Every section reads the same way, placed or hand-written: a title, one line of help, the rows, and the owner
   links the engine attaches ("Open Docker Manager"). The old "Section 1" kicker and "Section guide" button are gone;
   each row has its own About. */
renderSettingsSection = function (section, workspace, index) {
  if (!section || !Array.isArray(section.settings) || (workspace && workspace.virtualAllSettings)) return o55KitSection(section, workspace, index);
  /* A placed section names its owner line itself (`owner` in placement: one sentence and the buttons), so "Open Docker
     Manager" shows once, at the top of Docker on this computer, not on every group that holds a container id. */
  let owners = '';
  const def = section.placement ? (PLACEMENT.sections || {})[section.id] : null;
  if (def) owners = def.owner ? `<div class="owner-redirects o55-owner-line"><span>${h(def.owner.text)}</span>${(def.owner.buttons || []).map(b => `<button type="button" class="btn" data-action="${a(b.action)}">${h(b.label)}</button>`).join('')}</div>` : '';
  else { try { owners = typeof renderOwnerRedirects === 'function' ? renderOwnerRedirects(section) : ''; } catch (e) { owners = ''; } }
  const idle = section.settings.length > 0 && section.settings.every(st => (O55R[st.id] || {}).when && !PM51.relevant(st.id));
  /* A page's third section on is skipped until it nears the screen (content-visibility: auto,
     styles.d/29-navigation-motion.css), sized meanwhile by its intrinsic size. A chapter is drawn new on every visit, so
     that size was never a remembered one: every far section was 460 px, Code & Tools' Terminal look (49 rows, 3,494 px)
     landed inside Chrome's margin of the screen, and it and its neighbour were styled and laid out in the new chapter's
     first frame, then skipped again in the next (FO-196, lane U, 2026-11-14). Each section now gives its own size from
     its rows: 64 px and 70 a row (112 when the host is narrow), what 73 drawn sections measure (65 + 71 a row). An
     arrival at Code & Tools styled 2,666 elements in its first frame and now 1,016; that frame's style and layout went
     from 133 to 79 ms and release -> first frame from 294 to 221 ms on a P1000 (traces, A-B-B-A). */
  const est = Math.round(64 + section.settings.length * (hostIsNarrow() ? 112 : 70));
  return `<section class="settings-section o55-group${idle ? ' o55-sec-off' : ''}" id="section-${a(section.id)}" data-section-id="${a(section.id)}" style="contain-intrinsic-size:auto ${est}px">
      <header class="o55-group-head"><h3 class="o55-group-title">${h(section.label)}</h3>${section.description ? `<p class="o55-group-help">${h(section.description)}</p>` : ''}</header>
      ${owners}<div class="setting-list">${section.settings.map(s => renderSettingRow(s, section, workspace)).join('')}</div>
    </section>`;
};

/* ---------- toasts in plain words --------------------------------------------------------------------------- */
function o55Changed(setting, raw) {
  const label = PM51.rowLabel(setting);
  const text = PM51.valueText(setting, raw);
  showToast('Saved', `${label}: ${text}.`, 'success', 2200);
}
const o55ChangeAction = handleChangeAction;
handleChangeAction = function (action, el) {
  if (action === 'change-setting') {
    const id = ds(el, 'setting'), found = findSettingGlobal(id);
    if (!found || !commitSettingValue(id, el.value)) return;
    saveState(); o55Changed(found.setting, el.value); o55MarkChanged(id); return;
  }
  return o55ChangeAction(action, el);
};
function o55MarkChanged(id) {
  const row = root.querySelector(`#setting-${cssEscape(id)}`); if (!row) return;
  const on = !!(state.changed || {})[id];
  row.classList.toggle('is-changed', on);
  const lab = row.querySelector('.setting-label'), mark = lab && lab.querySelector('.o55-changed:not(.o55-needed)');
  if (on && lab && !mark) lab.insertAdjacentHTML('beforeend', `<span class="o55-changed" title="Changed from the default">${PM51.mark('change-modified', 'changed')}<span>Changed</span></span>`);
  if (!on && mark) mark.remove();
}

/* ---------- editors: lists, key/value pairs, numbers, keys, actions ------------------------------------------- */
const o55IsFlatList = v => Array.isArray(v) && v.every(x => x == null || ['string', 'number', 'boolean'].includes(typeof x));
const o55IsFlatMap = v => v && typeof v === 'object' && !Array.isArray(v) && Object.values(v).every(x => x == null || ['string', 'number', 'boolean'].includes(typeof x));
/* A list whose items are picked from things that exist now (personas, say): PM51.listChoices(id, () => [names]). */
const o55ListPick = {};
PM51.listChoices = (id, fn) => { o55ListPick[id] = fn; };
function o55ListEditor(found) {
  const s = found.setting, row = O55R[s.id] || {};
  const value = settingValue(s);
  if (!o55IsFlatList(value) && value != null && !(Array.isArray(value) && !value.length)) return o55JsonEditor(found);
  let items = (Array.isArray(value) ? value : []).map(x => String(x));
  const noun = row.noun || 'item';
  const ordered = row.ordered !== false;
  /* a list of known things (services, say) is picked from, not typed: items read as names, Add offers what is left */
  const live = o55ListPick[s.id] ? o55ListPick[s.id]() : null;
  const pick = live && live.length ? live.map(String) : Array.isArray(row.valueChoices) && row.valueChoices.length ? row.valueChoices.map(String) : null;
  const order = items.map(() => ({}));
  const draw = wrap => {
    const list = wrap.querySelector('.o55-le-list');
    if (pick) {
      const left = pick.filter(c => !items.includes(c));
      const add = wrap.querySelector('.o55-le-add');
      if (add) PM51.redraw(add, left.length ? `${PM51.dropdown(left[0], left.map(c => ({ value: c, label: PM51.valueLabel(s.id, c) })), { label: 'New ' + noun, cls: 'o55-le-pick' }).replace('<select ', '<select data-o55-le-new ')}<button type="button" class="btn small" data-o55-le="add">${icon('plus')}<span>Add</span></button>` : `<span class="o55-le-help">Every ${h(noun)} is in the list.</span>`);
    }
    PM51.redraw(list, items.length ? items.map((x, i) => `<div data-row="${PM51.rowKey(order[i])}" class="o55-le-row${ordered ? '' : ' is-plain'}" data-i="${i}">${ordered ? `<span class="o55-le-n">${i + 1}</span>` : ''}${pick ? `<span class="o55-le-name">${h(PM51.valueLabel(s.id, x))}</span>` : `<input class="text-control" data-draft="item-${PM51.rowKey(order[i])}" value="${a(x)}" aria-label="${a(`${cap(noun)} ${i + 1}`)}" data-i="${i}"/>`}${ordered ? `<button type="button" class="icon-btn" data-o55-le="up" data-i="${i}" aria-label="Move up"${i === 0 ? ' aria-disabled="true"' : ''}>${icon('up')}</button><button type="button" class="icon-btn" data-o55-le="down" data-i="${i}" aria-label="Move down"${i === items.length - 1 ? ' aria-disabled="true"' : ''}>${icon('down')}</button>` : ''}<button type="button" class="icon-btn" data-o55-le="remove" data-i="${i}" aria-label="${a('Remove ' + noun)}">${icon('trash')}</button></div>`).join('')
      : `<div class="o55-le-empty">${h(row.empty || `No ${o55Plural(row, noun)} yet.`)}</div>`);
  };
  const body = `<div class="o55-le">${row.editorHelp ? `<p class="o55-le-help">${h(row.editorHelp)}</p>` : ''}<div class="o55-le-list"></div>
      <div class="o55-le-add"><input class="text-control" placeholder="${a(row.placeholder || `Add ${/^[aeiou]/i.test(noun) ? 'an' : 'a'} ${noun}`)}" aria-label="${a('New ' + noun)}" data-o55-le-new data-draft="new-item"/><button type="button" class="btn small" data-o55-le="add">${icon('plus')}<span>Add</span></button></div></div>`;
  const wrap = PM51.panel({
    title: PM51.rowLabel(s), eyebrow: found.workspace ? found.workspace.label : '', icon: row.icon || 'list', summary: PM51.rowHelp(s), body,
    primaryLabel: 'Save', onPrimary: w => {
      w.querySelectorAll('.o55-le-row input').forEach(inp => { items[Number(inp.dataset.i)] = inp.value.trim(); });
      const pending = pick ? null : w.querySelector('[data-o55-le-new]'); if (pending && pending.value.trim()) items.push(pending.value.trim());
      const next = items.filter(Boolean);
      if (!commitSettingValue(s.id, next)) return false;
      saveState(); refreshSettingRow(s.id); o55Notify(s.id, next); showToast('Saved', `${PM51.rowLabel(s)}: ${next.length} ${next.length === 1 ? noun : o55Plural(row, noun)}.`, 'success', 2200);
    }
  });
  draw(wrap);
  const sync = () => wrap.querySelectorAll('.o55-le-row input').forEach(inp => { items[Number(inp.dataset.i)] = inp.value; });
  wrap.addEventListener('click', e => {
    const b = e.target.closest('[data-o55-le]'); if (!b || b.getAttribute('aria-disabled') === 'true') return;
    sync(); const i = Number(b.dataset.i), op = b.dataset.o55Le;
    if (op === 'add') { const inp = wrap.querySelector('[data-o55-le-new]'); const v = inp.value.trim(); if (!v) { inp.focus(); return; } items.push(v); order.push({}); PM51.endDraft(inp); }
    else if (op === 'remove') { items.splice(i, 1); order.splice(i, 1); }
    else if (op === 'up' && i > 0) for (const list of [items, order]) list.splice(i - 1, 0, list.splice(i, 1)[0]);
    else if (op === 'down' && i < items.length - 1) for (const list of [items, order]) list.splice(i + 1, 0, list.splice(i, 1)[0]);
    draw(wrap); if (op === 'add') (wrap.querySelector('[data-o55-le-new]') || wrap.querySelector('.o55-le-row:last-child button')).focus();
  });
  wrap.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.matches('[data-o55-le-new]')) { e.preventDefault(); wrap.querySelector('[data-o55-le="add"]').click(); } });
  return true;
}
function o55MapEditor(found) {
  const s = found.setting, row = O55R[s.id] || {};
  const value = settingValue(s);
  if (!o55IsFlatMap(value) && value != null && !(value && typeof value === 'object' && !Object.keys(value).length) && typeof value !== 'string') return o55JsonEditor(found);
  let pairs = Object.entries(o55IsFlatMap(value) ? value : {}).map(([k, v]) => [k, v == null ? '' : String(v)]);
  const [kName, vName] = row.pair || ['Name', 'Value'];
  /* A map whose keys rows.d names (`keys`) is a fixed set: each key reads as its name, is never typed over, and every one
     is listed; only the values change (B11 memory 7: the fade-time editor showed CurrentThread, Blocker and Constraint
     as text to edit). */
  const fixed = row.keys && typeof row.keys === 'object' && !Array.isArray(row.keys) ? row.keys : null;
  if (fixed) pairs = Object.keys(fixed).map(k => [k, (pairs.find(p => p[0] === k) || [k, ''])[1]]).concat(pairs.filter(p => !(p[0] in fixed)));
  const isFixed = k => !!fixed && k in fixed;
  const keyOf = el => el.dataset.key != null ? el.dataset.key : el.value;
  const draw = wrap => {
    const vc = row.valueChoices;
    const valueCell = (v, i, k) => vc ? `<select class="select-control o55-kv-select" data-v="${i}" data-draft="value-${PM51.rowKey(pairs[i])}" aria-label="${a(isFixed(k) ? fixed[k] : vName)}">${vc.map(o => `<option value="${a(o)}"${String(o) === String(v) ? ' selected' : ''}>${h(PM51.valueLabel(s.id, o))}</option>`).join('')}</select>` : `<input class="text-control" value="${a(v)}" aria-label="${a(isFixed(k) ? `${fixed[k]}: ${vName}` : vName)}" data-v="${i}" data-draft="value-${PM51.rowKey(pairs[i])}"/>`;
    PM51.redraw(wrap.querySelector('.o55-kv-list'), pairs.length ? pairs.map(([k, v], i) => isFixed(k)
      ? `<div class="o55-kv-row is-fixed" data-row="${PM51.rowKey(pairs[i])}"><span class="o55-kv-key" data-k="${i}" data-key="${a(k)}">${h(fixed[k])}</span>${valueCell(v, i, k)}<span aria-hidden="true"></span></div>`
      : `<div class="o55-kv-row" data-row="${PM51.rowKey(pairs[i])}"><input class="text-control" data-draft="key-${PM51.rowKey(pairs[i])}" value="${a(k)}" aria-label="${a(kName)}" data-k="${i}"/>${valueCell(v, i, k)}<button type="button" class="icon-btn" data-o55-kv="remove" data-i="${i}" aria-label="Remove">${icon('trash')}</button></div>`).join('')
      : `<div class="o55-le-empty">${h(row.empty || 'Nothing here yet.')}</div>`);
  };
  const body = `<div class="o55-kv">${row.editorHelp ? `<p class="o55-le-help">${h(row.editorHelp)}</p>` : ''}<div class="o55-kv-cols"><span>${h(kName)}</span><span>${h(vName)}</span><span></span></div><div class="o55-kv-list"></div>
      ${fixed ? '' : `<button type="button" class="btn small o55-kv-add" data-o55-kv="add">${icon('plus')}<span>Add a row</span></button>`}</div>`;
  const wrap = PM51.panel({
    title: PM51.rowLabel(s), eyebrow: found.workspace ? found.workspace.label : '', icon: row.icon || 'sliders', summary: PM51.rowHelp(s), body,
    primaryLabel: 'Save', onPrimary: w => {
      const next = {}; w.querySelectorAll('.o55-kv-row').forEach((r, i) => { const k = String(keyOf(r.querySelector('[data-k]'))).trim(), v = r.querySelector('[data-v]').value.trim(); if (k && !(isFixed(k) && v === '')) next[k] = /^-?\d+(\.\d+)?$/.test(v) ? Number(v) : v; });
      if (!commitSettingValue(s.id, next)) return false;
      saveState(); refreshSettingRow(s.id); o55Notify(s.id, next); showToast('Saved', `${PM51.rowLabel(s)} updated.`, 'success', 2200);
    }
  });
  draw(wrap);
  wrap.addEventListener('click', e => {
    const b = e.target.closest('[data-o55-kv]'); if (!b) return;
    wrap.querySelectorAll('.o55-kv-row').forEach((r, i) => { pairs[i].splice(0, 2, keyOf(r.querySelector('[data-k]')), r.querySelector('[data-v]').value); });
    if (b.dataset.o55Kv === 'add') pairs.push(['', row.valueChoices ? row.valueChoices[0] : '']); else pairs.splice(Number(b.dataset.i), 1);
    draw(wrap); if (b.dataset.o55Kv === 'add') { const last = wrap.querySelectorAll('.o55-kv-row [data-k]'); last.length && last[last.length - 1].focus(); }
  });
  return true;
}
/* Nested data (lists of objects, maps of maps) keeps an honest structured editor, labelled as such. */
function o55JsonEditor(found) {
  const s = found.setting;
  PM51.panel({
    title: PM51.rowLabel(s), eyebrow: 'Structured value', icon: 'brackets', summary: PM51.rowHelp(s),
    body: PM51.panelSection('Edit', `<textarea class="text-control o55-json" data-draft="json" spellcheck="false" aria-label="${a(PM51.rowLabel(s))}">${h(JSON.stringify(settingValue(s), null, 2))}</textarea>`, 'This one holds nested data, so it is edited as text. Puppet Master checks it before saving.'),
    primaryLabel: 'Check and save', onPrimary: w => {
      const list = Array.isArray(settingValue(s)) || s.control === 'list';
      try { const v = JSON.parse(w.querySelector('.o55-json').value); if (list ? !Array.isArray(v) : (!v || typeof v !== 'object' || Array.isArray(v))) throw new Error(list ? 'This needs to be a list in square brackets.' : 'This needs to be a set of names and values in curly braces.'); if (!commitSettingValue(s.id, v)) return false; saveState(); refreshSettingRow(s.id); showToast('Saved', `${PM51.rowLabel(s)} updated.`, 'success', 2200); }
      catch (e) { showToast('Not saved', e.message.replace(/^Unexpected token.*/, 'That text is not valid. Check commas and quotes.'), 'error'); return false; }
    }
  });
  return true;
}
function o55NumberDialog(found) {
  const s = found.setting, row = O55R[s.id] || {};
  const unit = o55Unit(s);
  const min = o55Bound(row, s, 'min'), max = o55Bound(row, s, 'max');
  PM51.panel({
    title: PM51.rowLabel(s), eyebrow: 'Set a number', icon: 'sliders', size: 'narrow', summary: PM51.rowHelp(s),
    body: PM51.panelSection('Value', PM51.field(unit ? `Value (${unit})` : 'Value', `<input class="text-control o55-numinput" data-draft="number" type="number" inputmode="${row.whole ? 'numeric' : 'decimal'}" step="${a(row.step || 'any')}"${Number.isFinite(min) ? ` min="${min}"` : ''}${Number.isFinite(max) ? ` max="${max}"` : ''} placeholder="${a(row.placeholder || '')}" data-autofocus aria-label="Value"/>`, Number.isFinite(min) && Number.isFinite(max) ? `Between ${min} and ${max}.` : 'Leave it on Automatic to follow the default.')),
    primaryLabel: 'Use this number', onPrimary: w => {
      const v = Number(w.querySelector('.o55-numinput').value);
      if (w.querySelector('.o55-numinput').value === '' || !Number.isFinite(v) || (Number.isFinite(min) && v < min) || (Number.isFinite(max) && v > max)) { showToast('Enter a number', Number.isFinite(min) && Number.isFinite(max) ? `Between ${min} and ${max}.` : 'A whole number or a decimal.', 'info'); return false; }
      if (row.whole && !Number.isInteger(v)) { showToast('Whole numbers only', Number.isFinite(min) && Number.isFinite(max) ? `Between ${min} and ${max}.` : 'This count takes whole numbers.', 'info'); return false; }
      const scale = Number(row.scale) || 1, stored = scale === 1 ? v : scale > 1 ? Math.round(v * scale) : +(v * scale).toFixed(6);
      if (!commitSettingValue(s.id, stored)) return false; saveState(); refreshSettingRow(s.id); o55Changed(s, stored);
    }
  });
  return true;
}
/* Secret material is never rendered, stored in project settings, or read back; this concept only records that a key
   was saved so the row can say so. */
function o55KeyPanel(found) {
  const s = found.setting, row = O55R[s.id] || {};
  if (row.route) return o55GoOwner(s.id);
  const project = window.PM7_SETTINGS_TOME.project();
  if (!project) { showToast('Choose a project first', 'Keys are saved for a project.', 'info'); return true; }
  const owner = window.PM_SETTINGS_CREDENTIALS && window.PM_SETTINGS_CREDENTIALS.open;
  if (typeof owner === 'function') { owner({ project_id: project.id, setting_id: s.id, mode: 'reference_only' }); return true; }
  const keys = PM51.s().o55Keys = PM51.s().o55Keys || {};
  const saved = !!keys[s.id];
  PM51.panel({
    title: PM51.rowLabel(s), eyebrow: 'Secret', icon: 'key', status: saved ? { label: 'Saved securely', tone: 'ready' } : { label: 'Not set', tone: 'off' }, summary: PM51.rowHelp(s),
    body: PM51.panelSection(saved ? 'Replace the key' : 'Add the key', PM51.field(row.keyLabel || 'Key', `<input class="text-control o55-keyinput" type="password" autocomplete="off" spellcheck="false" placeholder="${a(row.placeholder || 'Paste it here')}" data-autofocus aria-label="Key"/>`, 'Kept in the secure keychain on your server. It is never shown again, never copied into settings files, and never included when settings are exported.'))
      + (saved ? PM51.panelSection('Remove', `<button type="button" class="btn small danger" data-o55-key-remove>${icon('trash')}<span>Remove this key</span></button>`, 'Anything that uses it stops working until you add a key again.') : ''),
    primaryLabel: saved ? 'Replace key' : 'Save key', onPrimary: w => {
      const v = w.querySelector('.o55-keyinput').value.trim();
      if (!v) { showToast('Paste the key first', row.where || 'You get it from the service\'s website.', 'info'); return false; }
      keys[s.id] = true; saveState(); refreshSettingRow(s.id); showToast('Key saved', 'Example only: nothing was stored or sent in this preview.', 'info', 2800);
    }
  });
  const rm = document.querySelector('[data-o55-key-remove]');
  if (rm) rm.addEventListener('click', () => PM51.confirm(`Remove ${PM51.rowLabel(s)}?`, 'Anything that uses it stops working until you add a key again.', 'Remove', () => { delete keys[s.id]; saveState(); closeOverlay(false); refreshSettingRow(s.id); showToast('Key removed', PM51.rowLabel(s)); }, true));
  return true;
}
/* Rows whose real home is a manager control ("route" in rows.json) take you there and point at it. */
function o55GoOwner(id) {
  const row = O55R[id] || {}, r = row.route; if (!r) return false;
  closeOverlay(false);
  if (r.tab && r.workspace) PM51.setTab(r.workspace, r.tab);
  if (r.select && r.workspace === 'providers') state.selectedProvider = r.select;
  if (r.select && r.workspace && r.workspace !== 'providers') PM51.setSel(r.workspace, r.select);
  navigate(r.domain, r.workspace, r.section ? { section: r.section } : {});
  if (r.target) {
    let tries = 0;
    const find = () => { const el = root.querySelector(r.target); if (el) { el.scrollIntoView({ block: 'center', behavior: motionReduced() ? 'auto' : 'smooth' }); el.classList.add('o55-pointed'); window.setTimeout(() => el.classList.remove('o55-pointed'), 2400); if (r.then === 'click' && typeof el.click === 'function') window.setTimeout(() => el.click(), 380); return true; } return ++tries > 30; };
    if (!find()) { const t = window.setInterval(() => { if (find()) window.clearInterval(t); }, 70); }
  }
  if (row.routeToast) showToast(row.routeToast[0], row.routeToast[1] || '', 'info', 3000);
  return true;
}
PM51.goOwner = o55GoOwner;
function o55RunAction(found) {
  const s = found.setting, row = O55R[s.id] || {};
  if (row.route && !row.run) return o55GoOwner(s.id);
  if (row.open) { const f = findSettingGlobal(row.open); if (f) { (f.setting.control === 'keyvalue' ? o55MapEditor : o55ListEditor)(f); return true; } }
  if (row.pm51) { const fn = actions[row.pm51.replace(/^pm51-/, '')]; if (fn) { const b = document.createElement('button'); b.dataset.setting = s.id; Object.entries(row.data || {}).forEach(([k, v]) => { b.dataset[k] = String(v); }); fn(b, null); return true; } }
  const steps = row.steps || [];
  PM51.panel({
    title: row.actionLabel || PM51.rowLabel(s), eyebrow: found.workspace ? found.workspace.label : '', icon: row.icon || 'play', summary: row.summary || PM51.rowHelp(s),
    body: (steps.length ? PM51.panelSection('What happens', PM51.steps(steps.map(t => typeof t === 'string' ? { title: t } : t))) : PM51.panelSection('What this does', `<p class="pm51-ps-text">${h(s.description || PM51.rowHelp(s))}</p>`))
      + (row.note ? PM51.note(row.note, row.danger ? 'attention' : 'info') : ''),
    primaryLabel: row.run || row.actionLabel || PM51.rowLabel(s), danger: !!row.danger,
    onPrimary: () => showToast(row.doneTitle || `${row.actionLabel || PM51.rowLabel(s)} requested`, 'Example only: nothing changed outside this preview.', 'info', 2800)
  });
  return true;
}
/* Reset settings to defaults (system.advanced.reset-defaults; canon: "Puts one setting, a whole section, or everything
   back to factory values. Always asks first, and highlights what changed."). The row promised "Pick one setting, a
   section or everything; you see it first" and opened one confirmation for everything (S4). Now one dialog: what to
   reset, then the settings that would change, each with its value now and its default, before anything happens. */
/* FO-163 (the land-2 before/after sheet): one column for everything in the dialog (the form grid's two columns had put the
   preview in a narrow one); only the picker the chosen scope needs is drawn (the form field's display beat `hidden`, so
   Everything still showed a section and a setting); the list is the app's key/value rows at the paragraph's size (no
   browser bullets hanging outside the column); and each value reads in the app's own words (PM51.valueText: On/Off, a
   list as "a, b", Not set), never raw True/False or a list joined with no space. */
PM51.style(`
#panel-settings .o55-reset-form { display: flex; flex-direction: column; gap: 13px; min-width: 0; }
#panel-settings .o55-reset-preview { display: flex; flex-direction: column; gap: 6px; min-width: 0; font-size: 12px; line-height: 1.45; color: var(--k3-text-2); }
#panel-settings .o55-reset-preview > p { margin: 0; font-size: inherit; line-height: inherit; color: inherit; }
#panel-settings .o55-reset-preview .pm51-kv-row { font-size: inherit; }
#panel-settings .o55-reset-preview .pm51-kv-row > span:first-child { color: var(--k3-text-1); font-weight: 600; }
`);
function o55ResetDialog() {
  /* FO-164: a row is listed only when its value differs from its default (a changed mark alone listed "Theme: Basic
     Dark → Basic Dark"); the count line counts the same list */
  const same = (x, y) => JSON.stringify(x) === JSON.stringify(y) || (x != null && y != null && typeof x !== 'object' && typeof y !== 'object' && String(x) === String(y));
  const titles = CATEGORY_TITLES(), changed = allSettingsCatalog().filter(e => state.changed[e.setting.id] && !same(settingValue(e.setting), e.setting.value));
  const cats = [...new Set(changed.map(e => e.category))];
  const name = e => PM51.rowLabel(e.setting), catName = c => titles.get(c) || humanize(c);
  const shown = (e, v) => { try { return String(PM51.valueText(e.setting, v)); } catch (_e) { return String(v); } };
  const d = { what: changed.length ? 'one' : 'everything', cat: cats[0] || '', id: changed[0] ? changed[0].setting.id : '' };
  const pick = () => d.what === 'one' ? changed.filter(e => e.setting.id === d.id) : d.what === 'section' ? changed.filter(e => e.category === d.cat) : changed;
  const opt = (v, l, cur) => `<option value="${escAttr(v)}"${v === cur ? ' selected' : ''}>${escapeHtml(l)}</option>`;
  /* the one picker the scope needs: a section for A section, a setting for One setting, none for Everything */
  const picker = () => d.what === 'section'
    ? `<label class="form-field o55-reset-cat"><span class="form-label">Section</span><select class="form-select" name="cat" aria-label="Section">${cats.map(c => opt(c, catName(c), d.cat)).join('') || opt('', 'No section has changes', '')}</select></label>`
    : d.what === 'one'
      ? `<label class="form-field o55-reset-one"><span class="form-label">Setting</span><select class="form-select" name="id" aria-label="Setting">${changed.map(e => opt(e.setting.id, `${name(e)} · ${catName(e.category)}`, d.id)).join('') || opt('', 'No setting is changed', '')}</select></label>`
      : '';
  const preview = () => {
    const list = pick();
    const lead = d.what === 'everything' ? '<p class="o55-reset-lead">Every setting in this project goes back to its default. Accounts, keys and history are kept, and a restore point is made first so you can undo it.</p>' : '';
    if (!list.length) return lead + `<p class="o55-reset-count">${d.what === 'everything' ? 'No setting is changed from its default right now.' : 'Nothing here is changed from its default.'}</p>`;
    return lead + `<p class="o55-reset-count">${list.length === 1 ? 'This setting goes' : `These ${list.length} settings go`} back to ${list.length === 1 ? 'its default' : 'their defaults'}:</p>`
      + `<div class="pm51-kv o55-reset-list">${list.map(e => `<div class="pm51-kv-row" data-setting-id="${escAttr(e.setting.id)}"><span>${escapeHtml(name(e))}</span><span>${escapeHtml(shown(e, settingValue(e.setting)))} → ${escapeHtml(shown(e, e.setting.value))}</span></div>`).join('')}</div>`;
  };
  const body = `<div class="o55-reset-form">
    <label class="form-field"><span class="form-label">What to reset</span><select class="form-select" name="what" aria-label="What to reset">${[['one', 'One setting'], ['section', 'A section'], ['everything', 'Everything']].map(([v, l]) => opt(v, l, d.what)).join('')}</select></label>
    <div class="o55-reset-picker">${picker()}</div>
    <div class="o55-reset-preview" aria-live="polite">${preview()}</div></div>`;
  openDialog({ title: 'Reset settings to defaults', subtitle: 'Pick one setting, a section or everything. You see what changes before anything is reset.', body, saveLabel: 'Reset',
    onOpen: overlay => {
      const f = overlay.querySelector('form'); if (!f) return;
      const sync = (redrawPicker) => {
        if (redrawPicker) PM51.redraw(overlay.querySelector('.o55-reset-picker'), picker());
        PM51.redraw(overlay.querySelector('.o55-reset-preview'), preview());
        const go = overlay.querySelector('button[type="submit"]'); if (go) go.disabled = d.what !== 'everything' && !pick().length;
      };
      f.addEventListener('change', ev => {
        const t = ev.target; if (!t || !t.name) return;
        if (t.name === 'what') { d.what = t.value; sync(true); return; }
        if (t.name === 'cat') d.cat = t.value;
        if (t.name === 'id') d.id = t.value;
        sync(false);
      });
      sync(false);
    },
    onSave: () => {
      if (d.what === 'everything') { o55AfterPaint(restoreAllProjectDefaults); return true; }
      const list = pick(); if (!list.length) return false;
      const done = list.filter(e => restoreSettingDefault(e.setting.id));
      if (!done.length) return true;
      saveState(); done.forEach(e => { try { refreshSettingRow(e.setting.id); } catch (_e) { /* not on screen */ } });
      allSettingsCatalogCache = null; searchIndexDirty = true;
      showToast(done.length === 1 ? 'Setting back to its default' : `${done.length} settings back to their defaults`, done.map(name).slice(0, 4).join(', ') + (done.length > 4 ? ` and ${done.length - 4} more` : ''), 'success');
      return true;
    } });
}
const o55ValuesDispatch = dispatchAction;
dispatchAction = function (action, el, event) {
  const id = el && el.dataset ? el.dataset.setting : null;
  const found = id ? findSettingGlobal(id) : null;
  switch (action) {
    case 'open-structured-setting': if (found) { const ed = (O55R[found.setting.id] || {}).editor, fn = ed && actions[ed.replace(/^pm51-/, '')]; if (fn) { fn(el, event); return; } (found.setting.control === 'keyvalue' ? o55MapEditor : o55ListEditor)(found); return; } break;
    case 'set-slider-override': if (found) { o55NumberDialog(found); return; } break;
    case 'manage-credential-reference': if (found) { o55KeyPanel(found); return; } break;
    case 'run-setting-action':
      if (found && found.setting.id === 'system.advanced.reset-defaults') { o55ResetDialog(); return; }
      if (found && found.setting.id !== 'restore-defaults') { o55RunAction(found); return; } break;
    case 'o55-go-owner': if (id) { o55GoOwner(id); return; } break;
    case 'o55-auto-number': if (found) { if (restoreSettingDefault(id)) { saveState(); refreshSettingRow(id); showToast((O55R[id] || {}).themeOwn ? "Back to the theme's own" : 'Back to automatic', PM51.rowLabel(found.setting), 'success', 2200); } return; } break;
    case 'set-setting': {
      if (found) { const v = el.dataset.value; if (!commitSettingValue(id, v)) return; refreshSettingRow(id); o55Changed(found.setting, v); return; }
      break;
    }
    case 'toggle-setting': {
      if (found) { const next = !settingValue(found.setting); if (!commitSettingValue(id, next)) return; saveState(); PM51.refreshSavedRow(id); o55Changed(found.setting, next); return; }
      break;
    }
  }
  return o55ValuesDispatch(action, el, event);
};
