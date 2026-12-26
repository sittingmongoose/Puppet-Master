import { frames, goPage } from '../helpers/settings-pages.mjs';

const drawer = '.drawer-wrap:not([data-closing])';
const wizard = drawer + ' .o55g-layer';
const action = id => '[data-action="pm51-' + id + '"]';

async function open(t) {
	await t.viewport(1440, 900);
	await t.emulate({ reducedMotion: 'reduce' });
	const f = await t.app.open({ sandbox: t.app.sandboxed(false) });
	await f.locator('#tab-settings').click();
	await f.locator('#panel-settings.active .domain-link').first().waitFor({ state: 'visible' });
	return f;
}

async function close(t, f, selector = drawer) {
	await t.page.keyboard.press('Escape');
	await f.locator(selector).first().waitFor({ state: 'hidden' });
}

export const tests = {
	async 'Closed questions and redrawn panels release their nodes'(t) {
		const f = await open(t);
		const cdp = await t.page.context().newCDPSession(f === t.page.mainFrame() ? t.page : f).catch(() => t.page.context().newCDPSession(t.page));
		try {
			const totals = await f.evaluate(() => {
				const kit = window.PM51, owner = window.PMLayers;
				const count = () => window.PM7_SETTINGS_TOME.portal().querySelectorAll('*').length;
				const before = count(), start = owner.list().length;
				window.closedSettingsNodes = [];
				for (let i = 0; i < 24; i++) {
					const panel = kit.panel({ title: 'Form', body: '', onPrimary: () => {} });
					const body = panel.querySelector('.pm51-panel-body');
					const draw = () => kit.redraw(body, kit.input('', { data: { draft: 'entry' } }) + kit.btn({ label: 'Inspect', callback: () => panel.isConnected }));
					draw();
					const field = body.querySelector('input');
					field.value = 'draft';
					field.dispatchEvent(new Event('input', { bubbles: true }));
					draw();
					if (body.querySelector('input') !== field || field.value !== 'draft') throw Error('The same form lost its draft');
					kit.confirm('Leave?', 'Review the form', 'Leave', () => {});
					const question = owner.top();
					if (!question.el.matches('.overlay') || !panel.inert) throw Error('Question missing or panel still live');
					const refs = [new WeakRef(panel), new WeakRef(question.el), new WeakRef(field)];
					owner.dismiss(question, false);
					owner.dismiss(owner.get(panel), false);
					const api = kit.wizard({ title: 'Request', steps: [{ label: 'Check', title: 'Review', render: () => kit.input('', { data: { draft: 'note' } }) }] });
					const current = owner.top();
					if (current.el._o55Wizard !== api) throw Error('The wizard is missing from the open layers');
					refs.push(new WeakRef(current.el), new WeakRef(api));
					window.closedSettingsNodes.push(refs);
					owner.dismiss(current, false);
					if (owner.list().length !== start || panel.inert) throw Error('The owner kept a closed layer or hold');
				}
				return { before, after: count() };
			});
			await frames(f);
			await f.evaluate(() => window.PM_HOVER_TAG_CONTROLLER.whenIdle());
			await cdp.send('HeapProfiler.collectGarbage');
			await cdp.send('HeapProfiler.collectGarbage');
			const retained = await f.evaluate(() => {
				const counts = [0, 0, 0, 0, 0];
				for (const group of window.closedSettingsNodes) group.forEach((ref, i) => { if (ref.deref()) counts[i]++; });
				delete window.closedSettingsNodes;
				return counts;
			});
			t.log('24 panel, question and wizard cycles ' + JSON.stringify({ ...totals, retained }));
			await t.check('The portal returns to its original node count', totals.before === totals.after, JSON.stringify(totals));
			await t.check('All closed panels, questions and draft fields are collectible', retained.slice(0, 3).every(n => n === 0), JSON.stringify(retained));
			await t.check('All wizard nodes and APIs are collectible without another change of look', retained[3] === 0 && retained[4] === 0, JSON.stringify(retained));
		} finally {
			await cdp.detach();
		}
	},
	async 'Closing live editors releases their subscriptions and panel pointers'(t) {
		const f = await open(t);
		const session = await t.page.context().newCDPSession(f === t.page.mainFrame() ? t.page : f).catch(() => t.page.context().newCDPSession(t.page));
		try {
			await f.evaluate(() => { window.closedEditors = []; });
			for (const [domain, ws, tab, name] of [
				['general', 'notifications', 'events', 'notifications-event'],
				['code', 'commands', 'commands', 'commands-open'],
			]) {
				await goPage(f, { domain, ws, tab });
				await f.evaluate(([workspace, selector]) => {
					const control = document.querySelector('[data-continuous-workspace-body="' + workspace + '"] ' + selector);
					if (!control) throw Error('Missing opener ' + selector);
					control.click();
					const layer = window.PMLayers.top();
					if (!layer?.el.matches('.drawer-wrap')) throw Error('No panel for ' + selector);
					window.closedEditors.push(new WeakRef(layer.el));
					window.PMLayers.dismiss(layer);
				}, [ws, action(name)]);
			}
			await f.evaluate(() => {
				for (let i = 0; i < 2; i++) {
					if (!window.PM_PIP_EDITOR.open()) throw Error('Pip did not open');
					const layer = window.PMLayers.top();
					if (!layer?.el.matches('.drawer-wrap')) throw Error('Pip panel missing');
					window.closedEditors.push(new WeakRef(layer.el));
					if (i) {
						layer.el.remove();
						const popup = window.PM_PIP_EDITOR.popup();
						window.closedEditors.push(new WeakRef(popup.root));
					} else window.PMLayers.dismiss(layer);
				}
			});
			await frames(f);
			const active = await f.evaluate(() => window.PMLayers.list().filter(layer => layer.el.matches('.drawer-wrap, .pipe-pop')).map(layer => layer.el.isConnected && layer.el.matches('.pipe-pop')));
			await t.check('Only the replacement survives a removal and mount in one turn', active.length === 1 && active[0], JSON.stringify(active));
			await close(t, f, '.pipe-pop');
			await frames(f);
			await f.evaluate(() => window.PM_HOVER_TAG_CONTROLLER.whenIdle());
			await session.send('HeapProfiler.collectGarbage');
			await session.send('HeapProfiler.collectGarbage');
			const held = await f.evaluate(() => {
				const live = window.closedEditors.map(ref => !!ref.deref());
				delete window.closedEditors;
				return live;
			});
			for (const [i, name] of ['Event', 'Command', 'Pip dismissed', 'Pip removed', 'Pip popup'].entries()) {
				await t.check(name + ' is no longer held', held[i] === false, JSON.stringify(held));
			}
		} finally {
			await session.detach();
		}
	},
	async 'A cleared event description can be entered again in the open header'(t) {
		const f = await open(t);
		await goPage(f, { domain: 'general', ws: 'notifications', tab: 'events' });
		const body = '[data-continuous-workspace-body="notifications"] ';
		await f.locator(body + action('notifications-add-event')).first().click();
		await f.locator(drawer + ' ' + action('notifications-add-custom')).click();
		await f.locator('.overlay input[name="name"]').fill('Nightly sync');
		await f.locator('.overlay .dialog-footer button[type="submit"]').click();
		const openEvent = f.locator(body + '.pm51-event-row').filter({ hasText: 'Nightly sync' }).locator(action('notifications-event'));
		await openEvent.click();
		const desc = f.locator(drawer + ' ' + action('notifications-event-desc'));
		const header = f.locator(drawer + ' .pm51-hero-summary');
		await desc.fill('First description');
		await t.check('A populated summary follows its input', await header.count() === 1 && await header.textContent() === 'First description');
		await desc.fill('');
		await close(t, f);
		await openEvent.click();
		await t.check('An empty description has no summary', !await header.count());
		await desc.fill('Two ');
		await t.page.keyboard.type('words');
		await t.check('A new summary appears without trimming the live edit', await desc.inputValue() === 'Two words' && await header.count() === 1 && await header.textContent() === 'Two words');
		await close(t, f);
		await openEvent.click();
		await t.check('The same description is saved on reopening', await desc.inputValue() === 'Two words' && await header.textContent() === 'Two words');
	},
	async 'A setting row gives the keyboard to a surviving peer when a control disappears'(t) {
		const f = await open(t);
		const kept = await f.evaluate(async () => {
			const kit = window.PM51;
			const controls = ['one', 'two'].map(id => '<button data-action="remove" data-id="' + id + '">Remove</button>');
			const wrap = kit.panel({ title: 'Rows', body: '<div class="setting-row" data-all-setting-index="2">' + controls.join('') + '</div>' });
			await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
			const row = wrap.querySelector('.setting-row');
			const [first, second] = row.querySelectorAll('button');
			first.focus();
			if (document.activeElement !== first) throw Error('Could not focus the first item');
			const next = document.createElement('div');
			next.className = row.className;
			next.innerHTML = controls[1];
			kit.swapRow(row, next);
			const moved = document.activeElement === second;
			kit.swapRow(row, next.cloneNode(true));
			return { moved, same: document.activeElement === second, index: row.dataset.allSettingIndex };
		});
		await t.check('Row removal moves to the next item and another redraw preserves it', kept.moved && kept.same && kept.index === '2', JSON.stringify(kept));
	},
	async 'A named draft survives blur, replacement and composition, a secret never leaves its field'(t) {
		const f = await open(t);
		await goPage(f, { domain: 'code', ws: 'code-reference' });
		const setup = async () => {
			await f.evaluate(() => window.PM12_KIMI.dispatchAction('pm51-o55-template-fields', document.body));
			await f.locator(drawer + '.is-open .o55-tf-name').waitFor({ state: 'visible' });
		};
		await setup();
		const input = f.locator(drawer + ' .o55-tf-name');
		await input.fill('Pending field');
		await input.blur();
		const after = await input.evaluate(field => {
			const host = field.parentElement;
			const html = host.innerHTML;
			window.PM51.redraw(host, '');
			window.PM51.redraw(host, html);
			const next = host.querySelector('input');
			const blurred = next.value;
			next.focus();
			next.setSelectionRange(1, 7, 'backward');
			next.dispatchEvent(new CompositionEvent('compositionstart', { bubbles: true }));
			next.closest('.drawer-wrap')._o55Paint();
			const kept = document.activeElement === next && next.value === blurred;
			const selection = [next.selectionStart, next.selectionEnd, next.selectionDirection];
			next.dispatchEvent(new CompositionEvent('compositionend', { bubbles: true }));
			return { blurred, kept, selection };
		});
		await t.check('A replacement reads the named draft after blur', after.blurred === 'Pending field', JSON.stringify(after));
		await t.check('The composing node and selection stay put', after.kept && after.selection.join() === '1,7,backward', JSON.stringify(after));
		await close(t, f);
		await setup();
		await t.check('A fresh panel has no former draft', await input.inputValue() === '');
		await close(t, f);
		const secret = await f.evaluate(() => {
			const kit = window.PM51;
			const text = kit.input('', { type: 'password', label: 'API key' });
			const wrap = kit.panel({ title: 'Sign in', body: text });
			const body = wrap.querySelector('.pm51-panel-body');
			const field = body.querySelector('input');
			const unnamed = !field.hasAttribute('data-draft');
			const original = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
			let reads = 0, writes = 0;
			original.set.call(field, 'x');
			Object.defineProperty(field, 'value', {
				get() { reads++; return original.get.call(field); },
				set(value) { writes++; original.set.call(field, value); }
			});
			field.setAttribute('data-draft', 'untrusted');
			for (const name of ['input', 'change', 'compositionstart', 'compositionend']) field.dispatchEvent(new Event(name, { bubbles: true }));
			kit.redraw(body, text);
			return { reads, writes, unnamed, same: body.querySelector('input') === field && original.get.call(field).length === 1 };
		});
		await t.check('No secret read, write, copy or draft on redraw', secret.unnamed && secret.same && !secret.writes && !secret.reads, JSON.stringify(secret));
	},
	async 'Add consumes the rule and answer once, including the visible dropdown label'(t) {
		const f = await open(t);
		await goPage(f, { domain: 'safety', ws: 'permissions', tab: 'profiles' });
		await f.locator(action('permissions-profile-new')).first().click();
		await f.locator(wizard + ' ' + action('permissions-w-start') + '[data-start="empty"]').click();
		const primary = f.locator(drawer + ' .o55g-primary');
		for (const expected of ['.o55-pw-path', '.o55-pw-ruleact']) {
			await primary.click();
			await f.locator(wizard + ' ' + expected).waitFor({ state: 'visible' });
		}
		const field = f.locator(wizard + ' .o55-pw-ruleact');
		await field.fill('Delete a branch');
		await f.locator(wizard + ' select.o55-pw-ruledec').evaluate(el => {
			el.value = 'Deny';
			el.dispatchEvent(new Event('change', { bubbles: true }));
		});
		const add = f.locator(wizard + ' ' + action('permissions-w-addrule'));
		await add.click();
		const consumed = await field.evaluate(el => {
			const select = el.closest('.o55g-layer').querySelector('select.o55-pw-ruledec');
			return [el.value, select.value, select.closest('.pm51-dd').querySelector('.pm51-dd-value').textContent.trim()];
		});
		await t.check('Both controls returned to their defaults', consumed.join('|') === '|Ask|Asks first', JSON.stringify(consumed));
		const rows = f.locator(wizard + ' .o55-perm-wrows .pm51-row');
		await t.check('The first Add adds one rule', await rows.count() === 1 && (await rows.first().textContent()).includes('Delete a branch'));
		await add.click();
		await t.check('A second Add does not repeat it', await rows.count() === 1);
	},
	async 'A refused Add keeps the secret field and a successful Add consumes it once'(t) {
		const f = await open(t);
		await goPage(f, { domain: 'code', ws: 'code-reference' });
		await f.locator('[data-continuous-workspace-body="code-reference"] [data-action="run-setting-action"][data-setting="code.execution.registry-credentials"]').first().click();
		const inputs = f.locator(drawer + ' .o55-flow-in');
		const field = key => f.locator(drawer + ' .o55-flow-in[data-key="' + key + '"]');
		const token = field('token');
		const add = f.locator(drawer + ' ' + action('o55-flow-add'));
		const total = () => add.evaluate(el => el.closest('.drawer-wrap')._o55Flow.store.items.length);
		const count = await total();
		for (let i = 1; i <= 2; i++) {
			await token.fill('example');
			await token.evaluate(node => { window.entered = node; });
			await add.click();
			await t.check('A missing address keeps the original input ' + i, await total() === count + i - 1 && await token.evaluate(node => node === window.entered && !!node.value));
			await field('address').fill('example-' + i + '.test');
			await field('username').fill('person');
			await add.click();
			const consumed = await inputs.evaluateAll(fields => fields.length === 3 && fields.every(el => !el.value) && !window.entered.isConnected);
			await t.check('A saved line starts with new credentials ' + i, await total() === count + i && consumed);
			await f.evaluate(() => { delete window.entered; });
		}
		await field('address').fill('another.test');
		await add.click();
		await t.check('An address alone cannot reuse the previous secret', await total() === count + 2 && await field('address').inputValue() === 'another.test');
	},
	async 'A setup code stays in its input across validation, redraw and Back'(t) {
		const f = await open(t);
		await goPage(f, { domain: 'system', ws: 'servers', tab: 'servers' });
		const start = f.locator(action('servers-add')).first();
		const next = f.locator(drawer + ' .o55g-primary');
		const pair = f.locator(wizard + ' ' + action('servers-w-method') + '[data-method="pair"]');
		const field = f.locator(wizard + ' .o55-srv-code');
		const begin = async () => {
			await start.click();
			await f.locator(wizard + ' ' + action('servers-w-kind') + '[data-kind="cloud"]').press('Enter');
			const address = f.locator(wizard + ' .o55-srv-addr');
			await address.waitFor({ state: 'visible' });
			await frames(f);
			await t.check('The next step focuses its address field', await address.evaluate(node => document.activeElement === node));
			await address.fill('example.test');
			await next.click();
			await pair.click();
		};
		await begin();
		await field.fill('123');
		await next.click();
		const clean = () => f.evaluate(sel => {
			const wrap = document.querySelector(sel);
			return !('setupCode' in wrap._o55Wizard.draft) && !wrap.querySelector('.o55-srv-code[value]');
		}, drawer);
		await t.check('An incomplete code is refused without copying it to the model', await field.isVisible() && await f.locator(wizard + ' .o55g-error').isVisible() && await clean());
		await field.fill('123 456');
		await field.evaluate(el => { window.setupField = el; });
		await pair.click();
		await t.check('Selecting the same method preserves its input', await field.evaluate(el => el === window.setupField && el.value.length === 7));
		await next.click();
		await t.check('A valid code advances without a copy', !await field.count() && await clean());
		await f.locator(drawer + ' .o55g-back').click();
		await t.check('Back returns to the same input without a value attribute', await field.evaluate(el => el === window.setupField && el.value.length === 7) && await clean());
		await f.evaluate(() => { delete window.setupField; });
		await close(t, f);
		await begin();
		await t.check('A new wizard starts with an empty code', await field.inputValue() === '');
	},
	async 'Replacing a code retains focus and cancelling clears the device page'(t) {
		const f = await open(t);
		await goPage(f, { domain: 'system', ws: 'servers', tab: 'devices' });
		const code = () => f.evaluate(() => [...document.querySelectorAll('[data-continuous-workspace-body="servers"] .pm51-kv-row [data-pm-name]')]
			.find(el => el.textContent.trim() === 'Current code')?.nextElementSibling?.textContent?.trim());
		await t.check('The page starts with an active code', (await code())?.includes('Expires'));
		const pair = f.locator(action('servers-pair')).first();
		await pair.click();
		await f.locator('.overlay ' + action('servers-pair-new')).focus();
		await t.page.keyboard.press('Enter');
		await frames(f);
		await t.check('New Code keeps the keyboard', await f.evaluate(selector => document.activeElement.matches(selector), action('servers-pair-new')));
		await close(t, f, '.overlay');
		await pair.click();
		await f.locator('.overlay .dialog-footer [data-action="close-overlay"]').click();
		await f.locator('.overlay').waitFor({ state: 'hidden' });
		await t.check('Cancel Code updates the page immediately', await code() === 'None');
	},
	async 'Removing a missing persona and switching Details keep the keyboard in the surface'(t) {
		const f = await open(t);
		await goPage(f, { domain: 'code', ws: 'commands', tab: 'commands' });
		await f.locator(action('commands-open') + '[data-id="x-quick-audit"]').first().click();
		const inherit = f.locator(drawer + ' ' + action('commands-persona-inherit'));
		await inherit.focus();
		await t.page.keyboard.press('Enter');
		await t.check('The button is gone and its successor is in the panel', !await inherit.count() && await f.evaluate(s => !!document.activeElement.closest(s), drawer));
		await close(t, f);
		await goPage(f, { domain: 'general', ws: 'app-input' });
		await f.locator('[data-continuous-workspace-body="app-input"] .details-btn:visible').first().click();
		const near = f.locator('.detail-inspector .o55-insp-near button[data-action="setting-details"]').first();
		await near.focus();
		await t.page.keyboard.press('Enter');
		await frames(f);
		await t.check('The new Details page owns focus', await f.evaluate(() => !!document.activeElement.closest('.detail-inspector') && !document.activeElement.closest('[inert]')));
		await t.page.keyboard.press('Escape');
		await t.check('Escape closes Details', await f.evaluate(() => !window.PMLayers.list().some(layer => layer.level === 'detail')));
	},
	async 'Refusing an empty agent name shows the saved answer on blur'(t) {
		const f = await open(t);
		await goPage(f, { domain: 'general', ws: 'notifications', tab: 'events' });
		await f.locator(action('notifications-group')).first().click();
		const field = f.locator(drawer + ' input' + action('notifications-group-name')).first();
		const before = await field.inputValue();
		await field.fill('');
		await field.blur();
		await t.check('A refused blank restores the saved name', !!before && await field.inputValue() === before);
		await field.fill('Updated group');
		await field.blur();
		await t.check('A valid name stays', await field.inputValue() === 'Updated group');
	}
};
