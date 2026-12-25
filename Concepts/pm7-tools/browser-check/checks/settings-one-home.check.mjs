import { goPage, listPages } from '../helpers/settings-pages.mjs';

const QUIET = 'general.interaction.quiet-hours';
const CONTINUE = 'general.startup.continue';
const ORDER = 'code.editing.agent-tool-order';
const HELPERS = 'planning.testing.browser-helper-screenshots';
const NOTIFICATIONS = 'general › notifications › quiet';
const HOMES = {
	[QUIET]: [NOTIFICATIONS, 'Quiet hours'],
	[`${QUIET}-start`]: [NOTIFICATIONS, 'Quiet hours'],
	[`${QUIET}-end`]: [NOTIFICATIONS, 'Quiet hours'],
	[`${QUIET}-weekends`]: [NOTIFICATIONS, 'Quiet hours'],
	[`${QUIET}-held`]: [NOTIFICATIONS, 'During quiet hours'],
	[`${QUIET}-urgent-repeat`]: [NOTIFICATIONS, 'During quiet hours'],
	[`${QUIET}-agents`]: [NOTIFICATIONS, 'More options'],
	[`${QUIET}-time-zone`]: [NOTIFICATIONS, 'More options'],
	[`${QUIET}-in-app`]: ['general › notifications › destinations', 'Destination'],
	[`${CONTINUE}-goals`]: ['servers-access › servers › devices', 'Continue on another device'],
	[`${CONTINUE}-chats`]: ['servers-access › servers › devices', 'Continue on another device'],
	[`${CONTINUE}-terminals`]: ['servers-access › servers › devices', 'Continue on another device'],
	[`${CONTINUE}-unsaved-editors`]: ['servers-access › servers › devices', 'Continue on another device'],
	[`${CONTINUE}-debug-sessions`]: ['servers-access › servers › devices', 'Continue on another device'],
	[ORDER]: ['code › toolchain › agent-tools', 'Which tool goes first'],
	[HELPERS]: ['source › browser-scm › screenshots', 'Screenshots'],
};
const SAME_WORDS_OTHER_THING = new Set(['code › testing › profiles | Time limit', 'memory › context-memory | Show', 'projects › project-settings | Show']);

const READ = (ws) => {
	const body = ws ? document.querySelector(`[data-continuous-workspace-body="${ws}"]`) : document.querySelector('#settings-document');
	const homes = [], hand = [];
	for (const el of body ? body.querySelectorAll('[id^="setting-"], [data-setting-id]') : []) {
		const id = el.dataset.settingId || el.id.slice('setting-'.length);
		if (el.parentElement.closest(`[id="setting-${id}"], [data-setting-id="${id}"]`)) continue;
		homes.push({ id, group: el.closest('section, details')?.querySelector('h3, h4, summary')?.textContent.trim() || '' });
	}
	for (const el of body ? body.querySelectorAll('[role="switch"], select, [role="radiogroup"]') : []) {
		if (el.dataset.setting || el.closest('[data-setting-id], [id^="setting-"]')) continue;
		hand.push((el.getAttribute('aria-label') || '').trim());
	}
	return { homes, hand };
};

async function settings(t, surface) {
	await t.viewport(1440, 1000);
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout();
	await f.locator('#tab-settings').click();
	await t.settle();
	return f;
}
const value = (f, id) => f.evaluate((i) => PM51.value(i), id);
async function pick(t, f, select, name) {
	await select.locator('..').locator('.pm51-dd-trigger').first().click();
	await f.getByRole('option', { name: new RegExp(`^${name}`) }).first().click({ timeout: 8000 });
	await f.locator('.pm51-dd-list').waitFor({ state: 'hidden', timeout: 8000 });
	await t.settle();
}

export const tests = {};
for (const surface of ['normal', 'sandbox']) {
	const T = (name, fn) => { tests[`${name} (${surface})`] = async (t) => { if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; } await fn(t); }; };

	T('every setting has one home', async (t) => {
		const f = await settings(t, surface);
		const labels = new Map(await f.evaluate(() => Object.values(window.PM12_REFERENCE.byCat).flatMap((c) => c.settings || []).filter((s) => PM51.setting(s.id)).map((s) => [PM51.rowLabel(PM51.setting(s.id)).toLowerCase(), s.id])));
		const at = new Map(), repeated = [];
		for (const page of await listPages(f)) {
			if (page.domain === 'home') continue;
			await goPage(f, page);
			const name = [page.domain, page.ws, page.tab].filter(Boolean).join(' › ');
			const { homes, hand } = await f.evaluate(READ, page.ws);
			for (const { id, group } of homes) at.set(id, [...(at.get(id) || []), [name, group]]);
			for (const words of new Set(hand)) if (labels.has(words.toLowerCase()) && !SAME_WORDS_OTHER_THING.has(`${name} | ${words}`)) repeated.push(`${name} | ${words} | ${labels.get(words.toLowerCase())}`);
		}
		const wrong = Object.entries(HOMES).filter(([id, home]) => JSON.stringify(at.get(id)) !== JSON.stringify([home])).map(([id]) => `${id}: ${JSON.stringify(at.get(id) || [])}`);
		await t.check('quiet hours, continuing, the tool order and helper screenshots stand once, each on its own page', !wrong.length, wrong.join(' · '));
		await t.check('no control outside a setting carries the name of a setting', !repeated.length, repeated.join(' · '));
	});

	T('what is chosen on these pages is the setting', async (t) => {
		const f = await settings(t, surface);
		const row = (id) => f.locator(`[id="setting-${id}"]`).first();
		await goPage(f, { domain: 'general', ws: 'notifications', tab: 'quiet' });
		await row(QUIET).locator('[role="switch"]').click();
		await pick(t, f, row(`${QUIET}-end`).locator('select'), '7:00 AM');
		await pick(t, f, row(`${QUIET}-weekends`).locator('select'), 'Quiet all weekend');
		await t.check('quiet hours are on, end at 07:00 and last all weekend', await value(f, QUIET) === true && await value(f, `${QUIET}-end`) === '07:00' && await value(f, `${QUIET}-weekends`) === 'all_weekend', JSON.stringify([await value(f, QUIET), await value(f, `${QUIET}-end`), await value(f, `${QUIET}-weekends`)]));
		await row(`${QUIET}-end`).locator('.pm51-dd-trigger').click();
		const start = f.getByRole('option', { name: '10:30 PM' }).first();
		await t.check('the start is greyed out among the ends, with its reason', await start.getAttribute('aria-disabled') === 'true' && /start then/.test(await start.textContent()), await start.textContent());
		await t.page.keyboard.press('Escape');

		await goPage(f, { domain: 'general', ws: 'notifications', tab: 'destinations' });
		await pick(t, f, f.locator(`select[data-setting="${QUIET}-in-app"]`).first(), 'Hold everything');
		await goPage(f, { domain: 'general', ws: 'notifications', tab: 'quiet' });
		const reach = await f.locator('[data-continuous-workspace-body="notifications"] .pm51-row', { hasText: 'Still reaches you' }).first().innerText();
		await t.check('In this app holds everything, and the count of destinations follows', await value(f, `${QUIET}-in-app`) === 'hold' && /2 of 4 destinations/.test(reach), reach.replace(/\s+/g, ' '));

		await f.evaluate((id) => PM51.revealSetting(id), `${QUIET}-system`);
		const tray = f.locator(`[data-continuous-workspace-body="notifications"] .pm51-detail-head`).first();
		await f.locator(`select[data-setting="${QUIET}-system"]`).waitFor({ state: 'attached', timeout: 15000 });
		await t.check('looking for the choice of System / tray opens that destination', /System notifications/.test(await tray.innerText()), await tray.innerText());

		await goPage(f, { domain: 'servers-access', ws: 'servers', tab: 'devices' });
		await row(`${CONTINUE}-chats`).locator('[role="switch"]').click();
		await t.check('chats stay behind on this device', await value(f, `${CONTINUE}-chats`) === false, String(await value(f, `${CONTINUE}-chats`)));

		await goPage(f, { domain: 'code', ws: 'toolchain', tab: 'agent-tools' });
		await f.locator(`[data-setting-id="${ORDER}"] button`).nth(1).click();
		const order = JSON.stringify(await value(f, ORDER)), first = await f.locator(`[data-setting-id="${ORDER}"] .pm51-toolchain-order-name`).first().innerText();
		await t.check('Move up writes the list of tools by their owners', order === '["plugin:github","builtin:browser","mcp:filesystem-mcp"]' && first === 'GitHub Tools', `${first} ${order}`);
	});

	T('a choice made before these were settings moves over once', async (t) => {
		const f = await settings(t, surface);
		await f.evaluate(() => { PM51.s().serverProject.continuity = { Goals: false, Chats: true, Terminals: false, 'Unsaved editors': true, 'Debug sessions': false }; PM51.s().browser.share = 'Never'; });
		await goPage(f, { domain: 'servers-access', ws: 'servers', tab: 'devices' });
		await goPage(f, { domain: 'source', ws: 'browser-scm', tab: 'screenshots' });
		const kept = await f.evaluate(() => [PM51.s().serverProject.continuity, PM51.s().browser.share].map((x) => x === undefined));
		await t.check('goals stay behind and helpers never see a screenshot, as chosen before', await value(f, `${CONTINUE}-goals`) === false && await value(f, HELPERS) === 'Never' && kept.every(Boolean), JSON.stringify([await value(f, `${CONTINUE}-goals`), await value(f, HELPERS), kept]));
	});
}
