"""O55 Settings layer: swap the live shell's historical T50 Settings refresh for the Opus 5.5 fork in ../src/settings.

The assembled live input comes from ../base/. Its Settings engine retains the T50 fixture
bands (providers, forges, events, sounds) and the appended pm51 kit + managers module, and its head carries
<style id="pm51-settings-refresh">. This step replaces exactly those pieces with the fork, so the managers are
authored as real source files here instead of as patches:

* src/settings/kit.js, managers/*.js, data.json + data.d/*.json, placement.json, styles.css — forked from
  Concepts/pm7-tools/settings_refresh (T50) and reworked for Opus 5.5;
* the T50 transform's own one-time edits (name renames, sound factory, reference-row export, widened walkers) are
  already in the base and are kept; the fork may add `o55EngineRenames` ([old, new] pairs applied exactly once to
  the engine outside the module) for copy that lives in the engine.

The placement validator and module assembly are the T50 functions, pointed at the fork's folder.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import base_source
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PKG = TOOLS.parent
FORK = PKG / 'src' / 'settings'
T50_SOURCE = PKG.parents[1] / 'pm7-tools' / 'settings_refresh_source.py'
MARKER = '/* PM51_SETTINGS_REFRESH */\n'
BOOT = '  boot();\n})();'
STYLE_OPEN = '<style id="pm51-settings-refresh">\n'

# Approved canon may precede its concept UI. Do not publish generic fallback rows for
# these pending features. The editor-customizer and Glass owners remove their IDs
# when their feature lands, after its Settings placement and controls are integrated.
# Coordinator direction: pm-mail 1015011245-ba7b, 2026-10-15 UTC.
# general.visual.wallpaper left with Glass's publish (pm-mail 1015131953-255d): build.py step 6 now carries the
# wallpapers package, whose Settings gallery takes the row's place (wallpapers.js, setting-general.visual.wallpaper).
# Terminal round 5 maps all ten canonical background, bezel and mask rows through LINK.
CONCEPT_PENDING_ROWS: set[str] = set()


def _t50():
    """Load the T50 transform module with its source folder re-pointed at the fork."""
    spec = importlib.util.spec_from_file_location('o55_t50_settings_source', T50_SOURCE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.SRC = FORK
    mod.HERE = FORK.parent  # load_data() reads HERE / 'settings_refresh' / 'data.d'; re-pointed below
    mod.load_data = _load_data
    return mod


def _deep_merge(base, extra):
    if isinstance(base, dict) and isinstance(extra, dict):
        out = dict(base)
        for key, value in extra.items():
            out[key] = _deep_merge(base[key], value) if key in base else value
        return out
    return extra


def _load_data() -> dict:
    data = json.loads((FORK / 'data.json').read_text(encoding='utf-8'))
    for path in sorted((FORK / 'data.d').glob('*.json')):
        data = _deep_merge(data, json.loads(path.read_text(encoding='utf-8')))
    return data


def o55_data() -> dict:
    """src/settings/o55/*.json, one key per file stem (labels.json -> O55S.labels). Per-row decisions are split by
    manager in o55/rows.d/*.json and merged into O55S.rows.rows (a row id may be decided in one file only)."""
    data = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted((FORK / 'o55').glob('*.json'))}
    rows, owner = {}, {}
    for p in sorted((FORK / 'o55' / 'rows.d').glob('*.json')):
        for rid, meta in json.loads(p.read_text(encoding='utf-8')).get('rows', {}).items():
            if rid in rows:
                raise ValueError(f'row {rid} is decided in both {owner[rid]} and {p.name}')
            rows[rid], owner[rid] = meta, p.name
    data['rows'] = {'rows': rows}
    data['canonModels'] = canon_model_rows()
    data['optionWords'] = {row['id']: row['option_labels'] for row in _inventory_doc().get('settings', []) if row.get('option_labels')}
    return data


def canon_model_rows() -> dict:
    """FO-182/183: every `model_picker` row of Plans/settings_inventory.json, as O55S.canonModels: what the shared model
    picker (kit.d/31-model-rows.js) reads for a row. Its own inherit label (`option_labels.inherit`) and the row it
    inherits from (`model_picker.inherit_from`), its stored choices that are not a model (`options`: inherit, Default,
    None, auto), its default, its catalog and where depth goes (`model_picker.effort`). The base page's pinned reference
    still calls eleven of these rows a `select` with the old global "Same as the project"; this is the canon they read."""
    inventory = PKG.parents[2] / 'Plans' / 'settings_inventory.json'
    if not inventory.exists():
        return {}
    out = {}
    for r in json.loads(inventory.read_text(encoding='utf-8'))['settings']:
        if r.get('type') != 'model_picker':
            continue
        mp = r.get('model_picker') or {}
        out[r['id']] = {
            'label': r.get('label'),
            'options': [o for o in (r.get('options') or []) if isinstance(o, str)],
            'default': r.get('default'),
            'inheritLabel': (r.get('option_labels') or {}).get('inherit'),
            'inheritFrom': mp.get('inherit_from'),
            'catalog': mp.get('catalog'),
            'effort': mp.get('effort'),
            'requires': mp.get('requires_enabled') or [],
            'home': (r.get('layering') or {}).get('home'),
        }
    return out


def placement() -> dict:
    """placement.json plus o55/placement.d/*.json: `sections` merge by id (a patch may add or change fields, or drop a
    section with null), `overrides` are prepended in file order (first match wins, so a patch beats the base),
    `managers` and `pages` merge by id, `hand_moves` are appended in file order (after the base's moves),
    `hand_drops` ({page: [hand row ids]}) name hand-written rows that only repeat an inventory row and are not drawn,
    `hand_ids` ({old id: inventory id}) give hand-written rows admitted to Plans/settings_inventory.json their ids, and
    `retire_ids` (a list) name inventory ids whose row is retired: drawn nowhere, found by no search, never placed."""
    base = json.loads((FORK / 'placement.json').read_text(encoding='utf-8'))
    extra_rules = []
    for p in sorted((FORK / 'o55' / 'placement.d').glob('*.json')):
        patch = json.loads(p.read_text(encoding='utf-8'))
        for sid, sec in patch.get('sections', {}).items():
            if sec is None:
                base['sections'].pop(sid, None)
            else:
                base['sections'][sid] = dict(base['sections'].get(sid, {}), **sec)
        for mid, meta in patch.get('managers', {}).items():
            base['managers'][mid] = dict(base['managers'].get(mid, {}), **meta)
        for pid, meta in patch.get('pages', {}).items():
            base['pages'][pid] = dict(base['pages'].get(pid, {}), **meta)
        base['hand_moves'] = base.get('hand_moves', []) + [dict(m, _patch=p.name) for m in patch.get('hand_moves', [])]
        base.setdefault('hand_ids', {}).update(patch.get('hand_ids', {}))
        for ws, ids in patch.get('hand_drops', {}).items():
            have = base.setdefault('hand_drops', {}).setdefault(ws, [])
            have += [i for i in ids if i not in have]
        retired = base.setdefault('retire_ids', [])
        retired += [i for i in patch.get('retire_ids', []) if i not in retired]
        waiting = base.setdefault('retire_with_canon', [])
        waiting += [i for i in patch.get('retire_with_canon', []) if i not in waiting]
        extra_rules += [dict(r, _patch=p.name) for r in patch.get('overrides', [])]
    base['overrides'] = extra_rules + base.get('overrides', [])
    return apply_retire_with_canon(base, _inventory_doc())


INVENTORY = PKG.parents[2] / 'Plans' / 'settings_inventory.json'
PENDING_INVENTORY = PKG.parents[1] / 'settings-managers' / 'fable-5.2-refine' / 'proposed' / 'browser-rows.json'


def _inventory_doc() -> dict:
    return json.loads(INVENTORY.read_text(encoding='utf-8')) if INVENTORY.exists() else {}


def _pending_rows(inventory: dict, existing: set[str], need) -> list[dict]:
    if not PENDING_INVENTORY.is_file():
        return []
    active = {r['id']: r for r in inventory['settings']}
    retired = existing | set(inventory.get('retired_input_ids', []))
    pending = json.loads(PENDING_INVENTORY.read_text(encoding='utf-8'))['rows']
    seen: set[str] = set()
    admitted: list[dict] = []
    for row in pending:
        rid = row['id']
        need(rid not in seen, f'O55 placement: pending row {rid} is duplicated in the pending rows')
        seen.add(rid)
        if rid in active:
            need(active[rid] == row, f'O55 placement: pending row {rid} is already in the inventory with different content')
            continue
        need(rid not in retired, f'O55 placement: pending row {rid} is duplicate, already in the inventory, or retired')
        admitted.append(row)
    return admitted


def canon_retired(ids, inventory_doc: dict) -> list[str]:
    """The ids of `retire_with_canon` that the canonical inventory no longer holds as active rows: gone from its
    `settings` rows, or listed at its root as `retired_input_ids`. An inventory that cannot be read retires nothing."""
    if not inventory_doc:
        return []
    active = {r['id'] for r in inventory_doc.get('settings', []) if isinstance(r, dict) and 'id' in r}
    inputs = set(inventory_doc.get('retired_input_ids') or [])
    return [i for i in ids if i not in active or i in inputs]


def apply_retire_with_canon(merged: dict, inventory_doc: dict) -> dict:
    """`retire_with_canon` (a placement.d list) names rows a Plans change is to retire: they stay drawn where their
    rules put them until Plans/settings_inventory.json stops listing them as active rows, and from that build on they
    are retired like `retire_ids` (drawn nowhere, found by no search), with nothing else to edit. FO-167 parks the 43
    memory rows the quiet Memory design hides or removes this way until stream P's Settings batch lands (2026-11-12).
    A rule left naming none of its ids is dropped, and so is a section marked `until_canon` that no rule fills."""
    gone = canon_retired(merged.get('retire_with_canon', []), inventory_doc)
    merged['retire_with_canon_now'] = gone
    if not gone:
        return merged
    drop = set(gone)
    merged['retire_ids'] = merged.get('retire_ids', []) + [i for i in gone if i not in merged.get('retire_ids', [])]
    rules = []
    for r in merged.get('overrides', []):
        if not r.get('ids') or not drop.intersection(r['ids']):
            rules.append(r)
            continue
        left = [i for i in r['ids'] if i not in drop]
        if left:
            rules.append(dict(r, ids=left))
    merged['overrides'] = rules
    filled = {r['section'] for r in rules}
    for sid in [s for s, sec in merged['sections'].items() if sec.get('until_canon') and s not in filled]:
        merged['sections'].pop(sid)
    return merged


def module_source() -> str:
    """The T50 module layout (PM51_DATA, PM51_PLACEMENT, kit, managers) plus the Opus 5.5 additions: O55S (the o55
    data files) before the kit, and kit.d/*.js right after it, so every manager renders through the reworked kit."""
    kit = (FORK / 'kit.js').read_text(encoding='utf-8')
    extra = [f'/* ---- kit.d/{p.name} ---- */\n' + p.read_text(encoding='utf-8') for p in sorted((FORK / 'kit.d').glob('*.js'))]
    managers = [f'/* ---- {p.name} ---- */\n' + p.read_text(encoding='utf-8') for p in sorted((FORK / 'managers').glob('*.js'))]
    data = _load_data()
    body = ('const PM51_DATA = ' + json.dumps(data['extras'], ensure_ascii=False) + ';\n'
            + 'const PM51_PLACEMENT = ' + json.dumps(placement(), ensure_ascii=False) + ';\n'
            + 'const O55S = ' + json.dumps(o55_data(), ensure_ascii=False) + ';\n'
            + kit + '\n' + '\n'.join(extra) + '\n' + '\n'.join(managers))
    return "(function pm51SettingsRefresh(){\n'use strict';\n" + body + "\n})();\n"


def styles() -> str:
    parts = [base_source.read_text_source(FORK / 'styles.css')]
    parts += [f'/* ---- styles.d/{p.name} ---- */\n' + base_source.read_text_source(p) for p in sorted((FORK / 'styles.d').glob('*.css'))]
    return inline_fonts('\n'.join(parts))


FONT_DIR = FORK / 'nier' / 'fonts'
FONT_URL = re.compile(r'url\("o55font:([\w.-]+\.woff2)"\)')


def inline_fonts(css: str, font_dir: Path = FONT_DIR) -> str:
    """Embedded faces (NieR Mode's, in nier/fonts; the page's web fonts, in src/fonts): url("o55font:<file>") in the CSS
    becomes a base64 data: URI read from font_dir, so the page never asks the network for a font. A missing file stops
    the build.
    Every '/' of the base64 is written %2F (a data: URL is percent-decoded before its base64 is read, so the bytes are
    the same): scripts/pm-gui-asset-policy.py reads any '//' followed later by 'svg', 'icon' and the like as a remote
    icon or font URL, and a raw base64 run contains both by chance."""
    import base64

    def data_uri(m: re.Match) -> str:
        # The page's 'JetBrains Mono' code face (DL-161, D17) reuses NieR Mode's files, so a name missing from font_dir
        # is looked up in nier/fonts: one copy of the bytes in the repository for both families.
        path = font_dir / m.group(1)
        if not path.is_file():
            path = FONT_DIR / m.group(1)
        if not path.is_file():
            raise ValueError(f'O55: embedded font {m.group(1)!r} is not in {font_dir.relative_to(PKG)} or {FONT_DIR.relative_to(PKG)}')
        return 'url("data:font/woff2;base64,' + base64.b64encode(path.read_bytes()).decode('ascii').replace('/', '%2F') + '")'
    return FONT_URL.sub(data_uri, css)


# The page's web fonts share their bytes with 5.6 Pro (Plans/DRY_Rules.md DR-050): every face 5.6 Pro embeds must be in
# src/fonts byte for byte, so both concepts render the same face. 5.6 Pro is read, never written.
PRO56_FONT_CSS = [PKG.parents[1] / 'chat-assistant-concepts' / '5.6 Pro' / name for name in ('styles.css', 'pmx-system.css')]


def shared_font_drift(font_dir: Path) -> list[str]:
    import base64
    import hashlib
    import urllib.parse
    if not all(p.is_file() for p in PRO56_FONT_CSS):
        print('NOTE: 5.6 Pro is not checked out here; the shared-font check (DR-050) was skipped', file=sys.stderr)
        return []
    ours = {hashlib.sha256(p.read_bytes()).hexdigest() for p in [*font_dir.glob('*.woff2'), *FONT_DIR.glob('*.woff2')]}
    problems = []
    for css in PRO56_FONT_CSS:
        for m in re.finditer(r'@font-face\s*\{([^}]*)\}', base_source.read_text_source(css)):
            data = re.search(r'base64,([A-Za-z0-9+/=%]+)', m.group(1))
            if not data:
                continue
            raw = base64.b64decode(urllib.parse.unquote(data.group(1)))
            if hashlib.sha256(raw).hexdigest() not in ours:
                family = re.search(r'font-family:\s*([^;]+);', m.group(1))
                weight = re.search(r'font-weight:\s*([^;]+);', m.group(1))
                problems.append(f'5.6 Pro {css.name} embeds a face that src/fonts lacks byte for byte (DR-050): '
                                f'{family.group(1) if family else "?"} {weight.group(1) if weight else ""}')
    return problems


# Text faces that carry PM Symbols (src/css/03-symbols.css). Nunito and Georgia are left out on purpose: Nunito only
# stands behind Poppins, and Georgia sets one "i".
SYMBOL_MIRRORED = {'Inter', 'Poppins', 'IBM Plex Mono', 'JetBrains Mono', 'PM NieR Sans', 'PM NieR Mono'}


def _font_faces(css: str) -> list[tuple[str, str, str, str, str]]:
    """(family, style, weight, src, unicode-range) of every @font-face, values normalised."""
    out = []
    for m in re.finditer(r'@font-face\s*\{([^}]*)\}', re.sub(r'/\*.*?\*/', '', css, flags=re.S)):
        body = m.group(1)

        def get(prop: str, default: str = '') -> str:
            v = re.search(prop + r'\s*:\s*([^;]+)', body)
            return re.sub(r'\s+', ' ', v.group(1)).strip().strip('\'"') if v else default
        out.append((get('font-family'), get('font-style', 'normal'), get('font-weight', '400'), get('src'),
                    get('unicode-range')))
    return out


def web_font_checks(src: Path) -> list[str]:
    """DR-050's shared 5.6 Pro faces, and PM Symbols: each symbol face repeats a text face's family, style and weight
    exactly (a mismatch makes Chrome drop the text face), every text face of a mirrored family has its symbol face,
    the unicode-range is exactly the drawn glyphs, and every re-stated platform stack still matches the base page."""
    problems = shared_font_drift(src / 'fonts')
    css_files = sorted((src / 'css').glob('*.css')) + [FORK / 'styles.css'] + sorted((FORK / 'styles.d').glob('*.css'))
    faces = [f for p in css_files for f in _font_faces(base_source.read_text_source(p))]
    text = {(f, s, w) for f, s, w, u, _ in faces if 'pm-symbols' not in u}
    sym = [(f, s, w, r) for f, s, w, u, r in faces if 'pm-symbols' in u]
    drawn = sorted(int(p.stem[1:], 16) for p in (src / 'fonts' / 'symbols' / 'svg' / 'sans' / '400').glob('u*.svg'))
    want_range = ', '.join(f'U+{cp:04X}' for cp in drawn)
    for f, s, w, r in sym:
        if f not in ('PM Symbols', 'PM Symbols Mono') and (f, s, w) not in text:
            problems.append(f'PM Symbols face {f} {s} {w} matches no text face of that family, style and weight')
        if r != want_range:
            problems.append(f'PM Symbols face {f} {s} {w}: unicode-range is not the drawn glyphs ({want_range})')
    for f, s, w in sorted(text):
        if f in SYMBOL_MIRRORED and (f, s, w) not in {(a, b, c) for a, b, c, _ in sym}:
            problems.append(f'text face {f} {s} {w} has no PM Symbols face (src/css/03-symbols.css)')
    # Script slices (DL-161, amended 2026-10-09): a family's Latin face comes after its unicode-range slices, so the
    # Latin bytes win every code point they share, and every embedded file is listed in src/fonts/SOURCE.md.
    seen_latin = set()
    for f, s, w, u, _ in faces:
        if 'pm-symbols' in u:
            continue
        if '-latin-' in u and '-latin-ext-' not in u:
            seen_latin.add((f, s, w))
        elif (f, s, w) in seen_latin:
            problems.append(f'{f} {s} {w}: the slice {u} comes after the Latin face; declare the Latin face last')
    listed = set(re.findall(r'`([\w.-]+\.woff2)`', (src / 'fonts' / 'SOURCE.md').read_text(encoding='utf-8')))
    for path in sorted((src / 'fonts').glob('*.woff2')) + sorted(FONT_DIR.glob('*.woff2')):
        if path.name not in listed:
            problems.append(f'{path.name} is embedded but not listed in src/fonts/SOURCE.md')
    base = base_source.assemble().decode('utf-8')
    sym_css = base_source.read_text_source(src / 'css' / '03-symbols.css')
    for sel, prop, rest in re.findall(r"^([^@{}\n]+?)\s*\{\s*(font-family|--mono-font)\s*:\s*'PM Symbols Mono',\s*([^;]+);",
                                      sym_css, re.M):
        if prop == '--mono-font':
            ok = re.search(r'--mono-font:\s*' + re.escape(rest) + ';', base)
        else:
            ok = re.search(r'(?:^|[}\s])' + re.escape(sel.strip()) + r'\s*\{[^}]*font-family:\s*' + re.escape(rest) + ';', base)
        if not ok:
            problems.append(f'03-symbols.css re-states {sel.strip()} {prop}: {rest}, which the base page no longer has')
    return problems


def check_retire_ids(retired: set, active: set, inventory_doc: dict, row_ids: set, need) -> None:
    """A retired id (placement `retire_ids`) names either a row the reference holds (active), or an input the canonical
    inventory lists at its root as `retired_input_ids`: migration-only metadata outside its active `settings` rows, read
    once and never written (Q22: `general.visual.nier-mode`). Such an input has no active inventory row and no row
    decision here (o55/rows.d), so nothing draws or writes it. Any other id is refused, as before. Builds both with an
    inventory that still holds the row and has no root key, and with one that lists the id at its root instead."""
    retired_inputs = set(inventory_doc.get('retired_input_ids') or [])
    canon_rows = {r['id'] for r in inventory_doc.get('settings', []) if isinstance(r, dict) and 'id' in r}
    for rid in sorted(retired_inputs):
        need(rid not in canon_rows, f'O55 placement: retired input {rid} is still an active inventory row')
    for rid in sorted(retired):
        need(rid in active or rid in retired_inputs, f'O55 placement: retire_ids names unknown id {rid}')
        if rid in retired_inputs and rid not in active:
            need(rid not in row_ids, f'O55 placement: retired input {rid} still has a row decision in o55/rows.d')


def validate(merged: dict, engine: str, t50, need) -> dict:
    """The kit resolves every canonical id first-match-wins (hand-rendered, then the first override rule that names or
    globs it, then its subgroup, then its page default); a placement.d patch's rules come first, so it can re-home ids a
    base rule also names. Checked: every id lands in a real section of a real manager tab or page, no page default is
    used, every rule wins at least one id, subgroups cover the reference exactly, and managers named by sections exist
    in exactly one manager file. A retired id (retire_ids) must be a reference id that no hand page draws and no rule
    names; it is placed nowhere."""
    import fnmatch
    rows = t50.reference_rows(engine)
    by_id = {r['id']: r for r in rows}
    sections, managers, pages = merged['sections'], merged['managers'], merged['pages']
    files = {p.name: p.read_text(encoding='utf-8') for p in sorted((FORK / 'managers').glob('*.js'))}
    for mid, meta in managers.items():
        owners = [n for n, body in files.items() if f"const ID = '{mid}';" in body]
        need(len(owners) == 1, f'O55 placement: manager {mid!r} defined by {owners}')
        tabs = set(re.findall(r"\{ id: '([a-z-]+)', label: '", files[owners[0]]))
        for tab in meta.get('tabs', {}):
            need(tab in tabs, f'O55 placement: manager {mid!r} tab {tab!r} not in {owners[0]}')
    for sid, sec in sections.items():
        to = sec['to']
        need(to in managers or to in pages, f'O55 placement: section {sid!r} points at unknown {to!r}')
        if to in managers and managers[to].get('tabs'):
            need(sec.get('tab') in managers[to]['tabs'], f'O55 placement: section {sid!r} needs a tab of {to!r}')
    for mv in merged.get('hand_moves', []):
        if mv.get('_patch'):
            need(mv.get('to_section') in sections, f"O55 placement: {mv['_patch']} moves hand rows to unknown section {mv.get('to_section')!r}")
            need(pages.get(mv.get('workspace'), {}).get('hand'), f"O55 placement: {mv['_patch']} moves hand rows from {mv.get('workspace')!r}, which draws none")
    inventory = PKG.parents[2] / 'Plans' / 'settings_inventory.json'
    if merged.get('hand_ids') and inventory.exists():
        known = {r['id'] for r in json.loads(inventory.read_text(encoding='utf-8'))['settings']}
        for old_id, new_id in merged['hand_ids'].items():
            need(new_id in known, f'O55 placement: hand row {old_id!r} maps to {new_id!r}, which Plans/settings_inventory.json does not hold')
    for ws in merged.get('hand_drops', {}):
        need(pages.get(ws, {}).get('hand'), f'O55 placement: hand_drops names {ws!r}, which draws no hand rows')
    hand = set(t50.HAND_CANONICAL_RE.findall(engine))
    rules = merged.get('overrides', [])
    retired = set(merged.get('retire_ids', []))
    inventory_doc = json.loads(inventory.read_text(encoding='utf-8')) if inventory.exists() else {}
    check_retire_ids(retired, set(by_id), inventory_doc, set(o55_data()['rows']['rows']), need)
    for rid in sorted(retired):
        need(rid not in hand, f'O55 placement: retired id {rid} is drawn by a hand page')
        need(not any(rid in r.get('ids', []) for r in rules), f'O55 placement: retired id {rid} is still named by a rule')
    wins = [0] * len(rules)
    resolved = {}
    for row in rows:
        rid = row['id']
        if rid in retired:
            continue
        if rid in hand:
            resolved[rid] = None
            continue
        hit = next((i for i, r in enumerate(rules) if rid in r.get('ids', []) or (r.get('glob') and fnmatch.fnmatchcase(rid, r['glob']))), None)
        if hit is not None:
            wins[hit] += 1
            resolved[rid] = rules[hit]['section']
        else:
            resolved[rid] = merged['subgroups'].get(f"{row['cat']}.{row['sub']}")
        need(resolved[rid] in sections, f'O55 placement: {rid} resolves to missing section {resolved[rid]!r}')
        need(resolved[rid] not in set(merged['page_defaults'].values()), f'O55 placement: {rid} fell back to a page default')
    for i, r in enumerate(rules):
        for rid in r.get('ids', []):
            need(rid in by_id, f'O55 placement: rule names unknown id {rid}')
        if r.get('_patch'):
            need(wins[i] >= 1, f"O55 placement: {r['_patch']} rule for {r['section']!r} wins no id")
    declared = {f"{c}.{s['id']}" for c, meta in json.loads(engine[engine.index('window.PM12_REFERENCE = ') + 24:engine.index('\n', engine.index('window.PM12_REFERENCE = '))].rstrip(';'))['byCat'].items() for s in meta.get('subgroups', [])}
    need(set(merged['subgroups']) == declared, 'O55 placement: subgroups must cover exactly the reference subgroups')
    per = {}
    for rid, sid in resolved.items():
        if sid:
            per[sections[sid]['to']] = per.get(sections[sid]['to'], 0) + 1
    composed = sum(1 for rid, sid in resolved.items() if sid and sections[sid].get('composed'))
    return {'ids': len(rows), 'hand': len(hand), 'retired': sorted(retired), 'per_destination': per, 'composed_rows': composed,
            'advanced_rows': sum(1 for rid, sid in resolved.items() if sid and sections[sid].get('advanced'))}


def _band(text: str, start: str, end: str, replacement: str, need, label: str) -> str:
    need(text.count(start) == 1, f'O55 settings: band start {label!r} found {text.count(start)} times')
    i = text.index(start)
    j = text.find(end, i)
    need(j > i, f'O55 settings: band end {label!r} missing')
    return text[:i] + replacement + text[j:]


def _canon_defaults(doc: str, need) -> tuple[str, list]:
    """The base sources carry the historical inventory in the Settings engine's reference.
    Rows whose default Plans/settings_inventory.json has since changed by decision
    (DL-107 turned chat sounds on, DL-108 made Queue the busy-send default) take the canon default, recommendation and
    description, so the concept never shows a superseded default. Theme-owned defaults ("theme") are handled by the
    look layer, and empty and missing secrets mean the same, so neither is patched."""
    inventory = PKG.parents[2] / 'Plans' / 'settings_inventory.json'
    if not inventory.exists():
        return doc, []
    canon = {r['id']: r for r in json.loads(inventory.read_text(encoding='utf-8'))['settings']}
    empty = (None, '', {}, [])
    changed = set()
    for rid, row in canon.items():
        needle = '{"id":' + json.dumps(rid) + ','
        at = doc.find(needle)
        while at != -1:
            depth, end, quoted, esc = 0, at, False, False
            for end in range(at, len(doc)):
                ch = doc[end]
                if quoted:
                    esc, quoted = (False, quoted) if esc else (ch == '\\', ch != '"')
                elif ch == '"':
                    quoted = True
                elif ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        break
            old = json.loads(doc[at:end + 1])
            new_default = row.get('default')
            if (new_default not in empty and new_default != 'theme' and old.get('default') not in empty
                    and old.get('default') != new_default):
                old.update({k: row[k] for k in ('default', 'recommended', 'desc') if k in row})
                # a canon default that is none of the old choices came with canon's own choices: take them too, and
                # drop an old recommendation that is none of them ("Keep terminal output for" showed "Keep Saved
                # Scrollback" over five old choices it is not one of, lane-code, 2026-11-11)
                canon_opts = row.get('options')
                if (isinstance(old.get('options'), list) and isinstance(canon_opts, list)
                        and new_default not in old['options'] and new_default in canon_opts):
                    old['options'] = canon_opts
                    if 'recommended' not in row and old.get('recommended') not in canon_opts:
                        old.pop('recommended', None)
                text = json.dumps(old, ensure_ascii=False, separators=(',', ':'))
                doc = doc[:at] + text + doc[end + 1:]
                end = at + len(text) - 1
                changed.add(rid)
            at = doc.find(needle, end + 1)
    return doc, sorted(changed)


def _inventory_rows(doc: str, merged: dict, need) -> tuple[str, list[str], list[str]]:
    """Rows admitted to Plans/settings_inventory.json after the base page was pinned join PM12_REFERENCE, so a
    manager can bind them (PM51.bound, composed placement sections) and search, Details, All Settings and transfer know
    them. Rows the hand-written pages already draw under an admitted id (placement `hand_ids`) are left to those pages."""
    inventory = _inventory_doc()
    if not inventory:
        return doc, [], []
    hand = set((merged.get('hand_ids') or {}).values())
    key = 'window.PM12_REFERENCE = '
    need(doc.count(key) == 1, 'O55 settings: PM12_REFERENCE anchor drift')
    s = doc.index(key) + len(key)
    e = doc.index('\n', s)
    ref = json.loads(doc[s:e].rstrip(';'))
    have = {r['id'] for c in ref['byCat'].values() for r in c.get('settings', [])}
    added = [r for r in inventory['settings']
             if r['id'] not in have and r['id'] not in hand and r['id'] not in CONCEPT_PENDING_ROWS]
    pending = _pending_rows(inventory, have | set(merged.get('retire_ids', [])), need)
    for r in added + pending:
        cat, sub, _ = r['id'].split('.', 2)
        need(cat in ref['byCat'] and any(g['id'] == sub for g in ref['byCat'][cat].get('subgroups', [])),
             f'O55 settings: admitted row {r["id"]} has no reference subgroup')
        ref['byCat'][cat]['settings'].append(dict(r, cat=cat, sub=sub))
    if not added and not pending:
        return doc, [], []
    ref['total'] = sum(len(c.get('settings', [])) for c in ref['byCat'].values())
    doc = doc[:s] + json.dumps(ref, ensure_ascii=False, separators=(',', ':')) + ';' + doc[e:]
    return doc, [r['id'] for r in added], [r['id'] for r in pending]


def apply(doc: str, need) -> tuple[str, dict]:
    t50 = _t50()
    doc, canon_defaults = _canon_defaults(doc, need)
    data = _load_data()
    t50.load_placement()  # duplicate-key guard on the base file
    merged = placement()
    doc, canon_rows, pending_rows = _inventory_rows(doc, merged, need)
    css = styles()
    for bad in ['backdrop-filter', 'url(#']:
        need(bad not in css, 'O55 settings: unsupported paint primitive in CSS: ' + bad)

    m = re.search(r'(<script\b[^>]*\bid="pm4-settings-js"[^>]*>)(.*?)(</script>)', doc, re.S)
    need(m is not None, 'O55 settings: Settings engine script missing')
    js = m.group(2)
    need(js.count(MARKER) == 1 and js.count(BOOT) == 1, 'O55 settings: T50 module marker or boot anchor drift')
    start = js.index(MARKER) + len(MARKER)
    end = js.index(BOOT, start)
    engine = js[:js.index(MARKER)] + js[end:]  # the engine as T50 saw it, without any appended module

    census = validate(merged, engine, t50, need)
    js = js[:start] + module_source() + '\n' + js[end:]

    # The explicit demo fixture supplies the same atomic restore transaction that a connected owner must supply.
    # Keep it inside the existing adapter: no second settings store and no mock production registry.
    reset_anchor = '  function reset(){var k=key();if(k)try{projectStore.removeItem(k);}catch(_e){}}'
    need(js.count(reset_anchor) == 1, 'O55 settings: demo restore adapter anchor drift')
    js = js.replace(reset_anchor, (PKG / 'tools' / 'settings_restore.js').read_text(encoding='utf-8') + '\n' + reset_anchor, 1)
    band_js = lambda value: json.dumps(value, ensure_ascii=False, indent=2)
    js = _band(js, '  const providers = [', '  const freeRoutes = [',
               '  const providers = ' + band_js(data['providers']) + ';\n\n', need, 'providers')
    js = _band(js, '    forges: [', '    repositories: [', '    forges: ' + band_js(data['forges']) + ',\n', need, 'forges')
    js = _band(js, '    events: [', '    sounds: [', '    events: ' + band_js(data['events']) + ',\n', need, 'events')
    js = _band(js, '    sounds: [', '    packs: [', '    sounds: ' + band_js(data['sounds']) + ',\n', need, 'sounds')
    module_at = js.index(MARKER)
    for old, new in data.get('o55EngineRenames', []):
        head = js[:module_at]
        need(head.count(old) == 1, f'O55 settings: engine rename anchor found {head.count(old)} times: {old[:60]!r}')
        js = head.replace(old, new, 1) + js[module_at:]
        module_at = js.index(MARKER)
    doc = doc[:m.start()] + m.group(1) + js + m.group(3) + doc[m.end():]

    need(doc.count(STYLE_OPEN) == 1, 'O55 settings: pm51 style block missing')
    s = doc.index(STYLE_OPEN) + len(STYLE_OPEN)
    e = doc.index('\n</style>', s)
    doc = doc[:s] + css + doc[e:]
    return doc, dict(census, providers=[p['id'] for p in data['providers']], canon_defaults=canon_defaults,
                     canon_rows=canon_rows, pending_rows=pending_rows)
