// PM7KIT-833-ESCAPE-OPEN-MENU. setLookBySetting is written to close a Theme list that the step before it left open. It
//   pressed Escape on the frame's own keyboard, and a Playwright Frame has no `keyboard`: on the stock page, with the
//   Theme list open, the helper threw `Cannot read properties of undefined (reading 'press')` before its first retry.
//   This check leaves the Theme list open and asks the helper for a look: the list must close, the option must be picked
//   and the look must be painted. It fails with the TypeError when the Escape press is broken, and with the helper's own
//   "picker did not open" message when a page keeps the list from closing.
import { setLookBySetting, guardPaintedLook } from '../helpers/settings-look.mjs';

export default async function (t) {
	await t.viewport(1390, 900);
	const f = await t.app.open({ settleMs: 400 });
	await f.locator('#tab-settings').click();
	await f.waitForTimeout(900);
	const found = await f.evaluate(() => {
		const general = document.querySelector('#pm-settings-root [data-action="navigate-domain"][data-domain="general"]');
		if (general) general.click();
		return { general: !!general, picker: !!document.querySelector('select[data-setting="general.visual.theme"]') };
	});
	await f.waitForTimeout(700);
	const trigger = f.locator('select[data-setting="general.visual.theme"]').locator('..').locator('.pm51-dd-trigger').first();
	const listOpen = () => f.evaluate(() => [...document.querySelectorAll('.pm51-dd-list')].some((l) => l.getClientRects().length > 0));
	if (!await t.check('Settings › General is open and the Theme row has its picker', found.general && (await trigger.count()) > 0, JSON.stringify(found))) return;
	await trigger.click({ timeout: 6000 });
	if (!await t.check('the Theme list is left open before the helper is asked for a look', await listOpen())) return;
	let threw = '';
	await setLookBySetting(t, f, 'retro-dark', { toGeneral: false }).catch((e) => { threw = e.message; });
	await t.check('the helper closes the list it found open and sets the look', !threw, threw || 'no error');
	await t.check('the Theme list is closed once the look is set', !(await listOpen()));
	await guardPaintedLook(t, f, 'retro-dark', 'Open Theme list');
}
