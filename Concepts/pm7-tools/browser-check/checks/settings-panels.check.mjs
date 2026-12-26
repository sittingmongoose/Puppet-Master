import { controls, installPressProbe, walkOpeners } from '../helpers/settings-openers.mjs';
import { frames as nextPaint, listPages } from '../helpers/settings-pages.mjs';

async function frames(f) {
	await nextPaint(f);
	await f.evaluate(() => Promise.allSettled(document.getElementById('panel-settings').getAnimations({ subtree: true })
		.filter(a => a.playState === 'running' && Number.isFinite(a.effect?.getComputedTiming().endTime)).map(a => a.finished)));
}

const DRAWER = '.drawer-wrap:not([data-closing])';

async function openSettings(t) {
	await t.viewport(1440, 900);
	const f = await t.app.open({ sandbox: t.app.sandboxed(false), settleMs: 900 });
	await f.locator('#tab-settings').click();
	await f.waitForSelector('#pm-settings-root .domain-link[data-domain]', { timeout: 15000 });
	await frames(f);
	return f;
}

async function go(f, domain, ws, tab) {
	await f.evaluate(([d, w]) => {
		if (!document.querySelector('#panel-settings.active')) document.getElementById('tab-settings').click();
		window.PM51.go(d, w);
	}, [domain, ws]);
	await f.locator(`[data-continuous-workspace-body="${ws}"][data-workspace-mounted="true"]`).first().waitFor({ timeout: 15000 });
	await frames(f);
	if (tab) {
		await f.evaluate(([w, id]) => { window.PM51.setTab(w, id); window.PM51.refresh(w, { swap: false }); }, [ws, tab]);
		await frames(f);
	}
}

async function press(f, selector) {
	await f.locator(selector).first().click();
	await frames(f);
}

async function key(t, f, name) {
	await t.page.keyboard.press(name);
	await frames(f);
}

const layers = (f) => f.evaluate(() => {
	const portal = window.PM7_SETTINGS_TOME.portal();
	return {
		drawers: portal.querySelectorAll('.drawer-wrap:not([data-closing])').length,
		dialogs: portal.querySelectorAll('.overlay').length,
		search: !!portal.querySelector('.search-results'),
		picker: !!document.querySelector('.o55-pick-pop.is-open'),
		menu: !!document.querySelector('.pm51-popout:not(.o55-pick-pop):not(.is-closing)'),
		details: !!document.querySelector('#pm-settings-root .detail-inspector.is-open'),
	};
});

const focused = (f) => f.evaluate((drawer) => {
	const at = document.activeElement;
	const row = at?.closest('.pm51-row, .o55-le-row');
	return {
		inPanel: !!at?.closest(drawer),
		action: at?.dataset?.action || at?.dataset?.o55Le || '',
		row: row ? (row.querySelector('.pm51-row-label, .o55-le-name')?.textContent ?? row.querySelector('input')?.value ?? '').trim() : '',
	};
}, DRAWER);

const firstRowOf = (f, action) => f.evaluate(([drawer, a]) => document.querySelector(`${drawer} [data-action="${a}"]`)?.closest('.pm51-row')?.querySelector('.pm51-row-label')?.textContent.trim() || '', [DRAWER, action]);

async function mirrorsDrawer(f) {
	await go(f, 'code', 'code-reference');
	await f.evaluate(() => [...document.querySelectorAll('[data-continuous-workspace-body="code-reference"] button[data-action="run-setting-action"]')]
		.find((el) => /mirrors|registries/i.test(el.closest('.setting-row')?.textContent || '')).click());
	await f.waitForSelector(`${DRAWER}.is-open input.o55-flow-in`, { timeout: 8000 });
	await frames(f);
}

async function setupFieldsDrawer(f) {
	await go(f, 'code', 'code-reference');
	await f.evaluate(() => window.PM12_KIMI.dispatchAction('pm51-o55-template-fields', document.body));
	await f.waitForSelector(`${DRAWER}.is-open .o55-tf-name`, { timeout: 8000 });
	await frames(f);
}

async function addField(f, name) {
	await f.locator(`${DRAWER} .o55-tf-name`).fill(name);
	await press(f, `${DRAWER} [data-action="pm51-o55-template-add"]`);
}

function installChanges() {
	const rows = window.settingsOpeners;
	let pending;
	const snapshot = host => {
		if (!host) return null;
		const states = [...host.querySelectorAll('[aria-checked],[aria-pressed],select,input[type=checkbox],input[type=radio]')]
			.map(el => el.getAttribute('aria-checked') ?? el.getAttribute('aria-pressed') ?? (el.tagName === 'SELECT' ? el.value : el.checked));
		const content = host.matches('.drawer-wrap') ? host.querySelectorAll('.pm51-panel-head,.pm51-panel-body,.o55g-head,.o55g-layer') : [host];
		return JSON.stringify([[...content].map(el => el.textContent.replace(/\s+/g, ' ').trim()), states]);
	};
	const pageBody = page => document.querySelector(`[data-continuous-workspace-body="${CSS.escape(page.ws)}"]`);
	const top = () => window.PMLayers.top()?.el;
	const edit = el => {
		if (el.tagName === 'SELECT') {
			const option = [...el.options].find(o => o.value && o.value !== el.value && !o.disabled && o.dataset.disabled !== '1');
			if (!option) return false;
			el.value = option.value;
		} else if (el.matches('textarea,input[type=text],input[type=search],input[type=number],input:not([type])') &&
			!el.readOnly && !el.matches('[data-secret]')) {
			el.focus();
			if (el.type === 'number' && el.step !== 'any') {
				const previous = el.value;
				el.stepUp();
				if (el.value === previous) el.stepDown();
			} else if (el.type === 'number') el.value = String(Number(el.value) + 1);
			else el.value += 'a';
			el.dispatchEvent(new Event('input', { bubbles: true }));
		} else return false;
		el.dispatchEvent(new Event('change', { bubbles: true }));
		el.blur();
		return true;
	};
	const press = rows.press;
	rows.press = (page, nested, key) => {
		pending = null;
		const node = rows.resolve(page, nested, key);
		if (!node) return false;
		const panel = top();
		if (nested && panel) {
			const field = node.closest('.pm51-dd')?.querySelector('select') || node;
			const action = field.dataset.action || (field.hasAttribute('data-callback') ? 'callback' : field.tagName);
			pending = { page, panel, action, saves: rows.revision() };
			if (edit(field)) return true;
		}
		return press(page, nested, key);
	};
	window.savedChange = () => {
		const before = pending;
		pending = null;
		if (!before || before.saves === rows.revision()) return null;
		const { page, panel, action } = before;
		const shown = snapshot(pageBody(page));
		const open = panel === top() && panel.isConnected;
		return { action, shown, panel: open ? snapshot(panel) : null };
	};
	window.panelSnapshot = () => snapshot(top());
	window.pageSnapshot = page => snapshot(pageBody(page));
}

async function verifyChange(f, page, path, key, tools, changed) {
	if (!path.length) return [];
	const saved = await f.evaluate(() => window.savedChange());
	if (!saved) return [];
	const { replay, unwind, current, next } = tools;
	changed.add(saved.action);
	const faults = [];
	const label = [page.ws, page.tab, key].join(' ');
	const entering = next.layers > current.layers || next.layers === current.layers && next.root !== current.root;
	if (!entering) await unwind(0);
	const pageNow = await f.evaluate(p => window.pageSnapshot(p), page);
	if (pageNow !== null) {
		await f.evaluate(ws => window.PM51.refresh(ws, { swap: false }), page.ws);
		await frames(f);
		const drawn = await f.evaluate(p => window.pageSnapshot(p), page);
		if (pageNow !== drawn) faults.push(label + ' closing left a stale page');
		if (saved.shown !== null && saved.shown !== drawn) faults.push(label + ' page behind the panel was stale');
	}
	if (saved.panel !== null && !entering) {
		if (!await replay(path, false)) faults.push(label + ' could not reopen the saved surface');
		else if (await f.evaluate(() => window.panelSnapshot()) !== saved.panel) faults.push(label + ' the same surface showed different answers when reopened');
	}
	return faults;
}

async function pressBackdrop(t, f, target) {
	await frames(f);
	const hit = await target.evaluate(el => {
		const rect = el.getBoundingClientRect();
		const at = document.elementFromPoint(rect.left + 20, rect.top + 200);
		return { pressed: at === el, top: at?.outerHTML.slice(0, 220), bounds: rect.toJSON() };
	});
	if (!hit.pressed) throw new Error('Backdrop is covered at the press ' + JSON.stringify(hit));
	const box = await target.boundingBox();
	await t.page.mouse.click(box.x + 20, box.y + 200);
}

async function deviceAccess(t) {
	const f = await openSettings(t);
	await go(f, 'system', 'servers', 'devices');
	const body = '[data-continuous-workspace-body="servers"]';
	const ways = {
		Escape: () => t.page.keyboard.press('Escape'),
		Close: () => f.locator(`${DRAWER} .pm51-panel-foot [data-action="close-overlay"]`).last().click(),
		X: () => f.locator(`${DRAWER} .pm51-panel-close`).last().click(),
		Backdrop: () => pressBackdrop(t, f, f.locator(DRAWER).last()),
		Done: () => f.locator(`${DRAWER} .pm51-panel-foot .btn.primary`).last().click(),
	};
	for (const [way, dismiss] of Object.entries(ways)) {
		await f.locator(`${body} [data-action="pm51-servers-device"]`).first().click();
		const device = await f.locator(`${DRAWER} .pm51-panel-title`).first().innerText();
		const access = f.locator(`${DRAWER} [data-action="pm51-servers-device-access"]`).first();
		await access.click();
		const role = await f.locator(`${DRAWER} select[data-action="pm51-servers-device-trust"]`).evaluate(el => {
			const next = el.value === 'Owner' ? 'Member' : 'Owner';
			el.value = next;
			el.dispatchEvent(new Event('change', { bubbles: true }));
			return next;
		});
		const eye = await f.locator(`${DRAWER} .pm51-hero-eyebrow`).last().textContent();
		const rights = await f.locator(`${DRAWER} .pm51-kv`).last().textContent();
		await t.check(way + ' the role and access agree', eye.trim() === role + ' role' && (role === 'Owner' ? /Change servers\s*Yes/ : /Change servers\s*No/).test(rights));
		await dismiss();
		await access.waitFor({ state: 'visible' });
		const parent = await f.locator(`${DRAWER} .pm51-hero-facts dd`).first().textContent();
		const shown = await f.evaluate(([where, name]) => [...document.querySelectorAll(where + ' .pm51-kv-row [data-pm-name]')]
			.find(el => el.textContent.trim() === name)?.nextElementSibling?.textContent?.trim(), [body, device]);
		await t.check(way + ' the returned panel and device row both match', parent.trim() === role && shown === role, JSON.stringify({ device, role, parent, shown }));
		await closeAll(t, f);
	}
}

async function closeAll(t, f) {
	for (let i = 0; i < 5; i++) {
		const open = await layers(f);
		if (!open.drawers && !open.dialogs && !open.menu && !open.picker && !open.search) return;
		await key(t, f, 'Escape');
	}
}

export const tests = {
	'search over a panel is the top layer: Escape closes it and the panel keeps its text': async (t) => {
		const f = await openSettings(t);
		await mirrorsDrawer(f);
		const field = f.locator(`${DRAWER} input.o55-flow-in`).first();
		await field.fill('my mirror address');
		await t.page.keyboard.press('Control+k');
		await t.page.keyboard.type('sound');
		await frames(f);
		const over = await layers(f);
		await key(t, f, 'Escape');
		const after = await layers(f);
		await t.check('one Escape closes the search and leaves the panel', over.search && over.drawers === 1 && !after.search && after.drawers === 1, JSON.stringify({ over, after }));
		await t.check('the text under the search is still there and focus is back in the panel', (await field.inputValue()) === 'my mirror address' && (await focused(f)).inPanel);
		await key(t, f, 'Escape');
		await t.check('the next Escape closes the panel', (await layers(f)).drawers === 0);
	},
	'a question over two panels leaves both, and leaving Settings leaves no picker or menu': async (t) => {
		const f = await openSettings(t);
		await go(f, 'general', 'notifications', 'events');
		await press(f, '[data-continuous-workspace-body="notifications"] [data-action="pm51-notifications-add-event"]');
		const copy = reject => f.evaluate(async blocked => {
			const clipboard = Object.getOwnPropertyDescriptor(navigator, 'clipboard');
			const policy = Object.getOwnPropertyDescriptor(document, 'permissionsPolicy');
			let calls = 0;
			try {
				Object.defineProperty(document, 'permissionsPolicy', { configurable: true, value: { allowsFeature: () => true } });
				Object.defineProperty(navigator, 'clipboard', { configurable: true, value: {
					async writeText() {
						calls++;
						if (blocked) throw new DOMException('Denied', 'NotAllowedError');
					}
				} });
				return { copied: await window.PM51.copyOut('hello', 'Token', 'Token'), calls };
			} finally {
				if (clipboard) Object.defineProperty(navigator, 'clipboard', clipboard); else delete navigator.clipboard;
				if (policy) Object.defineProperty(document, 'permissionsPolicy', policy); else delete document.permissionsPolicy;
			}
		}, reject);
		const allowed = await copy(false);
		await t.check('A successful copy leaves one panel', allowed.calls === 1 && allowed.copied && (await layers(f)).drawers === 1);
		const denied = await copy(true);
		await f.locator(`${DRAWER}.is-open [data-doctor-copybox]`).waitFor({ state: 'visible' });
		await t.check('A rejected write opens the manual copy panel', denied.calls === 1 && !denied.copied && (await layers(f)).drawers === 2);
		await f.evaluate(() => window.PM51.confirm('Go on?', 'A question over two panels.', 'OK', () => {}, false));
		await frames(f);
		const stacked = await layers(f);
		await key(t, f, 'Escape');
		const after = await layers(f);
		await t.check('both panels stay under the question and after it', stacked.dialogs === 1 && stacked.drawers === 2 && after.dialogs === 0 && after.drawers === 2, JSON.stringify({ stacked, after }));
		await closeAll(t, f);
		await go(f, 'general', 'app-input');
		await press(f, '[data-continuous-workspace-body="app-input"] [data-action="setting-details"]:visible');
		await press(f, '.detail-inspector .o55-pick-trigger');
		const open = await layers(f);
		await key(t, f, 'Escape');
		const escaped = await layers(f);
		await t.check('Escape closes the picker and leaves Details', open.picker && !escaped.picker && escaped.details, JSON.stringify({ open, escaped }));
		await press(f, '.detail-inspector .o55-pick-trigger');
		await f.evaluate(() => window.PM_PAGES.go('dashboard'));
		await frames(f);
		await t.check('leaving Settings leaves no picker behind', !(await layers(f)).picker);
	},
	'removing or moving a row keeps focus in the panel and follows the row': async (t) => {
		const f = await openSettings(t);
		await go(f, 'ai', 'web');
		await press(f, '[data-continuous-workspace-body="web"] [data-action="pm51-web-fallbacks"]');
		const moved = await firstRowOf(f, 'pm51-web-fb-move');
		await f.locator(`${DRAWER} [data-action="pm51-web-fb-move"][data-dir="1"]`).first().focus();
		await key(t, f, 'Enter');
		const afterMove = await focused(f);
		await t.check('focus follows the row that moved down', afterMove.inPanel && afterMove.row === moved, JSON.stringify({ moved, afterMove }));
		await f.locator(`${DRAWER} [data-action="pm51-web-fb-remove"]`).first().focus();
		await key(t, f, 'Enter');
		const afterRemove = await focused(f);
		await t.check('after Remove, focus is on the next Remove', afterRemove.inPanel && afterRemove.action === 'pm51-web-fb-remove', JSON.stringify(afterRemove));
		await closeAll(t, f);
		await setupFieldsDrawer(f);
		await addField(f, 'Web UI');
		await t.check('Add field empties its fields', (await f.locator(`${DRAWER} .o55-tf-name`).inputValue()) === '');
		await f.locator(`${DRAWER} .o55-tf-name`).fill('Half typed');
		await f.locator(`${DRAWER} [data-action="pm51-o55-template-remove"]`).first().focus();
		await key(t, f, 'Enter');
		await t.check('a redraw keeps what is typed in a field that saves nothing', (await f.locator(`${DRAWER} .o55-tf-name`).inputValue()) === 'Half typed');
		await t.check('after removing a setup field, focus is still in the panel', (await focused(f)).inPanel);
	},
	'a page redraw keeps the typed Personas question and Select all keeps focus': async (t) => {
		const f = await openSettings(t);
		await go(f, 'memory', 'personas');
		const body = '[data-continuous-workspace-body="personas"]';
		await press(f, `${body} details.pm51-advanced > summary`);
		const question = f.locator(`${body} .pm51-personas-question`).first();
		await question.fill('Refactor auth module');
		await question.blur();
		await t.check('The question has lost focus before the draw', await question.evaluate(el => el !== document.activeElement));
		await f.evaluate(() => window.PM51.refresh('personas'));
		await frames(f);
		await t.check('the question is still there', (await question.inputValue()) === 'Refactor auth module');
		await go(f, 'system', 'settings-transfer');
		await press(f, '[data-continuous-workspace-body="settings-transfer"] [data-action="pm51-transfer-start"][data-mode="copy"]');
		const all = f.locator('.o55g-win [data-action="pm51-transfer-w-all"]');
		await press(f, '.o55g-win [data-action="pm51-transfer-w-source"]');
		for (let i = 0; i < 3 && !(await all.count()); i++) await press(f, '.o55g-win .o55g-foot .o55g-primary');
		await all.focus();
		await key(t, f, 'Enter');
		await t.check('focus stays on the button that selects all', (await focused(f)).action === 'pm51-transfer-w-all', JSON.stringify(await focused(f)));
	},
	'removing a model nickname keeps the one being typed, and Add empties the line': async (t) => {
		const f = await openSettings(t);
		await f.evaluate(() => window.PM51.revealSetting('ai.models.model-alias'));
		await f.waitForSelector('.o55-nick .o55-nick-input', { timeout: 15000 });
		await frames(f);
		const choose = () => f.evaluate(() => {
			const select = document.querySelector('.o55-nick-add select');
			select.value = [...select.options].find((o) => o.value).value;
			select.dispatchEvent(new Event('change', { bubbles: true }));
			return select.value;
		});
		const line = () => f.evaluate(() => ({ typed: document.querySelector('.o55-nick-input').value, model: document.querySelector('.o55-nick-add select').value, mine: document.querySelectorAll('.o55-nick-line:not(.is-builtin)').length }));
		await f.locator('.o55-nick-input').fill('quick one');
		await choose();
		await press(f, '[data-action="pm51-nick-add"]');
		const added = await line();
		await t.check('Add saves the line and empties its fields', added.mine === 1 && added.typed === '' && added.model === '', JSON.stringify(added));
		await press(f, '[data-action="pm51-nick-add"]');
		await f.locator('.o55-nick-input').fill('second one');
		await press(f, '[data-action="pm51-nick-add"]');
		const refused = await line();
		await t.check('a line with no model is refused and keeps what is typed', refused.mine === 1 && refused.typed === 'second one', JSON.stringify(refused));
		const model = await choose();
		await press(f, '[data-action="pm51-nick-remove"]');
		const after = await line();
		await t.check('removing a saved line keeps the typed nickname and the chosen model', after.mine === 0 && after.typed === 'second one' && after.model === model, JSON.stringify(after));
	},
	'one Escape closes the Pip editor over the memory sheet and leaves the sheet': async (t) => {
		await t.viewport(1440, 900);
		const f = await t.app.open({ sandbox: t.app.sandboxed(false), settleMs: 900 });
		await f.locator('#tab-dashboard').click();
		await f.waitForFunction(() => !!document.querySelector('#pmRoot .chat-header'), null, { timeout: 30000 });
		await frames(f);
		const state = () => f.evaluate(() => ({ sheet: window.PM7_MEMORY.isOpen(), editor: !!document.querySelector('.pipe-pop') }));
		await f.evaluate(() => { window.PM7_MEMORY.openSheet(); window.PM_PIP_EDITOR.popup(); });
		await frames(f);
		const both = await state();
		await key(t, f, 'Escape');
		const first = await state();
		await t.check('the first Escape closes only the editor', both.sheet && both.editor && first.sheet && !first.editor, JSON.stringify({ both, first }));
		await key(t, f, 'Escape');
		const released = await f.evaluate(() => {
			const layer = document.querySelector('.pm7-mem-layer');
			return !layer.classList.contains('is-open') && !window.PMLayers.get(layer);
		});
		await t.check('The second press releases the sheet before its exit ends', released);
		await f.locator('.pm7-mem-layer[hidden]').waitFor({ state: 'attached' });
		const second = await state();
		await t.check('the next Escape closes the sheet', !second.sheet && !await f.evaluate(() => window.PM7_MEMORY.observingChat()), JSON.stringify(second));
	},
	'choosing Nothing more shows the delay the agent now has': async (t) => {
		const f = await openSettings(t);
		await go(f, 'general', 'notifications', 'events');
		await f.evaluate(() => document.querySelector('[data-continuous-workspace-body="notifications"] [data-action="pm51-notifications-add-agent"]').click());
		await f.waitForSelector(`${DRAWER}.is-open select[data-part="after"]`, { state: 'attached', timeout: 8000 });
		await frames(f);
		const delay = () => f.evaluate((d) => {
			const after = document.querySelector(`${d} select[data-part="after"]`);
			return { after: after.value, shown: after.closest('.pm51-dd')?.querySelector('.pm51-dd-value')?.textContent.trim(), id: after.dataset.id };
		}, DRAWER);
		const choose = async (part, value) => {
			await f.evaluate(([d, p, v]) => {
				const select = document.querySelector(`${d} select[data-part="${p}"]`);
				select.value = v;
				select.dispatchEvent(new Event('change', { bubbles: true }));
			}, [DRAWER, part, value]);
			await frames(f);
		};
		await choose('to', 'repeat');
		await choose('after', '5 minutes');
		await choose('to', 'none');
		const panel = await delay();
		await closeAll(t, f);
		await go(f, 'general', 'notifications', 'events');
		await f.evaluate((id) => document.querySelector(`[data-continuous-workspace-body="notifications"] [data-action="pm51-notifications-group"][data-id="${id}"]`).click(), panel.id);
		await frames(f);
		const again = await delay();
		await t.check('the open panel shows what opening it again shows', panel.after === again.after && panel.shown === again.shown, JSON.stringify({ panel, again }));
	},
	'closing Details by any way gives the keyboard back to the row that opened it': async (t) => {
		const f = await openSettings(t);
		await t.viewport(900, 900);
		await go(f, 'general', 'app-input');
		const rows = await f.evaluate(() => [...document.querySelectorAll('[data-continuous-workspace-body="app-input"] .details-btn')].filter((el) => el.offsetParent).map((el) => el.dataset.setting));
		const button = (id) => `[data-continuous-workspace-body="app-input"] .details-btn[data-setting="${id}"]`;
		const open = async (id) => { await press(f, button(id)); };
		const at = () => f.evaluate(() => {
			const el = document.activeElement;
			return { setting: el?.dataset?.setting || '', row: el?.matches('.details-btn') || false, inDetails: !!el?.closest('.detail-inspector'), body: el === document.body, action: el?.dataset?.action || '', value: el?.dataset?.value || '', open: !!document.querySelector('#pm-settings-root .detail-inspector.is-open') };
		});
		let id = '';
		for (const row of rows.filter((name) => !name.startsWith('general.visual.'))) {
			await open(row);
			if (await f.locator('.detail-inspector .o55-insp-choice[aria-checked="false"]').count()) { id = row; break; }
			await press(f, '.detail-inspector [data-action="close-details"]');
		}
		await t.check('a setting with choices in Details is on the page', !!id, rows.join(' '));
		const choice = f.locator('.detail-inspector .o55-insp-choice[aria-checked="false"]').first();
		await choice.scrollIntoViewIfNeeded();
		await choice.click();
		await frames(f);
		const chosen = await at();
		await t.check('a choice in Details keeps the keyboard on that choice', chosen.open && chosen.inDetails && chosen.action !== 'close-details', JSON.stringify(chosen));
		const back = f.locator('.detail-inspector [data-action="reset-setting"]').first();
		await back.scrollIntoViewIfNeeded();
		await back.click();
		await frames(f);
		const reset = await at();
		await t.check('"Go back to the default" keeps the keyboard in Details', reset.open && reset.inDetails && !reset.body, JSON.stringify(reset));
		await press(f, '.detail-inspector [data-action="close-details"]');
		const closed = await at();
		await t.check('the close button gives the keyboard back to the row', !closed.open && closed.row && closed.setting === id, JSON.stringify(closed));
		await open(id);
		const scrim = f.locator('#pm-settings-root .detail-scrim');
		await t.check('Details lies over the page at this width', await scrim.isVisible());
		await pressBackdrop(t, f, scrim);
		await frames(f);
		const pressedBeside = await at();
		await t.check('a press on the backdrop gives the keyboard back to the row', !pressedBeside.open && pressedBeside.row && pressedBeside.setting === id, JSON.stringify(pressedBeside));
		await open(id);
		await key(t, f, 'Escape');
		const escaped = await at();
		await t.check('Escape gives the keyboard back to the row', !escaped.open && escaped.row && escaped.setting === id, JSON.stringify(escaped));
		await t.viewport(1440, 900);
		await frames(f);
		const other = rows.find((row) => row !== id && !row.startsWith('general.visual.'));
		await open(id);
		await f.evaluate((selector) => { const next = document.querySelector(selector); next.focus(); next.click(); }, button(other));
		await frames(f);
		await press(f, '.detail-inspector [data-action="close-details"]');
		const movedOn = await at();
		await t.check("a press on another row's Details moves on to that row", movedOn.row && movedOn.setting === other, JSON.stringify(movedOn));
		await open(id);
		await f.evaluate(() => [...document.querySelectorAll('[data-continuous-workspace-body="app-input"] .setting-row [role="switch"]')].find((el) => el.offsetParent).focus());
		const elsewhere = await at();
		await key(t, f, 'Escape');
		const kept = await at();
		await t.check('Details closing does not take the keyboard from someone working elsewhere', !kept.open && !elsewhere.row && !kept.row && !kept.body && kept.action === elsewhere.action && kept.setting === elsewhere.setting, JSON.stringify({ elsewhere, kept }));
	},
	'Device access updates the panel and the row after every way of closing'(t) {
		return deviceAccess(t);
	},
	'every saved change made in a panel shows on the page behind and in the panel when it is opened again': async (t) => {
		const f = await openSettings(t);
		await f.evaluate(installPressProbe);
		await f.evaluate(controls);
		await f.evaluate(installChanges);
		const wanted = t.args.pages && String(t.args.pages).split(',');
		const pages = (await listPages(f, wanted)).filter(page => page.ws);
		const changed = new Set();
		await t.check('The requested workspaces were reached', !!pages.length && (!wanted || wanted.every(ws => pages.some(page => page.ws === ws))));
		for (const page of pages) {
			const report = await walkOpeners(t, f, page, (frame, scope, path, key, tools) => verifyChange(frame, scope, path, key, tools, changed));
			const name = [page.domain, page.ws, page.tab].filter(Boolean).join('/');
			t.log(name + ' pressed ' + report.pressed + ', opened ' + report.opened);
			await t.check(name + ' no saved change is left unshown', report.pressed > 0 && !report.faults.length, JSON.stringify(report.faults.slice(0, 5)));
		}
		const expected = [['history', 'pm51-history-artifact-keep'], ['web', 'pm51-web-fb-remove'], ['notifications', 'pm51-notifications-event-toggle']];
		const missing = expected.filter(([ws, action]) => (!wanted || wanted.includes(ws)) && !changed.has(action));
		await t.check('The walk reaches the changes the panels are known to make', !missing.length, JSON.stringify({ missing, changed: [...changed] }));
	},
};
