// FO-159 (Jared, 2026-11-11: "B, use 11 px like Usage"): Settings' 10.5 px small text — choice labels, small
// buttons, segmented options, chips, key caps, row and roster meta, the manager tabs, the inspector's small
// lines — is 11 px, the size Usage's quiet text uses. Those declarations live in
// base/style/pm4-settings-css.css, base/style/pm51-settings-refresh.css, base/script/pm4-settings-js.js,
// src/settings/** and the managers' own <style> blocks; every one now reads 11 px and nothing else about them
// changed.
//
// Three parts, all on the surfaces asked for (normal and T3's sandbox unless --set sandbox= picks one):
//   size  — every control this item resized, on each chapter and each manager tab, in all ten looks, reads 11 px
//          or more. Settings also paints older 9–10.3 px micro-labels the item does not name (the page index's
//          links, the rail's chapter headings and descriptions, key caps, side-card notes and health, table
//          heads, tooltips, form help): they are counted and logged under NOTE, never silently dropped, so the
//          residue is on the record. --set strict=1 asserts them too (the item's own sentence, "no visible
//          Settings text below 11 px", lands there until someone owns that call).
//   cut   — the controls whose text this item grew still hold it: no word or real child box is cut by a box
//          that clips its own overflow (hidden, clip, scroll: its words' and real children's painted boxes
//          against its padding box; only what is not painted and the generated ::before/::after decorations stay out).
//   lines — every element whose computed font size went 10.5 px -> 11 px keeps the line count it drew on main,
//          on every chapter, every workspace tab and every manager tab, in all ten looks and at 740x900,
//          860x900, 1280x500 and 1920x1080 (FO-159 round 2; round 1 changed the size and let Settings' 860 px
//          'Uncaptured state' value gain a second line). The baseline is recorded once from a build of the
//          baseline commit with --set record=<json> (run it per surface; cells merge), and compared with
//          --set lineBaseline=<json>; checks/settings-min-text.lines.json, beside this file, is that recording
//          and is used when no path is given. It holds each 10.5 px element whose fullest line was at least 90%
//          of its box (a shorter line cannot gain one: its own content still fits, so the same breaks stay
//          feasible at 11 px) and it is keyed by tag and words, not by a DOM path, because a tab swap moves
//          paths but not the words a person reads; two elements drawing the same words are compared by the
//          fuller line count on each side. Sections past the second are content-visibility:auto, so the check
//          lays all of them out (a measured line is the same wherever the scroller sits). --set out=<json>
//          keeps the whole comparison: every cell's counters and every element that gained a line.
//          A baseline entry a later, approved item removes on purpose is listed in
//          checks/settings-min-text.retired.json: the state the cell records it in and the row key (`tag|words`)
//          exactly as the baseline stores them, the setting id it belongs to and the reason. The row comparison
//          skips exactly those entries, and a listed entry still drawn in its own state fails, so the excuse is
//          the state's own row and never another 'Basic Dark' button elsewhere (FO-254 retires the 'Manage your
//          themes' row and 'Custom Theme Starting Point's two choice buttons, listed in the App & Input state and
//          in the 740 px 'home' state that measures the whole stage). --set retired=<json>|none names another
//          file or turns the list off; a listed entry no cell exercises is reported.
//          A listed entry is counted as gone only when the cell proves it is in the recorded state: every other
//          row that state recorded is drawn where the cell reads it, the workspace that holds the listed rows is
//          opened again at the end of the cell and read to a stable answer (at least twice, up to four times)
//          with the listed rows still absent and the state's own rows still drawn there, and the page defines no
//          row (`#setting-<id>`) and no control (`[data-setting="<id>"]`) for the entry's setting id. Any of
//          those missing fails the cell — "state not reached", "still drawn on the second pass" or "the setting
//          is still defined" — and is never a pass: the second pass and the id query are what catch a section
//          the first read merely missed (sol-recheck-minpin: committed main reported 3/3 taken off at normal
//          Glass Dark 1920x1080 and sandbox NieR Dark 1920x1080).
//          Round 3 (astra-r92-minpin point 4): a second pass still reported 3/3 taken off on main dd999be14f at
//          sandbox NieR Dark 1920x1080, where both rows are still in the product. The rows live in a section under
//          the App & Input page's More options, which defers its contents twice — the disclosure is closed (a closed
//          <details> draws nothing) and the sections in it arrive as shells, an empty .setting-list the page fills
//          later (FO-196, data-o55-fill="pending"). Read while deferred, every row in the group is absent. So the
//          second pass now materializes the group before it judges: it opens the disclosure that would hold the
//          listed row (by the page's own PM51.placement section, else the page's More options), fills its shells,
//          and proves the group is populated — open and drawn at the cell's size, no shell left in it, and at least
//          one drawn row in it that is not one of the listed ones. Missing that proof fails the cell as "could not
//          read the group", never as retired; the disclosures it opened are closed again afterwards, so later cells
//          measure the page as they found it.
// A control that is built to ellipsize its own text (text-overflow: ellipsis: resource names and meta) is
// exempt from the cut rule and still held to its line count.
//   browser-check run Concepts/pm7-tools/browser-check/checks/settings-min-text.check.mjs --set page=<build>
// --set only=size|cut|lines, --set looks=a,b,c, --set fitLooks=a,b,c, --set widths=740x900,860x900,1280x500,
// --set strict=1, --set list=1 (logs every sub-11 px element and asserts no size),
// --set lineBaseline=<main-lines.json> [--set record=<out.json>] [--set out=<comparison.json>]
// --set retired=<json>|none [--set hideListed=1]
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { LOOKS } from '../browser-check.config.mjs';
import { appInputState } from '../helpers/settings-states.mjs';
import { lookFilter } from '../helpers/look-filter.mjs';

const SIZES = [[740, 900], [860, 900], [1280, 500]];
const FIT_LOOKS = ['basic-dark', 'retro-light', 'nier-dark'];
/* FO-159 round 2's line matrix: every look, and the fourth size the 1920 desktop paints at. */
export const LINE_SIZES = [[740, 900], [860, 900], [1280, 500], [1920, 1080]];
/* PM7KIT-LOOK-KNOB-NAMES: whether the cells this run compares are the whole matrix. The retired-entry judgment leans
   on it (a full matrix must prove every listed entry; a narrowed one only the entries its own cells record), so it is
   decided from the resolved looks and sizes -- never from which knob was typed: a run that names all ten looks and
   takes the default widths is the full matrix however it asked for it. Exported for tools/settings-min-text.selftest.mjs. */
export const fullLineMatrix = (looks, sizes) => LINE_SIZES.every(([w, h]) => sizes.some(([sw, sh]) => sw === w && sh === h)) && LOOKS.every((l) => looks.includes(l));

/* Baseline entries a later, approved item removes on purpose (settings-min-text.retired.json, beside this check):
   each one is a state the baseline records and the row key it stores there, with its setting id and reason. The
   row comparison skips exactly those, and one still drawn in its own state fails. --set retired=<json>|none
   names another file or turns the list off. */
const RETIRED = 'settings-min-text.retired.json';

/* A hook for pinning an individual pre-existing micro-label rule by selector; empty today, because the residue
   is reported as a whole under NOTE rather than excused rule by rule. Matched with Element.matches. */
const LEGACY = [];

/* Every selector whose declared size went 10.5 px -> 11 px in this item: the controls part cut measures. */
const AFFECTED = [
	'#panel-settings .search-result-meta',
	'#panel-settings .workspace-block .manager-page > .embedded-page-actions .btn',
	'#panel-settings .workspace-block .manager-page > .embedded-page-actions .icon-btn',
	'#panel-settings .btn',
	'#panel-settings .btn.small',
	'#panel-settings .badge',
	'#panel-settings .home-panel-meta',
	'#panel-settings .setup-meta',
	'#panel-settings .domain-card-desc',
	'#panel-settings .setting-description',
	'#panel-settings .segmented button',
	'#panel-settings .stepper-value',
	'#panel-settings .chip-select button',
	'#panel-settings .reorder-item',
	'#panel-settings .detail-status',
	'#panel-settings .related-links button',
	'#panel-settings .manager-tab',
	'#panel-settings .resource-row-name',
	'#panel-settings .resource-row-meta',
	'#panel-settings .resource-sub',
	'#panel-settings .stat-label',
	'#panel-settings .stat-note',
	'#panel-settings .route-card-copy span',
	'#panel-settings .sound-copy strong',
	'#panel-settings .sound-copy span',
	'#panel-settings .event-cell',
	'#panel-settings .panel-subtitle',
	'#panel-settings .panel-head-kicker',
	'#panel-settings .info-key',
	'#panel-settings .info-value',
	'#panel-settings .alert-strip',
	'#panel-settings .data-table td',
	'#panel-settings .route-desc',
	'#panel-settings .route-primary-value',
	'#panel-settings .workflow-number',
	'#panel-settings .workflow-title',
	'#panel-settings .filter-chip',
	'#panel-settings .prompt-box',
	'#panel-settings .dialog-sub',
	'#panel-settings .form-label',
	'#panel-settings .check-row',
	'#panel-settings .menu-item',
	'#panel-settings .toast-title',
	'#panel-settings .toast-message',
	'#panel-settings .details-btn',
	'#panel-settings .pm51-kbd',
	'#panel-settings .pm51-tech-inline',
	'#panel-settings .pm51-roster .roster-title',
	'#panel-settings .pm51-roster .resource-row-meta .pm51-status',
	'#panel-settings .pm51-hero-eyebrow',
	'#panel-settings .pm51-hero-facts dt',
	'#panel-settings .pm51-meter-note',
	'#panel-settings .pm51-commands-ph code',
	'#panel-settings .o55-changed',
	'#panel-settings .o55-risk',
	':is(#panel-settings, .o55nc-host) .o55nc-preset small',
	':is(#panel-settings, .o55nc-host) .o55nc-pv-dialog p',
	':is(#panel-settings, .o55nc-host) .o55nc-ghead > span',
	'.o55nc-host .o55nc .btn',
	'html[data-o55-nier] .o55nc-pop-eye',
	'html[data-o55-nier-parts~="headers"] .o55nc-pop-foot .o55nc-pop-done',
	'#panel-settings .o55-roster-group > span',
	'.o55-pick-item .o55-pick-copy small',
	'#panel-settings .o55g-recap-title',
];

/* Every visible word under Settings: its own text nodes (or a field's value/placeholder), the size it is painted
   at, and which element it belongs to. `small` is every word under 11 px that is not a documented legacy
   micro-label; `rescoped` is the part of it that this item resized (a control matching AFFECTED). Self-contained:
   serialized into the page alone. */
const SCAN = ([legacy, affected]) => {
	const roots = ['#pm-settings-root', '#pm-settings-portals', '#panel-settings']
		.flatMap((sel) => [...document.querySelectorAll(sel)]);
	const seen = new Set();
	const vis = (el) => {
		// a display:none ancestor has no client rects either, so the rect test already covers it
		if (!el.getClientRects().length) return false;
		if (el.closest('[inert], [aria-hidden="true"]')) return false;
		return getComputedStyle(el).visibility !== 'hidden';
	};
	const desc = (el) => {
		const cls = typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 3).join('.') : '';
		const text = (el.matches('input, textarea, select') ? `${el.value || ''} ${el.getAttribute('placeholder') || ''}` : el.textContent).replace(/\s+/g, ' ').trim().slice(0, 40);
		return `${el.tagName.toLowerCase()}${cls} "${text}"`;
	};
	const match = (el, sels) => sels.some((sel) => { try { return el.matches(sel); } catch (e) { return false; } });
	const out = { small: [], legacy: [], rescoped: [], seen: 0 };
	for (const root of roots) {
		for (const el of root.querySelectorAll('*')) {
			if (seen.has(el) || el.closest('[inert], [aria-hidden="true"]')) continue;
			seen.add(el);
			const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
			const field = el.matches('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]), textarea, select');
			if (!own && !field) continue;
			if (!vis(el)) continue;
			const fs = parseFloat(getComputedStyle(el).fontSize);
			out.seen++;
			if (fs >= 11) continue;
			const row = `${desc(el)} ${fs}px`;
			if (match(el, legacy)) out.legacy.push(row);
			else {
				out.small.push(row);
				if (match(el, affected)) out.rescoped.push(row);
			}
		}
	}
	return out;
};

export const CUT = ([affected]) => {
	const painted = (el) => el.getClientRects().length > 0 && el.checkVisibility({ opacityProperty: true });
	const inked = (el) => painted(el) && getComputedStyle(el).visibility !== 'hidden';
	/* The painted rects of the element's own words, never its icons: a glyph beside a label is a different box on the
	   same line, and counting it as a line made every icon button read as two. */
	const textRects = (el) => {
		const out = [];
		const walk = (n) => {
			if (n.nodeType === 3) {
				if (!n.textContent.trim() || getComputedStyle(n.parentElement).visibility === 'hidden') return;
				const r = document.createRange();
				r.selectNodeContents(n);
				out.push(...r.getClientRects());
			} else if (n.nodeType === 1 && getComputedStyle(n).opacity !== '0') for (const c of n.childNodes) walk(c);
		};
		walk(el);
		return out.filter((b) => b.width > 0.5 && b.height > 0.5);
	};
	const childRects = (el) => {
		const out = [];
		const walk = (parent) => {
			for (const n of parent.children) {
				const cs = getComputedStyle(n);
				if (cs.display !== 'contents' && !painted(n)) continue;
				if (cs.visibility !== 'hidden') for (const b of n.getClientRects()) if (b.width > 0.5 && b.height > 0.5) out.push(b);
				if (cs.overflowX === 'visible' && cs.overflowY === 'visible') walk(n);
			}
		};
		walk(el);
		return out;
	};
	const drawnByRule = (el, pseudo) => { const c = getComputedStyle(el, pseudo); return c.content !== 'none' && c.content !== 'normal' && c.display !== 'none'; };
	const outOfFlow = (el, pseudo) => ['absolute', 'fixed'].includes(getComputedStyle(el, pseudo).position);
	const asideStyle = document.createElement('style');
	asideStyle.textContent = '[data-pm-cut-aside~="before"]::before, [data-pm-cut-aside~="after"]::after { display: none !important; }';
	const paintsWithoutBoxes = (el) => ['before', 'after'].some((p) => drawnByRule(el, `::${p}`) && !outOfFlow(el, `::${p}`)) || (el.matches('input[type="button"], input[type="submit"], input[type="reset"]') && !!el.value);
	const scrolls = (el, clipsX, clipsY) => {
		const aside = ['before', 'after'].filter((p) => drawnByRule(el, `::${p}`) && outOfFlow(el, `::${p}`));
		if (aside.length) { document.head.appendChild(asideStyle); el.setAttribute('data-pm-cut-aside', aside.join(' ')); }
		const past = (clipsX && el.scrollWidth > el.clientWidth + 1) || (clipsY && el.scrollHeight > el.clientHeight + 1);
		if (aside.length) { el.removeAttribute('data-pm-cut-aside'); asideStyle.remove(); }
		return past;
	};
	const out = { cut: [], sampled: 0, ellipsis: 0 };
	const seen = new Set();
	for (const sel of affected) {
		for (const el of document.querySelectorAll(sel)) {
			if (seen.has(el) || !el.getClientRects().length) continue;
			seen.add(el);
			if (!inked(el)) continue;
			const text = (el.textContent || el.value || el.getAttribute('aria-label') || el.getAttribute('title') || '').replace(/\s+/g, ' ').trim();
			out.sampled++;
			const cs = getComputedStyle(el);
			const b = el.getBoundingClientRect();
			const padL = b.left + (parseFloat(cs.borderLeftWidth) || 0), padR = b.right - (parseFloat(cs.borderRightWidth) || 0);
			const padB = b.bottom - (parseFloat(cs.borderBottomWidth) || 0);
			const label = `${el.tagName.toLowerCase()}${typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : ''} "${text.slice(0, 32)}"`;
			const rects = textRects(el).concat(childRects(el));
			const left = Math.min(...rects.map((r) => r.left)), right = Math.max(...rects.map((r) => r.right));
			const bottom = Math.max(...rects.map((r) => r.bottom));
			const ellipsis = cs.textOverflow === 'ellipsis';
			if (ellipsis) out.ellipsis++;
			const clipsX = cs.overflowX !== 'visible', clipsY = cs.overflowY !== 'visible';
			const pastLeft = clipsX && left + Math.max(0, el.scrollLeft) < padL - 1;
			const pastX = clipsX && right > padR + 1, pastY = clipsY && bottom > padB + 1;
			const past = pastLeft || pastX || pastY;
			const spilled = !ellipsis && !past && (clipsX || clipsY) && paintsWithoutBoxes(el) && scrolls(el, clipsX, clipsY);
			if (!ellipsis && past) out.cut.push(`${label} content ${Math.round(left)}..${Math.round(right)} in ${Math.round(padL)}..${Math.round(padR)}${pastLeft ? ' past left' : ''}${pastX ? ' past right' : ''}${pastY ? ' past bottom' : ''}`);
			if (spilled) out.cut.push(`${label} scrolls ${el.scrollWidth}x${el.scrollHeight} in ${el.clientWidth}x${el.clientHeight}`);
		}
	}
	return out;
};

/* Lay out every Settings section: the level below the second is content-visibility:auto (29-navigation-motion),
   so an unscrolled page reports no boxes for it and a pass over the document would measure only its first two
   sections. Layout, not paint, is what a line count is read from. Self-contained: serialized into the page alone. */
const LAYOUT_ALL = () => {
	const id = 'pm-line-probe-layout';
	if (document.getElementById(id)) return;
	const s = document.createElement('style');
	s.id = id;
	s.textContent = '#panel-settings .workspace-block-body > .settings-section { content-visibility: visible !important; contain-intrinsic-size: auto !important; }';
	document.head.appendChild(s);
};

/* The page's own mark for a setting: its row carries `#setting-<id>` and its controls carry
   `data-setting="<id>"`. A page that still defines the setting has them even where no line was laid out, which is
   what makes this a proof that the setting is gone rather than another sample that may have missed it.
   Self-contained: serialized into the page alone. */
const SETTING_ROWS = ([ids]) => ids.map((id) => ({
	id,
	row: !!document.getElementById(`setting-${id}`),
	controls: document.querySelectorAll(`[data-setting="${id}"]`).length,
}));

const PAGE_RETIRED_IDS = () => PM51.placement.audit().retiredIds;

const MENU_OPENERS = [
	'[aria-haspopup="menu"]', '[data-action$="-menu"]', 'button[aria-label^="More"]',
	'[data-action="pm51-source-add-repo"]', '[data-action="pm51-personas-add"]',
	'[data-action="pm51-notifications-add-sound"]', '[data-action="pm51-providers-add-account"]',
].map((sel) => `#panel-settings ${sel}`).join(', ');

export const VALUE_SHAPES = () => {
	const kit = window.PM51;
	const label = 'Marker name';
	const builders = {
		rows: value => kit.rows([{ label, value }]),
		stats: value => kit.stats([{ label, value }]),
		kv: value => kit.kv([[label, value]]),
		meter: value => kit.meter({ label, pct: 5, value }),
		facts: value => kit.facts([{ label, value }]),
		field: value => kit.field(label, `<span>${value}</span>`),
		valueWith: value => kit.rows([{ label, control: kit.valueWith(value) }]),
		pill: value => kit.rows([{ label, pill: kit.pill(value) }]),
		list: value => kit.list([{ title: label, meta: value }]),
		steps: value => kit.steps([{ title: label, status: value }]),
		tag: value => kit.list([{ title: label, end: kit.tag(value) }]),
	};
	for (const [builder, build] of Object.entries(builders)) {
		if (typeof kit?.[builder] !== 'function') throw new Error(`the page has no PM51.${builder} row builder`);
		for (const value of ['Marker value', 'Markervalue']) {
			const host = document.createElement('template');
			host.innerHTML = build(value);
			const pair = host.content.querySelector('[data-pm-pair]');
			if (pair?.querySelector('[data-pm-name]')?.textContent.trim() !== label ||
				pair.querySelector('[data-pm-value]')?.textContent.trim() !== value) throw new Error(`PM51.${builder} did not mark its name and value`);
		}
	}
};

export const DRAWN_WORDS = async ([words, openers]) => {
	const norm = (s) => (s || '').replace(/\u00ad/g, '').replace(/\s+/g, ' ').trim().slice(0, 90).toLowerCase();
	const want = new Map();
	for (const word of words) want.set(norm(word), [...want.get(norm(word)) || [], word]);
	const CONTROL = 'button, a, input, select, textarea, label[for], summary, [role="button"], [role="menuitem"], [role="option"], [role="radio"], [role="switch"], [role="tab"], [role="combobox"], [role="checkbox"], [data-action], [data-callback]';
	const settingOf = el => el.getAttribute('data-setting') || el.getAttribute('data-setting-id') || (el.id.startsWith('setting-') ? el.id.slice('setting-'.length) : '');
	const settingsOf = (el, control) => {
		const ids = [];
		for (let at = el; at; at = at === control ? null : at.parentElement) {
			const id = settingOf(at);
			if (id) ids.push(id);
		}
		return ids;
	};
	const pairName = el => {
		const term = el.closest('dd');
		if (term) {
			let name = term.previousElementSibling;
			while (name && !name.matches('dt')) name = name.previousElementSibling;
			return name ? norm(name.textContent) : '';
		}
		const value = el.closest('[data-pm-value]');
		const pair = value?.closest('[data-pm-pair]');
		const name = pair && [...pair.querySelectorAll('[data-pm-name]')].find(n => n.closest('[data-pm-pair]') === pair);
		return name ? norm(name.textContent) : '';
	};
	const namesOf = (el) => [
		norm([...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ')),
		norm(el.textContent),
		norm(el.getAttribute('aria-label')),
		norm(el.getAttribute('title')),
		el.matches('input[type="button"], input[type="submit"], input[type="reset"]') ? norm(el.value) : '',
	];
	const hits = [];
	const seen = new Set();
	const scan = (root, trigger) => {
		const found = [];
		for (const el of [root, ...root.querySelectorAll('*')]) {
			if (seen.has(el) || el.matches('script, style, template')) continue;
			seen.add(el);
			const names = el.textContent.length > 600 ? [] : [...new Set(namesOf(el))].filter((n) => want.has(n));
			for (const word of names.flatMap((n) => want.get(n))) found.push({ el, word });
		}
		for (const { el, word } of found) {
			if (found.some((x) => x.word === word && x.el !== el && el.contains(x.el))) continue;
			const control = el.closest(CONTROL);
			const settings = settingsOf(el, control);
			const action = control?.getAttribute('data-action');
			const name = control ? '' : pairName(el) || settings.find(id => window.PM51?.setting?.(id)) || '';
			const origin = trigger ? settingsOf(trigger, trigger) : [];
			hits.push({ word, settings: [...settings, ...origin], actions: action ? [action] : [], control: !!control, name, tag: el.tagName.toLowerCase() });
		}
	};
	for (const root of document.querySelectorAll('#panel-settings, #pm-settings-portals, .pm51-popout, .drawer-wrap, .overlay')) scan(root, null);
	for (const trigger of openers ? document.querySelectorAll(openers) : []) {
		if (trigger.matches('[disabled], [aria-disabled="true"]')) continue;
		const before = new Set(document.querySelectorAll('.pm51-popout, .drawer-wrap, .overlay'));
		trigger.click();
		await new Promise((painted) => requestAnimationFrame(painted));
		const opened = [...document.querySelectorAll('.pm51-popout, .drawer-wrap, .overlay')].filter((m) => !before.has(m));
		for (const root of opened) scan(root, trigger);
		if (opened.some((m) => m.matches('.pm51-menu'))) trigger.click();
		else if (opened.length) document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
	}
	return hits;
};

/* Every element that draws its own words, the lines it draws them on, the size they are painted at, and (for the
   baseline) how full its fullest line was against the box's content width. Self-contained: serialized into the
   page alone. `minRatio` keeps a line that could gain a line when its glyphs grow 4.8% (10.5 -> 11 px): a line
   shorter than that cannot, because the same breaks stay feasible. */
const LINES = ([minRatio, only, ws]) => {
	const want = only && only.length ? new Set(only) : null;
	/* The domain page keeps every workspace as a block; only the open one is mounted. Measuring the whole panel
	   would mix the others' headers (and any block a previous state left mounted) into this state's rows. */
	const stage = document.getElementById('workspace-stage');
	const root = (ws && stage && stage.querySelector(`[data-continuous-workspace-body="${ws}"]`)) || stage || document.getElementById('panel-settings');
	if (!root) return { rows: [] };
	const ownText = (el) => [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ').replace(/\s+/g, ' ').trim();
	const rectsOf = (el) => {
		const out = [];
		for (const n of el.childNodes) {
			if (n.nodeType !== 3 || !n.textContent.trim()) continue;
			const r = document.createRange();
			r.selectNodeContents(n);
			for (const b of r.getClientRects()) if (b.width > 0.5 && b.height > 0.5) out.push(b);
		}
		return out;
	};
	const linesOf = (rects) => {
		const tops = rects.map((r) => r.top).sort((a, b) => a - b);
		let n = 0, last = -1e9;
		for (const y of tops) if (y - last > 1.5) { n++; last = y; }
		return n;
	};
	const rows = [];
	for (const el of root.querySelectorAll('*')) {
		if (el.closest('[inert], [aria-hidden="true"]')) continue;
		const text = ownText(el);
		if (!text) continue;
		/* The key is the element's own tag and words, never a DOM path: one wrapper more or less in a state moved
		   every path in round 1's walk, and the words a person reads are what this check is about. */
		const p = `${el.tagName.toLowerCase()}|${text.slice(0, 90)}`;
		if (want && !want.has(p)) continue;
		if (!el.getClientRects().length || getComputedStyle(el).visibility === 'hidden') continue;
		const rects = rectsOf(el);
		if (!rects.length) continue;
		const cs = getComputedStyle(el);
		const width = el.clientWidth - (parseFloat(cs.paddingLeft) || 0) - (parseFloat(cs.paddingRight) || 0);
		const fullest = Math.max(...rects.map((r) => r.width));
		const lines = linesOf(rects);
		rows.push({ p, t: text.slice(0, 90), f: +parseFloat(cs.fontSize).toFixed(2), n: lines, w: +width.toFixed(1), r: width > 0 ? +(fullest / width).toFixed(3) : 0 });
	}
	return { rows };
};

/* A hook for showing the retirement proof's bite: --set hideListed=1 hides the listed rows and their controls in
   the page without retiring the setting, so the state is still reached, the rows are unsampled, and the page still
   defines them. The check must fail the cell ("the setting is still defined"), never count them as gone — the
   same channel a late or unlaid-out section leaves open. Self-contained: serialized into the page alone. */
const HIDE_LISTED = ([ids]) => {
	const prior = document.getElementById('pm-listed-hidden');
	if (prior) prior.remove();
	if (!ids.length) return;
	const s = document.createElement('style');
	s.id = 'pm-listed-hidden';
	s.textContent = ids.map((id) => `#setting-${id}, [data-setting="${id}"] { display: none !important; }`).join('\n');
	document.head.appendChild(s);
};

const settle = (t, ms = 350) => t.page.waitForTimeout(ms);

/* The group a listed row would be drawn in, and whether it is really on screen. A page's rows are drawn once their
   place is filled: a section under the More options arrives as a shell (an empty .setting-list with
   data-o55-fill="pending", FO-196) until something opens or fills the disclosure that holds it, and a closed
   <details> draws nothing at all. Either way a row still in the product reads as absent — the false pass of round 2,
   where committed main reported 3/3 taken off at sandbox NieR Dark 1920x1080 while both rows were still drawn in a
   real More options opening. `act` opens every More options of the workspace and fills its sections, marking the
   disclosures it opened; the read that follows says whether the group is populated. The group is named the way the
   page names it — the section PM51.placement gives the setting, else the row's own section, else the page's More
   options — so it is still found on a page where the row is gone. Self-contained: serialized into the page alone. */
const RETIRE_GROUPS = ([ids, act]) => {
	const body = document.querySelector('[data-continuous-workspace-body="app-input"]') || document.getElementById('workspace-stage');
	const place = (window.PM51 && PM51.placement && PM51.placement.byId) || null;
	const drawn = (el) => !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
	if (act && body) {
		for (const d of body.querySelectorAll('details.pm51-advanced')) {
			if (!d.open) { d.open = true; d.setAttribute('data-pm-retire-open', ''); }
		}
		if (window.PM51 && PM51.fillDisclosure) for (const d of body.querySelectorAll('details.pm51-advanced')) PM51.fillDisclosure(d);
	}
	const pageMore = () => body && (body.querySelector('.o55-page-more > details.pm51-advanced') || body.querySelector('details.pm51-advanced'));
	return ids.map((id) => {
		const e = place && place[id];
		let sec = e && e.section ? document.getElementById(`section-${e.section}`) : null;
		if (!sec) { const row = document.getElementById(`setting-${id}`); sec = row ? row.closest('.settings-section') : null; }
		const container = sec ? (sec.closest('details.pm51-advanced') || sec) : pageMore();
		const rows = container ? [...container.querySelectorAll('[id^="setting-"]')] : [];
		return {
			id,
			section: sec ? (sec.id || '').replace(/^section-/, '') : '',
			disclosure: container ? (container.tagName === 'DETAILS' ? (container.open ? 'open' : 'closed') : 'none') : '',
			drawn: drawn(container) && (!sec || drawn(sec)),
			shells: container ? container.querySelectorAll('[data-o55-fill="pending"]').length : -1,
			rows: rows.length,
			others: rows.filter((r) => drawn(r) && !ids.includes(r.id.replace(/^setting-/, ''))).length,
			own: !!document.getElementById(`setting-${id}`),
			controls: document.querySelectorAll(`[data-setting="${id}"]`).length,
		};
	});
};
/* The disclosures this cell opened, closed again: later cells of the run measure the page as they found it. */
const CLOSE_RETIRE_GROUPS = () => {
	const opened = [...document.querySelectorAll('[data-pm-retire-open]')];
	for (const d of opened) { d.removeAttribute('data-pm-retire-open'); d.open = false; }
	return opened.length;
};
/* Why a group could not be read, or '' when it was: the shape an absence needs before it counts for anything. */
function groupUnread(g) {
	if (!g || (!g.disclosure && !g.section)) return 'no group in the page would hold it';
	if (g.disclosure === 'closed') return 'the More options that would hold it is closed';
	if (g.shells > 0) return `its group still draws ${g.shells} unfilled shell${g.shells === 1 ? '' : 's'}`;
	if (!g.drawn) return 'its group is not drawn at this size';
	if (g.others < 1) return 'its group drew none of its other rows';
	return '';
}

/* The look is set the way a person sets it — the Theme and Light or dark rows' own dropdowns — because the
   Settings engine re-applies the saved pair on every render, so a look painted without saving is reset. The rows
   live on General, and the walk above ends on whichever chapter it visited last. */
async function setLookBySetting(t, f, look) {
	const [family, mode] = look.split('-');
	/* General holds the Theme and Light or dark rows. It is opened by its own id: below a 720 px host the rail is an
	   off-canvas drawer, so a press on its chapter link is swallowed and the look never changed (the 740 px cells
	   painted basic-dark under every name). */
	await f.evaluate(() => window.PM51.go('general', 'app-input'));
	await f.waitForFunction(() => !!document.querySelector('select[data-setting="general.visual.theme"]'), null, { timeout: 15000 }).catch(() => {});
	await t.page.waitForTimeout(600);
	for (const [setting, value] of [
		['general.visual.theme', family === 'nier' ? 'NieR' : family[0].toUpperCase() + family.slice(1)],
		['general.visual.theme-mode', mode === 'light' ? 'Light' : 'Dark'],
	]) {
		const trigger = f.locator(`select[data-setting="${setting}"]`).locator('..').locator('.pm51-dd-trigger');
		if (!(await trigger.count())) return false;
		const labels = await f.locator(`select[data-setting="${setting}"] option`).allTextContents();
		const name = labels.includes(value) ? value : `${value} ${mode === 'light' ? 'Light' : 'Dark'}`;
		await trigger.first().scrollIntoViewIfNeeded();
		await trigger.first().click();
		await f.getByRole('option', { name, exact: true }).click({ timeout: 8000 });
		await f.locator('.pm51-dd-list').waitFor({ state: 'hidden', timeout: 8000 }).catch(() => {});
		await f.waitForFunction(() => !(window.PM_LOOK_COVERED && PM_LOOK_COVERED()) && !(window.PM_THEME_TRANSITION && PM_THEME_TRANSITION.busy && PM_THEME_TRANSITION.busy()), null, { timeout: 15000 }).catch(() => {});
		await t.page.waitForTimeout(400);
	}
	await f.waitForFunction(([fam, m]) => {
		const theme = document.documentElement.getAttribute('data-theme') || '';
		const nier = !!(window.PM_NIER && PM_NIER.on()) || theme.startsWith('nier');
		return fam === 'nier' ? nier && theme.endsWith('-' + m) : !nier && theme === fam + '-' + m;
	}, [family, mode], { timeout: 20000 }).catch(() => {});
	await t.page.waitForTimeout(500);
}
async function guardLook(t, f, look, where) {
	const [family, mode] = look.split('-');
	const got = await f.evaluate(() => ({ theme: document.documentElement.getAttribute('data-theme') || '', nier: !!(window.PM_NIER && PM_NIER.on()) || (document.documentElement.getAttribute('data-theme') || '').startsWith('nier') }));
	const ok = family === 'nier' ? got.nier && got.theme.endsWith('-' + mode) : !got.nier && got.theme === look;
	await t.check(`${where}: measured under ${look} (painted ${got.theme}${got.nier ? ', NieR on' : ''})`, ok, 'Settings rendered a different look than the cell names');
	return ok;
}

/* Every chapter on the rail, every workspace on it and every manager tab inside one: Settings mounts a chapter's
   page lazily, so the text only exists once it is opened. A workspace is reached by its own tab (FO-159 round 2:
   round 1's walk visited only the chapter's default workspace, so most manager tabs were never measured). Returns
   the states visited and measures each after visit(). */
/* A tab press morphs the old body into the new one (o55Morph): until it lands the page holds two `.manager-body`
   trees, so a DOM path read now names a clone and a line count belongs to neither state. Wait for the morph to
   leave one body and the pressed tab to be the active one before anything is measured. */
async function settled(f, ws, tabId) {
	await f.waitForFunction(([w, id]) => {
		if (document.querySelector('.tab-swap-a, .tab-swap-b')) return false;
		const body = document.querySelector(`[data-continuous-workspace-body="${w}"]`);
		const page = body && body.querySelector('.pm51-mgr');
		if (!page) return false;
		const bodies = page.querySelectorAll(':scope > .manager-body');
		if (bodies.length !== 1) return false;
		if (!id) return true;
		const active = page.querySelector(':scope > .pm51-tabs .manager-tab.active');
		return !!active && active.getAttribute('data-tab') === id;
	}, [ws, tabId || ''], { timeout: 4000 }).catch(() => {});
	// the morphed body's own layout, then two equal reads: a page that re-renders a strip after its first paint
	// (the sound-style segmented control does) would otherwise be measured in the narrower first state
	await f.waitForFunction((w) => {
		const b = (w && document.querySelector(`[data-continuous-workspace-body="${w}"]`)) || document.getElementById('workspace-stage');
		if (!b) return false;
		const sig = `${b.textContent.length}:${b.getBoundingClientRect().height.toFixed(1)}:${b.querySelectorAll('*').length}`;
		const prev = window.__pmLineSig;
		window.__pmLineSig = sig;
		return prev === sig;
	}, ws, { polling: 'raf', timeout: 4000 }).catch(() => {});
}

/* The second pass a retirement needs: reopen the workspace that holds the listed rows — long after the look was
   set and after every other state of the cell was walked — read it as it was found, then materialize the group that
   would hold them and read it again. Each read is a stable answer (at least two, up to four), so a render still
   settling is never read as an absence, and a row either read drew counts for the cell: opening the group can only
   add rows to the page, and a re-render it triggers must not un-read the state's own rows. Returns the rows the last
   read saw, every row key any read saw, how many reads it took before and after, and the group proof per listed id. */
async function confirmListed(t, f, ratio, keys, anchors, ids) {
	const out = { rows: [], reads: 0, readsBefore: 0, groups: [], seen: [] };
	if (!keys.length) return out;
	await f.evaluate(() => window.PM51.go('general', 'app-input'));
	await f.waitForFunction(() => {
		const b = document.querySelector('[data-continuous-workspace-body="app-input"]');
		return !!b && b.getAttribute('data-workspace-mounted') === 'true';
	}, null, { timeout: 15000 }).catch(() => {});
	await settled(f, 'app-input');
	await settle(t, 500);
	await fillSections(f, 'app-input');
	const seen = new Set();
	const stable = async (most) => {
		let prev = '', rows = [];
		for (let i = 0; i < most; i++) {
			const r = await f.evaluate(LINES, [ratio, [...keys, ...anchors], 'app-input']);
			rows = r.rows;
			out.reads++;
			for (const x of rows) seen.add(x.p);
			const sig = rows.map((x) => x.p).sort().join(' | ');
			if (i > 0 && sig === prev) break;
			prev = sig;
			await settle(t, 400);
		}
		return rows;
	};
	/* As found: the state's own rows, read before anything is opened. */
	out.rows = await stable(2);
	out.readsBefore = out.reads;
	/* Nothing is judged absent until the group that would hold it is populated: open the disclosure, fill its
	   shells, and read again until the group proof holds (a fill that lands late is not read as a retirement). */
	for (let i = 0; i < 8; i++) {
		out.groups = await f.evaluate(RETIRE_GROUPS, [ids, true]);
		if (!out.groups.some((g) => groupUnread(g))) break;
		await settle(t, 250);
	}
	out.rows = await stable(4);
	out.seen = [...seen];
	out.groups = await f.evaluate(RETIRE_GROUPS, [ids, false]);
	await f.evaluate(CLOSE_RETIRE_GROUPS);
	return out;
}

async function fillSections(f, ws) {
	if (!ws) return;
	await f.evaluate((w) => {
		const body = document.querySelector(`[data-continuous-workspace-body="${w}"]`);
		if (body && window.PM51 && PM51.fillDisclosure) PM51.fillDisclosure(body);
	}, ws);
}

async function walkSettings(t, f, visit) {
	const states = [];
	const once = async (name, ws) => { await fillSections(f, ws); states.push(await visit(name, ws)); };
	const home = f.locator('#pm-settings-root [data-action="home"]').first();
	if (await home.count()) { await home.click().catch(() => {}); await settle(t, 220); await once('home', ''); }
	const domains = await f.evaluate(() => [...document.querySelectorAll('#pm-settings-root .domain-link[data-domain]')].map((el) => el.getAttribute('data-domain')));
	for (const domain of [...new Set(domains)]) {
		const link = f.locator(`#pm-settings-root .domain-link[data-domain="${domain}"]`).first();
		if (!(await link.count())) continue;
		/* The chapter is opened by its own id, not by a press: below a 720 px host the rail is an off-canvas drawer
		   and the press is swallowed, which left the 740 px cells measuring one chapter's workspaces under the
		   next chapter's name. */
		await f.evaluate((d) => window.PM51.go(d, '__domain__'), domain);
		await settle(t, 300);
		const workspaces = await f.evaluate(() => [...document.querySelectorAll('#pm-settings-root .workspace-tab[data-workspace]')].map((el) => el.getAttribute('data-workspace')));
		for (const ws of workspaces) {
			await f.evaluate(([d, w]) => window.PM51.go(d, w), [domain, ws]);
			await f.waitForFunction((w) => { const b = document.querySelector(`[data-continuous-workspace-body="${w}"]`); return !!b && b.getAttribute('data-workspace-mounted') === 'true'; }, ws, { timeout: 15000 }).catch(() => {});
			await settled(f, ws);
			await settle(t, 120);
			const where = `${domain} › ${ws}`;
			await once(where, ws);
			const tabs = await f.evaluate((w) => [...document.querySelectorAll(`[data-continuous-workspace-body="${w}"] .manager-tab[data-tab]`)].filter((b) => b.getClientRects().length).map((b) => b.getAttribute('data-tab')), ws);
			for (const tab of tabs) {
				const btn = f.locator(`[data-continuous-workspace-body="${ws}"] .manager-tab[data-tab="${tab}"]`).first();
				if (!(await btn.count()) || !(await btn.isVisible().catch(() => false))) continue;
				await btn.click().catch(() => {});
				await settled(f, ws, tab);
				await settle(t, 120);
				await once(`${where} › ${tab}`, ws);
			}
		}
	}
	return states;
}

async function openSettings(t, surface, [w, h] = [1920, 1080]) {
	await t.viewport(w, h);
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout();
	await f.locator('#tab-settings').click();
	await t.settle();
	return f;
}

const key = (surface, look, [w, h]) => `${surface}|${look}|${w}x${h}`;

/* The line baseline: for every state, the rows whose fullest line was at least `ratio` of its box (a shorter line
   cannot gain a line when the glyphs grow 4.8%) or that already drew more than one line. */
function writeBaseline(path, cells, meta) {
	fs.writeFileSync(path, JSON.stringify({ v: 1, ...meta, cells }));
}

/* A fixture's unsuffixed workspace visit measured the tab last selected in that workspace. If its
   complete recording matches exactly one named tab, compare it to that tab on the head. A cold,
   single-cell probe otherwise sees the default tab where a full sweep saw the previous cell's tab. */
function recordedTabs(states) {
	const tabs = new Map();
	for (const [where, rows] of Object.entries(states)) {
		const split = where.lastIndexOf(' › ');
		if (split < 0 || !rows.length) continue;
		const parent = where.slice(0, split);
		if (!states[parent]?.length || JSON.stringify(states[parent]) !== JSON.stringify(rows)) continue;
		const matches = tabs.get(parent) || [];
		matches.push(where);
		tabs.set(parent, matches);
	}
	return new Map([...tabs].filter(([, matches]) => matches.length === 1)
		.map(([where, [tab]]) => [where, tab]));
}

const rowRuleKey = (where, row) => JSON.stringify([where, row]);

const wordsOf = (row) => row.slice(row.indexOf('|') + 1);

const actionControl = (action) => `action:${action}`;
export const retiredControlsOf = ({ controls = {}, actions = {} }) => ({
	...Object.fromEntries(Object.entries(actions).map(([row, action]) => [row, actionControl(action)])),
	...controls,
});
export const unnamedRetiredRows = (rows, controls) => rows.map(([row]) => row).filter((row) => !controls[row]);
const ACTIONS_DRAWN = ([actions]) => actions.filter((action) => document.querySelector(`[data-action="${CSS.escape(action)}"]`));

export function retiredRecording(cells, retiredStates, listedRetired, controlsByState) {
	const words = new Map();
	for (const states of Object.values(cells)) {
		for (const [state, rows] of Object.entries(states)) {
			for (const [row] of rows) {
				const listed = listedRetired.get(rowRuleKey(state, row));
				if (!listed && !retiredStates.has(state)) continue;
				const retired = words.get(wordsOf(row)) || new Set();
				retired.add(listed ? listed.id : controlsByState.get(state)[row]);
				words.set(wordsOf(row), retired);
			}
		}
	}
	return words;
}

export function retiredWordsDrawn(words, hits, entered = new Set()) {
	const some = (places) => `${places.slice(0, 3).join(', ')}${places.length > 3 ? ` and ${places.length - 3} more` : ''}`;
	return [...words].flatMap(([word, retired]) => {
		const own = [];
		const nameless = [];
		const unentered = [];
		for (const hit of hits.filter((h) => h.word === word)) {
			const actions = hit.actions || [];
			const control = [...hit.settings, ...actions.map(actionControl)].find((id) => retired.has(id));
			if (control) own.push(`${hit.where} [${hit.tag} ${control}]`);
			else if (hit.control ? actions.length && entered.has(actions[0]) : hit.name) continue;
			else if (actions.length) unentered.push(`${hit.where} [${hit.tag}] action not entered: ${actions[0]}`);
			else nameless.push(`${hit.where} [${hit.tag}]`);
		}
		const faults = [own.length && `drawn by the retired control: ${some(own)}`, unentered.length && `drawn by an unknown control: ${some(unentered)}`, nameless.length && `drawn by an element that does not say what it is: ${some(nameless)}`].filter(Boolean);
		return faults.length ? [`"${word}" ${faults.join('; ')}`] : [];
	});
}

const countCell = (entry, state, look, size) => JSON.stringify([entry.row, entry.lines, state, look, size]);

export function enteredCounts(entries, reached, looks, sizes) {
	const run = new Set(sizes.map(([w, h]) => `${w}x${h}`));
	const whole = fullLineMatrix(looks, sizes);
	const unreached = [];
	let named = 0;
	for (const entry of entries) {
		for (const look of entry.looks) {
			for (const size of entry.sizes) {
				if (!whole && !(looks.includes(look) && run.has(size))) continue;
				named++;
				if (!entry.states.some((state) => reached.has(countCell(entry, state, look, size)))) unreached.push(`${look} ${size}: "${entry.row.slice(0, 60)}" never draws ${entry.lines} lines`);
			}
		}
	}
	return { named, unreached };
}

export const tests = {};
tests['Retired words need an action on a control and a name on a value'] = async t => {
	for (const surface of t.app.surfaces()) {
		const f = await openSettings(t, surface);
		await f.evaluate(VALUE_SHAPES);
		const words = await f.evaluate(() => {
			const kit = window.PM51;
			const host = document.createElement('div');
			const named = ['Fact value', 'Field value', 'Pill value', 'Row value', 'Stat value', 'Linked value'];
			host.innerHTML = kit.facts([{ label: 'Look', value: named[0] }])
				+ kit.field('Look', '<span class="pm51-row-value">' + named[1] + '</span>')
				+ kit.rows([{ label: 'Look', control: kit.pill(named[2]) }, { label: 'Look', value: named[3] }, { label: 'Look', control: kit.valueWith(named[5]) }])
				+ kit.stats([{ label: 'Look', value: named[4] }])
				+ kit.field('Look', kit.btn({ label: 'Unentered button', action: 'unentered' }))
				+ '<div data-setting-id="ai.accounts.provider-connections"><button data-action="pm51-manage-themes">Retired roster button</button>'
				+ '<button data-action="pick">Entered button</button><span>Passive description</span></div>'
				+ '<div class="o55-home" data-setting-id="ai.accounts.provider-connections"><button data-action="pm51-manage-themes">Retired home button</button></div>'
				+ '<span>Value without a name</span>';
			document.getElementById('pm-settings-root').append(host);
			return { named, valid: ['Entered button', 'Passive description'], invalid: ['Unentered button', 'Retired roster button', 'Retired home button', 'Value without a name'] };
		});
		const expected = [...words.named, ...words.valid, ...words.invalid];
		const hits = await f.evaluate(DRAWN_WORDS, [expected, '']);
		for (const word of expected) {
			const found = hits.filter(hit => hit.word === word);
			const faults = retiredWordsDrawn(new Map([[word, new Set(['retired'])]]), found, new Set(['pick']));
			const rejected = words.invalid.includes(word);
			const named = !words.named.includes(word) || found.every(hit => hit.name === 'look');
			await t.check(surface + ' ' + word, found.length === 1 && named && !!faults.length === rejected, JSON.stringify({ found, faults }));
		}
	}
};

for (const surface of ['normal', 'sandbox']) {
	tests[`FO-159 Settings text is 11 px or more (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		const looks = lookFilter(t.args, { fallback: LOOKS, legacy: ['fitLooks'] });
		const want = (part) => !t.args.only || String(t.args.only).split(',').map((s) => s.trim()).includes(part);
		const list = !!t.args.list;
		const f = await openSettings(t, surface);
		await f.locator('#pm-settings-root [data-action="navigate-domain"][data-domain="general"]').first().click();
		await t.settle();
		const residue = new Map();
		const scan = async (where) => {
			const r = await f.evaluate(SCAN, [LEGACY, AFFECTED]);
			if (r.seen === 0) return { where, seen: 0 };
			for (const x of r.small) {
				const k = x.replace(/"[^"]*"/, '').replace(/\s+/g, ' ').trim();
				residue.set(k, (residue.get(k) || 0) + 1);
			}
			if (list) { t.log(`${where}: ${r.seen} words, ${r.small.length} under 11 px (${r.rescoped.length} of them FO-159's)`); r.small.forEach((x) => t.log(`  under 11: ${x}`)); }
			return { where, seen: r.seen, small: r.small, rescoped: r.rescoped };
		};
		if (want('size')) {
			let smallAll = 0;
			for (const look of looks) {
				await t.step(look, async () => {
					await setLookBySetting(t, f, look);
					const ok = await guardLook(t, f, look, `${look}`);
					const pages = await walkSettings(t, f, (where) => scan(`${look} · ${where}`));
					const bad = [];
					let words = 0;
					for (const p of pages) {
						if (!p || !p.seen) continue;
						words += p.seen;
						smallAll += (p.small || []).length;
						bad.push(...(p.rescoped || []).map((x) => `${p.where}: ${x}`));
					}
					await t.check(`${look}: the ${words > 0 ? 'controls FO-159 resized' : 'text'} are 11 px or more (${words} words on ${pages.length} pages)`, words > 0 && (list || bad.length === 0), bad.slice(0, 5).join(' | ') || 'nothing measured');
					if (!ok) return;
					t.log(`${look}: ${bad.length} of the item's controls under 11 px`);
				});
			}
			await t.check(`the ${looks.length} looks were measured`, looks.length === 10 || !!t.args.looks, `${looks.length}`);
			/* The rendered walk sees the pages a person can open. This reads the built page's own rules instead, so a
			   10.5 px declaration is caught even in a panel, picker or look the walk never opened: Settings is every
			   rule whose selector names it (or a settings-only piece: the NieR chips, the picker, the inspector, the
			   setup recap, the row badges). */
			const tenHalf = await f.evaluate(() => {
				const near = (sel) => /panel-settings|pm-settings-root|pm51-|o55-pick-|o55-insp-|o55g-|\.o55-changed|\.o55-risk/.test(sel || '');
				const bad = [];
				const walk = (list) => {
					for (const r of list) {
						if (r.cssRules) walk(r.cssRules);
						const sel = r.selectorText;
						if (!sel || !r.style) continue;
						const fs = r.style.fontSize || '', f = r.style.font || '';
						if (/^10\.5px$/.test(fs) || /(^|[\s/])10\.5px([\s/]|$)/.test(f)) if (near(sel)) bad.push(`${sel.slice(0, 70)} { ${fs || f} }`);
					}
				};
				for (const sheet of document.styleSheets) { let rules; try { rules = sheet.cssRules; } catch (e) { continue; } walk(rules); }
				return bad;
			});
			await t.check(`no Settings rule in the built page declares 10.5 px (${tenHalf.length} found)`, tenHalf.length === 0, tenHalf.slice(0, 6).join(' | '));
			/* FO-159 names the 10.5 px set. Settings also paints older 9–10.3 px micro-labels (the page index's
			   links, the rail's chapter headings and descriptions, key caps, side-card notes and health): they are
			   not 10.5 px text and the item changes nothing else, so the check records them here instead of
			   silently dropping them. `--set strict=1` asserts them too, which is where the item's own sentence
			   ("no visible Settings text below 11 px") lands until someone owns that call. */
			if (residue.size) {
				const top = [...residue.entries()].sort((a, b) => b[1] - a[1]);
				t.log(`NOTE: ${smallAll} Settings words across ${looks.length} look(s) still read under 11 px, in ${residue.size} kinds (not 10.5 px text; not in this item): ${top.slice(0, 8).map(([k, n]) => `${k} ×${n}`).join(' | ')}`);
				if (t.args.strict) await t.check(`strict: no visible Settings text is under 11 px (${smallAll} words, ${residue.size} kinds)`, smallAll === 0, top.slice(0, 6).map(([k, n]) => `${k} ×${n}`).join(' | '));
			}
		}
		await f.locator('#pm-settings-root [data-action="navigate-domain"][data-domain="general"]').first().click();
		await settle(t, 400);
		if (!list) await t.noConsoleErrors('no console errors');
	};

	tests[`FO-159 the grown controls still hold their words (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		const want = (part) => !t.args.only || String(t.args.only).split(',').map((s) => s.trim()).includes(part);
		if (!want('cut')) { await t.check(`${surface} cut not asked for`, true); return; }
		const looks = lookFilter(t.args, { fallback: FIT_LOOKS, legacy: ['fitLooks'] });
		const sizes = String(t.args.widths || '').split(',').filter(Boolean).length
			? String(t.args.widths).split(',').map((s) => s.split('x').map(Number)).filter(([w, h]) => w && h)
			: SIZES;
		const f = await openSettings(t, surface);
		await f.locator('#pm-settings-root [data-action="navigate-domain"][data-domain="general"]').first().click();
		await t.settle();
		let cell = 0;
		for (const look of looks) {
			await setLookBySetting(t, f, look);
			for (const [w, h] of sizes) {
				cell++;
				await t.step(`${look} ${w}x${h}`, async () => {
					await t.viewport(w, h);
					await settle(t, 400);
					const ok = await guardLook(t, f, look, `${look} ${w}x${h}`);
					const cut = [];
					let sampled = 0, ellipsis = 0;
					const pages = await walkSettings(t, f, async (where) => {
						const r = await f.evaluate(CUT, [AFFECTED]);
						sampled += r.sampled; ellipsis += r.ellipsis;
						cut.push(...r.cut.map((x) => `${where}: ${x}`));
						return where;
					});
					t.log(`${look} ${w}x${h}: ${sampled} controls (${ellipsis} ellipsize by design) on ${pages.length} pages`);
					await t.check(`${look} ${w}x${h}: the grown controls hold their words (${sampled} measured)`, ok && sampled > 0 && cut.length === 0, cut.slice(0, 5).join(' | ') || 'nothing measured');
				});
			}
		}
		await t.check(`the fit matrix ran ${cell} cells`, cell === looks.length * sizes.length, `${cell}`);
		await t.noConsoleErrors('no console errors');
	};

	tests[`FO-159 every grown element keeps its line count (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		const want = (part) => !t.args.only || String(t.args.only).split(',').map((s) => s.trim()).includes(part);
		if (!want('lines')) { await t.check(`${surface} lines not asked for`, true); return; }
		const record = t.args.record ? String(t.args.record) : '';
		/* The main baseline sits beside this check; --set lineBaseline= names another one (a fresh recording for
		   another baseline commit). A kit run with neither skips this part rather than failing on a missing file. */
		const own = new URL('./settings-min-text.lines.json', import.meta.url);
		const baselinePath = t.args.lineBaseline ? String(t.args.lineBaseline) : (record || !fs.existsSync(own) ? '' : fileURLToPath(own));
		if (!record && !baselinePath) { await t.check(`${surface}: line baseline not recorded yet (skipped)`, true); return; }
		const baseline = record ? null : JSON.parse(fs.readFileSync(baselinePath, 'utf8'));
		if (baseline && !baseline.cells) return t.check(`${surface}: the line baseline is readable`, false, `${baselinePath} has no cells`);
		/* A state of the baseline that no head state matches compares nothing, so a renamed chapter or tab once went
		   uncompared while the check passed (fo-integ12b, FO-167's Memory rename). Now such a state fails, unless the
		   committed key map renames it or lists it as retired. Individual row rules give an exact tag and text,
		   their state (after any state rename), and a reason. --set keyMap=<json>|none and --set lineSupplement=<json>|none name other files ('none' turns one off,
		   which is how the check's bite is shown). The supplement holds states recorded on a later baseline commit
		   under the new keys (FO-167's own Memory page at 10.5 px); a supplement state replaces that state. */
		const sideFile = (arg, name) => {
			if (t.args[arg] === 'none') return '';
			if (t.args[arg]) return String(t.args[arg]);
			const u = new URL(`./${name}`, import.meta.url);
			return fs.existsSync(u) ? fileURLToPath(u) : '';
		};
		const mapPath = record ? '' : sideFile('keyMap', 'settings-min-text.keymap.json');
		const suppPath = record ? '' : sideFile('lineSupplement', 'settings-min-text.lines-fo167.json');
		const retPath = record ? '' : sideFile('retired', RETIRED);
		const retiredStates = new Set();
		const rowRenames = new Map();
		const movedRows = new Map();
		const retiredControls = new Set();
		const retiredActions = new Set();
		const wordActions = new Set();
		const stateControls = new Map();
		let retiredWords = new Map();
		/* one baseline entry exactly as the baseline stores it: the state the cell records, then the row key */
		const listedRetired = new Map();
		const listedByState = new Map();
		const lineCounts = new Map();
		let renamed = 0, supplemented = 0;
		const mapErrors = [];
		let recorded = {};
		if (baseline) recorded = Object.fromEntries(Object.entries(baseline.cells).map(([id, states]) => [id, { ...states }]));
		if (baseline && mapPath) {
			const map = JSON.parse(fs.readFileSync(mapPath, 'utf8'));
			for (const r of map.retired || []) {
				retiredStates.add(r.state);
				stateControls.set(r.state, retiredControlsOf(r));
				for (const setting of Object.values(r.controls || {})) retiredControls.add(setting);
				for (const [row, action] of Object.entries(r.actions || {})) if (!r.controls?.[row]) retiredActions.add(action);
			}
			for (const r of map.wordActions || []) wordActions.add(r.action);
			for (const r of map.rowRenames || []) rowRenames.set(rowRuleKey(r.state, r.from), r.to);
			for (const r of map.lineCounts || []) {
				for (const look of r.looks) for (const size of r.sizes) for (const state of r.states) lineCounts.set(JSON.stringify([`${look}|${size}`, state, r.row]), r);
			}
			for (const r of map.movedRows || []) {
				for (const row of r.rows) movedRows.set(rowRuleKey(r.state, row), r.to);
			}
			for (const id of Object.keys(baseline.cells)) {
				const next = {};
				for (const [k, rows] of Object.entries(baseline.cells[id])) {
					if (retiredStates.has(k)) {
						for (const row of unnamedRetiredRows(rows, stateControls.get(k))) mapErrors.push(`${id}: retired state ${k} records ${row} and names no setting or action for it`);
						continue;
					}
					let k2 = k;
					for (const p of map.prefixes || []) if (k2.startsWith(p.from)) k2 = p.to + k2.slice(p.from.length);
					if (k2 !== k) renamed++;
					if (next[k2]) mapErrors.push(`${id}: ${k} and another state both map to ${k2}`);
					next[k2] = rows;
				}
				baseline.cells[id] = next;
			}
		}
		if (baseline && suppPath) {
			const supp = JSON.parse(fs.readFileSync(suppPath, 'utf8'));
			for (const [id, states] of Object.entries(supp.cells || {})) {
				if (!baseline.cells[id]) { mapErrors.push(`${id}: the supplement names a cell the baseline lacks`); continue; }
				for (const [k, rows] of Object.entries(states)) { baseline.cells[id][k] = rows; supplemented++; }
			}
		}
		if (baseline && retPath) {
			const listed = JSON.parse(fs.readFileSync(retPath, 'utf8'));
			for (const e of listed.entries || []) {
				const k = JSON.stringify([e.context, e.row]);
				listedRetired.set(k, { ...e, key: k });
				retiredControls.add(e.id);
				const rows = listedByState.get(e.context) || new Set();
				rows.add(e.row);
				listedByState.set(e.context, rows);
			}
		}
		if (baseline) {
			retiredWords = retiredRecording(recorded, retiredStates, listedRetired, stateControls);
			t.log(`retired words from the recording: ${[...retiredWords.keys()].map((w) => `"${w}"`).join(', ') || 'none'}`);
			t.log(`line baseline ${baselinePath}; key map ${mapPath || 'none'} (${renamed} state keys renamed, ${retiredStates.size} retired); supplement ${suppPath || 'none'} (${supplemented} states); retired list ${retPath || 'none'} (${listedRetired.size} entries)`);
			await t.check(`${surface}: the key map and supplement apply cleanly`, mapErrors.length === 0, mapErrors.slice(0, 4).join(' | ') || `${renamed} renamed, ${supplemented} supplemented`);
		}
		const looks = lookFilter(t.args, { fallback: LOOKS, legacy: ['fitLooks'] });
		const sizes = String(t.args.widths || '').split(',').filter(Boolean).length
			? String(t.args.widths).split(',').map((s) => s.split('x').map(Number)).filter(([w, h]) => w && h)
			: LINE_SIZES;
		const ratio = t.args.minRatio ? Number(t.args.minRatio) : 0.9;
		const f = await openSettings(t, surface);
		await f.locator('#pm-settings-root [data-action="navigate-domain"][data-domain="general"]').first().click();
		await t.settle();
		const cells = {};
		const counters = {};
		const diffs = [];
		let cellsRun = 0, cellsWithoutBaseline = 0, unmatchedAll = 0, missingAll = 0;
		const exercisedRetired = new Set();
		/* the listed entries the cells this run compares actually record, and how many cells record each */
		const listedHeld = new Map();
		const countsReached = new Set();
		for (const look of looks) {
			await setLookBySetting(t, f, look);
			for (const [w, h] of sizes) {
				cellsRun++;
				await t.step(`${look} ${w}x${h}`, async () => {
					await t.viewport(w, h);
					await settle(t, 350);
					const ok = await guardLook(t, f, look, `${look} ${w}x${h}`);
					/* The page must really be laid out at the cell's size: a sandbox wrapper that keeps an older frame size
					   measures a narrower page than the cell names, and every width below is then about that page. */
					const vp = await f.evaluate(() => ({ iw: window.innerWidth, ih: window.innerHeight, frame: window.frameElement ? [window.frameElement.clientWidth, window.frameElement.clientHeight] : null }));
					await t.check(`${look} ${w}x${h}: the page is laid out at ${w}x${h}`, Math.abs(vp.iw - w) <= 2 && Math.abs(vp.ih - h) <= 2, `inner ${vp.iw}x${vp.ih}${vp.frame ? `, frame ${vp.frame.join('x')}` : ''}`);
					await f.evaluate(LAYOUT_ALL);
					const id = key(surface, look, [w, h]);
					const base = baseline?.cells[id];
					if (base) for (const [ctx, rows] of Object.entries(base)) {
						const want = listedByState.get(ctx);
						if (!want) continue;
						for (const r of rows) if (want.has(r[0])) { const k = JSON.stringify([ctx, r[0]]); listedHeld.set(k, (listedHeld.get(k) || 0) + 1); }
					}
					const aliases = recordedTabs(base || {});
					const wants = new Map();
					const headKey = (where, row) => rowRenames.get(rowRuleKey(where, row)) || row;
					for (const [where, rows] of Object.entries(base || {})) {
						for (const [row] of rows) {
							const source = movedRows.get(rowRuleKey(where, row)) || aliases.get(where) || where;
							const keys = wants.get(source) || new Set();
							keys.add(headKey(where, row));
							wants.set(source, keys);
						}
					}
					/* What this cell's baseline lists: the entries it should take off, their row keys, and the
					   App & Input rows a retirement is anchored on (that state's own rows, never the listed ones). */
					const cellEntries = [...listedRetired.values()].filter((e) => (base?.[e.context] || []).some((r) => r[0] === e.row));
					const listedRowsOfCell = new Set(cellEntries.map((e) => e.row));
					const listedKeysOfCell = [...listedRowsOfCell];
					/* The state that holds the listed rows is named by its workspace's own id (helpers/settings-states.mjs). */
					const apCtx = appInputState(base);
					const anchors = [...new Set((base?.[apCtx] || []).map(([p]) => headKey(apCtx, p)).filter((p) => !listedRowsOfCell.has(p)))];
					if (t.args.hideListed && cellEntries.length) await f.evaluate(HIDE_LISTED, [[...new Set(cellEntries.map((e) => e.id))]]);
					const controlIds = [...retiredControls];
					const pageRetired = new Set(controlIds.length ? await f.evaluate(PAGE_RETIRED_IDS) : []);
					const controlsDrawn = new Map();
					const wordHits = [];
					if (retiredWords.size) await f.evaluate(VALUE_SHAPES);
					const states = await walkSettings(t, f, async (where, ws) => {
						await f.evaluate(LAYOUT_ALL);
						for (const x of await f.evaluate(SETTING_ROWS, [controlIds])) if (x.row || x.controls) controlsDrawn.set(x.id, where);
						for (const action of await f.evaluate(ACTIONS_DRAWN, [[...retiredActions]])) controlsDrawn.set(actionControl(action), where);
						const r = await f.evaluate(LINES, [ratio, [...(wants.get(where) || [])], ws]);
						if (retiredWords.size) wordHits.push(...(await f.evaluate(DRAWN_WORDS, [[...retiredWords.keys()], MENU_OPENERS])).map((hit) => ({ ...hit, where })));
						return { where, rows: r.rows };
					});
					const mine = {};
					let measured = 0;
					for (const s of states) {
						if (!s || !s.rows || !s.rows.length) continue;
						measured += s.rows.length;
						mine[s.where] = record ? s.rows.filter((x) => Math.abs(x.f - 10.5) < 0.02 && x.r >= ratio).map((x) => [x.p, x.f, x.n, x.w]) : s.rows;
					}
					if (record) { cells[id] = mine; t.log(`${id}: ${states.length} states, ${measured} text elements, ${Object.values(mine).reduce((a, b) => a + b.length, 0)} recorded`); if (!ok) return; }
					else {
						if (!base) { cellsWithoutBaseline++; diffs.push({ id, why: 'no baseline cell' }); return; }
						let compared = 0, resized = 0, renamedRows = 0;
						/* the listed retired entries this cell's baseline holds, how many are gone as listed, and
						   every way a retirement can fail to be proven */
						let listedHere = 0, retiredTaken = 0;
						const stillDrawn = [];
						const secondPass = [];
						const notReached = [];
						const settingDefined = [];
						let confirm = { rows: [], reads: 0, groups: [] };
						let settingRows = [];
						if (cellEntries.length) {
							confirm = await confirmListed(t, f, ratio, listedKeysOfCell, anchors, [...new Set(cellEntries.map((e) => e.id))]);
							settingRows = await f.evaluate(SETTING_ROWS, [[...new Set(cellEntries.map((e) => e.id))]]);
						}
						const confirmSeen = new Set(confirm.seen);
						const confirmAnchorsMissing = anchors.filter((k) => !confirmSeen.has(k));
						const definedIds = new Map(settingRows.filter((x) => x.row || x.controls).map((x) => [x.id, x]));
						const groupUnreadable = confirm.groups.map((g) => [g, groupUnread(g)]).filter(([, why]) => why).map(([g, why]) => `${g.id} (${why})`);
						if (cellEntries.length) t.log(`${id}: second pass ${confirm.reads} reads (${confirm.readsBefore} before the group opened, ${confirm.seen.length} rows seen), ${confirm.rows.length} rows${cellEntries.length ? `, anchors ${anchors.length - confirmAnchorsMissing.length}/${anchors.length}, listed seen ${listedKeysOfCell.filter((k) => confirmSeen.has(k)).join(', ') || 'none'}, setting marks ${settingRows.map((x) => `${x.id} row:${x.row ? 'yes' : 'no'} controls:${x.controls}`).join(' ')}, groups ${confirm.groups.map((g) => `${g.id} ${g.section || 'page More options'} ${g.disclosure || '-'} shells:${g.shells} rows:${g.rows} others:${g.others} drawn:${g.drawn ? 'yes' : 'no'}`).join(' ')}` : ''}`);
						const byState = new Map(states.map((s) => [s.where, s.rows]));
						/* Two elements can draw the same words in one state; the key holds them together and the
						   fullest line count on each side is compared, so which of them a state happens to keep
						   cannot hide a new line or invent one. */
						const headRows = (where) => {
							const rows = new Map();
							for (const r of byState.get(aliases.get(where) || where) || []) {
								const prev = rows.get(r.p);
								if (!prev || r.n > prev.n) rows.set(r.p, r);
							}
							return rows;
						};
						const gone = [];
						const headStates = new Set(states.filter((s) => s && s.where).map((s) => s.where));
						const unmatched = Object.keys(base).filter((k) => !headStates.has(k));
						for (const k of unmatched) diffs.push({ id, where: k, why: 'baseline state with no head match', rows: base[k].length });
						unmatchedAll += unmatched.length;
						for (const s of states) {
							if (!s || !s.rows) continue;
							const baseRows = base[s.where];
							if (!baseRows) { diffs.push({ id, where: s.where, why: 'state missing from baseline', n: s.rows.length }); continue; }
							const now = headRows(s.where);
							const was = new Map();
							for (const [p, bfs, blines, bwidth] of baseRows) { const prev = was.get(p); if (!prev || blines > prev.blines) was.set(p, { bfs, blines, bwidth }); }
							for (const [p, b] of was) {
								const expected = headKey(s.where, p);
								const movedTo = movedRows.get(rowRuleKey(s.where, p));
								const cur = (movedTo ? headRows(movedTo) : now).get(expected);
								/* A listed retired entry is keyed by the state the baseline stores it in and the row
								   key it stores there: in its own state only, never another state's 'Basic Dark'. It is
								   counted as gone only with the state reached, the second pass agreeing, and the page
								   defining no row for its setting — a miss in one sample is never a retirement. */
								const listed = listedRetired.get(JSON.stringify([s.where, p]));
								if (listed) {
									listedHere++;
									exercisedRetired.add(listed.key);
									if (cur) {
										stillDrawn.push(`${s.where} ${p}`);
										if (t.args.probe) t.log(`still drawn: ${s.where} ${p} — ${listed.id}`);
										continue;
									}
									const others = baseRows.filter(([q]) => q !== p && !listedRetired.has(JSON.stringify([s.where, q])));
									const othersMissing = others.filter(([q]) => !now.get(headKey(s.where, q)));
									if (othersMissing.length) {
										notReached.push(`${s.where} (${othersMissing.length} of its ${others.length} other recorded rows missing: ${othersMissing.slice(0, 3).map(([q]) => q).join(', ')})`);
										continue;
									}
									if (!anchors.length) { notReached.push(`${s.where} (the cell records no App & Input state to anchor it)`); continue; }
									if (confirmAnchorsMissing.length) {
										notReached.push(`${s.where} (the second pass missed ${confirmAnchorsMissing.length} of the ${anchors.length} App & Input rows it anchored on: ${confirmAnchorsMissing.slice(0, 3).join(', ')})`);
										continue;
									}
									if (confirmSeen.has(expected)) {
										secondPass.push(`${s.where} ${p}`);
										if (t.args.probe) t.log(`still drawn on the second pass: ${s.where} ${p} — ${listed.id}`);
										continue;
									}
									const defined = definedIds.get(listed.id);
									if (defined) {
										if (!settingDefined.some((x) => x.startsWith(`${listed.id} `))) settingDefined.push(`${listed.id} (${defined.row ? `its #setting-${listed.id} row` : ''}${defined.row && defined.controls ? ' and ' : ''}${defined.controls ? `${defined.controls} [data-setting] controls` : ''} still in the page)`);
										if (t.args.probe) t.log(`setting still defined: ${listed.id} row:${defined.row} controls:${defined.controls}`);
										continue;
									}
									retiredTaken++;
									if (t.args.probe) t.log(`retired: ${s.where} ${p} — ${listed.id}, proven gone`);
									continue;
								}
								if (!cur) {
									const d = { id, where: s.where, p, expected, why: 'baseline row with no head match' };
									gone.push(d);
									if (t.args.probe) t.log(`gone: ${s.where} ${expected}`);
									continue;
								}
								if (expected !== p) renamedRows++;
								if (Math.abs(b.bfs - 10.5) > 0.02 || cur.f < b.bfs + 0.4) { if (t.args.probe) t.log(`same: ${s.where} ${p} ${b.bfs}->${cur.f}`); continue; }
								resized++; compared++;
								const entered = lineCounts.get(JSON.stringify([`${look}|${w}x${h}`, s.where, p]));
								if (entered && cur.n === entered.lines) countsReached.add(countCell(entered, s.where, look, `${w}x${h}`));
								if (cur.n > Math.max(b.blines, entered ? entered.lines : 0)) diffs.push({ id, where: s.where, p: expected, text: cur.t, look, size: `${w}x${h}`, base: b.blines, fix: cur.n, from: b.bfs, to: cur.f, width: b.bwidth, nowWidth: cur.w });
								if (t.args.probe) t.log(`kept: ${s.where} ${p} ${b.bfs}->${cur.f} ${b.blines}->${cur.n}`);
							}
						}
						const missing = gone.length;
						missingAll += missing;
						diffs.push(...gone);
						counters[id] = { states: states.length, rows: measured, compared, resized, missing, changed: renamedRows, unmatched: unmatched.length, retired: listedHere, retiredTaken, retiredSecondPass: confirm.reads, retiredBefore: confirm.readsBefore, retiredGroup: confirm.groups.length - groupUnreadable.length };
						t.log(`${id}: ${states.length} states, ${measured} baseline rows seen, ${compared} of ${resized} resized elements compared, ${missing} gone, ${retiredTaken} of ${listedHere} listed retired proven gone, ${renamedRows} retexted, ${unmatched.length} baseline states unmatched`);
						await t.check(`${id}: every baseline row has its head row (${missing} gone)`, missing === 0,
							gone.map((d) => `${d.where} ${d.expected}`).join(' | ') || 'every baseline row matched or was explicitly retired');
						if (retiredWords.size) {
							const bad = retiredWordsDrawn(retiredWords, wordHits, wordActions);
							const unknown = [...new Set(wordHits.filter((hit) => hit.control && !wordActions.has(hit.actions[0])).flatMap((hit) => hit.actions.slice(0, 1).map((action) => `${hit.word} ${action}`)))];
							if (unknown.length) t.log(`actions not entered: ${JSON.stringify(unknown)}`);
							await t.check(`${id}: the recorded words of every retired row are drawn nowhere else (${retiredWords.size} texts)`, bad.length === 0,
								bad.join(' | ') || [...retiredWords.keys()].join(', '));
						}
						if (controlIds.length || retiredActions.size) {
							const drawn = [...controlsDrawn].map(([setting, where]) => `${setting} is drawn in ${where}`);
							const kept = controlIds.filter((setting) => !pageRetired.has(setting)).map((setting) => `${setting} is not a setting the page retires`);
							await t.check(`${id}: every retired row's control is drawn nowhere (${controlIds.length} settings${retiredActions.size ? `, ${retiredActions.size} actions` : ''})`, drawn.length === 0 && kept.length === 0,
								[...drawn, ...kept].join(' | ') || [...controlIds, ...retiredActions].join(', '));
						}
						if (listedHere) {
							const unproven = [
								...stillDrawn.map((x) => `still drawn: ${x}`),
								...secondPass.map((x) => `still drawn on the second pass: ${x}`),
								...notReached.map((x) => `state not reached: ${x}`),
								...settingDefined.map((x) => `the setting is still defined: ${x}`),
								...groupUnreadable.map((x) => `could not read the group: ${x}`),
							];
							await t.check(`${id}: every listed retired row is gone (${retiredTaken}/${listedHere} proven)`, unproven.length === 0,
								unproven.slice(0, 6).join(' | ') || 'none of them drawn and every state reached');
						}
						await t.check(`${id}: every resized element keeps its line count (${compared} compared)`, ok && compared > 0 && diffs.filter((d) => d.id === id && d.fix).length === 0, diffs.filter((d) => d.id === id && d.fix).slice(0, 6).map((d) => `${d.where} ${d.text.slice(0, 40)} ${d.base}->${d.fix} lines @${d.width}px`).join(' | ') || 'no element behind the baseline');
						await t.check(`${id}: every baseline state has its head state (${unmatched.length} unmatched)`, unmatched.length === 0, unmatched.slice(0, 4).map((k) => `${k} (${base[k].length} rows)`).join(' | ') || `${Object.keys(base).length} states matched`);
					}
				});
			}
		}
		if (record) {
			let prior = {};
			try { prior = JSON.parse(fs.readFileSync(record, 'utf8')).cells || {}; } catch (e) { prior = {}; }
			writeBaseline(record, { ...prior, ...cells }, { looks, sizes, ratio, surface });
			await t.check(`${surface}: the line baseline was recorded (${Object.keys(cells).length} cells)`, Object.keys(cells).length === cellsRun, record);
			return;
		}
		if (t.args.out) fs.writeFileSync(String(t.args.out), JSON.stringify({ surface, ratio, cellsRun, counters, diffs }, null, 1));
		const bad = diffs.filter((d) => d.fix);
		const entries = [...new Set(lineCounts.values())];
		const counts = enteredCounts(entries, countsReached, looks, sizes);
		if (entries.length) await t.check(`${surface}: every entered line count is reached in every look and size its entry names (${counts.named - counts.unreached.length}/${counts.named} in this run's cells)`,
			counts.unreached.length === 0,
			counts.unreached.slice(0, 8).join(' | ') || `${entries.length} entries`);
		await t.check(`${surface}: no element grew a line anywhere in the matrix (${bad.length} new lines)`, bad.length === 0, bad.slice(0, 8).map((d) => `${d.id} ${d.where} ${d.text.slice(0, 40)} ${d.base}->${d.fix}`).join(' | '));
		await t.check(`${surface}: the line matrix ran its ${cellsRun} cells`, cellsRun === looks.length * sizes.length, `${cellsRun}/${looks.length * sizes.length}`);
		await t.check(`${surface}: every cell had a main baseline (${cellsRun - cellsWithoutBaseline}/${cellsRun})`, cellsWithoutBaseline === 0, `${cellsWithoutBaseline} cells missing from ${baselinePath}`);
		await t.check(`${surface}: no baseline row went uncompared (${missingAll} gone)`, missingAll === 0,
			diffs.filter((d) => d.why === 'baseline row with no head match').slice(0, 8).map((d) => `${d.id} ${d.where} ${d.expected}`).join(' | '));
		/* A listed entry no cell holds compares nothing, so a typo in a context or a row key would silently excuse
		   nothing at all: a full matrix holds every entry, so every entry must have been taken off somewhere; a
		   narrowed run is held to the entries its own cells record. PM7KIT-LOOK-KNOB-NAMES: what narrows a run is the
		   matrix it compares, not a knob typed on the command line -- `--set looks=all` at the default widths is the
		   full matrix and must judge every entry, exactly as the same run with no knob does. */
		const heldHere = fullLineMatrix(looks, sizes) ? [...listedRetired.values()] : [...listedRetired.values()].filter((e) => listedHeld.has(e.key));
		const notExercised = heldHere.filter((e) => !exercisedRetired.has(e.key));
		if (listedRetired.size) await t.check(`${surface}: every listed retired entry in this run's cells was exercised (${heldHere.length - notExercised.length}/${heldHere.length})`,
			notExercised.length === 0,
			notExercised.slice(0, 6).map((e) => `${e.context} ${e.row}`).join(' | ') || `${listedRetired.size} listed, ${heldHere.length} in these cells`);
		await t.check(`${surface}: no baseline state went uncompared (${unmatchedAll} unmatched)`, unmatchedAll === 0, diffs.filter((x) => x.why === 'baseline state with no head match').slice(0, 6).map((x) => `${x.id} ${x.where}`).join(' | ') || 'every baseline state matched');
		await t.noConsoleErrors('no console errors');
	};
}
