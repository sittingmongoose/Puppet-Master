// ASTRA-CEN-03 (DL-2608, Jared's CEN1 answer = C, 2026-12-01): a sensitive file read during an interview needs one
// approval per read, and strict_file_guard can only soften advisory write reporting once a valid baseline exists, so
// safety.protection.interview-relax ("Relax Guards During Interviews") is retired. Plans lists it in
// settings_inventory.json retired_input_ids; the concept dropped its placement line, but its hand-kept Settings reference
// (window.PM12_REFERENCE) and the Permissions transfer list still held it, so the subgroup fallback drew the switch on
// Permissions › Protected Files › File protection and a Settings copy carried a changed source value into the project.
// Rows: (1) the page knows no such setting: no reference row, no transfer category, no value and no default in the
// Settings state; (2) it is placed nowhere and asking Settings to reveal it draws no row; (3) Permissions › Protected
// Files with every More options open draws no row of it and no interview-guard words; (4) Settings Search, typed, finds
// it under none of its old words; (5) a real Settings copy through the transfer wizard, from a project whose saved value
// for the id differs from this one (and that also differs in one live Permissions switch, so the copy is real), copies
// that switch and never the retired id: not in the preview, not in the receipt, not in the Settings state; (6) CEN-FINAL-06:
// an older project whose saved Settings still hold the switch (On, with its change marker), made the active project, both
// as a supplied project fixture and as a projection this page stored before the retirement: no value and no change marker
// when it opens, after a real save (clicking a live Permissions switch) and after it is reopened; the stored projection
// is cleared on first read and every save writes it without the id; a supplied fixture is input and keeps it; (7)
// CEN-SCOPED-01: History › Roll back of a Settings copy whose restore point was saved by the copy flow before the fix
// (it captured the live Settings while they still held the switch On and marked) restores the copied live switch and
// never the retired one, and keeps the history record; the restore point itself is input and is not rewritten.
// Both surfaces. Fails on main 3be76104bb (the row is drawn and copied, an older project opens with it On, and a roll
// back restores it); passes on concept/c-cen-gui-20261202.
const ID = 'safety.protection.interview-relax';
const LIVE = 'safety.protection.write-conflict-detection'; /* a Permissions switch that does copy (Catch Overlapping Edits) */
const SOURCE = 'cen1-old-guard';
const SOURCE_LABEL = 'Old guard project';
const STORED = 'cen1-old-stored'; /* a project whose projection this page wrote before the retirement */
const PREFIX = 'pm7:settings:tome-tabs:v1:';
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
	T('CEN1 an older project that saved the switch opens, saves and reopens without it', async (t) => {
		const f = await settings(t, surface);
		const home = await f.evaluate(() => (PM7_SETTINGS_TOME.project() || {}).id || null);
		await t.check('(6) the page opens on a project (the walk is real)', !!home, String(home), { hard: true });
		/* two older projects with the switch saved On and marked changed: a supplied fixture, and a projection stored here */
		await f.evaluate(([id, src, label, stored, prefix]) => {
			window.PM_SETTINGS_PROJECT_SNAPSHOTS = window.PM_SETTINGS_PROJECT_SNAPSHOTS || {};
			PM_SETTINGS_PROJECT_SNAPSHOTS[src] = { label, settings: { [id]: true }, changed: { [id]: true }, example: true };
			PM7_SETTINGS_STORE.setItem(prefix + encodeURIComponent(stored), JSON.stringify({ schema_version: 'pm7.settings.project_projection.v1', settings: { [id]: true }, changed: { [id]: true } }));
		}, [ID, SOURCE, SOURCE_LABEL, STORED, PREFIX]);
		const open = (pid) => f.evaluate((p) => { window.PM_ACTIVE_PROJECT_ID = p; PM12_KIMI.reloadProject(); }, pid).then(() => sleep(700));
		const look = (pid) => f.evaluate(([id, live, p, prefix, src]) => {
			const st = PM12_KIMI.getState();
			let kept = null; try { kept = JSON.parse(PM7_SETTINGS_STORE.getItem(prefix + encodeURIComponent(p)) || 'null'); } catch (_) { kept = 'unreadable'; }
			const has = (o, k) => !!(o && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k));
			const fx = (window.PM_SETTINGS_PROJECT_SNAPSHOTS || {})[src];
			return {
				project: (PM7_SETTINGS_TOME.project() || {}).id || null, source: st.settingsProjectionSource,
				stored: has(st.settings, id), changed: has(st.changed, id), value: PM51.value(id) === undefined ? null : PM51.value(id),
				live: PM51.value(live), kept: kept && typeof kept === 'object' ? { settings: has(kept.settings, id), changed: has(kept.changed, id), live: kept.settings ? kept.settings[live] : undefined } : kept,
				fixture: fx ? has(fx.settings, id) && has(fx.changed, id) : null,
			};
		}, [ID, LIVE, pid, PREFIX, SOURCE]);
		const none = (r) => r.stored === false && r.changed === false && r.value === null;
		for (const [pid, src, name] of [[SOURCE, 'supplied_concept_fixture', 'a supplied project fixture'], [STORED, 'local_concept_fixture', 'a projection this page stored']]) {
			await open(pid);
			const opened = await look(pid);
			t.log(`${pid} opened: ${JSON.stringify(opened)}`);
			await t.check(`(6) ${name} (${pid}) is the active project, read from its saved Settings (the walk is real)`, opened.project === pid && opened.source === src, JSON.stringify(opened), { hard: true });
			await t.check(`(6) ${pid} opens with no value and no change marker for ${ID}`, none(opened), JSON.stringify(opened));
			if (pid === STORED) await t.check(`(6) ${pid}: its stored projection no longer holds ${ID} once read`, opened.kept && opened.kept.settings === false && opened.kept.changed === false, JSON.stringify(opened.kept));
			else await t.check(`(6) ${pid}: the supplied fixture is input and keeps what it held`, opened.fixture === true, JSON.stringify(opened));
			/* a real save: click the live Permissions switch on Protected Files */
			await go(t, f, 'safety', 'permissions', 'protected');
			await f.evaluate(() => { document.querySelectorAll('[data-continuous-workspace-body="permissions"] details').forEach((x) => { x.open = true; }); });
			await sleep(500);
			const sw = f.locator(`[data-continuous-workspace-body="permissions"] .toggle[role="switch"][data-setting="${LIVE}"]`).first();
			await t.check(`(6) ${pid}: Protected Files draws the ${LIVE} switch`, (await sw.count()) > 0, '', { hard: true });
			await sw.scrollIntoViewIfNeeded();
			await sw.click({ timeout: 10000 });
			await sleep(900);
			const saved = await look(pid);
			t.log(`${pid} after the save: ${JSON.stringify(saved)}`);
			await t.check(`(6) ${pid}: the click changed and saved ${LIVE} (the save is real)`, String(saved.live) !== String(opened.live) && saved.kept && typeof saved.kept === 'object' && String(saved.kept.live) === String(saved.live), JSON.stringify(saved), { hard: true });
			await t.check(`(6) ${pid}: after the save, no value or change marker for ${ID}, and the saved projection holds neither`, none(saved) && saved.kept.settings === false && saved.kept.changed === false, JSON.stringify(saved));
			/* reopen: another project, then this one again */
			await open(home);
			await open(pid);
			const again = await look(pid);
			t.log(`${pid} reopened: ${JSON.stringify(again)}`);
			await t.check(`(6) ${pid} reopened from its saved Settings (the walk is real)`, again.project === pid && again.source === 'local_concept_fixture' && String(again.live) === String(saved.live), JSON.stringify(again), { hard: true });
			await t.check(`(6) ${pid}: reopened, no value or change marker for ${ID}, and the stored projection holds neither`, none(again) && again.kept && again.kept.settings === false && again.kept.changed === false, JSON.stringify(again));
		}
		await open(home);
		await f.evaluate(([src, stored, prefix]) => { delete PM_SETTINGS_PROJECT_SNAPSHOTS[src]; PM7_SETTINGS_STORE.removeItem(prefix + encodeURIComponent(stored)); PM7_SETTINGS_STORE.removeItem(prefix + encodeURIComponent(src)); }, [SOURCE, STORED, PREFIX]);
	});
	T('CEN1 a saved project with a supplied fixture beside it reads its saved Settings and loses the retired switch on that read', async (t) => {
		const f = await settings(t, surface);
		const home = await f.evaluate(() => (PM7_SETTINGS_TOME.project() || {}).id || null);
		await t.check('(8) the page opens on a project (the walk is real)', !!home, String(home), { hard: true });
		const SIZE = 'general.visual.font-size';
		const SEED_SIZE = 21;
		const SAVED_SIZE = 16;
		const homeLive = await f.evaluate((live) => PM51.value(live), LIVE);
		const mine = typeof homeLive === 'boolean' ? !homeLive : homeLive === 'on' ? 'off' : 'on';
		const cases = [
			{ pid: 'cen1-saved-example', name: 'a Transfer example', fixture: { example: true }, flags: {}, savedSize: true, source: 'local_concept_fixture', size: SAVED_SIZE },
			{ pid: 'cen1-saved-example-xfer', name: 'a Transfer-only example', fixture: { example: true, transferOnly: true }, flags: {}, savedSize: true, source: 'local_concept_fixture', size: SAVED_SIZE },
			{ pid: 'cen1-saved-seeded', name: 'a project seed it already took', fixture: {}, flags: { settingsSeedInitialized: true }, savedSize: true, source: 'local_concept_fixture', size: SAVED_SIZE },
			{ pid: 'cen1-saved-seed-new', name: 'a project seed it meets for the first time', fixture: {}, flags: {}, savedSize: false, source: 'supplied_concept_fixture', size: SEED_SIZE },
		];
		await f.evaluate(([id, live, size, seedSize, savedSize, mine, cases, prefix]) => {
			const theirs = typeof mine === 'boolean' ? !mine : mine === 'on' ? 'off' : 'on';
			window.PM_SETTINGS_PROJECT_SNAPSHOTS = window.PM_SETTINGS_PROJECT_SNAPSHOTS || {};
			for (const c of cases) {
				PM_SETTINGS_PROJECT_SNAPSHOTS[c.pid] = { label: c.pid, settings: { [id]: true, [live]: theirs, [size]: seedSize }, changed: { [id]: true }, ...c.fixture };
				PM7_SETTINGS_STORE.setItem(prefix + encodeURIComponent(c.pid), JSON.stringify({ schema_version: 'pm7.settings.project_projection.v1', settings: { [id]: true, [live]: mine, ...(c.savedSize ? { [size]: savedSize } : {}) }, changed: { [id]: true, [live]: true }, ...c.flags }));
			}
		}, [ID, LIVE, SIZE, SEED_SIZE, SAVED_SIZE, mine, cases, PREFIX]);
		const open = (pid) => f.evaluate((p) => { window.PM_ACTIVE_PROJECT_ID = p; PM12_KIMI.reloadProject(); }, pid).then(() => sleep(700));
		const look = (pid) => f.evaluate(([id, live, size, p, prefix]) => {
			const st = PM12_KIMI.getState();
			const has = (o, k) => !!(o && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k));
			let kept = null; try { kept = JSON.parse(PM7_SETTINGS_STORE.getItem(prefix + encodeURIComponent(p)) || 'null'); } catch (_) { kept = 'unreadable'; }
			const fx = (window.PM_SETTINGS_PROJECT_SNAPSHOTS || {})[p];
			const xfer = (PM7_SETTINGS_TOME.projectSnapshot(p, { forTransfer: true }) || {}).settings || {};
			return {
				project: (PM7_SETTINGS_TOME.project() || {}).id || null, source: st.settingsProjectionSource,
				stored: has(st.settings, id), changed: has(st.changed, id), value: PM51.value(id) === undefined ? null : PM51.value(id),
				live: PM51.value(live), size: PM51.value(size), xfer: { has: has(xfer, id), live: xfer[live], size: xfer[size] },
				kept: kept && typeof kept === 'object' ? { settings: has(kept.settings, id), changed: has(kept.changed, id), live: kept.settings ? kept.settings[live] : undefined } : kept,
				fixture: fx ? has(fx.settings, id) && has(fx.changed, id) : null,
			};
		}, [ID, LIVE, SIZE, pid, PREFIX]);
		for (const c of cases) {
			await open(c.pid);
			const r = await look(c.pid);
			t.log(`${c.pid} opened: ${JSON.stringify(r)}`);
			await t.check(`(8) ${c.pid} (${c.name} beside its saved Settings) is the active project (the walk is real)`, r.project === c.pid, JSON.stringify(r), { hard: true });
			await t.check(`(8) ${c.pid}: the read says where its values came from (${c.source})`, r.source === c.source, JSON.stringify(r));
			await t.check(`(8) ${c.pid}: its saved projection no longer holds ${ID} once read`, r.kept && typeof r.kept === 'object' && r.kept.settings === false && r.kept.changed === false, JSON.stringify(r.kept));
			await t.check(`(8) ${c.pid}: it opens with no value and no change marker for ${ID}`, r.stored === false && r.changed === false && r.value === null, JSON.stringify(r));
			await t.check(`(8) ${c.pid}: the saved value of ${LIVE} wins over the fixture's`, String(r.live) === String(mine) && r.kept && String(r.kept.live) === String(mine), JSON.stringify(r));
			if (c.savedSize) await t.check(`(8) ${c.pid}: its saved ${SIZE} wins over the fixture's`, String(r.size) === String(SAVED_SIZE), JSON.stringify(r));
			else await t.check(`(8) ${c.pid}: the seed fills ${SIZE}, which the saved Settings never held`, String(r.size) === String(SEED_SIZE), JSON.stringify(r));
			await t.check(`(8) ${c.pid}: Settings Transfer copies from the same values the project opened with`, r.xfer.has === false && String(r.xfer.live) === String(mine) && String(r.xfer.size) === String(c.size), JSON.stringify(r.xfer));
			await t.check(`(8) ${c.pid}: the supplied fixture is input and keeps what it held`, r.fixture === true, JSON.stringify(r));
		}
		await open(home);
		await f.evaluate(([cases, prefix]) => { for (const c of cases) { delete PM_SETTINGS_PROJECT_SNAPSHOTS[c.pid]; PM7_SETTINGS_STORE.removeItem(prefix + encodeURIComponent(c.pid)); PM7_SETTINGS_STORE.removeItem('pm7:settings:tome-loaded:v1:' + encodeURIComponent(c.pid)); } }, [cases, PREFIX]);
	});
	T('CEN1 a saved project opened as a Copy settings destination loses the retired switch on that read', async (t) => {
		const f = await settings(t, surface);
		const DEST = 'old-portfolio';
		const homeLive = await f.evaluate((live) => PM51.value(live), LIVE);
		const mine = typeof homeLive === 'boolean' ? !homeLive : homeLive === 'on' ? 'off' : 'on';
		await f.evaluate(([id, live, dest, mine, prefix]) => {
			const theirs = typeof mine === 'boolean' ? !mine : mine === 'on' ? 'off' : 'on';
			window.PM_SETTINGS_PROJECT_SNAPSHOTS = window.PM_SETTINGS_PROJECT_SNAPSHOTS || {};
			PM_SETTINGS_PROJECT_SNAPSHOTS[dest] = { label: dest, settings: { [id]: true, [live]: theirs }, changed: { [id]: true }, example: true };
			PM7_SETTINGS_STORE.setItem(prefix + encodeURIComponent(dest), JSON.stringify({ schema_version: 'pm7.settings.project_projection.v1', settings: { [id]: true, [live]: mine }, changed: { [id]: true, [live]: true }, settingsSeedInitialized: true }));
		}, [ID, LIVE, DEST, mine, PREFIX]);
		await f.locator('#tab-projects').click();
		const row = f.locator('#pjxc .pjxc-row[data-pid="' + DEST + '"]');
		if (!await row.isVisible()) await f.locator('[data-c-key="g:archived"]').click();
		await row.click();
		await f.locator('[data-c-key="h:more"]').click();
		await f.getByRole('menu', { name: 'More for ' + DEST, exact: true }).getByText('Copy settings from another Project…', { exact: true }).click();
		const start = f.locator('#panel-settings.active .o55-xfer-start [data-action="pm51-transfer-start"][data-mode="copy"]');
		await start.waitFor({ state: 'visible', timeout: 15000 });
		await sleep(700);
		const r = await f.evaluate(([id, live, dest, prefix]) => {
			const has = (o, k) => !!(o && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k));
			let kept = null; try { kept = JSON.parse(PM7_SETTINGS_STORE.getItem(prefix + encodeURIComponent(dest)) || 'null'); } catch (_) { kept = 'unreadable'; }
			const fx = (window.PM_SETTINGS_PROJECT_SNAPSHOTS || {})[dest];
			return {
				open: (PM7_SETTINGS_TOME.project() || {}).id || null, panel: !!document.querySelector('#panel-settings.active'),
				kept: kept && typeof kept === 'object' ? { settings: has(kept.settings, id), changed: has(kept.changed, id), live: kept.settings ? kept.settings[live] : undefined } : kept,
				fixture: fx ? has(fx.settings, id) && has(fx.changed, id) : null,
			};
		}, [ID, LIVE, DEST, PREFIX]);
		t.log(`${DEST} as the Copy settings destination: ${JSON.stringify(r)}`);
		await t.check(`(8) Copy settings for ${DEST} opens Settings Transfer with ${DEST} as its destination, not the open project (the walk is real)`, r.panel && r.open !== DEST, JSON.stringify(r), { hard: true });
		await t.check(`(8) ${DEST}: its saved projection no longer holds ${ID} once read as the destination`, r.kept && typeof r.kept === 'object' && r.kept.settings === false && r.kept.changed === false, JSON.stringify(r.kept));
		await t.check(`(8) ${DEST}: its saved value of ${LIVE} is kept`, r.kept && String(r.kept.live) === String(mine), JSON.stringify(r.kept));
		await t.check(`(8) ${DEST}: the supplied fixture is input and keeps what it held`, r.fixture === true, JSON.stringify(r));
		await f.evaluate(([dest, prefix]) => { delete PM_SETTINGS_PROJECT_SNAPSHOTS[dest]; PM7_SETTINGS_STORE.removeItem(prefix + encodeURIComponent(dest)); }, [DEST, PREFIX]);
	});
	T('FO-260 a project seed met once stays in the saved Settings, and a legacy Chat Layout never comes back', async (t) => {
		await t.viewport(1440, 900);
		let f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout();
		await sleep(600);
		const home = await f.evaluate(() => (PM7_SETTINGS_TOME.project() || {}).id || null);
		await t.check('(9) the page opens on a project (the walk is real)', !!home && home !== 'harbor' && home !== 'loom', String(home), { hard: true });
		const SIZE = 'general.visual.font-size';
		const CHAT = 'general.visual.chat-layout-mode';
		const SEED_SIZE = 21;
		const homeLive = await f.evaluate((live) => PM51.value(live), LIVE);
		const mine = typeof homeLive === 'boolean' ? !homeLive : homeLive === 'on' ? 'off' : 'on';
		const loaded = 'pm7:settings:tome-loaded:v1:';
		await f.evaluate(([live, size, chat, seedSize, mine, prefix, loaded]) => {
			window.PM_SETTINGS_PROJECT_SNAPSHOTS = window.PM_SETTINGS_PROJECT_SNAPSHOTS || {};
			delete PM_SETTINGS_PROJECT_SNAPSHOTS.harbor;
			delete PM_SETTINGS_PROJECT_SNAPSHOTS.loom;
			PM7_SETTINGS_STORE.removeItem(prefix + 'harbor');
			PM7_SETTINGS_STORE.setItem(prefix + 'loom', JSON.stringify({ schema_version: 'pm7.settings.project_projection.v1', settings: { [chat]: 'Overlay', [live]: mine }, changed: { [chat]: true, [live]: true } }));
			for (const id of ['harbor', 'loom']) PM7_SETTINGS_STORE.removeItem(loaded + id);
		}, [LIVE, SIZE, CHAT, SEED_SIZE, mine, PREFIX, loaded]);
		const pick = async (g, pid) => {
			await g.locator('#projectMenuBtn').click();
			await g.locator(`#projectMenu [data-project="${pid}"]`).click();
			await g.waitForFunction((p) => (PM7_SETTINGS_TOME.project() || {}).id === p, pid, { timeout: 15000 });
			await sleep(700);
		};
		const look = (g, pid) => g.evaluate(([live, size, chat, p, prefix]) => {
			const st = PM12_KIMI.getState();
			const has = (o, k) => !!(o && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k));
			let kept = null; try { kept = JSON.parse(PM7_SETTINGS_STORE.getItem(prefix + p) || 'null'); } catch (_) { kept = 'unreadable'; }
			return {
				project: (PM7_SETTINGS_TOME.project() || {}).id || null, source: st.settingsProjectionSource, settingsOpen: !!document.querySelector('#panel-settings.active'),
				live: PM51.value(live), size: PM51.value(size), chat: has(st.settings, chat) ? st.settings[chat] : null, chatChanged: has(st.changed, chat),
				kept: kept && typeof kept === 'object' ? { seed: kept.settingsSeedInitialized === true, size: kept.settings ? kept.settings[size] : undefined, live: kept.settings ? kept.settings[live] : undefined, chat: has(kept.settings, chat) ? kept.settings[chat] : null, chatChanged: has(kept.changed, chat) } : kept,
			};
		}, [LIVE, SIZE, CHAT, pid, PREFIX]);
		await pick(f, 'harbor');
		const visited = await f.evaluate(([live, mine, prefix]) => {
			let rec = null; try { rec = JSON.parse(PM7_SETTINGS_STORE.getItem(prefix + 'harbor') || 'null'); } catch (_) { rec = null; }
			if (!rec || !rec.settings) return { saved: false };
			rec.settings[live] = mine; rec.changed = { ...(rec.changed || {}), [live]: true };
			PM7_SETTINGS_STORE.setItem(prefix + 'harbor', JSON.stringify(rec));
			return { saved: true, seed: rec.settingsSeedInitialized === true, migrations: !!rec.o55Migrations };
		}, [LIVE, mine, PREFIX]);
		await t.check('(9) harbor\'s first visit saves its Settings without a seed mark, and the person\'s switch is authored in them (the walk is real)', visited.saved === true && visited.seed === false, JSON.stringify(visited), { hard: true });
		await pick(f, home);
		await f.evaluate(([size, seedSize]) => { PM_SETTINGS_PROJECT_SNAPSHOTS.harbor = { label: 'Harbor', settings: { [size]: seedSize } }; }, [SIZE, SEED_SIZE]);
		await pick(f, 'harbor');
		const first = await look(f, 'harbor');
		t.log(`harbor picked with its seed: ${JSON.stringify(first)}`);
		await t.check('(9) harbor is picked from the title bar before Settings is ever opened (the walk is real)', first.project === 'harbor' && first.settingsOpen === false, JSON.stringify(first), { hard: true });
		await t.check('(9) harbor: the seed it meets first fills its un-authored font size and the authored switch wins, read as supplied', first.source === 'supplied_concept_fixture' && String(first.size) === String(SEED_SIZE) && String(first.live) === String(mine), JSON.stringify(first));
		await t.check('(9) harbor: that read writes the seeded values and the seed mark into its saved Settings, with no Settings save', first.kept && first.kept.seed === true && String(first.kept.size) === String(SEED_SIZE) && String(first.kept.live) === String(mine), JSON.stringify(first.kept));
		await pick(f, home);
		await pick(f, 'harbor');
		const again = await look(f, 'harbor');
		t.log(`harbor picked again: ${JSON.stringify(again)}`);
		await t.check('(9) harbor picked again reads its saved Settings (local_concept_fixture) with the seeded font size and the authored switch', again.project === 'harbor' && again.source === 'local_concept_fixture' && String(again.size) === String(SEED_SIZE) && String(again.live) === String(mine), JSON.stringify(again));
		if (surface === 'normal') {
			await pick(f, home);
			f = await t.app.open({ sandbox: false });
			const survived = await f.evaluate(([prefix]) => !!PM7_SETTINGS_STORE.getItem(prefix + 'harbor') && !(window.PM_SETTINGS_PROJECT_SNAPSHOTS || {}).harbor, [PREFIX]);
			await t.check('(9) a new document keeps harbor\'s saved Settings and has no harbor seed (the walk is real)', survived, String(survived), { hard: true });
			await pick(f, 'harbor');
			const fresh = await look(f, 'harbor');
			t.log(`harbor in a new document: ${JSON.stringify(fresh)}`);
			await t.check('(9) harbor in a new document keeps the seeded font size and the authored switch, read from its saved Settings', fresh.source === 'local_concept_fixture' && String(fresh.size) === String(SEED_SIZE) && String(fresh.live) === String(mine), JSON.stringify(fresh));
		}
		await pick(f, 'loom');
		const legacy = await look(f, 'loom');
		t.log(`loom picked with a saved Overlay Chat Layout: ${JSON.stringify(legacy)}`);
		await t.check('(9) loom is picked from the title bar (the walk is real)', legacy.project === 'loom', JSON.stringify(legacy), { hard: true });
		await t.check(`(9) loom opens with no value and no change marker for the retired ${CHAT}`, legacy.chat === null && legacy.chatChanged === false, JSON.stringify(legacy));
		await t.check(`(9) loom: its saved Settings lose ${CHAT} once read`, legacy.kept && legacy.kept.chat === null && legacy.kept.chatChanged === false, JSON.stringify(legacy.kept));
		await f.locator('#tab-settings').click({ timeout: 15000 });
		await f.locator('#pm-settings-root').first().waitFor({ timeout: 15000 });
		await t.settle();
		await go(t, f, 'safety', 'permissions', 'protected');
		await f.evaluate(() => { document.querySelectorAll('[data-continuous-workspace-body="permissions"] details').forEach((x) => { x.open = true; }); });
		await sleep(500);
		const sw = f.locator(`[data-continuous-workspace-body="permissions"] .toggle[role="switch"][data-setting="${LIVE}"]`).first();
		await t.check(`(9) loom: Protected Files draws the ${LIVE} switch`, (await sw.count()) > 0, '', { hard: true });
		await sw.scrollIntoViewIfNeeded();
		await sw.click({ timeout: 10000 });
		await sleep(900);
		const saved = await look(f, 'loom');
		t.log(`loom after a real save: ${JSON.stringify(saved)}`);
		await t.check(`(9) loom: the click changed and saved ${LIVE} (the save is real)`, String(saved.live) !== String(legacy.live) && saved.kept && typeof saved.kept === 'object' && String(saved.kept.live) === String(saved.live), JSON.stringify(saved), { hard: true });
		await t.check(`(9) loom: after the save, no value or change marker for ${CHAT}, and the saved Settings hold neither`, saved.chat === null && saved.chatChanged === false && saved.kept.chat === null && saved.kept.chatChanged === false, JSON.stringify(saved));
		await pick(f, home);
		await pick(f, 'loom');
		const back = await look(f, 'loom');
		t.log(`loom picked again: ${JSON.stringify(back)}`);
		await t.check(`(9) loom picked again keeps its saved ${LIVE} and has no ${CHAT}`, String(back.live) === String(saved.live) && back.chat === null && back.kept && back.kept.chat === null, JSON.stringify(back));
		await pick(f, home);
		await f.evaluate(([prefix, loaded]) => { delete (window.PM_SETTINGS_PROJECT_SNAPSHOTS || {}).harbor; for (const id of ['harbor', 'loom']) { PM7_SETTINGS_STORE.removeItem(prefix + id); PM7_SETTINGS_STORE.removeItem(loaded + id); } }, [PREFIX, loaded]);
	});
	T('CEN1 rolling back an older Settings copy never brings the retired switch back', async (t) => {
		const f = await settings(t, surface);
		const home = await f.evaluate(() => (PM7_SETTINGS_TOME.project() || {}).id || null);
		await t.check('(7) the page opens on a project (the walk is real)', !!home, String(home), { hard: true });
		const open = (pid) => f.evaluate((p) => { window.PM_ACTIVE_PROJECT_ID = p; PM12_KIMI.reloadProject(); }, pid).then(() => sleep(700));
		const look = () => f.evaluate(([id, live, p, prefix]) => {
			const st = PM12_KIMI.getState();
			const has = (o, k) => !!(o && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k));
			let kept = null; try { kept = JSON.parse(PM7_SETTINGS_STORE.getItem(prefix + encodeURIComponent(p)) || 'null'); } catch (_) { kept = 'unreadable'; }
			const ref = st.settingsSourceSnapshot ? st.settingsSourceSnapshot.rollback_ref : null;
			const rp = ref && st.settingsTransferRollbacks ? st.settingsTransferRollbacks[ref] : null;
			const h0 = (st.settingsTransferHistory || [])[0] || null;
			return {
				project: (PM7_SETTINGS_TOME.project() || {}).id || null, stored: has(st.settings, id), changed: has(st.changed, id),
				value: PM51.value(id) === undefined ? null : PM51.value(id), live: PM51.value(live), ref,
				restorePoint: rp ? { id: has(rp.settings, id) ? rp.settings[id] : 'absent', idChanged: has(rp.changed, id), live: rp.settings ? rp.settings[live] : undefined } : null,
				history: h0 ? { action: h0.action, rollback_ref: h0.rollback_ref || null, available: !!h0.rollback_available, result: h0.result || '' } : null,
				kept: kept && typeof kept === 'object' ? { settings: has(kept.settings, id), changed: has(kept.changed, id) } : kept,
			};
		}, [ID, LIVE, STORED, PREFIX]);
		const none = (r) => r.stored === false && r.changed === false && r.value === null;
		/* the destination: an older project this page stored with the switch On and marked changed */
		await f.evaluate(([id, stored, prefix]) => { PM7_SETTINGS_STORE.setItem(prefix + encodeURIComponent(stored), JSON.stringify({ schema_version: 'pm7.settings.project_projection.v1', settings: { [id]: true }, changed: { [id]: true } })); }, [ID, STORED, PREFIX]);
		await open(STORED);
		const before = await look();
		t.log(`${STORED} opened: ${JSON.stringify(before)}`);
		await t.check(`(7) ${STORED} is the active project (the walk is real)`, before.project === STORED && before.live !== null && before.live !== undefined, JSON.stringify(before), { hard: true });
		/* the source: a supplied fixture whose live switch differs (and which also holds the retired one, as the kit's does) */
		await f.evaluate(([id, live, src, label, now]) => {
			const flip = (v) => (typeof v === 'boolean' ? !v : v === 'on' ? 'off' : 'on');
			window.PM_SETTINGS_PROJECT_SNAPSHOTS = window.PM_SETTINGS_PROJECT_SNAPSHOTS || {};
			PM_SETTINGS_PROJECT_SNAPSHOTS[src] = { label, settings: { [id]: true, [live]: flip(now) }, example: true };
		}, [ID, LIVE, SOURCE, SOURCE_LABEL, before.live]);
		/* Copy settings: Copy from another project › the source › Permissions & security only › Use theirs › Copy settings */
		await go(t, f, 'system', 'settings-transfer');
		const start = f.locator('[data-continuous-workspace-body="settings-transfer"] [data-action="pm51-transfer-start"][data-mode="copy"]').first();
		await start.scrollIntoViewIfNeeded();
		await start.click({ timeout: 10000 });
		await f.locator('.o55g-pane').last().waitFor({ timeout: 15000 });
		const card = f.locator(`.o55g-card[data-action="pm51-transfer-w-source"][data-source="${SOURCE}"]`).first();
		await t.check(`(7) the copy wizard offers ${SOURCE_LABEL} as a source`, (await card.count()) > 0, '', { hard: true });
		await card.click();
		await f.locator('.o55-xfer-cats').first().waitFor({ timeout: 15000 });
		const allBtn = f.locator('[data-action="pm51-transfer-w-all"]').first();
		if (/clear all/i.test((await allBtn.innerText()).trim())) { await allBtn.click(); await sleep(400); }
		await f.locator('.o55g-card[data-action="pm51-transfer-w-cat"]').filter({ hasText: 'Permissions & security' }).first().click();
		await sleep(400);
		for (let i = 0; i < 4; i++) { await f.locator('.o55g-primary').last().click(); await sleep(i < 3 ? 800 : 0); }
		await f.locator('.o55g-pane').first().waitFor({ state: 'detached', timeout: 15000 }).catch(() => {});
		await sleep(900);
		const copied = await look();
		t.log(`after the copy: ${JSON.stringify(copied)}`);
		await t.check(`(7) the copy changed ${LIVE}, saved a restore point and listed it in History (the walk is real)`, String(copied.live) !== String(before.live) && !!copied.ref && !!copied.restorePoint && copied.history && copied.history.rollback_ref === copied.ref && copied.history.available, JSON.stringify(copied), { hard: true });
		/* the restore point as the copy flow saved it before the fix: it captured the live Settings while they still held the
		   switch On and marked changed (main 3be76104bb's flow does exactly this; on this page the live Settings no longer hold
		   it, so the saved bytes are given what that flow wrote) */
		const aged = await f.evaluate(([id, stored, prefix, ref]) => {
			const k = prefix + encodeURIComponent(stored), saved = JSON.parse(PM7_SETTINGS_STORE.getItem(k) || 'null');
			const rp = saved && saved.settingsTransferRollbacks && saved.settingsTransferRollbacks[ref];
			if (!rp || !rp.settings) return { ok: false };
			const had = Object.prototype.hasOwnProperty.call(rp.settings, id);
			rp.settings[id] = true; rp.changed = rp.changed || {}; rp.changed[id] = true;
			PM7_SETTINGS_STORE.setItem(k, JSON.stringify(saved));
			return { ok: true, alreadyHeld: had };
		}, [ID, STORED, PREFIX, copied.ref]);
		t.log(`restore point ${copied.ref}: ${JSON.stringify(aged)}`);
		await t.check('(7) the saved projection holds the restore point (the walk is real)', aged.ok === true, JSON.stringify(aged), { hard: true });
		/* open the saved bytes again */
		await open(home);
		await open(STORED);
		const reread = await look();
		t.log(`${STORED} reopened: ${JSON.stringify(reread)}`);
		await t.check(`(7) ${STORED} reopened with the copy and its restore point (the walk is real)`, reread.project === STORED && String(reread.live) === String(copied.live) && reread.ref === copied.ref && reread.restorePoint && reread.restorePoint.id === true && reread.history && reread.history.available, JSON.stringify(reread), { hard: true });
		await t.check(`(7) reopened, the live Settings hold no value or change marker for ${ID}`, none(reread), JSON.stringify(reread));
		/* History › Roll back, confirmed */
		await go(t, f, 'system', 'settings-transfer');
		const back = f.locator('[data-continuous-workspace-body="settings-transfer"] [data-action="pm51-transfer-rollback"][data-index="0"]').first();
		await t.check('(7) History offers Roll back for the copy', (await back.count()) > 0, '', { hard: true });
		await back.scrollIntoViewIfNeeded();
		await back.click({ timeout: 10000 });
		const confirm = f.locator('section.dialog[role="dialog"] .dialog-footer button.primary').filter({ hasText: 'Roll back' }).first();
		await confirm.waitFor({ timeout: 10000 });
		await confirm.click();
		await sleep(1000);
		const rolled = await look();
		t.log(`after Roll back: ${JSON.stringify(rolled)}`);
		await t.check(`(7) Roll back restored ${LIVE} and marked the copy rolled back (the walk is real)`, String(rolled.live) === String(before.live) && rolled.history && /rolled back/i.test(rolled.history.result) && rolled.history.available === false, JSON.stringify(rolled), { hard: true });
		await t.check(`(7) after Roll back, the live Settings hold no value or change marker for ${ID}`, none(rolled), JSON.stringify(rolled));
		await t.check(`(7) after Roll back, the saved projection holds neither`, rolled.kept && rolled.kept.settings === false && rolled.kept.changed === false, JSON.stringify(rolled.kept));
		await t.check('(7) the history record is kept', rolled.history && rolled.history.action === copied.history.action, JSON.stringify(rolled.history));
		await open(home);
		await open(STORED);
		const last = await look();
		t.log(`${STORED} reopened after Roll back: ${JSON.stringify(last)}`);
		await t.check(`(7) reopened after Roll back: ${LIVE} as restored, no value or change marker for ${ID}`, String(last.live) === String(before.live) && none(last), JSON.stringify(last));
		await open(home);
		await f.evaluate(([src, stored, prefix]) => { delete PM_SETTINGS_PROJECT_SNAPSHOTS[src]; PM7_SETTINGS_STORE.removeItem(prefix + encodeURIComponent(stored)); }, [SOURCE, STORED, PREFIX]);
	});
}
