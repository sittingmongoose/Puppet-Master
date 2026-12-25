import { LOOKS } from '../browser-check.config.mjs';
import { lookFilter } from '../helpers/look-filter.mjs';

const WIDTHS = [[740, 900], [800, 900], [860, 900], [1100, 900], [1280, 900]];
const SANDBOX_FOCUS = /Permissions policy violation: focus-without-user-activation/;

const settle = (t, ms = 180) => t.page.waitForTimeout(ms);
const frames = (f, ms = 40) => f.evaluate((ms) => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(done, ms)))), ms);

async function setLook(t, f, look) {
	const [family, mode] = look.split('-');
	await t.viewport(1440, 900);
	await f.evaluate(() => window.PM51.go('general', 'app-input'));
	await f.waitForSelector('select[data-setting="general.visual.theme"]', { state: 'attached', timeout: 15000 });
	await settle(t, 450);
	for (const [setting, value] of [
		['general.visual.theme', family === 'nier' ? 'NieR' : family[0].toUpperCase() + family.slice(1)],
		['general.visual.theme-mode', mode === 'light' ? 'Light' : 'Dark'],
	]) {
		const trigger = f.locator(`select[data-setting="${setting}"]`).locator('..').locator('.pm51-dd-trigger').first();
		const labels = await f.locator(`select[data-setting="${setting}"] option`).allTextContents();
		const name = labels.includes(value) ? value : `${value} ${mode === 'light' ? 'Light' : 'Dark'}`;
		await trigger.scrollIntoViewIfNeeded();
		await trigger.click();
		await f.getByRole('option', { name, exact: true }).click({ timeout: 8000 });
		await f.locator('.pm51-dd-list').waitFor({ state: 'hidden', timeout: 8000 }).catch(() => {});
		await f.waitForFunction(() => !(window.PM_LOOK_COVERED && window.PM_LOOK_COVERED()) && !(window.PM_THEME_TRANSITION && window.PM_THEME_TRANSITION.busy && window.PM_THEME_TRANSITION.busy()), null, { timeout: 15000 }).catch(() => {});
		await settle(t, 350);
	}
	await f.waitForFunction(([fam, m]) => {
		const root = document.documentElement;
		const nier = root.getAttribute('data-o55-nier') === 'on';
		const theme = root.getAttribute('data-theme') || '';
		return fam === 'nier' ? nier && theme.endsWith(`-${m}`) : !nier && theme === `${fam}-${m}`;
	}, [family, mode], { timeout: 15000 });
}

async function goPage(f, page) {
	await f.evaluate((p) => window.PM51.go(p.domain, p.ws), page);
	if (page.ws) {
		await f.waitForSelector(`[data-continuous-workspace-body="${page.ws}"][data-workspace-mounted="true"]`, { timeout: 15000 });
		await f.evaluate((p) => {
			const tab = p.tab && document.querySelector(`[data-continuous-workspace-body="${p.ws}"] .manager-tab[data-tab="${p.tab}"]`);
			if (tab && !tab.classList.contains('active')) tab.click();
		}, page);
		await f.waitForFunction((p) => {
			if (document.querySelector('.tab-swap-a, .tab-swap-b')) return false;
			const manager = document.querySelector(`[data-continuous-workspace-body="${p.ws}"] .pm51-mgr`);
			if (!manager) return true;
			if (manager.querySelectorAll(':scope > .manager-body').length !== 1) return false;
			const active = manager.querySelector(':scope > .pm51-tabs .manager-tab.active');
			return !p.tab || (!!active && active.getAttribute('data-tab') === p.tab);
		}, page, { timeout: 8000 });
		await f.evaluate((p) => {
			const body = document.querySelector(`[data-continuous-workspace-body="${p.ws}"]`);
			for (const d of body.querySelectorAll('details.pm51-advanced')) d.open = true;
			if (window.PM51.fillDisclosure) window.PM51.fillDisclosure(body);
		}, page);
	}
	await frames(f, 60);
	await f.evaluate(() => Promise.allSettled(document.getElementById('panel-settings').getAnimations({ subtree: true })
		.filter((a) => Number.isFinite(a.effect?.getComputedTiming().endTime)).map((a) => a.finished)));
	await frames(f, 60);
}

async function listPages(f) {
	const pages = [{ domain: 'home', ws: '', tab: '' }];
	const domains = await f.evaluate(() => [...new Set([...document.querySelectorAll('#pm-settings-root .domain-link[data-domain]')].map((el) => el.getAttribute('data-domain')))]);
	for (const domain of domains) {
		await f.evaluate((d) => window.PM51.go(d, '__domain__'), domain);
		await frames(f, 150);
		const spaces = await f.evaluate(() => [...document.querySelectorAll('#pm-settings-root .workspace-tab[data-workspace]')].map((el) => el.getAttribute('data-workspace')));
		for (const ws of spaces) {
			await goPage(f, { domain, ws, tab: '' });
			const tabs = await f.evaluate((w) => [...document.querySelectorAll(`[data-continuous-workspace-body="${w}"] .manager-tab[data-tab]`)].map((el) => el.getAttribute('data-tab')), ws);
			for (const tab of tabs.length ? tabs : ['']) pages.push({ domain, ws, tab });
		}
	}
	return pages;
}

const OUT_OF_REACH = (ws) => {
	const CONTROL = 'button, a[href], input:not([type="hidden"]), select, textarea, summary, [role="switch"], [role="button"], [role="tab"], [role="combobox"]';
	const WORDS = '.setting-label, .setting-description, .pm51-row-label, .rf-policy-h';
	const NAMES = '.setting-label, .pm51-row-label, .pm51-item-title, .pm51-acc-title';
	const panel = document.getElementById('panel-settings');
	const space = panel.querySelector(`[data-continuous-workspace-body="${ws}"]`);
	if (space) {
		for (const d of space.querySelectorAll('details.pm51-advanced')) d.open = true;
		if (window.PM51.fillDisclosure) window.PM51.fillDisclosure(space);
	}
	const bounds = panel.getBoundingClientRect();
	const shown = (el) => {
		if (!el.getClientRects().length || !el.checkVisibility() || el.closest('[inert], [aria-hidden="true"]')) return false;
		const box = el.getBoundingClientRect();
		if (box.width < 2 || box.height < 2) return false;
		for (let at = el; at && at !== panel; at = at.parentElement) {
			const style = getComputedStyle(at);
			if (style.visibility === 'hidden' || parseFloat(style.opacity) < 0.02) return false;
		}
		return true;
	};
	const name = (el) => `${el.tagName.toLowerCase()} "${(el.getAttribute('aria-label') || el.textContent || el.value || '').replace(/\s+/g, ' ').trim().slice(0, 40)}"`;
	const scrollsSideways = (el) => {
		for (let at = el.parentElement; at && at !== panel; at = at.parentElement) {
			const overflow = getComputedStyle(at).overflowX;
			if ((overflow === 'auto' || overflow === 'scroll') && at.scrollWidth > at.clientWidth) return true;
		}
		return false;
	};
	const outside = (el) => {
		const box = el.getBoundingClientRect();
		return box.right <= bounds.left + 1 || box.left >= bounds.right - 1;
	};
	const parked = (el) => {
		for (let at = el; at && at !== panel; at = at.parentElement) if (['absolute', 'fixed'].includes(getComputedStyle(at).position) && outside(at)) return true;
		return false;
	};
	const inView = (el) => {
		const home = el.closest('[data-continuous-workspace-body]');
		return !home || home.dataset.continuousWorkspaceBody === ws;
	};
	const controls = [...panel.querySelectorAll(CONTROL)].filter((el) => inView(el) && shown(el) && !parked(el));
	const faults = new Set();
	for (const el of controls) {
		const box = el.getBoundingClientRect();
		const past = Math.max(box.right - bounds.right, bounds.left - box.left);
		if (past > 1 && !scrollsSideways(el)) faults.add(`past the panel by ${Math.round(past)}px: ${name(el)}`);
	}
	const sidewaysAt = [...panel.querySelectorAll('*')].filter((el) => el.scrollLeft).map((el) => [el, el.scrollLeft]);
	const bring = (el, block) => {
		el.scrollIntoView({ block, inline: 'nearest', behavior: 'instant' });
		for (let at = el.parentElement; at && at !== panel.parentElement; at = at.parentElement) if (at.scrollLeft && !sidewaysAt.some(([s]) => s === at)) at.scrollLeft = 0;
	};
	const overAt = (el, x, y) => {
		const hit = document.elementFromPoint(x, y);
		if (!hit || !panel.contains(hit) || el.contains(hit) || hit.contains(el)) return null;
		const other = hit.closest(CONTROL);
		if (!other || other.contains(el) || el.contains(other) || !shown(other)) return null;
		const dropdown = el.closest('.pm51-dd');
		return dropdown && dropdown.contains(other) ? null : other;
	};
	const probe = (el, box) => {
		const y = box.top + box.height / 2;
		for (const x of [box.left + 3, box.left + box.width / 4, box.left + box.width / 2, box.left + (box.width * 3) / 4, box.right - 3]) {
			const other = overAt(el, x, y);
			if (other) return other;
		}
		return null;
	};
	const covered = (el, boxes, what) => {
		let other = null;
		for (const block of ['center', 'end', 'start']) {
			bring(el, block);
			other = boxes().map((box) => probe(el, box)).find(Boolean) || null;
			if (!other) return;
		}
		faults.add(`${name(other)} lies over ${what} ${name(el)} in ${el.closest('[data-continuous-workspace-body]')?.dataset.continuousWorkspaceBody || ''}`);
	};
	for (const el of controls) covered(el, () => [el.getBoundingClientRect()], 'the control');
	for (const el of [...panel.querySelectorAll(WORDS)].filter((el) => inView(el) && shown(el) && !parked(el))) {
		covered(el, () => [...el.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim()).flatMap((node) => {
			const range = document.createRange();
			range.selectNodeContents(node);
			return [...range.getClientRects()];
		}), 'the words');
	}
	const textRects = (root, skip) => {
		const rects = [];
		const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
		for (let node = walker.nextNode(); node; node = walker.nextNode()) {
			if (!node.textContent.trim() || (skip && skip.contains(node)) || !shown(node.parentElement)) continue;
			const range = document.createRange();
			range.selectNodeContents(node);
			rects.push(...range.getClientRects());
		}
		return rects;
	};
	const clippedBy = (el, rect) => {
		for (let at = el; at && at !== panel; at = at.parentElement) {
			const overflow = getComputedStyle(at).overflowX;
			const box = at.getBoundingClientRect();
			if ((overflow === 'hidden' || overflow === 'clip') && (rect.right > box.right + 1 || rect.left < box.left - 1)) return true;
		}
		return false;
	};
	const meet = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1;
	for (const el of panel.querySelectorAll(NAMES)) {
		if (!inView(el) || !el.textContent.trim() || !el.getClientRects().length || el.closest('[inert], [aria-hidden="true"]') || parked(el)) continue;
		if (getComputedStyle(el).visibility === 'hidden') continue;
		const words = textRects(el);
		const label = `name "${el.textContent.replace(/\s+/g, ' ').trim().slice(0, 40)}"`;
		if (words.some((rect) => clippedBy(el, rect))) faults.add(`cut short: ${label}`);
		const row = el.parentElement.parentElement || el.parentElement;
		const others = textRects(row, el);
		if (words.some((rect) => others.some((other) => meet(rect, other)))) faults.add(`drawn over other words: ${label}`);
	}
	return [...faults];
};

export const tests = {
	'no control lies over another, none leaves the panel and no name is cut short': async (t) => {
		const looks = lookFilter(t.args, { fallback: LOOKS });
		const sizes = String(t.args.widths || '').split(',').filter(Boolean).map((s) => s.split('x').map(Number));
		await t.viewport(1440, 900);
		const f = await t.app.open({ sandbox: t.app.sandboxed(false), settleMs: 900 });
		await f.locator('#tab-settings').click();
		await f.waitForSelector('#pm-settings-root .domain-link[data-domain]', { timeout: 15000 });
		await f.addStyleTag({ content: '#panel-settings * { content-visibility: visible !important; }' });
		const pages = await listPages(f);
		await t.check('every settings space was listed', pages.length >= 50, `${pages.length} pages`);
		const wanted = t.args.pages ? String(t.args.pages).split(',') : null;
		const chosen = pages.filter((page) => !wanted || wanted.includes(page.ws));
		for (const look of looks) {
			await setLook(t, f, look);
			for (const [w, h] of sizes.length ? sizes : WIDTHS) {
				await t.viewport(w, h);
				await settle(t, 350);
				const faults = [];
				for (const page of chosen) {
					await goPage(f, page);
					for (const fault of await f.evaluate(OUT_OF_REACH, page.ws)) faults.push(`${page.ws || page.domain}:${page.tab} ${fault}`);
				}
				for (const fault of faults) t.log(`${look} ${w}: ${fault}`);
				await t.check(`${look} at ${w}: every control can be seen and pressed`, !faults.length, `${faults.length} faults, first: ${faults.slice(0, 3).join(' | ')}`);
			}
		}
		if (t.app.sandboxed(false)) await t.noConsoleErrors('console (sandbox focus policy)', { allow: [SANDBOX_FOCUS] });
	},
};
