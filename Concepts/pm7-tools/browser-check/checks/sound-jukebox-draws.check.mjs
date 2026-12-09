export const audio = true;
const TRIALS = 100;

function preplayDraws(trials) {
	const P = window.PipSound, PS = window.PS5, picks = [];
	const songs = PS.KITS.flatMap((k) => PS.SONGS[k].map((e) => `${k}/${e.id}`));
	const off = P.on('jukebox', (d) => { if (d && d.id) picks.push(`${d.kit}/${d.id}`); });
	P.unlock(); P.setMuted(false); P.loop('bed', 0);
	const rounds = [];
	let playedDuring = false;
	try {
		for (let n = 0; n < trials; n++) {
			P.setJukebox(false); P.setJukebox(true);
			picks.length = 0;
			for (let k = 0; k < songs.length; k++) { P.skip(); if (P.transport().playing) playedDuring = true; }
			rounds.push(picks.slice());
		}
	} finally { off(); P.setJukebox(false); }
	return { songs, rounds, playedDuring };
}

function judge(songs, round) {
	const known = new Set(songs), seen = new Set();
	const repeats = round.filter((s) => (seen.has(s) ? true : (seen.add(s), false)));
	const unknown = round.filter((s) => !known.has(s));
	const originalsTogether = round.some((s, i) => i > 0 && s.endsWith('/original') && round[i - 1].endsWith('/original'));
	return { ok: round.length === songs.length && !repeats.length && !unknown.length && !originalsTogether, distinct: seen.size, repeats, unknown, originalsTogether };
}

async function liveRound(f, t) {
	await f.evaluate(() => {
		const P = window.PipSound;
		window.__jbLive = { picks: [] };
		window.__jbLive.off = P.on('jukebox', (d) => { if (d && d.id) window.__jbLive.picks.push(`${d.kit}/${d.id}`); });
		P.unlock(); P.setMuted(false); P.loop('bed', 0);
		P.setJukebox(false); P.setJukebox(true);
		for (let k = 0; k < 5; k++) P.skip();
		window.__jbLive.lastPreview = window.__jbLive.picks.at(-1);
		window.__jbLive.picks.length = 0;
		P.loop('bed', 1);
	});
	const started = await f.waitForFunction(() => window.PipSound.transport().playing, null, { timeout: 15000 }).then(() => true).catch(() => false);
	return f.evaluate((started) => {
		const P = window.PipSound, PS = window.PS5, L = window.__jbLive;
		const total = PS.KITS.reduce((n, k) => n + PS.SONGS[k].length, 0);
		const opening = started ? (() => { const s = P.song(); return `${s.kit}/${s.id}`; })() : null;
		if (started) for (let k = 0; k < total - 1; k++) P.skip();
		const heard = [opening, ...L.picks];
		L.off(); P.loop('bed', 0); P.setJukebox(false);
		return { started, opening, lastPreview: L.lastPreview, heard, total };
	}, started);
}

export const tests = {
	'FO-264 real jukebox draws: skips before the jukebox plays draw from one bag': async (t) => {
		const f = await t.app.open();
		const r = await f.evaluate(preplayDraws, TRIALS);
		const judged = r.rounds.map((round) => judge(r.songs, round));
		const bad = judged.filter((j) => !j.ok);
		const counts = judged.map((j) => j.distinct);
		t.log(`${r.songs.length} songs; distinct songs in each round of ${r.songs.length} skips: ${counts.join(',')}; first round ${r.rounds[0].join(' ')}`);
		await t.check('no music plays while the skips are drawn (the draws are before the jukebox plays)', !r.playedDuring, r.playedDuring ? 'a song started during the skips' : 'nothing played');
		await t.check(`${TRIALS} times through ${r.songs.length} skips before the jukebox plays, each song once and no two Originals in a row (real Math.random, no seed)`, r.rounds.length === TRIALS && !bad.length,
			bad.length ? `${bad.length} of ${TRIALS} rounds bad; distinct ${Math.min(...counts)}-${Math.max(...counts)}; first bad ${JSON.stringify(bad[0]).slice(0, 400)}` : `${TRIALS} of ${TRIALS} rounds clean`);
	},
	'FO-264 real jukebox draws: once it plays, the heard round has each song once': async (t) => {
		const f = await t.app.open();
		const r = await liveRound(f, t);
		t.log(`opening ${r.opening} after the preview ${r.lastPreview}; heard ${r.heard.join(' ')}`);
		await t.check('the jukebox plays the song its last skip previewed', r.started && r.opening === r.lastPreview, `started ${r.started}, opening ${r.opening}, previewed ${r.lastPreview}`);
		const seen = new Set(r.heard);
		await t.check(`the opening song and the next ${r.total - 1} skips are ${r.total} different songs`, r.started && r.heard.length === r.total && seen.size === r.total, `${seen.size} distinct of ${r.heard.length}`);
	}
};
