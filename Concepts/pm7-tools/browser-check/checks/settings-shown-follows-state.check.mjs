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
		await f.waitForSelector(`[data-continuous-workspace-body="${ws}"][data-workspace-mounted="true"]`, { timeout: 15000 });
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

export const tests = {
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
