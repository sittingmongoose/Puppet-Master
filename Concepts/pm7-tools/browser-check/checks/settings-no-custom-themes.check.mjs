// FO-254 (Jared, 2026-11-28, relayed by pm7-build; DL-2607 on stream C's branch: "We arent going to support custom themes
// outside of the controls we have in settings."): custom themes are gone from PM7's Settings. PM7 drew them as one
// action row, "Your own themes" (general.visual.manage-custom-themes: Manage your themes, a list of your themes and Add a
// theme, standing in for Plans' Open themes folder, Create theme, Import theme and Export theme), and "Start custom
// themes from" (general.visual.custom-theme-base), under App & Input's More options in a "Custom themes" section.
// Rows: (1) neither id is placed (PM51.placement.audit), and asking Settings to reveal either finds nothing and draws
// no row; (2) Settings Search, typed as a person types it, for each of the phrases below: no result names either id and
// no result's drawn text is custom-theme text; (3) App & Input, every More options opened: no row of either id, and no
// custom-theme text anywhere in the page's drawn text (Settings and the rest of the page); (4) the built-in looks stay:
// Settings' Theme row still offers Basic, Friendly, Glass, Retro and NieR; (5) pm-fo-lead, relaying Jared (1:13 PM EST,
// 2026-11-28: keep and keep supporting every existing appearance control, FO-254 removes only user-made theme files):
// the other appearance controls are all still drawn and work. Theme, Light or dark, Accent color, Spacing, Text size and
// App font are each revealed, changed by their own control (the dropdown's option, the option drawn in the row, or the number typed), and each change
// is saved (PM51.value) and changes what the page paints (html's attributes and inline style, or the computed accent,
// font family or font size).
// The page still carries both rows in the concept's base Settings data, whatever Plans/settings_inventory.json says (the
// concept's placement retire_ids keeps them drawn nowhere and found by no search, before and after DL-2607 lands). Both surfaces. Fails on main before 2026-11-28; passes on the FO-254 branch.
const IDS = ['general.visual.manage-custom-themes', 'general.visual.custom-theme-base'];
const PHRASES = ['custom theme', 'your own themes', 'Start custom themes from', 'Manage your themes', 'themes folder', 'theme file', 'create theme', 'import theme', 'export theme', 'Manage Custom Themes', 'Custom Theme Starting Point'];
/* custom-theme text, as the retired rows, their flow and the Plans buttons word it */
const CUSTOM = /custom[- ]?themes?|your own themes?|own theme files?|theme files?|themes folder|manage your themes|add a theme|your themes|create (a |new )?theme|import (a )?theme\b|export (a |this )?theme|open (the )?themes? folder|start custom themes/i;
/* the appearance controls that stay, the value each is changed to, and how it is set */
const KEEP = [
	{ id: 'general.visual.theme', to: 'Glass', kind: 'select' },
	{ id: 'general.visual.theme-mode', to: 'Light', kind: 'select' },
	{ id: 'general.visual.accent-color', to: 'Rose', kind: 'select' },
	{ id: 'general.visual.interface-density', to: 'Compact', kind: 'select' },
	{ id: 'general.visual.font-size', to: '17', kind: 'number' },
	/* its dropdown names the choices by what they do: whichever is not the current one */
	{ id: 'general.visual.app-font', kind: 'select', alts: [{ to: 'System Fonts', label: "My computer's fonts" }, { to: 'Orbitron + Rajdhani (Retro)', label: "The theme's own fonts" }] },
];
/* what the page paints that an appearance change moves */
const PAINT = () => {
	const h = document.documentElement, cs = getComputedStyle(h), b = getComputedStyle(document.body);
	const row = document.querySelector('#pm-settings-root .setting-row, #pm-settings-root [id^="setting-"]');
	return JSON.stringify({ attrs: [...h.attributes].filter((a) => a.name !== 'style').map((a) => a.name + '=' + a.value).sort(), style: h.getAttribute('style') || '',
		accent: cs.getPropertyValue('--accent').trim(), font: b.fontFamily, size: b.fontSize, rowPad: row ? getComputedStyle(row).paddingTop + ' ' + row.getBoundingClientRect().height : '' });
};
/* a saved value matches the value it was changed to: a choice control's value may carry a mode after it or word it
   differently, but a number control's is that number exactly (Text size takes values between 10 and 24, so 17.5 saves
   as 17.5 and must not pass as 17) */
const SAVED = (c, was, now) => String(now) !== String(was) && (c.kind === 'number' ? String(now) === c.to
	: String(now) === c.to || String(now).startsWith(c.to) || String(now).toLowerCase().replace(/[^a-z0-9]/g, '') === c.to.toLowerCase().replace(/[^a-z0-9]/g, '') || Number(now) === Number(c.to));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function settings(t, surface) {
	await t.viewport(1440, 900);
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout();
	await f.locator('#tab-settings').click({ timeout: 15000 });
	await f.locator('#pm-settings-root').first().waitFor({ timeout: 15000 });
	await t.settle();
	await sleep(600);
	return f;
}
const drawnRow = (f, id) => f.evaluate((i) => { const el = document.querySelector(`[id="setting-${i}"], [data-setting-id="${i}"], [data-setting="${i}"]`); return el ? { tag: el.tagName, text: (el.innerText || '').slice(0, 160), shown: el.getClientRects().length > 0 } : null; }, id);

export const tests = {};
for (const surface of ['normal', 'sandbox']) {
	const T = (name, fn) => { tests[`${name} (${surface})`] = async (t) => { if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; } await fn(t); }; };

	T('FO-254 custom themes are gone from Settings', async (t) => {
		const f = await settings(t, surface);
		/* (1) placement and reveal */
		const audit = await f.evaluate((ids) => { const a = window.PM51 && PM51.placement && PM51.placement.audit ? PM51.placement.audit() : null; return a ? { placed: a.placed, retiredIds: a.retiredIds.filter((x) => ids.includes(x)) } : null; }, IDS);
		t.log(`placement audit: ${JSON.stringify(audit)}`);
		for (const id of IDS) {
			const placed = await f.evaluate((i) => { try { return !!(window.PM51 && PM51.placement && PM51.placement.where && PM51.placement.where(i)); } catch (_) { return null; } }, id);
			const asked = await f.evaluate((i) => { try { return PM51.revealSetting(i); } catch (e) { return 'threw ' + e; } }, id);
			await sleep(1800);
			const row = await drawnRow(f, id);
			await t.check(`(1) Settings cannot reveal ${id}: no row is drawn`, asked !== true && !row, `revealSetting said ${JSON.stringify(asked)}; placement.where ${JSON.stringify(placed)}; row ${JSON.stringify(row)}`);
		}
		/* (2) Settings Search, typed */
		for (const phrase of PHRASES) {
			const input = f.locator('#pm-settings-root [data-global-search]:visible').first();
			await input.click();
			await input.fill('');
			await input.type(phrase, { delay: 12 });
			await sleep(700);
			const res = await f.evaluate(() => [...document.querySelectorAll('.search-results .search-result')].filter((el) => el.getClientRects().length).map((el) => ({ text: (el.innerText || '').replace(/\s+/g, ' ').trim(), payload: el.getAttribute('data-search-payload') || '' })));
			const named = res.filter((r) => IDS.some((id) => r.payload.includes(id)));
			const worded = res.filter((r) => CUSTOM.test(r.text));
			t.log(`search "${phrase}": ${res.length} results: ${res.slice(0, 5).map((r) => r.text.slice(0, 70)).join(' | ')}`);
			await t.check(`(2) Search "${phrase}": no result is a custom-theme row or says custom-theme words`, named.length === 0 && worded.length === 0, JSON.stringify({ named: named.map((r) => r.text.slice(0, 100)), worded: worded.map((r) => r.text.slice(0, 100)) }));
			await input.fill('');
			await sleep(200);
		}
		await t.page.keyboard.press('Escape').catch(() => {});
		/* (3) App & Input with every More options open, and the whole page's drawn text */
		await f.evaluate(() => PM51.revealSetting('general.visual.theme'));
		await f.waitForSelector('[id="setting-general.visual.theme"], select[data-setting="general.visual.theme"]', { state: 'attached', timeout: 15000 });
		await t.settle();
		await sleep(800);
		const opened = await f.evaluate(() => { const d = [...document.querySelectorAll('#pm-settings-root details.pm51-advanced')]; d.forEach((x) => { x.open = true; }); return d.length; });
		await sleep(800);
		const page = await f.evaluate((ids) => {
			const sc = document.querySelector('#settings-document') || document.querySelector('#pm-settings-root');
			const sections = [...(sc ? sc.querySelectorAll('h2, h3, .section-title, .pm51-section-title') : [])].map((h) => (h.innerText || '').trim()).filter(Boolean);
			return { rows: ids.filter((i) => document.querySelector(`[id="setting-${i}"], [data-setting-id="${i}"], [data-setting="${i}"]`)), sections, settingsText: sc ? sc.innerText : '', pageText: document.body.innerText };
		}, IDS);
		t.log(`App & Input: ${opened} More options opened; sections: ${page.sections.join(' | ')}`);
		await t.check('(3) App & Input has a More options to open (the walk is real)', opened > 0, String(opened), { hard: true });
		await t.check('(3) App & Input draws no custom-theme row', page.rows.length === 0, JSON.stringify(page.rows));
		const hitS = (page.settingsText.match(new RegExp('.{0,60}(' + CUSTOM.source + ').{0,60}', 'gi')) || []);
		await t.check('(3) Settings shows no custom-theme text (every More options open)', hitS.length === 0, hitS.slice(0, 6).join(' | '));
		const hitP = (page.pageText.match(new RegExp('.{0,60}(' + CUSTOM.source + ').{0,60}', 'gi')) || []);
		await t.check('(3) the whole page shows no custom-theme text', hitP.length === 0, hitP.slice(0, 6).join(' | '));
		/* (4) the built-in looks stay */
		const fams = await f.evaluate(() => [...document.querySelectorAll('select[data-setting="general.visual.theme"] option')].map((o) => o.textContent.trim()));
		await t.check('(4) the Theme row still offers Basic, Friendly, Glass, Retro and NieR', ['Basic', 'Friendly', 'Glass', 'Retro', 'NieR'].every((n) => fams.some((x) => x === n || x.startsWith(n + ' '))), fams.join(', '));
	});

	T('FO-254 the other appearance controls stay and work', async (t) => {
		const f = await settings(t, surface);
		for (const c of KEEP) {
			const asked = await f.evaluate((i) => PM51.revealSetting(i), c.id);
			await f.waitForSelector(`[id="setting-${c.id}"], select[data-setting="${c.id}"]`, { state: 'attached', timeout: 15000 }).catch(() => {});
			await t.settle(); await sleep(600);
			const row = await drawnRow(f, c.id);
			const drawn = asked === true && !!row && row.shown;
			await t.check(`(5) ${c.id} is drawn`, drawn, JSON.stringify({ asked, row }));
			if (!drawn) continue;
			const was = await f.evaluate((i) => PM51.value(i), c.id);
			if (c.alts) { const alt = c.alts.find((a) => a.to !== String(was)) || c.alts[0]; c.to = alt.to; c.label = alt.label; }
			const before = await f.evaluate(PAINT);
			let how = '';
			const trig = f.locator(`select[data-setting="${c.id}"]`).locator('..').locator('.pm51-dd-trigger');
			if (c.kind === 'select' && !(await trig.count())) {
				/* a short choice drawn as its options (swatches or a segmented row): the option named for the value */
				const rowEl = f.locator(`[id="setting-${c.id}"]`).first();
				let opt = rowEl.getByRole('radio', { name: c.to, exact: true });
				if (!(await opt.count())) opt = rowEl.getByRole('button', { name: c.to, exact: true });
				if (!(await opt.count())) opt = rowEl.getByText(c.to, { exact: true });
				await opt.first().scrollIntoViewIfNeeded();
				await opt.first().click({ timeout: 8000 });
				how = 'its option';
			} else if (c.kind === 'select') {
				const trigger = trig.first();
				await trigger.scrollIntoViewIfNeeded();
				await trigger.click();
				/* the option as the dropdown names it: the value itself, or the value and a mode (Theme lists families) */
				const labels = await f.locator(`select[data-setting="${c.id}"] option`).allTextContents();
				const name = (c.label && labels.map((x) => x.trim()).find((x) => x === c.label)) || labels.map((x) => x.trim()).find((x) => x === c.to) || labels.map((x) => x.trim()).find((x) => x.startsWith(c.to + ' ')) || c.to;
				await f.getByRole('option', { name, exact: true }).click({ timeout: 8000 });
				await f.locator('.pm51-dd-list').waitFor({ state: 'hidden', timeout: 8000 }).catch(() => {});
				how = 'its dropdown';
			} else {
				const input = f.locator(`[id="setting-${c.id}"] input[data-action="input-setting"]`).first();
				await input.scrollIntoViewIfNeeded();
				await input.click();
				await t.page.keyboard.press('ControlOrMeta+A');
				await t.page.keyboard.type(c.to, { delay: 40 });
				await t.page.keyboard.press('Enter');
				how = 'its box, typed';
			}
			await f.waitForFunction(() => !(window.PM_LOOK_COVERED && PM_LOOK_COVERED()) && !(window.PM_THEME_TRANSITION && PM_THEME_TRANSITION.busy && PM_THEME_TRANSITION.busy()), null, { timeout: 15000 }).catch(() => {});
			await sleep(900);
			const now = await f.evaluate((i) => PM51.value(i), c.id);
			const after = await f.evaluate(PAINT);
			await t.check(`(5) ${c.id} changed by ${how} to ${c.to} is saved`, SAVED(c, was, now), `${JSON.stringify(was)} -> ${JSON.stringify(now)}`);
			await t.check(`(5) ${c.id} changed to ${c.to} changes what the page paints`, after !== before, `before ${before}\nafter ${after}`);
		}
	});
}
