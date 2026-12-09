import { readFileSync } from 'node:fs';
import { appOpenUrl } from '../browser-check.config.mjs';
import { pageHref } from '../helpers/page-path.mjs';

const ID = 'planning.verification.lsp-gate-boundaries';
const GATE = 'planning.verification.lsp-gate';
const RULED = ['package', 'seam', 'lane'];
const LABELS = { package: 'Packages', seam: 'Seams', lane: 'Lanes' };
const RETIRED = { value: 'node', words: /^\s*(each\s+)?steps?\s*$/i, anywhere: /\bsteps?\b/i };
const INV = JSON.parse(readFileSync(new URL('../../../../Plans/settings_inventory.json', import.meta.url), 'utf8')).settings.find((s) => s.id === ID);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

const chipsOf = (id) => [...document.querySelectorAll(`[data-action="toggle-multi-setting"][data-setting="${id}"]`)]
	.filter((b) => b.getClientRects().length && b.checkVisibility({ opacityProperty: true, visibilityProperty: true }))
	.map((b) => ({ value: b.dataset.value, label: (b.innerText || '').replace(/\s+/g, ' ').trim(), pressed: b.getAttribute('aria-pressed') === 'true' }));

const storedValues = (id) => {
	try {
		const found = [];
		for (let i = 0; i < localStorage.length; i++) {
			let v = null;
			try { v = JSON.parse(localStorage.getItem(localStorage.key(i))); } catch (e) { v = null; }
			if (v && v.settings && typeof v.settings === 'object' && Object.prototype.hasOwnProperty.call(v.settings, id)) found.push(v.settings[id]);
		}
		return found;
	} catch (e) { return null; }
};

const valueOf = (f, id) => f.evaluate((i) => PM51.value(i), id);
const chipAt = (f, value) => f.locator(`[data-action="toggle-multi-setting"][data-setting="${ID}"][data-value="${value}"]:visible`).first();

async function openSettings(t, f) {
	await f.locator('#tab-settings').click({ timeout: 15000 });
	await f.locator('#pm-settings-root').first().waitFor({ timeout: 15000 });
	await t.settle();
}

async function gateOn(t, f, where) {
	await f.evaluate((id) => PM51.revealSetting(id), GATE);
	await sleep(1200);
	const gate = f.locator(`.toggle[role="switch"][data-setting="${GATE}"]:visible`).first();
	await t.check(`${where}: Settings draws the code health check switch (the walk is real)`, (await gate.count()) > 0, '', { hard: true });
	if ((await gate.getAttribute('aria-checked')) !== 'true') {
		await gate.scrollIntoViewIfNeeded();
		await gate.click({ timeout: 10000 });
		await sleep(700);
	}
	await t.check(`${where}: the code health check is on, so its boundaries row is drawn`, !!(await valueOf(f, GATE)), '', { hard: true });
}

async function showRow(t, f, where) {
	await f.evaluate((id) => PM51.revealSetting(id), ID);
	await sleep(1200);
	const chips = await f.evaluate(chipsOf, ID);
	t.log(`${where}: drawn chips ${JSON.stringify(chips)}`);
	await t.check(`${where}: the boundaries row is drawn as chips (the walk is real)`, chips.length > 0, '', { hard: true });
	return chips;
}

async function press(t, f, value, where) {
	const chip = chipAt(f, value);
	await t.check(`${where}: the ${value} chip can be pressed`, (await chip.count()) > 0, JSON.stringify(await f.evaluate(chipsOf, ID)), { hard: true });
	await chip.scrollIntoViewIfNeeded();
	await chip.click({ timeout: 10000 });
	await sleep(600);
}

async function aboutNow(t, f) {
	const about = f.locator(`#pm-settings-root .o55-about[data-setting="${ID}"]`).first();
	await t.check('the boundaries row has its About button (the walk is real)', (await about.count()) > 0, '', { hard: true });
	await about.scrollIntoViewIfNeeded().catch(() => {});
	await about.click({ timeout: 8000 });
	await f.waitForSelector('#panel-settings .detail-inspector .o55-insp-head', { timeout: 8000 });
	await t.settle();
	const now = await f.evaluate(() => {
		const box = document.querySelector('#panel-settings .detail-inspector .o55-insp-now');
		const text = (sel) => ((box && box.querySelector(sel)) || {}).textContent || '';
		return box ? { label: text('.o55-insp-now-label').trim(), value: text('.o55-insp-now-value').replace(/\s+/g, ' ').trim(), raw: box.getAttribute('data-o55-now') } : null;
	});
	await f.locator('#panel-settings .detail-inspector [data-action="close-details"]').click().catch(() => {});
	await sleep(350);
	return now;
}

async function priorSave(t, steps, where) {
	const href = appOpenUrl(pageHref(t.args.main), { stamp: Date.now(), count: 9001 });
	await t.goto(href, { settleMs: 300 });
	await t.until(`${where}: the main page is ready`, () => document.documentElement.getAttribute('data-pmr-ready') === '1' && !!window.PM_THEME, null, { timeout: 60000, hard: true });
	const m = t.root === t.page ? t.page.mainFrame() : t.root;
	await openSettings(t, m);
	await gateOn(t, m, where);
	const chips = await showRow(t, m, where);
	await t.check(`${where}: the main page still offers the step boundary (the old save is real)`, chips.some((c) => c.value === RETIRED.value), JSON.stringify(chips), { hard: true });
	for (const value of steps) await press(t, m, value, where);
	await sleep(800);
	return { value: await valueOf(m, ID), stored: await m.evaluate(storedValues, ID) };
}

async function reopenAfterMain(t, surface, steps, saved) {
	await t.viewport(1440, 900);
	await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout();
	const prior = await priorSave(t, steps, 'main');
	t.log(`main saved ${JSON.stringify(prior)}`);
	await t.check(`main saved ${JSON.stringify(saved)} with its own clicks (the old save is real)`, same(prior.value, saved) && Array.isArray(prior.stored) && prior.stored.some((v) => same(v, saved)), JSON.stringify(prior), { hard: true });

	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await openSettings(t, f);
	await t.check('the reopened project keeps the code health check on (main\'s save reached this page)', !!(await valueOf(f, GATE)), '', { hard: true });
	const chips = await showRow(t, f, 'reopened');
	return { f, chips, value: await valueOf(f, ID) };
}

export const tests = {};
for (const surface of ['normal', 'sandbox']) {
	const skip = async (t) => { if (t.app.surfaces().includes(surface)) return false; await t.check(`${surface} surface not asked for`, true); return true; };
	const reopenSkip = async (t) => {
		if (await skip(t)) return true;
		if (surface === 'sandbox') {
			await t.viewport(1440, 900);
			const f = await t.app.open({ sandbox: true });
			const store = await f.evaluate(() => ({ persistent: !!(window.PM7_SETTINGS_STORE && PM7_SETTINGS_STORE.persistent), local: (() => { try { return typeof localStorage.length === 'number'; } catch (e) { return false; } })() }));
			await t.check('T3\'s preview keeps no storage, so a project saved on one page never reaches the next (the reopen case cannot happen on this surface)', !store.persistent && !store.local, JSON.stringify(store));
			return true;
		}
		if (!t.args.main) { await t.check('the reopen case needs a page from before FO-256 that still offers the step boundary: pass --set main=<that build> (the kit README builds it from 07478bebd1)', false, 'no --set main= was given, so this case did not run and cannot pass'); return true; }
		return false;
	};

	tests[`a fresh row offers package, seam and lane (${surface})`] = async (t) => {
		if (await skip(t)) return;
		await t.check(`the plans' inventory offers exactly package, seam and lane for ${ID}`, !!INV && same([...INV.options].sort(), [...RULED].sort()), JSON.stringify(INV && INV.options), { hard: true });

		await t.viewport(1440, 900);
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout();
		await openSettings(t, f);

		const ref = await f.evaluate((id) => {
			const row = Object.values((window.PM12_REFERENCE && PM12_REFERENCE.byCat) || {}).flatMap((c) => c.settings || []).find((s) => s.id === id);
			return row ? { options: row.options, default: row.default, search: row.search, labels: (row.options || []).map((o) => PM51.valueLabel(id, o)) } : null;
		}, ID);
		t.log(`reference row: ${JSON.stringify(ref)}`);
		await t.check(`the page's Settings reference knows ${ID} (the walk is real)`, !!ref, '', { hard: true });
		await t.check('the reference offers the inventory\'s options in its order', same(ref.options, INV.options), `page ${JSON.stringify(ref.options)}; inventory ${JSON.stringify(INV.options)}`);
		await t.check('the reference keeps the inventory\'s default', same(ref.default, INV.default), `page ${JSON.stringify(ref.default)}; inventory ${JSON.stringify(INV.default)}`);
		await t.check(`the reference no longer offers "${RETIRED.value}"`, !ref.options.includes(RETIRED.value) && !(ref.search || []).some((s) => /\bnode\b/i.test(s)), JSON.stringify(ref));
		await t.check('each option reads as its ruled label', same(ref.labels, INV.options.map((o) => LABELS[o])), `page ${JSON.stringify(ref.labels)}`);

		await gateOn(t, f, 'fresh');
		const chips = await showRow(t, f, 'fresh');
		await t.check('the row offers Packages, Seams and Lanes, in the inventory\'s order', same(chips.map((c) => c.label), INV.options.map((o) => LABELS[o])) && same(chips.map((c) => c.value), INV.options), JSON.stringify(chips));
		await t.check('no chip is the retired step boundary', !chips.some((c) => c.value === RETIRED.value || RETIRED.words.test(c.label)), JSON.stringify(chips));
		await t.check('only the default (Seams) is on before any change', same(chips.filter((c) => c.pressed).map((c) => c.value), INV.default), JSON.stringify(chips));

		await press(t, f, 'lane', 'fresh');
		const on = await valueOf(f, ID);
		const after = await f.evaluate(chipsOf, ID);
		await t.check('pressing Lanes turns the lane boundary on and saves it', Array.isArray(on) && on.includes('lane') && on.includes('seam') && after.find((c) => c.value === 'lane')?.pressed === true, `value ${JSON.stringify(on)}; chips ${JSON.stringify(after)}`);
		await press(t, f, 'lane', 'fresh');
		const off = await valueOf(f, ID);
		await t.check('pressing Lanes again turns it off and leaves Seams on', Array.isArray(off) && same(off, INV.default), JSON.stringify(off));
	};

	tests[`pressing the last boundary that is on keeps it on (${surface})`] = async (t) => {
		if (await skip(t)) return;
		await t.viewport(1440, 900);
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout();
		await openSettings(t, f);
		await gateOn(t, f, 'fresh');
		const chips = await showRow(t, f, 'fresh');
		await t.check('only Seams is on before the press (the last one on is the one pressed)', same(chips.filter((c) => c.pressed).map((c) => c.value), ['seam']), JSON.stringify(chips), { hard: true });
		await press(t, f, 'seam', 'fresh');
		const value = await valueOf(f, ID);
		const after = await f.evaluate(chipsOf, ID);
		const said = await f.evaluate(() => [...document.querySelectorAll('.toast, [class*="toast"]')].map((n) => (n.innerText || '').replace(/\s+/g, ' ').trim()).filter(Boolean).join(' | '));
		t.log(`after the press: value ${JSON.stringify(value)}; chips ${JSON.stringify(after)}; toasts ${said}`);
		await t.check('with the check on, the last boundary is not turned off: the saved value is still Seams', same(value, ['seam']), JSON.stringify(value));
		await t.check('the Seams chip is still pressed after the press', after.find((c) => c.value === 'seam')?.pressed === true && after.filter((c) => c.pressed).length === 1, JSON.stringify(after));
		await t.check('the page says why the press was refused (at least one must stay on)', /at least one/i.test(said), said);
	};

	tests[`a project main saved with only the step boundary reopens on the default (${surface})`] = async (t) => {
		if (await reopenSkip(t)) return;
		const { f, chips, value } = await reopenAfterMain(t, surface, ['node', 'seam'], ['node']);
		await t.check('the reopened row offers no step chip', !chips.some((c) => c.value === RETIRED.value || RETIRED.words.test(c.label)), JSON.stringify(chips));
		await t.check('a value holding only the retired step boundary is not current: the row reads its default, Seams', same(value, INV.default) && same(chips.filter((c) => c.pressed).map((c) => c.value), INV.default), `value ${JSON.stringify(value)}; chips ${JSON.stringify(chips)}`);
		await t.check('the step boundary is never read as Lanes', !(Array.isArray(value) && value.includes('lane')) && chips.find((c) => c.value === 'lane')?.pressed !== true, `value ${JSON.stringify(value)}; chips ${JSON.stringify(chips)}`);
		const now = await aboutNow(t, f);
		t.log(`About now: ${JSON.stringify(now)}`);
		await t.check('About shows Seams as the current value, not Each step', !!now && /seams/i.test(now.value) && !RETIRED.anywhere.test(now.value) && !/node/.test(String(now.raw)), JSON.stringify(now));
		const stored = await f.evaluate(storedValues, ID);
		await t.check('the stored project no longer holds the step boundary', Array.isArray(stored) && !stored.some((v) => Array.isArray(v) && v.includes(RETIRED.value)), JSON.stringify(stored));
		await press(t, f, 'lane', 'reopened');
		const lanes = await valueOf(f, ID);
		await t.check('pressing Lanes then saves Seams and Lanes, never the step boundary', same(lanes, ['seam', 'lane']), JSON.stringify(lanes));
	};

	tests[`a project main saved with steps and seams reopens keeping seams (${surface})`] = async (t) => {
		if (await reopenSkip(t)) return;
		const { f, chips, value } = await reopenAfterMain(t, surface, ['node'], ['seam', 'node']);
		await t.check('the reopened row offers no step chip', !chips.some((c) => c.value === RETIRED.value || RETIRED.words.test(c.label)), JSON.stringify(chips));
		await t.check('the mixed value keeps its valid choice and drops the step boundary: Seams is on, alone', same(value, ['seam']) && same(chips.filter((c) => c.pressed).map((c) => c.value), ['seam']), `value ${JSON.stringify(value)}; chips ${JSON.stringify(chips)}`);
		const now = await aboutNow(t, f);
		t.log(`About now: ${JSON.stringify(now)}`);
		await t.check('About shows Seams, not Each step', !!now && /seams/i.test(now.value) && !RETIRED.anywhere.test(now.value) && !/node/.test(String(now.raw)), JSON.stringify(now));
		const stored = await f.evaluate(storedValues, ID);
		await t.check('the stored project keeps Seams without the step boundary', Array.isArray(stored) && stored.length > 0 && stored.every((v) => same(v, ['seam'])), JSON.stringify(stored));
		await press(t, f, 'lane', 'reopened');
		const lanes = await valueOf(f, ID);
		await t.check('pressing Lanes then saves Seams and Lanes, never the step boundary', same(lanes, ['seam', 'lane']), JSON.stringify(lanes));
	};
}
