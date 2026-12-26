import { frames, goPage } from './settings-pages.mjs';

export function installPressProbe() {
	const escaped = [];
	const record = e => {
		if (e.type !== 'keydown' || ['Escape', 'Tab'].includes(e.key) || (e.ctrlKey || e.metaKey) && e.key === 'k') escaped.push(e.type + (e.key || ''));
	};
	window.trackPress = start => {
		for (const type of ['keydown', 'pointerdown', 'mousedown', 'click']) window[start ? 'addEventListener' : 'removeEventListener'](type, record, true);
		return escaped.splice(0);
	};
}

export function installLayerCensus() {
	const seen = new WeakMap(), changed = new Set(), retired = new Set();
	const mounted = new Set();
	const collect = records => {
		for (const record of records) {
			if (record.type === 'attributes') changed.add(record.target);
			for (const node of record.addedNodes) if (node.nodeType === 1) changed.add(node);
		}
	};
	const updates = new MutationObserver(collect);
	updates.observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ['open', 'style', 'class', 'hidden', 'aria-hidden', 'role', 'data-open'] });
	const controls = 'button,input,select,textarea,[href],[tabindex],[role=option],[role=menuitem],[role=button],[data-action],[data-callback]';
	const boxes = '[role=dialog],[role=menu],[role=listbox],[role=alertdialog],[popover]';
	const visible = n => n.isConnected && n.getClientRects().length && n.checkVisibility({ visibilityProperty: true });
	function inspect(baseline) {
		const owners = window.PMLayers?.list() || [];
		const faults = [];
		const describe = node => node.id || node.className || node.tagName;
		collect(updates.takeRecords());
		for (const el of mounted) if (!owners.some(layer => layer.el === el)) retired.add(el);
		mounted.clear();
		for (const { el } of owners) { mounted.add(el); retired.delete(el); }
		if (baseline) changed.add(document.body);
		const candidates = new Set(retired);
		for (const root of changed) {
			if (!root.isConnected || root.parentElement?.closest('[hidden]')) continue;
			let ancestor = root.parentElement;
			while (ancestor && !changed.has(ancestor)) ancestor = ancestor.parentElement;
			if (ancestor) continue;
			candidates.add(root);
			for (const n of root.querySelectorAll('*')) candidates.add(n);
		}
		changed.clear();
		for (const node of candidates) {
			if (retired.has(node)) {
				if (visible(node) && !node.closest('[aria-hidden=true]') && getComputedStyle(node).pointerEvents !== 'none' && !node.getAnimations({ subtree: true }).some(a => a.playState === 'running' && Number.isFinite(a.effect?.getComputedTiming().endTime))) faults.push('closed but visible ' + describe(node));
				else if (!visible(node)) retired.delete(node);
			}
			if (!(node instanceof HTMLElement) || !node.isConnected) continue;
			const style = getComputedStyle(node);
			if (!['absolute', 'fixed'].includes(style.position) || style.pointerEvents === 'none' || !visible(node)) continue;
			if (!node.matches(boxes) && !(node.querySelector(controls) && (style.position === 'fixed' || Number(style.zIndex) > 0))) continue;
			const rect = node.getBoundingClientRect();
			if (rect.bottom <= 0 || rect.right <= 0 || rect.top >= innerHeight || rect.left >= innerWidth || !rect.width || !rect.height || style.interactivity === 'inert') continue;
			const state = [style.position, style.zIndex, node.getAttribute('role'), node.getAttribute('aria-hidden'), node.hasAttribute('open')].join('|');
			if (baseline) { seen.set(node, state); continue; }
			if (seen.get(node) === state) continue;
			if (owners.some(({ el, input }) => el === node || input === node || el.contains(node) && style.position !== 'fixed' && !node.matches(boxes) || node.contains(el))) continue;
			if (owners.some(({ el }) => el.querySelector(':scope > [role=dialog],:scope > [role=listbox],:scope > [role=menu]') === node)) continue;
			faults.push(describe(node));
		}
		for (const { el } of owners) if (!el.isConnected || el.hidden) faults.push('stale ' + describe(el));
		return faults;
	}
	inspect(true);
	window.inspectLayers = inspect;
}

export function controls() {
	const choices = 'button,a[href],summary,select,textarea,input,[tabindex],[data-action],[data-callback],[role=button],[role=menuitem],[role=switch],[role=tab],[aria-haspopup]';
	const enabled = n => !n.matches(':disabled,[aria-disabled=true]') && !n.closest('[inert]') && n.getClientRects().length && n.checkVisibility({ visibilityProperty: true });
	const scope = page => page.shell ? document.body : page.ws ? document.querySelector('[data-continuous-workspace-body="' + CSS.escape(page.ws) + '"]') : document.getElementById('pm-settings-root');
	const top = () => window.PMLayers.top()?.el;
	const catalog = new WeakMap();
	const initial = window.PM12_KIMI.getState();
	const save = window.PM7_SETTINGS_TOME.save;
	let revision = 0;
	window.PM7_SETTINGS_TOME.save = function () {
		revision++;
		return save.apply(this, arguments);
	};
	const signature = n => [n.tagName, n.dataset.action, n.hasAttribute('data-callback') ? 'callback' : '', n.dataset.id, n.dataset.setting,
		n.dataset.kind, n.dataset.pick, n.dataset.start, n.dataset.mode, n.dataset.route, n.dataset.step, n.dataset.key, n.dataset.field, n.dataset.group, n.dataset.tab, n.dataset.workspace, n.dataset.value, n.dataset.i, n.name, n.getAttribute('aria-haspopup')].join('|');
	const keys = (page, nested) => {
		const host = nested ? top() : scope(page);
		const result = new Map();
		if (!host) return result;
		const counts = new Map();
		for (const n of host.querySelectorAll(choices)) {
			if (!enabled(n) || page.shell && !nested && n.closest('#panel-settings')) continue;
			const key = signature(n);
			const number = counts.get(key) || 0;
			counts.set(key, number + 1);
			result.set(key + '#' + number, n);
		}
		catalog.set(host, result);
		return result;
	};
	const resolve = (page, nested, key) => {
		const host = nested ? top() : scope(page);
		const n = catalog.get(host)?.get(key);
		if (n && n.isConnected && host.contains(n) && enabled(n) && signature(n) === key.slice(0, key.lastIndexOf('#'))) return n;
		return keys(page, nested).get(key);
	};
	window.settingsOpeners = {
		resolve,
		revision: () => revision,
		reset: () => window.PM12_KIMI.setState(structuredClone(initial)),
		list: (page, nested) => [...keys(page, nested).keys()],
		press(page, nested, key) {
			const n = resolve(page, nested, key);
			if (!n) return false;
			n.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' });
			n.focus({ preventScroll: true });
			n.click();
			return true;
		},
		state() {
			const el = top();
			return {
				settings: !!document.querySelector('#panel-settings.active'),
				layers: window.PMLayers.list().filter(l => !l.passive).length,
				root: el && [el.tagName, el.getAttribute('role'), el.classList[0], el.querySelector('[role=dialog]')?.getAttribute('aria-label'), el.querySelector('[aria-current=step]')?.dataset.i, [...el.querySelectorAll('.o55-insp-tech code')].find(n => !n.closest('.o55-leaving'))?.textContent].join('|'),
			};
		}
	};
}

export async function walkOpeners(t, f, page, observe) {
	const start = performance.now();
	const name = [page.domain || 'shell', page.ws, page.tab].filter(Boolean).join('/');
	const seen = new Set();
	const faults = [];
	const fault = message => {
		faults.push(message);
		t.log([page.domain, page.ws, page.tab, pressed, message].join(' '));
	};
	let pressed = 0, opened = 0, resets = 0;
	const state = () => f.evaluate(() => window.settingsOpeners.state());
	const keys = nested => f.evaluate(([p, active]) => window.settingsOpeners.list(p, active), [page, nested]);
	const rested = async () => {
		await frames(f);
		await f.waitForFunction(() => !document.querySelector('.o55g-fly, .o55-leaving, .o55-closing'));
		await frames(f);
	};
	const activate = async (key, nested) => {
		if (pressed % 25 === 0) t.log('Activate ' + [page.domain, page.ws, page.tab, pressed, nested ? 'layer' : 'page', key].join(' '));
		const used = await f.evaluate(([p, inside, id]) => window.settingsOpeners.press(p, inside, id), [page, nested, key]);
		if (!used) return false;
		await rested();
		return true;
	};
	const unwind = async depth => {
		let now = await state();
		const visited = new Set();
		while (now.layers > depth) {
			const from = JSON.stringify([now, await keys(true)]);
			if (visited.has(from)) throw Error('Escape left the same live surface ' + now.root);
			visited.add(from);
			await f.evaluate(() => window.trackPress(true));
			await t.page.keyboard.press('Escape');
			const leaked = await f.evaluate(() => window.trackPress(false));
			if (leaked.length) fault(now.root + ' Escape reached another listener');
			await rested();
			for (const issue of await observe(f, page, [], 'Escape')) fault(now.root + ' after Escape ' + issue);
			now = await state();
		}
		return now;
	};
	const revision = () => f.evaluate(() => window.settingsOpeners.revision());
	let clean = await revision();
	const replay = async (path, reset = true) => {
		const { settings } = await unwind(0);
		if (!settings) await f.locator('#tab-settings').click();
		if (reset && await revision() !== clean) {
			await f.evaluate(() => window.settingsOpeners.reset());
			resets++;
		}
		if (!page.shell) await goPage(f, page);
		if (reset) clean = await revision();
		for (const [i, key] of path.entries()) if (!await activate(key, i > 0)) return false;
		return true;
	};
	const visit = async (path, ancestors = new Set()) => {
		const current = await state();
		const actions = await keys(path.length > 0);
		if (!path.length) t.log(name + ' starts with ' + actions.length + ' controls');
		const view = JSON.stringify([current.root, actions]);
		const signature = JSON.stringify([path.at(-1), view]);
		if (ancestors.has(view) || seen.has(signature)) return;
		seen.add(signature);
		let changed = false;
		for (const key of actions) {
			const before = await state();
			if (changed || !before.settings || before.layers !== current.layers || before.root !== current.root || !await activate(key, path.length > 0)) {
				if (!await replay(path) || !await activate(key, path.length > 0)) {
					fault('Opener disappeared before it could be exercised ' + [...path, key].join(' -> '));
					continue;
				}
			}
			pressed++;
			const next = await state();
			const issues = await observe(f, page, path, key, { replay, unwind, current, next });
			for (const issue of issues) fault([...path, key].join(' -> ') + ' ' + issue);
			if (next.settings && (next.layers > current.layers || next.root && next.layers === current.layers && next.root !== current.root)) {
				opened++;
				await visit([...path, key], new Set([...ancestors, view]));
				await unwind(current.layers);
			}
			changed = await revision() !== clean;
		}
	};
	await replay([]);
	await visit([]);
	await unwind(0);
	if (await revision() !== clean) await f.evaluate(() => window.settingsOpeners.reset());
	const minutes = (performance.now() - start) / 60000;
	t.log(name + ' checked ' + pressed + ' controls, opened ' + opened + ' layers, restored state ' + resets + ' times in ' + minutes.toFixed(2) + ' minutes');
	return { pressed, opened, faults };
}
