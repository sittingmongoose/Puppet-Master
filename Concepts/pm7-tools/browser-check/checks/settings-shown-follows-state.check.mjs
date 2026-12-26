const SANDBOX_FOCUS = /Permissions policy violation: focus-without-user-activation/;
const IMPORT_CHOICE = 'system.mcp.import-external';

const frames = (f, ms = 80) => f.evaluate((ms) => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(done, ms)))), ms);

async function openSpace(t, ws) {
	await t.viewport(1440, 900);
	const f = await t.app.open({ sandbox: t.app.sandboxed(false), settleMs: 900 });
	await f.locator('#tab-settings').click();
	await f.waitForSelector('#pm-settings-root .domain-link[data-domain]', { timeout: 15000 });
	const domains = await f.evaluate(() => [...new Set([...document.querySelectorAll('#pm-settings-root .domain-link[data-domain]')].map((el) => el.getAttribute('data-domain')))]);
	for (const domain of domains) {
		await f.evaluate((d) => window.PM51.go(d, '__domain__'), domain);
		await frames(f, 150);
		if (!(await f.evaluate((w) => !!document.querySelector(`#pm-settings-root .workspace-tab[data-workspace="${w}"]`), ws))) continue;
		await f.evaluate(([d, w]) => window.PM51.go(d, w), [domain, ws]);
		await f.locator(`[data-continuous-workspace-body="${ws}"][data-workspace-mounted="true"]`).first().waitFor({ timeout: 15000 });
		await frames(f, 250);
		return f;
	}
	throw new Error(`no settings space named ${ws}`);
}

async function openAll(f, ws) {
	await f.evaluate((w) => {
		const body = document.querySelector(`[data-continuous-workspace-body="${w}"]`);
		for (const d of body.querySelectorAll('details.pm51-advanced')) d.open = true;
		if (window.PM51.fillDisclosure) window.PM51.fillDisclosure(body);
	}, ws);
	await frames(f, 150);
}

const permissionsNow = (f) => f.evaluate(() => {
	const body = document.querySelector('[data-continuous-workspace-body="permissions"]');
	const table = body.querySelector('.pm51-perm-table');
	return {
		title: (body.querySelector('.pm51-detail h2, .pm51-detail h3, .pm51-detail-title') || {}).textContent || '',
		answers: [...body.querySelectorAll('.o55-perm-answers')].map((el) => el.textContent.replace(/\s+/g, ' ').trim() + [...el.querySelectorAll('[aria-checked="true"], [aria-pressed="true"], .active')].map((n) => n.textContent.trim()).join(',')).join(''),
		rows: table ? [...table.querySelectorAll('tbody tr')].map((tr) => [...tr.cells].map((c) => c.textContent.trim()).join(' | ')) : [],
	};
});

const wizardNow = (f) => f.evaluate((choice) => {
	const win = document.querySelector('.drawer-wrap:not([data-closing]) .o55g-win');
	if (!win) return null;
	const note = win.querySelector('.o55g-main .pm51-note');
	const chosen = win.querySelector(`[data-setting="${choice}"][aria-checked="true"]`);
	return { words: note ? note.textContent.replace(/\s+/g, ' ').trim() : '', value: chosen ? chosen.dataset.value : null };
}, IMPORT_CHOICE);

async function chooseImport(f, value) {
	await f.locator(`.o55g-win [data-setting="${IMPORT_CHOICE}"][data-value="${value}"]`).first().click();
	await frames(f, 350);
}

const DRAWER = '.drawer-wrap:not([data-closing])';

async function press(f, selector) {
	await f.locator(selector).first().click();
	await frames(f, 450);
}

async function reach(f, ws, selector) {
	const shown = () => f.locator(selector).first().isVisible();
	if (await shown()) return;
	const tabs = await f.evaluate((w) => [...document.querySelectorAll(`[data-continuous-workspace-body="${w}"] .manager-tab[data-tab]`)].map((el) => el.getAttribute('data-tab')), ws);
	for (const tab of tabs) {
		await f.locator(`[data-continuous-workspace-body="${ws}"] .manager-tab[data-tab="${tab}"]`).click();
		await frames(f, 450);
		await openAll(f, ws);
		if (await shown()) return;
	}
	throw new Error(`nothing matches ${selector} in ${ws}`);
}

const headState = (f) => f.locator(`${DRAWER} .pm51-hero-status`).textContent();
const isOn = async (locator) => (await locator.getAttribute('aria-checked')) === 'true';

async function showEveryItem(f, body) {
	await press(f, `${body} .o55-toolbar .pm51-dd-trigger`);
	await f.locator('.pm51-dd-list .pm51-popout-item').filter({ hasText: /^All$/ }).first().click();
	await frames(f, 450);
}

async function sheetAndListFollow(t, ws, open, toggle, listEveryItem) {
	const f = await openSpace(t, ws);
	const body = `[data-continuous-workspace-body="${ws}"]`;
	await reach(f, ws, `${body} [data-action="${open}"]`);
	if (listEveryItem) await listEveryItem(f, body);
	const ids = await f.evaluate(([b, a]) => [...document.querySelectorAll(`${b} [data-action="${a}"][data-id]`)].map((el) => el.dataset.id), [body, open]);
	const followed = new Map();
	for (const id of ids) {
		await press(f, `${body} [data-action="${open}"][data-id="${id}"]`);
		const sheetSwitch = f.locator(`${DRAWER} [data-action="${toggle}"][data-id="${id}"]`);
		if (!(await sheetSwitch.count())) {
			const onPage = f.locator(`${body} [data-action="${toggle}"][data-id="${id}"]`);
			await t.check(`${ws} ${id} without a panel switch has none in its row either`, !await onPage.count());
			await press(f, `${DRAWER} .pm51-panel-close`);
			continue;
		}
		const behind = () => f.evaluate(([b, a, t, i]) => {
			const opener = document.querySelector(`${b} [data-action="${a}"][data-id="${i}"]`);
			const row = opener.closest('.pm51-row') || opener;
			const own = document.querySelector(`${b} [data-action="${t}"][data-id="${i}"]`);
			return `${own ? own.getAttribute('aria-checked') : ''} ${row.textContent.replace(/\s+/g, ' ').trim()}`;
		}, [body, open, toggle, id]);
		const read = async () => ({ sheet: await isOn(sheetSwitch), list: await behind(), head: (await headState(f)).trim() });
		const before = await read();
		await sheetSwitch.click();
		await frames(f, 450);
		const after = await read();
		await t.check(`${ws} ${id}: switched in its sheet, the list behind follows`, after.sheet !== before.sheet && after.list !== before.list, JSON.stringify({ before, after }));
		await t.check(`${ws} ${id}: the sheet's head says what the switch now says`, after.head !== before.head && /^off$/i.test(after.head) === !after.sheet, JSON.stringify({ before, after }));
		await sheetSwitch.click();
		await frames(f, 450);
		const back = await read();
		await t.check(`${ws} ${id}: switched back, all is as it was`, JSON.stringify(back) === JSON.stringify(before), JSON.stringify({ before, back }));
		await press(f, `${DRAWER} .pm51-panel-close`);
		followed.set(id, { before, after, back });
	}
	if (!followed.size) throw new Error(`no item with a sheet switch and a head that follows it in ${ws}`);
	return followed;
}

export const tests = {
	'a changed answer is what the profile and the table then say': async (t) => {
		const f = await openSpace(t, 'permissions');
		const body = '[data-continuous-workspace-body="permissions"]';
		await press(f, `${body} [data-action="pm51-permissions-profile-copy"]`);
		for (let i = 0; i < 8 && (await f.locator(`${DRAWER} .o55g-win`).count()); i++) await press(f, '.o55g-win .o55g-foot .btn.primary');
		await openAll(f, 'permissions');
		const use = f.locator(`${body} [data-action="pm51-permissions-profile-use"]`);
		if (await use.count()) await press(f, `${body} [data-action="pm51-permissions-profile-use"]`);
		await openAll(f, 'permissions');
		const files = `${body} [data-action="pm51-permissions-ability"][data-key="files"][data-value="deny"]`;
		const before = await permissionsNow(f);
		await press(f, files);
		await openAll(f, 'permissions');
		const after = await permissionsNow(f);
		const row = (now) => now.rows.find((r) => r.startsWith('Project files')) || '';
		await t.check('the answer is the one pressed', (await f.locator(files).getAttribute('aria-pressed')) === 'true');
		await t.check('the table says the new answer', !!row(before) && row(after) !== row(before), `${row(before)} then ${row(after)}`);
		await t.check('the focus stays on the pressed answer', await f.evaluate(() => document.activeElement?.dataset?.action === 'pm51-permissions-ability' && document.activeElement.dataset.value === 'deny'), await f.evaluate(() => document.activeElement?.outerHTML.slice(0, 120)));
		await reach(f, 'permissions', `${body} [data-action="pm51-permissions-path"]`);
		await press(f, `${body} [data-action="pm51-permissions-path"]`);
		await press(f, `${DRAWER} [data-action="pm51-permissions-path-toggle"]`);
		await reach(f, 'permissions', `${body} .pm51-perm-table`).catch(() => {});
		await press(f, `${body} .manager-tab[data-tab="profiles"]`);
		await openAll(f, 'permissions');
		const counts = await f.evaluate((b) => [...document.querySelector(b).textContent.replace(/\s+/g, ' ').matchAll(/(\d+) (?:protected|boundaries applied)|Protected paths(\d+)/g)].map((m) => Number(m[1] ?? m[2])), body);
		await t.check('one path switched off: every count of protected paths agrees', counts.length >= 3 && new Set(counts).size === 1, counts.join(', '));
	},
	'an agent switched off says so in its sheet and behind it': async (t) => {
		const f = await openSpace(t, 'notifications');
		const body = '[data-continuous-workspace-body="notifications"]';
		await reach(f, 'notifications', `${body} [data-action="pm51-notifications-group"]`);
		const agent = `${body} [data-action="pm51-notifications-group"]`;
		const behind = () => f.locator(agent).first().evaluate((el) => (el.closest('.pm51-row') || el).textContent.replace(/\s+/g, ' ').trim());
		const listBefore = await behind();
		await press(f, agent);
		const agentSwitch = `${DRAWER} [data-action="pm51-notifications-group-toggle"]`;
		const headBefore = await headState(f);
		await press(f, agentSwitch);
		const headAfter = await headState(f);
		await t.check("the sheet's head follows the switch", headAfter.trim() !== headBefore.trim(), `${headBefore} then ${headAfter}`);
		await t.check('the list behind follows the switch', (await behind()) !== listBefore, `${listBefore} then ${await behind()}`);
		await press(f, agentSwitch);
		await t.check('switched back, both are as they were', (await headState(f)).trim() === headBefore.trim() && (await behind()) === listBefore);
	},
	'a free route switched in the list of routes says its new state': async (t) => {
		const f = await openSpace(t, 'providers');
		const body = '[data-continuous-workspace-body="providers"]';
		const routes = f.locator(`${body} [data-action="pm51-providers-routes"]`);
		const providers = await f.evaluate((b) => [...document.querySelectorAll(`${b} [data-action="select-provider"]`)].map((el) => el.dataset.id || el.dataset.provider), body);
		for (const id of providers) {
			if (await routes.first().isVisible()) break;
			await press(f, `${body} [data-action="select-provider"]:is([data-id="${id}"], [data-provider="${id}"])`);
		}
		await press(f, `${body} [data-action="pm51-providers-routes"]`);
		const route = f.locator(`${DRAWER} [data-action="pm51-providers-route-toggle"]`).first();
		const status = () => route.evaluate((el) => el.closest('.pm51-row').querySelector('.pm51-status').textContent.trim());
		const [wasOn, was] = [await isOn(route), await status()];
		await route.click();
		await frames(f, 450);
		const now = await status();
		await t.check('the word beside the switch follows it', now !== was && (now === 'Off') === wasOn, `${was} then ${now}`);
		await route.click();
		await frames(f, 450);
		await t.check('switched back, the word is as it was', (await status()) === was, `${was} then ${await status()}`);
	},
	'a plugin switched off in its sheet': async (t) => {
		const tested = await sheetAndListFollow(t, 'plugins', 'pm51-plugins-open', 'pm51-plugins-toggle', showEveryItem);
		const lint = tested.get('team-lint');
		await t.check('Team Lint Rules goes from Needs attention to Off and back', lint?.before.head === 'Needs attention' && lint.after.head === 'Off' && lint.back.head === 'Needs attention', JSON.stringify(lint || [...tested.keys()]));
	},
	'a server switched off in its sheet': async (t) => {
		await sheetAndListFollow(t, 'mcp', 'pm51-mcp-open', 'pm51-mcp-toggle');
	},
	'the button over a list of choices says what it will do': async (t) => {
		const f = await openSpace(t, 'settings-transfer');
		await press(f, '[data-continuous-workspace-body="settings-transfer"] [data-action="pm51-transfer-start"][data-mode="copy"]');
		const all = f.locator('.o55g-win [data-action="pm51-transfer-w-all"]');
		await press(f, '.o55g-win [data-action="pm51-transfer-w-source"]');
		for (let i = 0; i < 3 && !(await all.count()); i++) await press(f, '.o55g-win .o55g-foot .o55g-primary');
		const words = async () => [(await all.textContent()).trim(), (await f.locator('.o55g-win .o55-xfer-all .o55-quiet-line').textContent()).trim()].join(' | ');
		if (!/Clear all/.test(await words())) await press(f, '.o55g-win [data-action="pm51-transfer-w-all"]');
		const full = await words();
		await press(f, '.o55g-win [data-action="pm51-transfer-w-cat"]');
		const less = await words();
		await t.check('one choice taken out: the button offers to select all', /^Select all/.test(less), `${full} then ${less}`);
		await press(f, '.o55g-win [data-action="pm51-transfer-w-cat"]');
		await t.check('put back: the button offers to clear all', (await words()) === full, await words());
	},
	'what is in force is read from the profile in use': async (t) => {
		const f = await openSpace(t, 'permissions');
		const ids = await f.evaluate(() => [...document.querySelectorAll('[data-continuous-workspace-body="permissions"] [data-action="pm51-select"][data-id]')].map((el) => el.getAttribute('data-id')));
		await t.check('several profiles to look at', ids.length >= 2, `${ids.length}`);
		const seen = [];
		for (const id of ids) {
			await f.locator(`[data-continuous-workspace-body="permissions"] [data-action="pm51-select"][data-id="${id}"]`).first().click();
			await frames(f, 300);
			await openAll(f, 'permissions');
			seen.push({ id, ...(await permissionsNow(f)) });
		}
		const first = seen[0];
		t.log(JSON.stringify(seen.map((s) => ({ id: s.id, rows: s.rows }))));
		await t.check('the detail beside the table does follow the profile looked at', new Set(seen.map((s) => s.answers)).size > 1, `${new Set(seen.map((s) => s.answers)).size} different`);
		await t.check('the table has its rows', first.rows.length >= 5, first.rows.join(' / '));
		for (const s of seen.slice(1)) {
			const differs = s.rows.filter((row, i) => row !== first.rows[i]);
			await t.check(`looking at ${s.id} leaves "Effective access now" as it was`, !differs.length && s.rows.length === first.rows.length, differs.join(' / '));
		}
		if (t.app.sandboxed(false)) await t.noConsoleErrors('console (sandbox focus policy)', { allow: [SANDBOX_FOCUS] });
	},
	'a wizard step says what its own switch now says': async (t) => {
		const f = await openSpace(t, 'mcp');
		await openAll(f, 'mcp');
		await f.locator('[data-action="pm51-mcp-import"]').first().click();
		await f.waitForSelector('.drawer-wrap.is-open .o55g-win', { timeout: 15000 });
		await frames(f, 500);
		const first = await wizardNow(f);
		await t.check('the first step has no such switch', first && first.value === null, JSON.stringify(first));
		await f.locator('.o55g-win .o55g-foot .btn.primary, .o55g-win .o55g-next').first().click();
		await f.waitForSelector(`.o55g-win [data-setting="${IMPORT_CHOICE}"]`, { state: 'attached', timeout: 15000 });
		await frames(f, 600);
		const before = await wizardNow(f);
		const other = before.value === 'Ask me first' ? 'Off until reviewed' : 'Ask me first';
		await chooseImport(f, other);
		const after = await wizardNow(f);
		await chooseImport(f, before.value);
		const back = await wizardNow(f);
		t.log(JSON.stringify({ before, after, back }));
		await t.check('the choice changed', after.value === other, `${before.value} to ${after.value}`);
		await t.check('the words changed with it', !!before.words && after.words !== before.words, `${after.value}: ${after.words}`);
		await t.check('changing it back brings the first words back', back.value === before.value && back.words === before.words, `${back.value}: ${back.words}`);
		if (t.app.sandboxed(false)) await t.noConsoleErrors('console (sandbox focus policy)', { allow: [SANDBOX_FOCUS] });
	},
};
