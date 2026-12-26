import fs from 'node:fs';

const DEPTH = 4;
const PER_FAMILY = 10;
const SANDBOX_FOCUS = /Permissions policy violation: focus-without-user-activation/;

const HELPERS = () => {
	const q = (window.__q = {});
	const portal = () => window.PM7_SETTINGS_TOME.portal();
	const shown = (el) => el.getClientRects().length > 0 && el.checkVisibility({ visibilityProperty: true });
	q.unfold = () => {
		const d = q.drawer();
		if (d) for (const fold of d.querySelectorAll('details:not([open])')) fold.open = true;
	};
	q.drawer = () => [...portal().querySelectorAll('.drawer-wrap:not([data-closing])')].pop() || null;
	q.overlay = () => [...portal().querySelectorAll('.overlay')].pop() || null;
	q.menu = () => [...document.querySelectorAll('.pm51-popout:not(.is-closing), .popover')].filter(shown).pop() || null;
	const plain = (el) => !el.matches('select, input, textarea, label, [role="switch"], .pm51-dd-trigger, [data-action="close-overlay"], .o55g-close, .o55g-back, [disabled], [aria-disabled="true"], .details-btn, .workspace-tab, .manager-tab, .domain-link, a[href]');
	const words = (el) => (el.getAttribute('aria-label') || el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 70);
	q.key = (el) => [el.dataset.action || '', el.dataset.id || el.dataset.setting || el.dataset.i || el.dataset.index || el.dataset.value || el.dataset.name || '', words(el)].join('|');
	q.kind = (el) => [el.dataset.action || (el.dataset.callback ? 'callback' : el.className), words(el)].join('|');
	q.list = (scope) => [...scope.querySelectorAll('button, [data-action], [data-callback], [role="button"], [role="menuitem"]')].filter((el) => shown(el) && plain(el));
	q.scopeOf = (where, ws) => (where === 'menu' ? q.menu() : where === 'drawer' ? q.drawer() : ws ? document.querySelector(`[data-continuous-workspace-body="${ws}"]`) : document.querySelector('#pm-settings-root'));
	q.has = (where, ws, key) => {
		const scope = q.scopeOf(where, ws);
		return !!scope && q.list(scope).some((n) => q.key(n) === key);
	};
	q.click = (where, ws, key) => {
		const scope = q.scopeOf(where, ws);
		if (!scope) return false;
		const el = q.list(scope).find((n) => q.key(n) === key);
		if (!el) return false;
		el.scrollIntoView({ block: 'nearest' });
		el.focus({ preventScroll: true });
		if (where === 'drawer') q.asker = new WeakRef(el);
		el.click();
		return true;
	};
	q.keys = (where, ws) => {
		const scope = q.scopeOf(where, ws);
		return scope ? q.list(scope).map((el) => {
			const id = el.dataset.setting || el.dataset.id || '';
			return { key: q.key(el), kind: q.kind(el), family: [el.dataset.action || el.dataset.callback || el.className, /\./.test(id) ? id : ''].join('|') };
		}) : [];
	};
	q.onSettings = () => shown(document.getElementById('panel-settings'));
	q.settled = (ws, tab) => {
		if (document.querySelector('.tab-swap-a, .tab-swap-b')) return false;
		const body = document.querySelector(`[data-continuous-workspace-body="${ws}"]`);
		const manager = body && body.querySelector('.pm51-mgr');
		if (!manager) return true;
		if (manager.querySelectorAll(':scope > .manager-body').length !== 1) return false;
		const active = manager.querySelector(':scope > .pm51-tabs .manager-tab.active');
		return !tab || (!!active && active.getAttribute('data-tab') === tab);
	};
	q.signature = () => {
		const d = q.drawer();
		if (!d) return '';
		const buttons = q.list(d).map((el) => el.dataset.action || el.textContent.trim().slice(0, 24));
		const step = d.querySelector('.o55g-railitem[aria-current="step"]');
		const family = d.querySelector('.pm51-hero-eyebrow, .o55g-brandname') || d.querySelector('.pm51-panel-title');
		return [family ? family.textContent : '', step ? step.dataset.i : '', [...new Set(buttons)].sort().join(',')].join('#');
	};
	q.fields = (d) => [...d.querySelectorAll('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]):not([type="file"]), textarea')].filter(shown);
	q.type = () => {
		const d = q.drawer();
		if (!d) return;
		for (const el of q.fields(d)) {
			if (el.value || el.readOnly || el.type === 'search') continue;
			el.value = el.type === 'number' ? '7' : 'kept words';
			el.dispatchEvent(new Event('input', { bubbles: true }));
			el.dispatchEvent(new Event('change', { bubbles: true }));
		}
	};
	q.scroller = (d) => d.querySelector('.o55g-layer, .pm51-panel-body');
	q.snapshot = () => {
		const d = q.drawer();
		if (!d) return null;
		d.__seen = d.__seen || Math.random().toString(36).slice(2);
		const s = q.scroller(d);
		return { seen: d.__seen, scroll: s ? Math.round(s.scrollTop) : 0, values: JSON.stringify(q.fields(d).map((el) => el.value)), redraws: typeof d._pmRedraw === 'function', title: (d.querySelector('.pm51-panel-title, .o55g-brandname') || {}).textContent || '' };
	};
	q.state = () => {
		const d = q.drawer();
		const o = q.overlay();
		const s = d && q.scroller(d);
		let covered = false;
		if (d && o) {
			const r = d.querySelector('.drawer').getBoundingClientRect();
			const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
			covered = !!hit && o.contains(hit);
		}
		return {
			drawer: d ? d.__seen || 'new' : null,
			overlay: !!o,
			inert: !!d && d.inert,
			covered,
			scroll: s ? Math.round(s.scrollTop) : 0,
			values: d ? JSON.stringify(q.fields(d).map((el) => el.value)) : '[]',
			atAsker: document.activeElement === q.asker?.deref(),
			focusInQuestion: !!o && o.contains(document.activeElement),
		};
	};
	q.close = () => {
		for (let i = 0; i < 4; i++) {
			const menu = q.menu();
			if (menu) document.body.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
			const top = [...portal().querySelectorAll('.overlay, .drawer-wrap:not([data-closing])')].pop();
			if (!top) return;
			const b = top.querySelector('[data-action="close-overlay"], .o55g-close, .pm51-panel-foot .btn');
			if (!b) return;
			b.click();
		}
	};
};

const frames = (f, ms = 40) => f.evaluate((ms) => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(done, ms)))), ms);

async function openApp(t, sandbox = t.app.sandboxed(false)) {
	await t.viewport(1440, 900);
	const f = await t.app.open({ sandbox, settleMs: 900 });
	await f.locator('#tab-settings').click();
	await f.waitForSelector('#pm-settings-root .domain-link[data-domain]', { timeout: 15000 });
	await f.addStyleTag({ content: '#panel-settings * { content-visibility: visible !important; }' });
	await f.evaluate(HELPERS);
	return f;
}

async function leaveClean(walk) {
	await walk.f.evaluate(() => window.__q.close());
	const state = await walk.f.evaluate(() => ({ panel: !!window.__q.drawer(), question: !!window.__q.overlay(), settings: window.__q.onSettings() }));
	if (!state.panel && !state.question && state.settings) return;
	walk.f = await openApp(walk.t);
	walk.reopened++;
}

async function fresh(walk) {
	const sandbox = walk.sandbox ?? walk.t.app.sandboxed(false);
	if (!sandbox) await walk.f.evaluate(() => { localStorage.clear(); sessionStorage.clear(); });
	walk.f = await openApp(walk.t, sandbox);
}

async function goPage(walk, page) {
	await leaveClean(walk);
	const f = walk.f;
	await f.evaluate((p) => window.PM51.go(p.domain, p.ws), page);
	if (page.ws) {
		await f.locator(`[data-continuous-workspace-body="${page.ws}"][data-workspace-mounted="true"]`).first().waitFor({ timeout: 15000 }).catch(() => {});
		await f.evaluate((p) => {
			const b = document.querySelector(`[data-continuous-workspace-body="${p.ws}"]`);
			const tab = b && p.tab && b.querySelector(`.manager-tab[data-tab="${p.tab}"]`);
			if (tab && !tab.classList.contains('active')) tab.click();
		}, page);
		await f.waitForFunction((p) => window.__q.settled(p.ws, p.tab), page, { timeout: 6000 }).catch(() => {});
		await f.evaluate((p) => {
			const now = document.querySelector(`[data-continuous-workspace-body="${p.ws}"]`);
			if (!now) return;
			for (const d of now.querySelectorAll('details.pm51-advanced')) d.open = true;
			if (window.PM51.fillDisclosure) window.PM51.fillDisclosure(now);
		}, page);
	}
	await frames(f, 60);
}

async function listPages(walk) {
	const f = walk.f;
	const pages = [{ domain: 'home', ws: '', tab: '' }];
	const domains = await f.evaluate(() => [...new Set([...document.querySelectorAll('#pm-settings-root .domain-link[data-domain]')].map((el) => el.getAttribute('data-domain')))]);
	for (const domain of domains) {
		await f.evaluate((d) => window.PM51.go(d, '__domain__'), domain);
		await frames(f, 120);
		const spaces = await f.evaluate(() => [...document.querySelectorAll('#pm-settings-root .workspace-tab[data-workspace]')].map((el) => el.getAttribute('data-workspace')));
		for (const ws of spaces) {
			await goPage(walk, { domain, ws, tab: '' });
			await frames(walk.f, 200);
			const tabs = await f.evaluate((w) => [...document.querySelectorAll(`[data-continuous-workspace-body="${w}"] .manager-tab[data-tab]`)].map((el) => el.getAttribute('data-tab')), ws);
			for (const tab of tabs.length ? tabs : ['']) pages.push({ domain, ws, tab });
		}
	}
	return pages;
}

async function press(walk, step, page) {
	const f = walk.f;
	const state = () => f.evaluate(() => [window.__q.signature(), !!window.__q.overlay(), !!window.__q.menu()].join('~'));
	const before = await state();
	const hit = await f.evaluate((a) => window.__q.click(a.where, a.ws, a.key), { where: step.where, ws: page.ws, key: step.key });
	if (!hit) return false;
	await frames(f, 30);
	if ((await state()) === before && step.where !== 'page') await frames(f, 260);
	await f.evaluate(() => window.__q.unfold());
	return true;
}

async function replay(walk, path) {
	await goPage(walk, path.page);
	for (const step of path.steps) {
		await walk.f.waitForFunction((a) => window.__q.has(a.where, a.ws, a.key), { where: step.where, ws: path.page.ws, key: step.key }, { timeout: 15000 }).catch(() => {});
		if (step.waitsFor) await walk.f.waitForFunction((selector) => !!window.__q.drawer()?.querySelector(selector), step.waitsFor, { timeout: 15000 }).catch(() => {});
		if (step.type) await walk.f.evaluate(() => window.__q.type());
		if (!(await press(walk, step, path.page))) return false;
		await frames(walk.f, 40);
	}
	return true;
}

const look = (f) => f.evaluate(() => {
	const q = window.__q;
	const overlay = q.overlay();
	const title = overlay && overlay.querySelector('.dialog-title');
	const drawer = q.drawer();
	const eyebrow = drawer && drawer.querySelector('.pm51-hero-eyebrow, .o55g-brandname');
	return { drawer: !!drawer, overlay: !!overlay, menu: !!q.menu(), settings: q.onSettings(), signature: q.signature(), title: title ? title.textContent.trim() : null, panel: eyebrow ? eyebrow.textContent : '' };
});

async function readyToAsk(walk, path, step) {
	if (!(await replay(walk, path))) return false;
	await walk.f.evaluate(() => Promise.allSettled((window.__q.drawer()?.getAnimations({ subtree: true }) || [])
		.filter((animation) => Number.isFinite(animation.effect?.getComputedTiming().endTime)).map((animation) => animation.finished)));
	await walk.f.evaluate((a) => {
		window.__q.type();
		const d = window.__q.drawer();
		const s = d && window.__q.scroller(d);
		if (s) s.scrollTop = s.scrollHeight;
		const scope = window.__q.scopeOf(a.where, a.ws);
		const el = scope && window.__q.list(scope).find((n) => window.__q.key(n) === a.key);
		if (el) el.scrollIntoView({ block: 'nearest' });
	}, { where: step.where, ws: path.page.ws, key: step.key });
	return true;
}

async function ask(walk, path, step) {
	await walk.f.evaluate((a) => window.__q.click(a.where, a.ws, a.key), { where: step.where, ws: path.page.ws, key: step.key });
	await frames(walk.f, 250);
	return walk.f.evaluate(() => window.__q.state());
}

const DISMISS = {
	cancel: (t, f) => f.evaluate(() => window.__q.overlay().querySelector('.dialog-footer .btn[data-action="close-overlay"]').click()),
	escape: (t) => t.page.keyboard.press('Escape'),
	'press beside': (t, f) => f.evaluate(() => window.__q.overlay().dispatchEvent(new MouseEvent('mousedown', { bubbles: true }))),
	x: (t, f) => f.evaluate(() => window.__q.overlay().querySelector('.dialog-head [data-action="close-overlay"]').click()),
};

async function checkOverPanel(walk, path, step) {
	const { t } = walk;
	const problems = [];
	for (const [name, dismiss] of Object.entries(DISMISS)) {
		await fresh(walk);
		if (!(await readyToAsk(walk, path, step))) return { problems: ['the way to it could not be walked again'], asked: false };
		const before = await walk.f.evaluate(() => window.__q.snapshot());
		if (!before) return { problems: [], asked: false, fromPage: true };
		const open = await ask(walk, path, step);
		if (!open.overlay) return { problems: ['the question did not come back'], asked: false };
		if (name === 'cancel') {
			if (open.drawer !== before.seen) problems.push('the panel is gone while the question shows');
			else {
				if (!open.inert) problems.push('the panel under the question still takes clicks and Tab');
				if (!open.covered) problems.push('the question is not painted over the panel');
				for (let i = 0; i < 8; i++) await t.page.keyboard.press('Tab');
				if (!(await walk.f.evaluate(() => window.__q.state().focusInQuestion))) problems.push('Tab leaves the question');
			}
		}
		await dismiss(t, walk.f);
		await frames(walk.f, 80);
		const back = await walk.f.evaluate(() => window.__q.state());
		if (back.overlay) problems.push(`${name}: the question stays`);
		if (back.drawer !== before.seen) problems.push(`${name}: the panel is not the one that asked`);
		else {
			if (back.inert) problems.push(`${name}: the panel stays dead`);
			if (back.values !== before.values) problems.push(`${name}: typed text changed`);
			if (Math.abs(back.scroll - before.scroll) > 1) problems.push(`${name}: scroll moved ${before.scroll} to ${back.scroll}`);
			if (step.where === 'drawer' && !back.atAsker) problems.push(`${name}: focus did not return to the button that asked`);
		}
		if (problems.length) break;
	}
	return { problems, asked: true };
}

const questionsFrom = (file) => {
	const saved = JSON.parse(fs.readFileSync(file, 'utf8'));
	return { ...saved, asked: new Map(saved.asked), fromPage: new Map(saved.fromPage) };
};

const questionsTo = (file, found) => fs.writeFileSync(file, JSON.stringify({ ...found, asked: [...found.asked], fromPage: [...found.fromPage] }, null, 1));

async function discover(walk) {
	const wanted = walk.t.args.pages ? String(walk.t.args.pages).split(',') : null;
	const perFamily = Number(walk.t.args.members) || PER_FAMILY;
	const pages = (await listPages(walk)).filter((page) => !wanted || wanted.includes(page.ws));
	const panels = new Set();
	const tried = new Set();
	const families = new Map();
	const asked = new Map();
	const fromPage = new Map();
	const queue = [];
	let presses = 0;
	const keep = () => {
		if (walk.t.args.found) questionsTo(String(walk.t.args.found), { asked, fromPage, pages: pages.length, presses, panels: panels.size });
	};
	const note = async (path, step) => {
		const now = await look(walk.f);
		if (now.overlay) {
			const { title, panel } = now;
			if (title === null) return;
			const id = `${now.drawer ? panel : path.page.ws}|${step.key.split('|')[0]}|${title.replace(/ .*/, '')}`;
			const found = { path, step, title };
			const list = now.drawer ? asked : fromPage;
			if (!list.has(id)) {
				list.set(id, found);
				keep();
			}
			return;
		}
		if (now.drawer && !panels.has(now.signature)) {
			panels.add(now.signature);
			const next = { page: path.page, steps: [...path.steps, step] };
			if (next.steps.length <= DEPTH) queue.push(next);
		}
	};
	for (const page of pages) {
		walk.t.log(`page ${page.ws || page.domain}:${page.tab}, ${asked.size} asked from panels so far`);
		await goPage(walk, page);
		const keys = await walk.f.evaluate((ws) => window.__q.keys('page', ws), page.ws);
		let dirty = false;
		for (const { key, family } of keys) {
			const id = `${page.ws}|${key}`;
			if (tried.has(id)) continue;
			tried.add(id);
			const members = families.get(`${page.ws}|${family}`) || 0;
			if (members >= perFamily) continue;
			families.set(`${page.ws}|${family}`, members + 1);
			if (dirty) await goPage(walk, page);
			const step = { where: 'page', key };
			if (!(await press(walk, step, page))) {
				await goPage(walk, page);
				if (!(await press(walk, step, page))) continue;
			}
			presses++;
			const now = await look(walk.f);
			dirty = now.drawer || now.overlay || now.menu || !now.settings;
			if (now.menu) {
				const items = await walk.f.evaluate(() => window.__q.keys('menu'));
				for (const item of items) {
					await goPage(walk, page);
					if (!(await press(walk, step, page))) break;
					const pick = { where: 'menu', key: item.key };
					if (await press(walk, pick, page)) await note({ page, steps: [step] }, pick);
				}
				continue;
			}
			await note({ page, steps: [] }, step);
		}
	}
	const explored = new Set();
	const offered = new Set();
	let walked = 0;
	while (queue.length) {
		const path = queue.shift();
		if (!(await replay(walk, path))) continue;
		const { keys, signature } = await walk.f.evaluate(() => ({ keys: window.__q.keys('drawer'), signature: window.__q.signature() }));
		if (explored.has(signature)) continue;
		explored.add(signature);
		if (walked++ % 5 === 0) walk.t.log(`panel ${walked}, ${queue.length} waiting, ${presses} presses, ${asked.size} asked from panels: ${signature.slice(0, 60)}`);
		const panelStep = signature.split('#').slice(0, 2).join('#');
		let dirty = true;
		const kinds = new Set();
		for (const { key, kind } of keys) {
			if (kinds.has(kind) || offered.has(`${panelStep}#${kind}`)) continue;
			kinds.add(kind);
			const step = { where: 'drawer', key, type: false };
			const typedStep = { ...step, type: true };
			let pressed = false;
			if (!dirty) pressed = await press(walk, step, path.page);
			if (!pressed) {
				if (!(await replay(walk, path))) break;
				await walk.f.evaluate(() => window.__q.type());
				pressed = await press(walk, step, path.page);
			}
			dirty = true;
			if (!pressed) continue;
			offered.add(`${panelStep}#${kind}`);
			presses++;
			const now = await look(walk.f);
			if (now.menu) {
				const items = await walk.f.evaluate(() => window.__q.keys('menu'));
				for (const item of items) {
					if (!(await replay(walk, path))) break;
					if (!(await press(walk, step, path.page))) break;
					const pick = { where: 'menu', key: item.key };
					if (await press(walk, pick, path.page)) await note({ page: path.page, steps: [...path.steps, step] }, pick);
				}
				continue;
			}
			await note(path, typedStep);
			dirty = !(now.drawer && !now.overlay && now.signature === signature);
			if (!now.drawer && !now.overlay && (await replay(walk, path))) {
				const again = await look(walk.f);
				if (again.drawer && again.signature !== signature && !panels.has(again.signature)) {
					panels.add(again.signature);
					queue.push(path);
				}
			}
		}
	}
	return { pages: pages.length, presses, panels: panels.size, asked, fromPage };
}

const fillQuestion = (f) => f.evaluate(() => {
	const o = window.__q.overlay();
	for (const el of o.querySelectorAll('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]):not([type="file"]):not([type="search"]), textarea')) {
		if (el.value || el.readOnly || !el.getClientRects().length) continue;
		el.value = el.type === 'number' ? '7' : '/home/you/kept';
		el.dispatchEvent(new Event('input', { bubbles: true }));
		el.dispatchEvent(new Event('change', { bubbles: true }));
	}
});
const okQuestion = (f) => f.evaluate(() => { const b = window.__q.overlay().querySelector('.dialog-footer .btn.primary, .dialog-footer button[type="submit"]'); if (b) b.click(); return !!b; });

async function checkAnswer(walk, path, step) {
	await fresh(walk);
	if (!(await replay(walk, path))) return { problems: ['the way to it could not be walked'], refused: false };
	const f = walk.f;
	await f.evaluate(() => window.__q.type());
	const before = await f.evaluate(() => window.__q.snapshot());
	await f.evaluate((a) => window.__q.click(a.where, a.ws, a.key), { where: step.where, ws: path.page.ws, key: step.key });
	await frames(f, 250);
	if (!(await look(f)).overlay) return { problems: ['the question did not come back'], refused: false };
	const problems = [];
	let refused = false;
	await f.evaluate(() => {
		for (const el of window.__q.overlay().querySelectorAll('input[type="text"], input:not([type]), textarea')) el.value = '';
	});
	if (!(await okQuestion(f))) return { problems: ['no answering button'], refused };
	await frames(f, 500);
	let now = await f.evaluate(() => window.__q.state());
	if (now.overlay) {
		refused = true;
		if (before && now.drawer !== before.seen) problems.push('OK refused: the panel is gone');
		if (before && now.values !== before.values) problems.push('OK refused: typed text changed');
		await fillQuestion(f);
		await okQuestion(f);
		await frames(f, 500);
		now = await f.evaluate(() => window.__q.state());
		if (now.overlay) return { problems, refused };
	}
	if (before) {
		if (now.drawer && now.inert) problems.push('OK: the panel stays dead');
		if (!before.redraws && now.drawer === before.seen) problems.push('OK: the old panel stays, though it cannot redraw itself');
		if (before.redraws && !now.drawer && (await replay(walk, path)) && (await walk.f.evaluate(() => window.__q.snapshot()))?.title === before.title) problems.push('OK: a panel that redraws itself closed, though what it shows is still there');
	}
	return { problems, refused };
}

const HAND_COPY_ASKERS = {
	'a panel with typed text': (f) => f.evaluate(() => window.PM51.panel({ title: 'Mine', body: '<input data-mine>' + window.PM51.btn({ label: 'Copy', action: 'pm51-servers-copy-text', data: { text: 'ssh-ed25519 AAAA', what: 'Public key' } }) })),
	'the pairing dialog': (f) => f.evaluate(() => {
		const b = document.createElement('button');
		b.setAttribute('data-action', 'pm51-servers-pair');
		document.getElementById('pm-settings-root').appendChild(b);
		b.click();
		b.remove();
	}),
};

const HAND_COPY = '.drawer-wrap:not([data-closing]):has([data-doctor-copybox])';

const HAND_COPY_WAYS = {
	x: (t, f) => f.locator(`${HAND_COPY} .pm51-panel-close`).click(),
	done: (t, f) => f.locator(`${HAND_COPY} .pm51-panel-foot .btn`).first().click(),
	escape: (t) => t.page.keyboard.press('Escape'),
	'press beside': (t, f) => f.evaluate((sel) => window.PM7_SETTINGS_TOME.portal().querySelector(sel).dispatchEvent(new MouseEvent('mousedown', { bubbles: true })), HAND_COPY),
};

const handCopyState = (f) => f.evaluate(() => {
	const open = [...window.PM7_SETTINGS_TOME.portal().querySelectorAll('.overlay, .drawer-wrap:not([data-closing])')];
	const copy = open.find((w) => w.querySelector('[data-doctor-copybox]'));
	const asker = open.find((w) => w.__asked);
	const mine = asker && asker.querySelector('[data-mine]');
	return {
		copy: !!copy,
		asker: !!asker,
		inert: !!asker && asker.inert,
		typed: mine ? mine.value : null,
		atButton: !!asker && asker.contains(document.activeElement) && /copy/i.test(document.activeElement.textContent),
	};
});

const layers = (f) => f.evaluate(() => {
	const portal = window.PM7_SETTINGS_TOME.portal();
	const open = [...portal.querySelectorAll('.overlay, .drawer-wrap:not([data-closing])')];
	const details = document.querySelector('#pm-settings-root .detail-inspector.is-open');
	const top = open.at(-1);
	const focused = document.activeElement;
	return {
		surfaces: open.length,
		copy: !!portal.querySelector('.drawer-wrap:not([data-closing]) [data-doctor-copybox]'),
		details: !!details,
		detailsInert: !!details && details.inert,
		focusInTop: !!top && top.contains(focused),
		focusInDetails: !!details && details.contains(focused),
		action: focused?.dataset?.action || '',
		focus: (focused?.getAttribute?.('aria-label') || focused?.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60),
	};
});

async function openDetails(walk) {
	await fresh(walk);
	await goPage(walk, { domain: 'code', ws: 'code-reference', tab: '' });
	const f = walk.f;
	await f.locator('[data-continuous-workspace-body="code-reference"] [data-action="setting-details"]:visible').first().click();
	await f.waitForSelector('#pm-settings-root .detail-inspector.is-open', { timeout: 8000 });
	await frames(f, 500);
	return f;
}

async function copyFromDetails(f) {
	await f.locator('.detail-inspector .o55-insp-tech summary').click();
	await f.locator('.detail-inspector [data-action="o55-copy-id"]').click();
	await f.waitForSelector('[data-doctor-copybox]', { timeout: 8000 });
	await frames(f, 500);
}

async function askOverDetails(f) {
	await f.evaluate(() => window.PM51.confirm('Remove it?', 'It goes from this list.', 'Remove', () => {}, true));
	await f.waitForSelector('.overlay .dialog', { timeout: 8000 });
	await frames(f, 300);
}

async function escape(walk) {
	await walk.t.page.keyboard.press('Escape');
	await frames(walk.f, 450);
	return layers(walk.f);
}

async function openMirrors(walk) {
	await fresh(walk);
	await goPage(walk, { domain: 'code', ws: 'code-reference', tab: '' });
	const f = walk.f;
	await f.evaluate(() => [...document.querySelectorAll('[data-continuous-workspace-body="code-reference"] button[data-action="run-setting-action"]')]
		.find((el) => /mirrors|registries/i.test(el.closest('.setting-row')?.textContent || '')).click());
	await f.waitForSelector('.drawer-wrap.is-open [data-action="pm51-o55-flow-add"]', { timeout: 8000 });
	await frames(f, 500);
	for (let i = 0; i < 3 && (await f.locator('.drawer-wrap:not([data-closing]) [data-action="pm51-o55-flow-remove"]').count()) < 2; i++) {
		for (const field of await f.locator('.drawer-wrap:not([data-closing]) input.o55-flow-in').all()) await field.fill(`mirror-${i}.example`);
		await f.locator('.drawer-wrap:not([data-closing]) [data-action="pm51-o55-flow-add"]').click();
		await frames(f, 500);
	}
	return f;
}

const removeButtons = (f) => f.locator('.drawer-wrap:not([data-closing]) [data-action="pm51-o55-flow-remove"]');

async function answerRemove(f, index, answer) {
	await removeButtons(f).nth(index).click();
	await f.waitForSelector('.overlay .dialog', { timeout: 8000 });
	await frames(f, 250);
	await f.locator(`.overlay .dialog-footer ${answer}`).click();
	await frames(f, 500);
	return layers(f);
}

export const tests = {
	'a removed button hands the focus to the one in its place': async (t) => {
		const walk = { t, f: await openApp(t), reopened: 0 };
		let f = await openMirrors(walk);
		const count = await removeButtons(f).count();
		const kept = await answerRemove(f, 0, '[data-action="close-overlay"]');
		await t.check('cancelled: the focus is back on the button that asked', kept.focusInTop && kept.action === 'pm51-o55-flow-remove', JSON.stringify(kept));
		const first = await answerRemove(f, 0, '.btn.primary');
		await t.check('one of several removed: the focus is on the remove button that took its place', (await removeButtons(f).count()) === count - 1 && first.focusInTop && first.action === 'pm51-o55-flow-remove', JSON.stringify(first));
		while ((await removeButtons(f).count()) > 1) await answerRemove(f, 0, '.btn.primary');
		const last = await answerRemove(f, 0, '.btn.primary');
		await t.check('the last one removed: the focus stays in the panel', last.surfaces === 1 && last.focusInTop, JSON.stringify(last));
	},
	'Escape over Details closes only what lies on top': async (t) => {
		const walk = { t, f: await openApp(t, true), sandbox: true, reopened: 0 };
		for (const [name, lay] of Object.entries({ 'the copy-by-hand panel': copyFromDetails, 'a question': askOverDetails })) {
			const f = await openDetails(walk);
			await lay(f);
			const under = await layers(f);
			await t.check(`${name} over Details: Details takes no input`, under.details && under.detailsInert && under.surfaces === 1, JSON.stringify(under));
			const one = await escape(walk);
			await t.check(`${name} over Details: Escape closes it and leaves Details`, one.surfaces === 0 && one.details && !one.detailsInert, JSON.stringify(one));
			const two = await escape(walk);
			await t.check(`${name} over Details: the next Escape closes Details`, !two.details, JSON.stringify(two));
		}
		const f = await openDetails(walk);
		await askOverDetails(f);
		await f.locator('.overlay .dialog-footer [data-action="close-overlay"]').click();
		await frames(f, 450);
		const closed = await layers(f);
		await t.check('a question closed by its button leaves Details open and live', closed.surfaces === 0 && closed.details && !closed.detailsInert, JSON.stringify(closed));
	},
	'leaving Settings with Details open and coming back': async (t) => {
		const walk = { t, f: await openApp(t), reopened: 0 };
		const f = await openDetails(walk);
		await f.locator('#tab-dashboard').click();
		await frames(f, 600);
		await f.locator('#tab-settings').click();
		await frames(f, 600);
		const back = await layers(f);
		await t.check('Details is open and live on the way back', back.details && !back.detailsInert, JSON.stringify(back));
		await f.locator('.detail-inspector').getByText('For experts').click();
		const closed = await escape(walk);
		await t.check('and Escape still closes it', !closed.details, JSON.stringify(closed));
		if (t.app.sandboxed(false)) await t.noConsoleErrors('console (sandbox focus policy)', { allow: [SANDBOX_FOCUS] });
		else await t.noConsoleErrors('console');
	},
	'a press on plain words keeps Escape working': async (t) => {
		const walk = { t, f: await openApp(t), reopened: 0 };
		let f = await openDetails(walk);
		await f.locator('.detail-inspector').getByText('For experts').click();
		await f.locator('.detail-inspector').getByText('Setting name', { exact: true }).click();
		const inDetails = await layers(f);
		const afterDetails = await escape(walk);
		await t.check('words in Details, then Escape: Details closes', inDetails.focusInDetails && !afterDetails.details, JSON.stringify({ inDetails, afterDetails }));
		f = await openMirrors(walk);
		await f.locator('.drawer-wrap:not([data-closing]) .pm51-panel-title').click();
		const inPanel = await layers(f);
		await removeButtons(f).first().click();
		await f.waitForSelector('.overlay .dialog', { timeout: 8000 });
		await frames(f, 250);
		await f.locator('.overlay .dialog-title').click();
		const inQuestion = await layers(f);
		const afterQuestion = await escape(walk);
		await t.check('words in a question, then Escape: the question closes and the panel stays', inQuestion.focusInTop && afterQuestion.surfaces === 1, JSON.stringify({ inQuestion, afterQuestion }));
		await t.page.keyboard.press('Shift+Tab');
		const back = await layers(f);
		await f.locator('.drawer-wrap:not([data-closing]) .pm51-panel-title').click();
		await t.page.keyboard.press('Shift+Tab');
		const fromWords = await layers(f);
		await t.check('words in a panel, then Shift+Tab: the focus stays in the panel', back.focusInTop && fromWords.focusInTop, JSON.stringify({ back, fromWords }));
		await f.locator('.drawer-wrap:not([data-closing]) .pm51-panel-title').click();
		const afterPanel = await escape(walk);
		await t.check('words in a panel, then Escape: the panel closes', inPanel.focusInTop && afterPanel.surfaces === 0, JSON.stringify({ inPanel, afterPanel }));
	},
	'the copy-by-hand panel leaves what it lies over as it was': async (t) => {
		for (const [from, show] of Object.entries(HAND_COPY_ASKERS)) {
			for (const [way, leave] of Object.entries(HAND_COPY_WAYS)) {
				await t.viewport(1440, 900);
				const f = await t.app.open({ sandbox: true, settleMs: 600 });
				await f.locator('#tab-settings').click();
				await f.waitForSelector('#pm-settings-root .domain-link[data-domain]', { timeout: 15000 });
				await show(f);
				await frames(f, 500);
				await f.evaluate(() => {
					const top = [...window.PM7_SETTINGS_TOME.portal().querySelectorAll('.overlay, .drawer-wrap:not([data-closing])')].pop();
					top.__asked = true;
					const mine = top.querySelector('[data-mine]');
					if (mine) mine.value = 'kept words';
				});
				await f.locator('[data-action="pm51-servers-copy-text"], [data-action="pm51-servers-pair-copy"]').last().click();
				await f.waitForSelector('[data-doctor-copybox]', { timeout: 8000 });
				await frames(f, 500);
				const during = await handCopyState(f);
				await leave(t, f);
				await frames(f, 500);
				const after = await handCopyState(f);
				const name = `over ${from}, left by ${way}`;
				await t.check(`${name}: what is under takes no input while the copy panel shows`, during.copy && during.asker && during.inert, JSON.stringify(during));
				await t.check(`${name}: it is there afterwards as it was`, !after.copy && after.asker && !after.inert && after.typed === during.typed && after.atButton, JSON.stringify(after));
			}
		}
		await t.noConsoleErrors('console (sandbox focus policy)', { allow: [SANDBOX_FOCUS] });
	},
	'a question asked from a panel lies over it': async (t) => {
		const walk = { t, f: await openApp(t), reopened: 0 };
		const found = t.args.questions ? questionsFrom(String(t.args.questions)) : await discover(walk);
		if (t.args.found) questionsTo(String(t.args.found), found);
		t.log(`pages ${found.pages}, presses ${found.presses}, reopened ${walk.reopened}, panel states ${found.panels}, questions from a panel ${found.asked.size}, from the page ${found.fromPage.size}`);
		for (const [id, q] of found.asked) t.log(`asked from a panel: ${id} | ${q.title}`);
		await t.check('the walk found questions asked from the page', found.fromPage.size >= 5, `${found.fromPage.size} found`);
		const chosen = (questions) => [...questions].filter(([, q]) => !t.args.title || q.title.includes(String(t.args.title)));
		for (const [id, q] of chosen(found.asked)) {
			t.log(`checking ${id} | ${q.title}`);
			const { problems, asked, fromPage } = await checkOverPanel(walk, q.path, q.step);
			if (fromPage) {
				found.asked.delete(id);
				found.fromPage.set(id, q);
				continue;
			}
			await t.check(`from a panel: ${q.title} [${id.split('|')[0]}]`, asked && !problems.length, problems.join('; '));
		}
		await t.check('the walk found questions asked from panels', found.asked.size >= 20, `${found.asked.size} asked with a panel open`);
		for (const [id, q] of chosen(found.fromPage)) {
			if (!(await replay(walk, q.path))) continue;
			const open = await ask(walk, q.path, q.step);
			if (!open.overlay) continue;
			await DISMISS.cancel(t, walk.f);
			await frames(walk.f, 60);
			const back = await walk.f.evaluate(() => window.__q.state());
			await t.check(`from the page: ${q.title} [${id.split('|')[0]}]`, !back.overlay && !back.drawer, JSON.stringify(back));
		}
		let refusedCount = 0;
		for (const [id, q] of chosen(found.asked)) {
			const { problems, refused } = await checkAnswer(walk, q.path, q.step);
			if (refused) refusedCount++;
			await t.check(`answered: ${q.title} [${id.split('|')[0]}]${refused ? ' (refused once first)' : ''}`, !problems.length, problems.join('; '));
		}
		t.log(`questions whose OK can be refused: ${refusedCount}`);
		if (t.app.sandboxed(false)) await t.noConsoleErrors('console (sandbox focus policy)', { allow: [SANDBOX_FOCUS] });
	},
};
