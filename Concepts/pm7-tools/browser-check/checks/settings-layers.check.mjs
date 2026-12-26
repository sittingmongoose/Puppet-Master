import { listPages } from '../helpers/settings-pages.mjs';
import { controls, installLayerCensus, installPressProbe, walkOpeners } from '../helpers/settings-openers.mjs';

const drawer = '.drawer-wrap:not([data-closing])';
const popup = '.pm51-popout:not(.is-closing)';
const modal = drawer + ' [role=dialog]';
const read = (f, selector) => f.locator(selector).count();
const live = (f, selector) => f.locator(selector).first().waitFor({ state: 'visible' });
const closed = (f, selector) => f.locator(selector).first().waitFor({ state: 'hidden' });

async function settings(t) {
	await t.viewport(1440, 900);
	await t.emulate({ reducedMotion: 'reduce' });
	const f = await t.app.open({ sandbox: t.app.sandboxed(false) });
	await f.locator('#tab-settings').click();
	await live(f, '#panel-settings.active .domain-link');
	await f.evaluate(installPressProbe);
	await f.evaluate(installLayerCensus);
	return f;
}

async function visit(f, domain, workspace, tab) {
	await f.evaluate(([d, w]) => window.PM51.go(d, w), [domain, workspace]);
	await f.locator('[data-continuous-workspace-body="' + workspace + '"][data-workspace-mounted=true]').first().waitFor({ state: 'attached' });
	if (tab) await f.evaluate(([w, a]) => { window.PM51.setTab(w, a); window.PM51.refresh(w, { swap: false }); }, [workspace, tab]);
}

async function inspect(t, f, name) {
	const faults = await f.evaluate(() => window.inspectLayers(false));
	await t.check(name + ' has no unregistered or retired layers', !faults.length, JSON.stringify(faults));
}

async function spent(t, f, action, name) {
	await f.evaluate(() => window.trackPress(true));
	await action();
	const leaked = await f.evaluate(() => window.trackPress(false));
	await t.check(name + ' never reaches a second listener', !leaked.length, JSON.stringify(leaked));
}

async function registry(f) {
	await visit(f, 'code', 'code-reference');
	await f.evaluate(() => [...document.querySelectorAll('[data-continuous-workspace-body="code-reference"] [data-action="run-setting-action"]')]
		.find(el => /mirrors|registries/i.test(el.closest('.setting-row')?.textContent || '')).click());
	await live(f, drawer + '.is-open input.o55-flow-in');
	const field = f.locator(drawer + ' input.o55-flow-in').first();
	await field.fill('unsaved registry');
	return field;
}

export const tests = {
	async 'Every reachable opener registers the surfaces it opens'(t) {
		const f = await settings(t);
		await f.evaluate(controls);
		const wanted = t.args.pages && String(t.args.pages).split(',');
		const pages = [{ domain: 'shell', shell: true }, ...await listPages(f, wanted)];
		const selected = pages.filter(p => !wanted || wanted.includes(p.ws || p.domain));
		await t.check('The requested pages exist', selected.length > 0 && (!wanted || wanted.every(id => selected.some(p => (p.ws || p.domain) === id))));
		for (const page of selected) {
			const { pressed, opened, faults } = await walkOpeners(t, f, page, frame => frame.evaluate(() => window.inspectLayers(false)));
			const name = [page.domain, page.ws, page.tab].filter(Boolean).join('/');
			t.log(name + ' pressed ' + pressed + ', opened ' + opened + ', faults ' + faults.length);
			await t.check(name + ' every opener is accounted for', pressed > 0 && !faults.length, JSON.stringify(faults.slice(0, 5)));
		}
	},
	async 'Search receives Ctrl+K at every width and only the top layer owns the next key'(t) {
		const f = await settings(t);
		for (const width of [860, 740, 1440]) {
			await t.viewport(width, 900);
			const field = await registry(f);
			await spent(t, f, () => t.page.keyboard.press('Control+k'), 'Control+k');
			await t.page.keyboard.type('sound');
			const got = await f.evaluate(() => ({
				search: !!document.querySelector('.search-results'),
				focused: document.activeElement.matches('[data-global-search]'),
				blocked: !!document.querySelector('#pm-settings-root').closest('[inert]'),
			}));
			await t.check(width + ' search takes typing over the panel', got.search && got.focused && got.blocked && await field.inputValue() === 'unsaved registry', JSON.stringify(got));
			await inspect(t, f, width + ' search');
			await spent(t, f, () => t.page.keyboard.press('Escape'), 'Escape');
			await t.check(width + ' Escape closes search alone', !await read(f, '.search-results') && await read(f, drawer) === 1 && await field.inputValue() === 'unsaved registry');
			await spent(t, f, () => t.page.keyboard.press('Escape'), 'Escape');
			await closed(f, drawer);
			await t.check(width + ' panel releases the page', await f.evaluate(() => !document.querySelector('#pm-settings-root').closest('[inert]')));
		}
		await registry(f);
		await spent(t, f, () => t.page.keyboard.press('Control+k'), 'Control+k');
		for (let i = 0; i < 2; i++) {
			await spent(t, f, () => t.page.keyboard.press('Tab'), 'Tab ' + (i + 1) + ' over a panel');
			await t.check('Tab ' + (i + 1) + ' stays above the page', await f.evaluate(sel => !!document.activeElement.closest(sel + ',.search-results,[data-global-search]'), modal));
		}
		await t.page.keyboard.press('Enter');
		await t.check('Enter left the chapter alone', await f.evaluate(() => document.querySelector('.domain-link.active')?.dataset.domain === 'code'));
	},
	async 'Bell and backdrop with a keyboard opener keep the field underneath'(t) {
		const f = await settings(t);
		const field = await registry(f);
		await f.evaluate(() => window.PM_TITLEBAR_NOTIFY.open());
		await live(f, '#pmnPanel[data-open]');
		await spent(t, f, () => t.page.keyboard.press('Escape'), 'Escape over a focused field');
		await t.check('Bell closes above the focused drawer', !await read(f, '#pmnPanel[data-open]') && await read(f, drawer) === 1 && await field.inputValue() === 'unsaved registry');
	},
	async 'Bell and backdrop with a pointer opener spend one press'(t) {
		const f = await settings(t);
		const field = await registry(f);
		await f.locator('#pmnStack').click();
		await live(f, '#pmnPanel[data-open]');
		await inspect(t, f, 'Bell');
		await spent(t, f, () => t.page.keyboard.press('Escape'), 'Escape');
		await t.check('Escape closes the bell alone', !await read(f, '#pmnPanel[data-open]') && await read(f, drawer) === 1 && await field.inputValue() === 'unsaved registry');
		await spent(t, f, () => t.page.keyboard.press('Escape'), 'Escape');
		await closed(f, drawer);
	},
	async 'Bell and backdrop with a dropdown spend one press'(t) {
		const f = await settings(t);
		await visit(f, 'general', 'notifications', 'events');
		await f.locator('[data-action="pm51-notifications-group"]').first().click();
		await live(f, drawer + '.is-open');
		const menu = f.locator(drawer + ' .pm51-dd-trigger').first();
		await menu.click();
		await live(f, popup);
		await inspect(t, f, 'Dropdown');
		await spent(t, f, () => f.locator(drawer).click({ position: { x: 20, y: 200 } }), 'Backdrop press');
		await t.check('A backdrop press closes only the list', !await read(f, popup) && await read(f, drawer) === 1);
		await spent(t, f, () => t.page.keyboard.press('Escape'), 'Escape');
		await closed(f, drawer);
	},
	async 'Bell and backdrop with a model picker spend one press'(t) {
		const f = await settings(t);
		await visit(f, 'ai', 'media', 'abilities');
		await f.locator('[data-action="pm51-media-fallbacks"]').first().click();
		await live(f, drawer + '.is-open');
		const mode = f.locator(drawer + ' [data-action="pm51-media-vision-mode"][data-value="choose a specific model"]');
		if (await mode.count()) await mode.click();
		await live(f, drawer + ' .o55-msel-trigger');
		await f.locator(drawer + ' .o55-msel-trigger').first().click();
		await live(f, '.o55-pick-pop');
		await inspect(t, f, 'Model picker');
		await spent(t, f, () => f.locator(drawer).click({ position: { x: 20, y: 200 } }), 'Backdrop press');
		await t.check('A backdrop press closes only the picker', !await read(f, '.o55-pick-pop:not(.is-closing)') && await read(f, drawer) === 1);
	},
	async 'A press outside a popup closes it and reaches the control it lands on'(t) {
		const f = await settings(t);
		await visit(f, 'code', 'testing', 'profiles');
		const active = () => f.evaluate(() => document.querySelector('[data-continuous-workspace-body="testing"] .pm51-mgr > .pm51-tabs .manager-tab.active')?.dataset.tab);
		const other = await f.locator('[data-continuous-workspace-body="testing"] .manager-tab:not(.active)').first().getAttribute('data-tab');
		await f.locator('[data-continuous-workspace-body="testing"] [aria-haspopup="menu"]:visible').first().click();
		await live(f, popup);
		await f.locator('[data-continuous-workspace-body="testing"] .manager-tab[data-tab="' + other + '"]').click();
		await closed(f, popup);
		await t.check('The tab pressed outside an open menu is chosen', await active() === other, JSON.stringify({ asked: other, active: await active() }));
		await f.locator('#pmnStack').click();
		await live(f, '#pmnPanel[data-open]');
		await f.locator('#pm-settings-root .domain-link[data-domain="general"]').click();
		await closed(f, '#pmnPanel[data-open]');
		const domain = await f.evaluate(() => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain);
		await t.check('The chapter pressed outside the open bell is opened', domain === 'general', JSON.stringify({ domain }));
	},
	async 'Shell controls stay live and keys pass to other pages'(t) {
		const f = await settings(t);
		await registry(f);
		const sound = f.locator('#pmSoundBtn');
		await sound.click();
		await live(f, '#psmMenu');
		await inspect(t, f, 'Sound');
		await spent(t, f, () => t.page.keyboard.press('Escape'), 'Sound Escape');
		await closed(f, '#psmMenu');
		await t.check('Panel underneath remains open', await read(f, drawer) === 1);
		await sound.focus();
		await t.page.keyboard.press('Control+k');
		await t.check('Ctrl+K on a title control leaves search alone', !await read(f, '.search-results'));
		await t.page.keyboard.press('Escape');
		await closed(f, drawer);
		await f.evaluate(() => window.PM_PAGES.go('dashboard'));
		await f.locator('#pm-home-more-btn').click();
		await live(f, '.pmw-menu');
		await t.page.keyboard.press('Escape');
		await closed(f, '.pmw-menu');
		await t.check('Home menu released', await read(f, '#pm-home-more-btn[aria-expanded=false]') === 1);
		await f.locator('#pmRoot [data-action="open-menu"][data-menu="persona"]:visible').first().click();
		await live(f, '#pmOverlayRoot [data-overlay=root-menu]');
		await t.page.keyboard.press('Escape');
		await closed(f, '#pmOverlayRoot [data-overlay=root-menu]');
		await t.check('Hosted chat receives Escape', !await read(f, '#pmOverlayRoot [data-overlay=root-menu]'));
		await f.evaluate(() => window.PM_PAGES.go('orchestrator'));
		await live(f, '#panel-orchestrator.active');
		await f.evaluate(() => window.PM_DEMO.actions.get('orch.safePointOpen')({}));
		await live(f, '#pm6OrchSpModal');
		const before = await f.evaluate(() => {
			window.trackPress(true);
			return { chat: !!document.activeElement.closest('#pmRoot,#pmOverlayRoot'), focus: document.activeElement.id || document.activeElement.className, layers: (window.PMLayers?.list() || []).map(l => [l.el.id, l.el.className, l.passive]) };
		});
		await t.page.keyboard.press('Escape');
		const seen = await f.evaluate(() => window.trackPress(false));
		const stayed = await read(f, '#pm6OrchSpModal:not([hidden])') === 1;
		t.log('Escape after switching from chat ' + JSON.stringify({ before, seen, stayed }));
		await t.check('Switching pages leaves Escape with the focused page or hosted chat', seen.includes('keydownEscape') && stayed === before.chat, JSON.stringify({ before, seen, stayed }));
		if (!stayed) await f.evaluate(() => window.PM_DEMO.actions.get('orch.safePointOpen')({}));
		await f.locator('#pm6OrchSpModal [data-demo-action="orch.safePointCancel"]').focus();
		await t.page.keyboard.press('Escape');
		await t.check('Orchestrator receives Escape from its dialog', await read(f, '#pm6OrchSpModal[hidden]') === 1);
	},
	async 'A notice over a panel, question or editor can be pressed and hands focus back'(t) {
		const f = await settings(t);
		await registry(f);
		for (const [surface, open] of [
			[drawer, () => {}],
			['.overlay', () => window.PM51.confirm('Continue?', 'Check the panel below', 'Continue', () => {})],
			['.pipe-pop', () => window.PM_PIP_EDITOR.popup()],
		]) {
			await f.evaluate(open);
			await live(f, surface);
			await f.waitForFunction(selector => !!document.activeElement.closest(selector), surface);
			await f.evaluate(() => { window.underNotice = document.activeElement; });
			const title = 'Notice above ' + surface;
			await f.evaluate(title => window.toast({ title, body: 'Still working here', severity: 'info' }), title);
			const card = f.locator('#rsStage .pmn-toast:not(.pmn-leaving)').filter({ hasText: title });
			await card.locator('.pmn-x').click();
			await card.waitFor({ state: 'hidden' });
			await t.check('Dismiss on ' + surface + ' restores the same control', await f.evaluate(() => window.underNotice === document.activeElement));
			if (surface !== drawer) {
				await t.page.keyboard.press('Escape');
				await closed(f, surface);
			}
		}
	},
	async 'Layer census catches a foreign surface and releases held nodes'(t) {
		const f = await settings(t);
		const sample = await f.evaluate(() => {
			const el = document.createElement('div');
			el.style.cssText = 'position:fixed;inset:0';
			el.id = 'unknown-overlay';
			el.innerHTML = '<button>Dismiss</button>';
			document.body.append(el);
			const unregistered = window.inspectLayers(false);
			const owner = window.PMLayers;
			if (!owner) return {};
			owner.open(el, { close: () => el.remove() });
			const registered = window.inspectLayers(false);
			owner.forget(el);
			const retired = window.inspectLayers(false);
			el.remove();
			const removed = window.inspectLayers(false);
			return { unregistered, registered, retired, removed };
		});
		await t.check('The census refuses an unregistered layer without a role', sample.unregistered?.includes('unknown-overlay'), JSON.stringify(sample));
		await t.check('A registered surface left behind at close is detected until removal', sample.registered?.length === 0 && sample.retired?.includes('closed but visible unknown-overlay') && sample.removed?.length === 0, JSON.stringify(sample));
		await registry(f);
		const removed = await f.evaluate(async sel => {
			const owner = window.PMLayers;
			if (!owner) return false;
			const panel = document.querySelector(sel);
			const original = document.createElement('div');
			original.inert = true;
			panel.parentElement.append(original);
			const first = owner.list().length;
			const host = panel.parentElement;
			for (let i = 0; i < 20; i++) {
				window.PM51.confirm('Leave?', 'Confirm action', 'OK', () => {});
				const child = host.querySelector('.overlay');
				if (!child || !owner.get(child) || !panel.inert) return false;
				child.remove();
				await Promise.resolve();
				if (owner.list().length !== first || panel.inert) return false;
			}
			panel.remove();
			await Promise.resolve();
			const ok = original.inert && !owner.get(panel) && !document.querySelector('#pm-settings-root').closest('[inert]') && !host.querySelector('.overlay');
			original.remove();
			return ok;
		}, drawer);
		await t.check('Repeated questions and removal behind the owner release only their own holds', removed);
	}
};
