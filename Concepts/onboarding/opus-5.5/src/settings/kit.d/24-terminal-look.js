/* O55 · the Terminal look rows and the terminal (Plans/Settings_System.md SSYS-051, Plans/FinalGUISpec.md F3-642).
   The terminal's appearance model reads the Project's code.terminal.* rows as its Settings layer, and its Customize
   screen's "All terminals" writes them, through the same transaction every row uses (commitSettingValues, saveState,
   refreshSettingRow, o55Notify, as PM_NIER does). This file only carries values; what each row's words mean to the
   terminal is the terminal's (home-redesign src/terminal/js/42-appearance.js, LINK).
     window.PM_TERMINAL_SETTINGS = {
       ready()      -> true while a Project's Settings can be written (not no-project mode, not read-only)
       values()     -> { 'code.terminal.<row>': value } for the rows a person changed, and '<id>#custom' for the text
                       typed under an earlier Custom choice (Terminal Colors, Terminal Font)
       set(writes)  -> { id: value | null }: one transaction; null puts the row back to its default, and forgets a value
                       a person still holds in a retired row the terminal reads once (RETIRED). false when refused
       has(id)      -> true when this Settings carries the row (a row canon admitted but the concept holds back, or not
                       yet published, is false, and the terminal keeps that field on this computer instead)
       version()    -> a number that moves whenever Settings saved
       onChange(fn) -> fn() after a save that changed a code.terminal.* row; returns an unsubscribe
     }
   Also:
     - Terminal Colors and Terminal Font offer their canon choices (SSYS-051: Follow look or a catalog scheme; F3-644:
       Follow look, the seven built-in faces and System monospace). A value stored from the earlier lists still shows as
       the current choice, and still means what it said (42-appearance.js reads it).
     - Import a Color Scheme imports into the terminal's catalog and makes it Terminal Colors (UCC-201's
       cmd.terminal.appearance.import_scheme), instead of the generic example panel.
     - the Terminal look group's owner line opens the terminal's Customize screen (Open Customize). */
(function o55TerminalLookModule() {
  const PREFIX = 'code.terminal.';
  const CUSTOM_ROWS = ['code.terminal.theme', 'code.terminal.font-family'];
  /* rows Settings no longer draws (placement retire_ids) whose stored value the terminal still reads once and then
     writes back as a current row (P10, Jared 2026-10-16: an amount means Flicker on) */
  const RETIRED = new Set(['code.terminal.flicker-amount']);
  const listeners = new Set();
  let ver = 0, seen = '';
  const ready = () => {
    try { return !!(state && state.settings && window.PM7_SETTINGS_TOME && window.PM7_SETTINGS_TOME.project() && state.settingsProjectionReadOnly !== true); }
    catch (e) { return false; }
  };
  function values() {
    const out = {};
    if (!state || !state.settings) return out;
    const changed = state.changed || {};
    Object.keys(state.settings).forEach(id => { if (id.indexOf(PREFIX) === 0 && changed[id]) out[id] = JSON.parse(JSON.stringify(state.settings[id])); });
    const typed = (state.pm51 && state.pm51.o55Custom) || {};
    CUSTOM_ROWS.forEach(id => { if (typed[id]) out[id + '#custom'] = String(typed[id]); });
    return out;
  }
  function notify() {
    let now = ''; try { now = JSON.stringify(values()); } catch (e) { now = String(Math.random()); }
    if (now === seen) return;
    seen = now;
    listeners.forEach(fn => { try { fn(); } catch (e) { /* a listener never blocks a save */ } });
  }
  /* every Settings change ends in saveState: the terminal hears about the ones that touched its rows */
  const o55TlSave = saveState;
  saveState = function () { const r = o55TlSave.apply(this, arguments); ver++; notify(); return r; };

  function set(writes) {
    if (!ready() || !writes || typeof writes !== 'object') return false;
    const put = {}, back = [], forget = [];
    Object.keys(writes).forEach(id => {
      if (id.indexOf(PREFIX) !== 0) return;
      const v = writes[id], clear = v === null || v === undefined;
      if (!findSettingGlobal(id)) { if (clear && RETIRED.has(id) && (state.changed || {})[id]) forget.push(id); return; }
      if (clear) { if ((state.changed || {})[id]) back.push(id); }
      else put[id] = v;
    });
    if (Object.keys(put).length && !commitSettingValues(put)) return false;
    for (const id of back) if (!restoreSettingDefault(id)) return false;
    forget.forEach(id => { delete state.changed[id]; });
    if (!Object.keys(put).length && !back.length && !forget.length) return true;
    saveState();
    Object.keys(put).concat(back).forEach(id => {
      try { if (root.querySelector(`[id="setting-${cssEscape(id)}"]`)) refreshSettingRow(id); } catch (e) { /* the row is not drawn now */ }
      if (typeof o55Notify === 'function') o55Notify(id, put[id]);
    });
    return true;
  }

  /* ---------- the canon choices of Terminal Colors and Terminal Font ---------- */
  const FACES = [['Follow look', 'Follow look'], ['jetbrains-mono', 'JetBrains Mono'], ['atkinson', 'Atkinson Hyperlegible Mono'], ['vt323', 'VT323'],
    ['departure', 'Departure Mono'], ['sixtyfour', 'Sixtyfour'], ['sixtyfour-raster', 'Sixtyfour Raster'], ['system', 'System monospace']];
  const catalog = () => { try { const A = window.PMT && window.PMT.Appearance; return A && typeof A.schemes === 'function' ? A.schemes() : []; } catch (e) { return []; } };
  const rowOf = id => (O55R[id] = Object.assign({}, O55R[id] || {}));
  const colors = rowOf('code.terminal.theme');
  colors.choices = ['Follow look'];
  colors.options = Object.assign({}, colors.options || {});
  /* the catalog lives in the terminal, which loads after Settings: its schemes join when the row is drawn */
  PM51.moreChoices('code.terminal.theme', () => catalog().map(s => {
    colors.options[s.id] = s.name;
    /* the public catalog (PMT.Appearance.schemes, 90-kind.js) names it mode; a raw scheme names it appearance */
    return { value: s.id, label: s.name, meta: (s.mode || s.appearance) === 'light' ? 'Light' : 'Dark' };
  }));
  /* round 2: the backgrounds (the terminal's 43-grounds.js) join Background Gradient and Background Image by name, each
     with its kind; the earlier words stay first (the terminal reads them as recipes of the scheme too) */
  const grounds = () => { try { const A = window.PMT && window.PMT.Appearance; return A && typeof A.grounds === 'function' ? A.grounds() : []; } catch (e) { return []; } };
  const KIND = { tonal: 'Tonal', wash: 'Wash', pattern: 'Pattern', scene: 'Scene', mark: 'Mark', moving: 'Moving' };
  const EARLIER = ['dusk', 'dawn', 'deep', 'paper', 'hills', 'grid', 'fibre'];   /* named by the inventory's own words */
  PM51.moreChoices('code.terminal.background-gradient', () => grounds().filter(g => g.gradient && EARLIER.indexOf(g.id) < 0).map(g => ({ value: g.name, label: g.name, meta: KIND[g.cat] || '' })));
  PM51.moreChoices('code.terminal.background-image', () => grounds().filter(g => !g.gradient && EARLIER.indexOf(g.id) < 0).map(g => ({ value: g.name, label: g.name, meta: KIND[g.cat] || '' })));
  /* Terminal Bell: Follow look or Off (Jared, 2026-10-16, P14); a stored Visual is Follow look (retired words below) */
  const bell = rowOf('code.terminal.bell');
  bell.choices = ['Follow look', 'Off'];
  bell.help = 'What happens when a program rings the bell: Follow look rings the look’s own bell, Off does nothing.';
  const font = rowOf('code.terminal.font-family');
  font.choices = FACES.map(f => f[0]);
  font.options = Object.assign({}, font.options || {}, Object.fromEntries(FACES));

  /* ---------- Import a Color Scheme ---------- */
  const imp = rowOf('code.terminal.import-scheme');
  imp.pm51 = 'o55-terminal-import';
  imp.actionLabel = imp.actionLabel || 'Import…';
  PM51.on('o55-terminal-import', () => {
    const A = window.PMT && window.PMT.Appearance;
    if (!A || typeof A.importFile !== 'function') { showToast('Import is not available', 'The terminal is not loaded on this page.', 'warning', 3600); return; }
    A.importFile({ onDone: r => {
      if (!r || !r.ok) { showToast('Could not import that scheme', (r && r.error) || 'The file is not a colour scheme.', 'error', 5200); return; }
      if (set({ 'code.terminal.theme': r.id })) showToast('Saved', `Terminal colors: ${r.name}.`, 'success', 2600);
      else showToast('Imported', `${r.name} is in the terminal's schemes. Settings could not be changed here.`, 'warning', 4200);
    } });
  });

  /* ---------- the Customize screen from Settings: the Terminal look group's owner line ----------
     Settings' rows set one field at a time; the terminal's Customize screen shows them on a live preview. Its button
     opens the screen over Settings, as the Editor look group's does (25-editor-look.js), on the terminal last typed in,
     in "All terminals", the scope these rows hold; a close gives the focus back to the button, on the same row. It used
     to go Home and leave you there after Done (FO-148). With no terminal on Home it opens one there first. */
  const look = PLACEMENT && PLACEMENT.sections && PLACEMENT.sections['editor-terminal-look'];
  if (look && !look.owner) look.owner = { text: 'See every look option on a live terminal, with a preview, in the terminal’s Customize screen.', buttons: [{ label: 'Open Customize', action: 'pm51-o55-terminal-customize' }] };
  PM51.on('o55-terminal-customize', el => {
    const P = window.PMT;
    if (!P || typeof P.sessions !== 'function' || typeof P.view !== 'function') { showToast('Not available', 'The terminal is not loaded on this page.', 'warning', 3600); return; }
    /* the button, or the same button drawn again by a row refresh while the screen was open */
    const btn = el && el.closest ? el.closest('[data-action="pm51-o55-terminal-customize"]') : null;
    const opener = btn && new WeakRef(btn);
    const returnFocus = () => (opener && opener.deref()?.isConnected ? opener.deref() : document.querySelector('#pm-settings-root [data-action="pm51-o55-terminal-customize"]'));
    /* the terminal last typed in, whether or not Home is showing (the screen has its own live preview) */
    const last = () => P.sessions().map(s => P.view(s.id)).filter(v => v && v.root && v.root.isConnected && typeof v.openAppearance === 'function')
      .sort((a, b) => (b.lastInput || 0) - (a.lastInput || 0))[0];
    /* All terminals for this visit; the scope picked on the terminal's own screen stays as it was for its menu */
    const go = v => { if (!v.pop) v.openAppearance({ scope: 'app', returnFocus }); };
    const now = last(); if (now) { go(now); return; }
    try { if (window.PM_HOME && typeof window.PM_HOME.open === 'function') window.PM_HOME.open({ kind: 'terminal' }); } catch (e) { /* said below */ }
    let tries = 0;
    (function wait() {
      const v = last(); if (v) { go(v); return; }
      if (++tries < 30) setTimeout(wait, 100); else showToast('No terminal to show', 'Open a terminal on Home, then choose Appearance in its menu.', 'info', 3600);
    })();
  });

  /* ---------- retired words and rows (Jared, 2026-10-16), read once wherever Settings takes its values ----------
     P14: Bell's Visual is Follow look. A row shows it as Follow look (settingValue), a write of it saves Follow look
     (normalizedSettingValue), and a stored Visual is stored again as Follow look whenever Settings loads, resets,
     imports or switches project (ensureStateShape).
     P10: a stored Flicker Amount means Flicker on only where no Flicker is stored (an Off stays Off), and is forgotten
     either way, so no reset can bring it back. The terminal reads it by the same rule (42-appearance.js). */
  const BELL = PREFIX + 'bell', FLICKER = PREFIX + 'flicker', AMOUNT = PREFIX + 'flicker-amount';
  const bellWord = v => (typeof v === 'string' && v.trim().toLowerCase() === 'visual' ? 'Follow look' : v);
  function migrateStored() {
    if (!state || !state.settings) return false;
    let moved = false;
    if (bellWord(state.settings[BELL]) !== state.settings[BELL]) { state.settings[BELL] = 'Follow look'; moved = true; }
    const changed = state.changed || {};
    if (changed[AMOUNT]) {
      if (!changed[FLICKER] && parseFloat(state.settings[AMOUNT]) > 0) { state.settings[FLICKER] = true; changed[FLICKER] = true; }
      delete changed[AMOUNT];
      moved = true;
    }
    return moved;
  }
  const o55TlShape = ensureStateShape;
  ensureStateShape = function () {
    const r = o55TlShape.apply(this, arguments);
    try { if (migrateStored()) saveState(); } catch (e) { /* the next load reads it again */ }
    return r;
  };
  const o55TlValue = settingValue;
  settingValue = function (setting) { const v = o55TlValue.apply(this, arguments); return setting && setting.id === BELL ? bellWord(v) : v; };
  const o55TlNormal = normalizedSettingValue;
  normalizedSettingValue = function (id, value) { return o55TlNormal.call(this, id, id === BELL ? bellWord(value) : value); };
  try { if (migrateStored()) saveState(); } catch (e) { /* the next load reads it again */ }

  seen = (() => { try { return JSON.stringify(values()); } catch (e) { return ''; } })();
  window.PM_TERMINAL_SETTINGS = Object.freeze({
    ready, values, set, version: () => ver,
    has: id => { try { return typeof id === 'string' && id.indexOf(PREFIX) === 0 && !!findSettingGlobal(id); } catch (e) { return false; } },
    onChange: fn => { if (typeof fn !== 'function') return () => {}; listeners.add(fn); return () => { listeners.delete(fn); }; }
  });
})();
