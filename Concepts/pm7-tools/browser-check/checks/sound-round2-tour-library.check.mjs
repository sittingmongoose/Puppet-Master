import { setLookBySetting } from '../helpers/settings-look.mjs';

export const audio = true;

const TOUR_GESTURE = {
	tap: 'tap', select: 'select', next: 'next', back: 'back', toggleOn: 'toggleOn', toggleOff: 'toggleOff',
	sheet: 'open', unsheet: 'close', type: 'key', success: 'sparkle', move: 'tap', open: 'open', close: 'close', finish: 'cheer',
	callout: 'tip', pointer: 'swing', arrive: 'land', pickup: 'lift', drop: 'land', checkpoint: 'tick', missing: 'warn', interrupt: 'back'
};
const NIER_CORE = ['callout', 'pointer', 'arrive', 'pickup', 'drop', 'checkpoint', 'missing', 'interrupt', 'pod', 'quest'];
const ROUND2_CARDS = [
	['glass', 'next', 'glass', 'next'],
	['friendly', 'tap', 'friendly', 'tap'],
	['basic', 'checkpoint', 'basic', 'tick'],
	['glass', 'callout', 'glass', 'tip'],
	['retro', 'select', 'phosphor', 'select'],
	['retro-light', 'select', 'teletype', 'select'],
	['retro-light', 'next', 'teletype', 'next'],
	['nier', 'toggleOn', 'nier', 'toggleOn']
];
const ANSWERS = ['open', 'next', 'back', 'chapter', 'close', 'warn', 'select', 'toggleOn', 'toggleOff', 'tick'];
const TIP_MOMENT_MS = 120;
const FRESH_CLOCK_S = 0.5;
const START_FLOOR_S = 0.1;
const START_SLACK_S = 0.02;
const NEXT_DELAYS_MS = [330, 900];
const CORE_EVENTS = ['pod', 'quest', 'reboot', 'glitch', 'nierOn', 'nierOff', 'spot', 'step', 'showPointer', 'showInterrupt'];
const NIER_STAGE = ['callout', 'pointer', 'arrive', 'pickup', 'drop', 'checkpoint', 'missing', 'interrupt'];

async function runTour(f, t, look, { saved = false } = {}) {
	if (!look) return runTourFrom(f, t);
	if (saved) {
		await f.locator('#tab-settings').click();
		await t.settle();
		await f.waitForSelector('#pm-settings-root', { state: 'attached', timeout: 20000 });
		await setLookBySetting(t, f, look);
	}
	else await t.app.look(look);
	return runTourFrom(f, t);
}

function armTour() {
	const P = window.PipSound, core = window.O55.sound.ctx;
	window.__snd2 = { from: window.O55.sound.log.length, engine: !!P.analyser(), coreClock: core ? +core.currentTime.toFixed(3) : null, sfx: [] };
	P.setMuted(false);
	P.trace = [];
	window.__snd2.off = P.on('sfx', (e, at) => window.__snd2.sfx.push({ name: e.name, t: +at.toFixed(4), w: Math.round(performance.now()) }));
	try { localStorage.removeItem('pm.o55.tour.v1'); } catch (_) {}
}

async function finishTour(f, t, nextDelay) {
	await f.waitForFunction(() => document.documentElement.hasAttribute('data-o55-tour') && window.O55.tour.st.step && !window.O55.tour.st.entering, null, { timeout: 20000 }).catch(() => {});
	await t.page.waitForTimeout(nextDelay);
	const next = f.locator('[data-o55t="next"]:visible').first();
	const pressed = await next.click({ timeout: 8000 }).then(() => true).catch(() => false);
	await f.waitForFunction(() => window.O55.tour.st.step && window.O55.tour.st.step.index >= 1 && !window.O55.tour.st.entering, null, { timeout: 20000 }).catch(() => {});
	await t.page.waitForTimeout(1600);
	const r = await f.evaluate(() => {
		const S = window.O55.sound, P = window.PipSound, A = window.__snd2;
		const log = S.log.slice(A.from).map((e) => ({ event: e.event, source: e.source || 'core', played: !!e.played, kit: e.kit, t: e.t }));
		const plays = (P.trace || []).filter((x) => x.kind === 'play').map((x) => ({ name: x.name, ok: !!x.ok, t: x.t }));
		P.trace = null;
		if (A.off) A.off();
		return { log, plays, sfx: A.sfx, step: window.O55.tour.st.step ? window.O55.tour.st.step.index : null, engine: A.engine, coreClock: A.coreClock };
	});
	await f.evaluate(() => window.O55.tour.skip && window.O55.tour.skip()).catch(() => {});
	await f.waitForFunction(() => !document.documentElement.hasAttribute('data-o55-tour'), null, { timeout: 15000 }).catch(() => {});
	await t.page.waitForTimeout(500);
	return { ...r, pressed };
}

async function runTourFrom(f, t) {
	await f.evaluate(armTour);
	await f.evaluate(() => window.O55.tour.start({ fresh: true }));
	return finishTour(f, t, 900);
}

async function runTourByClicks(f, t, nextDelay) {
	await f.evaluate(armTour);
	await f.locator('#tab-settings').click();
	await f.locator('[data-action="restart-guided-tour"]:visible').first().click({ timeout: 15000 });
	return finishTour(f, t, nextDelay);
}

export function unspacedStarts(sfx, floor = START_FLOOR_S, slack = START_SLACK_S) {
	const bad = [];
	for (let i = 1; i < sfx.length; i++) {
		const a = sfx[i - 1], b = sfx[i], asked = (b.w - a.w) / 1000, got = b.t - a.t;
		if (got < Math.min(asked, floor) - slack) bad.push(`${a.name} then ${b.name}: asked ${Math.round(asked * 1000)} ms apart, scheduled ${Math.round(got * 1000)} ms apart`);
	}
	return bad;
}

async function coldTourRows(t, r, cold = 'the tour started before any sound engine ran, so its opening starts the sound clock') {
	const mapped = r.log.filter((e) => TOUR_GESTURE[e.event] && e.source === 'pipsound');
	const heard = (g) => mapped.some((e) => e.played && TOUR_GESTURE[e.event] === g);
	const answers = mapped.filter((e) => e.played && ANSWERS.includes(TOUR_GESTURE[e.event]));
	const tips = mapped.filter((e) => TOUR_GESTURE[e.event] === 'tip');
	const tipFair = tips.length > 0 && tips.every((p) => p.played || answers.some((q) => p.t >= q.t && p.t - q.t < TIP_MOMENT_MS));
	const bad = unspacedStarts(r.sfx || []);
	await t.check(cold, !r.engine && (r.coreClock == null || r.coreClock < FRESH_CLOCK_S),
		`round 2 engine before the tour ${r.engine}; the page\'s sound clock ${r.coreClock}`);
	await t.check('the tour ran and its Next button was pressed', r.pressed && r.step >= 1, `pressed ${r.pressed}, step ${r.step}`);
	await t.check('round 2 heard the opening and the Next press (open, next)', heard('open') && heard('next'), `log ${JSON.stringify(mapped)}; round 2 plays ${JSON.stringify(r.plays)}`);
	await t.check('the step card\'s tip was heard unless it fell in a bigger answer\'s moment by the wall clock', tipFair,
		`tips ${JSON.stringify(tips)}; answers ${JSON.stringify(answers)}; round 2 plays ${JSON.stringify(r.plays)}`);
	await t.check(`each round 2 sound starts at its own time: sounds asked for apart are scheduled apart on the audio clock (at least the smaller of their gap and ${START_FLOOR_S * 1000} ms)`,
		(r.sfx || []).length >= 2 && !bad.length, `${bad.join('; ') || 'all spaced'}; scheduled ${JSON.stringify(r.sfx)}`);
}

async function cardRows(f, round2, core) {
	return f.evaluate(async ({ round2, core }) => {
		const S = window.O55.sound, P = window.PipSound;
		const card = (kit, event) => (S.CATALOG || []).find((e) => e.kit === kit && e.event === event && (e.variant | 0) === 0) || null;
		const barsOf = (buf, n = 18) => {
			const chs = buf.numberOfChannels, len = buf.length, mono = new Float32Array(len);
			for (let ch = 0; ch < chs; ch++) { const d = buf.getChannelData(ch); for (let i = 0; i < len; i++) mono[i] += d[i] / chs; }
			const size = Math.max(1, Math.floor(len / n)), out = [];
			for (let b = 0; b < n; b++) { let pk = 0; for (let i = b * size; i < Math.min(len, (b + 1) * size); i++) pk = Math.max(pk, Math.abs(mono[i])); out.push(pk); }
			const top = Math.max(1e-6, ...out);
			return out.map((pk) => +(Math.sqrt(pk / top)).toFixed(3));
		};
		const round2Bars = async (kit, gesture) => {
			const at = 0.05, buf = await P.render({ kit, seconds: 4, music: false, seed: 5, script: [{ at, play: gesture, op: {} }] });
			const sr = buf.sampleRate, from = Math.round(sr * (at - 0.005));
			let end = from;
			for (let ch = 0; ch < buf.numberOfChannels; ch++) { const d = buf.getChannelData(ch); for (let i = d.length - 1; i > end; i--) if (Math.abs(d[i]) > 0.0005) { end = i; break; } }
			end = Math.min(buf.length - 1, end + Math.round(sr * 0.04));
			const len = Math.max(1, end - from + 1), cut = new AudioBuffer({ length: len, numberOfChannels: buf.numberOfChannels, sampleRate: sr });
			for (let ch = 0; ch < buf.numberOfChannels; ch++) cut.copyToChannel(buf.getChannelData(ch).subarray(from, from + len), ch);
			return { bars: barsOf(cut), seconds: +cut.duration.toFixed(2) };
		};
		const near = (a, b) => !!a && !!b && a.length === b.length && a.every((v, i) => Math.abs(v - b[i]) <= 0.01);
		const rows = [];
		for (const [kit, event, pk, gesture] of round2) {
			const c = card(kit, event);
			const want = await round2Bars(pk, gesture);
			const got = c ? await S.bars(c.id, 18) : null;
			rows.push({ kind: 'round2', kit, event, id: c && c.id, name: c && c.name, ok: near(got, want.bars), got, want: want.bars });
		}
		const kept = (S.CATALOG || []).filter((e) => e.kit !== 'retro-light' && (core.events.includes(e.event) || (e.kit === 'nier' && core.nier.includes(e.event))));
		const picks = [...new Set(kept.map((e) => e.kit + '/' + e.event))].slice(0, 8).map((k) => kept.find((e) => e.kit + '/' + e.event === k));
		for (const c of picks) {
			const b = await S.renderBuffer(c.kit, c.event, c.variant), want = b ? barsOf(b) : null, got = await S.bars(c.id, 18);
			rows.push({ kind: 'core', kit: c.kit, event: c.event, id: c.id, ok: near(got, want), got, want });
		}
		const retro = (S.CATALOG || []).filter((e) => e.kit === 'retro'), light = (S.CATALOG || []).filter((e) => e.kit === 'retro-light');
		return { rows, retro: retro.length, light: light.length, lightNames: light.slice(0, 3).map((e) => e.name), retroNames: retro.slice(0, 2).map((e) => e.name) };
	}, { round2, core });
}

export const tests = {
	'SND2 round 2 in the Guided Tour: the Glass tour plays Pip\'s round 2 sounds, none of the old set': async (t) => {
		const f = await t.app.open();
		const r = await runTour(f, t, 'glass-dark', { saved: true });
		const mapped = r.log.filter((e) => TOUR_GESTURE[e.event]);
		const core = mapped.filter((e) => e.source !== 'pipsound');
		const offKit = mapped.filter((e) => e.kit !== 'glass');
		const names = new Set(r.plays.filter((p) => p.ok).map((p) => p.name));
		const answers = mapped.filter((e) => e.played && ANSWERS.includes(TOUR_GESTURE[e.event]));
		const tips = mapped.filter((e) => TOUR_GESTURE[e.event] === 'tip');
		const tipFair = tips.length > 0 && tips.every((p) => p.played || answers.some((q) => p.t >= q.t && p.t - q.t < TIP_MOMENT_MS));
		await t.check('the tour ran and its Next button was pressed', r.pressed && r.step >= 1, `pressed ${r.pressed}, step ${r.step}`);
		await t.check('every tour sound with a round 2 answer went to round 2 (none to the old set)', mapped.length >= 3 && core.length === 0,
			`${mapped.length} mapped: ${JSON.stringify(mapped)}; to the old set: ${JSON.stringify(core)}`);
		await t.check('every tour sound played in the saved Glass look\'s kit', mapped.length >= 3 && offKit.length === 0, `${mapped.length} mapped; in another kit: ${JSON.stringify(offKit)}`);
		await t.check('round 2 played the tour\'s opening and the Next press (open, next)', ['open', 'next'].every((n) => names.has(n)), `round 2 plays ${JSON.stringify(r.plays)}`);
		await t.check('the step card\'s sound went to round 2 as its tip, heard unless it fell in a bigger answer\'s moment (round 2\'s one sound per moment)', tipFair,
			`tips ${JSON.stringify(tips)}; answers ${JSON.stringify(answers)}; round 2 plays ${JSON.stringify(r.plays)}`);
	},
	'SND2 round 2 in the Guided Tour: on a fresh page the tour\'s opening, its Next press and the step\'s tip are heard while the sound clock starts': async (t) => {
		const f = await t.app.open();
		await coldTourRows(t, await runTour(f, t, null));
	},
	'SND2 round 2 in the Guided Tour: started by clicks on a fresh page, each sound of the cold start is heard at its own time': async (t) => {
		for (const delay of NEXT_DELAYS_MS) {
			const f = await t.app.open();
			const r = await runTourByClicks(f, t, delay);
			t.log(`Next ${delay} ms after the step showed: scheduled ${JSON.stringify(r.sfx)}`);
			await coldTourRows({ check: (name, ok, detail) => t.check(`${name} (Next ${delay} ms after the step)`, ok, detail) }, r, 'the page had no sound engine before its first click (a cold start)');
		}
	},
	'SND2 round 2 in the Guided Tour: in NieR Mode the tour keeps NieR\'s own Pod, quest and stage sounds': async (t) => {
		const f = await t.app.open();
		const r = await runTour(f, t, 'nier-dark');
		const kept = r.log.filter((e) => NIER_CORE.includes(e.event));
		const moved = kept.filter((e) => e.source === 'pipsound');
		const answers = r.log.filter((e) => TOUR_GESTURE[e.event] && !NIER_CORE.includes(e.event));
		await t.check('the NieR tour ran and its Next button was pressed', r.pressed && r.step >= 1, `pressed ${r.pressed}, step ${r.step}`);
		await t.check('NieR\'s stage sounds stay its own (none went to round 2)', kept.length >= 1 && moved.length === 0, `kept ${JSON.stringify(kept)}; moved ${JSON.stringify(moved)}`);
		await t.check('the NieR tour\'s button answers are round 2\'s NieR sounds, as in the onboarding window', answers.length >= 1 && answers.every((e) => e.source === 'pipsound'),
			JSON.stringify(answers));
	},
	'SND2 round 2 in Settings\' sound list: each setup and tour card plays the sound round 2 makes for it': async (t) => {
		const f = await t.app.open();
		const r = await cardRows(f, ROUND2_CARDS, { events: CORE_EVENTS, nier: NIER_STAGE });
		const bad = r.rows.filter((x) => x.kind === 'round2' && !x.ok);
		const coreBad = r.rows.filter((x) => x.kind === 'core' && x.ok === false);
		const coreSeen = r.rows.filter((x) => x.kind === 'core' && x.ok !== null);
		await t.check('Retro Light has its own setup and tour cards, one for each Retro Dark card', r.light > 0 && r.light === r.retro,
			`Retro Dark ${r.retro} (${r.retroNames.join(', ')}), Retro Light ${r.light} (${r.lightNames.join(', ')})`);
		await t.check(`the round 2 cards' shapes are round 2's sounds (${ROUND2_CARDS.length} cards in six looks)`, bad.length === 0,
			bad.map((x) => `${x.kit}/${x.event} ${x.id || 'no card'}: got ${JSON.stringify(x.got)} want ${JSON.stringify(x.want)}`).join('; ') || 'all match');
		await t.check('cards round 2 does not play (NieR\'s Pod and quest, its stage, the reboot) keep the sound they had', coreSeen.length >= 4 && coreBad.length === 0,
			`${coreSeen.length} checked (${coreSeen.map((x) => x.id).join(', ')}); changed: ${coreBad.map((x) => `${x.kit}/${x.event}`).join(', ') || 'none'}`);
	},
	'SND2 round 2 in Settings\' sound list: the Retro Light look\'s card preview plays round 2\'s printer': async (t) => {
		const f = await t.app.open();
		await f.locator('#tab-settings').click(); await t.settle();
		await f.waitForSelector('#pm-settings-root', { state: 'attached', timeout: 20000 });
		await f.evaluate(() => PM51.go('general', 'notifications'));
		await f.waitForSelector('[data-continuous-workspace-body="notifications"][data-workspace-mounted="true"]', { state: 'attached', timeout: 20000 });
		await t.settle();
		const press = async (sel) => { const b = f.locator(sel).first(); if (!(await b.count())) return false; await b.scrollIntoViewIfNeeded().catch(() => {}); await b.click({ timeout: 8000 }).catch(() => {}); await t.settle(); return true; };
		const tabbed = await press('[data-action="pm51-tab"][data-manager="notifications"][data-tab="sounds"]');
		const filtered = await press('[data-action="pm51-notifications-sound-style"][data-value="Setup & tour"]');
		const styles = await f.evaluate(() => [...document.querySelectorAll('[data-action="pm51-notifications-sound-style"]')].map((b) => b.dataset.value + (b.getAttribute('aria-pressed') === 'true' ? '*' : '')));
		await t.check('the Sounds tab and its Setup & tour filter were pressed', tabbed && filtered, `Sounds tab ${tabbed}, Setup & tour filter ${filtered}; filters ${JSON.stringify(styles)}`);
		const look = f.locator('[data-action="pm51-notifications-sound-look"][data-value="retro-light"]').first();
		const hasLook = await look.count().then((n) => n > 0);
		await t.check('the setup and tour sounds offer a Retro Light look', hasLook, hasLook ? 'Retro Light look is there' : 'no Retro Light look in the picker');
		if (!hasLook) return;
		await look.scrollIntoViewIfNeeded();
		await look.click();
		const row = f.locator('.sound-row[data-sound-row="o55-retro-light-next"], .sound-row[data-sound-row="o55-retro-light-next-1"]').first();
		await row.waitFor({ state: 'attached', timeout: 10000 }).catch(() => {});
		const id = await row.getAttribute('data-sound-row').catch(() => null);
		const play = row.locator('[data-action="play-sound"]').first();
		const from = await f.evaluate(() => window.O55.sound.log.length);
		await play.scrollIntoViewIfNeeded().catch(() => {});
		const clicked = await play.click({ timeout: 8000 }).then(() => true).catch(() => false);
		await t.page.waitForTimeout(700);
		const r = await f.evaluate((from) => ({ log: window.O55.sound.log.slice(from).filter((e) => e.preview), toast: !!document.querySelector('.pm51-toast.is-error, .toast.error') }), from);
		const hit = r.log.find((e) => e.preview === id);
		await t.check('pressing Play on Retro Light\'s Next step plays round 2\'s teletype next, with no error', clicked && !!hit && hit.kit === 'teletype' && hit.gesture === 'next' && !r.toast,
			`card ${id}, clicked ${clicked}; previews ${JSON.stringify(r.log)}; error toast ${r.toast}`);
	}
};
