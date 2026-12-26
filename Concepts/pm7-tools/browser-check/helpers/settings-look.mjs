// A look for a Settings check, set the way a person sets it and checked as painted.
//
// t.app.look (the config helper) paints PM_THEME without saving it (persist:false). Settings writes its state on almost
// every action (saveState -> PM7_SETTINGS_TOME.save -> applyPaint, base/script/pm4-settings-js.js:2245), and applyPaint
// puts the saved look back, so a check that sets a look with t.app.look and then opens, navigates or changes anything in
// Settings measures the saved look (Basic Dark) while its cell names another (sol-recheck-b10, astra-review-l1s).
//
// setLookBySetting picks the family and the light-or-dark mode through Settings' own Theme and "Light or dark" rows, so
// the pair is saved and every later Settings render keeps it (moved here from settings-layout and settings-inspector-fit,
// where it was written twice; same steps).
// guardPaintedLook reads back what is painted right before a measurement: html[data-theme] (NieR: PM_NIER on and the
// mode's slug), and a pixel sample of the Settings page taken from a real screenshot. The sample's light-or-dark must be
// the look's mode, and for any look but Basic Dark it must differ from the Basic Dark sample this page painted when it
// opened (captureBaseline), so a page repainted back to Basic Dark fails even if an attribute were right.
// --set lookBite=1 paints Basic Dark back (persist:false, as the reset did) right before every guard, to show it fails.
import { decodePng } from './activity-cover-pixels.mjs';

const settled = () => !(window.PM_LOOK_COVERED && PM_LOOK_COVERED()) && !(window.PM_THEME_TRANSITION && PM_THEME_TRANSITION.busy && PM_THEME_TRANSITION.busy());
const baselines = new WeakMap();   // test (t) -> the Basic Dark sample of its first page (one colour at every size)

/* the patch sampled: the Settings document's lower right, a stretch of page background beside the rows (a median, so a
   stray glyph or edge in it does not decide). Window coordinates, the frame's own offset added in the sandbox. */
async function patchRect(t, f) {
	const r = await f.evaluate(() => {
		const sc = document.querySelector('#settings-document') || document.querySelector('#panel-settings');
		if (!sc) return null;
		const b = sc.getBoundingClientRect();
		let right = Math.min(b.right, innerWidth), bottom = Math.min(b.bottom, innerHeight);
		for (let n = sc.parentElement; n; n = n.parentElement) {
			const { overflowX, overflowY } = getComputedStyle(n), a = n.getBoundingClientRect();
			if (overflowX !== 'visible') right = Math.min(right, a.right);
			if (overflowY !== 'visible') bottom = Math.min(bottom, a.bottom);
		}
		return { x: Math.round(right - 76), y: Math.round(bottom - 52), width: 48, height: 32 };
	});
	if (!r) return null;
	let ox = 0, oy = 0;
	if (f !== t.page.mainFrame()) {
		const el = await f.frameElement().catch(() => null);
		const fb = el && (await el.boundingBox());
		if (fb) { ox = fb.x; oy = fb.y; }
	}
	return { x: r.x + ox, y: r.y + oy, width: r.width, height: r.height };
}
async function sample(t, f) {
	const clip = await patchRect(t, f);
	if (!clip) return null;
	const png = decodePng(await t.page.screenshot({ clip }));
	const px = [];
	for (let i = 0; i < png.width * png.height; i++) px.push([png.data[i * 4], png.data[i * 4 + 1], png.data[i * 4 + 2]]);
	const med = (k) => px.map((p) => p[k]).sort((x, y) => x - y)[Math.floor(px.length / 2)];
	const c = [med(0), med(1), med(2)];
	return { rgb: c, lum: (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255 };
}
const READ_TOLERANCE = 2;
const MAX_READS = 12;
const appFrames = (f, count) => f.evaluate((n) => new Promise((done) => {
	const giveUp = setTimeout(done, 1500);
	const next = (left) => (left ? requestAnimationFrame(() => next(left - 1)) : (clearTimeout(giveUp), done()));
	next(n);
}), count);
async function steadySample(t, f) {
	let last = null, firstRgb = null;
	for (let reads = 1; reads <= MAX_READS; reads++) {
		await appFrames(f, 2).catch(() => {});
		const s = await sample(t, f);
		if (!s) return null;
		firstRgb = firstRgb || s.rgb;
		if (last && s.rgb.every((v, i) => Math.abs(v - last.rgb[i]) <= READ_TOLERANCE)) return { ...s, reads, firstRgb };
		last = s;
	}
	return { ...last, reads: MAX_READS, firstRgb, unsteady: true };
}
const readNote = (s) => (s && (s.unsteady || s.reads > 2) ? `${s.unsteady ? `no two reads agreed in ${s.reads}` : `steady after ${s.reads} reads`}, first read rgb(${s.firstRgb.join(',')})` : '');
const painted = (f) => f.evaluate(() => {
	const theme = document.documentElement.getAttribute('data-theme') || '';
	return { theme, nier: !!(window.PM_NIER && PM_NIER.on()) || theme.startsWith('nier') || document.documentElement.getAttribute('data-o55-nier') === 'on' };
});
export function lookHeld(look, got) {
	const [family, mode] = String(look || '').split('-');
	return family === 'nier' ? !!(got.nier && String(got.theme).endsWith('-' + mode)) : !got.nier && got.theme === look;
}

async function paintLook(f, look, nier) {
	await f.evaluate(async ([theme, on]) => {
		const [family, mode] = theme.split('-');
		if (window.PM_NIER && PM_NIER.on() !== on) await PM_NIER.set(on, { persist: false });
		if (!on) { PM_THEME.setFamily(family, { persist: false }); PM_THEME.setMode(mode, { persist: false }); }
	}, [look, nier]);
	await f.waitForFunction(settled, null, { timeout: 20000 }).catch(() => {});
	await appFrames(f, 4);
}

export async function captureBaseline(t, f) {
	if (baselines.has(t)) return baselines.get(t);
	await f.waitForFunction(settled, null, { timeout: 15000 }).catch(() => {});
	const was = await painted(f), away = !lookHeld('basic-dark', was);
	if (away) await paintLook(f, 'basic-dark', false);
	const s = lookHeld('basic-dark', await painted(f)) ? await steadySample(t, f) : null;
	if (away) await paintLook(f, was.theme, was.nier);
	if (s) baselines.set(t, s);
	if (readNote(s)) t.log(`Basic Dark baseline: ${readNote(s)}`);
	return s;
}

/* A Theme row's dropdown, pressed as a person presses it. The row that timed out (833, Retro Dark 1390x900) was a bare
   `trigger.click()`: a press landed while the page was still taking input back or a list from the step before was already
   open, so the next step hunted an option under a closed list and waited out Playwright's 30 s. Here a list left open is
   closed first, the press is bounded (6 s) and retried three times, and the list must be open before an option is picked.
   A picker that never opens throws, so the cell fails with the reason instead of passing or hanging. */
async function openPicker(t, f, setting, what) {
	const trigger = f.locator(`select[data-setting="${setting}"]`).locator('..').locator('.pm51-dd-trigger').first();
	const list = f.locator('.pm51-dd-list');
	const listsOpen = () => f.evaluate(() => [...document.querySelectorAll('.pm51-dd-list')].some((l) => l.getClientRects().length > 0));
	for (let attempt = 1; attempt <= 3; attempt++) {
		if (await listsOpen()) {
			/* Escape goes through the trigger's own locator: `f` is a Frame, and a Frame has no `keyboard`, so the guard
			   threw `Cannot read properties of undefined (reading 'press')` on the very open list it exists to close
			   (PM7KIT-833-ESCAPE-OPEN-MENU). The list closes on a document-level keydown, so a press focused on its
			   trigger reaches it on both surfaces; the page's keyboard is the fallback if the trigger is gone. */
			const escaped = await trigger.press('Escape', { timeout: 2000 }).then(() => true).catch(() => false);
			if (!escaped) await t.page.keyboard.press('Escape').catch(() => {});
			await list.waitFor({ state: 'hidden', timeout: 3000 }).catch(() => {});
			if (await listsOpen()) await trigger.click({ timeout: 4000 }).catch(() => {});
			await list.waitFor({ state: 'hidden', timeout: 3000 }).catch(() => {});
			if (!(await listsOpen())) continue;   // closed: press it open on the next pass
		}
		await trigger.scrollIntoViewIfNeeded({ timeout: 5000 }).catch(() => {});
		const pressed = await trigger.click({ timeout: 6000 }).then(() => true).catch(() => false);
		if (pressed && await list.waitFor({ state: 'visible', timeout: 5000 }).then(() => true).catch(() => false)) return true;
		await t.page.waitForTimeout(250);
	}
	throw new Error(`Theme › ${what}: the "${setting}" picker did not open after 3 bounded presses`);
}

/* toGeneral: open General first (the Theme rows live there); a caller already on General passes false */
export async function setLookBySetting(t, f, look, { toGeneral = true } = {}) {
	await captureBaseline(t, f);
	const [family, mode] = look.split('-');
	if (toGeneral) {
		const general = f.locator('#pm-settings-root [data-action="navigate-domain"][data-domain="general"]').first();
		if (await general.count()) {
			/* At narrow widths a container query folds the domain rail off-canvas (below 720px): the General link is
			   drawn but translated out of the viewport, so a press on it times out (FO222-R2-740-SETTINGS-HELPER). Open
			   the rail through the visible mobile-menu toggle first, the way a person does; navigate() closes it again.
			   At wider widths the toggle is hidden and the link is pressed directly, as before. */
			const toggle = f.locator('#pm-settings-root .mobile-menu[data-action="toggle-rail"]').first();
			if (await toggle.isVisible().catch(() => false)) {
				const railOpen = () => { const s = document.querySelector('#pm-settings-root .pm-shell'); return !!(s && s.classList.contains('rail-open')); };
				if (!(await f.evaluate(railOpen).catch(() => false))) {
					await toggle.click();
					await f.waitForFunction(railOpen, null, { timeout: 5000 }).catch(() => {});
				}
			}
			await general.click(); await f.waitForTimeout(700);
		}
	}
	for (const [setting, value] of [
		['general.visual.theme', family === 'nier' ? 'NieR' : family[0].toUpperCase() + family.slice(1)],
		['general.visual.theme-mode', mode === 'light' ? 'Light' : 'Dark'],
	]) {
		const labels = await f.locator(`select[data-setting="${setting}"] option`).allTextContents();
		const name = labels.includes(value) ? value : `${value} ${mode === 'light' ? 'Light' : 'Dark'}`;
		await openPicker(t, f, setting, name);
		await f.getByRole('option', { name, exact: true }).click({ timeout: 8000 });
		await f.locator('.pm51-dd-list').waitFor({ state: 'hidden', timeout: 8000 }).catch(() => {});
		/* a family pick can start a look transition (NieR's wipe): it holds every press until it lifts */
		await f.waitForFunction(settled, null, { timeout: 15000 }).catch(() => {});
		await t.page.waitForTimeout(400);
	}
	await f.waitForFunction(([fam, m]) => {
		const theme = document.documentElement.getAttribute('data-theme') || '';
		const nier = !!(window.PM_NIER && PM_NIER.on()) || theme.startsWith('nier');
		return fam === 'nier' ? nier && theme.endsWith('-' + m) : !nier && theme === fam + '-' + m;
	}, [family, mode], { timeout: 20000 }).catch(() => { /* the guard fails the cell with what is painted */ });
	await f.waitForFunction(settled, null, { timeout: 20000 }).catch(() => {});
	await t.page.waitForTimeout(500);
}

/* right before a measurement: is the look the cell names what is painted? */
export async function guardPaintedLook(t, f, look, where) {
	if (t.args.lookBite) {   // the bite: the page painted back to Basic Dark at the moment of measuring, as the reset did
		await paintLook(f, 'basic-dark', false);
		await t.page.waitForTimeout(600);
	}
	try {
		if (t.args.lookWhite) {
			await f.evaluate(() => {
				const sheet = document.createElement('div');
				sheet.id = 'bc-look-white-bite';
				sheet.style.cssText = 'position:fixed;inset:0;background:#fff;z-index:2147483647;pointer-events:none';
				document.body.appendChild(sheet);
			});
		}
		const got = await painted(f);
		const attr = lookHeld(look, got);
		const s = await steadySample(t, f).catch(() => null);
		if (readNote(s)) t.log(`${where}: ${readNote(s)}`);
		const base = baselines.get(t);
		const mode = look.split('-')[1];
		const modeOk = !!s && (mode === 'light' ? s.lum > 0.5 : s.lum < 0.5);
		const dist = s && base ? Math.max(...s.rgb.map((v, i) => Math.abs(v - base.rgb[i]))) : null;
		const notBasic = look === 'basic-dark' ? true : dist !== null && dist > 3;   // Friendly Dark samples 6 levels from Basic Dark
		const ok = attr && modeOk && notBasic;
		await t.check(`${where}: measured under ${look} (painted ${got.theme}${got.nier ? ', NieR on' : ''}; sample rgb(${s ? s.rgb.join(',') : '?'}), ${s ? (s.lum > 0.5 ? 'light' : 'dark') : '?'}${look === 'basic-dark' ? '' : `, ${dist === null ? 'no Basic Dark sample' : dist + ' from Basic Dark'}`})`, ok,
			!attr ? 'the page shows another look than the cell names' : !modeOk ? 'the painted page is not the look\'s light or dark' : 'the painted page is still Basic Dark');
		return ok;
	} finally {
		if (t.args.lookWhite) await f.evaluate(() => document.getElementById('bc-look-white-bite')?.remove()).catch(() => {});
	}
}

/* motion for a Settings check: 'no-preference', 'reduce' (the browser's Reduced Motion media query) or 'app' (the app's
   own Reduce animations setting, general.visual.reduce-animations, which sets html[data-motion="reduced"]; set through
   the settings host as the Settings row does, after the page is open). Call setMotionMedia before t.app.open and
   setMotionApp after it. */
export async function setMotionMedia(t, motion) { await t.emulate({ reducedMotion: motion === 'reduce' ? 'reduce' : 'no-preference' }); }
export async function setMotionApp(t, f, motion) {
	if (motion !== 'app') return true;
	await f.evaluate(() => window.PM12_KIMI.setSettingFromHost('general.visual.reduce-animations', true, true, true));
	const ok = await f.waitForFunction(() => document.documentElement.getAttribute('data-motion') === 'reduced', null, { timeout: 8000 }).then(() => true).catch(() => false);
	return t.check('the app\'s own Reduce animations is on (html[data-motion="reduced"])', ok);
}
