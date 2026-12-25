const frames = (f, ms = 80) => f.evaluate((ms) => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(done, ms)))), ms);

const DRAWER = '.drawer-wrap:not([data-closing])';

async function openSettings(t) {
	await t.viewport(1440, 900);
	const f = await t.app.open({ sandbox: t.app.sandboxed(false), settleMs: 900 });
	await f.locator('#tab-settings').click();
	await f.waitForSelector('#pm-settings-root .domain-link[data-domain]', { timeout: 15000 });
	await frames(f, 300);
	return f;
}

async function go(f, domain, ws, tab) {
	await f.evaluate(([d, w]) => {
		if (!document.querySelector('#panel-settings.active')) document.getElementById('tab-settings').click();
		window.PM51.go(d, w);
	}, [domain, ws]);
	await f.waitForSelector(`[data-continuous-workspace-body="${ws}"][data-workspace-mounted="true"]`, { timeout: 15000 });
	await frames(f, 200);
	if (tab) {
		await f.evaluate(([w, id]) => { window.PM51.setTab(w, id); window.PM51.refresh(w, { swap: false }); }, [ws, tab]);
		await frames(f, 350);
	}
}

async function press(f, selector) {
	await f.locator(selector).first().click();
	await frames(f, 420);
}

async function key(t, f, name) {
	await t.page.keyboard.press(name);
	await frames(f, 420);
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
	await frames(f, 350);
}

async function setupFieldsDrawer(f) {
	await go(f, 'code', 'toolchain', 'containers');
	await f.evaluate(() => window.PM12_KIMI.dispatchAction('pm51-o55-template-fields', document.body));
	await f.waitForSelector(`${DRAWER}.is-open .o55-tf-name`, { timeout: 8000 });
	await frames(f, 350);
}

async function addField(f, name) {
	await f.locator(`${DRAWER} .o55-tf-name`).fill(name);
	await press(f, `${DRAWER} [data-action="pm51-o55-template-add"]`);
}

const snapshot = (f, selector) => f.evaluate((s) => {
	const el = document.querySelector(s);
	if (!el) return null;
	const states = [...el.querySelectorAll('[aria-checked], [aria-pressed]')].map((n) => n.getAttribute('aria-checked') ?? n.getAttribute('aria-pressed'));
	const parts = el.matches('.drawer-wrap') ? [...el.querySelectorAll('.pm51-panel-head, .pm51-panel-body')] : [el];
	return `${parts.map((p) => p.textContent).join(' ').replace(/\s+/g, ' ').trim()} [${states.join()}]`;
}, selector);

const openerKeys = (f, ws) => f.evaluate((w) => [...document.querySelectorAll(`[data-continuous-workspace-body="${w}"] [data-action]`)]
	.filter((el) => el.offsetParent && !el.matches('input, select, textarea, [role="switch"], [role="radio"], [role="tab"], [aria-haspopup], [aria-disabled="true"], .manager-tab'))
	.map((el) => ({ action: el.dataset.action, selector: `[data-continuous-workspace-body="${w}"] ${['action', 'id', 'setting', 'route', 'kind'].filter((k) => el.dataset[k] != null).map((k) => `[data-${k}="${CSS.escape(el.dataset[k])}"]`).join('')}` }))
	.filter((o, i, all) => all.findIndex((x) => x.action === o.action) === i), ws);

const changers = (f) => f.evaluate((drawer) => {
	const panel = [...document.querySelectorAll(drawer)].pop();
	if (!panel || panel.querySelector('.o55g-win')) return [];
	return [...panel.querySelectorAll('.pm51-panel-body [data-action]')]
		.filter((el) => el.matches('select, [role="switch"], [role="radio"]:not([aria-checked="true"]), [aria-pressed="false"]') || /-(remove|toggle|move)$/.test(el.dataset.action))
		.filter((el) => el.getAttribute('aria-disabled') !== 'true')
		.map((el) => ({ action: el.dataset.action, at: [...panel.querySelectorAll(`[data-action="${el.dataset.action}"]`)].indexOf(el) }));
}, DRAWER);

const change = (f, action, at) => f.evaluate(([drawer, a, i]) => {
	const el = [...document.querySelectorAll(drawer)].pop().querySelectorAll(`[data-action="${a}"]`)[i];
	if (el.tagName !== 'SELECT') { el.click(); return; }
	const other = [...el.options].find((o) => o.value && o.value !== el.value && !o.disabled && o.dataset.disabled !== '1');
	if (!other) return;
	el.value = other.value;
	el.dispatchEvent(new Event('change', { bubbles: true }));
}, [DRAWER, action, at]);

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
		await frames(f, 300);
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
		await f.evaluate(() => window.PM51.copyOut('hello', 'Token', 'Token'));
		await frames(f, 350);
		await f.evaluate(() => window.PM51.confirm('Go on?', 'A question over two panels.', 'OK', () => {}, false));
		await frames(f, 350);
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
		await frames(f, 450);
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
		await f.evaluate(() => window.PM51.refresh('personas'));
		await frames(f, 350);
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
		await frames(f, 500);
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
		await frames(f, 600);
		const state = () => f.evaluate(() => ({ sheet: window.PM7_MEMORY.isOpen(), editor: !!document.querySelector('.pipe-pop') }));
		await f.evaluate(() => { window.PM7_MEMORY.openSheet(); window.PM_PIP_EDITOR.popup(); });
		await frames(f, 420);
		const both = await state();
		await key(t, f, 'Escape');
		const first = await state();
		await t.check('the first Escape closes only the editor', both.sheet && both.editor && first.sheet && !first.editor, JSON.stringify({ both, first }));
		await key(t, f, 'Escape');
		const second = await state();
		await t.check('the next Escape closes the sheet', !second.sheet, JSON.stringify(second));
	},
	'choosing Nothing more shows the delay the agent now has': async (t) => {
		const f = await openSettings(t);
		await go(f, 'general', 'notifications', 'events');
		await f.evaluate(() => document.querySelector('[data-continuous-workspace-body="notifications"] [data-action="pm51-notifications-add-agent"]').click());
		await f.waitForSelector(`${DRAWER}.is-open select[data-part="after"]`, { state: 'attached', timeout: 8000 });
		await frames(f, 420);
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
			await frames(f, 420);
		};
		await choose('to', 'repeat');
		await choose('after', '5 minutes');
		await choose('to', 'none');
		const panel = await delay();
		await closeAll(t, f);
		await go(f, 'general', 'notifications', 'events');
		await f.evaluate((id) => document.querySelector(`[data-continuous-workspace-body="notifications"] [data-action="pm51-notifications-group"][data-id="${id}"]`).click(), panel.id);
		await frames(f, 420);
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
		await frames(f, 500);
		const chosen = await at();
		await t.check('a choice in Details keeps the keyboard on that choice', chosen.open && chosen.inDetails && chosen.action !== 'close-details', JSON.stringify(chosen));
		const back = f.locator('.detail-inspector [data-action="reset-setting"]').first();
		await back.scrollIntoViewIfNeeded();
		await back.click();
		await frames(f, 500);
		const reset = await at();
		await t.check('"Go back to the default" keeps the keyboard in Details', reset.open && reset.inDetails && !reset.body, JSON.stringify(reset));
		await press(f, '.detail-inspector [data-action="close-details"]');
		const closed = await at();
		await t.check('the close button gives the keyboard back to the row', !closed.open && closed.row && closed.setting === id, JSON.stringify(closed));
		await open(id);
		const scrim = f.locator('#pm-settings-root .detail-scrim');
		await t.check('Details lies over the page at this width', await scrim.isVisible());
		await scrim.click({ position: { x: 20, y: 200 } });
		await frames(f, 500);
		const pressedBeside = await at();
		await t.check('a press on the backdrop gives the keyboard back to the row', !pressedBeside.open && pressedBeside.row && pressedBeside.setting === id, JSON.stringify(pressedBeside));
		await open(id);
		await key(t, f, 'Escape');
		const escaped = await at();
		await t.check('Escape gives the keyboard back to the row', !escaped.open && escaped.row && escaped.setting === id, JSON.stringify(escaped));
		await t.viewport(1440, 900);
		await frames(f, 500);
		const other = rows.find((row) => row !== id && !row.startsWith('general.visual.'));
		await open(id);
		await f.evaluate((selector) => { const next = document.querySelector(selector); next.focus(); next.click(); }, button(other));
		await frames(f, 500);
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
	'every saved change made in a panel shows on the page behind and in the panel when it is opened again': async (t) => {
		const f = await openSettings(t);
		await f.evaluate(() => {
			const save = window.PM7_SETTINGS_TOME.save;
			window.pm7Saves = 0;
			window.PM7_SETTINGS_TOME.save = function () { window.pm7Saves++; return save.apply(this, arguments); };
		});
		const domains = await f.evaluate(() => [...new Set([...document.querySelectorAll('#pm-settings-root .domain-link[data-domain]')].map((el) => el.dataset.domain))]);
		const done = new Set();
		const openers = new Set();
		const stale = [];
		const unshown = (line) => { stale.push(line); t.log(`unshown: ${line}`); };
		for (const domain of domains) {
			await f.evaluate((d) => window.PM51.go(d, '__domain__'), domain);
			await frames(f, 200);
			const spaces = await f.evaluate(() => [...document.querySelectorAll('#pm-settings-root .workspace-tab[data-workspace]')].map((el) => el.dataset.workspace).filter((w) => w !== '__domain__'));
			for (const ws of spaces) {
				await go(f, domain, ws);
				const tabs = await f.evaluate((w) => [...document.querySelectorAll(`[data-continuous-workspace-body="${w}"] .manager-tab[data-tab]`)].map((el) => el.dataset.tab), ws);
				for (const tab of tabs.length ? tabs : ['']) {
					await go(f, domain, ws, tab);
					for (const opener of await openerKeys(f, ws)) {
						if (openers.has(opener.action)) continue;
						const reopen = async () => {
							await go(f, domain, ws, tab);
							const pressed = await f.evaluate((s) => { const at = document.querySelector(s); if (!at || !at.offsetParent) return false; at.click(); return true; }, opener.selector);
							if (!pressed) return false;
							await frames(f, 380);
							return (await layers(f)).drawers > 0;
						};
						if (!(await reopen())) { await closeAll(t, f); continue; }
						openers.add(opener.action);
						const first = await snapshot(f, DRAWER);
						await closeAll(t, f);
						const pageBefore = await snapshot(f, `[data-continuous-workspace-body="${ws}"]`);
						if (!(await reopen())) continue;
						const sameThing = first === (await snapshot(f, DRAWER)) && pageBefore === (await snapshot(f, `[data-continuous-workspace-body="${ws}"]`));
						if (!sameThing) t.log(`${opener.action} opens something new each time; only the page is compared for it`);
						for (const control of await changers(f)) {
							if (done.has(control.action)) continue;
							if (!(await layers(f)).drawers && !(await reopen())) break;
							if (!(await changers(f)).some((c) => c.action === control.action && c.at === control.at)) continue;
							if (sameThing) done.add(control.action);
							t.log(`change ${control.action} in ${ws}; stale so far: ${stale.length}`);
							const saves = await f.evaluate(() => window.pm7Saves);
							await change(f, control.action, control.at);
							await frames(f, 420);
							if ((await layers(f)).dialogs) {
								await f.evaluate(() => window.PM7_SETTINGS_TOME.portal().querySelector('.overlay .dialog-footer .btn:last-child').click());
								await frames(f, 420);
							}
							if (saves === (await f.evaluate(() => window.pm7Saves))) continue;
							const open = (await layers(f)).drawers > 0;
							const panel = open ? await snapshot(f, DRAWER) : null;
							await closeAll(t, f);
							await go(f, domain, ws, tab);
							const page = `[data-continuous-workspace-body="${ws}"]`;
							const shown = await snapshot(f, page);
							await f.evaluate((w) => window.PM51.refresh(w, { swap: false }), ws);
							await frames(f, 300);
							const drawn = await snapshot(f, page);
							if (shown !== drawn) unshown(`${control.action}: the page behind still showed the old answer`);
							if (sameThing && open && (await reopen())) {
								const again = await snapshot(f, DRAWER);
								if (again !== panel) {
									let at = 0;
									while (again[at] === panel[at]) at++;
									const from = Math.max(0, at - 40);
									unshown(`${control.action}: the panel showed "${panel.slice(from, at + 40)}", opened again "${again.slice(from, at + 40)}"`);
								}
							}
						}
						await closeAll(t, f);
					}
				}
			}
		}
		t.log(`changes walked (${done.size}): ${[...done].sort().join(' ')}`);
		await t.check('the walk reaches the changes the panels are known to make', ['pm51-history-artifact-keep', 'pm51-web-fb-remove', 'pm51-notifications-event-toggle'].every((a) => done.has(a)), [...done].join(' '));
		await t.check('no panel change is left unshown', stale.length === 0, stale.join(' | '));
	},
};
