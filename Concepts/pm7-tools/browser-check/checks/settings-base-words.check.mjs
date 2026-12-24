// Stream F batch 10, base-page words in Settings (Jared's 2026-11-09 Settings feedback, handed over by stream P).
// FO-134: a switch (and every value control the row renderer draws) is named by its row's own label, not the inventory's
//   ("Show Actual Model Used"), and a real hover over a switch on Providers & Accounts › Models shows that label with
//   what a press does ("Turn this setting on." / "...off."), never "Change this setting.". A control inside a labelled
//   editor is named for what it does instead ("Model the new nickname means" in the Model nicknames list, "Add a backup
//   model" under Service and model): helpers/settings-row-naming.mjs holds that rule, judged here (BASEWORDS-COMPOSITE,
//   PM7KIT-681-PURPOSE-NAMED-PICKER) — an empty name, a generic one or another row's label still fails.
// FO-135: the Settings rail has no "Project: … · concept fixture" line; a chapter page's toolbar project button names the project.
// FO-131: the base scope pickers follow stream P's rule (batch10/fo-b10-e/SCOPE-LIST.md): a thing you add is
//   "Where it’s available: This project / Every project" (Toolchain's Edit panel, the persona scope row, a command's
//   panel, its dry run and the set-up's How it runs step, each scanned whole, with every scope picker's accessible
//   name equal to that label); Git's identity is a computer's: "Where it applies: Every project on <computer> /
//   This project", never "on this server" or "Only this project".
// Each test runs on the surfaces asked for (normal and T3's sandbox unless --set sandbox= picks one).

import { namingVerdict, modelPickerLabel } from '../helpers/settings-row-naming.mjs';

// The value controls a row's slot draws, whatever the row: both walks below read their accessible names through it, so
// a control a page renders as a button, a picker, a switch or a role-named div is judged the same in either editor
// (PM7KIT-MAXFIX-NEXTDOOR 4: the fallback editor's repeated Move up / Move down / Remove buttons were left unchecked
// because only its switch was read).
const VALUE_CONTROL_SELECTOR =
	'button, select, input:not([type=hidden]), textarea, a[href], [contenteditable=true], ' +
	'[role=button], [role=checkbox], [role=combobox], [role=link], [role=listbox], [role=radio], ' +
	'[role=slider], [role=spinbutton], [role=switch], [role=textbox]';

// Playwright writes the name as a JSON string in the YAML node key.
function snapshotName(snapshot) {
	const line = snapshot.split('\n', 1)[0].slice(2);
	const quotedKey = line.match(/^'((?:[^']|'')*)'(?=:|$)/);
	const key = quotedKey ? quotedKey[1].replaceAll("''", "'") : line;
	const name = key.match(/^[\w-]+ ("(?:[^"\\]|\\.)*")/);
	return name ? JSON.parse(name[1]) : '';
}

async function settings(t, surface, [w, h] = [1920, 1080]) {
	await t.viewport(w, h);
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout();
	await f.locator('#tab-settings').click();
	await t.settle();
	return f;
}
async function go(t, f, domain, ws) {
	await f.evaluate(([d, w]) => PM51.go(d, w), [domain, ws]);
	await f.waitForSelector(`[data-continuous-workspace-body="${ws}"][data-workspace-mounted="true"]`, { timeout: 15000 });
	await t.settle();
}

export const tests = {};
for (const surface of ['normal', 'sandbox']) {
	tests[`FO-134 controls are named by their row (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		const f = await settings(t, surface);
		await go(t, f, 'ai', 'providers');
		await f.locator('[data-continuous-workspace-body="providers"] .manager-tab', { hasText: /^\s*Models\s*$/ }).first().click();
		await t.settle();
		await t.page.waitForTimeout(600);
		const models = f.locator('[data-continuous-workspace-body="providers"]');
		const more = models.locator('.pm51-advanced > summary', { hasText: /^More options/ });
		if (!(await more.evaluate((summary) => summary.parentElement.open))) await more.press('Enter');
		if (!await t.check('Models: More options is open', await more.evaluate((summary) => summary.parentElement.open))) return;
		await t.settle();

		const controls = models.locator('.setting-row:visible > .setting-control').locator(VALUE_CONTROL_SELECTOR);
		const candidates = await controls.evaluateAll((elements) => {
			const clean = (s) => String(s || '').replace(/\s+/g, ' ').trim();
			const stated = (el) => clean(el.getAttribute('aria-label') ||
				el.querySelector(':scope > .pm51-field-label, :scope > legend')?.textContent);
			const rowIndexes = new Map();
			return elements.flatMap((el, index) => {
				if (!el.getClientRects().length || el.closest('[aria-hidden=true], [inert]')) return [];
				const row = el.closest('.setting-row'), box = el.closest('.setting-control');
				if (box.parentElement !== row) return [];
				if (!rowIndexes.has(row)) rowIndexes.set(row, rowIndexes.size);
				const label = row.querySelector(':scope > .setting-copy .setting-label');
				const own = clean([...(label?.childNodes || [])].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(''));
				const id = row.dataset.settingId || row.id.replace(/^setting-/, '');
				const group = [...box.querySelectorAll('[role=list], [role=group], [role=region], fieldset')]
					.some((g) => g.getClientRects().length && stated(g) === own) ? own : '';
				const field = el.parentElement.closest('.pm51-field, fieldset, [role=group]');
				const nested = field && box.contains(field) ? stated(field) : '';
				let actionName = '';
				if (el.dataset.action === 'pm51-nick-add' && group === 'Model nicknames') actionName = 'Add';
				if (id === 'ai.models.requested-effective-inspector' && el.dataset.action === 'run-setting-action') {
					actionName = 'See what actually ran';
				}
				return [{ index, rowIndex: rowIndexes.get(row), id, own, visible: clean(el.innerText), group, nested, actionName, modelPicker: el.matches('.o55-msel-trigger'), pickerLabel: el.dataset.o55Label || '' }];
			});
		});
		const names = [];
		for (const { index, modelPicker, pickerLabel, ...row } of candidates) {
			const snapshot = await controls.nth(index).ariaSnapshot();
			if (!snapshot) continue;
			const accessibleName = snapshotName(snapshot);
			// The model picker adds the selected value to its name. Judge the label portion, whole nickname included.
			const named = modelPicker ? modelPickerLabel(accessibleName, pickerLabel) : accessibleName;
			names.push({ ...row, named, accessibleName });
		}
		const labels = names.map((x) => x.own).filter(Boolean);
		const namesByRow = Map.groupBy(names, (x) => x.rowIndex);
		const judged = names.map((x) => ({
			...x,
			verdict: namingVerdict({ ...x, names: namesByRow.get(x.rowIndex).map((control) => control.named) },
				labels.filter((l) => l !== x.own)),
		}));
		const off = judged.filter((x) => !x.verdict.ok);
		await t.check(`Models: ${names.length} exposed controls have a row or purpose name`, names.length >= 5 && off.length === 0,
			off.map((x) => `${x.id}: "${x.accessibleName}" vs "${x.own}" (${x.verdict.why})`).join('; ') || `${names.length} controls`);
		// a real hover over the first switch on Models
		const sw = f.locator('[data-continuous-workspace-body="providers"] .setting-row .toggle[role="switch"][data-action="toggle-setting"]').first();
		await sw.scrollIntoViewIfNeeded();
		await t.page.waitForTimeout(300);
		const want = await sw.evaluate((el) => {
			const lab = el.closest('.setting-row').querySelector('.setting-label');
			return { label: [...lab.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join('').trim(), on: el.getAttribute('aria-checked') === 'true' };
		});
		await t.page.mouse.move(5, 5);
		await sw.hover();
		const tag = await f.waitForFunction(() => {
			const tags = [...document.querySelectorAll('.pm-hover-tag')].filter((x) => x.getClientRects().length && getComputedStyle(x).visibility !== 'hidden' && parseFloat(getComputedStyle(x).opacity) > 0.5);
			return tags.length ? tags[0].textContent.replace(/\s+/g, ' ').trim() : false;
		}, null, { timeout: 6000 }).then((h) => h.jsonValue()).catch(() => '');
		const detail = want.on ? 'Turn this setting off.' : 'Turn this setting on.';
		await t.check(`Models: hovering "${want.label}" shows its label and what a press does`, !!tag && tag.includes(want.label) && tag.includes(detail) && !/Change this setting/.test(tag), `tag "${tag}"`);
	};

	// FO-134 (row 681): the walk above stopped at every value control the *list* draws. AI › Web Search ›
	//   "If the model fails › Edit" draws its own rows through the same row renderer, and the base-page walk never
	//   reached it: its switches were unnamed by their rows and nothing said so. Open that editor and hold it to the
	//   same rule: the panel's own words, and every control its rows draw named by its row or its purpose -- the
	//   three actions every one of its rows carries (Move up, Move down, Remove) included, not the switch alone (PM7KIT-MAXFIX-NEXTDOOR 4).
	tests[`FO-134 the AI fallback editor names its own rows (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		const f = await settings(t, surface);
		await go(t, f, 'ai', 'providers');
		await f.evaluate(() => { const b = document.querySelector('[data-action="jump-workspace"][data-workspace="web"]'); if (b) b.click(); });
		await t.settle();
		const opened = await f.evaluate(() => { const b = [...document.querySelectorAll('[data-action]')].find((e) => e.getClientRects().length && /web-fallbacks/.test(e.dataset.action)); if (!b) return false; b.click(); return true; });
		if (!await t.check('AI › Web Search: “If the model fails” has Edit, and it opens', !!opened)) return;
		const got = await f.waitForFunction(() => {
			const vis = (e) => e.getClientRects().length > 0;
			const panels = [...document.querySelectorAll('.pm51-panel')].filter(vis);
			const p = panels[panels.length - 1];
			if (!p || !p.textContent.includes('backup AI models')) return false;
			const heads = [...p.querySelectorAll('.pm51-panel-title, .pm51-ps-title')].map((x) => x.textContent.replace(/\s+/g, ' ').trim());
			const rowCount = [...p.querySelectorAll('.pm51-row, .setting-row')].filter(vis).length;
			const fields = [...p.querySelectorAll('.pm51-field')].filter(vis).map((x) => {
				const lab = x.querySelector('.pm51-field-label'), ctl = x.querySelector('select, [aria-label]');
				return { label: lab ? lab.textContent.replace(/\s+/g, ' ').trim() : '', name: ctl ? (ctl.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim() : '' };
			});
			return { heads, rowCount, fields, retired: /Change this setting/.test(p.textContent) };
		}, null, { timeout: 8000 }).then((h) => h.jsonValue()).catch(() => null);
		const heads = (got && got.heads) || [];
		await t.check('If the model fails: the editor says what it is, and its two lists', ['If the model fails', 'Tried in this order', 'Add another'].every((x) => heads.includes(x)), heads.join(' | ') || 'no editor');
		const rowCount = (got && got.rowCount) || 0;
		/* PM7KIT-MAXFIX-NEXTDOOR (4): this read used to take each row's switch `aria-label` and count buttons with no
		   text at all, so the panel's repeated Move up / Move down / Remove buttons -- which carry text and are drawn
		   three times over -- went unjudged. Every value control a row's slot draws is now read the way the Models
		   rows are: the browser's own accessible name (ariaSnapshot), judged by helpers/settings-row-naming.mjs with
		   the row's own label and the panel's other row labels, and a known action's name expected on the control
		   that runs it. An empty name, a generic one, another row's label or the inventory's still fails. */
		const panel = f.locator('.pm51-panel:visible').filter({ hasText: 'backup AI models' }).last();
		const controls = panel.locator('.pm51-row:visible > .pm51-row-control, .setting-row:visible > .setting-control').locator(VALUE_CONTROL_SELECTOR);
		const candidates = await controls.evaluateAll((elements) => {
			const clean = (s) => String(s || '').replace(/\s+/g, ' ').trim();
			const stated = (el) => clean(el.getAttribute('aria-label') ||
				el.querySelector(':scope > .pm51-field-label, :scope > legend')?.textContent);
			const rowIndexes = new Map();
			return elements.flatMap((el, index) => {
				if (!el.getClientRects().length || el.closest('[aria-hidden=true], [inert]')) return [];
				const row = el.closest('.pm51-row, .setting-row'), box = el.closest('.pm51-row-control, .setting-control');
				if (!row || !box || box.parentElement !== row) return [];
				if (!rowIndexes.has(row)) rowIndexes.set(row, rowIndexes.size);
				const label = row.querySelector(':scope > .pm51-row-copy .pm51-row-label, :scope > .setting-copy .setting-label');
				const own = clean(label && label.textContent);
				const id = row.dataset.row || own || `row ${rowIndexes.get(row) + 1}`;
				const group = [...box.querySelectorAll('[role=list], [role=group], [role=region], fieldset')]
					.some((g) => g.getClientRects().length && stated(g) === own) ? own : '';
				const field = el.parentElement.closest('.pm51-field, fieldset, [role=group]');
				const nested = field && box.contains(field) ? stated(field) : '';
				let actionName = '';
				if (el.dataset.action === 'pm51-web-fb-move') actionName = el.dataset.dir === '-1' ? 'Move up' : el.dataset.dir === '1' ? 'Move down' : '';
				if (el.dataset.action === 'pm51-web-fb-remove') actionName = 'Remove';
				return [{ index, rowIndex: rowIndexes.get(row), id, own, visible: clean(el.innerText), group, nested, actionName, action: el.dataset.action || '', kind: el.getAttribute('role') || el.tagName.toLowerCase() }];
			});
		});
		const read = [];
		for (const { index, ...row } of candidates) {
			const snapshot = await controls.nth(index).ariaSnapshot().catch(() => '');
			if (!snapshot) continue;
			read.push({ ...row, named: snapshotName(snapshot) });
		}
		const labels = read.map((x) => x.own).filter(Boolean);
		const namesByRow = Map.groupBy(read, (x) => x.rowIndex);
		const judged = read.map((x) => ({
			...x,
			verdict: namingVerdict({ ...x, names: namesByRow.get(x.rowIndex).map((control) => control.named) },
				labels.filter((l) => l !== x.own)),
		}));
		const off = judged.filter((x) => !x.verdict.ok);
		const ownLabels = read.every((x) => x.own);
		await t.check(`If the model fails: ${read.length} drawn controls are named by their row or purpose`,
			rowCount >= 2 && read.length >= rowCount * 4 && ownLabels && off.length === 0,
			off.slice(0, 6).map((x) => `${x.id} ${x.kind}${x.action ? ` ${x.action}` : ''}: "${x.named}" vs "${x.own}" (${x.verdict.why})`).join('; ')
				|| (!ownLabels ? 'a drawn control has an empty row label' : '')
				|| `${read.length} controls on ${rowCount} rows${read.length < rowCount * 4 ? `; the ${rowCount} rows draw ${read.length}, not three actions and a switch each` : ''}`);
		await t.check('If the model fails: nothing reads “Change this setting”', !!got && !got.retired, got ? String(got.retired) : 'no editor');
		const field = ((got && got.fields) || []).find((x) => x.label === 'Service and model') || { name: '' };
		/* 681: the raw read above takes the first `select, [aria-label]` in the field, which is the hidden native select
		   carrying the renderer's name, so a page whose visible picker is unnamed -- or named from elsewhere by
		   aria-labelledby -- still passed. The browser's own accessible name decides, and both reads are scoped to the
		   field that says "Service and model": exactly one visible combobox sits in it, and the browser names it
		   "Add a backup model". */
		const inField = await f.getByRole('combobox').evaluateAll((els) => els.filter((e) => {
			const box = e.closest('.pm51-field'), lab = box && box.querySelector('.pm51-field-label');
			return !!lab && lab.textContent.replace(/\s+/g, ' ').trim() === 'Service and model';
		}).map((e) => e.tagName.toLowerCase() + ' "' + (e.getAttribute('aria-label') || '') + '"')).catch(() => null);
		const named = await f.getByRole('combobox', { name: 'Add a backup model', exact: true }).evaluateAll((els) => els.filter((e) => {
			const box = e.closest('.pm51-field'), lab = box && box.querySelector('.pm51-field-label');
			return !!lab && lab.textContent.replace(/\s+/g, ' ').trim() === 'Service and model';
		}).length).catch(() => -1);
		await t.check('If the model fails: “Service and model” names its picker “Add a backup model”',
			!!inField && inField.length === 1 && named === 1,
			`field controls ${JSON.stringify(inField)}, named "Add a backup model" ${named}, hidden select reads "${field.name}"`);
	};

	tests[`FO-135 no rail project line (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		for (const size of [[1920, 1080], [860, 900]]) {
			const f = await settings(t, surface, size);
			await go(t, f, 'ai', 'providers');   // a chapter page: its toolbar carries the project button
			const r = await f.evaluate(() => ({
				line: [...document.querySelectorAll('#panel-settings .rail-project')].map((x) => x.textContent.trim()),
				fixture: /concept fixture/i.test(document.querySelector('#panel-settings .domain-rail, #panel-settings .rail-head')?.textContent || ''),
				pill: [...document.querySelectorAll('#panel-settings [data-action="project-menu"]')].filter((x) => x.getClientRects().length).map((x) => x.textContent.trim()).join(' ') || '',
			}));
			await t.check(`${size.join('x')}: the Settings rail does not repeat the project`, r.line.length === 0 && !r.fixture, r.line.join(' | '));
			await t.check(`${size.join('x')}: the toolbar's project button still names it`, r.pill.length > 0, `project button "${r.pill}"`);
		}
	};

	tests[`FO-131 base scope pickers share This project / Every project (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		const f = await settings(t, surface);
		const persona = await f.evaluate(() => ['project', 'global'].map((v) => PM51.valueLabel('personas.library.custom-scope', v)));
		await t.check('Personas › the persona scope: This project / Every project', persona.join(' / ') === 'This project / Every project', persona.join(' / '));
		// Toolchain › a language server's Edit panel
		await go(t, f, 'code', 'toolchain');
		const opened = await f.evaluate(() => { const b = document.querySelector('[data-continuous-workspace-body="toolchain"] [data-action="pm51-toolchain-edit-lsp"]'); if (!b) return false; b.click(); return true; });
		if (await t.check('Toolchain: a language server has Edit', opened)) {
			const got = await f.waitForFunction(() => {
				const sel = [...document.querySelectorAll('select[data-field="scope"]')].find((s) => s.closest('aside, .drawer, .pm51-panel, [role="dialog"]'));
				const lab = sel && sel.closest('.pm51-field') && sel.closest('.pm51-field').querySelector('.pm51-field-label');
				return sel ? { opts: [...sel.options].map((o) => o.textContent.trim()), label: lab ? lab.textContent.trim() : '' } : false;
			}, null, { timeout: 8000 }).then((h) => h.jsonValue()).catch(() => ({ opts: [], label: '' }));
			await t.check('Toolchain › Edit: “Where it’s available: This project / Every project”', got.label === 'Where it’s available' && got.opts.join(' / ') === 'This project / Every project', `${got.label}: ${got.opts.join(' / ') || 'no picker'}`);
			await t.page.keyboard.press('Escape');
			await t.page.waitForTimeout(400);
		}
		// Commands: the panel, its dry run and the New command set-up's "How it runs" step. Each is scanned whole (labels,
		// headings, facts, kv keys, the accessible names of its pickers) for the retired scope words, and every scope
		// picker's accessible name must be its visible "Where it’s available" (one spelling, the curly apostrophe)
		// only: read just the innermost open sheet whose text has these words (the dry run opens over the command's panel)
		const scan = (where, only = '') => f.evaluate(([where, banned, only]) => {
			const re = new RegExp(banned, 'i'), vis = (e) => e.getClientRects().length;
			let roots = [...document.querySelectorAll('#pm-settings-portals, .drawer-wrap, aside.drawer, [role="dialog"], .o55g-win, .o55g-layer')].filter(vis);
			if (only) { const hit = [...document.querySelectorAll('aside.drawer, [role="dialog"], .drawer-wrap')].filter((r) => vis(r) && r.textContent.includes(only)); roots = hit.length ? [hit[hit.length - 1]] : []; }
			const hits = [], pickers = [];
			for (const r of roots) {
				for (const e of r.querySelectorAll('.pm51-field-label, .pm51-ps-title, .pm51-pc-head, .pm51-kv-row > span:first-child, dt, th, .o55g-lead, p, .pm51-fact-label, [class*="fact"] span, h2, h3, h4')) if (vis(e) && re.test(e.textContent)) hits.push(e.textContent.trim().slice(0, 80));
				for (const e of r.querySelectorAll('[aria-label]')) if (re.test(e.getAttribute('aria-label'))) hits.push('name: ' + e.getAttribute('aria-label'));
				for (const sel of r.querySelectorAll('select')) {
					const opts = [...sel.options].map((o) => o.textContent.trim());
					if (!opts.includes('This project') || !opts.includes('Every project')) continue;
					const trig = sel.parentElement && sel.parentElement.querySelector('.pm51-dd-trigger');
					pickers.push({ name: sel.getAttribute('aria-label') || '', trigger: trig ? trig.getAttribute('aria-label') || '' : '' });
				}
			}
			return { where, roots: roots.length, hits: [...new Set(hits)], pickers };
		}, [where, 'Available in|Where it is available|Where it\'s available|Use it in|Use it for|Where it is saved|This project only|All my projects|All your projects', only]);
		const judge = async (r, wantPicker) => {
			await t.check(`Commands › ${r.where}: no retired or mixed scope words`, r.roots > 0 && r.hits.length === 0, r.roots ? r.hits.join(' | ') : 'nothing open');
			if (wantPicker) await t.check(`Commands › ${r.where}: the scope picker is named “Where it’s available”`, r.pickers.length > 0 && r.pickers.every((x) => x.name === 'Where it’s available' && (!x.trigger || x.trigger === 'Where it’s available')), JSON.stringify(r.pickers));
		};
		await go(t, f, 'code', 'commands');
		await f.evaluate(() => PM51.switchTab('commands', 'commands'));
		const cmd = await f.waitForFunction(() => { const b = document.querySelector('[data-continuous-workspace-body="commands"] [data-action="pm51-commands-open"]'); if (!b) return false; b.click(); return true; }, null, { timeout: 8000 }).then(() => true).catch(() => false);
		if (await t.check('Commands: a command opens', cmd)) {
			await f.waitForSelector('[data-action="pm51-commands-field"][data-field="scope"]', { state: 'attached', timeout: 8000 }).catch(() => {});
			await t.page.waitForTimeout(400);
			await judge(await scan('a command’s panel'), true);
			const dry = await f.evaluate(() => { const b = [...document.querySelectorAll('button')].find((x) => x.getClientRects().length && /Preview \(dry run\)/.test(x.textContent)); if (!b) return false; b.click(); return true; });
			if (await t.check('Commands: the panel has Preview (dry run)', dry)) {
				await f.waitForFunction(() => [...document.querySelectorAll('.pm51-ps-title, .pm51-pc-head')].some((x) => x.getClientRects().length && /How it will run/.test(x.textContent)), null, { timeout: 8000 }).catch(() => {});
				await judge(await scan('the dry run', 'How it will run'), false);
			}
			for (let k = 0; k < 3; k++) { await t.page.keyboard.press('Escape'); await t.page.waitForTimeout(250); }
		}
		const wiz = await f.evaluate(() => { const b = document.querySelector('[data-continuous-workspace-body="commands"] [data-action="pm51-commands-new"]'); if (!b) return false; b.click(); return true; });
		if (await t.check('Commands: New command opens its set-up', wiz)) {
			// Start: the first example; Write: give it a name nobody has; then How it runs
			await f.waitForSelector('.o55g-primary', { timeout: 8000 });
			await f.evaluate(() => { const tile = [...document.querySelectorAll('[data-action="pm51-commands-example"]')].find((x) => x.getClientRects().length); if (tile) tile.click(); });
			// a card picks and may move on by itself: press Continue only while the Start step still shows
			const shown = (sel) => f.evaluate((sel) => [...document.querySelectorAll(sel)].some((x) => x.getClientRects().length), sel);
			await t.page.waitForTimeout(700);
			if (!(await shown('.o55-cmd-name'))) await f.locator('.o55g-primary').first().click();
			await f.waitForFunction(() => [...document.querySelectorAll('.o55-cmd-name')].some((x) => x.getClientRects().length), null, { timeout: 8000 });
			await f.evaluate(() => { const set = (sel, v) => { const e = document.querySelector(sel); if (e) { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); } }; const val = (sel) => (document.querySelector(sel) || {}).value; set('.o55-cmd-name', 'fo131-check'); if (!val('.o55-cmd-desc')) set('.o55-cmd-desc', 'A check'); if (!val('.o55-cmd-text')) set('.o55-cmd-text', 'Hello'); });
			await f.locator('.o55g-primary').first().click();   // Write → How it runs, once
			const step = await f.waitForFunction(() => [...document.querySelectorAll('select.o55-cmd-scope')].some((x) => x.parentElement && x.parentElement.getClientRects().length), null, { timeout: 8000 }).then(() => true).catch(() => false);
			if (await t.check('Commands › New command reaches “How it runs”', step)) {
				// the step cross-fades in: read again until its picker is inside an open sheet (up to 4 s)
				let r = await scan('the set-up’s How it runs step');
				for (let k = 0; k < 20 && !r.pickers.length; k++) { await t.page.waitForTimeout(200); r = await scan('the set-up’s How it runs step'); }
				if (!r.pickers.length) r.pickers = [{ diag: await f.evaluate(() => [...document.querySelectorAll('select.o55-cmd-scope')].map((x) => { const anc = []; for (let e = x.parentElement; e && anc.length < 8; e = e.parentElement) anc.push((e.tagName + '.' + String(e.className).split(' ').slice(0, 2).join('.')).slice(0, 40)); return { vis: x.getClientRects().length, opts: [...x.options].map((o) => o.textContent.trim()), anc }; })) }];
				await judge(r, true);
			}
			for (let k = 0; k < 3; k++) { await t.page.keyboard.press('Escape'); await t.page.waitForTimeout(250); }
		}
		// P's rule on the recheck's four notes: the persona scope is a setting row and keeps its inventory label; the
		// Permissions summary row is a value, "Where it applies"; the Details panel says a global value applies
		// "Everywhere, …". (Skills' review lead is wording inside the add-skill wizard, read in code review.)
		for (let k = 0; k < 3; k++) { await t.page.keyboard.press('Escape'); await t.page.waitForTimeout(200); }
		const plabel = await f.evaluate(() => PM51.rowLabel(PM51.setting('personas.library.custom-scope')));
		await t.check('Personas › the persona scope row keeps its label “Save new personas for”', plabel === 'Save new personas for', plabel);
		await go(t, f, 'safety', 'permissions');
		const perm = await f.evaluate(() => { const b = document.querySelector('[data-continuous-workspace-body="permissions"]'); const labs = b ? [...b.querySelectorAll('.pm51-row-label')].filter((x) => x.getClientRects().length).map((x) => x.textContent.trim()) : []; return { where: labs.includes('Where it applies'), applies: labs.includes('Applies') }; });
		await t.check('Safety › Permissions › In short: “Where it applies”, not “Applies”', perm.where && !perm.applies, JSON.stringify(perm));
		const ins = await f.evaluate(async () => {
			const ref = window.PM12_REFERENCE, ids = [];
			if (ref && ref.byCat) for (const c of Object.values(ref.byCat)) for (const r of c.settings || []) if (Array.isArray(r.scope) && r.scope.length === 1 && r.scope[0] === 'global') ids.push(r.id);
			for (const id of ids.slice(0, 40)) {
				try { PM51.revealSetting(id); } catch (e) { continue; }
				for (let i = 0; i < 30; i++) {
					await new Promise((r) => setTimeout(r, 100));
					const b = [...document.querySelectorAll(`.details-btn[data-setting="${CSS.escape(id)}"]`)].find((x) => x.getClientRects().length);
					if (!b) continue;
					b.click();
					for (let j = 0; j < 30; j++) {
						await new Promise((r) => setTimeout(r, 100));
						const h = [...document.querySelectorAll('.o55-insp-block h4')].find((x) => x.getClientRects().length && x.textContent.trim() === 'Where it applies');
						if (h) return { id, text: h.parentElement.querySelector('p').textContent.trim() };
					}
					break;
				}
			}
			return { id: null, text: '' };
		});
		await t.check('Details panel › a global value: “Where it applies: Everywhere, unless a project sets its own.”', /^Everywhere, unless a project sets its own/.test(ins.text), JSON.stringify(ins));
		await t.page.keyboard.press('Escape');
		// Source Control › Git identity: a computer's setting
		await t.page.keyboard.press('Escape');
		await go(t, f, 'source', 'source-manager');
		await f.evaluate(() => PM51.switchTab('source-manager', 'defaults'));   // Defaults & Safety › You and sign-in › Set up Git
		const opened2 = await f.waitForFunction(() => { const b = document.querySelector('[data-continuous-workspace-body="source-manager"] [data-action="pm51-source-git-setup"]'); if (!b) return false; b.click(); return true; }, null, { timeout: 8000 }).then(() => true).catch(() => false);
		if (await t.check('Source Control: the Git identity set-up opens', opened2)) {
			const git = await f.waitForFunction(() => {
				const sel = document.querySelector('select.o55-gs-scope');
				const lab = sel && sel.closest('.pm51-field') && sel.closest('.pm51-field').querySelector('.pm51-field-label');
				return sel ? { opts: [...sel.options].map((o) => o.textContent.trim()), label: lab ? lab.textContent.trim() : '' } : false;
			}, null, { timeout: 8000 }).then((h) => h.jsonValue()).catch(() => ({ opts: [], label: '' }));
			await t.check('Source Control › Git identity: “Where it applies: Every project on <computer> / This project”', git.label === 'Where it applies' && /^Every project on \S/.test(git.opts[0] || '') && git.opts[1] === 'This project', `${git.label}: ${git.opts.join(' / ') || 'no picker'}`);
			await t.page.keyboard.press('Escape');
		}
	};
}
