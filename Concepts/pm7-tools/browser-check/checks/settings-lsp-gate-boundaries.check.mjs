import { readFileSync } from 'node:fs';

const ID = 'planning.verification.lsp-gate-boundaries';
const GATE = 'planning.verification.lsp-gate';
const RULED = ['package', 'seam', 'lane'];
const LABELS = { package: 'Packages', seam: 'Seams', lane: 'Lanes' };
const RETIRED = { value: 'node', words: /^\s*(each\s+)?steps?\s*$/i };
const INV = JSON.parse(readFileSync(new URL('../../../../Plans/settings_inventory.json', import.meta.url), 'utf8')).settings.find((s) => s.id === ID);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

const chipsOf = (id) => [...document.querySelectorAll(`[data-action="toggle-multi-setting"][data-setting="${id}"]`)]
	.filter((b) => b.getClientRects().length && b.checkVisibility({ opacityProperty: true, visibilityProperty: true }))
	.map((b) => ({ value: b.dataset.value, label: (b.innerText || '').replace(/\s+/g, ' ').trim(), pressed: b.getAttribute('aria-pressed') === 'true' }));

export default async function (t) {
	await t.check(`the plans' inventory offers exactly package, seam and lane for ${ID}`, !!INV && same([...INV.options].sort(), [...RULED].sort()), JSON.stringify(INV && INV.options), { hard: true });

	await t.viewport(1440, 900);
	const f = await t.app.open();
	await t.app.resetLayout();
	await f.locator('#tab-settings').click({ timeout: 15000 });
	await f.locator('#pm-settings-root').first().waitFor({ timeout: 15000 });
	await t.settle();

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

	await f.evaluate((id) => PM51.revealSetting(id), GATE);
	await sleep(1200);
	const gate = f.locator(`.toggle[role="switch"][data-setting="${GATE}"]:visible`).first();
	await t.check('Settings draws the code health check switch (the walk is real)', (await gate.count()) > 0, '', { hard: true });
	if ((await gate.getAttribute('aria-checked')) !== 'true') {
		await gate.scrollIntoViewIfNeeded();
		await gate.click({ timeout: 10000 });
		await sleep(700);
	}
	await t.check('the code health check is on, so its boundaries row is drawn', !!(await f.evaluate((id) => PM51.value(id), GATE)), '', { hard: true });

	await f.evaluate((id) => PM51.revealSetting(id), ID);
	await sleep(1200);
	const chips = await f.evaluate(chipsOf, ID);
	t.log(`drawn chips: ${JSON.stringify(chips)}`);
	await t.check('the boundaries row is drawn as chips (the walk is real)', chips.length > 0, '', { hard: true });
	await t.check('the row offers Packages, Seams and Lanes, in the inventory\'s order', same(chips.map((c) => c.label), INV.options.map((o) => LABELS[o])) && same(chips.map((c) => c.value), INV.options), JSON.stringify(chips));
	await t.check('no chip is the retired step boundary', !chips.some((c) => c.value === RETIRED.value || RETIRED.words.test(c.label)), JSON.stringify(chips));
	await t.check('only the default (Seams) is on before any change', same(chips.filter((c) => c.pressed).map((c) => c.value), INV.default), JSON.stringify(chips));

	const lanes = f.locator(`[data-action="toggle-multi-setting"][data-setting="${ID}"][data-value="lane"]:visible`).first();
	await t.check('the Lanes chip can be pressed', (await lanes.count()) > 0, JSON.stringify(chips), { hard: true });
	await lanes.scrollIntoViewIfNeeded();
	await lanes.click({ timeout: 10000 });
	await sleep(600);
	const on = await f.evaluate((id) => PM51.value(id), ID);
	const after = await f.evaluate(chipsOf, ID);
	await t.check('pressing Lanes turns the lane boundary on and saves it', Array.isArray(on) && on.includes('lane') && on.includes('seam') && after.find((c) => c.value === 'lane')?.pressed === true, `value ${JSON.stringify(on)}; chips ${JSON.stringify(after)}`);
	await lanes.click({ timeout: 10000 });
	await sleep(600);
	const off = await f.evaluate((id) => PM51.value(id), ID);
	await t.check('pressing Lanes again turns it off and leaves Seams on', Array.isArray(off) && same(off, INV.default), JSON.stringify(off));
}
