// ASTRA-CEN-03 (DL-2608, Jared's CEN1 answer = C, 2026-12-01): no stored setting relaxes a guard for an interview, so
// safety.protection.interview-relax ("Relax Guards During Interviews") is retired. Plans lists it in
// settings_inventory.json retired_input_ids; the concept dropped its placement line, but its hand-kept Settings reference
// (window.PM12_REFERENCE) and the Permissions transfer list still held it, so the subgroup fallback drew the switch on
// Permissions › Protected Files › File protection and a Settings copy carried a changed source value into the project.
// Rows: (1) the page knows no such setting: no reference row, no transfer category, no value and no default in the
// Settings state; (2) it is placed nowhere and asking Settings to reveal it draws no row; (3) Permissions › Protected
// Files with every More options open draws no row of it and no interview-guard words; (4) Settings Search, typed, finds
// it under none of its old words; (5) a real Settings copy through the transfer wizard, from a project whose saved value
// for the id differs from this one (and that also differs in one live Permissions switch, so the copy is real), copies
// that switch and never the retired id: not in the preview, not in the receipt, not in the Settings state.
// Both surfaces. Fails on main 3be76104bb (the row is drawn and copied); passes on concept/c-cen-gui-20261202.
const ID = 'safety.protection.interview-relax';
const LIVE = 'safety.protection.write-conflict-detection'; /* a Permissions switch that does copy (Catch Overlapping Edits) */
const SOURCE = 'cen1-old-guard';
const SOURCE_LABEL = 'Old guard project';
const PHRASES = ['Relax Guards During Interviews', 'relax guards', 'sensitive filter relax', 'destructive during interview'];
/* the retired switch's words, as its row and search terms put them */
const WORDS = /relax(es|ing)? (the )?guards?|guards? during interviews?|sensitive filter relax|destructive during interview/i;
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
async function go(t, f, domain, ws, tab) {
	await f.evaluate(([d, w]) => PM51.go(d, w), [domain, ws]);
	await f.waitForSelector(`[data-continuous-workspace-body="${ws}"][data-workspace-mounted="true"]`, { timeout: 15000 });
	if (tab) { await f.evaluate(([w, tb]) => PM51.switchTab(w, tb), [ws, tab]); await sleep(400); }
	await t.settle();
}
const drawnRow = (f, id) => f.evaluate((i) => { const el = document.querySelector(`[id="setting-${i}"], [data-setting-id="${i}"], [data-setting="${i}"]`); return el ? { tag: el.tagName, text: (el.innerText || '').slice(0, 160), shown: el.getClientRects().length > 0 } : null; }, id);
const known = (f, id) => f.evaluate((i) => {
	const rows = Object.values((window.PM12_REFERENCE && PM12_REFERENCE.byCat) || {}).flatMap((c) => c.settings || []);
	const st = window.PM12_KIMI && PM12_KIMI.getState ? PM12_KIMI.getState() : null;
	const xfer = window.PM12_KIMI && PM12_KIMI.o55SettingsTransfer;
	return { reference: rows.some((r) => r.id === i), category: xfer ? xfer.categoryFor(i) : 'no transfer api', stored: !!(st && st.settings && Object.prototype.hasOwnProperty.call(st.settings, i)), value: typeof PM51.value === 'function' ? (PM51.value(i) === undefined ? null : PM51.value(i)) : 'no PM51.value', state: !!st };
}, id);

export const tests = {};
for (const surface of ['normal', 'sandbox']) {
	const T = (name, fn) => { tests[`${name} (${surface})`] = async (t) => { if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; } await fn(t); }; };

	T('CEN1 the retired interview switch is gone from Settings', async (t) => {
		const f = await settings(t, surface);
		/* (1) the page knows no such setting */
		const k = await known(f, ID);
		t.log(`what the page knows of ${ID}: ${JSON.stringify(k)}`);
		await t.check('(1) the Settings state is readable (the walk is real)', k.state === true && k.category !== 'no transfer api', JSON.stringify(k), { hard: true });
		await t.check(`(1) the Settings reference has no ${ID} row`, k.reference === false, JSON.stringify(k));
		await t.check(`(1) no Settings transfer category holds ${ID}`, k.category == null, JSON.stringify(k));
		await t.check(`(1) the Settings state holds no value or default for ${ID}`, k.stored === false && k.value === null, JSON.stringify(k));
		const live = await known(f, LIVE);
		await t.check(`(1) control: ${LIVE} is a live Permissions setting`, live.reference === true && live.category === 'Permissions' && live.value !== null, JSON.stringify(live), { hard: true });
		/* (2) placement and reveal */
		const placed = await f.evaluate((i) => { try { return !!(window.PM51 && PM51.placement && PM51.placement.where && PM51.placement.where(i)); } catch (_) { return null; } }, ID);
		const asked = await f.evaluate((i) => { try { return PM51.revealSetting(i); } catch (e) { return 'threw ' + e; } }, ID);
		await sleep(1800);
		const row = await drawnRow(f, ID);
		await t.check(`(2) ${ID} is placed nowhere and Settings cannot reveal it`, !placed && asked !== true && !row, `placement.where ${JSON.stringify(placed)}; revealSetting said ${JSON.stringify(asked)}; row ${JSON.stringify(row)}`);
		await t.page.keyboard.press('Escape').catch(() => {});
		/* (3) Permissions › Protected Files, every More options open */
		await go(t, f, 'safety', 'permissions', 'protected');
		const opened = await f.evaluate(() => { const d = [...document.querySelectorAll('[data-continuous-workspace-body="permissions"] details')]; d.forEach((x) => { x.open = true; }); return d.length; });
		await sleep(800);
		const page = await f.evaluate((i) => {
			const body = document.querySelector('[data-continuous-workspace-body="permissions"]');
			const titles = [...(body ? body.querySelectorAll('h2, h3, .section-title, .pm51-section-title') : [])].filter((h) => h.getClientRects().length).map((h) => (h.innerText || '').trim()).filter(Boolean);
			return { row: !!document.querySelector(`[id="setting-${i}"], [data-setting-id="${i}"], [data-setting="${i}"]`), titles, text: body ? body.innerText : '' };
		}, ID);
		t.log(`Protected Files: ${opened} folds opened; sections: ${page.titles.join(' | ')}`);
		await t.check('(3) Protected Files shows its File protection section (the walk is real)', page.titles.some((x) => /^File protection$/i.test(x)), page.titles.join(' | '), { hard: true });
		await t.check(`(3) Protected Files draws no ${ID} row`, page.row === false, String(page.row));
		const hits = page.text.match(new RegExp('.{0,60}(' + WORDS.source + ').{0,60}', 'gi')) || [];
		await t.check('(3) Protected Files shows no interview-guard words (every More options open)', hits.length === 0, hits.slice(0, 4).join(' | '));
		/* (4) Settings Search, typed */
		for (const phrase of PHRASES) {
			const input = f.locator('#pm-settings-root [data-global-search]:visible').first();
			await input.click();
			await input.fill('');
			await input.type(phrase, { delay: 12 });
			await sleep(700);
			const res = await f.evaluate(() => [...document.querySelectorAll('.search-results .search-result')].filter((el) => el.getClientRects().length).map((el) => ({ text: (el.innerText || '').replace(/\s+/g, ' ').trim(), payload: el.getAttribute('data-search-payload') || '' })));
			const named = res.filter((r) => r.payload.includes(ID));
			const worded = res.filter((r) => WORDS.test(r.text));
			t.log(`search "${phrase}": ${res.length} results: ${res.slice(0, 5).map((r) => r.text.slice(0, 70)).join(' | ')}`);
			await t.check(`(4) Search "${phrase}": no result is the retired switch or says its words`, named.length === 0 && worded.length === 0, JSON.stringify({ named: named.map((r) => r.text.slice(0, 100)), worded: worded.map((r) => r.text.slice(0, 100)) }));
			await input.fill('');
			await sleep(200);
		}
		await t.page.keyboard.press('Escape').catch(() => {});
	});

	T('CEN1 a Settings copy of Permissions never carries the retired switch', async (t) => {
		const f = await settings(t, surface);
		/* a readable source project whose saved values differ from this project's for the retired id and one live switch */
		const seed = await f.evaluate(([id, live, src, label]) => {
			const flip = (v) => (v === true || v === 'on' ? 'off' : 'on');
			const was = { id: PM51.value(id), live: PM51.value(live) };
			window.PM_SETTINGS_PROJECT_SNAPSHOTS = window.PM_SETTINGS_PROJECT_SNAPSHOTS || {};
			PM_SETTINGS_PROJECT_SNAPSHOTS[src] = { label, settings: { [id]: flip(was.id), [live]: flip(was.live) }, example: true };
			return { was, source: PM_SETTINGS_PROJECT_SNAPSHOTS[src].settings };
		}, [ID, LIVE, SOURCE, SOURCE_LABEL]);
		t.log(`source ${SOURCE}: ${JSON.stringify(seed)}`);
		await go(t, f, 'system', 'settings-transfer');
		const start = f.locator('[data-continuous-workspace-body="settings-transfer"] [data-action="pm51-transfer-start"][data-mode="copy"]').first();
		await start.scrollIntoViewIfNeeded();
		await start.click({ timeout: 10000 });
		const win = f.locator('.o55g-pane').last();
		await win.waitFor({ timeout: 15000 });
		/* Where: the seeded project (a radio card moves the wizard on by itself) */
		const card = f.locator(`.o55g-card[data-action="pm51-transfer-w-source"][data-source="${SOURCE}"]`).first();
		await t.check(`(5) the copy wizard offers ${SOURCE_LABEL} as a source`, (await card.count()) > 0, await f.evaluate(() => [...document.querySelectorAll('.o55g-card .o55g-cardtitle')].map((e) => e.textContent.trim()).join(' | ')), { hard: true });
		await card.click();
		await f.locator('.o55-xfer-cats').first().waitFor({ timeout: 15000 });
		/* What: Permissions & security only */
		const allBtn = f.locator('[data-action="pm51-transfer-w-all"]').first();
		if (/clear all/i.test((await allBtn.innerText()).trim())) { await allBtn.click(); await sleep(400); }
		await f.locator('.o55g-card[data-action="pm51-transfer-w-cat"]').filter({ hasText: 'Permissions & security' }).first().click();
		await sleep(400);
		const picked = await f.evaluate(() => [...document.querySelectorAll('.o55g-card[data-action="pm51-transfer-w-cat"].is-on .o55g-cardtitle')].map((e) => e.textContent.trim()));
		await t.check('(5) only Permissions & security is picked', picked.length === 1 && picked[0] === 'Permissions & security', picked.join(' | '), { hard: true });
		await f.locator('.o55g-primary').last().click();
		await sleep(900);
		/* Preview: what would change */
		const preview = await f.evaluate(() => { const p = document.querySelector('.o55g-pane'); const err = document.querySelector('.o55g-error'); return { text: p ? p.innerText : '', error: err && !err.hidden ? err.textContent : '' }; });
		t.log(`preview: ${preview.text.replace(/\s+/g, ' ').slice(0, 600)}`);
		await t.check('(5) the preview lists a change (the copy is real)', /1 setting would change|\d+ settings would change/i.test(preview.text) && !preview.error, preview.error || preview.text.slice(0, 200), { hard: true });
		const said = preview.text.match(new RegExp('.{0,60}(' + WORDS.source + '|interview).{0,60}', 'gi')) || [];
		await t.check('(5) the preview never offers the retired switch', said.length === 0 && !preview.text.includes(ID), said.slice(0, 3).join(' | '));
		await t.check('(5) the preview says exactly one setting changes (the live switch)', /\b1 setting would change\b/i.test(preview.text), preview.text.split('\n').find((l) => /would change/i.test(l)) || '');
		/* Differences (Use theirs), Recap, then Copy settings */
		await f.locator('.o55g-primary').last().click();
		await sleep(700);
		await f.locator('.o55g-primary').last().click();
		await sleep(700);
		await f.locator('.o55g-primary').last().click();
		await f.locator('.o55g-pane').first().waitFor({ state: 'detached', timeout: 15000 }).catch(() => {});
		await sleep(900);
		const after = await f.evaluate(([id, live]) => {
			const st = PM12_KIMI.getState();
			const snap = st.settingsSourceSnapshot || null;
			return { copied: snap ? snap.copied_setting_ids || [] : null, source: snap ? snap.source_project_id : null, stored: Object.prototype.hasOwnProperty.call(st.settings || {}, id), storedValue: (st.settings || {})[id], value: PM51.value(id) === undefined ? null : PM51.value(id), live: PM51.value(live) };
		}, [ID, LIVE]);
		t.log(`after the copy: ${JSON.stringify(after)}`);
		await t.check(`(5) the copy ran from ${SOURCE} and copied the live switch ${LIVE}`, after.source === SOURCE && Array.isArray(after.copied) && after.copied.includes(LIVE) && String(after.live) !== String(seed.was.live), JSON.stringify(after), { hard: true });
		await t.check(`(5) the copy receipt does not list ${ID}`, !after.copied.includes(ID), JSON.stringify(after.copied));
		await t.check(`(5) the Settings state holds no value for ${ID} after the copy`, after.stored === false && after.value === null, JSON.stringify({ stored: after.stored, storedValue: after.storedValue, value: after.value }));
	});
}
