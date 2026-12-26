// checks/perf-settings-chapter's verdicts on constructed rows: no browser (TIB-P7, 2026-11-20).
// node tools/settings-chapter.selftest.mjs
// The page probe itself is tested in a browser on a constructed page: diagnostics/settings-chapter-probe.check.mjs.
import assert from 'node:assert/strict';
import { EventEmitter } from 'node:events';
import { runInNewContext } from 'node:vm';
import { readdirSync, readFileSync } from 'node:fs';
import { firstMoveVerdict, lateHeightsVerdict, slidingRowVerdict, scaledRowVerdict, layoutTop, firstScreenVerdict, restoreJudgeable, flingVerdict, hoverVerdict, arrivalVerdict, FILL_WAIT, press, selectAllModifier, clipEndInRects, clippedRows, scaleNote, flingScrollGate, filmFling, flingFilm, FLING_FILM, FLING_RETRY, flingAttempt, retryFling, flingRetryVerdict, captureCpuDetail, flingJump, jumpStillVerdict, jumpStillWorst, jumpRecalcs, jumpRecalcVerdict, jumpRecalcBackground, jumpRecalcRecorder, jumpRecalcBuilt, homeTerminalsQuiet, shortWheelVerdict, twoWheelVerdict, twoWheelFilm, wheelDistanceVerdict, listFinishVerdict, neverOpenedVerdict, wheelTravel, FLING_ROUTES, FLING_LOOKS, flingLooks, flingRoute, runFlingLook, filmBands, tabEndVerdict, tabEndRoute, TAB_END_TRAVEL, rosterEndVerdict, rosterEndRoute, wpkHomeVerdict, wpkHomeRoute, GUARD_TRAVEL, ROSTER_MIN_ROOM, WPK_MIN_TOP, endLandVerdict, endLandRoute, endLandKey, END_GAP, END_REPS, END_MIN_TRAVEL, END_SETTLE, END_CAP, PGDN, pgdnFilm, pgdnAttempt, pgdnVerdict, pgdnRoute, armFling, filteredRosterVerdict, filteredRosterRoute, focusedEndVerdict, focusedEndRoute, A152_FOCUSED, A152_BACKGROUND, reverseVerdict, reverseAfterEndRoute, A152_REVERSE, lifetimeVerdict, chapterLifetimeRoute, A152_LIFETIME, headerEndVerdict, headerEndRoute, R154_HEADER, chapterCardEndVerdict, chapterCardEndRoute, R155_CARD, tests } from '../checks/perf-settings-chapter.check.mjs';
import { encodePng, decodePng } from '../../../onboarding/opus-5.5/tools/pm7_parity_png.mjs';
const uncomment = (src) => src.replace(/"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'|`(?:\\[\s\S]|[^`\\])*`|\/\*[\s\S]*?\*\/|\/\/[^\n]*/g,
	(token) => token.startsWith('/') ? token.replace(/[^\n]/g, ' ') : token);
const live = (src, re) => re.test(uncomment(src));
const invoke = (fn, globals, arg) => runInNewContext(`(${fn})(arg)`, { ...globals, arg });
const decodeOnce = (png) => decodePng(png);
/* the round 1 reading, kept here only to show what it counted: the share of a rect's pixels ten or more grey levels from
   its commonest level */
const modeSpread = (img, rect) => {
	const hist = new Uint32Array(256); let n = 0;
	for (let y = rect.y0; y < rect.y1; y++) for (let x = rect.x0; x < rect.x1; x++) { const i = (y * img.width + x) * 4; hist[Math.round(0.299 * img.data[i] + 0.587 * img.data[i + 1] + 0.114 * img.data[i + 2])]++; n++; }
	let mode = 0; for (let g = 0; g < 256; g++) if (hist[g] > hist[mode]) mode = g;
	let far = 0; for (let g = 0; g < 256; g++) if (Math.abs(g - mode) >= 10) far += hist[g];
	return far / n;
};

/* SETCHAPTER-ROWCOUNT-FIRST-RAF: the first-screen row over the Code & Tools arrivals */
{
	const arrival = (pair, rowsFirst, rowsEnd, rowsRaf = rowsFirst) => ({ pair, to: 'code', rowsFirst, rowsEnd, rowsRaf });
	// a first screen: fewer rows at the first frame's end than at collection
	assert.equal(firstScreenVerdict([arrival('general->code', 41, 133), arrival('ai->code', 38, 133)]).ok, true, 'a first screen passes');
	// the defect the old read could not see: the tick read 41 but a later callback of that frame built all 133
	const late = firstScreenVerdict([arrival('general->code', 133, 133, 41)]);
	assert.equal(late.ok, false, 'all rows at the first frame\'s end fail, whatever the tick read');
	assert.match(late.detail, /all 133 rows were built for the first frame/);
	// no end read: not judged as a first screen (the old check took the tick's count, or 0)
	const unread = firstScreenVerdict([arrival('general->code', null, 133, 41)]);
	assert.equal(unread.ok, false, 'a frame without its end read is not a first screen');
	assert.match(unread.detail, /not read at that frame's end \(41 at its first animation-frame callback\)/);
	// no arrival at Code & Tools at all
	assert.equal(firstScreenVerdict([]).ok, false, 'no arrival at Code & Tools cannot pass');
	console.log('PASS first screen: judged on the count read at the first frame\'s end, never on the tick\'s count');
}

/* SETCHAPTER-RESTORE-PENDING-AT-TRANSACTION: the restore-all row's precondition, at the transaction's start */
{
	const at = (domain, pending, saved) => ({ eagerAtAccept: true, accepted: true, changedAtAccept: true, atTransaction: { domain, pending, saved } });
	assert.equal(restoreJudgeable(at('code', 31, true)).ok, true, 'Code pending and saved at the transaction: judged');
	// the hypothetical of R91, with eager saves: acceptance was fine, but the transaction ran after the fill finished
	const late = restoreJudgeable(at('code', 0, true));
	assert.equal(late.ok, false, 'no pending list at the transaction: the row did not cross the chapter change');
	assert.match(late.detail, /switch had finished before the transaction/);
	assert.equal(restoreJudgeable(at('general', 12, true)).ok, false, 'another chapter at the transaction');
	assert.equal(restoreJudgeable(at('code', 12, false)).ok, false, 'Code not saved by the transaction');
	assert.equal(restoreJudgeable({ eagerAtAccept: true }).ok, false, 'no transaction at all');
	console.log('PASS restore-all: judged at the transaction\'s start (Code, pending row lists, saved), not only at acceptance');
}

/* R97 #3: the fling's precondition at wheel delivery, and the target in the sampled view */
{
	const fling = (o) => ({ committed: true, pending: 33, targetPending: true, wheel: 1200, wheelPending: 30, wheelTargetPending: true, sampled: true, start: 0, top: 2900, moved: 2900, height: 880, targetInView: true, empty: [], ...o });
	const ok = (r) => flingVerdict(r).slice(0, 3).map((x) => x.ok);
	assert.deepEqual(ok(fling({})), [true, true, true], 'pending at the wheel, a viewport crossed onto Terminal look, nothing empty: passes');
	assert.equal(flingVerdict(fling({}))[3].ok, false, 'FO-245: without screencast frames the displayed frames are not judged, so the fling cannot pass');
	// R97 #3's case: pending at the commit, but the idle fill finished before the wheel; the old row passed on the commit's sample
	const filled = flingVerdict(fling({ wheelPending: 0, wheelTargetPending: false }));
	assert.equal(filled[0].ok, false, 'Terminal look already filled at the wheel: the fling did not test a pending target');
	assert.match(filled[0].detail, /at wheel delivery 0 lists pending, Terminal look pending false \(at commit 33, true\)/);
	assert.equal(flingVerdict(fling({ wheel: 0 }))[0].ok, false, 'no wheel seen');
	// a viewport crossed, but the sample frame has Terminal look out of view
	assert.equal(flingVerdict(fling({ targetInView: false }))[1].ok, false, 'the target not in the sampled view');
	assert.equal(flingVerdict(fling({ empty: ['editor-terminal-look'] }))[2].ok, false, 'an empty visible list fails');
	console.log('PASS fling: pending judged at wheel delivery, and Terminal look in the sampled view');
}

/* R97 #4: the release rows need a sampled leaving chapter and a seen walk of it */
{
	const sw = (pair, o) => ({ pair, tagged: 6, taggedAll: 1900, walks: 2, cleanupsBeforePaint: 0, taggedStill: 0, ...o });
	const ok = (rows) => hoverVerdict(rows).map((x) => x.ok);
	assert.deepEqual(ok([sw('general->code'), sw('code->ai')]), [true, true, true], 'sampled, walked after the frame, released: passes');
	// R97 #4's case: nothing sampled; the old two rows (walks before paint, still tagged) both passed on it
	const none = hoverVerdict([sw('ai->general', { tagged: 0, taggedAll: 0, walks: 0 })]);
	assert.deepEqual(none.map((x) => x.ok), [false, true, true], 'no sampled tag: could not judge');
	assert.match(none[0].detail, /ai->general: no tagged node of the leaving chapter was sampled/);
	// sampled but no walk of the leaving chapter seen (an instrumentation that misses the walk passed the frame row)
	const unseen = hoverVerdict([sw('general->code', { walks: 0 })]);
	assert.equal(unseen[0].ok, false, 'no walk seen: could not judge');
	assert.match(unseen[0].detail, /no walk of the leaving chapter was seen/);
	assert.equal(hoverVerdict([sw('general->code', { cleanupsBeforePaint: 1 })])[1].ok, false, 'a walk before the first frame fails');
	assert.equal(hoverVerdict([sw('general->code', { taggedStill: 2 })])[2].ok, false, 'tags kept fail');
	assert.equal(hoverVerdict([])[0].ok, false, 'no switch');
	console.log('PASS hover release: judged only with sampled leaving-chapter tags and a seen walk of that chapter');
}

/* R97 #4 + PM7PERF-SETCHAPTER-HOVER-SAMPLE-UNQUALIFIED: the matrix qualifies the outgoing tagged-control input with
 * a real hover of the leaving chapter's control BEFORE the bounded tag wait (the stock walk reached the AI chapter
 * with zero bound tags; astra-max-15: an ordinary mouse hover opened a real outgoing control tip and both pages
 * passed 17/17). The bounded wait and the explicit missing-witness result stay. */
{
	const CONTROL = '#workspace-stage .setting-row :is(button, input, select, textarea, [role="switch"], [role="slider"], [role="checkbox"])';
	const run = async (waitForHoverTags, censusFinishesOn, controlExists = true) => {
		const events = [];
		let tagged = 0, waits = 0;
		const f = {
			locator: (selector) => ({
				first: () => ({
					count: async () => { assert.equal(selector, CONTROL, 'the hover qualifies a real control of the leaving chapter'); return controlExists ? 1 : 0; },
					boundingBox: async () => selector === CONTROL ? { x: 100, y: 200, width: 80, height: 20 } : { x: 0, y: 0, width: 60, height: 20 },
					waitFor: async ({ state, timeout }) => {
						assert.equal(selector, '#workspace-stage [data-pm-hover-bound="true"]');
						assert.equal(state, 'attached');
						assert.ok(timeout > 0, 'the wait is bounded');
						events.push('wait for tags');
						await Promise.resolve();
						if (++waits < censusFinishesOn) throw Object.assign(new Error('no tag appeared'), { name: 'TimeoutError' });
						tagged = 1;
					}
				})
			}),
			evaluate: async () => { events.push('sample'); return { tagged }; }
		};
		const mouse = { move: async (x, y) => { if (x === 140 && y === 210) events.push('hover control'); }, down: async () => { events.push('press'); }, up: async () => {} };
		const t = { page: { mouse, waitForTimeout: async () => {} } };
		const sample = await press(t, f, 'ai', { waitForHoverTags });
		return { events, tagged: sample.tagged };
	};
	assert.deepEqual(await run(true, 1), { events: ['hover control', 'wait for tags', 'sample', 'press'], tagged: 1 },
		'a real hover of the leaving chapter\'s control precedes the bounded tag wait, the sample and the press');
	assert.deepEqual(await run(true, 2), { events: ['hover control', 'wait for tags', 'sample', 'hover control', 'wait for tags', 'sample', 'press'], tagged: 1 },
		'a second qualification samples the late tag before the first and only switch');
	assert.deepEqual(await run(true, Infinity), { events: ['hover control', 'wait for tags', 'sample', 'hover control', 'wait for tags', 'sample', 'press'], tagged: 0 },
		'two timed-out censuses retain the missing-witness verdict');
	assert.deepEqual(await run(true, Infinity, false), { events: ['wait for tags', 'sample', 'wait for tags', 'sample', 'press'], tagged: 0 },
		'no hoverable control: the bounded wait and the missing-witness result stay');
	assert.deepEqual(await run(false, 1), { events: ['sample', 'press'], tagged: 0 },
		'presses outside the hover matrix keep their original schedule');
	console.log('PASS hover setup: a real control hover qualifies the outgoing tagged input before the bounded wait; a missing control or tag keeps the explicit missing-witness result');
}

/* R132-FOLLOWUPS 3: a programmatic scroll before the wheel must not be credited as the wheel's travel. The commit
 * records R.start; a scroll listener that arms without the delivered wheel and measures moved from R.start credits
 * any pre-wheel programmatic scroll (the page's own focus/restore scroll) as the fling. */
{
	assert.equal(typeof flingScrollGate, 'function', 'the fling scroll gate needs the delivered wheel; the base credited pre-wheel programmatic travel');
	const R = { committed: true, wheel: null, wheelTop: null, start: 0, height: 800, sampled: false, armed: false };
	// a programmatic scroll crosses the viewport before any wheel: it must not arm, and credits no travel
	assert.equal(flingScrollGate(R, 900).arms, false, 'no delivered wheel: a programmatic scroll cannot arm the sample');
	assert.equal(flingScrollGate(R, 900).moved, null, 'no wheel delivery position: no travel is credited');
	// the wheel is delivered at scrollTop 900 (after the programmatic scroll); a further 50 px is the wheel's own
	const delivered = { ...R, wheel: 1234, wheelTop: 900 };
	const g = flingScrollGate(delivered, 950);
	assert.equal(g.arms, true, 'a scroll after the delivered wheel arms');
	assert.equal(g.moved, 50, 'the travel is measured from the wheel delivery position, not the commit');
	// and the verdict fails the viewport crossing on that 50 px: the programmatic 900 px is not the wheel's
	const rows = flingVerdict({ wheel: 1234, wheelPending: 5, wheelTargetPending: true, pending: 5, targetPending: true, sampled: true, moved: g.moved, height: 800, targetInView: true, empty: [] });
	assert.equal(rows[1].ok, false, 'the wheel itself crossed no viewport: the row fails');
	// a real fling from the delivery position keeps its pass
	const real = flingScrollGate({ ...delivered, wheelTop: 0 }, 900);
	assert.equal(real.arms, true);
	assert.equal(real.moved, 900);
	assert.equal(flingVerdict({ wheel: 1234, wheelPending: 5, wheelTargetPending: true, pending: 5, targetPending: true, sampled: true, moved: real.moved, height: 800, targetInView: true, empty: [] })[1].ok, true);
	// an already-sampled or armed record does not arm again
	assert.equal(flingScrollGate({ ...delivered, sampled: true }, 1800).arms, false);
	assert.equal(flingScrollGate({ ...delivered, armed: true }, 1800).arms, false);
	console.log('PASS fling travel: a pre-wheel programmatic scroll neither arms nor credits travel; the wheel travel is measured from its delivery position, and a real fling keeps its pass');
}

/* FO-245: the fling is judged on the compositor's frames. Astra's batch-21 films showed one to seven blank frames while
 * the DOM rows passed; on the published page the list was filled before the scroll frame and content-visibility had
 * skipped the destination sections in that frame. Constructed screencast frames (PNG, the half-size the check asks for)
 * go through the live recorder (filmFling, fed by a stand-in CDP session) and the live judge (flingFilm, flingVerdict). */
{
	// a match in live code: not on a line holding a line comment before it, and not inside a block comment
	const fling = (o) => ({ committed: true, pending: 33, targetPending: true, wheel: 1200, wheelPending: 30, wheelTargetPending: true, sampled: true, start: 0, top: 2900, moved: 2900, height: 880, targetInView: true, empty: [], ...o });
	const view = { width: 1920, height: 1080 }, box = { x: 627, y: 143, width: 685, height: 912 }, W = FLING_FILM.width, H = FLING_FILM.height;
	// a frame: the list's ground with text-like rules every 12 px from `phase`, leaving `holes` bands (0-3) empty
	const frame = (phase, { holes = [], blank = false, faint = [], wipe, inkLevel = 200, soft = [] } = {}) => {
		const data = Buffer.alloc(W * H * 4);
		for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
			const i = (y * W + x) * 4, inDoc = x >= 313 && x < 656 && y >= 71 && y < 527;
			const band = Math.floor((y - 83) / Math.floor((515 - 83) / 4));
			const erased = wipe && y >= wipe[0] && y < wipe[1];
			const row = (y + phase) % 12, blurred = soft.includes(band);
			const ink = inDoc && !blank && !erased && !holes.includes(band) && (blurred ? row < 3 : row < 2) && (x + phase) % 9 < 6 && (!faint.includes(band) || (x + phase) % 180 < 6);
			const g = ink ? (blurred && row !== 1 ? (inkLevel + 45) / 2 : inkLevel) : inDoc ? 45 : 20;
			data[i] = data[i + 1] = data[i + 2] = g; data[i + 3] = 255;
		}
		return encodePng({ width: W, height: H, data });
	};
	const SRC = frame(0), DST = frame(5), BLANK = frame(0, { blank: true }), HOLE = frame(5, { holes: [2] });
	const wheel = 1_000_000;
	// frames every 16.7 ms: [ms from the wheel, png]
	const film = (seq) => seq.map(([dt, png]) => ({ wall: wheel + dt, png }));
	const run = (seq, times) => flingFilm(film(seq), { box, view, wheel, ...times });
	const v = (seq, r = fling({})) => flingVerdict(r, run(seq))[3];
	const at = (from, n, png) => Array.from({ length: n }, (_, k) => [from + k * 16.7, png]);
	const good = [...at(-83.5, 5, SRC), ...at(16.7, 20, DST)];
	assert.equal(v(good).ok, true, `the destination on its first displayed frame passes: ${v(good).detail}`);
	assert.equal(run(good).dest.dt, 16.7, 'the first destination frame is the first frame after the wheel that shows the new view');
	const blank = [...at(-83.5, 5, SRC), ...at(16.7, 3, BLANK), ...at(66.8, 20, DST)];
	const b = v(blank);
	assert.equal(b.ok, false, 'Astra\'s case: blank frames between the source and the destination rows fail');
	{
		const RIMLESS = frame(5, { wipe: [165, 192] }), rimLate = [...at(-83.5, 5, SRC), ...at(16.7, 4, RIMLESS), ...at(83.5, 20, DST)];
		const everyBand = Array(FLING_FILM.bands).fill(1), plainBand = everyBand.map((v, k) => (k === 3 ? 0 : 1));
		assert.equal(run(rimLate).bad.length, 4, 'one band blank in four destination frames fails when the DOM was not read');
		assert.equal(run(rimLate, { dom: { source: everyBand, settled: everyBand } }).bad.length, 4, 'one band blank in four destination frames fails where the DOM shows content in it at the settled view');
		assert.equal(run(rimLate, { dom: { source: everyBand, settled: plainBand } }).bad.length, 0, 'a band the DOM shows empty at the settled view is not unfilled when only its pixels arrive late (a Glass card\'s baked rim under the last row, End on alexis)');
		assert.equal(run(rimLate, { dom: { source: everyBand, settled: null } }).bad.length, 4, 'with no settled read the band is judged on its pixels');
		const sourceGap = everyBand.map((v, k) => (k === 6 ? 0 : 1));
		const PRE6 = frame(0, { wipe: [246, 273] }), preLanding = [...at(-83.5, 5, SRC), ...at(16.7, 4, PRE6), ...at(83.5, 20, DST)];
		assert.equal(run(preLanding).bad.length, 4, 'a source-view frame after the input with one band blank fails when the DOM was not read');
		assert.equal(run(preLanding, { dom: { source: everyBand, settled: everyBand } }).bad.length, 4, 'a source-view frame after the input with one band blank fails where the source view\'s DOM shows content in that band');
		assert.equal(run(preLanding, { dom: { source: sourceGap, settled: everyBand }, jump: true }).bad.length, 0, 'a frame after the input that still shows the source view (the wheel lands later, alexis fast glass-dark) is judged by the source view\'s DOM: a band empty there is not unfilled, though the settled view has rows in it');
		const DST6 = frame(5, { wipe: [246, 273] }), destGap = [...at(-83.5, 5, SRC), ...at(16.7, 4, DST6), ...at(83.5, 20, DST)];
		assert.equal(run(destGap, { dom: { source: sourceGap, settled: everyBand }, jump: true }).bad.length, 4, 'a destination-view frame is judged by the settled view\'s DOM: the same band blank there still fails');
		assert.equal(run([...at(-83.5, 5, SRC), ...at(16.7, 4, BLANK), ...at(83.5, 20, DST)], { dom: { source: sourceGap, settled: sourceGap }, jump: true }).bad.length, 4, 'a blank frame after the input still fails with both views\' DOM read');
		const MID6 = frame(2, { wipe: [246, 273] }), midGap = [...at(-83.5, 5, SRC), ...at(16.7, 4, MID6), ...at(83.5, 20, DST)];
		const ratio = (a, b) => { const x = decodePng(a), y = decodePng(b); let n = 0, d = 0; for (let yy = 83; yy < 515; yy += 2) for (let xx = 325; xx < 644; xx += 2) { const p = (yy * x.width + xx) * 4; n++; if (Math.abs(x.data[p] - y.data[p]) > 24) d++; } return d / n; };
		const midChange = ratio(SRC, DST);
		assert.ok(ratio(MID6, SRC) >= midChange / 2 && ratio(MID6, DST) >= midChange / 2, `the mid-scroll frame is neither view, as the reviewer's real glass-dark frame (75% and 92% of the change): ${ratio(MID6, SRC).toFixed(3)} and ${ratio(MID6, DST).toFixed(3)} of ${midChange.toFixed(3)}`);
		assert.equal(run(midGap, { dom: { source: sourceGap, settled: everyBand } }).bad.length, 4, 'a mid-scroll frame that is neither the source nor the settled view, with a band blank where only the source view\'s DOM is empty, fails (R-neon HIGH-2: it read the source DOM because it differed from the settled frame)');
		assert.equal(run(preLanding, { dom: { source: sourceGap, settled: everyBand } }).bad.length, 4, 'a source-looking frame is judged by the source view\'s DOM only when the page scrolled from the source to the destination in one step');
		assert.equal(flingJump({ height: 900, tops: [4712, 4700, 4712] }), true, 'one step to the destination, then corrections near it, is a jump');
		assert.equal(flingJump({ height: 900, tops: [1200, 3512, 4712] }), false, 'a scroll that passed through positions more than half a view from where it ended is not a jump');
		assert.equal(flingJump({ height: 900, tops: [] }), false, 'no scroll seen is not a jump');
		const HALF = frame(5, { wipe: [84, 300] }), halfLate = [...at(-83.5, 5, SRC), ...at(16.7, 4, HALF), ...at(83.5, 20, DST)];
		assert.equal(run(halfLate, { dom: { source: everyBand, settled: everyBand.map((v, k) => (k < 8 ? 0 : 1)) } }).bad.length, 4, 'a view whose top half is blank still fails on its quarters when the DOM shows nothing there');
	}
	assert.match(b.detail, /first destination frame 5 at 16\.7 ms \[(?:0, )+0\] BLANK; 3 blank or unfilled frame\(s\)/);
	const hole = [...at(-83.5, 5, SRC), ...at(16.7, 2, HOLE), ...at(50.1, 20, DST)];
	assert.equal(v(hole).ok, false, 'a frame whose rows are missing in one band of the view (an unfilled list) fails');
	// a blank frame after a good first destination frame (a hand-back that let content-visibility skip the rows again)
	const late = [...at(-83.5, 5, SRC), ...at(16.7, 3, DST), ...at(66.8, 2, BLANK), ...at(100.2, 20, DST)];
	assert.equal(run(late).dest.bad, false, 'the first destination frame itself shows the rows');
	assert.equal(v(late).ok, false, 'a later blank frame after the wheel still fails');
	// FO-248P: Home from the end of a page. The source is the end view (rows in its top half, its foot empty) and the page
	// holds it for a few frames after the key while it works; held frames are not blanks, a blank after them still is
	const ENDV = frame(0, { holes: [2, 3] }), MORE = frame(0, { holes: [1, 2, 3] });
	const homeHeld = [...at(-83.5, 5, ENDV), ...at(16.7, 3, ENDV), ...at(66.8, 20, DST)];
	assert.equal(FLING_FILM.held, 0.002, 'a frame with under 0.2 % of its pixels changed from the source is the held source view');
	assert.equal(v(homeHeld).ok, true, `Home: the end view held for three frames, then the top view, passes: ${v(homeHeld).detail}`);
	assert.equal(run(homeHeld).dest.dt, 66.8, 'Home: the first destination frame is the first frame that left the source view');
	assert.equal(v([...at(-83.5, 5, ENDV), ...at(16.7, 2, ENDV), ...at(50.1, 2, BLANK), ...at(83.5, 20, DST)]).ok, false, 'Home: a blank after the held end view fails');
	assert.equal(v([...at(-83.5, 5, ENDV), ...at(16.7, 2, MORE), ...at(50.1, 20, DST)]).ok, false, 'Home: a frame that lost rows the source had is not the held source and fails');
	assert.equal(v([...at(-83.5, 5, SRC), ...at(16.7, 2, SRC), ...at(50.1, 20, DST)]).ok, true, 'a source with rows in every band held after the input passes as before');
	// FO-248P: the held PageDown film. Mid-scroll frames show other rows each time, so a frame is a placeholder frame when
	// half its bands are empty, not when it differs from the settled frame
	{
		const pg = (seq) => pgdnFilm(film(seq), { box, view, key: wheel });
		const PH = frame(3, { holes: [2, 3] }), ONE = frame(3, { holes: [3] });
		const rows = [...at(-50, 3, SRC), ...Array.from({ length: 70 }, (_, k) => [k * 16.7, k % 2 ? SRC : DST])];
		assert.deepEqual([pg(rows).bad.length, pg(rows).resolved], [0, true], 'a hold that always shows rows: no placeholder frame, resolved');
		const edge = rows.map(([dt, png], k) => [dt, k === 12 || k === 13 ? PH : png]);
		assert.equal(pg(edge).bad.length, 2, 'two frames with the lower half empty (a page placeholder at the edge) are placeholder frames');
		assert.equal(pg(rows.map(([dt, png], k) => [dt, k === 12 ? BLANK : png])).bad.length, 1, 'a fully blank frame is one');
		assert.equal(pg(rows.map(([dt, png], k) => [dt, k === 12 ? ONE : png])).bad.length, 0, 'one empty band (a gap between sections) is not');
		const gappy = pg(rows.filter((_, k) => k < 10 || k > 16));
		assert.deepEqual([gappy.resolved, gappy.maxGap > 3 * gappy.median], [true, true], 'a capture gap during the hold (a mount frame) is logged, not judged: the hold is judged on its captured frames');
		assert.equal(PGDN.minFrames, 60, 'a hold needs 60 frames after its first key');
		assert.equal(pg(rows.slice(0, 3 + PGDN.minFrames - 1)).resolved, false, 'under PGDN.minFrames frames after the first key is not judged');
		assert.equal(pg([...at(-50, 3, SRC)]).after, 0, 'no frame after the first key');
		assert.equal(PGDN.empty, 2, 'half the bands');
		// INTEG4: the hold is read in four quarters whatever FLING_FILM.bands is (FO-248K made that 16)
		assert.equal(PGDN.quarters, 4, 'a hold is read in four bands');
		assert.equal(pg(edge).bad[0].bands.length, 4, 'each placeholder frame reports four bands');
		const R = { keys: PGDN.keys, focus: 'body', coldAtKey: 7, mounted: 5, views: 12.8, settled: true, coldFrames: 0, coldAt: [] };
		const hold = (seqs, r = R) => ({ n: 'x', r, attempts: seqs.map((seq) => ({ px: pg(seq), r, ...pgdnAttempt(r, pg(seq)) })) });
		assert.deepEqual(pgdnVerdict([hold([rows]), hold([rows])]).map((x) => x.ok), [true, true, true], 'two clean holds with no unmounted page drawn pass');
		assert.deepEqual(pgdnVerdict([hold([rows]), hold([edge])]).map((x) => x.ok), [true, true, false], 'a placeholder frame on screen in any hold fails the pixel row');
		const drawn = { ...R, coldFrames: 2, coldAt: [[812, 40], [829, 22]] };
		assert.deepEqual(pgdnVerdict([hold([rows]), hold([rows], drawn)]).map((x) => x.ok), [true, false, true], 'an unmounted page in view at an animation frame fails the DOM row');
		assert.match(pgdnVerdict([hold([rows], drawn)])[1].detail, /2 animation frame\(s\) with an unmounted page in view \[812 ms 40 %; 829 ms 22 %\]/);
		const lost = rows.slice(0, 3 + 20);
		assert.equal(pgdnAttempt(R, pg(lost)).retry, true, 'a clean hold with too few frames is driven again');
		assert.equal(pgdnAttempt(drawn, pg(lost)).retry, false, 'a hold that drew an unmounted page decides at once');
		assert.equal(pgdnAttempt(R, pg(edge)).retry, false, 'a hold with a placeholder frame decides at once');
		assert.deepEqual(pgdnVerdict([hold([lost, rows])]).map((x) => x.ok), [true, true, true], 'a too-short attempt followed by a judged clean one passes');
		assert.deepEqual(pgdnVerdict([hold([lost, lost, lost, lost, lost])]).map((x) => x.ok), [true, true, false], 'five attempts with too few frames are not a pass');
		assert.deepEqual(pgdnVerdict([hold([lost, edge])]).map((x) => x.ok), [true, true, false], 'a placeholder frame in a later attempt fails');
		for (const [o, why] of [[{ keys: 3 }, 'too few trusted PageDowns'], [{ focus: 'button' }, 'focus not on the body'], [{ coldAtKey: 2 }, 'too few unmounted pages ahead'], [{ mounted: 0 }, 'no page mounted during the hold'], [{ views: 2 }, 'too little travel'], [{ settled: false }, 'never settled'], [{ coldFrames: undefined }, 'no DOM reading']])
			assert.deepEqual(pgdnVerdict([hold([rows], { ...R, ...o })]).map((x) => x.ok), [false, false, false], `not judgeable: ${why}`);
		assert.deepEqual(pgdnVerdict([hold([edge])], { pixels: false }).map((x) => x.ok), [true, true], 'the sandbox surface: the judgeability and DOM rows only (its screencast bands are logged)');
		assert.deepEqual(pgdnVerdict([hold([rows], drawn)], { pixels: false }).map((x) => x.ok), [true, false], 'the sandbox surface still fails an unmounted page in view');
		assert.deepEqual(pgdnVerdict([]).map((x) => x.ok), [false, false, false], 'no hold fails');
		assert.deepEqual(pgdnVerdict(null).map((x) => x.ok), [false, false, false], 'no reading fails');
		// live: both surfaces run pgdnRoute; it holds trusted PageDowns after a text click, films with the marker and sinks every row
		for (const surface of ['normal', 'sandbox']) {
			const name = `R93 #4 a held PageDown down a fresh Code & Tools never shows a page placeholder (${surface})`;
			assert.equal(typeof tests[name], 'function', `the held PageDown route is a live test on the ${surface} surface`);
			assert.ok(live(String(tests[name]), /pgdnRoute\(t, surface\)/), 'it runs pgdnRoute');
		}
		const psrc = String(pgdnRoute);
		for (const [re, msg] of [[/const looks = flingLooks\(t\.args\);/, 'resolves the fling looks'], [/for \(const look of looks\) \{/, 'runs every resolved look'], [/\.domain-link\[data-domain="general"\]'\)\.first\(\)\.click\(\);[^\n]*\n[^\n]*\n[^\n]*\n[^\n]*\n[^\n]*psc-vsync-marker[^\n]*\n\t*await f\.locator\('#pm-settings-root \.domain-link\[data-domain="code"\]'\)\.first\(\)\.click\(\);/, 'each attempt enters Code & Tools fresh from General with the marker running'],
			[/if\(at\)\{await t\.page\.mouse\.click\(\(off\?off\.x:0\)\+at\.x,\(off\?off\.y:0\)\+at\.y\);/, 'a trusted click on plain text'], [/R\.key=e=>\{if\(e\.key!=='PageDown'\|\|!e\.isTrusted\)return;/, 'only trusted PageDowns are counted'],
			[/film = await filmFling\(client\);/, 'the screencast'], [/const p=Math\.round\(100\*c\/v\.height\);if\(p>=10\)R\.cold\.push\(/, 'the DOM reading of unmounted pages in view at each animation frame'], [/for \(let q = 0; q < PGDN\.keys; q\+\+\) \{ await t\.page\.keyboard\.press\('PageDown'\); await t\.page\.waitForTimeout\(PGDN\.gap\); \}/, 'the hold'],
			[/const px = pgdnFilm\(frames, \{ box, view: t\.page\.viewportSize\(\), key: r && r\.at \}\);/, 'the frames read on the key\'s clock'], [/if \(!a\.retry\) break;/, 'the retry'],
			[/const pixels = surface === 'normal';/, 'the pixel row on the normal surface'], [/for \(const row of pgdnVerdict\(holds, \{ pixels \}\)\) await t\.check\(`\$\{surface\}: \$\{row\.name\}`,row\.ok,row\.detail\);/, 'the live sink records each row']])
			assert.ok(live(psrc, re), `the held PageDown route: ${msg}`);
		assert.ok(PGDN.keys >= 10 && PGDN.gap <= 80 && PGDN.holds >= 2 && PGDN.minCold >= 3, 'a held key (10+ presses at most 80 ms apart), 2+ holds per look, 3+ unmounted pages ahead');
	}
	// a lost frame next to the arrival: the gap could have held a blank frame, so the fling is not judged
	const lost = [...at(-83.5, 5, SRC), ...at(100.2, 20, DST)];
	assert.equal(v(lost).ok, false, 'a gap of six frames from the last source frame to the destination is not judged');
	assert.match(v(lost).detail, /over three medians or unmeasured/);
	assert.equal(v(at(-83.5, 25, SRC)).ok, false, 'a view that never moved has no destination frame');
	assert.equal(v([...at(-83.5, 5, SRC)]).ok, false, 'no frame after the wheel');
	// FO-245 r2 (R141 finding 2): a blank frame just after the recorded wheel time is judged, not taken for the source
	const justAfter = [...at(-83.5, 5, SRC), [1, BLANK], ...at(16.7, 20, DST)];
	assert.equal(run(justAfter).dest.dt, 1, 'the blank frame 1 ms after the wheel is the first destination frame');
	assert.equal(v(justAfter).ok, false, 'a blank frame just after the recorded wheel time fails');
	// A245 frame 892: replay the one-frame shape, a shifted dispatch epoch, and the same timeline with the frame lost.
	const single = [...at(-83.5, 5, SRC), [0, BLANK], ...at(16.7, 20, DST)];
	assert.equal(run(single).bad.length, 1, 'one witnessed blank is enough');
	const shifted = run(single, { commit: wheel - 50, wheel: wheel + 8 });
	assert.equal(shifted.bad.length, 1, 'a blank after commit and before the recorded wheel still fails');
	{
		const LOW = frame(0, { inkLevel: 70 }), LOWFADE = frame(0, { inkLevel: 67 }), LOWHOLE = frame(0, { inkLevel: 70, holes: [1] }), LOWHALF = frame(0, { inkLevel: 70, holes: [2, 3] });
		const entering = (mid) => [...at(-100.2, 3, LOW), ...at(-50.1, 2, mid), [-16.7, LOW], ...at(16.7, 20, DST)];
		const late = { commit: wheel - 300, enter: wheel - 150 };
		assert.equal(run(entering(LOWFADE), late).bad.length, 0, 'FO-258: a fully painted frame inside the chapter entrance, within its tenth of opacity of the source view, is held');
		assert.equal(run(entering(LOWFADE), late).entering, 2, 'FO-258: the held entrance frames are counted');
		assert.equal(run(entering(LOWFADE), { commit: wheel - 300 }).bad.length, 2, 'FO-258: with no entrance recorded no frame is held');
		assert.equal(run(entering(LOWFADE), { commit: wheel - 300, enter: wheel - 300 }).bad.length, 2, 'FO-258: the entrance window runs from the entrance animation\'s start, so a frame 250 ms after it is judged');
		assert.equal(run(entering(LOWHOLE), late).bad.length, 2, 'FO-258: a blank band inside the entrance window still fails');
		assert.equal(run(entering(LOWHALF), late).bad.length, 2, 'FO-258: a half-painted frame inside the entrance window still fails');
		assert.equal(run(entering(LOWHOLE), late).entering, 0, 'FO-258: no blank-band frame is counted as held');
		const soft0 = frame(0, { inkLevel: 70, soft: [0] }), soft2 = frame(0, { inkLevel: 70, soft: [2] });
		const crossed = [...at(-100.2, 3, LOW), ...at(-50.1, 2, soft2), [-16.7, soft0], ...at(16.7, 20, DST)];
		assert.equal(run(crossed, { commit: wheel - 300 }).bad.length, 2, 'FO-258: a band softened by the entrance\'s sub-pixel slide reads as unfilled without the entrance');
		assert.equal(run(crossed, late).bad.length, 0, 'FO-258: an entrance frame is held when each band matches the source view either way round (the source frame itself can be the softer one)');
		const OLD = frame(8, { inkLevel: 70 });
		const paintsLate = (mid) => [...at(-100.2, 6, OLD), ...at(16.7, 2, LOW), [50.1, mid], ...at(66.8, 2, LOW), ...at(100.2, 20, DST)];
		const afterInput = { commit: wheel - 100, enter: wheel + 10 };
		assert.equal(run(paintsLate(soft2), { commit: wheel - 100 }).bad.length, 1, 'FO-258: a chapter that first paints after the wheel, with one band softened by the slide, reads as unfilled without the entrance');
		assert.equal(run(paintsLate(soft2), afterInput).bad.length, 0, 'FO-258: when the chapter first paints after the wheel, an entrance frame that matches a painted frame of the same entrance is held');
		assert.equal(run(paintsLate(LOWHOLE), afterInput).bad.length, 1, 'FO-258: a blank band still fails when the chapter first paints after the wheel');
		assert.equal(run(paintsLate(LOWHALF), afterInput).bad.length, 1, 'FO-258: a half-painted frame still fails when the chapter first paints after the wheel');
		const heldOn = [...at(-100.2, 6, OLD), [16.7, LOW], ...at(33.4, 2, soft2), ...at(233.8, 4, soft2), ...at(300.6, 20, DST)];
		assert.equal(run(heldOn, { commit: wheel - 100 }).bad.length, 6, 'FO-258: a softened chapter view held while the wheel waits reads as unfilled without the entrance');
		assert.equal(run(heldOn, afterInput).bad.length, 0, 'FO-258: after the entrance window, the chapter view held while the wheel waits matches the view the entrance showed and is held');
		const blankAfter = [...at(-100.2, 6, OLD), [16.7, LOW], ...at(33.4, 2, soft2), ...at(233.8, 4, LOWHOLE), ...at(300.6, 20, DST)];
		assert.equal(run(blankAfter, afterInput).bad.length, 4, 'FO-258: a blank band after the entrance window still fails');
		const MASKED = frame(0, { inkLevel: 70, holes: [1] }), MASKED_ON = frame(1, { inkLevel: 70, holes: [1] });
		const maskedHeld = [...at(-100.2, 6, MASKED), ...at(16.7, 2, MASKED_ON), ...at(100.2, 3, MASKED_ON), ...at(150.3, 20, DST)];
		assert.equal(run(maskedHeld, { commit: wheel - 300 }).bad.length, 5, 'FO-258: a view held while the wheel waits, with a band the entrance began without, fails without the entrance');
		assert.equal(run(maskedHeld, late).bad.length, 5, 'FO-258: a frame with a blank band is never held as the entrance, even when the source frame inside the window has the same blank band');
		assert.equal(run(maskedHeld, late).entering, 0, 'FO-258: a frame held at a source view with a blank band is not counted as the entrance');
		const everyBand = Array(FLING_FILM.bands).fill(1), plainTop = everyBand.map((v, k) => (k >= 4 && k <= 7 ? 0 : 1));
		assert.equal(run(maskedHeld, { ...late, dom: { source: everyBand, settled: everyBand } }).bad.length, 5, 'FO-258: a band the DOM shows content in at the source view stays a blank band when every frame of that view shows it blank');
		assert.equal(run(maskedHeld, { ...late, dom: { source: plainTop, settled: everyBand } }).bad.length, 0, 'FO-258: a band the DOM shows empty at the source view (a card\'s plain top held while End waits) is not a blank band, so the held source view is held');
		assert.equal(run(maskedHeld, { ...late, dom: { source: everyBand, settled: plainTop } }).bad.length, 5, 'FO-258: the source view is judged by the source view\'s DOM, not the settled view\'s');
	}
	const dropped = run(single.filter(([dt]) => dt !== 0));
	assert.equal(dropped.resolved, true, 'the three-median policy still accepts this gap');
	assert.equal(dropped.bad.length, 0, 'no pixel verdict for an absent frame');
	assert.equal(dropped.unwitnessed, 1, 'the accepted gap reports an unwitnessed interval');
	assert.match(v(good).detail, /accepted gap can hide a blank shorter than about two capture intervals/);
	const edge = (delta) => run([...at(-83.5, 5, SRC), ...at(delta, 20, DST)]);
	assert.equal(edge(33.4).resolved, true, 'three capture medians are allowed');
	assert.equal(edge(41.8).resolved, false, '3.5 capture medians fail closed');
	const local = frame(5, { wipe: [111, 136] });
	const localFilm = [...at(-83.5, 5, SRC), [16.7, local], ...at(33.4, 20, DST)];
	const coarse = (png) => filmBands(decodeOnce(png), run(good).rect, 4);
	assert.ok(coarse(local).every((v, k) => v >= coarse(DST)[k] * FLING_FILM.keep), 'the old quarter bands miss this 50 px blank');
	assert.equal(run(localFilm).bad.length, 1, 'a single blank smaller than a quarter band fails');
	const sparse = frame(5, { holes: [1, 2, 3] });
	const sparseReading = run([...at(-83.5, 5, SRC), ...at(16.7, 20, sparse)]);
	assert.ok(sparseReading.judged >= 2 && sparseReading.judgedQuarters === 1, 'narrow bands cannot replace two occupied quarters');
	assert.equal(flingVerdict(fling({}), sparseReading)[3].ok, false, 'the sparse settled reference still fails closed');
	// a film that stopped before the fling settled: its last frame is the source, so nothing is judged as settled
	const unsettled = [...at(-83.5, 5, SRC), ...at(16.7, 2, SRC)];
	assert.equal(run(unsettled).moved, 0, 'the settled frame is the source view');
	assert.equal(v(unsettled).ok, false, 'a film stopped before settle cannot pass');
	// a band at a twentieth of its settled ink is unfilled (the keep share is a tenth, not a hundredth)
	const FAINT = frame(5, { faint: [1] }), faint = [...at(-83.5, 5, SRC), ...at(16.7, 2, FAINT), ...at(50.1, 20, DST)];
	assert.ok(run(faint).bad.length === 2 && run(faint).bad[0].bands[1] > 0, `a faint band is read as faint, not empty: ${JSON.stringify(run(faint).bad[0])}`);
	assert.equal(v(faint).ok, false, 'a band far under a tenth of its settled ink fails');
	// FO-245 r3 (A245 high finding 2): Glass wallpaper is not rows. A smooth multi-wave gradient over the whole document,
	// with no row on it, must read blank in every band; the same gradient with rows on it is the destination. The round 1
	// reading (pixels ten grey levels from the band's commonest level) took the gradient for ink, and this case proves it.
	const glass = (phase, rows) => {
		const data = Buffer.alloc(W * H * 4);
		for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
			const i = (y * W + x) * 4, inDoc = x >= 313 && x < 656 && y >= 71 && y < 527;
			const wave = 100 + 45 * Math.sin(x / 37 + y / 53) + 30 * Math.sin(y / 91 - x / 140) + 20 * Math.sin((x + y) / 23);
			const ink = rows && inDoc && (y + phase) % 12 < 2 && (x + phase) % 9 < 6;
			const r = ink ? 235 : wave * 0.7, g = ink ? 235 : wave * 0.8, b = ink ? 240 : Math.min(255, wave * 1.6 + 30);
			data[i] = r; data[i + 1] = g; data[i + 2] = b; data[i + 3] = 255;
		}
		return encodePng({ width: W, height: H, data });
	};
	const WALL = glass(0, false), GSRC = glass(0, true), GDST = glass(5, true);
	{
		const r = run([...at(-83.5, 5, GSRC), ...at(16.7, 4, WALL), ...at(83.5, 20, GDST)]);
		assert.ok(r.settled.every((x) => x >= FLING_FILM.floor), `rows over the gradient read as detail: ${r.settled}`);
		assert.ok(r.bad.length === 4 && r.bad.every((x) => x.bands.every((b) => b < 0.005)), `a wallpaper-only frame reads blank in every band: ${JSON.stringify(r.bad[0])}`);
		assert.equal(r.dest.bad, true, 'the wallpaper-only first destination frame is BLANK');
		assert.equal(v([...at(-83.5, 5, GSRC), ...at(16.7, 4, WALL), ...at(83.5, 20, GDST)]).ok, false, 'a Glass fling that shows only wallpaper fails');
		assert.equal(v([...at(-83.5, 5, GSRC), ...at(16.7, 20, GDST)]).ok, true, 'rows over the Glass wallpaper on the first destination frame pass');
		// the measure itself: the gradient has grey spread (the round 1 reading counted it), and no edge detail
		const rect = r.rect, wall = filmBands(decodeOnce(WALL), rect), rows = filmBands(decodeOnce(GDST), rect);
		assert.ok(wall.every((x) => x === 0), `the gradient alone has no edge detail: ${wall}`);
		assert.ok(rows.every((x) => x > 0.02), `rows over it do: ${rows}`);
		assert.ok(modeSpread(decodeOnce(WALL), rect) > 0.2, 'the gradient is spread out in grey levels (what the round 1 reading counted as ink)');
		assert.equal(FLING_FILM.keep, 0.3, 'a band under three tenths of its settled detail is unfilled');
		assert.equal(FLING_FILM.edge, 24, 'a detail pixel steps 24 grey levels to its neighbour');
	}
	// FO-245 r2 (R141 finding 1): the bounded retry. Each attempt is a reading of a constructed film through the live judge;
	// retryFling drives them in order and flingRetryVerdict judges the list.
	assert.equal(FLING_RETRY.attempts, 5, 'at most five attempts per look and surface');
	const lostBlank = [...at(-83.5, 5, SRC), ...at(100.2, 2, BLANK), ...at(133.6, 20, DST)];
	assert.equal(run(lostBlank).resolved, false, 'a lost arrival that also shows blank frames is unresolved');
	const drive = async (seqs, r = () => fling({})) => {
		const driven = [];
		const list = await retryFling(async (k) => { driven.push(k); return { r: r(k), px: run(seqs[k - 1]) }; });
		return { driven, list, rows: flingRetryVerdict(list) };
	};
	{
		const d = await drive([lost, good, good]);
		assert.deepEqual(d.driven, [1, 2], 'an unresolved clean attempt is retried; a resolved one decides');
		assert.deepEqual(d.rows.map((x) => x.ok), [true, true, true, true, true], `unresolved, then resolved and clean, passes: ${d.rows[3].detail}`);
		assert.match(d.rows[4].detail, /at 16\.7 ms after the wheel/, 'FO-265: the move\'s first frame is read from the attempt that decides');
		assert.match(d.rows[3].detail, /attempt 1: not resolved, span gap 116\.9 ms \/ median 16\.7 ms \(\d+ frames\), 0 bad frame\(s\) -> retry; attempt 2: resolved, span gap 33\.4 ms \/ median 16\.7 ms/, 'every attempt\'s gap and median is logged');
	}
	{
		const late = [...at(-83.5, 5, SRC), ...at(133.6, 20, DST)];
		const rows = flingRetryVerdict([{ k: 1, ...flingAttempt(fling({}), run(late)) }]);
		assert.equal(rows[4].ok, false, `FO-265: a move first shown 133.6 ms after the wheel is late: ${rows[4].detail}`);
		assert.equal(flingVerdict(fling({}), run(late), 'end').length, 4, 'FO-265 reads the wheel routes only');
		const blankFirst = [...at(-83.5, 5, SRC), ...at(16.7, 1, BLANK), ...at(133.6, 20, DST)];
		const blankRows = flingRetryVerdict([{ k: 1, ...flingAttempt(fling({}), run(blankFirst)) }]);
		assert.equal(blankRows[4].ok, false, `FO-265: a blank frame is not the move on screen: ${blankRows[4].detail}`);
		assert.match(blankRows[4].detail, /at 133\.6 ms after the wheel/, 'FO-265 times the first frame that shows the moved view');
	}
	{
		const d = await drive([lost, lost, good]);
		assert.deepEqual(d.driven, [1, 2, 3]); assert.equal(d.rows[3].ok, true, 'a third attempt that resolves clean passes');
	}
	{
		const d = await drive([lost, lost, lost, lost, good]);
		assert.deepEqual(d.driven, [1, 2, 3, 4, 5]); assert.equal(d.rows[3].ok, true, 'a fifth attempt that resolves clean passes');
	}
	{
		const d = await drive([lost, lost, lost, lost, lost, good]);
		assert.deepEqual(d.driven, [1, 2, 3, 4, 5], 'five attempts at most');
		assert.equal(d.rows[3].ok, false, 'five unresolved attempts fail: not judged never passes');
		assert.match(d.rows[3].name, /^capture gaps \(host load or renderer stall\):/);
		assert.match(d.rows[3].detail, /^capture gaps \(host load or renderer stall\): 5 attempts unresolved, 0 bad frames, gaps /);
	}
	{
		const machine = { name: 'gtx1070ti', fleet: 'gpu-lane' };
		const read = async (host) => {
			assert.equal(host, 'gpu-lane', 'the sample is requested for the browser host');
			return { rows: [
				{ machine: { name: 'vm' }, state: { cpu: { busy_pct: 99, sample_s: 3 } } },
				{ machine, state: { fleet_queue: { cpu: { busy_pct: 23.9, covered_s: 61.3 } }, cpu: { busy_pct: 35.5, sample_s: 3.1 } } }
			] };
		};
		assert.equal(await captureCpuDetail('gpu-lane', read), 'browser host gpu-lane CPU 23.9% busy over 61.3 s (sampled after retries)');
		assert.equal(await captureCpuDetail('gtx1070ti', async () => ({ rows: [{ machine, state: { cpu: { busy_pct: 0, sample_s: 3 } } }] })),
			'browser host gtx1070ti CPU 0% busy over 3 s (sampled after retries)');
		assert.equal(await captureCpuDetail('vm', async () => ({ rows: [{ machine, state: { cpu: { busy_pct: 99 } } }] })), '', 'another host cannot supply a sample');
		assert.equal(await captureCpuDetail('gtx1070ti', async () => ({ rows: [{ machine, state: { snapshot: true, cpu: { busy_pct: 98 } } }] })),
			'', 'a cached slot snapshot cannot supply a new measurement');
		assert.equal(await captureCpuDetail('mac', async () => { throw new Error('slots unavailable'); }), '', 'a missing sample leaves the gap verdict intact');
	}
	for (const [seqs, driven, why] of [[[blank, good, good], [1], 'a resolved bad first attempt'], [[lost, blank, good], [1, 2], 'a resolved bad second attempt'], [[lostBlank, good, good], [1], 'an unresolved attempt with bad frames'], [[lost, lostBlank, good], [1, 2], 'a later unresolved attempt with bad frames'], [[late, good, good], [1], 'a later blank after a good first destination']]) {
		const d = await drive(seqs);
		assert.deepEqual(d.driven, driven, `${why} decides at once, no retry`);
		assert.equal(d.rows[3].ok, false, `${why} fails`);
		assert.doesNotMatch(d.rows[3].name, /capture gaps/);
	}
	const idleFill = { wheelPending: 0, wheelTargetPending: false };
	{
		const d = await drive([good, good], (k) => fling(k === 1 ? idleFill : {}));
		assert.deepEqual(d.driven, [1, 2]);
		assert.deepEqual(d.rows.map((r) => r.ok), [true, true, true, true, true], 'an idle-fill miss followed by a qualified attempt passes');
		assert.match(d.rows[3].detail, /Terminal look filled before the wheel/);
		const exhausted = await drive(Array(5).fill(good), () => fling(idleFill));
		assert.equal(exhausted.rows[0].ok, false, 'idle fills alone never witness the precondition');
		assert.doesNotMatch(exhausted.rows[3].name, /capture gaps/);
		const badIdle = await drive([blank, good], () => fling(idleFill));
		assert.deepEqual(badIdle.driven, [1], 'idle fill never hides a witnessed bad frame');
		assert.equal(badIdle.rows[3].ok, false);
	}
	// the route rows cannot be shopped for: an attempt failing one stops the retry and fails, and every attempt is held to them
	{
		const d = await drive([lost, good, good], (k) => fling(k === 1 ? { targetInView: false } : {}));
		assert.deepEqual(d.driven, [1], 'an attempt that fails a route row is not retried');
		assert.equal(d.rows[1].ok, false, 'the travel and target row fails');
		const shop = flingRetryVerdict([{ k: 1, ...flingAttempt(fling({ targetPending: false, wheelTargetPending: false }), run(lost)) }, { k: 2, ...flingAttempt(fling({}), run(good)) }]);
		assert.equal(shop[0].ok, false, 'a route row failed on any attempt fails, even when the deciding attempt passes it');
		assert.equal(flingAttempt(fling({ moved: 100 }), run(lost)).retry, false, 'too little wheel travel is not a capture gap');
		assert.equal(flingAttempt(fling({ wheel: 0 }), run(lost)).retry, false, 'no trusted wheel is not a capture gap');
	}
	assert.deepEqual(flingRetryVerdict([]).map((x) => x.ok), [false, false, false, false, false], 'no attempt cannot pass');
	assert.equal(flingRetryVerdict([{ k: 1, ...flingAttempt(fling({}), run(lostBlank)) }, { k: 2, ...flingAttempt(fling({}), run(good)) }])[3].ok, false, 'a list holding a bad frame in any attempt fails, even when the last attempt is clean');
	console.log('PASS fling retry: an unresolved clean capture is driven again, five attempts at most; a resolved clean attempt passes, any bad frame or route failure fails at once, five unresolved fail');
	// the live recorder: a stand-in CDP session that films the constructed sequence once screencasting starts
	const recorded = await (async () => {
		const client = new EventEmitter(), acks = [], calls = [];
		client.send = async (method, params) => {
			calls.push([method, params]);
			if (method === 'Page.screencastFrameAck') acks.push(params.sessionId);
			if (method === 'Page.startScreencast') setTimeout(() => blank.slice().reverse().forEach(([dt, png], k) => client.emit('Page.screencastFrame', { sessionId: k, data: png.toString('base64'), metadata: { timestamp: (wheel + dt) / 1000 } })), 0);
			return {};
		};
		const rec = await filmFling(client);
		await new Promise((r) => setTimeout(r, 20));
		const frames = await rec.stop();
		return { frames, acks, calls };
	})();
	assert.deepEqual(recorded.calls[0], ['Page.startScreencast', { format: 'png', everyNthFrame: 1, maxWidth: W, maxHeight: H }], 'every frame, half size, PNG');
	assert.equal(recorded.acks.length, blank.length, 'each frame is acknowledged at once, so Chrome keeps sending');
	assert.equal(recorded.calls.at(-1)[0], 'Page.stopScreencast');
	assert.deepEqual(recorded.frames.map((f) => Math.round(f.wall - wheel)), blank.map(([dt]) => Math.round(dt)), 'frames come back in display order with their swap times');
	assert.equal(flingVerdict(fling({}), flingFilm(recorded.frames, { box, view, wheel }))[3].ok, false, 'the recorded blank sequence fails through the live path');
	// the live test calls the recorder and the judge (a revert to the DOM-only verdict, or a recorder or judge of its own,
	// fails here), keeps the capture-fidelity marker running by Web Animations, and keeps its wheel gate (ASTRA21-SETTINGS-LIVE-ARM)
	// FO-245 r2 (R141 finding 2): a pin holds only on live code, never on a commented-out copy of it
	assert.equal(live('const url = "https://example.test"; call(); // hidden();', /call\(\);/), true, 'a URL before a live statement is not a comment');
	assert.equal(live('const text = "/*"; call();', /call\(\);/), true, 'quoted block delimiters are not comments');
	assert.equal(live('a();\n//b();\n/* c();\n*/ d();', /b\(\);/), false, 'live(): a line comment is not live code');
	assert.equal(live('a();\n/* c();\n*/ d();', /c\(\);/), false, 'live(): a block comment is not live code');
	assert.equal(live('a();\n/* c();\n*/ d();', /d\(\);/), true, 'live(): code after a block comment is live');
	// FO-245 r3: the fling routes share one live runner, flingRoute; each surface's test runs it with its route
	for (const surface of ['normal', 'sandbox']) {
		for (const [name, route] of [[`R93 #4 a fast wheel into lower Code fills visible lists before the frame (${surface})`, 'terminal'],
			[`R93 #4 a single long wheel to the bottom of a fresh Code & Tools paints its last page (${surface})`, 'wheel-bottom']]) {
			assert.equal(typeof tests[name], 'function', `FO-245 r3: the ${route} route is a live test on the ${surface} surface`);
			assert.ok(live(String(tests[name]), new RegExp(`flingRoute\\(t, surface, '${route}'\\)`)), `the ${route} test runs the shared runner with its route`);
		}
		// FO-248P: the document's own End scroll is completed in one step, so the two End fling routes deferred by FO-245 r5
		// are live again on both surfaces, each through the shared runner with its route
		for (const [name, route] of [[`R93 #4 End from a fresh Code & Tools paints its last page (${surface})`, 'end'], [`R93 #4 End after a text click from a fresh Code & Tools paints its last page (${surface})`, 'end-text'], [`R93 #4 Home after End from a fresh Code & Tools paints its first page (${surface})`, 'home']]) {
			assert.equal(typeof tests[name], 'function', `FO-248P: the ${route} route is a live test on the ${surface} surface`);
			assert.ok(live(String(tests[name]), new RegExp(`flingRoute\\(t, surface, '${route}'\\)`)), `the ${route} test runs the shared runner with its route`);
		}
		// INTEG4: FO-250's rows are live on both surfaces too: the two wheel routes with the document forced to composite,
		// and the long wheel over a contained roster at its end
		for (const [name, route] of [[`R93 #4 a fast wheel into lower Code fills visible lists before the frame, composited scrolling (${surface})`, 'terminal'],
			[`R93 #4 a single long wheel to the bottom of a fresh Code & Tools paints its last page, composited scrolling (${surface})`, 'wheel-bottom']]) {
			assert.equal(typeof tests[name], 'function', `FO-250: the composited ${route} route is a live test on the ${surface} surface`);
			assert.ok(live(String(tests[name]), new RegExp(`flingRoute\\(t, surface, '${route}', \\{composite:true\\}\\)`)), `the composited ${route} test runs the shared runner with the composite option`);
		}
		// FO-251: End, End after a text click and Home with the document forced to composite (the compositor's keyboard
		// animation that an instant scrollTo cannot cancel), so a host that scrolls by repainting judges that path too
		for (const [name, route] of [[`R93 #4 End from a fresh Code & Tools paints its last page, composited scrolling (${surface})`, 'end'],
			[`R93 #4 End after a text click from a fresh Code & Tools paints its last page, composited scrolling (${surface})`, 'end-text'],
			[`R93 #4 Home after End from a fresh Code & Tools paints its first page, composited scrolling (${surface})`, 'home']]) {
			assert.equal(typeof tests[name], 'function', `FO-251: the composited ${route} route is a live test on the ${surface} surface`);
			assert.ok(live(String(tests[name]), new RegExp(`flingRoute\\(t, surface, '${route}', \\{composite:true\\}\\)`)), `the composited ${route} test runs the shared runner with the composite option`);
		}
		const roster = tests[`R93 #4 a long wheel over a roster at its end leaves the document still (${surface})`];
		assert.equal(typeof roster, 'function', `FO-250 round 2: the roster row is a live test on the ${surface} surface`);
		assert.ok(live(String(roster), /rosterWheelRoute\(t, surface\)/), 'the roster row runs rosterWheelRoute');
	}
	// Execute the same attempt and check sink as the browser runner. CDP and the DOM are deterministic stand-ins.
	const exercise = async (route, seqs) => {
		const names = [], wheelDeltas = [], receipts = [], rows = [];
		let attempt = -1, now = 0, observer, marker, settling = false;
		const handlers = new Map(), window = {
			addEventListener: (event, fn) => handlers.set(event, fn),
			removeEventListener: (event) => handlers.delete(event)
		};
		const performance = { timeOrigin: wheel - 500, now: () => now };
		const rect = { top: box.y, bottom: box.y + box.height, height: box.height, left: box.x, width: box.width, right: box.x + box.width };
		const generalBox = { ...box, y: box.y - 38 };
		const sc = { id: 'settings-document', scrollTop: 0, scrollHeight: 2800, clientHeight: 912,
			getBoundingClientRect: () => rect, querySelectorAll: () => [], addEventListener: () => {} };
		const terminal = { getBoundingClientRect: () => ({ top: box.y + 500, bottom: box.y + 600, height: 100 }), querySelector: () => ({}) };
		const last = { closest: () => ({ getBoundingClientRect: () => rect }), dataset: { workspaceMounted: 'false' } };
		const root = {
			querySelector: (sel) => ({
				'.domain-link.active': { dataset: { domain: 'code' } },
				'#settings-document': sc, '#section-editor-terminal-look': terminal
			})[sel],
			querySelectorAll: (sel) => sel.includes('workspace-body') ? [last] : [{}, {}, {}],
			addEventListener: () => {}, removeEventListener: () => {}
		};
		const document = { getElementById: () => root, querySelector: () => sc, body: {} };
		const MutationObserver = class {
			constructor(fn) { observer = fn; }
			observe() {}
			disconnect() {}
		};
		const globals = { window, document, performance, MutationObserver, requestAnimationFrame: (fn) => fn() };
		const f = {
			locator: (sel) => ({
				first: () => ({
					click: async () => {
						const start = sel.includes('"general"');
						names.push(start ? 'general' : 'code');
						if (start) { attempt++; sc.scrollTop = 0; }
						else { now = 450; observer(); }
					}
				}),
				boundingBox: async () => generalBox
			}),
			evaluate: async (fn, arg) => invoke(fn, globals, arg),
			waitForFunction: async (fn, arg, options) => {
				if (options.timeout !== 15000) return assert.equal(invoke(fn, globals, arg), true);
				const start = now;
				await invoke(fn, { ...globals, requestAnimationFrame: (fn) => setImmediate(() => {
					now += 250;
					if (now - start === 500) sc.scrollTop++;
					fn();
				}) });
				settling = now - start >= 1500;
			}
		};
		const cdps = [];
		const page = {
			waitForTimeout: async () => {},
			waitForFunction: async (fn) => invoke(fn, globals),
			viewportSize: () => view,
			evaluate: async (fn) => invoke(fn, { document: {
				createElement: () => ({ style: {}, setAttribute() {}, animate() { marker = true; } }),
				documentElement: { appendChild() {} },
				getElementById: () => ({ remove() { marker = false; } })
			} }),
			mouse: {
				move: async () => {},
				wheel: async (_, delta) => {
					wheelDeltas.push(delta);
					now = 525;
					handlers.get('wheel')({ type: 'wheel', isTrusted: false, timeStamp: 450 });
					assert.equal(window.__pscFling.wheel, undefined, 'synthetic input cannot arm');
					handlers.get('wheel')({ type: 'wheel', isTrusted: true, timeStamp: 500 });
					sc.scrollTop = 1500;
					handlers.get('scroll')({ target: sc });
					receipts.push({ ...window.__pscFling });
				}
			},
			context: () => ({ newCDPSession: async () => {
				const c = new EventEmitter();
				settling = false;
				c.send = async (name) => {
					if (name === 'Page.startScreencast') {
						assert.equal(marker, true, 'vsync marker is animating when capture starts');
						for (const [k, frame] of film(seqs[attempt]).entries()) {
							c.emit('Page.screencastFrame', { sessionId: k, metadata: { timestamp: frame.wall / 1000 }, data: frame.png.toString('base64') });
						}
					}
					if (name === 'Page.stopScreencast') {
						// filmFling catches stop errors, so record the state for assertion outside CDP.
						cdps.push({ marker, settling });
					}
				};
				c.detach = async () => {};
				return c;
			} })
		};
		await runFlingLook({ page, log() {}, check: async (name, ok, detail) => rows.push({ name, ok, detail }) }, f, 'basic-dark', 'normal', route);
		assert.equal(cdps.length, seqs.length, 'each fling stops its capture');
		assert.equal(cdps.every((capture) => capture.marker), true, 'the capture marker runs until the capture stops');
		assert.equal(cdps.every((capture) => capture.settling), true, 'capture stops only after the awaited one-second still window');
		return { names, wheelDeltas, receipts, rows };
	};
	const driven = await exercise('terminal', [lost, single]);
	assert.deepEqual(driven.names, ['general', 'code', 'general', 'code'], 'a retry drives both clicks again');
	assert.deepEqual(driven.wheelDeltas, [555, 555], 'a retry also delivers the real Terminal look wheel again');
	assert.equal(driven.receipts[0].wheel, 525, 'the listener records delivery time without an offset');
	assert.equal(driven.receipts[0].wheelEpoch, wheel, 'the event epoch precedes delayed listener dispatch');
	assert.equal(driven.receipts[0].commitEpoch, wheel - 50, 'the chapter commit is on the same clock');
	assert.deepEqual(driven.rows.map((row) => row.ok), [true, true, true, false, true], 'the live sink receives the real failing pixel verdict, and the move\'s first frame on time');
	assert.deepEqual({ ...driven.receipts[0].wheelBox }, { x: box.x, y: box.y, width: box.width, height: box.height }, 'the document box is read on the Code chapter at the input, and the film is mapped with it, not with General\'s box 38 px higher');
	const deepDrive = await exercise('wheel-bottom', [good]);
	assert.deepEqual(deepDrive.wheelDeltas, [3712], 'the deep wheel goes past the bottom');
	assert.equal(deepDrive.receipts[0].wheelPending, 1, 'the deep route counts unmounted pages instead of list rows');
	assert.equal(deepDrive.receipts[0].wheelTargetPending, true);
	assert.deepEqual(deepDrive.rows.map((row) => row.ok), [true, true, true, true, true], 'the real deep runner exercises the cold last page');
	// FO-248P's route pins. INTEG4: FO-248K moved flingRoute's inline attempt into armFling (the page recorder) and
	// runFlingLook (the driver), so the pins read those two; the keydown gate keeps FO-248K's isTrusted-first form, and
	// Home's comparison window opens once End has settled (FO-248K's commit epoch)
	{
		const src = String(armFling) + '\n' + String(runFlingLook);
		const pin = (re, msg) => assert.ok(live(src, re), msg);
		pin(/const target=\(\)=>home\?firstBody\(\)\?\.closest\('\[data-workspace-block\]'\):deep\?lastBody\(\)\?\.closest\('\[data-workspace-block\]'\):root\.querySelector\('#section-editor-terminal-look'\);/, 'the deep routes aim at the chapter\'s last page, Home at its first');
		pin(/const targetPendingNow=\(\)=>home\?pendingNow\(\)>0:deep\?lastBody\(\)\?\.dataset\.workspaceMounted==='false':/, 'the deep routes need the last page unmounted at the input, Home unmounted pages between');
		// FO-248P: the Home route: a trusted End, the document still, a trusted click on plain text of that view, a trusted Home;
		// the input is the Home key, and its travel is measured from where End left the page
		pin(/const first=await text\(\);\n\t*if\(first\)\{await t\.page\.mouse\.click\(\(off\?off\.x:0\)\+first\.x,\(off\?off\.y:0\)\+first\.y\);await t\.page\.waitForTimeout\(200\);\}\n\t*await t\.page\.keyboard\.press\('End'\);/, 'Home: a trusted click on plain text of the first view, then a trusted End');
		assert.ok(src.indexOf("}else if(route==='home'){") < src.indexOf('const first=await text();') && src.indexOf('const first=await text();') < src.indexOf("await t.page.keyboard.press('Home');"), 'Home: the text click and End come before Home, in its branch');
		pin(/if\(at\)\{await t\.page\.mouse\.click\(\(off\?off\.x:0\)\+at\.x,\(off\?off\.y:0\)\+at\.y\);/, 'Home: a trusted click on plain text of the end view');
		pin(/await t\.page\.keyboard\.press\('Home'\);/, 'Home: a trusted Home');
		pin(/if\(!e\.isTrusted\|\|\(e\.type==='keydown'&&e\.key!==\(home\?'Home':'End'\)\)\)return;/, 'Home: the input is the trusted Home, not the End before it');
		pin(/if\(home\)R\.start=root\.querySelector\('#settings-document'\)\?\.scrollTop\?\?R\.start;/, 'Home: the travel is measured from the key\'s position');
		pin(/const kind=route==='end'\|\|route==='end-text'\|\|route==='home'\?'keydown':'wheel';/, 'Home records the key, not a wheel');
		pin(/R\.wheelTargetPending=targetPendingNow\(\);/, 'the target is judged pending at the input');
		pin(/if\(r\.height>0&&r\.bottom>v\.top&&r\.top<v\.bottom\)R\.empty\.push\('page:'\+p\.dataset\.continuousWorkspaceBody\);/, 'an unmounted page in the sampled view is empty');
		// FO-248P: the End branches of flingRoute run again: a visible button of the first view focused without scrolling, or
		// a trusted click on plain text; then a trusted End, recorded as the input on the frames' clock
		pin(/if\(route==='end'\)\{/, 'the End route branch');
		pin(/b\?\.focus\(\{preventScroll:true\}\);return !!b&&document\.activeElement===b;/, 'End from a visible button focused without scrolling');
		pin(/if\(at\)\{await pressWhereItStands\(t, f, f\.locator\('\[data-psc-text-click\]'\), `[^`]*`, at\);/, 'End after a trusted click on plain text');
		assert.equal((src.match(/await t\.page\.keyboard\.press\('End'\);/g) || []).length, 3, 'both End branches press a trusted End, and the Home branch one before its Home');
		pin(/await f\.evaluate\(\(\)=>\{window\.__pscFling\.commitEpoch=performance\.timeOrigin\+performance\.now\(\);\}\);\n\t*await t\.page\.keyboard\.press\('Home'\);/, 'Home: the comparison window opens after End settled and the text click, right before the Home key');
		assert.ok(src.indexOf("}else if(route==='home'){") < src.indexOf('window.__pscFling.commitEpoch=performance.timeOrigin') , 'Home: the window opens in its own branch');
	}
	// FO-245 r3: the looks. Glass Dark and Glass Light are fling looks (their wallpaper passed the round 1 reading)
	for (const look of ['basic-dark', 'nier-light', 'glass-dark', 'glass-light']) assert.ok(FLING_LOOKS.includes(look), `${look} is a fling look`);
	assert.deepEqual(flingLooks(undefined), FLING_LOOKS, 'the default fling looks');
	assert.equal(flingLooks('all').length, 10, '--set flingLooks=all runs all ten');
	assert.deepEqual(flingLooks('glass-light'), ['glass-light'], 'a named list keeps the named look');
	assert.deepEqual(flingLooks({ looks: 'basic-dark', flingLooks: 'glass-light' }), ['basic-dark'], 'canonical --set looks bounds the fling looks too');
	assert.throws(() => flingLooks('glass-light,nope'), /unknown look name.*nope/, 'an unknown look name is refused');
	assert.ok(live(String(flingRoute), /await runFlingLook\(t, f, look, surface, route, hooks\)/), 'the live runner judges each look with the exercised function');
	// INTEG4 (FO-248K + FO-250): FO-250's composite-style check runs from the exercised attempt, right after its General click
	assert.ok(live(String(runFlingLook), /waitForTimeout\(700\);\n\t\tif \(hooks\.afterGeneral\) await hooks\.afterGeneral\(\);\n\t\tconst box = /), 'the attempt runs the route hook after General');
	assert.ok(live(String(flingRoute), /const hooks = \{afterGeneral: async \(\) => \{\n\t\tif \(composited\) return;[^]*?composited = true;\n\t\tawait t\.check\([^\n]*will-change[^\n]*\/scroll-position\/\.test\(wc\)/), 'the composited routes check the style once, on the first attempt');
	// the route rows: each deep route names its own target, and an unmounted page in view fails the empty row
	{
		const deep = (o) => ({ committed: true, pending: 9, targetPending: true, wheel: 1200, wheelPending: 9, wheelTargetPending: true, sampled: true, start: 0, top: 19000, moved: 19000, height: 880, targetInView: true, empty: [], ...o });
		for (const route of ['wheel-bottom', 'end']) {
			assert.deepEqual(flingVerdict(deep({}), null, route).slice(0, 3).map((x) => x.ok), [true, true, true], `${route}: the last page unmounted at the input, crossed into view, nothing empty`);
			assert.equal(flingVerdict(deep({ wheelTargetPending: false }), null, route)[0].ok, false, `${route}: a last page already mounted at the input did not test a cold page`);
			assert.equal(flingVerdict(deep({ empty: ['page:code-reference'] }), null, route)[2].ok, false, `${route}: an unmounted page in the sampled view fails`);
			assert.match(flingVerdict(deep({}), null, route)[0].name, route === 'end' ? /^End was delivered/ : /single long wheel/);
			assert.equal(flingVerdict(deep({}), run(good), route)[3].ok, true, `${route}: a clean film passes`);
			assert.equal(flingVerdict(deep({}), run([...at(-83.5, 5, GSRC), ...at(16.7, 4, WALL), ...at(83.5, 20, GDST)]), route)[3].ok, false, `${route}: a wallpaper-only film fails`);
		}
		assert.deepEqual(Object.keys(FLING_ROUTES), ['terminal', 'wheel-bottom', 'end', 'end-text', 'home']);
		// FO-248P: Home goes up, needs body focus and unmounted pages between at the key
		const up = (o) => deep({ wheelFocus: 'body', top: 0, moved: -19000, ...o });
		assert.deepEqual(flingVerdict(up({}), null, 'home').slice(0, 3).map((x) => x.ok), [true, true, true], 'home: body focus, pages between unmounted, crossed up into the first page, nothing empty');
		assert.equal(flingVerdict(up({ moved: 19000 }), null, 'home')[1].ok, false, 'home: a move down is not Home\'s travel');
		assert.equal(flingVerdict(up({ moved: -100 }), null, 'home')[1].ok, false, 'home: under one viewport up fails');
		assert.equal(flingVerdict(up({ wheelTargetPending: false }), null, 'home')[0].ok, false, 'home: no unmounted page between did not test a cold crossing');
		assert.equal(flingVerdict(up({ wheelFocus: 'button#x' }), null, 'home')[0].ok, false, 'home: the route needs body focus');
		assert.equal(flingVerdict(deep({ moved: -19000 }), null, 'end')[1].ok, false, 'end: a move up is not End\'s travel');
		// FO-245 r4: the text-click route judges like End, and needs focus on the page body at the key
		const tx = (o) => deep({ wheelFocus: 'body', ...o });
		assert.deepEqual(flingVerdict(tx({}), null, 'end-text').slice(0, 3).map((x) => x.ok), [true, true, true], 'end-text: body focus, last page unmounted, crossed, nothing empty');
		assert.equal(flingVerdict(tx({ wheelFocus: 'button#x' }), null, 'end-text')[0].ok, false, 'end-text: End from a focused control is not the text-click route');
		assert.equal(flingVerdict(tx({ wheelFocus: undefined }), null, 'end-text')[0].ok, false, 'end-text: an unknown focus is not judged');
		assert.equal(flingVerdict(tx({ wheelTargetPending: false }), null, 'end-text')[0].ok, false, 'end-text: a mounted last page did not test a cold page');
		assert.match(flingVerdict(tx({}), null, 'end-text')[0].detail, /focus on body/);
		assert.equal(flingVerdict(tx({}), run(good), 'end-text')[3].ok, true, 'end-text: a clean film passes');
		assert.equal(flingVerdict(tx({}), run([...at(-83.5, 5, GSRC), ...at(16.7, 4, WALL), ...at(83.5, 20, GDST)]), 'end-text')[3].ok, false, 'end-text: a wallpaper-only film fails');
		assert.equal(flingVerdict(deep({}), null, 'end')[0].ok, true, 'end: the focused-control route does not need body focus');
	}
	console.log('PASS fling frames: blank, unfilled and wallpaper-only frames on screen fail through the live recorder and judge (edge detail, FO-245 r3), a lost arrival frame is not judged, and the five live routes (Terminal look, a long wheel to the bottom, End from a focused button, End after a text click and Home after End; FO-248P) in the Glass looks too use both and the shared retry');
}

/* FO-245 r4 (R143 medium 2): End on a focused tab belongs to the tab list (main's behaviour) */
{
	// the fling block's live(): a match in live code only (not commented out)
	const main = { key: true, focusTab: true, coldAtKey: 3, tabs: 4, startIndex: 0, maxTravel: 0, scrolls: 0, travel: 0, lastSelected: true, lastFocused: true, lastInView: true, focusAfter: 'button#pm51-tab-last' };
	assert.deepEqual(tabEndVerdict(main).map((x) => x.ok), [true, true, true], 'main: the last tab selected and focused, the document still');
	const r3 = { ...main, maxTravel: 2023, scrolls: 43, travel: 2023, lastInView: false };
	assert.deepEqual(tabEndVerdict(r3).map((x) => x.ok), [true, false, false], 'r3: the document jumped 2,023 px and the tab went out of view');
	assert.equal(tabEndVerdict({ ...main, maxTravel: TAB_END_TRAVEL + 1 })[2].ok, false, 'a move past the tolerance fails, even one undone by the end');
	assert.equal(tabEndVerdict({ ...main, maxTravel: null })[2].ok, false, 'no travel reading cannot pass');
	assert.equal(tabEndVerdict({ ...main, lastSelected: false })[1].ok, false, 'the last tab not selected fails');
	assert.equal(tabEndVerdict({ ...main, lastFocused: false })[1].ok, false, 'the last tab not focused fails');
	for (const [o, why] of [[{ coldAtKey: 0 }, 'no unmounted page at the key'], [{ focusTab: false }, 'focus not on the tab'], [{ key: false }, 'no trusted End'], [{ startIndex: 3 }, 'already on the last tab'], [{ tabs: 1 }, 'a one-tab list']]) {
		const v = tabEndVerdict({ ...main, ...o });
		assert.deepEqual(v.map((x) => x.ok), [false, false, false], `not judgeable: ${why}`);
	}
	assert.equal(tabEndVerdict(null).every((x) => !x.ok), true, 'no reading fails');
	for (const surface of ['normal', 'sandbox']) {
		const name = `R93 #4 End on a focused tab keeps the tab's behaviour (${surface})`;
		assert.equal(typeof tests[name], 'function', `the tab route is a live test on the ${surface} surface`);
		assert.ok(live(String(tests[name]), /tabEndRoute\(t, surface\)/), 'the tab test runs tabEndRoute');
	}
	const tsrc = String(tabEndRoute);
	for (const [re, msg] of [[/\.domain-link\[data-domain="ai"\]'\)\.first\(\)\.click\(\)/, 'a fresh AI & Providers'], [/tab\.focus\(\{preventScroll:true\}\);/, 'the tab focused without scrolling'],
		[/if\(e\.key!=='End'\|\|!e\.isTrusted\|\|R\.key\)return;R\.key=true;R\.focusTab=document\.activeElement===tab;R\.coldAtKey=/, 'the trusted End and its precondition'],
		[/R\.maxTravel=Math\.max\(R\.maxTravel,Math\.round\(Math\.abs\(e\.target\.scrollTop-R\.start\)\)\);/, 'every scroll of the document is measured'],
		[/await t\.page\.keyboard\.press\('End'\);/, 'a trusted End'], [/for \(const row of tabEndVerdict\(r\)\) await t\.check\(`\$\{surface\}: \$\{row\.name\}`,row\.ok,row\.detail\);/, 'the live sink records each row']])
		assert.ok(live(tsrc, re), `the tab route: ${msg}`);
	console.log('PASS End on a focused tab: the tab list keeps End (last tab selected, focused, in view; the document still), judged only with unmounted pages at the key');
}

/* FO-245 r5 (R144): two more widgets keep their own End/Home (main's behaviour): the AI & Providers roster scrolls
   itself on End, and the General wallpaper picker takes Home without moving the document */
{
	// the roster: main scrolls the roster 487 px to its end and leaves the document; r4 jumped the document to the chapter end
	const main = { key: true, focusRoster: true, focusAtKey: 'button.resource-row', coldAtKey: 3, rosterStart: 0, rosterRoom: 487, maxTravel: 0, scrolls: 0, travel: 0, rosterEnd: 487, rosterMax: 487 };
	assert.deepEqual(rosterEndVerdict(main).map((x) => x.ok), [true, true, true], 'main: the roster scrolls to its end, the document stays');
	const r4 = { ...main, maxTravel: 5231, scrolls: 2, travel: 5231, rosterEnd: 0 };
	assert.deepEqual(rosterEndVerdict(r4).map((x) => x.ok), [true, false, false], 'r4: the document jumped 5,231 px and the roster stayed');
	assert.equal(rosterEndVerdict({ ...main, maxTravel: GUARD_TRAVEL + 1 })[2].ok, false, 'a document move past the tolerance fails, even one undone by the end');
	assert.equal(rosterEndVerdict({ ...main, maxTravel: null })[2].ok, false, 'no travel reading cannot pass');
	assert.equal(rosterEndVerdict({ ...main, rosterEnd: 200 })[1].ok, false, 'a roster that stops short of its end fails');
	assert.equal(rosterEndVerdict({ ...main, rosterEnd: null })[1].ok, false, 'no roster reading cannot pass');
	for (const [o, why] of [[{ coldAtKey: 0 }, 'no unmounted page at the key'], [{ focusRoster: false }, 'focus not in the roster'], [{ key: false }, 'no trusted End'], [{ rosterRoom: ROSTER_MIN_ROOM }, 'a roster with no room to scroll']])
		assert.deepEqual(rosterEndVerdict({ ...main, ...o }).map((x) => x.ok), [false, false, false], `roster not judgeable: ${why}`);
	assert.equal(rosterEndVerdict(null).every((x) => !x.ok), true, 'no roster reading fails');
	// the wallpaper picker: main keeps the document at its place (about 480 px); r4 jumped it to 0
	const wm = { key: true, wheels: 4, focusFirst: true, coldAtKey: 1, start: 480, startTop: 480, maxTravel: 0, scrolls: 0, travel: 0, firstFocused: true, firstChecked: true, focusAfter: 'button.wpk-tile' };
	assert.deepEqual(wpkHomeVerdict(wm).map((x) => x.ok), [true, true, true], 'main: the first tile keeps focus, the document stays');
	assert.deepEqual(wpkHomeVerdict({ ...wm, maxTravel: 480, scrolls: 1, travel: -480 }).map((x) => x.ok), [true, true, false], 'r4: the document jumped to the chapter top');
	assert.equal(wpkHomeVerdict({ ...wm, maxTravel: GUARD_TRAVEL + 1 })[2].ok, false, 'a document move past the tolerance fails');
	assert.equal(wpkHomeVerdict({ ...wm, maxTravel: null })[2].ok, false, 'no travel reading cannot pass');
	assert.equal(wpkHomeVerdict({ ...wm, firstFocused: false })[1].ok, false, 'focus off the first tile fails');
	assert.equal(wpkHomeVerdict({ ...wm, firstChecked: false })[1].ok, false, 'the first tile not chosen fails');
	for (const [o, why] of [[{ coldAtKey: 0 }, 'no unmounted page at the key'], [{ focusFirst: false }, 'focus not on the first tile'], [{ key: false }, 'no trusted Home'], [{ startTop: WPK_MIN_TOP - 1 }, 'a document near its top (Home would not move it)'], [{ wheels: 0 }, 'no real wheel']])
		assert.deepEqual(wpkHomeVerdict({ ...wm, ...o }).map((x) => x.ok), [false, false, false], `picker not judgeable: ${why}`);
	assert.equal(wpkHomeVerdict(null).every((x) => !x.ok), true, 'no picker reading fails');
	// both guards are live tests on both surfaces, through their routes
	for (const surface of ['normal', 'sandbox']) {
		const rn = `R93 #4 End on the AI & Providers roster scrolls the roster (${surface})`, wn = `R93 #4 Home on the General wallpaper picker keeps the document still (${surface})`;
		assert.equal(typeof tests[rn], 'function', `the roster guard is a live test on the ${surface} surface`);
		assert.ok(live(String(tests[rn]), /rosterEndRoute\(t, surface\)/), 'the roster test runs rosterEndRoute');
		assert.equal(typeof tests[wn], 'function', `the wallpaper picker guard is a live test on the ${surface} surface`);
		assert.ok(live(String(tests[wn]), /wpkHomeRoute\(t, surface\)/), 'the wallpaper picker test runs wpkHomeRoute');
	}
	const rsrc = String(rosterEndRoute), wsrc = String(wpkHomeRoute);
	for (const [re, msg] of [[/guardPage\(t, surface, 'general', 'ai'\)/, 'a fresh AI & Providers'], [/rl\.querySelectorAll\('\.resource-row'\)/, 'a provider row of the roster'],
		[/await pressWhereItStands\(t, f, f\.locator\('\[data-psc-guard\]'\), /, 'a trusted click on the row'],
		[/if\(e\.key!=='End'\|\|!e\.isTrusted\|\|R\.key\)return;R\.key=true;const a=document\.activeElement;R\.focusRoster=!!a&&rl\.contains\(a\);/, 'the trusted End and the focus in the roster at the key'],
		[/R\.coldAtKey=sc\.querySelectorAll\('\[data-continuous-workspace-body\]\[data-workspace-mounted="false"\]'\)\.length;R\.rosterStart=/, 'the cold pages and the roster at the key'],
		[/R\.maxTravel=Math\.max\(R\.maxTravel,Math\.round\(Math\.abs\(e\.target\.scrollTop-R\.start\)\)\);/, 'every scroll of the document is measured'],
		[/await t\.page\.keyboard\.press\('End'\);/, 'a trusted End'], [/rosterEnd:rl\?Math\.round\(rl\.scrollTop\):null/, 'the roster read after the key'],
		[/for \(const row of rosterEndVerdict\(r\)\) await t\.check\(`\$\{surface\}: \$\{row\.name\}`,row\.ok,row\.detail\);/, 'the live sink records each row']])
		assert.ok(live(rsrc, re), `the roster route: ${msg}`);
	for (const [re, msg] of [[/guardPage\(t, surface, 'code', 'general'\)/, 'a fresh General'], [/await t\.page\.mouse\.wheel\(0,120\);/, 'a real wheel'],
		[/await pressWhereItStands\(t, f, f\.locator\('#pm-settings-root #settings-document \.wpk-row \.wpk-tile'\)\.first\(\), /, 'a trusted click on the first tile'],
		[/if\(e\.key!=='Home'\|\|!e\.isTrusted\|\|R\.key\)return;R\.key=true;R\.focusFirst=document\.activeElement===first;R\.coldAtKey=/, 'the trusted Home and the focus on the first tile at the key'],
		[/R\.start=sc\.scrollTop;R\.startTop=Math\.round\(sc\.scrollTop\);/, 'the document position at the key'],
		[/R\.maxTravel=Math\.max\(R\.maxTravel,Math\.round\(Math\.abs\(e\.target\.scrollTop-R\.start\)\)\);/, 'every scroll of the document is measured'],
		[/await t\.page\.keyboard\.press\('Home'\);/, 'a trusted Home'],
		[/for \(const row of wpkHomeVerdict\(r\)\) await t\.check\(`\$\{surface\}: \$\{row\.name\}`,row\.ok,row\.detail\);/, 'the live sink records each row']])
		assert.ok(live(wsrc, re), `the wallpaper picker route: ${msg}`);
	assert.ok(wsrc.indexOf('mouse.wheel(0,120)') < wsrc.indexOf('.wpk-tile\').first(), ') && wsrc.indexOf('.wpk-tile\').first(), ') < wsrc.indexOf("keyboard.press('Home')"), 'the wheel, then the click, then Home');
	console.log('PASS widget guards: End on the roster scrolls the roster and Home on the wallpaper picker keeps the document still (main\'s behaviour), judged only with unmounted pages at the key');
}

/* Existing widget keyboard bindings (tabs, menus and dialogs) own their own keys. Scan every Settings
   script for added registrations, including a keyCode-based listener with no "End"/"Home" string. The
   live End/Home guards pin what the existing widgets actually do with the keys. */
{
	const established = {
		'10-values.js': 1, '19-nier-parts.js': 3, '20-motion.js': 1, '20-nier-world.js': 1, '22-nier-chips.js': 1,
		'23-nier-theme-menu.js': 2, '27-place.js': 1, '28-in-place.js': 2, '29-pip-editor.js': 1,
		'30-inspector.js': 5, '32-model-nicknames.js': 1, '46-first-screen.js': 6, '60-wizard.js': 1
	};
	/* INTEG4: 46-first-screen.js has four keyboard registrations since FO-248P (main's three plus its passive bubble-phase
	   note on window, whose no-interception contract the FO-248P block below pins); FO-251 adds a fifth, the
	   End / Home take-over (pinned and run on stand-ins in its own block below) */
	const directory = new URL('../../../onboarding/opus-5.5/src/settings/kit.d/', import.meta.url);
	const listeners = (source) => [...uncomment(source).matchAll(
		/\baddEventListener\s*\(\s*(['"`])(?:keydown|keyup|keypress|beforeinput)\1|\bon(?:keydown|keyup|keypress|beforeinput)\b\s*(?:=\s*(?!=)|:)/g
	)].length;
	const read = (name) => readFileSync(new URL(name, directory), 'utf8');
	const files = readdirSync(directory).filter((name) => name.endsWith('.js'));
	const added = (sources) => files.filter((name) => listeners(sources(name)) > (established[name] ?? 0));
	assert.deepEqual(added(read), [], 'no additional Settings keyboard registrations (FO-248 will adjudicate any new End/Home owner)');
	for (const [name, mutation] of [
		['46-first-screen.js', 'root.addEventListener("keydown", e => { if ([35, 36].includes(e.keyCode)) root.scrollTop = 100; });'],
		['47-status-words.js', "document.addEventListener('keydown', e => { if (e.key === 'End') root.scrollTop = 100; });"],
		['47-status-words.js', 'window.onkeydown = e => { if (e.which === 35) root.scrollTop = 100; };']
	]) {
		assert.ok(files.includes(name), `${name} is included in the Settings scan`);
		assert.deepEqual(added((file) => file === name ? `${read(file)}\n${mutation}` : read(file)), [name], 'an additional Settings registration is detected');
	}
	assert.equal(listeners('// window.onkeydown = f\n/* root.addEventListener("keyup", f) */'), 0);
}
/* FO-245 r5 (option C) removed rounds 3-4's End/Home key listener: it overrode the tab list, the roster and the wallpaper
   picker (R143, R144). FO-248P (2026-11-28) lands End / Home in one step without intercepting a key: a passive,
   bubble-phase note on window of an End / Home no handler took, and the document's OWN scroll toward that edge (its scroll
   event, or the next rAF after the frame's scroll animations) completed at once. These pins hold that contract. */
{
	const fs = await import('node:fs');
	const prod = fs.readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/46-first-screen.js', import.meta.url), 'utf8');
	const code = prod.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
	const block = (at) => { let i = code.indexOf('{', at), depth = 0, j = i; for (; j < code.length; j++) { if (code[j] === '{') depth++; else if (code[j] === '}' && --depth === 0) break; } return code.slice(at, j + 1); };
	const fn = (name) => { const at = code.indexOf(`function ${name}(`); assert.ok(at >= 0, `${name} is defined`); return block(at); };
	// End and Home are named in two places only: main's fill set and the FO-248P note
	// INTEG4 fix 1 (A152 M2) + FO-251: End once more in the note's owner test, and End / Home in FO-251's take-over
	assert.equal((code.match(/['"`]End['"`]/g) || []).length, 6, 'End is named in the transfer, in main\'s fill set, three times in the note (the key test, the owner test and the edge) and in FO-251\'s take-over');
	assert.equal((code.match(/['"`]Home['"`]/g) || []).length, 3, 'Home is named in main\'s fill set, in the note and in FO-251\'s take-over');
	// main's capture listener only fills, unchanged (FO-248P: skipping it while pages were unmounted left General's Home 104 px short)
	assert.match(code, /const O55FS_KEYS = new Set\(\['End', 'Home'\]\);\nroot\.addEventListener\('keydown', e => \{\n  if \(!o55fs\.pending\.size\) return;\n  const sc = root\.querySelector\('#settings-document'\);\n  if \(O55FS_KEYS\.has\(e\.key\) && sc && \(e\.target === sc \|\| sc\.contains\(e\.target\)\) && !\(e\.target\.matches && e\.target\.matches\('input, textarea, select, \[contenteditable=""\], \[contenteditable="true"\]'\)\)\) o55fsFillAll\(\);\n\}, true\);/, 'main\'s End/Home listener only fills the pending rows, unchanged');
	assert.equal((code.match(/O55FS_KEYS/g) || []).length, 2, 'the fill set is used by that listener only');
	for (const gone of ['o55fsMountEnd', 'o55fsEdgeKeyOwner', 'O55FS_OWN_KEYS', 'o55fsDownInDoc'])
		assert.equal(code.includes(gone), false, `${gone} (rounds 3-4's End/Home jump) is gone`);
	// no keydown listener scrolls, mounts or prevents a key's default
	assert.match(code, /function o55fsStepKey\(e\) \{\n  if \(!Object\.prototype\.hasOwnProperty\.call\(O55FS_STEP_KEYS, e\.key\)\) return null;/, 'the shared step lookup rejects every non-step key');
	const stepTake = (body) => body.includes('const step = o55fsStepKey(e);');
	const keys = [...code.matchAll(/addEventListener\('keydown',/g)].map((m) => block(m.index)).filter((body) => !body.includes("o55fsEdgeOwner(e, sc, end) !== 'doc'") && !stepTake(body));
	assert.equal(keys.length, 4, 'FO-251\'s End / Home take-over and FO-258\'s step take-over (both pinned below) are the only keydown listeners left out of this contract');
	assert.equal([...code.matchAll(/addEventListener\('keydown',/g)].map((m) => block(m.index)).filter(stepTake).length, 1, 'one FO-258 step take-over');
	for (const body of keys) assert.equal(/preventDefault|scrollTo\(|scrollBy\(|scrollTop\s*=(?!=)|scrollIntoView|mountContinuousWorkspace|o55fsMount|o55fsEdgeLand/.test(body), false, `a keydown listener neither scrolls, mounts nor takes a key's default: ${body.split('\n')[0]}`);
	assert.equal(/document\.addEventListener\('pointerdown'/.test(code), false, 'no pointer-down memory on document (round 4\'s text-click route)');
	// the note: one listener on window, passive (it cannot cancel), bubble phase (after every widget's own handler)
	const notes = [...code.matchAll(/\nwindow\.addEventListener\('keydown', e => \{\n  if \(e\.isTrusted\) PLACE\.endScroller = null;\n  o55fsEdge = null;/g)];
	assert.equal(notes.length, 1, 'one FO-248P key note, on window');
	const note = block(notes[0].index + 1), tailOf = code.slice(notes[0].index + 1 + note.length, notes[0].index + 1 + note.length + 24);
	assert.match(tailOf, /^, \{ passive: true \}\);/, 'the note is passive and in the bubble phase (no capture)');
	assert.match(note, /const edge = \(e\.key === 'End' \|\| e\.key === 'Home'\) && !e\.shiftKey;\n  if \(\(!step && !edge\) \|\| e\.defaultPrevented \|\| e\.altKey \|\| e\.metaKey\) return;/, 'End / Home (Ctrl too, never Shift: a selection) or a step key, and never a key a widget took (defaultPrevented); any other key returns first');
	assert.match(note, /if \(t && t\.nodeType === 1 && \(t\.isContentEditable \|\| t\.closest\(O55FS_EDGE_TEXT\)\)\) return;/, 'never from a text field');
	// INTEG4 fix 1 (A152 M2): a key whose focus is in a scroller of the document that takes it (a focused provider row of
	// the roster) gets no note, so a pending wheel's move of the document is never landed as that key's
	assert.match(note, /O55FS_STEP_KEYS\[e\.key\]; return; \}\n\s*if \(o55fsEdgeOwner\(e, sc, e\.key === 'End'\) !== 'doc'\) return;\n\s*const k = o55fsEdge = /, 'the owner rule (focused or pressed inner scroller, widget, outside node, macOS Ctrl) is tested after the step keys, before the note is made');
	assert.match(code, /if \(o55fsPressed && !o55fsPressed\.isConnected\) o55fsPressed = null;\n  return r;\n\};/, 'renderApp lets go of a disconnected pressed node (R153 L3)');
	assert.equal((code.match(/new (?:Set|Map)\(/g) || []).length, 2, 'two strong collections: main\'s End/Home key set and the pending sections; none other can hold a replaced chapter\'s sections (A152 M4: 47 retired chapter roots held); a new one is reviewed here');
	assert.match(note, /const cold = o55fsCold\(sc\);\n  if \(!sc \|\| \(step \? !cold : !\(cold \|\| o55fsUnlaid\(sc\)\)\) \|\| !o55fsInteractive\(\)\) return;/, 'End / Home only while the chapter has unmounted pages or sections never laid out, a step key only while pages are unmounted, and only while Settings takes input');
	assert.ok(note.indexOf('if ((!step && !edge)') < note.indexOf('O55FS_EDGE_TEXT') && note.indexOf('O55FS_EDGE_TEXT') < note.indexOf('o55fsInteractive()'), 'the key test, then the text field, then the style read');
	assert.match(code, /root\.addEventListener\('contentvisibilityautostatechange', e => \{ if \(!e\.skipped\) o55fsLaid\.add\(e\.target\); \}, true\);/, 'a section counts as laid out from the first time the browser draws it');
	assert.match(code, /function o55fsShowNow\(s\) \{ s\.style\.contentVisibility = 'visible'; o55fsLaid\.add\(s\); \}/, 'a skipped section shown before its frame (FO-245) is laid out');
	assert.deepEqual([(code.match(/contentVisibility = 'visible'/g) || []).length, (code.match(/o55fsShowNow/g) || []).length], [1, 3], 'and every show goes through that one place: the in-view pass and a planned jump (C2)');
	assert.match(code, /      now\.forEach\(o55fsShowNow\);\n      shown\.push\(\.\.\.now\);\n/, 'the in-view pass hands every section it shows back to content-visibility');
	assert.match(code, /  shows\.forEach\(o55fsShowNow\);\n  o55fsShowFor\(shows\);\n/, 'and so does a planned jump');
	assert.match(code, /const o55fsUnlaid = sc => \[\.\.\.sc\.querySelectorAll\('\.settings-section'\)\]\.some\(s => !o55fsLaid\.has\(s\) && o55fsOpen\(s\) && o55fsBare\(s\)\);/, 'only a section of the document outside a closed disclosure counts, and only while the browser skips it');
	assert.match(note, /const k = o55fsEdge = \{ at: performance\.now\(\), end: e\.key === 'End', top: sc\.scrollTop \};/, 'the note keeps the time, the edge and the position at the key');
	assert.match(note, /const watch = \(\) => \{ if \(o55fsEdge !== k\) return; const s = root\.querySelector\('#settings-document'\); if \(s\) o55fsEdgeScroll\(s\); if \(o55fsEdge === k\) requestAnimationFrame\(watch\); \};\n  requestAnimationFrame\(watch\);\n\}$/, 'the note is read in each frame\'s rAF while it lives, from the key\'s next frame');
	for (const tx of ['input:not([type="checkbox"])', 'textarea', 'select', '[contenteditable]:not([contenteditable="false"])', '[role="textbox"]', '[role="searchbox"]'])
		assert.ok(code.includes(`const O55FS_EDGE_TEXT = '`) && code.slice(code.indexOf('const O55FS_EDGE_TEXT')).split('\n')[0].includes(tx), `a text field is not the document's: ${tx}`);
	// the take-over: only the document's own move toward the noted edge, within O55FS_EDGE_MS
	const take = fn('o55fsEdgeScroll');
	assert.match(take, /if \(performance\.now\(\) - k\.at > O55FS_EDGE_MS\) \{ o55fsEdge = null; return false; \}/, 'the note expires');
	assert.match(take, /const moved = sc\.scrollTop - k\.top;\n  if \(k\.end \? moved <= 0 : moved >= 0\) return false;/, 'only a move of the document toward the noted edge is taken');
	assert.match(take, /o55fsEdge = null;\s*o55fsEdgeLand\(sc, k\.end\);/, 'it is taken once');
	const edgeMs = Number((code.match(/\nconst O55FS_EDGE_MS = (\d+);\n/) || [])[1]);
	assert.ok(edgeMs >= 200 && edgeMs <= 1000, `O55FS_EDGE_MS covers a slow first frame and no more than a second (${edgeMs})`);
	// INTEG4 fix 1 (A152 M3): the landing's last pixel is a programmatic smooth scroll, which replaces Chrome's own keyboard
	// End/Home animation (that animation dragged a wheel up made as the bottom appeared back to the bottom); newer input
	// ends it where the page is, and four frames without input put the page exactly at the edge
	const land = fn('o55fsEdgeLand');
	assert.match(land, /o55fsMountEdge\(sc, end\);\n  if \(end\) \{\n    sc\.scrollTo\(\{ top: sc\.scrollHeight - sc\.clientHeight, behavior: 'instant' \}\);\n    o55fsFillNear\(sc\); o55fsShowNear\(sc\); PLACE\.sizeEndNow\(sc\);\n  \}\s*const edge = end \? sc\.scrollHeight - sc\.clientHeight : 0;\n  PLACE\.endScroller = end \? sc : null;\n  sc\.scrollTo\(\{ top: end \? edge - 1 : 1, behavior: 'instant' \}\);\n  sc\.scrollTo\(\{ top: edge, behavior: 'smooth' \}\);\n/, 'the landing mounts the edge pages; End first goes to the bottom, fills and shows its lists and sizes the end spacer there (FO-258), then the landing notes the scroller End keeps at the bottom, lands one pixel short at once, and takes the last pixel as the page\'s own smooth scroll');
	assert.match(land, /const step = o55fsLandStep = \{ sc, end, n: 0 \};\n  const settle = \(\) => \{\n    if \(o55fsLandStep !== step\) return;\n    if \(\+\+step\.n < 4\) \{ requestAnimationFrame\(settle\); return; \}\n    o55fsLandStep = null;\n    sc\.scrollTo\(\{ top: end \? sc\.scrollHeight - sc\.clientHeight : 0, behavior: 'instant' \}\);\n  \};\n  requestAnimationFrame\(settle\);\s*o55fsFillNear\(sc\); o55fsShowNear\(sc\);/, 'four frames later, with no newer input, the page is exactly at the edge; the rows are shown before the frame');
	const landInput = code.slice(code.indexOf('const o55fsLandInput = e => {'), code.indexOf('\n};\n', code.indexOf('const o55fsLandInput = e => {')) + 3);
	assert.match(landInput, /if \(!e\.isTrusted\) return;\n  PLACE\.endScroller = null;\n  if \(!st && !held\) return;\n  o55fsLandStep = null;/, 'only trusted input, and only while a landing settles or is held; any trusted input first lets go of the scroller End keeps at the bottom');
	assert.match(landInput, /const edge = \(held \? held\.end : st\.end\) \? sc\.scrollHeight - sc\.clientHeight : 0;\n  sc\.scrollTo\(\{ top: held && Math\.abs\(sc\.scrollTop - edge\) > 2 \? edge : sc\.scrollTop, behavior: 'instant' \}\);/, 'the input ends the smooth pixel where the page is, and during the hold starts from the landed edge (the arrival restore had moved it)');
	assert.equal(/preventDefault/.test(landInput), false, 'it never cancels the input');
	for (const ev of ['wheel', 'pointerdown', 'touchstart'])
		assert.ok(code.includes(`window.addEventListener('${ev}', o55fsLandInput, { capture: true, passive: true });`), `newer input wins: ${ev} (capture, passive: it never cancels)`);
	assert.match(note, /^window\.addEventListener\('keydown', e => \{\n  if \(e\.isTrusted\) PLACE\.endScroller = null;\n  o55fsEdge = null; o55fsEdgeHeld = null; o55fsStepAt = -Infinity; o55fsLandStep = null;/, 'any key drops a landing\'s settle to the edge (it never scrolls from the key), and a trusted key lets go of the scroller a keyboard End was kept at the bottom of');
	assert.match(take, /const held = o55fsEdgeHeld = \{ end: k\.end, n: 3 \};/, 'the landing is kept for three frames (the arrival\'s own restore)');
	assert.match(take, /if \(--held\.n > 0\) requestAnimationFrame\(keep\); else o55fsEdgeHeld = null;\n  \};\n  requestAnimationFrame\(keep\);\n  return true;\n\}$/, 'the hold starts in the landing\'s next frame and runs its three frames');
	assert.match(take, /if \(s && Math\.abs\(s\.scrollTop - \(held\.end \? s\.scrollHeight - s\.clientHeight : 0\)\) > 2\) o55fsEdgeLand\(s, held\.end\);/, 'a write that moves the landed page off its edge is undone');
	assert.equal((code.match(/o55fsEdgeLand\(/g) || []).length, 3, 'o55fsEdgeLand: defined, the take-over and the hold');
	assert.equal((code.match(/o55fsEdgeScroll\(/g) || []).length, 4, 'o55fsEdgeScroll: defined, the scroll handler, the rAF read and FO-251\'s take-over');
	// anything else ends the note and the hold: another key, a wheel, a pointer press, another scroller's scroll
	assert.match(note, /^window\.addEventListener\('keydown', e => \{\n  if \(e\.isTrusted\) PLACE\.endScroller = null;\n  o55fsEdge = null; o55fsEdgeHeld = null; o55fsStepAt = -Infinity;/, 'every key ends the note, the hold and the step window first');
	assert.match(code, /\nroot\.addEventListener\('wheel', \(\) => \{ o55fsEdge = null; o55fsEdgeHeld = null; o55fsStepAt = -Infinity; \}, \{ capture: true, passive: true \}\);\n/, 'a wheel ends them');
	assert.match(code, /\nroot\.addEventListener\('pointerdown', \(\) => \{ o55fsEdge = null; o55fsEdgeHeld = null; o55fsStepAt = -Infinity; \}, \{ capture: true, passive: true \}\);\n/, 'a pointer press ends them');
	assert.match(code, /function o55fsFillAndShowInView\(sc\) \{\n  for \(let round = 0; round < 4; round\+\+\) \{\n    const filled = o55fsFillNear\(sc, 0, true\), shown = o55fsShowNear\(sc\);\n    if \(!filled && !shown\) return;\n  \}\n\}/, 'fill and show repeat together: a section the show lays out can pull a pending list into the view (FO-265)');
	{
		const fill = fn('o55fsFill'), near = fn('o55fsFillNear'), rests = fn('o55fsFillRestsInView');
		assert.match(fill, /const count = nodes\.filter\(n => n\.nodeType === 1\)\.length, span = typeof take === 'number' \? \{ from: 0, to: take \} : take \|\| \{ from: 0, to: count \};\n  const from = Math\.min\(span\.from, count\), whole = span\.to >= count;\n  const head = from \? \{ spacer: o55fsSpacer\(from\), nodes: o55fsTake\(nodes, from\) \} : null;\n  const shown = whole \? nodes\.splice\(0\) : o55fsTake\(nodes, span\.to - from\);\n  if \(head \|\| !whole\) p\.rest = \{ list, nodes, head \}; else o55fs\.pending\.delete\(id\);\n  list\.replaceChildren\(\.\.\.\(head \? \[head\.spacer\] : \[\]\), \.\.\.shown\);\n  list\.removeAttribute\(O55FS_ATTR\);\n  if \(whole\) o55fsOwnHeight\(list\);/, 'a jump\'s fill puts in only the rows down to the view\'s foot when the list has more (a number takes rows from the first; a planned jump also leaves out the rows above the view, behind one spacer), keeps both ends in page order on the pending entry, and keeps the list\'s estimated height until its last row is in (FO-265 (ii), C2)');
		assert.match(fill, /if \(rest && rest\.list\.isConnected && sec && sec\.contains\(rest\.list\)\) \{\n    if \(take != null\) return false;\n    o55fs\.pending\.delete\(id\);\n    const head = rest\.head;\n    if \(head && head\.spacer\.isConnected\) head\.spacer\.replaceWith\(\.\.\.head\.nodes\); else if \(head\) rest\.list\.prepend\(\.\.\.head\.nodes\);\n    rest\.list\.append\(\.\.\.rest\.nodes\.splice\(0\)\);\n    o55fsOwnHeight\(rest\.list\);\n    o55fsSize\(sec, o55fsHeld\(p\)\);/, 'any later fill of that section puts the rows above back in the spacer\'s place and appends the rest in order, so the list ends as the full fill draws it; another jump\'s fill leaves it; it gets its own height in the same step, because the waiting list and its spacer already stood at the rows\' measured heights');
		assert.match(fill, /p\.rest = null;\n  const list = sec && sec\.querySelector/, 'a rest whose list a redraw replaced is dropped and the new shell is filled in full');
		assert.match(near, /if \(!p \|\| \(part && p\.rest\) \|\| sec\.closest\('details:not\(\[open\]\)'\)\) continue;/, 'only the jump\'s fill skips a part-filled section; every other fill completes it');
		assert.match(near, /near\.push\(\[sec\.dataset\.sectionId, part && box\.bottom > view\.bottom \? o55fsRowsTo\(p, box\.top, view\.bottom\) : null\]\);/, 'the jump cuts only a section that runs past the view\'s foot, at the row that crosses it by the measured heights');
		assert.match(near, /return part \? filled \+ o55fsFillRestsInView\(sc\) : filled;/, 'then tops the cut lists up until each reaches the view\'s foot');
		assert.match(rests, /if \(o55fsHeadInView\(r, view\)\) \{ heads\.push\(id\); continue; \}\n      const edge = o55fsHasRows\(r\.nodes\) \? o55fsRowsEnd\(r\) : Infinity;\n      if \(edge < view\.bottom\) short\.push/, 'a cut list short of the view\'s foot (its rows taller than the estimate) gets more rows before the frame, and a list whose spacer is in the view gets all of them, whoever made the jump');
		assert.match(code, /const o55fsRowsEnd = r => \{ const last = r\.list\.lastElementChild; return last \? last\.getBoundingClientRect\(\)\.bottom : r\.list\.getBoundingClientRect\(\)\.top; \};/, 'short is judged by where its last row ends');
		assert.match(code, /if \(o55fs\.pending\.has\(section\.id\) && workspace\.id === o55fs\.ws\) \{\n    if \(!o55fs\.pending\.get\(section\.id\)\.rest\) return o55fsShell\(section, workspace, index\);\n    o55fs\.pending\.delete\(section\.id\);\n  \}/, 'a redraw draws a part-filled section in full, never as an empty shell over rows on screen');
		assert.match(code, /const parted = \[\.\.\.o55fs\.pending\.keys\(\)\]\.find\(id => o55fs\.pending\.get\(id\)\.rest\);/, 'the idle slices complete a part-filled section first, so a cut list never waits on a list marker it no longer has');
	}
	for (const kept of ['function o55fsMountNear(sc, ahead = 0)', 'function o55fsShowNear(sc)', 'function o55fsShowFor(shown)', "root.addEventListener('contentvisibilityautostatechange'"])
		assert.ok(code.includes(kept), `kept: ${kept}`);
	console.log(`PASS End/Home: no key intercepted; a passive bubble note of an untaken End/Home, and only the document's own scroll toward that edge within ${edgeMs} ms is completed in one step (FO-248P)`);
}

/* FO-251 (pm7-build: on every platform): where the document is a composited scroller (macOS always; Windows and Linux
   where Chrome gives up LCD text) Chrome's keyboard End / Home is a compositor animation an instant scrollTo cannot
   cancel, so FO-248P's take-over lands and the compositor drags the view back across empty pages. On every platform an
   End / Home (Ctrl too off macOS; Cmd+Down / Cmd+Up on macOS only) that reaches window unhandled and whose scroller is the
   document is cancelled and landed by the note's take-over. Pinned: no platform gate on the registration, the modifier
   rule per platform, the bubble-phase window listener, every guard before the cancel, and the listener run as written on
   stand-ins. */
{
	const fs = await import('node:fs');
	const prod = fs.readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/46-first-screen.js', import.meta.url), 'utf8');
	const code = prod.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
	const cut = (from, to) => { const a = code.indexOf(from); assert.ok(a >= 0, `found: ${from}`); const b = code.indexOf(to, a); assert.ok(b > a, `found the end of: ${from}`); return code.slice(a, b + to.length); };
	assert.match(code, /\nconst O55FS_MAC = \/\^Mac\/\.test\(navigator\.platform \|\| ''\);\n/, 'macOS is told by the browser (its navigator.platform)');
	const mac = cut("window.addEventListener('pointerdown', e => { if (e.isTrusted) o55fsPressed = o55fsCarried.get(e) || e.target; }", '\n});\n');
	assert.equal((code.match(/O55FS_MAC/g) || []).length, 3, 'O55FS_MAC: declared and read twice, by the modifier rule and by FO-258\'s page overlap (no gate on the registration)');
	assert.match(code, /\nconst O55FS_PAGE_STEP = 0\.875, O55FS_PAGE_OVERLAP = O55FS_MAC \? 40 : Infinity, O55FS_LINE_STEP = 40;\n/, 'FO-258\'s page step reads O55FS_MAC only for the 40 px overlap cap of Chrome\'s Mac scrollbar theme');
	assert.equal(code.includes('if (O55FS_MAC)'), false, 'the take-over is registered on every platform (pm7-build, 2026-11-28)');
	assert.match(mac, /^window\.addEventListener\('pointerdown', e => \{ if \(e\.isTrusted\) o55fsPressed = o55fsCarried\.get\(e\) \|\| e\.target; \}, \{ capture: true, passive: true \}\);\n\s*function o55fsKeyOwner\(e, sc, dir, own\) \{\n[\s\S]*?\n\}\nfunction o55fsEdgeOwner\(e, sc, end\) \{\n[\s\S]*?\n\}\nwindow\.addEventListener\('keydown', e => \{\n/, 'the pressed-node memory at the window (passive, trusted only, INTEG4 fix 3), the shared owner rule (fix 2; FO-258 keeps it as o55fsKeyOwner, which takes the direction and the widgets that own the key) and the key listener, at the top level');
	assert.match(mac, /\n\}\);\n$/, 'the key listener is bubble phase (no options): it runs after every widget\'s own handler and after the note');
	assert.ok(code.indexOf("window.addEventListener('pointerdown', e => { if (e.isTrusted) o55fsPressed") > code.indexOf("window.addEventListener('keydown', e => {\n  if (e.isTrusted) PLACE.endScroller = null;\n  o55fsEdge = null;"), 'registered after FO-248P\'s note');
	assert.ok(code.indexOf("window.addEventListener('keydown', e => {\n  if (e.isTrusted) PLACE.endScroller = null;\n  o55fsEdge = null;") > 0, 'FO-248P\'s note is found');
	// INTEG4 fix 2 (R153): the ownership rule is one function, o55fsEdgeOwner, which the take-over and FO-248P's note both read
	const edgeOwner = cut('function o55fsEdgeOwner(e, sc, end) {', '\n}\n'), keyOwner = cut('function o55fsKeyOwner(e, sc, dir, own) {', '\n}\n');
	assert.match(edgeOwner, /^function o55fsEdgeOwner\(e, sc, end\) \{\n  if \(e\.shiftKey \|\| e\.altKey \|\| \(O55FS_MAC \? e\.ctrlKey : e\.metaKey\)\) return 'other';\n  return o55fsKeyOwner\(e, sc, end \? 1 : -1, O55FS_EDGE_OWN\);\n\}\n$/, 'End / Home: the modifier rule, then the shared rule with End / Home\'s direction and the widgets that own End / Home');
	const owner = edgeOwner + keyOwner;
	const ownOrder = ['e.shiftKey || e.altKey || (O55FS_MAC ? e.ctrlKey : e.metaKey)) return \'other\'', "t.closest(O55FS_EDGE_TEXT))) return 'other'", 'o55fsPressed : t', "!from.isConnected) return 'unknown'", "!sc.contains(from)) return 'other'", 'el.closest(own)', "o55fsInnerTakes(from, sc, dir)) return 'other'", "return 'doc'"];
	let last = -1;
	for (const g of ownOrder) { const i = owner.indexOf(g); assert.ok(i > last, `the owner rule, in order: ${g}`); last = i; }
	const take = mac.slice(mac.indexOf("window.addEventListener('keydown', e => {"));
	const order = ['!e.isTrusted || e.isComposing || e.defaultPrevented) return;', "e.metaKey ? e.key === 'ArrowDown' : e.key === 'End'", "e.metaKey ? e.key === 'ArrowUp' : e.key === 'Home'", '!(o55fsCarried.has(e) || o55fsCold(sc) || o55fsUnlaid(sc)) || !o55fsInteractive()', "if (o55fsEdgeOwner(e, sc, end) !== 'doc') return;", 'sc.scrollTop >= sc.scrollHeight - sc.clientHeight - 1 : sc.scrollTop <= 0', 'e.preventDefault()'];
	last = -1;
	for (const g of order) { const i = take.indexOf(g); assert.ok(i > last, `in order, before the cancel: ${g}`); last = i; }
	assert.match(code, /\n  if \(o55fsEdgeOwner\(e, sc, e\.key === 'End'\) !== 'doc'\) return;\n  const k = o55fsEdge = /, 'FO-248P\'s note reads the same rule and declines what it gives to anything but the document (R153 M1, L1; fix 4 R155: and the \'unknown\' of a press the page removed)');
	assert.equal((code.match(/o55fsEdgeOwner\(/g) || []).length, 3, 'o55fsEdgeOwner: defined, read by the take-over and by the note');
	assert.match(mac, /\n    o55fsEdge = \{ at: performance\.now\(\), end, top: sc\.scrollTop \+ \(end \? -1 : 1\) \};\s*o55fsEdgeScroll\(sc\);\s*return true;\n  \};/, 'then the note\'s own take-over, landing and three-frame hold (no second landing path)');
	for (const own of ['[role="tablist"]', '[role="tab"]', '[role="listbox"]', '[role="option"]', '[role="menu"]', '[role="slider"]', '[role="spinbutton"]', '[role="grid"]', '[role="tree"]', '[aria-expanded="true"]', '.wpk-row'])
		assert.ok(code.slice(code.indexOf('const O55FS_EDGE_OWN')).split('\n')[0].includes(own), `a widget that owns End / Home keeps it: ${own}`);
	/* run as written on stand-ins */
	const src = ['let o55fsEdge = null;', cut('const O55FS_EDGE_TEXT', ';\n'), cut('const O55FS_MAC', ';\n'), cut('const O55FS_EDGE_OWN', ';\n'), cut('const o55fsCarried', ';'), cut('let o55fsPressed', ';'), mac, cut('function o55fsInnerTakes(', '\n}\n'),
		'return { TEXT: O55FS_EDGE_TEXT, OWN: O55FS_EDGE_OWN, edge: () => o55fsEdge };'].join('\n');
	let S = null;
	class Node { constructor(o) { Object.assign(this, { parentElement: null, scrollTop: 0, scrollHeight: 50, clientHeight: 50, style: {}, isConnected: true, kinds: [] }, o); } }
	class Element extends Node {
		constructor(o) { super({ nodeType: 1, ...o }); }
		matches(sel) { return (sel === S.TEXT && this.kinds.includes('text')) || (sel === S.OWN && this.kinds.includes('own')); }
		closest(sel) { for (let n = this; n; n = n.parentElement) if (n.matches && n.matches(sel)) return n; return null; }
	}
	const make = ({ platform = 'MacIntel', cold = true, unlaid = false, interactive = true, through = () => 0, reach = () => false } = {}) => {
		const sc = new Element({ id: 'settings-document', scrollHeight: 20000, clientHeight: 900, scrollTop: 0 });
		sc.contains = (n) => { for (let x = n; x; x = x.parentElement) if (x === sc) return true; return false; };
		const body = new Element({}), documentElement = new Element({}), takes = [], asked = [];
		/* the two scopes a press can reach, as the browser delivers it (INTEG4 fix 3): the window's capture listener sees
		   every press, a root listener only the presses inside the document. R154 M1 happened because this stand-in handed
		   an outside node to the root listener the real page never runs. */
		const W = { keydown: null, pointerdown: null }, R = { keydown: null, pointerdown: null };
		const root = { querySelector: (sel) => sel === '#settings-document' ? sc : null, addEventListener: (type, fn) => { R[type] = fn; } };
		const win = { addEventListener: (type, fn) => { W[type] = fn; } };
		S = new Function('root', 'window', 'document', 'navigator', 'getComputedStyle', 'Node', 'Element', 'o55fsCold', 'o55fsUnlaid', 'o55fsInteractive', 'o55fsEdgeScroll', 'HEIGHTS', src)(
			root, win, { body, documentElement }, { platform }, (n) => n.style, Node, Element, () => cold, () => unlaid, () => interactive, (s) => takes.push({ s, edge: S.edge() }), { through: (at, by) => { asked.push({ by, sc: at === sc, landed: takes.length }); return through(sc); }, reach: (at, by, land) => reach({ sc: at === sc, by, land }) });
		const key = (key, target, o = {}) => { const e = { key, target, isTrusted: true, isComposing: false, defaultPrevented: false, shiftKey: false, altKey: false, ctrlKey: false, metaKey: false, ...o, preventDefault() { e.defaultPrevented = true; } }; if (W.keydown) W.keydown(e); return e; };
		const press = (target, o = {}) => { if (W.pointerdown) W.pointerdown({ target, isTrusted: true, ...o }); if (R.pointerdown && sc.contains(target)) R.pointerdown({ target, isTrusted: true, ...o }); };
		return { sc, body, W, R, key, press, takes, asked };
	};
	for (const platform of ['Win32', 'Linux x86_64']) {
		const { sc, body, W, key, press, takes } = make({ platform });
		assert.equal(typeof W.keydown, 'function', `${platform}: the take-over is registered (every platform)`); assert.equal(typeof W.pointerdown, 'function', `${platform}: so is the pressed-node memory, at the window`);
		press(new Element({ parentElement: sc }));
		assert.equal(key('End', body).defaultPrevented, true, `${platform}: End after a text click is taken`);
		assert.equal(key('End', body, { ctrlKey: true }).defaultPrevented, true, `${platform}: Ctrl+End is taken (it scrolls the document off macOS)`);
		sc.scrollTop = 5000; assert.equal(key('Home', body, { ctrlKey: true }).defaultPrevented, true, `${platform}: Ctrl+Home too`); assert.equal(takes.at(-1).edge.end, false);
		sc.scrollTop = 0; const n = takes.length;
		for (const [k, o, why] of [['ArrowDown', { metaKey: true }, 'Meta+Down (the Windows key; Cmd+Down is macOS only)'], ['End', { metaKey: true }, 'Meta+End'], ['End', { shiftKey: true }, 'Shift+End'], ['End', { altKey: true }, 'Alt+End']])
			assert.equal(key(k, body, o).defaultPrevented, false, `${platform}: left alone: ${why}`);
		assert.equal(takes.length, n, `${platform}: none of those reached the landing`);
	}
	{ const { sc, body, key, press, takes } = make(); const text = new Element({ parentElement: sc });
		press(text);
		const e = key('End', body); assert.equal(e.defaultPrevented, true, 'End after a text click (focus on the body) is taken');
		assert.equal(takes.length, 1); assert.equal(takes[0].s, sc, 'landed through the note\'s take-over on the document');
		assert.deepEqual({ end: takes[0].edge.end, top: takes[0].edge.top }, { end: true, top: -1 }, 'as a move toward the end');
		sc.scrollTop = 19000;
		const h = key('Home', body); assert.equal(h.defaultPrevented, true, 'Home is taken'); assert.deepEqual({ end: takes[1].edge.end, top: takes[1].edge.top }, { end: false, top: 19001 }, 'as a move toward the top');
		sc.scrollTop = 0;
		assert.equal(key('ArrowDown', body, { metaKey: true }).defaultPrevented, true, 'Cmd+Down is End on macOS');
		assert.equal(takes.at(-1).edge.end, true);
		sc.scrollTop = 500; assert.equal(key('ArrowUp', body, { metaKey: true }).defaultPrevented, true, 'Cmd+Up is Home'); assert.equal(takes.at(-1).edge.end, false);
		const n = takes.length;
		for (const [k, o, why] of [['ArrowDown', {}, 'a plain arrow'], ['End', { ctrlKey: true }, 'Ctrl+End (it does not scroll on macOS)'], ['End', { shiftKey: true }, 'Shift+End (a selection)'], ['End', { altKey: true }, 'Alt+End'], ['End', { metaKey: true }, 'Cmd+End'], ['PageDown', {}, 'PageDown'], ['End', { isTrusted: false }, 'a script\'s synthetic End (no default action on main)'], ['End', { isComposing: true }, 'End during an IME composition'], ['End', { defaultPrevented: true }, 'a key a widget took']])
			assert.equal(key(k, body, o).defaultPrevented, !!o.defaultPrevented, `left alone: ${why}`);
		assert.equal(takes.length, n, 'none of those reached the landing'); }
	{ const { sc, key } = make(); const btn = new Element({ parentElement: sc });
		assert.equal(key('End', btn).defaultPrevented, true, 'End on a focused button in the document is taken (main: the browser scrolls the document)'); }
	{ const { sc, key } = make(); const field = new Element({ parentElement: sc, kinds: ['text'] }); assert.equal(key('End', field).defaultPrevented, false, 'a text field keeps End'); }
	{ const { sc, key } = make(); const ce = new Element({ parentElement: sc, isContentEditable: true }); assert.equal(key('End', ce).defaultPrevented, false, 'so does an editable'); }
	{ const { sc, key } = make(); const list = new Element({ parentElement: sc, kinds: ['own'] }), tab = new Element({ parentElement: list }); assert.equal(key('End', tab).defaultPrevented, false, 'a widget that owns End / Home (a tab list, the wallpaper picker) keeps it, even when it did not cancel it'); }
	{ const { sc, body, key, press } = make(); const row = new Element({ parentElement: sc, kinds: ['own'] }), tile = new Element({ parentElement: row }); press(tile); assert.equal(key('Home', body).defaultPrevented, false, 'also after a press on it with focus on the body'); }
	for (const [o, why] of [[{ cold: false }, 'a chapter with every page mounted and laid out (Chrome\'s smooth End, decision A)'], [{ interactive: false }, 'Settings not taking input']]) {
		const { sc, key } = make(o); assert.equal(key('End', new Element({ parentElement: sc })).defaultPrevented, false, `left alone: ${why}`); }
	{ const { sc, key } = make({ cold: false, unlaid: true }); assert.equal(key('End', new Element({ parentElement: sc })).defaultPrevented, true, 'sections never laid out count as cold'); }
	{ const { body, key, press } = make(); const rail = new Element({}); press(rail); assert.equal(key('End', body).defaultPrevented, false, 'a press outside the document leaves the key to the browser'); }
	{ const { sc, body, key, press } = make(); press(new Element({ parentElement: sc })); const header = new Element({});
		press(header); assert.equal(key('End', body).defaultPrevented, false, 'R154 M1: a press outside the document after one on its text leaves End to the browser (the window listener sees both, the root one only the first)'); }
	{ const { sc, body, key, press } = make(); press(new Element({ parentElement: sc })); press(new Element({}), { isTrusted: false }); assert.equal(key('End', body).defaultPrevented, true, 'a script\'s synthetic press does not replace the trusted one (it has no default action to give the key)'); }
	{ const { sc, body, key, press } = make(); const gone = new Element({ parentElement: sc, isConnected: false }); press(gone); assert.equal(key('End', body).defaultPrevented, false, 'so does a pressed node that is gone'); }
	{ const { body, key } = make(); assert.equal(key('End', body).defaultPrevented, false, 'and no press at all'); }
	const inner = (style, top, k = 'End') => { const { sc, body, key, press } = make(); if (k === 'Home') sc.scrollTop = 5000; const box = new Element({ parentElement: sc, scrollHeight: 1200, clientHeight: 700, scrollTop: top, style: { overflowY: 'auto', ...style } }); const item = new Element({ parentElement: box }); press(item); return key(k, body); };
	assert.equal(inner({ overscrollBehaviorY: 'contain' }, 0).defaultPrevented, false, 'the roster (contained overscroll) keeps End: it scrolls itself (R144)');
	assert.equal(inner({ overscrollBehaviorY: 'contain' }, 500).defaultPrevented, false, 'at its end too');
	assert.equal(inner({ overscrollBehaviorY: 'auto' }, 0).defaultPrevented, false, 'an inner scroller that can still move down keeps End');
	assert.equal(inner({ overscrollBehaviorY: 'auto' }, 500).defaultPrevented, true, 'an uncontained one at its end hands End on to the document');
	assert.equal(inner({ overscrollBehaviorY: 'auto' }, 0, 'Home').defaultPrevented, true, 'and one at its top hands Home on');
	{ const { sc, key } = make(); sc.scrollTop = 19100; assert.equal(key('End', new Element({ parentElement: sc })).defaultPrevented, false, 'a document already at its end is left alone'); sc.scrollTop = 0; assert.equal(key('Home', new Element({ parentElement: sc })).defaultPrevented, false, 'and at its top'); }
	{ const { sc, key, takes, asked } = make(), row = new Element({ parentElement: sc });
		key('End', row); assert.deepEqual([asked, takes.length], [[{ by: Infinity, sc: true, landed: 0 }], 1], 'End asks once for the heights of everything below, before it lands');
		sc.scrollTop = 5000; key('Home', row); assert.deepEqual([asked.length, takes.length], [1, 2], 'Home lands without asking: it reads no undrawn page\'s place'); }
	{ const { sc, key, takes } = make({ through: (at) => { at.scrollHeight = 20000; } }), row = new Element({ parentElement: sc }); sc.scrollHeight = 900;
		assert.equal(key('End', row).defaultPrevented, true, 'a document that only looks finished, because its undrawn pages have no height yet, still goes to its real end'); assert.equal(takes.length, 1); }
	for (const [name, o, target, more] of [['a text field', {}, { kinds: ['text'] }, {}], ['a widget with its own End', {}, { kinds: ['own'] }, {}], ['a finished chapter', { cold: false }, {}, {}], ['Settings that takes no input', { interactive: false }, {}, {}], ['Shift+End', {}, {}, { shiftKey: true }], ['a key another handler took', {}, {}, { defaultPrevented: true }], ['a script\'s key', {}, {}, { isTrusted: false }]]) {
		const { sc, key, asked } = make(o); key('End', new Element({ parentElement: sc, ...target }), more); assert.deepEqual(asked, [], `${name} asks for no heights`); }
	{ let later = null; const m = make({ reach: (o) => { later = o; return true; } }), row = new Element({ parentElement: m.sc }); m.sc.scrollTop = 500;
		assert.deepEqual([m.key('End', row).defaultPrevented, m.takes.length, later.by, later.sc], [true, 0, Infinity, true], 'End over pages nobody knows is taken at once and lands when they are measured');
		later.land(Infinity); assert.deepEqual([m.takes.length, m.takes[0].edge.end], [1, true], 'with the landing it has on a known page');
		m.sc.scrollTop = 19100; later.land(Infinity); assert.equal(m.takes.length, 1, 'or with none when the page already stands there');
		m.sc.scrollTop = 500; m.key('End', row); assert.equal(S.edge(), null, 'and while it waits nothing else takes the key up');
		later = null; m.key('Home', row); assert.deepEqual([later, m.takes.length], [null, 2], 'Home has nothing to measure and lands at once'); }
	{ const queue = [], m = make({ through: () => { if (m.asked.length === 1) queue.push('Home', 'End'); } }), row = new Element({ parentElement: m.sc }); m.sc.scrollTop = 500;
		m.key('End', row); while (queue.length) m.key(queue.shift(), row);
		assert.deepEqual(m.takes.map((x) => x.edge.end), [true, false, true], 'keys pressed while the owner is asked land after it, each once and in order'); }
	console.log('PASS FO-251 End / Home take-over: every platform (Cmd+arrows on macOS, Ctrl off it), bubble on window after the note, every guard before the cancel, run on stand-ins (widgets, text fields, the roster, presses outside, Ctrl/Shift/Alt kept)');
}

/* FO-245 r6 (option E, R145 medium): round 3's cold-page mount runs in the scroll event only while a wheel scroll is under
   way. A passive wheel listener notes the time; no key listener of any kind is added; every other scroll mounts through
   main's observer, so End lands at the end. The guard "End from a fresh Code & Tools lands at the end" is live on both
   surfaces and judged. */
{
	const fs = await import('node:fs');
	const prod = fs.readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/46-first-screen.js', import.meta.url), 'utf8');
	const code = prod.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
	// the gate: one passive wheel listener writes the time, the scroll handler is the only caller of the mount
	const wheels = [...code.matchAll(/addEventListener\(\s*['"`]wheel['"`]/g)];
	assert.equal(wheels.length, 4, 'four wheel listeners in the product file: the gate, FO-248P\'s note reset (both passive, capturing on root), FO-250\'s long-wheel jump (window, not passive) and A152 M3\'s newer-input listener');
	assert.equal((code.match(/addEventListener\(\s*['"`]wheel['"`], o55fsLandInput, \{ capture: true, passive: true \}\)/g) || []).length, 1, 'and A152 M3\'s passive newer-input listener, which never cancels');
	assert.equal(wheels.filter((m) => code.slice(m.index - 5, m.index) === 'root.').length, 2, 'two of them are on root (the gate and the note reset)');
	assert.match(code, /\nroot\.addEventListener\('wheel', \(\) => \{ o55fsWheelAt = performance\.now\(\); \}, \{ capture: true, passive: true \}\);\n/, 'the wheel listener is passive, captures on root and only notes the time');
	// FO-250: the one cancelling listener is the long-wheel jump (below); nothing else in the file cancels a default
	assert.equal((code.match(/preventDefault/g) || []).length, 3, 'only FO-250\'s long-wheel jump, FO-251\'s End / Home take-over and FO-258\'s step take-over cancel an event\'s default');
	{
		const cancels = [...code.matchAll(/preventDefault/g)].map((m) => m.index), stepAt = code.indexOf("window.addEventListener('keydown', e => {\n  if (!e.isTrusted || e.isComposing || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;\n  const step = o55fsStepKey(e);");
		assert.ok(stepAt > 0, 'FO-258\'s step take-over is found');
		assert.ok(cancels[1] > stepAt && cancels[1] < code.indexOf('\n});\n', stepAt), 'the second cancel is inside FO-258\'s step take-over');
	}
	assert.ok(code.lastIndexOf('preventDefault') > code.indexOf("window.addEventListener('wheel', e => {"), 'one cancel is inside the FO-250 wheel listener');
	assert.ok(code.indexOf('preventDefault') > code.indexOf("window.addEventListener('pointerdown', e => { if (e.isTrusted) o55fsPressed") && code.indexOf('preventDefault') < code.indexOf("window.addEventListener('wheel', e => {"), 'the other is inside FO-251\'s take-over');
	assert.equal((code.match(/o55fsWheelAt\s*=(?!=)/g) || []).length, 2, 'o55fsWheelAt is set only where it is declared and in the wheel listener');
	assert.match(code, /\nconst o55fsWheeling = \(\) => performance\.now\(\) - o55fsWheelAt <= O55FS_WHEEL_MS;\n/, 'the gate compares the time since the last wheel with O55FS_WHEEL_MS');
	const ms = Number((code.match(/\nconst O55FS_WHEEL_MS = (\d+);\n/) || [])[1]);
	assert.ok(ms >= 100 && ms <= 1000, `O55FS_WHEEL_MS covers a wheel's smooth scroll and no more than a second (${ms})`);
	assert.equal((code.match(/let o55fsWheelAt = -Infinity;/g) || []).length, 1, 'no wheel before the first one');
	{
		const stepAt = code.indexOf("const step = o55fsStepKey(e);"), stepped = code.indexOf('  o55fsMountNear(sc, dir); o55fsFillNear(sc); o55fsShowNear(sc);');
		assert.ok(stepAt > 0 && stepped > stepAt && stepped < code.indexOf('\n});\n', stepAt), 'that call is inside FO-258\'s step take-over');
	}
	// FO-248P: the step keys' window. PageDown, PageUp, Space and the arrows (not with Ctrl) open it from the passive note;
	// End / Home, every other key, a wheel and a pointer press close it; it lasts the wheel gate's window; the mount it
	// gates looks one view ahead in the key's direction
	assert.match(code, /\nconst O55FS_STEP_KEYS = \{ PageDown: 1, PageUp: -1, ' ': 1, Spacebar: 1, ArrowDown: 1, ArrowUp: -1 \};\n/, 'the step keys and their directions');
	assert.match(code, /\nconst o55fsStepping = \(\) => performance\.now\(\) - o55fsStepAt <= O55FS_WHEEL_MS;\n/, 'the step window is the wheel gate\'s');
	assert.match(code, /const step = Object\.prototype\.hasOwnProperty\.call\(O55FS_STEP_KEYS, e\.key\) && !e\.ctrlKey;/, 'the step keys, never with Ctrl');
	assert.match(code, /if \(step\) \{ o55fsStepAt = performance\.now\(\); o55fsStepDir = e\.key === ' ' && e\.shiftKey \? -1 : O55FS_STEP_KEYS\[e\.key\]; return; \}/, 'a step key opens the window from the note, after the same untaken / text-field / cold-page tests');
	assert.equal((code.match(/o55fsStepAt = performance\.now\(\)/g) || []).length, 1, 'only the note opens the step window');
	assert.equal((code.match(/o55fsStepAt = -Infinity/g) || []).length, 4, 'closed at the start, by every key, a wheel and a pointer press');
	assert.match(code, /const r = sc\.getBoundingClientRect\(\), h = ahead \? sc\.clientHeight : 0;\n  const view = \{ top: r\.top - \(ahead < 0 \? h : 0\), bottom: r\.bottom \+ \(ahead > 0 \? h : 0\) \};/, 'the look-ahead is one view in the key\'s direction, none for the wheel');
	assert.equal((code.match(/o55fsWheeling\(\)/g) || []).length, 1, 'the gate is read only by the scroll handler');
	// the keydown listeners are main's three (End/Home fill, Find/F3/Select All, Tab) and FO-248P's passive note; no keyup/keypress
	assert.equal([...code.matchAll(/addEventListener\(\s*['"`]key(down|up|press)['"`]/g)].length, 6, 'six key listeners: main\'s three, FO-248P\'s passive note, FO-251\'s take-over and FO-258\'s step take-over');
	assert.equal([...code.matchAll(/addEventListener\(\s*['"`](keyup|keypress|beforeinput)['"`]/g)].length, 0, 'no keyup or keypress listener');
	for (const m of code.matchAll(/addEventListener\('keydown',/g)) {
		let i = code.indexOf('{', m.index), depth = 0, j = i;
		for (; j < code.length; j++) { if (code[j] === '{') depth++; else if (code[j] === '}' && --depth === 0) break; }
		const body = code.slice(m.index, j + 1);
		if (body.includes('const step = o55fsStepKey(e);')) { assert.equal(/o55fsWheel|mountContinuousWorkspace/.test(body), false, 'FO-258\'s step take-over does not touch the gate'); assert.equal((body.match(/o55fsMountNear\(/g) || []).length, 1, 'FO-258\'s step take-over mounts only through its one o55fsMountNear after its own step'); continue; }
		assert.equal(/o55fsWheel|o55fsMountNear|mountContinuousWorkspace/.test(body), false, 'no other key listener touches the gate or mounts a page');
	}
	console.log(`PASS wheel gate: one passive wheel listener notes the time, o55fsMountNear runs only behind it (${ms} ms) or the step keys' window (FO-248P), and no key listener mounts or scrolls`);
}
/* FO-250: on a composited scroller (macOS) the compositor drew a long wheel's destination from the last committed paint
   before the frame that shows and paints it. A wheel of half a view or more on the settings document is scrolled by the
   main thread in one step. Pinned: its guards (only a cancelable vertical pixel wheel that no earlier listener took, no
   zoom or Shift, a document that can move and no scroller inside it that can still take the wheel), the threshold, the
   instant jump, a window listener that bubbles after the horizontal-strip wheel, and no part in the r6 gate. */
{
	const fs = await import('node:fs');
	const prod = fs.readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/46-first-screen.js', import.meta.url), 'utf8');
	const code = prod.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
	const at = code.indexOf("window.addEventListener('wheel', e => {");
	assert.ok(at > 0, 'the FO-250 wheel listener is on window');
	let depth = 0, j = code.indexOf('{', at);
	for (; j < code.length; j++) { if (code[j] === '{') depth++; else if (code[j] === '}' && --depth === 0) break; }
	const body = code.slice(at, code.indexOf('\n', j) + 1);
	assert.match(body, /\}, \{ passive: false \}\);\n$/, 'not passive and not capturing: it runs after the document\'s horizontal-strip wheel');
	for (const g of ['!e.cancelable', 'e.defaultPrevented', 'e.ctrlKey', 'e.shiftKey', 'e.deltaMode !== 0', 'Math.abs(e.deltaX) > Math.abs(e.deltaY)', 'const carried = o55fsCarried.get(e), target = carried || e.target;', '!sc.contains(target)', 'const distance = e.deltaY / o55pZoom();', '!carried && !HEIGHTS.going && Math.abs(distance) < sc.clientHeight * O55FS_JUMP', 'Math.abs(to - top) < 1', 'o55fsInnerTakes(target, sc, distance)'])
		assert.ok(body.includes(g), `the jump's guard: ${g}`);
	assert.ok(body.indexOf('o55fsInnerTakes(') < body.indexOf('e.preventDefault()'), 'every guard runs before the cancel');
	const jump = Number((code.match(/\nconst O55FS_JUMP = ([\d.]+);/) || [])[1]);
	assert.ok(jump >= 0.4 && jump <= 0.5, `O55FS_JUMP is between 0.4 and half a view: a 456 px wheel blanked a quarter on the Mac, and a 100 px notch must never jump (R149 L1; ${jump})`);
	const inner = code.slice(code.indexOf('function o55fsInnerTakes('), code.indexOf("window.addEventListener('wheel', e => {"));
	assert.match(inner, /overflowY/, 'an inner scroller is recognised by its overflow');
	assert.match(inner, /n !== sc/, 'the walk stops at the document');
	console.log(`PASS FO-250 long-wheel jump: one non-passive window listener, every guard before the cancel, an instant main-thread scroll at ${jump} of the view, outside the r6 gate`);
}
/* R149 M1 and L1: the long-wheel jump and its inner-scroller walk run here as written, against stand-in elements. A notch
   never jumps, a long wheel over rows jumps once and instantly, a scroller inside the document that can still move or
   that contains its overscroll (the rosters, at their end too) keeps the wheel, an uncancelable wheel is left alone. */
{
	const fs = await import('node:fs');
	const prod = fs.readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/46-first-screen.js', import.meta.url), 'utf8');
	const code = prod.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
	const cut = (from, to) => { const a = code.indexOf(from); assert.ok(a >= 0, `found: ${from}`); const b = code.indexOf(to, a); assert.ok(b > a, `found the end of: ${from}`); return code.slice(a, b + to.length); };
	const src = [cut('let o55fsWheelJump', ';'), cut('const o55fsCarried', ';'), cut('const O55FS_JUMP', ';'), cut('function o55fsClearWheelJump(', '\n}\n'), cut('function o55fsTakeWheelJump(', '\n}\n'), cut('function o55fsInnerTakes(', '\n}\n'), cut("window.addEventListener('wheel', e => {", '}, { passive: false });'), 'return { reset: o55fsClearWheelJump, take: o55fsTakeWheelJump, pending: () => !!o55fsWheelJump };'].join('\n');
	class Node { constructor(o) { Object.assign(this, { parentElement: null, scrollTop: 0, scrollHeight: 50, clientHeight: 50, style: {} }, o); } }
	class Element extends Node {}
	const make = (clamp = 19100, through = () => 0, reach = () => false, zoom = 1) => {
		const sc = new Element({ id: 'settings-document', scrollHeight: 20000, clientHeight: 900, scrollTop: 1000, jumps: [] }), asked = [];
		sc.contains = (n) => { for (let x = n; x; x = x.parentElement) if (x === sc) return true; return false; };
		sc.scrollTo = (o) => { sc.jumps.push(o); sc.scrollTop = Math.min(o.top, clamp); };
		const root = { querySelector: (sel) => sel === '#settings-document' ? sc : null };
		let listener = null;
		const win = { addEventListener: (type, fn) => { if (type === 'wheel') listener = fn; } };
		const HEIGHTS = { going: null, through: (at, by) => { asked.push({ by, sc: at === sc, moved: sc.jumps.length }); return through(at, by); }, reach: (at, by, land) => { if (reach(at, by)) HEIGHTS.going = { by, land }; return !!HEIGHTS.going; } };
		const ownership = new Function('root', 'window', 'getComputedStyle', 'Node', 'Element', 'HEIGHTS', 'o55pZoom', src)(root, win, (n) => n.style, Node, Element, HEIGHTS, () => zoom);
		assert.equal(typeof listener, 'function', 'the listener was registered');
		const wheel = (target, deltaY, o = {}) => { const e = { target, deltaY, deltaX: 0, deltaMode: 0, cancelable: true, defaultPrevented: false, ctrlKey: false, shiftKey: false, ...o, preventDefault() { e.defaultPrevented = true; } }; listener(e); return e; };
		return { sc, wheel, ownership, asked, HEIGHTS };
	};
	{ const { sc, wheel } = make(); const row = new Element({ parentElement: sc });
		const e = wheel(row, 100); assert.equal(e.defaultPrevented, false, 'a 100 px notch is left to the browser'); assert.equal(sc.jumps.length, 0);
		const big = wheel(row, 600); assert.equal(big.defaultPrevented, true, 'a 600 px wheel over rows (2/3 of the view) is taken');
		assert.deepEqual(sc.jumps, [{ top: 1600, behavior: 'instant' }], 'one instant main-thread jump by the delta');
		assert.equal(wheel(row, -5000).defaultPrevented, true, 'a long wheel up is taken too'); assert.equal(sc.scrollTop, 0, 'clamped at the top');
		assert.equal(wheel(row, -900).defaultPrevented, false, 'at the top a wheel up is left to the page');
		assert.equal(wheel(row, 900, { cancelable: false }).defaultPrevented, false, 'an uncancelable wheel is left alone'); }
	const clamped = [0.8, 1.2].map(scale => {
		const clamp = (19100 * scale - (scale < 1 ? 1 : 2)) / scale;
		const { sc, wheel, ownership } = make(clamp);
		const row = new Element({ parentElement: sc });
		const jumped = wheel(row, 30000).defaultPrevented && sc.scrollTop === clamp && !!ownership.take(sc);
		ownership.reset();
		wheel(row, 900);
		return { scale, jumped, noOpOwned: ownership.pending() };
	});
	assert.deepEqual(clamped, [0.8, 1.2].map(scale => ({ scale, jumped: true, noOpOwned: false })), 'a bottom-clamped wheel owns the actual landing, but a no-op at the bottom never owns a jump, at 80% and 120%');
	const inner = (style, top) => { const { sc, wheel, asked } = make(); const box = new Element({ parentElement: sc, scrollHeight: 1200, clientHeight: 700, scrollTop: top, style: { overflowY: 'auto', ...style } }); const item = new Element({ parentElement: box }); return { sc, asked, e: wheel(item, 900) }; };
	{ const { sc, wheel, asked } = make(19100, (at, by) => by < 0 ? 700 : 0), row = new Element({ parentElement: sc });
		for (const [name, delta, o] of [['a notch', 100, {}], ['a wheel just under half a view', 449, {}], ['a wheel with Ctrl', 900, { ctrlKey: true }], ['a wheel with Shift', 900, { shiftKey: true }], ['a wheel in lines', 900, { deltaMode: 1 }], ['a sideways wheel', 900, { deltaX: 1200 }], ['a wheel the page may not cancel', 900, { cancelable: false }], ['a wheel another handler took', 900, { defaultPrevented: true }]]) {
			wheel(row, delta, o); assert.deepEqual([asked.length, sc.jumps.length], [0, 0], `${name} doesn't ask for the heights of undrawn pages`);
		}
		assert.deepEqual([inner({ overscrollBehaviorY: 'contain' }, 500).asked, inner({ overscrollBehaviorY: 'auto' }, 0).asked], [[], []], 'nor does a wheel an inner list keeps, at its end or not');
		wheel(row, 900);
		assert.deepEqual([asked, sc.jumps], [[{ by: 900, sc: true, moved: 0 }], [{ top: 1900, behavior: 'instant' }]], 'a long wheel asks once, with its own distance, before the page moves');
		wheel(row, -600);
		assert.deepEqual([asked.length, sc.jumps.at(-1)], [2, { top: 2000, behavior: 'instant' }], 'pages above that turn out 700 px taller push the target down by 700 px, so the rows in view move by the wheel\'s own distance'); }
	{ const { sc, wheel, ownership, HEIGHTS } = make(19100, () => 0, () => true), row = new Element({ parentElement: sc }), kept = new Element({ parentElement: sc, scrollHeight: 1200, clientHeight: 700, style: { overflowY: 'auto', overscrollBehaviorY: 'contain' } });
		assert.deepEqual([wheel(row, 900).defaultPrevented, sc.jumps.length], [true, 0], 'a long wheel over pages nobody knows is taken at once and moves the page when they are measured');
		assert.deepEqual([wheel(row, 100).defaultPrevented, HEIGHTS.going.by, wheel(row, 700).defaultPrevented, HEIGHTS.going.by], [true, 1000, true, 1700], 'notches and wheels that follow it the same way go with it, each once');
		assert.deepEqual([wheel(new Element({ parentElement: kept }), 100).defaultPrevented, wheel(row, 100, { ctrlKey: true }).defaultPrevented, HEIGHTS.going.by], [false, false, 1700], 'but not one an inner list keeps, nor a zoom');
		const { by, land } = HEIGHTS.going; HEIGHTS.going = null; land(by); assert.deepEqual([sc.jumps, !!ownership.take(sc)], [[{ top: 2700, behavior: 'instant' }], true], 'one jump by all of them, owned as any other');
		sc.scrollTop = 19100; land(by); assert.equal(sc.jumps.length, 1, 'and none from the end'); }
	{ const queue = [], { sc, wheel, asked } = make(19100, () => { if (asked.length === 1) queue.push(600, 700); return 0; }), row = new Element({ parentElement: sc });
		wheel(row, 900); while (queue.length) wheel(row, queue.shift());
		assert.deepEqual([asked.map((a) => a.by), sc.jumps.map((j) => j.top)], [[900, 600, 700], [1900, 2500, 3200]], 'wheels that come while the owner is asked are applied after it, each once, from where the last one landed'); }
	{ const r = inner({ overscrollBehaviorY: 'contain' }, 500); assert.equal(r.e.defaultPrevented, false, 'a roster at its end with overscroll containment keeps the wheel (R149 M1)'); assert.equal(r.sc.jumps.length, 0, 'the document stays still'); }
	{ const r = inner({ overscrollBehaviorY: 'none' }, 500); assert.equal(r.e.defaultPrevented, false, 'overscroll-behavior none keeps it too'); }
	{ const r = inner({ overscrollBehaviorY: 'auto' }, 0); assert.equal(r.e.defaultPrevented, false, 'an inner scroller that can still move takes the wheel'); }
	{ const r = inner({ overscrollBehaviorY: 'auto' }, 500); assert.equal(r.e.defaultPrevented, true, 'an uncontained inner scroller at its end hands the wheel on: the document jumps'); }
	{ const r = inner({ overflowY: 'visible', overscrollBehaviorY: 'contain' }, 0); assert.equal(r.e.defaultPrevented, true, 'a box that does not scroll is not a scroller'); }
	// INTEG4 fix 1 (A152 M1): containment before range. A roster filtered to one row or none has no range left; main keeps
	// the document still over it, so the contained box keeps the wheel; an uncontained box with no range is not a scroller
	{ const flat = (style) => { const { sc, wheel } = make(); const box = new Element({ parentElement: sc, scrollHeight: 92, clientHeight: 92, scrollTop: 0, style: { overflowY: 'auto', ...style } }); return { sc, e: wheel(new Element({ parentElement: box }), 900) }; };
		const kept = flat({ overscrollBehaviorY: 'contain' }); assert.equal(kept.e.defaultPrevented, false, 'a contained roster with no range (filtered to one row) keeps the wheel (A152 M1)'); assert.equal(kept.sc.jumps.length, 0, 'the document stays still');
		const empty = flat({ overscrollBehaviorY: 'contain' }); assert.equal(empty.e.defaultPrevented, false, 'and filtered to none');
		const open = flat({ overscrollBehaviorY: 'auto' }); assert.equal(open.e.defaultPrevented, true, 'an uncontained box with no range hands the wheel on: the document jumps'); }
	for (const [name, limit, after, residual, delta] of [['native anchoring', 6393, 5492, 0, -689], ['a shorter range', 6393, 6393, -901, -689], ['a downward step', 6393, 5492, 0, 689], ['no range change', 9406, 8505, 0, -689]]) {
		const { sc, wheel } = make(19100, at => {
			at.scrollHeight = limit + at.clientHeight;
			at.scrollTop = after;
			return residual;
		});
		sc.scrollTop = 8505;
		wheel(sc, delta);
		assert.deepEqual(sc.jumps, [{ top: after + residual + delta, behavior: 'instant' }], 'after ' + name + ' the wheel starts from the current position and applies the remaining shift once');
	}
	for (const zoom of [1, 1.25, 1.5]) {
		const m = make(19100, () => 0, () => false, zoom);
		const small = m.wheel(m.sc, 449 * zoom);
		assert.deepEqual([small.defaultPrevented, m.asked.length], [false, 0], 'a wheel below half the painted view stays native at ' + zoom + 'x');
		m.wheel(m.sc, 450 * zoom);
		m.wheel(m.sc, -600 * zoom);
		assert.deepEqual([m.asked.map(a => a.by), m.sc.jumps.map(j => j.top)], [[450, -600], [1450, 850]], 'wheel distances land once in page pixels in both directions at ' + zoom + 'x');
		const seen = [], waiting = make(19100, () => 0, (sc, by) => { seen.push(by); return true; }, zoom);
		waiting.wheel(waiting.sc, 800 * zoom);
		waiting.wheel(waiting.sc, 120);
		const { by, land } = waiting.HEIGHTS.going;
		waiting.HEIGHTS.going = null;
		land(by);
		assert.deepEqual([seen, by, waiting.sc.scrollTop], [[800], 800 + 120 / zoom, 1800 + 120 / zoom], 'measurement and a following notch share the same page units at ' + zoom + 'x');
	}
	console.log('PASS FO-250 long-wheel jump run on stand-ins: notches left alone, one instant jump over rows, contained or movable inner scrollers keep the wheel');
}
{
	// main lands 45-46 px from the end every press (R145); the revert stopped 634-1,268 px short in about one press in four
	const press = (o) => ({ key: true, keyName: 'End', from: 'button', focusOk: true, focusAtKey: 'button in the document', coldAtKey: 6, travelWant: 19100, settled: true, gap: 45, top: 20155, ...o });
	const mainRun = Array.from({ length: 2 * END_REPS }, (_, i) => press({ from: i % 2 ? 'text' : 'button', gap: 45 + (i % 2) }));
	assert.deepEqual(endLandVerdict(mainRun).map((x) => x.ok), [true, true], 'main: every press within the bound');
	const rev = mainRun.map((p, i) => i === 5 ? { ...p, gap: 1268 } : p);
	assert.deepEqual(endLandVerdict(rev).map((x) => x.ok), [true, false], 'the revert: one press 1,268 px short fails');
	assert.match(endLandVerdict(rev)[1].detail, /1 of 16 short: .*gap 1268 px/);
	assert.equal(endLandVerdict(mainRun.map((p, i) => i ? p : { ...p, gap: 634 }))[1].ok, false, 'R145\'s shortest short landing (634 px) fails');
	assert.equal(endLandVerdict(mainRun.map((p, i) => i ? p : { ...p, gap: END_GAP + 1 }))[1].ok, false, 'one px past the bound fails');
	assert.equal(endLandVerdict(mainRun.map((p, i) => i ? p : { ...p, gap: END_GAP }))[1].ok, true, 'the bound itself passes');
	assert.ok(END_GAP >= 3 * 46 && END_GAP < 634, `END_GAP (${END_GAP}) clears main's 46 px with room and stays under R145's shortest short landing`);
	for (const [o, why] of [[{ coldAtKey: 0 }, 'no unmounted page at the key'], [{ key: false }, 'no trusted End'], [{ focusOk: false }, 'focus not where the route put it'], [{ travelWant: END_MIN_TRAVEL }, 'too little left to scroll'], [{ settled: false }, 'still scrolling at the cap'], [{ gap: null }, 'no gap read']]) {
		const v = endLandVerdict(mainRun.map((p, i) => i === 3 ? { ...p, ...o } : p));
		assert.deepEqual(v.map((x) => x.ok), [false, false], `not judgeable: ${why}`);
	}
	assert.deepEqual(endLandVerdict(mainRun.slice(0, -1)).map((x) => x.ok), [false, false], 'fewer presses than asked fails');
	assert.deepEqual(endLandVerdict([]).map((x) => x.ok), [false, false], 'no press fails');
	assert.deepEqual(endLandVerdict(null).map((x) => x.ok), [false, false], 'no reading fails');
	assert.equal(endLandVerdict(mainRun.map((p) => ({ ...p, gap: -1 })))[1].ok, true, 'a rounding px past the end passes');
	// registered on both surfaces, through its route, with its input, precondition, settle and live sink
	for (const surface of ['normal', 'sandbox']) {
		const name = `R93 #4 End from a fresh Code & Tools lands at the end (${surface})`;
		assert.equal(typeof tests[name], 'function', `the End landing guard is a live test on the ${surface} surface`);
		assert.ok(live(String(tests[name]), /endLandRoute\(t, surface\)/), 'the End landing test runs endLandRoute');
	}
	const keysFor = (platform) => Array.from({ length: 2 * END_REPS }, (_, i) => endLandKey(platform, i));
	assert.deepEqual(keysFor('MacIntel'), Array(16).fill('End'), 'a Mac browser receives only plain End, even from a Linux driver');
	for (const platform of ['Linux x86_64', 'Win32'])
		assert.deepEqual(keysFor(platform), Array.from({ length: 4 }, () => ['End', 'End', 'Control+End', 'Control+End']).flat(),
			`${platform} keeps the old key and focus alternation`);
	const src = String(endLandRoute);
	for (const [re, msg] of [[/guardPage\(t, surface, 'general', 'code'\)/, 'a fresh Code & Tools'],
		[/\.domain-link\[data-domain="general"\]'\)\.first\(\)\.click\(\);[^\n]*\n\t*await f\.locator\('#pm-settings-root \.domain-link\[data-domain="code"\]'\)\.first\(\)\.click\(\);/, 'each press enters Code & Tools fresh from General'],
		[/const from = i % 2 \? 'text' : 'button', keyName = endLandKey\(platform, i\);/, 'both starts and browser-platform key selection'],
		[/const platform = await f\.evaluate\(\(\) => navigator\.platform\);/, 'the platform comes from browser JavaScript'],
		[/b\?\.focus\(\{preventScroll:true\}\);/, 'the button focused without scrolling'], [/await pressWhereItStands\(t, f, f\.locator\('\[data-psc-end-text\]'\), `[^`]*`, at\);/, 'a trusted click on plain text'],
		[/if\(e\.key!=='End'\|\|!e\.isTrusted\|\|R\.key\)return;R\.key=true;/, 'the trusted End'],
		[/R\.focusOk=from==='button'\?!!a&&a\.tagName==='BUTTON'&&sc\.contains\(a\):a===document\.body;/, 'the focus each start must give'],
		[/R\.coldAtKey=sc\.querySelectorAll\('\[data-continuous-workspace-body\]\[data-workspace-mounted="false"\]'\)\.length;R\.travelWant=Math\.round\(sc\.scrollHeight-sc\.clientHeight-sc\.scrollTop\);/, 'the cold pages and the distance at the key'],
		[/await t\.page\.keyboard\.press\(keyName\);/, 'a trusted key press'], [/\[END_SETTLE,END_CAP\]/, 'the settle and its cap'],
		[/gap:Math\.round\(sc\.scrollHeight-sc\.clientHeight-sc\.scrollTop\)/, 'the gap read after the settle'],
		[/for \(const row of endLandVerdict\(presses, 2 \* reps\)\) await t\.check\(`\$\{surface\}: \$\{row\.name\}`,row\.ok,row\.detail\);/, 'the live sink records each row']])
		assert.ok(live(src, re), `the End landing route: ${msg}`);
	assert.ok(END_SETTLE >= 1500 && END_CAP >= 6000 && END_REPS >= 8, 'settle 1.5 s, cap 6 s, at least 8 presses of each start');
	console.log('PASS End landing guard: every End from a fresh Code & Tools must land within ' + END_GAP + ' px of the end (main 45-46), judged only with unmounted pages at the key; live on both surfaces');
}

/* R97 #6: the wait ends on the fill's own completion, and an unfinished fill is told apart from a missing row */
{
	// FILL_WAIT is a page function; here the page is a stub whose pending count follows a script over real time
	const run = async (script, limits, dragAt = null) => {
		const t0 = performance.now();
		const classes = { contains: (c) => c === 'pm-resizing' && dragAt !== null && performance.now() - t0 >= dragAt[0] && performance.now() - t0 < dragAt[1] };
		globalThis.document = { body: { classList: classes }, querySelectorAll: () => ({ length: script(performance.now() - t0) }) };
		try { return await FILL_WAIT(limits); } finally { delete globalThis.document; }
	};
	const L = { quiet: 600, cap: 3000 };
	// a fill that ends at 400 ms
	const quick = await run((ms) => (ms < 400 ? 12 - Math.floor(ms / 40) : 0), L);
	assert.equal(quick.state, 'done', JSON.stringify(quick));
	// R97 #6's case: a stall (a held drag parks the fill) of 500 ms, shorter than `quiet`, then the fill finishes at 1.6 s.
	// A cap on the whole sequence shorter than that (here 1.2 s, as 2.5 s + 10 s was on the page) failed this correct fill.
	const parked = (ms) => (ms < 300 ? 10 : ms < 800 ? 9 : ms < 1600 ? 9 - Math.floor((ms - 800) / 100) : 0);
	const stall = await run(parked, L, [300, 800]);
	assert.equal(stall.state, 'done', `a correct fill behind a short stall finishes: ${JSON.stringify(stall)}`);
	assert.equal(stall.dragged, true, 'the held drag is noted');
	assert.ok(stall.waited >= 1500, `it waited for the fill, not a cap: ${stall.waited} ms`);
	// a fill that stops for good
	const stopped = await run((ms) => (ms < 200 ? 10 - Math.floor(ms / 50) : 6), L);
	assert.equal(stopped.state, 'stalled', JSON.stringify(stopped));
	assert.equal(stopped.pending, 6);
	// a fill still falling at the cap
	const slow = await run((ms) => Math.max(1, 1000 - Math.floor(ms / 250)), { quiet: 600, cap: 1500 });
	assert.equal(slow.state, 'deadline', JSON.stringify(slow));

	const arr = (pair, o) => ({ pair, to: 'code', pendingLeft: 0, dupIds: 0, missing: { ws: 'editor-terminal', want: 133, gone: [] }, fill: { state: 'done', pending: 0, waited: 300, lastProgress: 300, dragged: false }, ...o });
	assert.deepEqual(arrivalVerdict([arr('general->code'), arr('ai->code')]).map((x) => x.ok), [true, true], 'finished and complete: passes');
	const unfinished = arrivalVerdict([arr('general->code', { pendingLeft: 4, missing: { ws: 'editor-terminal', want: 133, gone: ['code.a'] }, fill: { state: 'deadline', pending: 4, waited: 90000, lastProgress: 89900, dragged: false } })]);
	assert.equal(unfinished[0].ok, false, 'an unfinished fill fails its own row');
	assert.match(unfinished[0].detail, /still filling at the 90 s cap with 4 lists pending \(a deadline, not a missing row\)/);
	assert.equal(unfinished[1].ok, true, 'and is not reported as a missing row');
	assert.match(unfinished[1].detail, /not judged for missing rows: general->code/);
	const stoppedRow = arrivalVerdict([arr('general->code', { pendingLeft: 2, fill: { state: 'stalled', pending: 2, waited: 16000, lastProgress: 1000, dragged: true } })]);
	assert.match(stoppedRow[0].detail, /the fill stopped: no list filled for 15 s with 2 still pending \(a drag was held\)/);
	const missing = arrivalVerdict([arr('general->code', { missing: { ws: 'app-input', want: 74, gone: ['general.interaction.spellcheck-words'] } })]);
	assert.deepEqual(missing.map((x) => x.ok), [true, false], 'a finished fill that left a row out fails completeness');
	assert.equal(arrivalVerdict([arr('general->code', { dupIds: 1, fill: { state: 'stalled', pending: 1, waited: 16000, lastProgress: 900, dragged: false } })])[1].ok, false, 'a doubled row id fails even on an unfinished fill');
	assert.equal(arrivalVerdict([arr('ai->code', { missing: { ws: 'x', want: 0, gone: [] } })])[1].ok, false, 'Code with no modeled rows fails');
	console.log('PASS fill completion: waited on the fill itself (done, stalled, deadline), and an unfinished fill is not a missing row');
}

/* PM7PERF-SETCHAPTER-SELECTALL-MAC-KEY-REMOTE: Playwright resolves ControlOrMeta on the DRIVER's platform, so a
 * Linux driver sent Control+A to Mac Chrome and the five native selection rows failed (astra-max-15,
 * opaque-settings-selectall-mac.json: six trusted Control+A and six Command+A seen; Command+A selected Terminal
 * colors and the editing words in all four native editor controls on both pages). The modifier must come from the
 * BROWSER's platform (navigator.platform), not the driver's. */
{
	assert.equal(typeof selectAllModifier, 'function', 'Select All needs the browser-platform modifier; the base sent ControlOrMeta (Control from a Linux driver) to Mac Chrome');
	assert.equal(selectAllModifier('MacIntel'), 'Meta', 'Mac Chrome driven from Linux selects with Command');
	assert.equal(selectAllModifier('iPhone'), 'Meta');
	assert.equal(selectAllModifier('Linux x86_64'), 'Control');
	assert.equal(selectAllModifier('Win32'), 'Control');
	assert.equal(selectAllModifier(''), 'Control', 'an unread platform keeps the Control default');
	assert.equal(selectAllModifier(undefined), 'Control');
	console.log('PASS Select All modifier: Mac browser platform takes Meta even from a Linux driver, Linux/Windows take Control, an unread platform keeps Control');
}

/* INTEG4 fix 1 (A152 M1-M4): the four rows from A152's real input sequences, red on 90286cf58f (page a61bcce0). Their
   verdicts are judged on readings shaped as the live routes record them; the routes are live tests on both surfaces. */
{
	// M1: filtered roster
	const fr = (o) => ({ filter: 'Claude', wantRows: 1, before: 400, after: 400, view: 912, room: 9000, range: 0, css: 'contain', rows: 1, wheel: { trusted: true, inside: true, cancelable: true, dy: 912 }, ...o });
	assert.deepEqual(filteredRosterVerdict(fr({})).map((x) => x.ok), [true, true], 'a still document under a one-row contained roster passes');
	assert.deepEqual(filteredRosterVerdict(fr({ after: 1312 })).map((x) => x.ok), [true, false], 'A152 M1: the document moved 912 px under the filtered roster fails');
	assert.equal(filteredRosterVerdict(fr({ wantRows: 0, rows: 0 }))[0].ok, true, 'the empty filter is judged the same way');
	for (const [o, why] of [[{ range: 200 }, 'a roster with range left is not this case'], [{ css: 'auto' }, 'an uncontained list is not this case'], [{ rows: 2 }, 'the filter must leave the wanted rows'], [{ room: 100 }, 'the document needs a view of room'], [{ wheel: { trusted: true, inside: false, dy: 912 } }, 'the wheel must go over the roster'], [{ wheel: null }, 'no wheel seen']])
		assert.equal(filteredRosterVerdict(fr(o))[1].ok, false, `not judgeable: ${why}`);
	// M2: focused roster, pending wheel, End
	const fe = (o) => ({ delay: 0, parent: 0, room: 9000, child: 0, range: 487, cold: 7, wheel: { at: 100, inDoc: true, inList: false }, key: { at: 120, focusInList: true }, docEnd: 120, listEnd: 487, ...o });
	assert.deepEqual(focusedEndVerdict(A152_FOCUSED.delays.map((delay) => fe({ delay }))).map((x) => x.ok), [true, true], 'the document moves the notch and the roster takes End: pass');
	assert.equal(focusedEndVerdict([fe({}), fe({ docEnd: 5235, listEnd: 487 })])[1].ok, false, 'A152 M2: the document landed 5,235 px down fails');
	assert.equal(focusedEndVerdict([fe({ listEnd: 0 })])[1].ok, false, 'End that never reached the roster fails');
	assert.equal(focusedEndVerdict([fe({ key: { at: 120, focusInList: false } })])[0].ok, false, 'focus must be in the roster at the key');
	assert.equal(focusedEndVerdict([fe({ wheel: { at: 100, inDoc: true, inList: true } })])[0].ok, false, 'the wheel must be over the document outside the roster');
	assert.equal(focusedEndVerdict([fe({ cold: 0 })])[0].ok, false, 'unmounted pages are needed at the key');
	assert.deepEqual(focusedEndVerdict([]).map((x) => x.ok), [false, false], 'no trial cannot pass');
	assert.ok(A152_FOCUSED.delays.length >= 6 && A152_FOCUSED.delays.filter((d) => d === 0).length >= 3, 'six trials, the immediate ones repeated (A152: End 15-29 ms after the wheel event)');
	// INTEG4 fix 2 (R153 M1): the roster-background variant: focus on the body, the press inside the roster
	const bg = (o) => fe({ mode: 'background', pressInList: true, key: { at: 120, focusInList: false, focusBody: true }, ...o });
	assert.deepEqual(focusedEndVerdict(A152_BACKGROUND.delays.map((delay) => bg({ delay })), 'background').map((x) => x.ok), [true, true], 'background press: document +120 px, roster at its end: pass');
	assert.equal(focusedEndVerdict([bg({}), bg({ docEnd: 5235 })], 'background')[1].ok, false, 'R153 M1: the document landed 5,235 px down fails');
	assert.equal(focusedEndVerdict([bg({ pressInList: false })], 'background')[0].ok, false, 'the press must be inside the roster');
	assert.equal(focusedEndVerdict([bg({ key: { at: 120, focusInList: true, focusBody: false } })], 'background')[0].ok, false, 'focus must be on the body (a row press is the other variant)');
	assert.equal(focusedEndVerdict([fe({})], 'background')[0].ok, false, 'a row-focus reading is not this variant');
	assert.ok(A152_BACKGROUND.delays.length >= 9 && A152_BACKGROUND.delays.every((d) => d <= 4), 'nine trials, End 0-4 ms after the wheel (R153)');
	const rv = (o) => ({ kind: 'large', delay: 0, dist: 730, arrived: true, view: 912, key: { focus: 'BODY', cold: 7, top: 0 }, wheel: { top: 19178, room: 1, dy: -730, doc: true, focus: 'BODY' }, finalTop: 18448, finalRoom: 731, ...o });
	assert.deepEqual(reverseVerdict([rv({}), rv({ kind: 'notch', dist: 120, wheel: { top: 19178, room: 1, dy: -120, doc: true }, finalTop: 19058, finalRoom: 121 })]).map((x) => x.ok), [true, true], 'a large wheel and a notch that hold pass');
	assert.equal(reverseVerdict([rv({ finalTop: 19179, finalRoom: 0 })])[1].ok, false, 'A152 M3: snapped back to the bottom fails');
	assert.equal(reverseVerdict([rv({ kind: 'notch', dist: 120, wheel: { top: 19178, room: 1, dy: -120, doc: true }, finalTop: 19179, finalRoom: 0 })])[1].ok, false, 'a notch that snapped back fails');
	assert.equal(reverseVerdict([rv({ arrived: false })])[0].ok, false, 'End must have reached the bottom before the wheel');
	assert.equal(reverseVerdict([rv({ wheel: { top: 2000, room: 17000, dy: -730, doc: true } })])[0].ok, false, 'the wheel must come at the bottom');
	assert.equal(reverseVerdict([rv({ key: { focus: 'BUTTON', cold: 7 } })])[0].ok, false, 'End from body focus (the text click)');
	assert.equal(reverseVerdict([rv({ key: { focus: 'BODY', cold: 0 } })])[0].ok, false, 'over unmounted pages');
	assert.ok(A152_REVERSE.trials.some(([k]) => k === 'notch') && A152_REVERSE.trials.some(([k]) => k === 'large') && A152_REVERSE.notch === 120, 'both a 120 px notch and a view-scale wheel');
	// M4: chapter lifetime
	const lt = (o) => ({ gc: true, visits: A152_LIFETIME.visits, current: 1, detached: 0, oldRoots: 0, oldElements: 0, ...o });
	assert.deepEqual(lifetimeVerdict(lt({})).map((x) => x.ok), [true, true], 'no retained old chapter roots passes');
	assert.equal(lifetimeVerdict(lt({ oldRoots: 23, detached: 23, oldElements: 46000 }))[1].ok, false, 'A152 M4: 23 retained roots in 24 visits fails');
	assert.equal(lifetimeVerdict(lt({ oldRoots: A152_LIFETIME.maxRoots + 1 }))[1].ok, false, 'one over the bound fails');
	assert.equal(lifetimeVerdict(lt({ gc: false }))[0].ok, false, 'no forced collection is not judgeable');
	assert.equal(lifetimeVerdict(lt({ visits: 3 }))[0].ok, false, 'every visit is needed');
	assert.ok(A152_LIFETIME.maxRoots <= 2 && A152_LIFETIME.visits >= 24, 'a small bound over at least 24 visits');
	// live on both surfaces, each through its route
	for (const surface of ['normal', 'sandbox'])
		for (const [name, route] of [[`R93 #4 a long wheel over a roster filtered to one row or none leaves the document still (${surface})`, 'filteredRosterRoute'], [`R93 #4 End on a focused roster row during a document wheel scrolls the roster, not the document (${surface})`, 'focusedEndRoute'], [`R93 #4 a wheel up as End reaches the bottom holds (${surface})`, 'reverseAfterEndRoute'], [`R93 #4 chapter switches release the replaced chapter documents (${surface})`, 'chapterLifetimeRoute']]) {
			assert.equal(typeof tests[name], 'function', `A152: ${route} is a live test on the ${surface} surface`);
			assert.ok(live(String(tests[name]), new RegExp(`${route}\\(t, surface\\)`)), `the ${surface} test runs ${route}`);
		}
	for (const surface of ['normal', 'sandbox']) {
		const name = `R93 #4 End after a press on the roster background during a document wheel scrolls the roster, not the document (${surface})`;
		assert.equal(typeof tests[name], 'function', `R153: the roster-background row is a live test on the ${surface} surface`);
		assert.ok(live(String(tests[name]), /focusedEndRoute\(t, surface, 'background'\)/), 'it runs focusedEndRoute in its background mode');
	}
	assert.ok(live(String(focusedEndRoute), /window\.__pscPress = document\.querySelector\('#pm-settings-root #settings-document \.roster-list'\)\.contains\(e\.target\);/) && live(String(focusedEndRoute), /!e\.closest\(foc\)\) return \{ x, y \};/), 'the background mode presses a roster point on no focusable control and records that the press was in the roster');
	assert.ok(live(String(focusedEndRoute), /for \(const row of focusedEndVerdict\(runs, mode\)\) await t\.check\(/), 'and judges with its mode');
	// the routes record what their verdicts read
	assert.ok(live(String(filteredRosterRoute), /for \(const row of filteredRosterVerdict\(r\)\) await t\.check\(/), 'the filtered roster route judges with its verdict');
	assert.ok(live(String(filteredRosterRoute), /for \(const want of \[1, 0\]\)/), 'one row, then none');
	assert.ok(live(String(focusedEndRoute), /await t\.page\.mouse\.wheel\(0, A152_FOCUSED\.notch\);\n\t*if \(delay\) await t\.page\.waitForTimeout\(delay\);\n\t*await t\.page\.keyboard\.press\('End'\);/), 'the focused route: a trusted wheel, then End after its delay');
	assert.ok(live(String(reverseAfterEndRoute), /await t\.page\.keyboard\.press\('End'\);\n\t*const arrived = await f\.waitForFunction\(/), 'the reverse route waits for the bottom after End');
	assert.ok(live(String(reverseAfterEndRoute), /await t\.page\.mouse\.wheel\(0, -dist\);/), 'then a trusted wheel up');
	assert.ok(live(String(reverseAfterEndRoute), /for \(const row of reverseVerdict\(runs\)\) await t\.check\(/), 'the reverse route judges with its verdict');
	assert.ok(live(String(chapterLifetimeRoute), /HeapProfiler\.collectGarbage/) && live(String(chapterLifetimeRoute), /new WeakRef\(b\)/), 'the lifetime route holds each body weakly and collects before counting');
	assert.ok(live(String(chapterLifetimeRoute), /for \(const row of lifetimeVerdict\(r\)\) await t\.check\(/), 'the lifetime route judges with its verdict');
	console.log('PASS A152 rows: a filtered roster keeps the wheel, a focused roster keeps End during a document wheel, a wheel up as End lands holds, replaced chapters are released; live on both surfaces');
}

/* INTEG4 fix 2 (R153): the shared owner rule, run as written on stand-ins, and read by both key listeners */
{
	const fs = await import('node:fs');
	const prod = fs.readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/46-first-screen.js', import.meta.url), 'utf8');
	const code = prod.replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
	const cut = (from, to) => { const a = code.indexOf(from); assert.ok(a >= 0, `found: ${from}`); const b = code.indexOf(to, a); assert.ok(b > a, `found the end of: ${from}`); return code.slice(a, b + to.length); };
	const src = [cut('const O55FS_EDGE_TEXT', ';\n'), cut('const O55FS_MAC', ';\n'), cut('const O55FS_EDGE_OWN', ';\n'), cut('const o55fsCarried', ';'), cut('let o55fsPressed', ';'), cut("window.addEventListener('pointerdown', e => { if (e.isTrusted) o55fsPressed", 'passive: true });\n'),
		cut('function o55fsKeyOwner(e, sc, dir, own) {', '\n}\n'), cut('function o55fsEdgeOwner(e, sc, end) {', '\n}\n'), cut('function o55fsInnerTakes(', '\n}\n'),
		'return { OWN: O55FS_EDGE_OWN, TEXT: O55FS_EDGE_TEXT, owner: o55fsEdgeOwner };'].join('\n');
	assert.ok(cut('const O55FS_EDGE_OWN', ';\n').includes('input[type="range"]'), 'R153 L2: a native range slider owns End / Home');
	let S = null;
	class Node { constructor(o) { Object.assign(this, { parentElement: null, scrollTop: 0, scrollHeight: 50, clientHeight: 50, style: { overflowY: 'visible', overscrollBehaviorY: 'auto' }, isConnected: true, kinds: [] }, o); } }
	class Element extends Node {
		constructor(o) { super({ nodeType: 1, ...o }); }
		matches(sel) { return (sel === S.TEXT && this.kinds.includes('text')) || (sel === S.OWN && this.kinds.includes('own')); }
		closest(sel) { for (let n = this; n; n = n.parentElement) if (n.matches && n.matches(sel)) return n; return null; }
	}
	const make = (platform = 'Win32') => {
		const sc = new Element({ id: 'settings-document', scrollHeight: 20000, clientHeight: 900 });
		sc.contains = (n) => { for (let x = n; x; x = x.parentElement) if (x === sc) return true; return false; };
		const body = new Element({}), documentElement = new Element({}), W = {};
		S = new Function('window', 'document', 'navigator', 'getComputedStyle', 'Node', 'Element', src)({ addEventListener: (type, fn) => { W[type] = fn; } }, { body, documentElement }, { platform }, (n) => n.style, Node, Element);
		/* every press goes through the page's own listener (INTEG4 fix 3): a node handed straight to the owner hid the press
		   the real page never recorded */
		S.press = (n, o = {}) => W.pointerdown({ target: n, isTrusted: true, ...o });
		const roster = new Element({ parentElement: sc, scrollHeight: 900, clientHeight: 413, style: { overflowY: 'auto', overscrollBehaviorY: 'contain' } });
		const key = (o = {}) => ({ key: 'End', target: body, shiftKey: false, altKey: false, ctrlKey: false, metaKey: false, ...o });
		return { sc, body, roster, key };
	};
	{ const { sc, body, roster, key } = make();
		S.press(new Element({ parentElement: roster }));
		assert.equal(S.owner(key(), sc, true), 'other', 'R153 M1: body focus after a press on the roster\'s background: the roster owns End (the note must not arm)');
		S.press(new Element({ parentElement: sc }));
		assert.equal(S.owner(key(), sc, true), 'doc', 'body focus after a press on the document\'s text: the document\'s');
		assert.equal(S.owner(key({ target: new Element({ parentElement: roster }) }), sc, true), 'other', 'A152 M2: a focused roster row owns End');
		assert.equal(S.owner(key({ target: new Element({ parentElement: sc, kinds: ['own'] }) }), sc, true), 'other', 'a widget that owns End / Home keeps it');
		assert.equal(S.owner(key({ target: new Element({ parentElement: sc, kinds: ['text'] }) }), sc, true), 'other', 'a text field keeps it');
		S.press(new Element({ parentElement: body }));
		assert.equal(S.owner(key(), sc, true), 'other', 'a press outside the document: its own scroller');
		S.press(new Element({ parentElement: sc, isConnected: false }));
		assert.equal(S.owner(key(), sc, true), 'unknown', 'a stale press: unknown (the take-over leaves it, the note may complete it)');
		S.press(null);
		assert.equal(S.owner(key(), sc, true), 'unknown', 'no press: unknown');
		S.press(new Element({ parentElement: sc }));
		assert.equal(S.owner(key({ ctrlKey: true }), sc, true), 'doc', 'Ctrl+End off macOS scrolls the document');
		for (const o of [{ metaKey: true }, { shiftKey: true }, { altKey: true }]) assert.equal(S.owner(key(o), sc, true), 'other', `not the document's: ${Object.keys(o)[0]}`); }
	{ const { sc, key } = make('MacIntel');
		S.press(new Element({ parentElement: sc }));
		assert.equal(S.owner(key({ ctrlKey: true }), sc, true), 'other', 'R153 L1: Ctrl+End on macOS does not scroll the document (the note must not arm)');
		assert.equal(S.owner(key({ metaKey: true, key: 'ArrowDown' }), sc, true), 'doc', 'Cmd+Down on macOS is End'); }
	// the note itself, run as written: after a press on the roster's background it is not armed (R153 M1); after a press
	// on the document's text it is (the take-over then replaces it); on macOS Ctrl+End does not arm it (R153 L1)
	{
		const noteSrc = cut("window.addEventListener('keydown', e => {\n  if (e.isTrusted) PLACE.endScroller = null;\n  o55fsEdge = null;", '}, { passive: true });');
		const nsrc = ['let o55fsEdge = null, o55fsEdgeHeld = null, o55fsStepAt = -Infinity, o55fsStepDir = 0, o55fsLandStep = null;', 'const PLACE = { endScroller: null };', cut('const O55FS_STEP_KEYS', ';\n'), cut('const O55FS_EDGE_TEXT', ';\n'), cut('const O55FS_MAC', ';\n'), cut('const O55FS_EDGE_OWN', ';\n'), cut('const o55fsCarried', ';'), cut('let o55fsPressed', ';'),
			cut("window.addEventListener('pointerdown', e => { if (e.isTrusted) o55fsPressed", 'passive: true });\n'),
			cut('function o55fsKeyOwner(e, sc, dir, own) {', '\n}\n'), cut('function o55fsEdgeOwner(e, sc, end) {', '\n}\n'), cut('function o55fsInnerTakes(', '\n}\n'), noteSrc,
			'return { OWN: O55FS_EDGE_OWN, TEXT: O55FS_EDGE_TEXT, edge: () => o55fsEdge };'].join('\n');
		const run = (platform) => {
			const sc = new Element({ id: 'settings-document', scrollHeight: 20000, clientHeight: 900 });
			sc.contains = (n) => { for (let x = n; x; x = x.parentElement) if (x === sc) return true; return false; };
			const body = new Element({}); let L = null, P = null;
			S = new Function('root', 'window', 'document', 'navigator', 'getComputedStyle', 'Node', 'Element', 'o55fsCold', 'o55fsUnlaid', 'o55fsInteractive', 'o55fsEdgeScroll', 'requestAnimationFrame', 'performance', nsrc)(
				{ querySelector: (q) => q === '#settings-document' ? sc : null }, { addEventListener: (type, fn) => { if (type === 'keydown') L = fn; else if (type === 'pointerdown') P = fn; } }, { body, documentElement: new Element({}) }, { platform }, (n) => n.style, Node, Element, () => true, () => false, () => true, () => {}, () => 0, { now: () => 0 });
			S.press = (n, o = {}) => P({ target: n, isTrusted: true, ...o });
			const roster = new Element({ parentElement: sc, scrollHeight: 900, clientHeight: 413, style: { overflowY: 'auto', overscrollBehaviorY: 'contain' } });
			const key = (o = {}) => { L({ key: 'End', target: body, shiftKey: false, altKey: false, ctrlKey: false, metaKey: false, defaultPrevented: false, ...o }); return S.edge(); };
			return { sc, roster, key };
		};
		{ const { sc, roster, key } = run('Win32');
			S.press(new Element({ parentElement: roster }));
			assert.equal(key(), null, 'R153 M1: after a press on the roster background (focus on the body) the note is not armed, so a pending wheel is never landed as End');
			assert.equal(key({ target: new Element({ parentElement: roster }) }), null, 'A152 M2: nor with a roster row focused');
			/* INTEG4 fix 4 (R155 M1): the chapter card and the Details close button are removed by their own click, so the
			   pressed node is disconnected and the owner reads 'unknown'; the note must not arm on it either */
			const gone = new Element({ parentElement: sc, isConnected: false });
			S.press(gone);
			assert.equal(key(), null, 'R155 M1: a press the page removed on its click (a Settings Home chapter card, a Details close) is not the document\'s: the note stays unarmed, as the take-over already did');
			S.press(new Element({ parentElement: sc }));
			assert.ok(key(), 'after a press on the document\'s text the note is armed (the browser scrolls the document)');
			assert.ok(key({ ctrlKey: true }), 'Ctrl+End off macOS arms it too'); }
		{ const { sc, key } = run('MacIntel');
			S.press(new Element({ parentElement: sc }));
			assert.equal(key({ ctrlKey: true }), null, 'R153 L1: on macOS Ctrl+End does not arm the note');
			assert.ok(key(), 'plain End does'); }
	}
	console.log('PASS R153: one owner rule for the take-over and the note: a pressed roster background, a focused roster row, widgets, text fields, outside presses, a press the page removed and macOS Ctrl are not the document\'s');
}

/* INTEG4 fix 3 (R154 M1) and fix 4 (R155 M1): the two verdicts and the three rows R155 found unjoined. R155 L1: this
   selftest never imported or tested headerEndVerdict and never pinned the R154 app-header row as a live test on both
   surfaces. Fix 4 adds the Settings Home chapter-card row and the Details-close row; both are judged by the document's
   movement against the wheel's 120 px, so a revert of 46-first-screen.js:412 is caught by behaviour (the wheel's move
   landed as End's: 19,179 px normal, 19,214 sandbox, 5,235 in AI & Providers), not only by the source pin. */
{
	const hd = (o = {}) => ({
		presses: [{ trusted: true, inDoc: true, shell: false, tag: 'P' }, { trusted: true, inDoc: false, shell: true, tag: 'DIV' }],
		before: { body: true, top: 0, cold: 7, room: 900 }, key: { trusted: true, prevented: false, focus: 'BODY' }, after: { top: 0, room: 900 }, ...o,
	});
	const hdOk = (r) => headerEndVerdict([r]).map((x) => x.ok);
	assert.deepEqual(hdOk(hd()), [true, true], 'R154: a text press, then an app-header press, End left uncancelled and the document still, passes');
	assert.equal(hdOk(hd({ key: { trusted: true, prevented: true, focus: 'BODY' } }))[1], false, 'R154 M1: End cancelled (the pressed paragraph kept as its scroller) fails');
	assert.equal(hdOk(hd({ after: { top: 19179, room: 0 } }))[1], false, 'and the document 19,179 px down fails');
	assert.equal(hdOk(hd({ before: { body: false, top: 0, cold: 7, room: 900 } }))[0], false, 'a trial not from body focus is not judgeable');
	assert.equal(hdOk(hd({ presses: [hd().presses[0]] }))[0], false, 'both presses are needed (text, then the app header)');
	assert.equal(hdOk(hd({ presses: [{ trusted: false, inDoc: true, shell: false, tag: 'P' }, hd().presses[1]] }))[0], false, 'a synthetic press is not one');
	assert.equal(headerEndVerdict([])[0].ok, false, 'no trial is not judgeable');
	assert.ok(R154_HEADER.trials >= 3, `R154: at least three trials (${R154_HEADER.trials})`);
	// fix 4: a Settings Home chapter card (or a Details side sheet's Close) removes the pressed node on its own click
	const card = (o = {}) => ({
		domain: 'code', delay: 0, mode: 'card', pressedGone: true, focusBody: true, cold: 7, room: 19059, beforeTop: 0,
		wheel: { at: 100, trusted: true, inDoc: true, focus: 'BODY' }, key: { at: 100, trusted: true, inDoc: false, focus: 'BODY' }, afterTop: R155_CARD.notch, ...o,
	});
	const cOk = (list, mode = 'card') => chapterCardEndVerdict(list, mode).map((x) => x.ok);
	assert.deepEqual(cOk([card(), card({ domain: 'ai' }), card({ delay: 4 })]), [true, true], 'R155: every trial kept the wheel\'s 120 px, so the row passes');
	assert.deepEqual(cOk([card({ mode: 'details', wheel: { at: 100, trusted: true, inDoc: true, focus: 'BODY' } })], 'details'), [true, true], 'the Details-close mode passes the same way');
	assert.equal(cOk([card({ afterTop: 19179 })])[1], false, 'R155 M1: the document flung to the bottom (19,179 px) fails this row: the wheel\'s move was landed as End\'s');
	assert.equal(cOk([card({ afterTop: 19214 })])[1], false, 'the sandbox\'s 19,214 px fails too');
	assert.equal(cOk([card({ domain: 'ai', afterTop: 5235 })])[1], false, 'and AI & Providers\' 5,235 px');
	assert.equal(cOk([card({ afterTop: 0 })])[1], false, 'a document that did not move at all fails (End took the wheel\'s place)');
	assert.equal(cOk([card({ afterTop: R155_CARD.notch + 40 })])[1], false, 'a move past the wheel\'s distance by more than 5 px fails');
	assert.equal(cOk([card({ pressedGone: false })])[0], false, 'the pressed node must be gone: otherwise the sequence never reached the unknown owner');
	assert.equal(cOk([card({ focusBody: false })])[0], false, 'focus must have fallen to the body');
	assert.equal(cOk([card({ cold: 0 })])[0], false, 'unmounted pages ahead are needed (the note\'s own condition)');
	assert.equal(cOk([card({ wheel: { at: 100, trusted: true, inDoc: false, focus: 'BODY' } })])[0], false, 'the wheel must be over the document');
	assert.equal(cOk([card({ wheel: { at: 100, trusted: false, inDoc: true, focus: 'BODY' } })])[0], false, 'and trusted');
	assert.equal(cOk([card({ key: null })])[0], false, 'End is needed');
	assert.equal(cOk([card({ key: { at: 5000, trusted: true, inDoc: false, focus: 'BODY' } })])[0], false, 'End must follow the wheel within a second');
	assert.ok(R155_CARD.card.length >= 6 && R155_CARD.details.length >= 3, `fix 4: at least six card trials and three Details-close trials (${R155_CARD.card.length}/${R155_CARD.details.length})`);
	assert.ok(R155_CARD.card.some(([, d]) => d === 0) && R155_CARD.card.some(([, d]) => d > 0), 'both an immediate End and one a few ms after the wheel');
	// live on both surfaces: the R154 app-header row (R155 L1) and fix 4's two rows
	for (const surface of ['normal', 'sandbox']) {
		const header = `R93 #4 End after a press in the app header outside Settings leaves the document still (${surface})`;
		assert.equal(typeof tests[header], 'function', `R155 L1: the R154 app-header row is a live test on the ${surface} surface`);
		assert.ok(live(String(tests[header]), /headerEndRoute\(t, surface\)/), 'the app-header row runs headerEndRoute');
		const cards = `R93 #4 End after a Settings Home chapter card during a document wheel leaves the document at the wheel's distance (${surface})`;
		const details = `R93 #4 End after closing a setting's Details sheet during a document wheel leaves the document at the wheel's distance (${surface})`;
		assert.equal(typeof tests[cards], 'function', `fix 4: the chapter-card row is a live test on the ${surface} surface`);
		assert.ok(live(String(tests[cards]), /chapterCardEndRoute\(t, surface\)/), 'the chapter-card row runs chapterCardEndRoute');
		assert.equal(typeof tests[details], 'function', `fix 4: the Details-close row is a live test on the ${surface} surface`);
		assert.ok(live(String(tests[details]), /chapterCardEndRoute\(t, surface, 'details'\)/), 'the Details-close row runs chapterCardEndRoute in its details mode');
	}
	// the route's real sequence, as written: the card (or the side sheet's Close) clicked, a trusted wheel, then End
	const route = String(chapterCardEndRoute);
	assert.ok(route.includes('.side-link[data-action="home"]') && route.includes('.domain-card[data-domain="') && route.includes('__pscCardGone = el'), 'the card mode returns to Settings Home, holds the card it is about to click and clicks it');
	assert.ok(route.includes('.o55-about') && route.includes('button[data-action="close-details"]') && route.includes('__pscCardGone = btn'), 'the details mode opens a setting\'s About side sheet, holds its Close button and clicks it');
	assert.ok(route.includes('__pscCardGone?.isConnected') && route.includes('document.activeElement === document.body'), 'and records that the clicked node is gone with focus on the body (the unknown owner)');
	assert.ok(live(route, /await t\.page\.mouse\.wheel\(0, R155_CARD\.notch\);\n\t*if \(delay\) await t\.page\.waitForTimeout\(delay\);\n\t*await t\.page\.keyboard\.press\(/) && route.includes("keyboard.press('End')"), 'a trusted wheel of the notch, then End after its delay');
	assert.ok(live(route, /for \(const row of chapterCardEndVerdict\(runs, mode\)\) await t\.check\(/), 'and it judges with its mode');
	assert.ok(live(route, /window\.__pscCard\.close\(\)/) && route.includes('afterTop: Math.round(d.scrollTop)'), 'the reading is taken after the key, from the document itself');
	console.log('PASS R154/R155 rows: the app-header verdict, and the Settings Home chapter card and Details-close rows that keep only the wheel\'s distance (a round trip to the top or the bottom fails as R155 M1 did), live on both surfaces');
}

/* PM7KIT-R92P1-SCALE-COORDS: the opening's clip box is read in the body's own CSS pixels and the rows as viewport
   rects, so the box is converted into the rows' pixels before either is compared. The samples below are the numbers
   the row itself printed: the unchanged page at 120% (where the direct comparison flagged two rows that fit), and the
   review's 460 px cap control at 100% and at 80% (where it passed 63 px of clipping). */
{
	const big = [
		{ id: 'setting-general.interaction.scope-labels', top: 660.59375, bottom: 786.96875 },
		{ id: 'setting-general.interaction.rediscoverability', top: 786.96875, bottom: 893.46875 },
	];
	// unchanged page at 120%: a 751.38 px body drawn 901.65625 px tall
	assert.equal(clippedRows(big, 751.38).map((r) => r.id).join(), 'setting-general.interaction.scope-labels,setting-general.interaction.rediscoverability', 'the direct comparison flagged both rows that fit');
	assert.equal(clippedRows(big, 751.38 * 1.2).length, 0, 'both are inside the same box in their own pixels: 893.47 px down a 901.66 px box');
	// the 460 px cap at 100%: the same two rows, and both really are past it
	const capped = [
		{ id: 'setting-general.interaction.scope-labels', top: 403.3125, bottom: 478.640625 },
		{ id: 'setting-general.interaction.rediscoverability', top: 478.640625, bottom: 537.578125 },
	];
	assert.equal(clippedRows(capped, 460).length, 2, 'the control still fails on the two rows the 100% run named');
	assert.equal(clippedRows(capped, 460 * 1).length, 2, 'a scale of 1 changes nothing');
	// the same cap with the page drawn at 80%: a 368 px box with the same 63.33 px of rows past it
	const shrunk = capped.map((r) => ({ id: r.id, top: r.top * 0.8, bottom: r.bottom * 0.8 }));
	assert.equal(clippedRows(shrunk, 460).length, 0, 'the direct comparison passed 63.33 px of clipping at 80%');
	assert.equal(clippedRows(shrunk, 460 * 0.8).length, 2, 'the box in the rows\' own pixels catches both, 63.33 px past 368');
	// the conversion itself: a CSS-px box times the body's scale, 1 for a scale it cannot read
	assert.equal(clipEndInRects(751.38, 1.2), 751.38 * 1.2, 'the 120% body: 751.38 px drawn 901.66 px tall');
	assert.equal(clipEndInRects(460, 0.8), 368, 'the 460 px cap drawn at 80%: a 368 px box');
	assert.equal(clipEndInRects(460, 1), 460, 'and a scale of 1 leaves it alone');
	assert.equal(clipEndInRects(460, NaN), 460, 'an unread scale is 1, never NaN');
	assert.equal(clipEndInRects(460, 0), 460, 'and so is a zero');
	/* PM7KIT-R92P1-SCALE-COORDS nit: the body's scale is a ratio of two reads, so at 100% it is 1.0000002 and a
	   `scale === 1` test printed "app scale 1" on every unchanged cell. Nothing is judged on it. */
	assert.equal(scaleNote(1.0000002), '', 'the ratio a 100% page reads says nothing');
	assert.equal(scaleNote(1), '', 'and neither does an exact 1');
	assert.equal(scaleNote(undefined), '', 'nor a scale the page did not read');
	for (const invalid of [null, 0, -1, NaN, Infinity, '1.2']) assert.equal(scaleNote(invalid), '');
	assert.equal(scaleNote(1.2), 'app scale 1.2', 'a UI Scale of 120% is named');
	assert.equal(scaleNote(0.8), 'app scale 0.8', 'and 80% too');
	assert.equal(scaleNote(1.0005), '', 'and a scale within a thousandth of 1 is not a UI Scale');
	console.log('PASS R92 P1 clipping: the opening\'s clip box and its rows are compared in one coordinate system at 80%, 100% and 120%');
}

{
	const view = (d) => ({ top: 3357, rows: { a: 298 + d, b: 346 + d, c: 394 + d }, above: 1, inView: 0 });
	const still = { ch: 'general', mult: 3.5, pending: 3, s0: view(0), s1: view(2), s2: view(2), frames: [view(0), view(1), view(2)] };
	const flash = { ...still, frames: [view(0), view(-102), view(2)] };
	const late = { ...still, s1: view(-19), s2: view(-19), frames: [view(0), view(-19)] };
	const blind = { ...still, frames: [] };
	const verdict = (c) => jumpStillVerdict([c], 'basic-dark normal')[0];
	assert.equal(verdict(still).ok, true, 'rows within the tolerance in every painted frame hold');
	assert.equal(verdict(flash).ok, false, 'a frame painted 102 px off fails even when the view is back by 150 ms');
	assert.match(verdict(flash).detail, /frame 2 moved/, 'and names the painted frame');
	assert.equal(verdict(late).ok, false, 'a shift that stays fails');
	assert.equal(verdict(blind).ok, false, 'no painted frame sampled after the jump frame is not a pass');
	assert.equal(jumpStillWorst(view(0), [view(-3), view(-102), view(5)]).at, 1, 'the worst painted frame is the one reported');
	console.log('PASS FO-265 jump still: every painted frame after the jump frame is judged, not only the samples at 150 ms and after settling');
}
{
	const X = (name, ts, dur, args = {}, tid = 1) => ({ ph: 'X', pid: 1, tid, name, ts, dur, args });
	const ev = (type, ts, dur) => X('EventDispatch', ts, dur, { data: { type } });
	const ult = (ts, dur, n, tid = 1) => X('UpdateLayoutTree', ts, dur, { elementCount: n }, tid);
	const fn = (ts, dur, line) => X('FunctionCall', ts, dur, { data: { functionName: '', lineNumber: line } });
	const paint = X('Paint', 41000, 500);
	const base = [ev('wheel', 0, 500), ev('scroll', 10000, 20000), fn(10100, 19000, 7), ult(10200, 800, 90)];
	const one = jumpRecalcs([...base, ult(31000, 9000, 700), paint]);
	assert.equal(one.scroll.recalcs, 1, 'the read pass is the scroll event\'s one recalculation');
	assert.equal(one.recalcs.length, 2, 'and the frame\'s own step is the second');
	assert.equal(one.forced, 1, 'only the read pass was asked for by script');
	const pre = { wheel: true, pendingAtWheel: true, handler: 18, built: 24, above: 1, inView: 21, below: 2, aboveIds: { 'editor-terminal-look': 1 } };
	const v = (c, d = pre) => jumpRecalcVerdict(c, d, 'basic-dark normal');
	assert.deepEqual(v(one).map((r) => r.ok), [true, true], 'one read pass and the frame\'s own step, one row above the view: passes');
	const loop = jumpRecalcs([...base, ult(12000, 3000, 1235), ult(16000, 500, 18), ult(31000, 900, 8), paint]);
	assert.equal(v(loop)[0].ok, false, 'three recalculations inside the scroll event fail');
	assert.match(v(loop)[0].detail, /3 in the scroll event, 4 from it to the paint/);
	const later = jumpRecalcs([...base, fn(31000, 3000, 9), ult(31100, 2000, 700), fn(35000, 2000, 11), ult(35100, 1000, 80), ult(38000, 500, 5), paint]);
	assert.equal(later.scroll.recalcs, 1, 'recalculations in later callbacks are outside the scroll event');
	assert.equal(v(later)[0].ok, false, 'four up to the paint fail even when the scroll event recalculated once');
	assert.match(v(later)[0].detail, /forced by FunctionCall@9 at 21\.1 ms/, 'and each names the script that asked for it');
	const after = jumpRecalcs([...base, ult(31000, 900, 700), paint, ult(50000, 900, 70), ult(52000, 900, 70), ult(54000, 900, 70)]);
	assert.equal(v(after)[0].ok, true, 'recalculations after the jump frame\'s paint belong to later frames');
	const other = jumpRecalcs([...base, ult(31000, 900, 700), paint, ult(12000, 500, 5, 2), ult(13000, 500, 5, 2)]);
	assert.equal(other.recalcs.length, 2, 'another thread\'s recalculations are not the page\'s');
	assert.equal(v(jumpRecalcs([...base, ult(31000, 900, 700)]))[0].ok, false, 'a trace without the jump frame\'s paint is not a pass');
	assert.equal(v(jumpRecalcs([ev('wheel', 0, 500)]))[0].ok, false, 'a wheel with no scroll event after it is not a pass');
	assert.equal(jumpRecalcs([ev('scroll', 10, 5)]), null, 'no wheel in the trace: nothing to judge');
	assert.equal(v(one, { ...pre, pendingAtWheel: false })[0].ok, false, 'a jump onto rows already filled tests nothing');
	const tall = { ...pre, built: 55, above: 38, inView: 17, below: 0, aboveIds: { 'editor-terminal-look': 38 } };
	assert.equal(v(one, tall)[1].ok, false, '38 rows built above the view fail');
	assert.match(v(one, tall)[1].detail, /38 above the view \(editor-terminal-look 38\)/);
	assert.equal(v(one, { ...pre, built: 0, above: 0 })[1].ok, false, 'a jump that built no rows did not fill');
	console.log('PASS FO-265 C2 jump recalculations: the scroll event and the jump frame up to its paint are counted from the trace, and rows built above the view are counted');
}
{
	const saved = { window: globalThis.window, document: globalThis.document };
	const page = ({ admission = true } = {}) => {
		const heard = { wheel: [], scroll: [] }, asked = [], ends = [], rows = [];
		const row = (section, top) => ({ isConnected: true, getBoundingClientRect: () => ({ top, bottom: top + 48 }), closest: () => ({ dataset: { sectionId: section } }) });
		const sc = { id: 'settings-document', querySelectorAll: () => [...rows], getBoundingClientRect: () => ({ top: 100, bottom: 1000 }), addEventListener: (type, f) => ends.push(f) };
		const target = { getBoundingClientRect: () => ({ top: 3000, height: 1200 }), querySelector: () => ({}) };
		const root = { querySelector: (q) => (q === '#settings-document' ? sc : target) };
		const build = (section, count, top = -900) => { for (let i = 0; i < count; i++) rows.push(row(section, top)); };
		build('editor-files', 5, 200);
		globalThis.window = { addEventListener: (type, f) => heard[type].push(f), removeEventListener: () => {}, PM_BUSY: admission ? { idle: (step, wait) => { asked.push([step, wait]); return { cancel() {} }; } } : undefined };
		globalThis.document = { getElementById: () => root, querySelector: () => sc, querySelectorAll: () => [...rows] };
		const idle = () => { const [step] = asked.shift(); step({ didTimeout: false }); };
		const jump = ({ before = () => {}, onWheel = () => {}, between = () => {}, onScroll = () => {} } = {}) => {
			before();
			jumpRecalcRecorder(); between('snapshot');
			heard.wheel.forEach((f) => f({ isTrusted: true })); onWheel(); between('wheel');
			heard.scroll.forEach((f) => f({ target: sc })); onScroll(); build('editor-terminal-look', 20, 300); ends.forEach((f) => f());
			return jumpRecalcBuilt();
		};
		return { build, idle, jump, asked, ask: (step) => globalThis.window.PM_BUSY.idle(step, 1000) };
	};
	const traced = { scroll: { ms: 16, recalcs: 1 }, painted: true, frameMs: 42, recalcs: [], forced: 0, elements: 0 };
	const judged = (dom) => jumpRecalcVerdict(traced, dom, 'basic-dark normal')[1];
	const fill = (p, more = () => {}) => { const slice = () => { p.build('editor-terminal', 5); more(slice); }; return slice; };
	const at = (when, act) => (now) => { if (now === when) act(); };
	const waiting = (step, options) => { const p = page(options); jumpRecalcBackground(); const slice = step(p); p.ask(slice); return { p, slice }; };
	try {
		for (const when of ['snapshot', 'wheel']) {
			const { p } = waiting((q) => fill(q)), dom = p.jump({ between: at(when, p.idle) });
			assert.deepEqual([dom.built, dom.above, dom.inView, dom.background], [20, 0, 20, 5], `rows of the background fill's own idle step after the ${when} are not the jump's`);
			assert.equal(judged(dom).ok, true); assert.match(judged(dom).detail, /5 rows the background fill built in its own idle step taken out/);
		}
		{
			const { p } = waiting((q) => fill(q, (slice) => { if (q.asked.length < 1) q.ask(slice); })), dom = p.jump({ between: at('wheel', () => { p.idle(); p.idle(); }) });
			assert.deepEqual([dom.above, dom.background], [0, 10], 'a step the background fill asked for itself after the wheel stays its own');
		}
		{
			const { p } = waiting((q) => fill(q)), dom = p.jump({ onWheel: () => p.build('editor-terminal', 5) });
			assert.deepEqual([dom.above, dom.background], [5, 0], 'rows a wheel handler builds before anything scrolls are the jump\'s'); assert.equal(judged(dom).ok, false);
		}
		{
			const { p, slice } = waiting((q) => fill(q)), dom = p.jump({ onScroll: () => slice() });
			assert.deepEqual([dom.above, dom.background], [5, 0], 'a jump that runs the background fill at once built its rows'); assert.equal(judged(dom).ok, false);
		}
		{
			const { p, slice } = waiting((q) => fill(q)), dom = p.jump({ onWheel: () => p.ask(slice), between: (now) => p.idle(now) });
			assert.deepEqual([dom.above, dom.background], [5, 5], 'and so did one that asks for the background fill\'s next idle step'); assert.equal(judged(dom).ok, false);
		}
		{
			const { p } = waiting((q) => { const step = () => q.build('editor-terminal', 5); return step; }), dom = p.jump({ between: at('wheel', p.idle) });
			assert.deepEqual([dom.above, dom.background], [5, 0], 'another idle job is not the background fill'); assert.equal(judged(dom).ok, false);
		}
		{
			const p = page({ admission: false }); jumpRecalcBackground();
			const dom = p.jump({ between: at('wheel', () => p.build('editor-terminal', 5)) });
			assert.deepEqual([dom.above, dom.background], [5, 0], 'without the page\'s admission for idle work nothing is taken out');
		}
		{
			const { p } = waiting((q) => fill(q)), first = globalThis.window.PM_BUSY.idle;
			p.jump({ between: at('wheel', p.idle) }); jumpRecalcBackground();
			assert.equal(globalThis.window.PM_BUSY.idle, first, 'a second look listens once');
			p.ask(fill(p)); const dom = p.jump({ between: at('wheel', p.idle) });
			assert.deepEqual([dom.above, dom.background], [0, 5], 'and counts its own rows only');
		}
		{
			const tabs = (...list) => { globalThis.window = { PMW: { state: { layout: { tabs: Object.fromEntries(list.map((tab, i) => [i, tab])) } } } }; return homeTerminalsQuiet(); };
			assert.equal(tabs({ kind: 'terminal', busy: true }, { kind: 'terminal', busy: false }), false, 'a terminal that runs a command is waited for');
			assert.equal(tabs({ kind: 'terminal', busy: false }, { kind: 'browser', busy: true }), true, 'a page that loads in another panel is no command');
			globalThis.window = {}; assert.equal(homeTerminalsQuiet(), false, 'a page without a Home layout is not quiet');
		}
	} finally { for (const [name, was] of Object.entries(saved)) if (was === undefined) delete globalThis[name]; else globalThis[name] = was; }
	const drawn = readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/46-first-screen.js', import.meta.url), 'utf8');
	assert.match(drawn, /const slice = dl => \{/, 'the background fill\'s idle step carries the name the check knows it by');
	assert.match(drawn, /PM_BUSY\.idle\(slice, 1000\)/, 'and asks through the page\'s admission for idle work');
	console.log('PASS FO-265 C2 rows above the view: only what the background fill builds in its own idle step is taken out; rows of a wheel handler, of the jump and of a fill the jump asks for stay the jump\'s; no Home terminal runs a command meanwhile');
}
{
	const read = (name) => readFileSync(new URL(`../../../onboarding/opus-5.5/src/settings/kit.d/${name}`, import.meta.url), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
	const code = read('46-first-screen.js'), owner = read('08-heights.js');
	const cut = (from, to = '\n}\n', file = code) => { const a = file.indexOf(from); assert.ok(a >= 0, `found: ${from}`); return file.slice(a, file.indexOf(to, a) + to.length); };
	const src = [cut('const o55fsRows = ', '\n'), cut('const o55fsHeld = ', '\n'), cut('const o55fsRowsTo = ', '\n};\n'), cut('const o55fsRowsLeft = ', '\n'), cut('const o55fsHasRows = ', '\n'), cut('const o55fsHeadInView = ', '\n'), cut('const o55fsRowsEnd = ', '\n'), cut('const o55fsInView = ', '\n'), cut('const o55fsOpen = ', '\n'),
		cut('const o55fsBare = ', '\n'), cut('const o55fsBareIn = ', '\n'), cut('const o55fsHiddenBlocks = ', '\n'), cut('function o55fsJumpPlan('), cut('function o55fsDraw('), cut('const o55fsJumpFill = ', '\n'), cut('function o55fsJumpMissed('), cut('HEIGHTS.rowAt = ', '\n};\n', owner),
		'return { plan: o55fsJumpPlan, fill: o55fsJumpFill, missed: o55fsJumpMissed };'].join('\n');
	const VIEW = { top: 100, bottom: 1000 }, HEAD = 40, MIXED = [48, 70, 129];
	const sizes = (n, kinds = MIXED) => Array.from({ length: n }, (_, i) => kinds[i % kinds.length]), tops = (rows) => rows.reduce((at, h) => [...at, at.at(-1) + h], [0]);
	const make = (specs, scroll, zoom = 1) => {
		const log = [], pending = new Map(), measured = new Map();
		const box = (top, height) => ({ top: VIEW.top + (top - scroll) * zoom, bottom: VIEW.top + (top + height - scroll) * zoom, height: height * zoom });
		const read = (name, rect) => { log.push(`read ${name}`); return rect; };
		const write = (name) => { log.push(`write ${name}`); };
		let y = 0;
		const secs = specs.map((spec) => {
			const top = y, at = tops(spec.rows), height = HEAD + at.at(-1), section = { settings: Array(spec.rows.length).fill(0) };
			y += height;
			if (!spec.unknown) measured.set(section, { height, inner: height, list: at.at(-1), listTop: HEAD, rows: at });
			const list = { getBoundingClientRect: () => read(`${spec.id} list`, box(top + HEAD, at.at(-1))), closest: () => null, isConnected: true };
			const sec = { dataset: { sectionId: spec.id }, isConnected: true, style: {}, firstElementChild: { checkVisibility: ({ contentVisibilityAuto }) => { assert.ok(!spec.folded, 'a section in a closed disclosure is not asked about'); return !(contentVisibilityAuto && spec.skipped); } }, closest: () => spec.folded || null, querySelector: () => list, querySelectorAll: () => spec.pending && !spec.rest ? [list] : [], getBoundingClientRect: () => read(spec.id, box(top, height)) };
			if (spec.rest) {
				const { from, shown } = spec.rest, last = from + shown - 1;
				list.lastElementChild = { getBoundingClientRect: () => read(`${spec.id} last row`, box(top + HEAD + at[last], spec.rows[last])) };
				spec.entry = { list, nodes: Array.from({ length: spec.rows.length - from - shown }, () => ({ nodeType: 1 })), head: from ? { spacer: { isConnected: true, getBoundingClientRect: () => read(`${spec.id} spacer`, box(top + HEAD, at[from])) }, nodes: [] } : null };
			}
			if (spec.pending || spec.rest) pending.set(spec.id, { section, rest: spec.entry || null });
			return sec;
		});
		const sc = { contains: () => true, getBoundingClientRect: () => read('view', { ...VIEW, height: 900 }), querySelectorAll: (sel) => ['[data-section-id]', '.settings-section'].includes(sel) ? secs : [] };
		const api = new Function('O55FS_ATTR', 'HEIGHTS', 'o55pZoom', 'o55fs', 'o55fsFill', 'o55fsAddRows', 'o55fsShowNow', 'o55fsShowFor', 'o55fsRevealBlocks', src)(
			'data-o55-fill', { section: (section) => measured.get(section) || null }, () => zoom, { pending },
			(id, span) => write(`fill ${id} ${span ? `${span.from}-${span.to}` : 'all'}`), (id, r, n) => write(`add ${id} ${n}`), (s) => write(`show ${s.dataset.sectionId}`), () => {}, () => {});
		return { sc, log, ...api };
	};
	const run = (specs, scroll, zoom) => { const m = make(specs, scroll, zoom); m.fill(m.sc); const first = m.log.findIndex((l) => l.startsWith('write')); return { ...m, reads: m.log.slice(0, first < 0 ? undefined : first), writes: m.log.filter((l) => l.startsWith('write')).map((l) => l.slice(6)), late: first < 0 ? [] : m.log.slice(first).filter((l) => l.startsWith('read')) }; };
	const long = [{ id: 'a', rows: sizes(10) }, { id: 'b', rows: sizes(60), pending: true }, { id: 'c', rows: sizes(10), pending: true }, { id: 'd', rows: sizes(40), pending: true, skipped: true }];
	const at = tops(long[1].rows), listTop = HEAD + tops(long[0].rows).at(-1) + HEAD, tall = { top: 0, foot: 0, both: 0 };
	const span = (r) => r.writes.find((w) => w.startsWith('fill b')).match(/ (\d+)-(\d+)$/).slice(1).map(Number);
	for (const zoom of [1, 0.8, 1.25]) for (let i = 0; i < 60; i++) for (const into of [at[i], at[i] + 1, at[i + 1] - 1]) {
		const r = run(long, listTop + into, zoom), [from, to] = span(r), foot = into + 900 / zoom, where = `${into} px into a list of 48, 70 and 129 px rows at ${zoom * 100}%`;
		assert.deepEqual(r.late, [], `${where}: the jump reads nothing after its first write`);
		assert.ok(from <= i && from >= i - 2, `${where}: the rows start at the one crossing the view's top, or at most two above it (row ${from}, crossing ${i})`);
		assert.ok(at[to] >= Math.min(foot, at[60]), `${where}: they reach the view's foot at their real heights (${at[to]} of ${foot} px)`);
		assert.ok(at[to - 2] < foot, `${where}: with at most one row beyond it (rows ${from}-${to})`);
		const high = { top: long[1].rows[i] === 129, foot: foot < at[60] && long[1].rows[at.findLastIndex((y) => y <= foot)] === 129 };
		tall.top += high.top; tall.foot += high.foot; tall.both += high.top && high.foot;
	}
	assert.ok(tall.top && tall.foot && tall.both, `a 129 px row crossed the view's top (${tall.top}), its foot (${tall.foot}) and both at once (${tall.both})`);
	const gaps = [{ id: 'a', rows: sizes(10) }, { id: 'b', rows: sizes(60, [48, 0, 0, 129, 0, 70]), pending: true }], open = tops(gaps[1].rows);
	for (const into of [0, 48, 177, 247, 1000, 1999]) {
		const [from, to] = span(run(gaps, listTop + into));
		assert.ok(open[from] <= into && open[Math.min(from + 1, 60)] > into && open[to] >= Math.min(into + 900, open[60]), `${into} px into a list whose rows partly don't apply (0 px): the rows still cover the view (${from}-${to})`);
	}
	assert.deepEqual(run([long[0], { ...long[1], unknown: true }], listTop + 1500).writes, ['fill b 0-60'], 'a list nobody has measured gets all its rows: its length is not guessed');
	const top = run(long, 0);
	assert.deepEqual([top.writes.filter((w) => w.startsWith('fill b'))[0]?.split(' ')[2].split('-')[0], top.late], ['0', []], 'a list whose first row is in the view is filled from it');
	{ const { reads, writes } = run([{ id: 'a', rows: sizes(4) }, { id: 'folded', rows: sizes(5), pending: true, skipped: true, folded: true }], 0); assert.deepEqual([reads.includes('read folded'), writes], [false, []], 'a section in a closed disclosure is neither measured nor drawn by a jump'); }
	assert.equal(run(long, listTop + 1500).writes.some((w) => /^(fill|show) d/.test(w)), false, 'a far skipped section is neither filled nor shown');
	const near = run(long, listTop + at[60]);
	assert.deepEqual([near.writes.includes('fill d 0-1'), near.writes.includes('show d'), near.late], [true, true, []], 'a skipped pending section under a short list is filled to the view\'s foot and shown in the same pass');
	const cutBelow = [{ id: 'a', rows: sizes(10) }, { id: 'b', rows: sizes(60), rest: { from: 20, shown: 22 } }];
	const more = run(cutBelow, listTop + at[32]).writes, added = Number((more[0] || '').split(' ')[2]);
	assert.deepEqual([more.length, more[0]?.split(' ').slice(0, 2).join(' '), at[42 + added] >= at[32] + 900, at[40 + added] < at[32] + 900], [1, 'add b', true, true], 'a list an earlier jump cut short of the new foot gets the rows to that foot, at most one beyond it, and keeps its spacer');
	assert.deepEqual(run(cutBelow, listTop + at[10]).writes, ['fill b all'], 'a landing on that list\'s spacer gets all its rows');
	assert.deepEqual(run(cutBelow, listTop + at[25]).writes, [], 'and none where its rows already pass the foot');
	const missed = (specs, scroll) => { const m = make(specs, scroll); return m.missed(m.sc); };
	const whole = [{ id: 'a', rows: sizes(10) }, { id: 'b', rows: sizes(60), rest: { from: 20, shown: 40 } }];
	assert.deepEqual([missed(cutBelow, listTop + at[21]), missed(cutBelow, listTop + at[32]), missed(cutBelow, listTop + at[10]), missed(whole, listTop + at[55]), missed(long, listTop), missed([{ id: 'a', rows: sizes(40), skipped: true }], 0), missed([{ id: 'a', rows: sizes(40) }], 0)],
		[false, true, true, false, true, true, false], 'the check at the jump frame\'s layout finds rows short of the foot, a spacer, an empty list and a skipped section in the view, and nothing else: not a spacer above it, nor a list whose last row is in');
	const scroll = code.slice(code.indexOf("root.addEventListener('scroll', e => {")), planned = scroll.slice(scroll.indexOf('if (own && o55fsHoldAfterLayout(own)) {'), scroll.indexOf('if (own || jumped) {'));
	assert.match(planned, /^if \(own && o55fsHoldAfterLayout\(own\)\) \{\n    o55fsScrollTops\.set\(sc, sc\.scrollTop\);\n    o55fsJumpFill\(sc\);\n    o55fsFillNearAfterFrame\(sc, own\);\n    return;\n  \}\n  $/, 'only a jump the page owns is planned, and the scroll position is read before its writes; every other jump keeps the in-view passes');
	assert.match(code, /if \(!current\?\.consumed \|\| current\.sc !== target \|\| target !== root\.querySelector\('#settings-document'\)\) return;\n    if \(o55fsJumpMissed\(target\)\) \{ o55fsFillAndShowInView\(target\); o55fsRevealInView\(target\); \}\n    o55fsScrollTops\.set\(target, target\.scrollTop\);\n    o55fsHoldWheelJump\(current\);/, 'at the jump frame\'s layout an owned jump\'s view is checked, any miss is mended, and only then is the reading line held');
	console.log('PASS FO-265 C2 jump plan: a jump the page owns makes every read before its first write, builds at most two rows above the view and at most one beyond its foot at their measured heights, and is checked at its own layout before the hold');
}
{
	const code = readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/46-first-screen.js', import.meta.url), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
	const cut = (from, to = '\n}\n') => { const a = code.indexOf(from); assert.ok(a >= 0, `found: ${from}`); return code.slice(a, code.indexOf(to, a) + to.length); };
	const src = [cut('const o55fsHeld = ', '\n'), cut('const o55fsTake = ', '\n'), cut('const o55fsHasRows = ', '\n'), cut('const o55fsOwnHeight = ', '\n'), cut('const O55FS_HEAD = ', '\n'), cut('function o55fsSpacer('), cut('function o55fsSize('), cut('function o55fsFill('), cut('function o55fsAddRows('),
		'return { size: o55fsSize, fill: o55fsFill, add: o55fsAddRows };'].join('\n');
	const HEAD = 40, ROWS = Array.from({ length: 60 }, (_, i) => [48, 70, 0, 129][i % 4]), TOPS = ROWS.reduce((at, h) => [...at, at.at(-1) + h], [0]), LIST = TOPS.at(-1);
	class Box {
		constructor(row = null) { Object.assign(this, { nodeType: 1, isConnected: true, row, kids: [], up: null, at: new Map(), dataset: {}, classList: { toggle() {}, contains: () => false } });
			this.style = { minHeight: '', height: '', containIntrinsicSize: '', removeProperty: (n) => { if (n === 'min-height') this.style.minHeight = ''; } }; }
		get childNodes() { return this.kids; }
		get firstElementChild() { return this.kids[0] || null; }
		put(at, nodes) { for (const n of nodes) { if (n.up) n.up.kids.splice(n.up.kids.indexOf(n), 1); n.up = this; } this.kids.splice(at, 0, ...nodes); }
		append(...nodes) { this.put(this.kids.length, nodes); }
		prepend(...nodes) { this.put(0, nodes); }
		replaceChildren(...nodes) { this.kids = []; this.put(0, nodes); }
		replaceWith(...nodes) { const up = this.up, at = up.kids.indexOf(this); up.kids.splice(at, 1); this.up = null; up.put(at, nodes); }
		contains(n) { for (let x = n; x; x = x.up) if (x === this) return true; return false; }
		getAttribute(n) { return n === 'style' ? this.style.minHeight : this.at.get(n) ?? null; }
		setAttribute(n, v) { this.at.set(n, String(v)); }
		removeAttribute(n) { this.at.delete(n); }
	}
	const make = (held) => {
		const section = { settings: ROWS }, sec = new Box(), list = new Box(), pending = new Map([['b', { section, workspace: {}, index: 3, rest: null }]]), done = [];
		sec.dataset.sectionId = 'b'; sec.append(list); sec.querySelector = () => list; list.setAttribute('data-o55-fill', 'pending');
		const fresh = () => { const f = new Box(), l = new Box(); l.append(...ROWS.map((_, i) => new Box(i))); f.append(l); f.querySelector = () => l; return f; };
		const document = { createElement: (tag) => tag === 'template' ? { content: { firstElementChild: fresh() } } : new Box() };
		const api = new Function('HEIGHTS', 'O55FS_ATTR', 'o55fs', 'root', 'cssEscape', 'document', 'o55fsKit', 'o55cKeep', 'o55ArmDisclosures', 'o55fsDone', src)(
			{ section: () => typeof held === 'function' ? held() : held, standIn: () => 900 }, 'data-o55-fill', { pending, observer: null }, { querySelector: () => sec }, (id) => id, document, () => '', () => {}, () => {}, () => done.push(1));
		const layout = () => { let y = 0; const places = new Map(); for (const k of list.kids) { if (k.row === null) { y += parseFloat(k.style.height); continue; } places.set(k.row, y); y += ROWS[k.row]; } return { height: Math.max(y, parseFloat(list.style.minHeight) || 0), places }; };
		return { ...api, sec, list, pending, done, layout };
	};
	const held = { height: HEAD + LIST, inner: HEAD + LIST - 2, list: LIST, listTop: HEAD, rows: TOPS };
	for (const [name, steps] of [
		['drawn whole at once', [(m) => m.fill('b')]],
		['drawn for a jump into its middle, then finished', [(m) => m.fill('b', { from: 20, to: 42 }), (m) => m.add('b', m.pending.get('b').rest, 5), (m) => m.fill('b')]],
		['drawn from the middle to its end, then finished', [(m) => m.fill('b', { from: 31, to: 60 }), (m) => m.fill('b')]],
		['drawn from its top, topped up to its end', [(m) => m.fill('b', { from: 0, to: 17 }), (m) => m.add('b', m.pending.get('b').rest, 20), (m) => m.add('b', m.pending.get('b').rest, 40)]],
		['drawn for a jump, topped up to its end, then finished', [(m) => m.fill('b', { from: 9, to: 30 }), (m) => m.add('b', m.pending.get('b').rest, 99), (m) => m.fill('b')]]]) {
		const m = make(held); m.size(m.sec, held);
		assert.deepEqual([m.layout().height, m.sec.style.containIntrinsicSize], [LIST, `${held.inner}px`], `${name}: the waiting list has the height its rows will have`);
		steps.forEach((step, n) => { step(m); const now = m.layout();
			assert.equal(now.height, LIST, `${name}, step ${n + 1}: the list keeps its height, so nothing below it moves`);
			assert.deepEqual([...now.places].filter(([row, y]) => y !== TOPS[row]), [], `${name}, step ${n + 1}: every row stands where the finished list has it`); });
		assert.deepEqual([m.layout().places.size, m.list.kids.length, m.list.style.minHeight, m.pending.size, m.done.length, m.sec.style.containIntrinsicSize], [60, 60, '', 0, 1, `auto ${held.inner}px`], `${name}: at the end all rows are in, without a spacer or a height of its own`);
	}
	{ const markup = '<section class="settings-section o55-group" style="contain-intrinsic-size:auto 5px"><div class="setting-list"></div></section>';
		const shell = (known) => new Function('HEIGHTS', 'o55fsKit', 'O55R', 'PM51', 'O55FS_ATTR', `${cut('function o55fsShell(', '\n}\n')}\nreturn o55fsShell;`)({ section: () => known, standIn: () => 900 }, () => markup, {}, {}, 'data-o55-fill')({ settings: [{ id: 'x' }] }, {}, 0);
		assert.deepEqual([held, null].map((known) => shell(known).match(/style="[^"]*"/g)), [['style="contain-intrinsic-size:5px"', `style="min-height:${LIST}px"`], ['style="contain-intrinsic-size:5px"', 'style="min-height:900px"']], 'a waiting list is drawn at the height the owner knows, and one view high while nobody knows it, so nothing behind it is drawn into the view'); }
	{ const m = make(held); m.sec.querySelector = () => null; m.pending.set('c', {}); assert.deepEqual([m.fill('b'), m.pending.size, m.done.length], [false, 1, 0], 'a list that is gone isn\'t waited for');
		m.pending.set('b', { section: { settings: ROWS }, workspace: {}, index: 3, rest: null }); m.pending.delete('c'); assert.deepEqual([m.fill('b'), m.pending.size, m.done.length], [false, 0, 1], 'and if it was the last one the chapter is drawn'); }
	for (const name of ['o55fsDone', 'o55fsReset']) { const told = [], pending = new Map([['a', {}]]);
		new Function('HEIGHTS', 'o55fs', 'root', 'sizeSettingsEndSpace', 'o55fsClearWheelJump', `let o55fsAfterFrame = null;\n${cut(`function ${name}(`, '\n}\n')}\n${name}();`)({ go: () => told.push(pending.size) }, { pending, ticket: 0, observer: null, idleTimer: 0, idleJob: null }, { querySelector: () => null }, () => {}, () => {});
		assert.deepEqual(told, [name === 'o55fsReset' ? 0 : 1], `${name}: where the drawing of a chapter ends, the measuring that waited for it is told`); }
	{ const m = make(null); m.list.style.minHeight = m.sec.style.containIntrinsicSize = '900px'; m.size(m.sec, null);
		assert.deepEqual([m.list.style.minHeight, m.sec.style.containIntrinsicSize], ['900px', '900px'], 'a list nobody has measured keeps the one view it was drawn with');
		m.size(m.sec, held); assert.equal(m.layout().height, LIST, 'and gets its real one as soon as it is measured'); }
	for (const [name, ...steps] of [['drawn whole', (m) => m.fill('b')], ['drawn in parts', (m) => m.fill('b', { from: 0, to: 17 }), (m) => m.add('b', m.pending.get('b').rest, 99)]]) {
		const m = make(null), sizes = [], note = () => sizes.push(m.sec.style.containIntrinsicSize); m.sec.style.containIntrinsicSize = '900px';
		for (const step of [(at) => at.size(at.sec, null), ...steps, (at) => at.size(at.sec, null)]) { step(m); note(); }
		assert.deepEqual([sizes.slice(0, -2).filter((size) => size !== '900px'), sizes.slice(-2), m.pending.size], [[], ['auto 900px', 'auto 900px'], 0], `${name} before anybody measured it: once its rows are in, the browser keeps the height it has seen, so the section never stands one view high again; a waiting one keeps no height of its own`); }
	for (const [name, first, then] of [['drawn whole', null, null], ['drawn for a jump into its middle, then finished', { from: 20, to: 42 }, null]]) {
		let known = held; const m = make(() => known), drawn = () => [m.layout().height, parseFloat(m.sec.style.containIntrinsicSize.replace('auto ', ''))];
		m.size(m.sec, held); if (first) m.fill('b', first);
		known = null; m.fill('b', then);
		assert.deepEqual([m.pending.size, ...drawn(), m.sec.style.containIntrinsicSize.startsWith('auto ')], [0, LIST, held.inner, true], `${name} just after a change of look took its height away: the section keeps the height it stands at until the new one is measured, so finishing it moves nothing`);
	}
	{ const log = [], through = new Function('HEIGHTS', 'o55fsFillTo', `${cut('function o55fsFillThrough(', '\n')}\nreturn o55fsFillThrough;`)({ ask: (id) => log.push(`ask ${id}`) }, (id) => log.push(`fill ${id}`));
		through('far'); through(null);
		assert.deepEqual(log, ['ask far', 'fill far', 'ask null', 'fill null'], 'what reads a far section\'s position asks the owner for the heights on the way first, then fills up to it'); }
	assert.match(code, /\nscrollToSection = function \(sectionId\) \{ o55fsFillThrough\(sectionId\); return /, 'a jump to a section reads its position that way');
	assert.match(code, /\nfunction o55fsFillAll\(\) \{ if \(o55fs\.pending\.size\) o55fsFillThrough\(null\); \}\n/, 'so do End, Home, the scroll bar and printing');
	assert.match(code, /if \(s && o55fs\.pending\.has\(s\.dataset\.sectionId\)\) o55fsFillTo\(s\.dataset\.sectionId\);/, 'the observer\'s fill only fills: it asks for no heights in a scroll frame');
	assert.equal((code.match(/o55fsInteractive\(\)\) o55fsFillTo\(null\);/g) || []).length, 2, 'nor do Select All, find and Tab');
	const draws = code.match(/\nconst o55fsKit = renderSettingsSection;[\s\S]*?\n\};\n/); assert.ok(draws);
	const drawn = (...tall) => { const draw = new Function('HEIGHTS', 'state', 'o55fs', 'o55fsReset', 'o55fsTarget', 'o55fsTakes', 'o55fsShell', 'renderSettingsSection', `const o55cMode = 'arrival';${draws[0]}return renderSettingsSection;`)(
		{ measuring: false, standIn: () => 900 }, { home: false, workspace: 'w' }, { seen: 0, seq: 1, pending: new Map() }, () => {}, () => null, (section) => section.tall, () => 'waits', () => 'drawn'); return tall.map((height, id) => draw({ id, tall: height, settings: [] }, { id: 'w', type: 'settings' }, id)); };
	assert.deepEqual(drawn(800, 1000, 100), ['drawn', 'drawn', 'waits'], 'when a chapter opens two views of rows are drawn, and nothing on the page is laid out to find that out');
	assert.deepEqual(drawn(600, 600, 700, 100), ['drawn', 'drawn', 'waits', 'waits'], 'a section that begins below the first view is drawn only if it ends within the second');
	assert.deepEqual([drawn(100, 3000, 100), drawn(5000, 100)], [['drawn', 'drawn', 'waits'], ['drawn', 'waits']], 'one that begins in the first view is drawn whatever its height, so the first frame has no empty list');
	const show = [cut('const o55fsLaid = ', '\nconst o55fsInView = '), cut('InView = (box, view)', '\n'), cut('const o55fsOpen = ', '\n'), cut('const o55fsBareIn = ', '\n'), cut('function o55fsShowNow('), cut('function o55fsShowNear('), cut('const o55fsUnlaid = ', '\n')].join('\n');
	const browser = () => {
		const frames = [], all = []; let hear = null;
		const sc = { getBoundingClientRect: () => ({ top: 0, bottom: 1000 }), querySelectorAll: () => all }, skips = (s) => s.style.contentVisibility !== 'visible' && s.far;
		const section = (top, height, over = {}) => { const s = { top, height, far: true, closed: false, ...over, style: { contentVisibility: '', removeProperty() { this.contentVisibility = ''; } }, getAttribute: () => null, removeAttribute: () => {}, closest: () => s.closed || null }; s.getBoundingClientRect = () => { assert.ok(!s.closed, 'a section in a closed disclosure is not measured: the browser would have to lay out what it keeps folded away'); return ({ top: s.top, bottom: s.top + s.height, height: s.height }); }; s.firstElementChild = { checkVisibility: ({ contentVisibilityAuto }) => { assert.ok(!s.closed, 'nor asked about'); return !(contentVisibilityAuto && skips(s)); } }; all.push(s); return s; };
		const reading = { y: 160, changes: [] };
		const place = { correct(change) { const at = reading.y; change(); reading.changes.push(reading.y - at); reading.y = at; } };
		const api = new Function('root', 'requestAnimationFrame', 'PLACE', `${show}\nreturn { near: o55fsShowNear, unlaid: o55fsUnlaid };`)({ addEventListener: (type, fn) => { hear = fn; } }, (fn) => frames.push(fn), place);
		return { sc, section, ...api, reading, tell: (s) => hear({ target: s, skipped: skips(s) }), frame: () => frames.splice(0).forEach((fn) => fn()), shown: () => all.filter((s) => s.style.contentVisibility === 'visible') };
	};
	{ const b = browser(), inView = b.section(200, 300), below = b.section(1200, 300), drawn = b.section(600, 300, { far: false }), folded = b.section(100, 50, { closed: true });
		assert.deepEqual([b.near(b.sc), b.shown()], [1, [inView]], 'a section the browser skips is shown before the frame that brings it into view, although the browser has not said yet that it skips it; one out of view, one it draws and one in a closed disclosure stay as they are');
		assert.equal(b.near(b.sc), 0, 'one that is shown is not shown twice'); b.frame(); assert.deepEqual(b.shown(), [inView], 'it is still shown in the next frame'); b.frame(); assert.deepEqual(b.shown(), [], 'and handed back in the one after');
		assert.equal(b.near(b.sc), 1, 'handed back and skipped again it is shown again, although the browser does not say so a second time'); assert.ok(below && drawn && folded); }
	{ const b = browser(), first = b.section(-700, 833), next = b.section(1080, 500);
		const shrink = (section, amount) => {
			let value = '';
			Object.defineProperty(section.style, 'contentVisibility', { get: () => value, set(v) { value = v; b.reading.y -= amount; next.top -= amount; } });
		};
		shrink(first, 244.609375); shrink(next, 60);
		assert.equal(b.near(b.sc), 2, 'the first reveal brings another skipped section into this frame');
		assert.equal(b.reading.y, 160, 'revealing skipped sections cannot reverse a native scroll step');
		assert.deepEqual(b.reading.changes, [-304.609375], 'one position covers every reveal in the frame');
		assert.equal(b.near(b.sc), 0);
		assert.deepEqual(b.reading.changes, [-304.609375], 'an ordinary frame without a reveal does not read a position'); }
	{ const b = browser(), older = b.section(100, 300), oldest = b.section(500, 300); older.firstElementChild = { checkVisibility: () => true }; oldest.firstElementChild = {};
		assert.deepEqual([b.near(b.sc), b.unlaid(b.sc)], [0, false], 'a browser that doesn\'t know the question scrolls as if there were no guard, without an error'); }
	{ const b = browser(), first = b.section(0, 900), second = b.section(1100, 400); const real = b.sc.getBoundingClientRect; let asked = 0; b.sc.getBoundingClientRect = () => { if (++asked === 2) second.top = 700; return real(); };
		assert.deepEqual([b.near(b.sc), b.shown()], [2, [first, second]], 'a section that comes into view because the one above it got its real height is shown before the same frame'); }
	{ const b = browser(), a = b.section(0, 900, { far: false }), far = b.section(3000, 400); assert.equal(b.unlaid(b.sc), true, 'a far section never laid out is known before the browser says anything'); far.far = false; b.tell(far); far.far = true; assert.equal(b.unlaid(b.sc), false, 'once drawn it has been laid out, also when it is skipped again'); far.closed = true; const hidden = b.section(4000, 100, { closed: true }); assert.equal(b.unlaid(b.sc), false, 'one in a closed disclosure does not count'); assert.ok(a && hidden); }
	console.log('PASS FO-265 finishing a list: its height and every row\'s place are the finished list\'s from the start, and whoever reads a far position asks for the heights on the way first');
}
{
	const code = readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/08-heights.js', import.meta.url), 'utf8');
	const measure = code.match(/\nfunction o55hMeasure\([\s\S]*?\n\}\n/), copied = code.match(/\nfunction o55hCopy\([\s\S]*?\n\}\n/);
	assert.ok(measure && copied, 'the one place that lays a page out, and the one that builds the hidden copy, are functions of their own');
	const KIT = new URL('../../../onboarding/opus-5.5/src/settings/kit.d/', import.meta.url), after = readdirSync(KIT).filter((name) => name.endsWith('.js') && name > '08-heights.js').map((name) => readFileSync(new URL(name, KIT), 'utf8')).join('\n');
	const later = (name) => new RegExp(`^(?:const|let|function) ${name}\\b`, 'm').test(after), given = (name) => (later(name) ? `later_${name}` : name);
	const place = readFileSync(new URL('27-place.js', KIT), 'utf8'), correct = place.slice(place.indexOf('function o55pLetGo('), place.indexOf('const o55pBoxHeights'));
	const source = (names) => `with (page) {\nlet transferTarget = null;\n${code.replace(measure[0], '\n').replace(copied[0], '\n').replace(/\bo55ScaleKey\b/g, 'scaleKey')}\nlet o55cMode = null, scaleKey = 1;\n${names.filter(later).map((name) => `const ${name} = later_${name};`).join('\n')}\nconst o55fsBare = part => part.skipped !== false, o55pScroller = () => root.querySelector('#settings-document'), o55pShown = sc => !!sc, o55pTop = el => el.getBoundingClientRect().top / o55pZoom(), o55pResolve = a => a.el, o55pReserveH = () => 0;\n${correct}\nreturn { HEIGHTS, rows: o55hRows, mount: (id) => mountContinuousWorkspace(id), mode: (m) => { o55cMode = m; }, redraw: () => renderApp(), scale: (k) => { scaleKey = k; } };\n}`;
	assert.deepEqual(['o55cMode', 'o55ScaleKey', 'o55fs', 'PLACE'].map(later), [true, true, true, true], 'the stand-in declares after the owner what the page declares after it');
	const VIEW = 900, HEAD = 40, REAL = { one: 2000, two: 1500, three: 3000, four: 2500, five: 800 };
	const make = ({ size = true, openAtLoad = false, scheduler } = {}) => {
		const log = [], frames = [], tasks = [], idle = [], callbacks = new Map(), html = { lang: 'en' }, input = {};
		const workspaces = Object.keys(REAL).map((id) => ({ id, type: 'settings', sections: [{ id: `${id}-a` }, { id: `${id}-b` }] })), other = [{ id: 'far', type: 'settings', sections: [{ id: 'far-a' }] }];
		const M = { scroll: 0, real: { ...REAL, far: 700, off: 600 }, text: {}, state: { domain: 'here', workspace: 'one', settings: {}, get whole() { M.texts++; return 0; } }, texts: 0, copies: 0, clock: 0, piece: 90, resize: null, seq: 0, serial: 0, hidden: false, ready: 'loading', fonts: 'loaded', faces: 3, asks: null }, ready = [], on = {}, looks = [];
		const domains = [{ id: 'here', workspaces }, { id: 'there', workspaces: other }, { id: 'last', workspaces: [{ id: 'off', type: 'settings', sections: [{ id: 'off-a' }] }] }], here = () => domains.find((d) => d.id === M.state.domain);
		const bodies = new Map(domains.flatMap((d) => d.workspaces).map((w) => [w.id, { id: w.id, dataset: { workspaceMounted: 'false' }, style: { minHeight: '' }, drawn: 0, parts: [], querySelectorAll: () => bodies.get(w.id).parts, getBoundingClientRect: () => at(w.id) }]));
		const height = (id) => bodies.get(id).dataset.workspaceMounted === 'false' ? parseFloat(bodies.get(id).style.minHeight) || 0 : bodies.get(id).drawn;
		const at = (id) => { let y = -M.scroll; for (const w of here().workspaces) { y += HEAD; if (w.id === id) return { top: y, bottom: y + height(id), height: height(id), width: 800 }; y += height(w.id); } return null; };
		const sc = { getBoundingClientRect: () => ({ top: 0, bottom: VIEW, height: VIEW, width: 800 }), querySelector: (q) => (q === '.settings-end-space' ? { getBoundingClientRect: () => ({ top: at(here().workspaces.at(-1).id).bottom }) } : null),
			querySelectorAll: () => here().workspaces.map((w) => ({ getBoundingClientRect: () => { const b = at(w.id); return { top: b.top - HEAD, bottom: b.top, height: HEAD, width: 800 }; } })) };
		const root = { querySelector: (q) => { if (q === '#settings-document') return sc.gone ? null : Object.assign(sc, { clientHeight: M.view, isConnected: true }); const id = (q.match(/body="([^"]+)"/) || [])[1]; return id && here().workspaces.some((w) => w.id === id) ? bodies.get(id) : null; }, addEventListener: (type, fn) => { on[type] = fn; } };
		const PM51 = {}, o55fs = { get seq() { return M.seq; }, unsized: false, pending: new Set() }, ends = [];
		const render = (w) => { M.clock += M.piece; if (M.drawn) M.drawn(w.id); callbacks.set(`cb-${++M.serial}`, w.id); return `<p data-callback="cb-${M.serial}" style="contain-intrinsic-size:auto ${PM51.heights.standIn()}px">${w.id} ${M.text[w.id] || ''}</p>`; };
		const copy = (w) => { M.copies++; M.clock += M.piece; const parts = w.sections.map((s) => ({ part: s.id, dataset: { sectionId: s.id }, children: [], matches: () => false, querySelectorAll: () => ({ length: 99 }) })); return { querySelector: () => ({ whole: w, children: parts, matches: () => false, querySelectorAll: (q) => (q === '*' ? { length: 100 * parts.length } : parts) }) }; };
		const read = ({ workspace: w, sizes }, live) => { M.clock += M.piece; const whole = live.some((part) => part.whole); log.push(whole ? w.id : live.map((part) => part.part).join('+')); if (M.asks === w.id) { M.asks = null; M.fonts = 'loading'; } const each = M.real[w.id] / w.sections.length; live.forEach((part) => sizes.set(part, part.whole ? M.real[w.id] : each));
			return { height: [...sizes.values()].reduce((sum, height) => sum + height, 0), fits: whole || M.loose !== w.id, read: w.sections.filter((s) => whole || live.some((part) => s.id === part.part)).map((s) => [s.id, { height: each, list: each - HEAD, rows: [0, 10], inner: 1, listTop: HEAD }]).reverse() }; };
		const NAMES = ['PM51', 'root', 'D', 'state', 'getDomain', 'cssEscape', 'document', 'renderContinuousWorkspaceBody', 'actionCallbacks', 'o55fs', 'o55fsSize', 'o55fsShowNow', 'o55fsShowFor', 'o55fsFirst', 'o55pZoom', 'requestAnimationFrame', 'MessageChannel', 'ResizeObserver', 'mountContinuousWorkspace', 'o55hMeasure', 'PLACE', 'window', 'o55hCopy', 'renderApp', 'MutationObserver', 'Event', 'performance'], page = { o55ThemeNumbersReady: () => true, o55ThemeNumbersPending: false };
		const api = new Function('page', ...NAMES.map(given), source(NAMES))(page,
			PM51, root, { domains }, M.state, here, (id) => id, { documentElement: { getAttributeNames: () => Object.keys(html), getAttribute: (n) => html[n] }, body: { getAttributeNames: () => [], getAttribute: () => null }, get hidden() { return M.hidden; }, get readyState() { return M.ready; }, addEventListener: (type, fn) => { on[type] = fn; }, fonts: { get status() { return M.fonts; }, get size() { return M.faces; }, addEventListener: (type, fn) => { on[type] = fn; } } },
			render, callbacks, o55fs, (part, held) => { part.own = held.height; }, (part) => { part.shown++; part.skipped = false; }, (parts) => frames.push(() => frames.push(() => parts.forEach((part) => { part.remembered = part.own; part.skipped = true; }))), () => {}, () => M.zoom || 1,
			(fn) => frames.push(fn), class { constructor() { this.port1 = {}; this.port2 = { postMessage: () => tasks.push(() => this.port1.onmessage()) }; } }, class { constructor(fn) { M.resize = (width, tall) => fn([{ contentRect: { width, height: tall } }]); } observe() {} },
			(id) => { log.push(`mount ${id}`); const b = bodies.get(id); b.dataset.workspaceMounted = 'true'; b.style.minHeight = ''; b.drawn = M.real[id]; return b; }, read, page.place = { sizeEnd: () => ends.push(log.length) }, { innerHeight: 1080, dispatchEvent: (e) => ready.push(e.type), addEventListener: (type, fn) => { input[type] = fn; }, scheduler: scheduler && { postTask: (fn, o) => { scheduler.push(o.priority); tasks.push(fn); } } }, copy, () => {}, class { constructor(fn) { looks.push(fn); } observe() {} }, class { constructor(type) { this.type = type; } }, { now: () => M.clock });
		api.redraw(); html.lang = 'de'; looks.forEach((fn) => fn()); on.visibilitychange(); html.lang = 'en'; looks.forEach((fn) => fn()); if (openAtLoad) { M.resize(1000, VIEW); openAtLoad(api); }
		page.PM_BUSY = { idle: (fn, timeout, o) => { const job = { fn, quiet: !!(o && o.quiet), cancel: () => idle.splice(idle.indexOf(job), 1) }; idle.push(job); return job; } };
		M.ready = 'interactive'; on.DOMContentLoaded();
		if (size) M.resize(1000, VIEW);
		const open = (domain) => { M.seq++; M.state.domain = domain; M.state.workspace = here().workspaces[0].id; for (const b of bodies.values()) { b.dataset.workspaceMounted = 'false'; b.style.minHeight = ''; } api.mode('arrival'); const known = here().workspaces.map((w) => !!api.HEIGHTS.known(w)); api.mode(null); return known; };
		const paint = () => { frames.splice(0).forEach((fn) => fn()); const before = [...log]; tasks.splice(0).forEach((fn) => fn()); return before; };
		const rest = () => { let n = 0; while (idle.length && n++ < 500) idle.shift().fn(); return n; }, settle = () => { while (idle.length && !idle[0].quiet) idle.shift().fn(); }, change = (name, value) => { html[name] = value; looks.forEach((fn) => fn()); };
		return { ...api, M, PM51, o55fs, log, idle, html, page, callbacks, sc, bodies, open, paint, rest, height, workspaces, ends, settle, change, ready, on, input, task: () => tasks.shift()(), tasks };
	};
	const themePage = () => {
		const m = make(), labels = [{ dataset: { o55ThemeToken: '--size' }, textContent: '' }], reads = [];
		let theme = 'dark', styleReads = 0;
		const values = readFileSync(new URL('10-values.js', KIT), 'utf8');
		const numbers = values.slice(values.indexOf('const o55ThemeNumbers ='), values.indexOf('function o55ThemeOwn('));
		const api = new Function('HEIGHTS', 'O55R', 'root', 'state', 'document', 'getComputedStyle', 'ResizeObserver', 'MutationObserver', numbers + '\nreturn { ready: () => o55ThemeNumbersReady(), pending: () => o55ThemeNumbersPending, number: o55ThemeNumber };')(
			m.HEIGHTS, { size: { themeOwn: true, themeToken: '--size' } }, { querySelectorAll: () => labels }, m.M.state,
			{ documentElement: { getAttribute: name => name === 'data-theme' ? theme : null } },
			() => { styleReads++; return { getPropertyValue: () => theme === 'dark' ? '1px' : '2px' }; },
			class { constructor(fn) { reads.push(fn); } observe() {} disconnect() {} }, class { observe() {} });
		m.page.o55ThemeNumbersReady = api.ready;
		Object.defineProperty(m.page, 'o55ThemeNumbersPending', { get: api.pending });
		m.M.drawn = id => { if (id === 'one') m.M.text.one = api.number('--size'); };
		m.open('here'); m.paint();
		return { m, reads, labels, change: () => { theme = 'light'; m.change('data-theme', theme); }, styleReads: () => styleReads };
	};
	{
		const { m, reads, labels, styleReads, change } = themePage();
		m.rest();
		assert.deepEqual([m.ready.length, m.M.copies, reads.length, styleReads()], [0, 0, 1, 0], 'measurement waits for the first theme captions without reading style during a draw');
		reads.shift()(); m.rest();
		assert.deepEqual([m.ready.length, m.M.text.one, labels[0].textContent, styleReads()], [1, '1px', "The theme's own · 1px", 1], 'the label and the measured markup use the same completed read');
		m.open('there'); m.M.state.settings.unrelated = 1;
		assert.deepEqual(m.open('here'), [true, true, true, true, true], 'changing an unrelated value keeps the measured page with its theme caption');
		m.paint(); m.rest(); change(); m.rest();
		assert.deepEqual([m.ready.length, reads.length, styleReads()], [2, 1, 1], 'a new look waits for its own captions');
		reads.shift()(); m.rest();
		assert.deepEqual([m.ready.length, m.M.text.one, styleReads()], [3, '2px', 2], 'a completed read resumes measurement with the current value');
	}
	{
		const { m, reads, styleReads } = themePage();
		m.HEIGHTS.through(m.sc, 100);
		assert.deepEqual([m.height('one'), reads.length, styleReads()], [REAL.one, 1, 0], 'an urgent movement can still use the current layout without forcing the numeric style read');
		reads.shift()(); m.rest();
		assert.equal(m.M.text.one, '1px', 'a provisional copy made by urgent movement cannot become the final measurement');
		m.open('there'); m.M.state.settings.unrelated = 1;
		assert.equal(m.open('here')[0], true, 'even a visit begun before the first theme read retains its height after a save');
	}
	{ const m = make();
		assert.deepEqual(m.open('here'), [false, false, false, false, false], 'a chapter nobody has measured in this load has no known height');
		assert.deepEqual([[...m.log], m.paint()], [[], []], 'and nothing is measured before its first frame is painted');
		assert.deepEqual([m.log, m.idle.length], [[], 1], 'after that frame the first step waits for the page\'s own admission of background work');
		m.idle.shift().fn(); assert.deepEqual([m.log, m.M.serial, m.idle.length], [[], 1, 1], 'it only draws the open page');
		m.idle.shift().fn(); assert.deepEqual([m.log, m.idle.length], [[], 1], 'the next one builds the copy');
		m.idle.shift().fn(); assert.deepEqual([m.log, m.height('one')], [['one-a'], 0], 'then one part a step is laid out, and a page half measured isn\'t used');
		m.idle.shift().fn(); assert.deepEqual([m.log, m.height('one')], [['one-a', 'one-b'], REAL.one], 'with its last section the page is known');
		m.settle(); assert.deepEqual(m.workspaces.map((w) => m.height(w.id)), Object.values(REAL), 'every page not drawn yet stands at its real height');
		assert.deepEqual([m.log.length, m.ready], [10, []], 'each section once');
		assert.equal(m.idle[0].quiet, true, 'what is measured ahead waits until the reader has been still for a moment');
		m.rest(); assert.deepEqual([m.log.slice(10), m.ready, m.idle.length], [['far', 'off'], ['pm-settings-heights-ready'], 0], 'then the other chapters are measured ahead, the page says once that it has finished, and nothing is left waiting');
		assert.equal(m.callbacks.size, 0, 'a page drawn only to be measured leaves no callback behind');
		m.log.length = 0; assert.deepEqual([m.open('there'), m.paint(), m.rest(), m.log, m.ready.length], [[true], [], 1, [], 1], 'a chapter opened for the first time is known at once and nothing is measured');
		assert.deepEqual([m.open('here'), m.paint(), m.rest(), m.log], [[true, true, true, true, true], [], 1, []], 'so is one opened again');
		m.M.text.two = 'longer'; m.M.real.two = 1700; m.M.state.settings.x = 1; m.open('there'); m.log.length = 0;
		const before = m.M.serial, copies = m.M.copies;
		assert.deepEqual(m.open('here'), [true, false, true, true, true], 'a save between visits keeps only the pages whose content is checked and identical');
		assert.deepEqual([m.M.serial - before, m.M.copies - copies, m.log], [5, 0, []], 'each page was checked once and no layout was forced on arrival');
		assert.deepEqual(m.workspaces.map(w => m.HEIGHTS.known(w)?.height), [REAL.one, undefined, REAL.three, REAL.four, REAL.five], 'the unchanged pages have exact heights before the first frame');
		m.paint(); m.rest(); assert.deepEqual([m.log, m.height('two')], [['two-a', 'two-b'], 1700], 'only the page that now reads differently is measured again');
		for (const name of ['data-pm-page-transition', 'data-pm-still', 'data-pm-switch', 'data-pm-switch-layer', 'data-lg-inactive', 'data-lg-tbmenu', 'data-lg-frost', 'data-lg-wall-hold', 'data-ab-goal']) { m.log.length = 0; m.change(name, 'on'); assert.deepEqual([m.open('here').every(Boolean), m.paint(), m.rest(), m.log], [true, [], 1, []], `${name} says what is going on, not how the page looks: every height stays known`); }
		m.M.view = 850; m.open('there'); assert.equal(m.HEIGHTS.standIn(), VIEW); m.paint(); assert.equal(m.HEIGHTS.standIn(), 850, 'one view is what the document shows, without the bar above it'); m.M.view = 700; m.M.resize(1000, VIEW - 150); assert.equal(m.HEIGHTS.standIn(), 700); }
	{
		const m = make();
		m.open('here'); m.paint(); m.rest(); m.log.length = 0;
		m.M.view = VIEW - 35; m.open('there'); m.paint();
		assert.equal(m.HEIGHTS.standIn(), VIEW - 35, 'the previous chapter has a taller toolbar and a shorter view');
		m.M.state.settings.unrelated = 1;
		assert.deepEqual(m.open('here'), [true, true, true, true, true], 'a different chapter view is not a change to measured content');
		assert.deepEqual(m.log, [], 'the content comparison needs no layout even with different toolbar heights');
	}
	{
		const m = make();
		let row = 'old';
		m.PM51.rowOwners.live = () => ({ outerHTML: row });
		m.M.text.one = 'id="live"';
		m.open('here'); m.paint(); m.rest(); m.log.length = 0;
		m.open('there'); m.M.state.settings.unrelated = 1;
		assert.deepEqual(m.open('here'), [true, true, true, true, true], 'a change outside this chapter never puts view-high substitutes back');
		m.open('there'); m.M.state.settings.unrelated = 2; row = 'changed';
		assert.deepEqual(m.open('here'), [false, true, true, true, true], 'an assigned row still has to match even if the page markup is identical');
		m.open('there'); m.M.resize(650, VIEW);
		const serial = m.M.serial;
		assert.deepEqual(m.open('here'), [false, false, false, false, false], 'another width invalidates every height even after a save');
		assert.deepEqual([m.M.serial, m.log], [serial, []], 'without a matching layout there is no content check or measurement on arrival');
	}
	{ const m = make(); m.open('here'); m.paint(); m.rest(); m.log.length = 0; m.ready.length = 0;
		for (const id of Object.keys(m.M.real)) m.M.real[id] += 5;
		m.change('data-theme', 'other'); assert.equal(m.workspaces.some((w) => m.HEIGHTS.known(w)), false, 'a change of look while Settings is open ends the use of every old height at once');
		assert.deepEqual(m.log, [], 'and measures nothing in that moment'); m.rest(); assert.deepEqual([m.log.length, m.height('three'), m.ready.length], [12, REAL.three + 5, 1], 'then every page is measured once more, and the page says so once');
		m.log.length = 0; m.change('data-theme', 'other'); assert.deepEqual([m.idle.length, m.log], [0, []], 'an attribute that changes nothing starts nothing');
		m.scale(2); m.redraw(); assert.equal(m.workspaces.some((w) => m.HEIGHTS.known(w)), false, 'another size of the text is another look'); m.idle.shift().fn(); m.idle.shift().fn(); m.change('data-theme', 'third'); m.log.length = 0; m.rest(); assert.deepEqual([m.log.length, m.ready.length], [12, 2], 'a second change during a pass starts one new pass, not two');
		m.log.length = 0; m.ready.length = 0; m.M.state.settings.x = 7; m.M.text.far = 'more'; m.M.real.far = 720; m.M.text.four = 'more'; m.M.real.four = 2510; m.mode('in-place'); m.redraw(); m.mode(null); assert.deepEqual([m.idle.length, m.log, m.height('four')], [1, [], REAL.four + 5], 'a redraw after a setting changed measures nothing in that moment');
		m.rest(); assert.deepEqual([m.log, m.height('four'), m.ready.length], [['four-a', 'four-b', 'far'], 2510, 1], 'then every page is read again and only those that now read differently are measured, the open chapter first');
		assert.deepEqual([m.open('there'), m.open('here').every(Boolean)], [[true], true], 'so every chapter is still known when it is opened');
		m.paint(); m.rest(); m.log.length = 0; m.redraw(); assert.deepEqual([m.rest(), m.log], [1, []], 'a redraw that changed nothing is looked at once and costs no measuring');
		const sized = m.ends.length; m.M.state.settings.x = 8; m.redraw(); m.rest(); assert.deepEqual([m.log, m.ends.length], [[], sized], 'and where every page still reads the same, nothing is measured or placed again');
		m.on.loadingdone(); assert.deepEqual([m.idle.length, m.rest(), m.log.length, m.workspaces.every((w) => m.HEIGHTS.known(w))], [1, 1, 0, true], 'a font that arrives without having been asked for by a measured text changes nothing');
		m.M.faces++; m.on.loadingdone(); m.rest(); assert.equal(m.log.length, 12, 'a font the page didn\'t have before makes every measurement stale');
		m.log.length = 0; m.M.resize(700, VIEW); assert.equal(m.workspaces.some((w) => m.HEIGHTS.known(w)), false); m.rest(); assert.equal(m.log.length, 12, 'so does another width'); }
	{ const m = make(); m.open('here'); m.paint(); m.M.asks = 'two'; m.rest();
		assert.deepEqual([m.log, m.idle.length, m.ready], [['one-a', 'one-b', 'two-a'], 0, []], 'a measured text that asks for a font stops the measuring until that font is there');
		m.M.fonts = 'loaded'; m.M.real.two += 40; m.log.length = 0; m.on.loadingdone(); m.rest();
		assert.deepEqual([m.log.slice(0, 2), m.log.length, m.height('two'), m.ready.length], [['two-a', 'two-b'], 10, REAL.two + 40, 1], 'then that page is measured from its start, and what was measured without the font stays known'); }
	{ const m = make(); m.open('here'); m.paint(); m.M.asks = 'one'; m.HEIGHTS.ask(null);
		assert.deepEqual([m.log, m.height('one')], [['one', 'two', 'three', 'four', 'five'], REAL.one], 'a jump doesn\'t wait for the font: it uses the heights the page has at that moment');
		m.M.fonts = 'loaded'; m.M.real.one += 40; m.log.length = 0; m.on.loadingdone();
		assert.deepEqual([m.workspaces.some((w) => m.HEIGHTS.known(w)), m.height('one')], [false, REAL.one], 'once it is there they no longer count, and nothing moves before the new ones are measured');
		m.settle(); assert.deepEqual([m.log.length, m.height('one')], [10, REAL.one + 40]); }
	{ const m = make(); m.open('here'); m.paint(); m.M.asks = 'off'; m.rest(); m.M.fonts = 'loaded'; m.HEIGHTS.go(); m.rest(); m.log.length = 0; const early = m.ready.length; m.on.loadingdone(); m.rest();
		assert.deepEqual([early, m.log, m.ready.length], [1, ['off'], 2], 'a height that was measured again after the pass had ended is announced again'); }
	{ const m = make(); m.open('here'); m.paint(); m.rest(); m.open('there'); m.open('here'); m.log.length = 0; m.change('data-theme', 'other');
		assert.deepEqual([m.HEIGHTS.known(m.workspaces[0]), m.log, m.idle.length], [null, [], 0], 'a change of look between the press and the first frame ends the old heights too, and measures nothing before that frame'); m.paint(); m.rest(); assert.equal(m.log.length, 12); }
	{ const m = make(), part = (id) => ({ dataset: { sectionId: id }, own: 1, shown: 0 }); m.open('here'); m.paint(); m.rest(); m.mount('one'); const far = part('one-a'), near = part('one-b'); m.bodies.get('one').parts = [far, near];
		m.change('data-theme', 'other'); assert.deepEqual([far.shown, near.shown], [0, 0]); m.rest(); assert.deepEqual([far.shown, near.shown], [1, 1], 'after a change of look every drawn section is laid out once with its new height, because one the browser skips would keep the old'); }
	{ const m = make(), each = []; m.open('here'); m.paint(); while (m.idle.length) { m.M.texts = 0; m.idle.shift().fn(); each.push(m.M.texts); }
		assert.deepEqual([each.length, Math.max(...each)], [27, 2], 'a step reads the state of Settings once, and once more after drawing, however many pages are known already'); }
	{ const m = make(); m.open('here'); m.paint(); m.settle(); m.on.pointerover({ target: { closest: () => ({ dataset: { domain: 'last' } }) } }); m.log.length = 0; m.rest(); assert.deepEqual(m.log, ['off', 'far'], 'the chapter under the pointer comes before the nearer one'); }
	{ const m = make(); m.open('here'); m.paint(); for (let i = 0; i < 3; i++) m.idle.shift().fn(); m.log.length = 0; m.HEIGHTS.through(m.sc, 100); assert.deepEqual(m.log, ['one-b'], 'a wheel that needs a half measured page lays out only what is left of it'); assert.equal(m.height('one'), REAL.one); }
	{ const m = make(); m.open('here'); m.paint(); for (let i = 0; i < 3; i++) m.idle.shift().fn(); m.M.state.settings.x = 9; m.M.real.one = 2222; m.HEIGHTS.through(m.sc, 100); assert.equal(m.height('one'), 2222, 'unless a setting changed since: then all of it'); }
	{ const m = make(); m.M.loose = 'one'; m.open('here'); m.paint(); m.settle(); assert.deepEqual([m.log.slice(0, 3), m.height('one'), [...m.HEIGHTS.pages.get('one').sections.keys()]], [['one-a', 'one', 'two-a'], REAL.one, ['one-a', 'one-b']], 'a page whose parts, held at their sizes, don\'t stand as they did is laid out whole instead');
		assert.equal(m.M.copies, 6, 'in a new copy, in which nothing is held');
		m.change('data-theme', 'other'); m.idle.shift().fn(); m.log.length = 0; m.HEIGHTS.learn(m.workspaces[0], { look: 'x', content: 0 }); assert.deepEqual(m.log, ['one'], 'and asked for at once it is laid out once'); }
	{ const m = make({ openAtLoad: (api) => { api.redraw(); api.HEIGHTS.go(); } }); assert.deepEqual([m.log, m.idle.length], [[], 1], 'a page that loads with Settings open measures nothing before its scripts have run, and then goes on by itself'); m.rest(); assert.deepEqual([m.log.length, m.ready.length], [12, 1]); }
	{ const m = make(); m.open('here'); m.paint(); m.idle.shift().fn(); m.M.hidden = true; m.rest(); assert.deepEqual([m.log, m.idle.length], [[], 0], 'a hidden window measures nothing'); m.M.hidden = false; m.on.visibilitychange(); m.rest(); assert.equal(m.log.length, 12, 'and goes on when it is shown again');
		m.change('data-theme', 'other'); m.idle.shift().fn(); m.M.resize(0, 0); m.log.length = 0; const drawn = m.M.serial; m.rest(); assert.deepEqual([m.log, m.M.serial], [[], drawn], 'closing Settings stops it, the drawing too'); const kept = m.HEIGHTS.standing; m.change('data-theme', 'third'); assert.equal(m.HEIGHTS.standing, kept, 'a change of look while it is closed costs nothing'); m.M.resize(1000, VIEW); m.rest(); assert.equal(m.log.length, 12, 'opening it goes on'); }
	{ const m = make(); m.open('here'); m.paint(); for (let i = 0; i < 3; i++) m.idle.shift().fn(); m.M.state.settings.x = 9; m.M.real.one = 2222; m.rest(); assert.equal(m.height('one'), 2222, 'a setting that changes between two steps ends that measurement and starts it again'); }
	{ const m = make(); m.M.drawn = (id) => { m.M.state.settings[id] = m.M.serial; }; m.open('here'); m.paint(); m.rest(); assert.deepEqual([m.log.length, m.open('there')], [12, [true]], 'what drawing a page itself writes down is no change of the settings'); }
	{ const m = make(), part = (id, height) => ({ dataset: { sectionId: id }, own: height, remembered: height, skipped: true, shown: 0, get height() { return this.skipped ? this.remembered : this.own; } });
		m.open('here'); m.mount('one'); const waits = part('one-a', HEAD), drawn = part('one-b', REAL.one / 2); m.bodies.get('one').parts = [waits, drawn]; m.o55fs.pending.add('one-a');
		m.paint(); m.HEIGHTS.ask(null); assert.equal(waits.height, REAL.one / 2, 'a waiting list the browser laid out while its height was unknown has its real height as soon as that is known, though a skipped section keeps the height it was last laid out with');
		m.paint(); assert.equal(waits.height, REAL.one / 2, 'in the next frame too'); m.paint(); assert.deepEqual([waits.height, waits.skipped], [REAL.one / 2, true], 'and once the browser skips it again');
		assert.equal(drawn.shown, 1, 'each section is laid out once for that'); }
	{ const m = make(); m.open('here'); m.paint(); m.settle(); assert.deepEqual(m.ends, [2, 4, 6, 8, 10], 'each page that becomes known sizes the end space again, so it is right as soon as the last one is');
		m.HEIGHTS.through(m.sc, 1e9); m.HEIGHTS.ask(null); m.rest(); assert.equal(m.ends.length, 5, 'a question that measures nothing leaves it alone, and so does a chapter measured ahead');
		m.open('there'); m.paint(); m.open('here'); assert.equal(m.HEIGHTS.entering, true, 'a known chapter is entered like any other'); m.paint(); assert.equal(m.HEIGHTS.entering, false, 'and is entered no longer once its first frame is painted'); }
	{ const screen = readFileSync(new URL('46-first-screen.js', KIT), 'utf8'), part = (name) => { const at = screen.indexOf(`function ${name}(`); return screen.slice(at, screen.indexOf('\n}\n', at) + 3); };
		const chapter = (what) => {
			const m = make(), o55fs = Object.assign(m.o55fs, { pending: new Map([['one-b', {}], ['two-a', {}], ['two-b', {}]]), ticket: 0, idleTimer: 0, idleJob: null, observer: null, scroller: null }), timers = new Map(), drawn = [], thrown = [], sc = { isConnected: true, querySelector: () => null, querySelectorAll: () => [] };
			const win = { setTimeout: (fn) => { if (what === 'never set') return 0; timers.set(7, fn); return 7; } }, busy = { idle: (fn) => { const job = { fn, cancel: () => { const at = m.idle.indexOf(job); if (at >= 0) m.idle.splice(at, 1); } }; m.idle.push(job); return job; } }; win.PM_BUSY = busy;
			const root = { querySelector: () => sc, querySelectorAll: () => [...o55fs.pending].filter(([, p]) => !p.rest).map(([id]) => ({ closest: () => ({ dataset: { sectionId: id } }) })) };
			const run = new Function('o55fs', 'HEIGHTS', 'root', 'window', 'PM_BUSY', 'fill', 'clearTimeout', `let o55fsAfterFrame = null; const o55fsFirstWatch = null, IntersectionObserver = undefined, O55FS_ATTR = 'x', o55fsClearWheelJump = () => {}, sizeSettingsEndSpace = () => {}, o55fsFill = (id) => fill(id, o55fsDone);\n${part('o55fsReset')}\n${part('o55fsDone')}\n${part('o55fsArm')}\nreturn o55fsArm;`)(o55fs, m.HEIGHTS, root, win, busy, (id, done) => {
				drawn.push(id); if (what === 'throws' && id === 'two-a') throw new Error('a list that cannot be drawn');
				o55fs.pending.delete(id); if (!o55fs.pending.size) done(); }, (n) => timers.delete(n));
			const step = () => { try { m.idle.shift().fn(); } catch (error) { thrown.push(error.message); } }, all = () => { for (let n = 0; m.idle.length && n < 500; n++) step(); };
			m.open('here'); run(); m.paint(); if (what === 'cleared') { timers.clear(); o55fs.idleTimer = 0; }
			step(); step(); step(); const early = m.log.length; for (const fn of [...timers.values()]) { timers.clear(); fn(); }
			if (what === 'redrawn') { while (o55fs.pending.size > 1) step(); o55fs.pending.get('two-b').rest = {}; o55fs.pending.delete('two-b'); }
			let during = 0; for (let n = 0; n < 50 && o55fs.pending.size && o55fs.idleJob && m.idle.length; n++) { const was = m.log.length; step(); if (o55fs.idleJob) during += m.log.length - was; }
			all(); return { early, during, drawn: drawn.length, thrown: thrown.length, job: o55fs.idleJob, known: m.workspaces.filter((w) => m.HEIGHTS.standing.has(w.id)).length, ready: m.ready.length, waits: m.idle.length };
		};
		const done = { early: 1, during: 0, thrown: 0, job: null, known: 5, ready: 1, waits: 0 };
		assert.deepEqual(chapter('normal'), { ...done, drawn: 3 }, 'a chapter is measured before its other lists are drawn, not while they are, and to the end afterwards');
		assert.deepEqual(chapter('cleared'), { ...done, drawn: 0 }, 'if the timer that starts the drawing is lost, every page still becomes known');
		assert.deepEqual(chapter('never set'), { ...done, drawn: 0 }, 'so it does if that timer was never set');
		assert.deepEqual(chapter('redrawn'), { ...done, drawn: 2 }, 'a redraw that draws the last waiting list itself ends the drawing too, and the measuring goes on');
		assert.deepEqual(chapter('throws'), { ...done, drawn: 2, thrown: 1 }, 'a list that cannot be drawn is tried once, its error is not hidden, and the measuring goes on'); }
	{ const m = make(); m.open('here'); m.paint(); m.o55fs.idleJob = {}; m.rest();
		assert.deepEqual([m.log, m.M.copies, m.M.serial, m.idle.length], [[], 0, 0, 0], 'while the chapter that was pressed is still being drawn nothing is measured, copied or drawn for it, and nothing asks again');
		m.o55fs.idleJob = null; m.HEIGHTS.go(); m.rest(); assert.deepEqual([m.log.length, m.ready.length], [12, 1], 'when its last list is in, the measuring goes on and gets through');
		m.HEIGHTS.pages.clear(); m.HEIGHTS.standing.clear(); m.HEIGHTS.go(); for (let i = 0; i < 3; i++) m.idle.shift().fn(); m.log.length = 0; m.open('there'); m.o55fs.idleJob = {}; m.paint(); m.rest(); assert.deepEqual([m.log, m.idle.length], [[], 0], 'a press in the middle of the measuring ends it until the new chapter is drawn'); }
	{ const m = make(); m.open('here'); m.paint(); for (let i = 0; i < 3; i++) m.idle.shift().fn(); m.open('there'); m.paint(); m.rest();
		assert.deepEqual([m.log.slice(0, 3), m.log.length, m.M.copies, m.M.serial], [['one-a', 'far', 'one-b'], 12, 7, 7], 'going to another chapter throws no measuring away: the chapter now open comes first, then the page that was begun goes on from where it stood, and every page is drawn and copied once');
		assert.equal(m.HEIGHTS.begun.size, 0, 'and when all is measured no copy is held'); }
	for (let begun = 0; begun <= 24; begun++) { const m = make(), steps = (more) => { for (let i = 0; i < more && m.idle.length; i++) m.idle.shift().fn(); };
		m.open('here'); m.paint(); steps(begun); m.open('there'); m.paint(); m.log.length = 0;
		let waits = 0; while (!m.HEIGHTS.standing.has('far')) { m.idle.shift().fn(); waits++; }
		assert.deepEqual([waits <= 3, m.log.filter((x) => x !== 'far')], [true, []], `pressed after ${begun} steps in the chapter before it: until the pressed chapter's page is known no step serves another one`);
		m.open('last'); m.paint(); waits = 0; while (!m.HEIGHTS.standing.has('off')) { m.idle.shift().fn(); waits++; }
		m.rest(); assert.deepEqual([waits <= 3, m.M.copies, m.M.serial, m.HEIGHTS.begun.size], [true, 7, 7, 0], 'nor after the next press, and in the end every page was drawn and copied once and none is held'); }
	{ const m = make(); m.open('here'); m.paint(); for (let i = 0; i < 3; i++) m.idle.shift().fn(); m.open('there'); m.paint(); m.HEIGHTS.through(m.sc, 100); assert.deepEqual([m.log, m.height('far')], [['one-a', 'far'], 700], 'a wheel in the new chapter measures what it needs, not the page that was begun');
		m.open('here'); m.paint(); m.log.length = 0; m.HEIGHTS.through(m.sc, 100); assert.deepEqual([m.log, m.height('one'), m.HEIGHTS.begun.has('one')], [['one-b'], REAL.one, false], 'which is still half done when the reader comes back: a wheel lays out only what is left of it, and its copy is let go'); }
	for (const [what, change] of [['setting', (m) => { m.M.state.settings.x = 9; }], ['look', (m) => m.change('data-theme', 'other')]]) { const m = make(); m.open('here'); m.paint(); for (let i = 0; i < 3; i++) m.idle.shift().fn(); m.open('there'); m.paint(); change(m); m.M.real.one = 2222; m.idle.shift().fn();
		assert.deepEqual([...m.HEIGHTS.begun.keys()], ['far'], `a ${what} changed: what was half measured before it is let go at the next step and the open chapter comes first`); m.open('here'); m.paint(); m.rest(); assert.equal(m.height('one'), 2222); }
	{ const m = make(); m.open('here'); m.paint(); m.M.asks = 'one'; for (let i = 0; i < 3; i++) m.idle.shift().fn(); m.open('there'); m.M.fonts = 'loaded'; m.M.real.one += 40; m.log.length = 0; m.on.loadingdone(); m.paint(); m.open('here'); m.paint(); m.rest();
		assert.deepEqual([m.log.filter((x) => x.startsWith('one')), m.height('one')], [['one-a', 'one-b'], REAL.one + 40], 'a page left half measured while a font was on its way starts again when the font is there'); }
	{ const m = make(); m.open('here'); m.o55fs.pending.add('one-a'); m.paint(); for (let i = 0; i < 3 && m.idle.length; i++) m.idle.shift().fn();
		assert.deepEqual([m.log, m.M.copies, m.idle.length], [['one-a'], 1, 1], 'until the drawing of the other lists is asked for, the chapter that was pressed is measured');
		m.o55fs.idleJob = {}; m.rest(); assert.deepEqual([m.log, m.idle.length, [...m.HEIGHTS.begun.keys()]], [['one-a'], 0, ['one']], 'from then on nothing more is measured, and what was measured is kept');
		m.HEIGHTS.through(m.sc, 100); assert.deepEqual([m.log, m.M.copies, m.height('one')], [['one-a', 'one-b'], 1, REAL.one], 'a key or a wheel in that time lays out only what is left'); }
	{ const m = make(); m.open('here'); m.M.state.workspace = 'three'; m.paint(); m.settle();
		assert.deepEqual(m.log.filter((x) => x.endsWith('-a')), ['three-a', 'four-a', 'five-a', 'one-a', 'two-a'], 'opened further down, that page and those below it come first'); }
	{ const m = make(); m.open('here'); m.paint(); m.open('there'); m.log.length = 0; m.rest(); assert.deepEqual(m.log, [], 'leaving a chapter ends what it still had to measure'); m.paint(); for (let i = 0; i < 3; i++) m.idle.shift().fn(); assert.deepEqual(m.log, ['far'], 'the chapter now open comes first'); }
	{ const m = make(); m.open('here'); m.paint(); m.settle(); m.M.state.settings.x = 2; m.M.text.four = 'x'; m.M.seq++; m.mode('in-place');
		assert.equal(m.workspaces.every((w) => m.HEIGHTS.known(w)), true, 'a redraw in place keeps the heights that stand, so nothing moves under the reader'); }
	{ const m = make(); m.open('here'); m.HEIGHTS.ask('three-a'); assert.deepEqual(m.log, [], 'a jump that opens the chapter measures nothing between the press and the first frame');
		m.paint(); m.HEIGHTS.ask('three-b'); assert.deepEqual([m.log, m.height('three'), m.height('four')], [['one', 'two', 'three'], 3000, 0], 'a later jump measures the pages on its way, and no more');
		m.HEIGHTS.ask(null); assert.deepEqual(m.log, ['one', 'two', 'three', 'four', 'five'], 'one that can go anywhere measures the rest'); }
	{ const m = make(); m.open('here'); m.mount('one'); m.log.length = 0;
		assert.equal(m.HEIGHTS.through(m.sc, 3000), 0, 'a wheel down adds nothing above the view');
		assert.deepEqual(m.log, ['one', 'two', 'three'], 'it measures the pages it crosses down to the new view\'s foot, not the one after');
		m.log.length = 0; m.HEIGHTS.through(m.sc, 3000); assert.deepEqual(m.log, [], 'the same way again costs nothing');
		m.HEIGHTS.through(m.sc, 1e9); assert.deepEqual(m.log, ['four', 'five'], 'a wheel past the end measures all of it'); }
	const first = readFileSync(new URL('46-first-screen.js', KIT), 'utf8'), draws = (m) => new Function('HEIGHTS', 'mountContinuousWorkspace', `${first.match(/\nfunction o55fsMountEdge\([\s\S]*?\n\}\n/)[0]}\nreturn o55fsMountEdge;`)(m.HEIGHTS, (id) => { m.mount(id); })(
		{ clientHeight: VIEW, querySelectorAll: () => m.workspaces.map(({ id }) => ({ dataset: { workspaceMounted: 'false', continuousWorkspaceBody: id }, closest: () => ({ offsetHeight: HEAD + m.height(id) }) })) }, true);
	for (const [five, crossed] of [[800, ['five', 'four']], [2 * VIEW - HEAD, ['five', 'four']], [2 * VIEW - HEAD + 1, ['five']]]) { const m = make(); m.M.view = VIEW; m.M.real.five = five; m.open('here'); m.paint(); m.log.length = 0; m.HEIGHTS.through(m.sc, Infinity);
		assert.deepEqual([m.log, m.height('three')], [crossed, 0], `End measures from the end upwards what its landing draws, two views, and nothing of what it jumps over (last page ${five} px)`);
		m.log.length = 0; m.HEIGHTS.through(m.sc, Infinity); assert.deepEqual(m.log, [], 'the same way again costs nothing');
		draws(m); assert.deepEqual([m.log.filter((what) => !what.startsWith('mount ')), m.log[0]], [[], 'mount five'], 'and what the landing then draws is no more than was measured'); }
	{ const m = make(); m.M.view = VIEW; m.open('here'); m.paint(); m.M.scroll = 5 * HEAD; m.log.length = 0; m.HEIGHTS.through(m.sc, Infinity); assert.deepEqual(m.log, ['five', 'four'], 'also where the reader already stands at the end of a page nobody has measured'); }
	const publishing = (mode = 'user', busy = {}, native = 0, zoom = 1) => {
		const m = make(), writes = [], size = m.bodies.get('three').style;
		m.open('here'); m.mount('four'); m.paint();
		m.page.place.mode = mode;
		Object.assign(m.page, { pendingScroll: null, o55Landing: null, o55fsEdge: null, o55fsEdgeHeld: null, o55fsLandStep: null, ...busy });
		m.M.scroll = 3 * HEAD + 1800 + 172;
		m.M.zoom = zoom;
		let height = '1800px';
		Object.defineProperty(size, 'minHeight', { get: () => height, set: h => { height = h; m.M.scroll += native; } });
		Object.defineProperty(m.sc, 'scrollTop', { get: () => m.M.scroll });
		m.page.o55pWrite = (sc, top) => { assert.equal(sc, m.sc); writes.push(top - m.M.scroll); m.M.scroll = top; };
		const headings = m.sc.querySelectorAll;
		m.sc.querySelectorAll = () => headings().map(h => ({ getBoundingClientRect: () => { const box = h.getBoundingClientRect(); return { ...box, top: box.top * zoom }; } }));
		const row = () => m.bodies.get('four').getBoundingClientRect().top;
		m.page.o55pPick = () => ({ getBoundingClientRect: () => ({ top: row() * zoom }) });
		const publish = h => m.HEIGHTS.place([[m.workspaces[2], { height: h }]]);
		return { ...m, row, writes, publish };
	};
	{ const m = make(), part = (id, skipped) => ({ dataset: { sectionId: id }, own: 1, skipped, shown: 0 });
		m.open('here'); m.mount('one'); m.paint();
		const visible = part('one-a', false), skipped = part('one-b', true);
		m.bodies.get('one').parts = [visible, skipped];
		m.HEIGHTS.ask(null);
		assert.deepEqual([visible.own, skipped.own, visible.shown, skipped.shown], [REAL.one / 2, REAL.one / 2, 0, 1], 'size both sections but only force layout for the one the browser skipped');
		m.paint(); m.paint();
		assert.deepEqual([visible.skipped, skipped.remembered], [false, REAL.one / 2], 'the visible section never loses its layout while the skipped one remembers the new height'); }
	for (const kind of ['read', 'control']) {
		const m = publishing('hold');
		const el = m.page.o55pPick(), offset = m.row();
		m.page.place.anchor = { el, offset, kind };
		m.page.o55pPick = () => assert.fail('a held row has already been chosen');
		m.publish(823);
		assert.deepEqual([m.row(), m.writes], [offset, [-977]], 'the held ' + kind + ' stays in place as soon as the size changes, before the resize observer');
		m.page.place.correct();
		assert.deepEqual(m.writes, [-977], 'the later resize observation cannot compensate twice');
	}
	for (const [height, native, zoom] of [[823, 0, 1], [2300, 0, 1.25], [823, -7, 1.5], [823, -977, 1]]) {
		const m = publishing('user', {}, native, zoom);
		m.M.scroll -= 40;
		const afterKey = m.row(), remaining = height - 1800 - native;
		m.publish(height);
		assert.deepEqual([m.row(), m.writes, m.page.place.mode], [afterKey, remaining ? [remaining] : [], 'user'], 'before a hold keep the key step and take out only the change above the row at ' + zoom + 'x with ' + native + ' already taken out');
	}
	for (const zoom of [1, 1.25, 1.5]) {
		const m = publishing('user', {}, 0, zoom), el = m.page.o55pPick();
		m.sc.contains = target => target === el;
		let picks = 0;
		m.page.o55pPick = () => { picks++; return el; };
		m.page.o55pWrite = (sc, top) => { m.M.scroll = Math.round(top * zoom) / zoom; };
		const at = m.row();
		for (let i = 1; i <= 4; i++) {
			m.publish(1800 - i * 244.3125 / zoom);
			m.page.place.correct();
			assert.ok(Math.abs(m.row() - at) * zoom <= 1, 'separate height changes keep the first position within a screen pixel at ' + zoom + 'x, change ' + i);
		}
		assert.equal(picks, 1, 'the first position survives the writes that correct it');
		m.M.scroll -= 40;
		const moved = m.row();
		m.publish(1800 - 4 * 244.3125 / zoom + 80);
		assert.deepEqual([picks, m.row()], [2, moved], 'an actual scroll starts a new reading before the next height change');
		m.sc.contains = () => false;
		m.publish(1800);
		assert.equal(picks, 3, 'a removed row must be replaced even when the scroll position did not change');
	}
	for (const mode of ['hold', 'nav', 'free']) {
		const m = publishing(mode); m.publish(823);
		assert.deepEqual(m.writes, [], 'the height change does not take over ' + mode);
	}
	for (const key of ['pendingScroll', 'o55Landing', 'o55fsEdge', 'o55fsEdgeHeld', 'o55fsLandStep', 'going']) {
		const m = publishing('user', { [key]: {} }); if (key === 'going') m.HEIGHTS.going = {};
		m.publish(823);
		assert.deepEqual(m.writes, [], 'the height change leaves the landing to ' + key);
	}
	{ const m = publishing(); m.M.real.three = 823;
		const delta = m.HEIGHTS.through(m.sc, -1000);
		assert.deepEqual([delta, m.writes], [-977, []], 'a wheel crossing applies the difference itself exactly once'); }
	{ const m = make(); m.open('here'); m.mount('four'); m.M.scroll = 3 * HEAD + 200; m.log.length = 0;
		const row = m.bodies.get('four').getBoundingClientRect().top, added = m.HEIGHTS.through(m.sc, -1000);
		assert.deepEqual([m.log, added, m.bodies.get('four').getBoundingClientRect().top - row], [['four', 'three'], 3000, 3000], 'a wheel up measures the page that reaches above the view and those it crosses, and says how far they push the view down'); }
	{ const m = make(); m.open('here'); m.mount('one'); assert.deepEqual(m.log, ['mount one'], 'a page drawn while the chapter opens is not measured first');
		m.paint(); m.log.length = 0; m.mount('two'); assert.deepEqual(m.log, ['two', 'mount two'], 'a later page still unknown is measured before it is drawn, so the document is never too short');
		m.rest(); m.log.length = 0; m.mount('three'); assert.deepEqual(m.log, ['mount three'], 'a known one is just drawn'); }
	{ const m = make({ size: false }); assert.equal(m.HEIGHTS.standIn(), 1080, 'before Settings has ever had a size, what nobody has measured stands one window high'); m.M.resize(1000, VIEW); assert.equal(m.HEIGHTS.standIn(), VIEW, 'then one view high'); m.M.resize(0, 0); assert.equal(m.HEIGHTS.standIn(), VIEW, 'also for a chapter drawn while Settings is closed'); }
	const pieces = (most, shares, fits = () => true) => { const live = [], body = 'the whole page', forward = new Function('o55hMeasure', 'o55hFontsComing', `${code.match(/\nfunction o55hForward\([\s\S]*?\n\}\n/)[0]}\nreturn o55hForward;`)((work, parts) => { live.push(parts[0] === body ? body : parts.length); parts.forEach((part) => work.sizes.set(part, 1)); return { height: 1, read: [], fits: fits(live.length) }; }, () => false);
		const work = { copy: {}, body, left: Array.from({ length: shares }, (_, n) => [`${n}a`, `${n}b`]), sizes: new Map(), read: new Map() }; for (let n = 0; n < 99 && work.copy && work.left.length; n++) forward(work, most); return [live, work.copy, work.parted]; };
	assert.deepEqual(pieces(undefined, 3), [[2, 2, 2], {}, undefined], 'ahead of time a page is laid out one share after the other');
	assert.deepEqual(pieces(12, 30), [[24, 24, 12], {}, undefined], 'while the reader waits it is twelve shares at a time');
	assert.deepEqual([pieces(12, 12), pieces(Infinity, 30)], [[['the whole page'], {}, undefined], [['the whole page'], {}, undefined]], 'and a page no larger than that, or one that is needed in this very task, all at once');
	assert.deepEqual(pieces(12, 30, () => false), [[24], null, false], 'a page whose parts don\'t add up is let go at the first one, to be laid out whole');
	const going = (by, options) => { const m = make(options); m.open('here'); m.paint(); m.landed = []; m.log.length = 0;
		m.land = (way) => { const known = m.log.length; m.landed.push([way, m.HEIGHTS.through(m.sc, way), m.log.length - known]); };
		m.later = m.HEIGHTS.reach(m.sc, by, m.land); m.did = () => m.log.length + m.M.copies + m.M.serial; return m; };
	{ const m = going(3000), once = make(); once.open('here'); once.paint(); once.HEIGHTS.through(once.sc, 3000);
		assert.deepEqual([m.later, m.did(), m.landed, m.tasks.length], [true, 0, [], 1], 'a long wheel over pages nobody knows measures nothing in its own task');
		const most = []; while (m.tasks.length) { const was = m.did(); m.task(); most.push(m.did() - was); }
		assert.deepEqual([Math.max(...most), m.log, m.landed], [1, once.log, [[3000, 0, 0]]], 'then, when a piece takes longer than a task may, one piece a task, the same pages as at once, and it lands once, with nothing left to measure');
		assert.deepEqual(m.workspaces.map((w) => m.height(w.id)), once.workspaces.map((w) => once.height(w.id)), 'on the same heights');
		assert.deepEqual([m.HEIGHTS.reach(m.sc, 3000, m.land), m.tasks.length, m.landed.length], [false, 0, 1], 'the same way again is known, so the caller lands in its own task'); }
	{ const asked = [], m = going(3000, { scheduler: asked }), most = []; m.M.piece = 30; while (m.tasks.length) { const was = m.did(); m.task(); most.push(m.did() - was); }
		assert.deepEqual([most, m.log, m.landed.length], [[3, 3, 3, 0], ['one', 'two', 'three'], 1], 'short pieces share a task until its 80 ms are over, and what is left then, the landing too, gets the next one');
		assert.deepEqual([...new Set(asked)], ['user-blocking'], 'the browser is told that the reader waits for it, so no background work comes in between'); }
	{ const m = going(3000), most = []; m.M.piece = 10; while (m.tasks.length) { const was = m.did(); m.task(); most.push([m.did() - was, m.landed.length]); }
		assert.deepEqual(most, [[8, 0], [1, 0], [0, 1]], 'the landing never shares a task with a measurement, however short, for it draws the view itself'); }
	{ const m = going(Infinity); assert.deepEqual([m.later, m.did()], [true, 0], 'End waits the same way'); while (m.tasks.length && !m.landed.length) m.task();
		assert.deepEqual([m.landed, m.log], [[[Infinity, 0, 0]], ['five', 'four']], 'for what its landing draws, and lands on it with nothing left to measure');
		m.rest(); assert.deepEqual([m.workspaces.map((w) => m.height(w.id)), m.ready.length], [Object.values(REAL), 1], 'what lies above is measured after that, as ever'); }
	{ const m = going(Infinity); m.task(); m.input.wheel({ isTrusted: true, deltaY: 100 }); assert.equal(m.landed.length, 0, 'a wheel down leaves End waiting'); m.HEIGHTS.going.by += 100; m.input.wheel({ isTrusted: true, deltaY: -100 }); assert.deepEqual([m.landed.map(([way]) => way), m.log], [[Infinity], ['five', 'four']], 'one up lands it first'); }
	{ const m = going(3000); m.task(); m.task(); const idle = m.idle.length; m.rest(); assert.deepEqual([m.log.length, idle], [0, 1], 'the measuring ahead rests in that time'); while (m.tasks.length) m.task(); assert.equal(m.idle.length, 1, 'and goes on after the landing'); m.rest(); assert.equal(m.ready.length, 1); }
	for (const [what, type, event] of [['a key', 'keydown', {}], ['a press', 'pointerdown', {}], ['a touch', 'touchstart', {}], ['a wheel back', 'wheel', { deltaY: -100 }], ['a sideways wheel', 'wheel', { deltaY: 0 }]]) { const m = going(3000); m.task(); m.task(); m.task();
		m.input[type]({ isTrusted: false, ...event }); assert.equal(m.landed.length, 0, `${what} made by a script changes nothing`);
		m.input[type]({ isTrusted: true, ...event }); assert.deepEqual([m.landed.map(([way]) => way), m.log], [[3000], ['one', 'two', 'three']], `${what} that comes before the landing finds the page landed`);
		while (m.tasks.length) m.task(); assert.equal(m.landed.length, 1, 'and it isn\'t landed twice'); }
	{ const m = going(1000); m.task(); m.input.wheel({ isTrusted: true, deltaY: 2000 }); assert.equal(m.landed.length, 0, 'a wheel the same way ends nothing'); m.HEIGHTS.going.by += 2000; while (m.tasks.length) m.task();
		assert.deepEqual([m.landed, m.log], [[[3000, 0, 0]], ['one', 'two', 'three']], 'it goes with the first one, as far as both together'); }
	{ const m = going(3000); m.task(); m.task(); m.task(); m.M.state.settings.x = 9; m.M.text.one = 'x'; m.M.real.one = 2222; m.task(); assert.deepEqual([m.landed.length, m.height('one'), m.tasks.length], [1, 2222, 0], 'a setting that changes in that time ends the waiting: it lands at once, on the new heights'); }
	{ const m = going(3000); m.task(); m.open('there'); while (m.tasks.length) m.task(); m.input.keydown({ isTrusted: true }); assert.equal(m.landed.length, 0, 'a landing meant for one chapter never happens in the next'); }
	{ const m = going(3000); m.task(); m.sc.gone = true; m.input.keydown({ isTrusted: true }); assert.equal(m.landed.length, 0, 'nor on a page that was replaced'); }
	{ const m = going(-3000); assert.equal(m.later, false, 'at the top a wheel up has nothing to measure'); }
	{ const m = make(); let n = 0; m.PM51.rowOwners.live = () => ({ outerHTML: `row ${n++}` }); m.M.text.one = 'id="live"'; m.open('here'); m.paint(); let landed = 0; m.HEIGHTS.reach(m.sc, 3000, () => { landed++; }); for (let i = 0; i < 40 && m.tasks.length; i++) m.task();
		assert.deepEqual([landed, m.tasks.length], [1, 0], 'a row that is drawn differently every time can\'t keep the reader waiting: each page is measured once, then it lands'); }
	{ const m = make({ size: false }); m.open('here'); m.paint(); m.rest(); assert.deepEqual([m.log, m.HEIGHTS.through(m.sc, 3000)], [[], 0], 'Settings that isn\'t on screen measures nothing');
		m.M.resize(1000, VIEW); m.paint(); m.rest(); assert.equal(m.log.length, 12, 'and owes it once it is'); }
	{ const m = make(), box = (top, h) => ({ top, bottom: top + h, height: h, width: h ? 800 : 0 }), rows = m.rows([box(0, 0), box(300, 48), box(0, 0), box(348, 129), box(0, 0)], 300, (v) => v);
		assert.deepEqual(rows, [0, 0, 48, 48, 177, 177], 'a row that doesn\'t apply takes the place of the next one and adds nothing');
		assert.deepEqual([m.HEIGHTS.rowAt(rows, 0), m.HEIGHTS.rowAt(rows, 47), m.HEIGHTS.rowAt(rows, 48), m.HEIGHTS.rowAt(rows, 176), m.HEIGHTS.rowAt(rows, 9999), m.HEIGHTS.rowAt(rows, -5), m.HEIGHTS.rowAt([0], 50)], [1, 1, 3, 3, 5, 0, 0], 'the row at a height is found by where rows really start'); }
	{
		const all = (node) => node.children.flatMap((child) => [child, ...all(child)]);
		let boxes = null, zoom = 1;
		const el = (name, { own = 0, pad = 0, margin = 0, line = 0, inline = false, limit = 0, side = false, fit = 0, section = false, closed = false } = {}, ...children) => {
			const style = { held: false, closed: false, size: [0, 0], least: 0, set minHeight(value) { style.least = parseFloat(value); boxes = null; }, set contain(value) { style.closed = value === 'layout'; boxes = null; }, set contentVisibility(value) { style.held = value === 'hidden'; boxes = null; }, set containIntrinsicSize(value) { style.size = value.split(' ').map((side) => Math.floor(parseFloat(side) * zoom * 64) / 64); if (style.size.length === 1) style.size.push(style.size[0]); boxes = null; } };
			const node = { name, children, style, pad, inline, limit, up: null, dataset: section ? { sectionId: name } : {}, matches: (q) => q === '[data-section-id] > .setting-list' && name === 'list', contains: (other) => { for (let at = other; at; at = at.up) if (at === node) return true; return false; },
				get parentElement() { return node.up; }, closest: (q) => { for (let at = node; at; at = at.up) if (q === '[data-section-id]' ? at.dataset.sectionId : at.closed) return at; return null; }, closed,
				querySelectorAll: (q) => all(node).filter((child) => q === '*' || child.dataset.sectionId), querySelector: () => children.find((child) => child.name === 'list') || null,
				lay: (top, given) => { let y = top + pad, tallest = 0, out = 0; const width = fit ? 2 * pad + (style.held ? style.size[0] : fit) : given;
					if (style.held) y += node.up.limit && !style.least ? 0 : style.size[1]; else for (const child of children) { const [height, reach] = child.lay(side ? top + pad : y + out, side ? given / 2 : width - 2 * pad); tallest = Math.max(tallest, height + reach); if (!side) { y += out + height; out = reach; } }
					if (pad || own || style.closed) { y += out; out = 0; }
					const full = y - top + pad + (style.held ? 0 : own + (side ? tallest : 0)), height = limit ? Math.min(limit, full) : full; boxes.set(node, { top, left: 0, bottom: top + height, height, width }); return [height, Math.max(margin, out) + (style.held || style.closed ? 0 : line)]; },
				getBoundingClientRect: () => { if (!boxes) { boxes = new Map(); let top = node; while (top.up) top = top.up; top.lay(0, 800); } if (!boxes.has(node)) throw new Error(`${name} is read inside a held part`); return boxes.get(node); } };
			children.forEach((child) => { child.up = node; }); return node; };
		const many = (n, make) => Array.from({ length: n }, (x, i) => make(i)), leaves = (n) => many(n, () => el('leaf')), rows = (n) => many(n, (i) => el(`row-${i}`, { own: [48, 70, 129][i % 3], pad: 3 }, ...leaves(11)));
		const list = (id, n, words = 4, notes = 0) => el(id, { section: true, pad: 12 }, el('head', { own: 44 }, ...leaves(words)), el('list', { pad: 1 }, ...rows(n)), ...many(notes && 1, () => el('foot', { own: 30 }, ...leaves(notes))));
		const attached = [], kit = new Function('root', 'getComputedStyle', 'o55pZoom', `${code.match(/\nfunction o55hRows\([\s\S]*?(?=\nfunction o55hStart\()/)[0]}\nreturn { shares: o55hShares, measure: o55hMeasure, most: O55H_NODES };`)({ querySelector: () => ({ append: (copy) => attached.push(copy) }) }, (node) => ({ display: node.inline ? 'inline-flex' : 'block', ...Object.fromEntries(['Top', 'Bottom', 'Left', 'Right'].map((edge) => ['padding' + edge, `${node.pad / zoom}px`])) }), () => zoom);
		const costs = [], skeleton = [], spread = (node) => 1 + (node.style.held ? 0 : node.children.reduce((sum, child) => sum + spread(child), 0));
		const run = (body, shares) => { const sizes = new Map(), read = new Map(), copy = { remove: () => attached.splice(attached.indexOf(copy), 1) }; let last = null; costs.length = skeleton.length = 0;
			for (const share of shares) { last = kit.measure({ copy, body, sizes }, share); if (!last.fits) return 'does not fit'; last.read.forEach(([id, section]) => { assert.equal(read.has(id), false, `${id} is read once`); read.set(id, section); }); costs.push(share.reduce((sum, part) => sum + part.querySelectorAll('*').length + 1, 0)); skeleton.push(spread(body) - costs.at(-1)); }
			return { height: last.height, sections: Object.fromEntries([...read].sort(([a], [b]) => (a < b ? -1 : 1))) }; };
		const page = () => el('body', {}, list('a', 4), list('b', 40), list('e', 6, 40, 60), el('manager', { section: true, pad: 8 }, el('split', { side: true }, el('roster', { pad: 5 }, ...rows(9)), el('detail', { pad: 2 }, ...many(6, (i) => el(`card-${i}`, { pad: 10 + i, own: 7 }, ...rows(5)))))), el('more', { closed: true }, el('inside', { section: true, own: 30 }, ...leaves(8))), list('c', 1), list('d', 2));
		const one = page(), parted = page(), whole = run(one, [[one]]), shares = kit.shares(parted), byParts = run(parted, shares);
		assert.equal(whole.sections.b.rows.length, 41); assert.deepEqual([Object.keys(whole.sections), whole.sections.b.rows.slice(0, 5)], [['a', 'b', 'c', 'd', 'e', 'manager'], [1, 55, 131, 266, 320]]);
		assert.deepEqual(byParts, whole, 'a page laid out part by part has the height, the sections and the row places of the page laid out whole: long lists, two columns side by side, closed details');
		assert.deepEqual([shares.length > 5, costs.every((n) => n <= kit.most), shares.some((share) => share.length > 1)], [true, true, true], 'no part of the work is bigger than its limit, and small parts share one');
		assert.equal(Math.max(...skeleton) < 60, true, `what is finished stands as one box, so the rest of the page adds little to a step: ${skeleton}`);
		for (zoom of [1.1, 1.25, 0.9]) { const again = page(), at = run(again, [[again]]); assert.deepEqual(run(parted, shares), at, `also with the text at ${zoom}`); } zoom = 1;
		assert.equal(attached.length, 0, 'the copy is gone after each');
		const small = el('body', {}, list('a', 3)); assert.deepEqual(kit.shares(small), [[small]], 'a page below the limit is one part');
		const odd = ({ last = 0, each = 0, ...o } = {}) => el('odd', o, ...many(4, (i) => el('group', { own: 20, margin: i === 3 ? last || each : each }, ...leaves(20)))), plain = () => el('plain', { own: 10 }, ...leaves(80)), fits = (body) => run(body, kit.shares(body)) !== 'does not fit';
		for (const [name, build] of [['a margin that reaches out of its part', () => el('body', {}, odd({ last: 9 }), plain())], ['every margin', () => el('body', {}, odd({ last: 9, each: 4 }), plain(), odd({ each: 7 }), plain())],
			['a margin in the lower of two columns, where the page stays as high as it was,', () => el('body', {}, el('split', { side: true }, el('tall', { own: 3000 }, ...leaves(80)), el('low', {}, odd({ last: 24 }), plain())))],
			['what stands in a line of text', () => el('body', {}, el('more', {}, odd({ line: 5, inline: true }), plain()), plain())], ['a list that shows only part of itself', () => el('body', {}, el('roster', { limit: 150 }, ...many(5, () => el('entry', { own: 40, pad: 5 }, ...leaves(30)))), plain())],
			['a margin that reaches out of finished containers, one in the other,', () => el('body', {}, el('outer', {}, el('wrap', {}, plain(), odd({ last: 6 }))), plain(), plain())]]) { const body = build(), other = build(); assert.deepEqual(run(body, kit.shares(body)), run(other, [[other]]), `${name} counts`); }
		assert.deepEqual([0, 3].map((line) => fits(el('body', {}, el('split', { side: true }, el('tall', { own: 3000 }, ...leaves(80)), el('low', {}, odd({ line }), plain()))))), [true, false], 'a part that lines its neighbour up by its contents is noticed, also where the page stays as high as it was');
		assert.deepEqual([0, 5].map((more) => { const body = el('body', {}, odd({ fit: 300.5, pad: 4, own: 1 }), plain()), [first, second] = body.children, lay = first.lay; first.lay = (top, given) => { const height = lay(top, given); boxes.get(first).width += second.style.held ? 0 : more; return height; }; return fits(body); }), [true, false], 'a part whose width follows what stands beside it is noticed');
	}
	console.log('PASS FO-265 the owner of undrawn heights: measured after the first frame, one bounded part a step, once per content and look, other chapters ahead and only while nothing else happens; asked first by every jump, wheel and mount; nothing while Settings is closed');
}
{
	const shot = (waiting, height, places) => ({ waiting, height, places: new Map(Object.entries(places)) }), ok = (o) => listFinishVerdict([{ ch: 'code', where: 2.5, late: false, samples: [shot(4, 9000, { a: 0, b: 700 }), shot(1, 9000, { a: 0, b: 700.6, c: 2100 }), shot(0, 9000, { a: 0, b: 700, c: 2100 })], ...o }], 'basic-dark normal')[0];
	assert.equal(ok({}).ok, true, `lists that finish in place pass: ${ok({}).detail}`);
	const pushed = ok({ samples: [shot(2, 9000, { a: 0, b: 700 }), shot(0, 9000, { a: 0, b: 704 })] });
	assert.deepEqual([pushed.ok, /b at fill 1, 4 px/.test(pushed.detail)], [false, true], 'a row that a finished list pushes 4 px fails, by name');
	const taller = [shot(2, 9000, { a: 0 }), shot(0, 9040, { a: 0 })];
	assert.deepEqual([ok({ where: 'end', samples: taller }).ok, ok({ samples: taller }).ok], [false, true], 'a page that grows as its lists finish fails once every page is measured, but not while pages below are still being measured');
	assert.deepEqual([ok({ samples: [shot(0, 9000, { a: 0 })] }).ok, ok({ samples: [shot(3, 9000, { a: 0 }), shot(1, 9000, { a: 0 })] }).ok, ok({ samples: [] }).ok], [false, false, false], 'a page with nothing to finish, one that never finished and one never sampled prove nothing');
	assert.deepEqual([ok({ late: true, samples: [shot(0, 9000, { a: 0 })] }).ok, ok({ late: true }).ok], [true, false], 'the neighbour, a complete page, passes only when it really was complete');
	const drawn = (y, places = { a: 0 }) => ({ ...shot(y === 710 ? 2 : 0, 9000, places), inView: new Map([['b', y]]) });
	assert.deepEqual([ok({ samples: [drawn(710), drawn(700)] }).ok, /b, as drawn in the view, at fill 1, -10 px/.test(ok({ samples: [drawn(710), drawn(700)] }).detail)], [false, true], 'a section that slides 10 px while it is in the view fails, though its place in the layout stays');
	{ const styles = new Map(), node = (parentElement, transform) => { const n = { parentElement, getBoundingClientRect: () => ({ top: 510 }) }; styles.set(n, { transform }); return n; }, sc = node(null, 'none'), block = node(sc, 'slid'), row = node(block, 'none');
		const top = new Function('getComputedStyle', 'DOMMatrixReadOnly', `return ${layoutTop}`)((n) => styles.get(n), class { constructor(css) { assert.equal(css, 'slid'); this.m42 = 10; } });
		assert.deepEqual([top(row, sc), top(block, sc), top(node(sc, 'none'), sc)], [500, 500, 510], 'a slide still to come, of the row or of the section around it, is not a place in the layout'); }
	console.log('PASS FO-265 finished lists: every section and row is compared after each fill, and the page\'s height once all of it is measured');
}
{
	const at = (rows, top = 4000) => ({ top, rows }), ok = (o) => shortWheelVerdict([{ views: 4, by: 100, pending: 20, held: 2, before: at({ a: 10, b: 80, c: 150 }), after: at({ b: -20, c: 50, d: 120 }, 4100), ...o }], 'basic-dark normal')[0];
	assert.equal(ok({}).ok, true, `rows that move the wheel's 100 px pass: ${ok({}).detail}`);
	assert.equal(ok({ by: -300, after: at({ a: 310, b: 380, c: 450 }, 3700) }).ok, true, 'so do rows a wheel up brings down 300 px');
	const thrown = ok({ before: at({ a: 500, b: 570 }), after: at({ a: 4, b: 74 }, 4100) });
	assert.equal(thrown.ok, false, 'a 100 px wheel that moves the rows 496 px fails');
	assert.match(thrown.detail, /moved -496 px for a 100 px wheel, -396 px off/, 'and says how far off they went');
	assert.equal(ok({ after: at({ a: -90, b: -20, c: 90 }, 4100) }).ok, false, 'rows that come apart fail even when most move the right distance');
	assert.equal(ok({ after: at({ x: 0 }) }).ok, false, 'a view that keeps no row fails');
	assert.equal(ok({ pending: 0 }).ok, false, 'a page with nothing left to fill proves nothing');
	assert.equal(ok({ held: 0 }).ok, false, 'nor does a wheel after the fill has run');
	console.log('PASS FO-265 C2 short wheel: the rows move the short wheel\'s own distance, together, while the long wheel\'s fill still waits');
}
{
	const frames = (...holes) => [{ at: 900, top: 2000, hole: 60 }, ...holes.map(([dt, top, hole]) => ({ at: 1000 + dt, top, hole }))];
	const base = { under: 900, view: 900, pending: 9, held: 3, wheels: [500, 1000], frames: frames([10, 2000, 60], [90, 5000, 107], [120, 5000, 107]), film: { settled: 15, seen: [{ dt: 20, bands: 16 }, { dt: 120, bands: 15 }, { dt: 160, bands: 15 }] } };
	const v = (o) => twoWheelVerdict({ ...base, ...o }, 'basic-dark normal');
	assert.deepEqual(v({}).map((r) => r.ok), [true, true], `rows in every frame pass: ${v({}).map((r) => r.detail).join('; ')}`);
	const bare = v({ frames: frames([90, 5000, 900], [130, 5000, 107]), film: { settled: 15, seen: [{ dt: 20, bands: 16 }, { dt: 120, bands: 0 }, { dt: 160, bands: 0 }, { dt: 180, bands: 15 }] } });
	assert.deepEqual(bare.map((r) => r.ok), [false, false], 'one empty frame between two full ones fails both the layout and the film');
	assert.match(bare[1].detail, /0 of 16 bands at 120 ms.*first good frame after it is at 180 ms/, 'and the film says when content is back');
	assert.equal(v({ frames: frames([90, 5000, 460]) })[0].ok, false, 'so does a frame with just over half the view empty');
	assert.equal(v({ frames: frames([90, 2100, 107]) })[0].ok, false, 'a second wheel that never shows its move proves nothing');
	assert.deepEqual(v({ film: { settled: 0, seen: [] } }).map((r) => r.ok), [true, false], 'a missing film fails the film row only');
	for (const o of [{ pending: 0 }, { held: 0 }, { wheels: [500] }]) assert.deepEqual(v(o).map((r) => r.ok), [false, false], `not judged as passing: ${JSON.stringify(o)}`);
	const page = (rows) => { const img = { width: 200, height: 200, data: new Uint8Array(200 * 200 * 4).fill(255) }; for (const y of rows) for (let x = 40; x < 160; x += 2) img.data.set([0, 0, 0, 255], (y * 200 + x) * 4); return encodePng(img); };
	const lined = Array.from({ length: 34 }, (_, i) => 28 + i * 4), shot = twoWheelFilm([{ wall: 5, png: page([]) }, { wall: 10, png: page([]) }, { wall: 40, png: page(lined) }], { box: { x: 0, y: 0, width: 200, height: 200 }, view: { width: 200, height: 200 }, from: 10 });
	assert.deepEqual([shot.seen.map((f) => [f.dt, f.bands > 0]), shot.settled > 8], [[[0, false], [30, true]], true], `an empty picture reads as empty and lines as content: ${JSON.stringify(shot)}`);
	console.log('PASS FO-265 C2 two long wheels: one frame with half the view empty fails, in the layout and on film, and the film gives the first good frame');
}
{
	const base = { ch: 'code', where: 4, wheel: 3700, max: 17000, full: 3700, went: 3700, pending: 9 }, v = (o) => wheelDistanceVerdict([{ ...base, ...o }], 'basic-dark normal')[0];
	assert.equal(v({}).ok, true, 'a wheel that goes its own distance passes');
	const short = v({ went: 3606 });
	assert.equal(short.ok, false, 'one that stops 94 px early fails');
	assert.match(short.detail, /went 3606 px, the finished page 3700 px \(94 px short\)/, 'and says by how much');
	assert.equal(v({ went: 3794 }).ok, false, 'so does one that goes too far');
	const end = v({ where: 'end', wheel: 185000, full: 17000, went: 17000 });
	assert.equal(end.ok, true, 'a wheel past the end is judged against the end');
	assert.match(end.detail, /can go 17000 px/, 'the clamped distance is given');
	assert.equal(v({ where: 'top', wheel: -2800, full: 0, went: 0 }).ok, true, 'a wheel up at the top stays');
	assert.equal(v({ pending: 0 }).ok, false, 'a fresh page with nothing pending proves nothing');
	assert.equal(v({ late: true, pending: 0 }).ok, true, 'a complete page is judged with nothing pending');
	assert.equal(v({ late: true, pending: 2 }).ok, false, 'and not while lists wait');
	assert.equal(v({ went: null }).ok, false, 'no row in view, no pass');
	assert.equal(wheelTravel({ y: { a: 4000, b: 4048, c: 4096 } }, { a: 10, b: 58, c: 106, z: 5 }), 3990, 'the distance is read from the rows both pages have');
	assert.deepEqual([wheelTravel({ y: {}, max: 17000 }, {}, 'end', 0), wheelTravel({ y: {}, max: 17000 }, {}, 'end', 229)], [17000, 16771], 'past the end it is read from what is left below');
	console.log('PASS FO-265 wheel distance: a fresh page is held to the finished page\'s distance, clamped at both ends');
}
{
	const base = { ch: 'code', where: 5.5, late: false, wheel: 5000, full: 5000, fullTheme: 'basic-dark', went: 5000, waiting: 9, after: 60, from: 0, theme: 'basic-dark', opened: ['general', 'code'] }, v = (o) => neverOpenedVerdict([{ ...base, ...o }], 'basic-dark normal')[0];
	assert.equal(v({}).ok, true, 'a first visit that goes the finished page\'s distance passes');
	const short = v({ went: 3561 });
	assert.equal(short.ok, false, 'one that stops 1,439 px early fails');
	assert.match(short.detail, /went 3561 px, the finished page of another load 5000 px \(1439 px short\)/, 'and says by how much');
	assert.equal(v({ after: 900 }).ok, true, 'a slow computer\'s wheel counts while lists still wait');
	assert.match(v({ waiting: 0 }).detail, /nothing was left to draw when the wheel came/, 'a page already complete proves nothing');
	const again = v({ opened: ['code', 'general', 'code'] });
	assert.equal(again.ok, false, 'nor does a chapter opened before in the load');
	assert.match(again.detail, /had been opened before in this load \(code, general, code\)/, 'and the visits are named');
	assert.match(v({ opened: ['general'] }).detail, /code was not on screen at the wheel \(opened in this load: general\)/, 'nor a wheel over another chapter');
	assert.match(v({ theme: 'glass-light' }).detail, /measured in glass-light, the finished page in basic-dark/, 'nor another look');
	assert.match(v({ from: 240 }).detail, /stood at 240 px when the wheel came, not at its top/, 'nor a wheel from further down');
	assert.equal(v({ late: true, waiting: 0, after: 4000 }).ok, true, 'the neighbour waits for the whole page');
	assert.equal(v({ late: true, waiting: 2, after: 4000 }).ok, false, 'and is not judged while lists wait');
	assert.equal(v({ went: null }).ok, false, 'no row in view, no pass');
	console.log('PASS FO-265 never opened: a first visit is held to another load\'s finished page, and a second visit, a finished page or another look proves nothing');
}
{
	const read = (name) => readFileSync(new URL(`../../../onboarding/opus-5.5/src/settings/${name}`, import.meta.url), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
	const code = read('kit.d/46-first-screen.js'), cut = (from, to) => { const a = code.indexOf(from); assert.ok(a >= 0, `found: ${from}`); const b = code.indexOf(to, a); assert.ok(b > a, `found the end of: ${from}`); return code.slice(a, b + to.length); };
	const stepSrc = [cut('const O55FS_STEP_KEYS', ';\n'), 'const O55FS_MAC = false;', cut('const O55FS_EDGE_OWN', ';\n'), cut('const O55FS_PAGE_STEP', ';\n'), cut('const O55FS_STEP_OWN', '\n};\n'), cut('const o55fsCarried', ';'), cut('function o55fsStepKey(', '\n}\n'), cut('let o55fsStepBusy', ';\n'), cut("window.addEventListener('keydown', e => {\n  if (!e.isTrusted || e.isComposing || e.defaultPrevented || e.altKey", '\n});\n'), 'return { drawn: () => { o55fsStepBusy = false; } };'].join('\n');
	const make = ({ owner = 'doc', cold = true } = {}) => {
		const m = { asked: 0, jumps: [], sc: { scrollTop: 3000, scrollHeight: 20000, clientHeight: 900, scrollTo(o) { m.jumps.push(o.top); m.sc.scrollTop = o.top; } } };
		let listener = null;
		m.api = new Function('window', 'root', 'getComputedStyle', 'HEIGHTS', 'o55fsCold', 'o55fsInteractive', 'o55fsKeyOwner', 'o55fsMountNear', 'o55fsFillNear', 'o55fsShowNear', 'o55fsStepDrawn', stepSrc)(
			{ addEventListener: (type, fn) => { listener = fn; } }, { querySelector: () => m.sc }, () => ({ scrollPaddingTop: '0px', scrollPaddingBottom: '0px' }), { through: () => { m.asked++; return 700; } }, () => cold, () => true, () => owner, () => 0, () => 0, () => 0, () => {});
		m.key = (key, o = {}) => { const e = { key, isTrusted: true, timeStamp: 1, ...o, preventDefault() { e.defaultPrevented = true; } }; listener(e); return e; };
		return m;
	};
	{ const m = make(); m.key('PageDown'); assert.deepEqual([m.asked, m.jumps], [0, [3787]], 'PageDown moves by its own step at once and measures nothing first');
		m.key('PageUp'); assert.deepEqual([m.asked, m.jumps], [0, [3787, 3000]], 'and PageUp takes the same step back'); }
	{ const m = make(); m.key('PageUp'); const held = m.key('PageUp', { repeat: true }); assert.deepEqual([held.defaultPrevented, m.jumps.length], [true, 1], 'a repeat that comes before the last step is drawn is dropped');
		m.api.drawn(); m.key('PageUp', { repeat: true, timeStamp: 1e9 }); assert.deepEqual(m.jumps, [2213, 1426], 'the next one after it moves on from there'); }
	{ const m = make(); m.sc.scrollTop = 18800; m.key('PageDown'); assert.equal(m.key('PageDown').defaultPrevented, undefined, 'at the end the key stays the browser\'s'); assert.deepEqual(m.jumps, [19100], 'which a step before it stops at'); }
	for (const [name, o] of [['a widget\'s own key', { owner: 'other' }], ['a chapter with every page drawn', { cold: false }]]) { const m = make(o); assert.equal(m.key('PageDown').defaultPrevented, undefined); assert.deepEqual(m.jumps, [], `${name} stays the browser's`); }

	const place = read('kit.d/27-place.js'), own = place.slice(place.indexOf('const o55pBoxHeights'), place.indexOf('sizeSettingsEndSpace =')), resize = place.slice(place.indexOf('function o55pOnResize('), place.indexOf('function o55pWatch(')), open = read('kit.d/46-first-screen.js').match(/\nconst o55fsOpen = .*/)[0];
	const LAST = 330, VIEW = 900, REST = 20000, ENDS = VIEW - LAST + 48;
	const page = ({ mounted, held, waiting = 0, drawn = null, zoom = 1 }) => {
		const section = { parentElement: { closest: () => null }, closest: () => null }, body = { dataset: { continuousWorkspaceBody: 'last', workspaceMounted: String(mounted) }, querySelectorAll: () => drawn == null ? [] : [section] };
		const end = { style: {} }, sc = { scrollTop: 0, clientHeight: VIEW, rest: REST, get scrollHeight() { return sc.rest + (parseFloat(end.style.height) || 0); }, querySelectorAll: () => [{}, { querySelector: () => body }], querySelector: () => end };
		const PLACE = { correct() {} }, HEIGHTS = { standing: new Map(held == null ? [] : [['last', { last: held }]]) }, o55fs = { pending: { size: waiting } };
		const { boxes, observe } = new Function('PLACE', 'HEIGHTS', 'o55fs', 'o55pScroller', 'o55pWrite', 'o55pZoom', 'getComputedStyle',
			`${open}\n${own}\n${resize}\nreturn { boxes: o55pBoxHeights, observe: o55pOnResize };`)(PLACE, HEIGHTS, o55fs, () => sc, () => {}, () => zoom, () => ({ paddingTop: '6px', paddingBottom: '10px' }));
		boxes.set(sc, VIEW); boxes.set(body, 5000); if (drawn != null) boxes.set(section, drawn);
		PLACE.sizeEnd(); return { sc, end, PLACE, HEIGHTS, body, boxes, observe, section, o55fs, height: () => end.style.height };
	};
	for (const zoom of [1, 1.25, 1.5]) {
		const m = page({ mounted: true, held: LAST, drawn: LAST, zoom });
		Object.assign(m.sc, { id: 'settings-document', isConnected: true, clientHeight: VIEW + 16 });
		m.PLACE.mode = 'hold';
		const sizes = [[m.body, 5000.25], [m.section, 344]];
		for (const [target, height] of sizes) target.getBoundingClientRect = () => ({ height: zoom * height });
		for (const target of [m.sc, m.body, m.section]) m.boxes.delete(target);
		const seen = () => [m.boxes.get(m.sc), ...sizes.map(([target]) => m.boxes.get(target)), m.height()];
		m.PLACE.sizeEndNow(m.sc);
		assert.deepEqual(seen(), [VIEW, 5000.25, 344, '604px'], `End stores the unscaled view and section heights at ${zoom}x`);
		const view = { target: m.sc, contentRect: { height: VIEW + 4 }, borderBoxSize: [{ blockSize: VIEW + 20 }] };
		const changed = sizes.map(([target, height]) => ({ target, borderBoxSize: [{ blockSize: height + 1 }], contentRect: { height: height - 9 } }));
		m.observe([view, ...changed]);
		assert.deepEqual(seen(), [VIEW + 4, 5001.25, 345, '607px'], `a later resize stays in page pixels at ${zoom}x`);
		m.observe([{ target: m.section, contentRect: { height: 346 } }]);
		assert.deepEqual(seen(), [VIEW + 4, 5001.25, 346, '606px'], 'a size report without border boxes still supplies page pixels');
		m.PLACE.sizeEndNow(m.sc);
		assert.deepEqual(seen(), [VIEW, 5000.25, 344, '604px'], 'returning to End uses the same units as the observed resize');
	}
	assert.equal(page({ mounted: false, held: LAST }).height(), `${ENDS}px`, 'the end space comes from the last section\'s real height before that page is drawn');
	assert.equal(page({ mounted: true, held: LAST, drawn: LAST }).height(), `${ENDS}px`, 'and is the same once it is drawn');
	assert.equal(page({ mounted: true, held: null, drawn: LAST }).height(), `${ENDS}px`, 'as on a page drawn in full that nobody measured');
	{ const m = page({ mounted: false, held: null }); assert.equal(m.height(), undefined, 'a last page nobody has measured gives it no size, rather than one that is wrong');
		m.HEIGHTS.standing.set('last', { last: LAST }); m.PLACE.sizeEnd(); assert.equal(m.height(), `${ENDS}px`, 'and it gets the real one when the page is known'); }
	{ const m = page({ mounted: true, held: LAST, drawn: undefined }); m.body.querySelectorAll = () => [m.section]; m.PLACE.sizeEnd();
		assert.equal(m.height(), `${ENDS}px`, 'a page drawn a moment ago, whose sections nobody has seen a size of yet, keeps it'); }
	{ const m = page({ mounted: true, held: null, drawn: undefined }); m.end.style = {}; m.body.querySelectorAll = () => [m.section]; m.PLACE.sizeEnd(); assert.equal(m.height(), undefined, 'and gives none when that page was never measured, instead of the page\'s own height'); }
	{ const m = page({ mounted: true, held: LAST, drawn: LAST }), hidden = { parentElement: { closest: () => null }, closest: () => null }; m.boxes.set(hidden, 0); m.body.querySelectorAll = () => [m.section, hidden]; m.PLACE.sizeEnd(); assert.equal(m.height(), `${ENDS}px`, 'a last section that doesn\'t show is passed over'); }
	for (const [open, last, says] of [[false, LAST, 'a last section inside a closed disclosure is passed over too, though End has read a height for it: the end space is the one the owner gave before the page was drawn'], [true, 351, 'and counts as soon as its disclosure is open']]) {
		const m = page({ mounted: true, held: LAST, drawn: LAST }), inside = { parentElement: { closest: () => null }, closest: (selector) => selector === 'details' || selector === 'details:not([open])' && !open ? {} : null };
		m.boxes.set(inside, 351); m.body.querySelectorAll = () => [m.section, inside]; m.end.style = {}; m.PLACE.sizeEnd(); assert.equal(m.height(), `${VIEW - last + 48}px`, says); }
	{ const m = page({ mounted: true, held: null, waiting: 3, drawn: 56 }); assert.equal(m.height(), undefined, 'nor does a list that waits at an unknown height');
		m.HEIGHTS.standing.set('last', { last: LAST }); m.boxes.set(m.section, LAST); m.PLACE.sizeEnd(); assert.equal(m.height(), `${ENDS}px`); }
	for (const [below, size] of [[0, ENDS], [60, ENDS - 60], [500, ENDS - 100]]) { const m = page({ mounted: true, held: LAST, drawn: LAST }), end = () => m.sc.scrollHeight - VIEW; m.sc.scrollTop = end() - below; m.boxes.set(m.section, LAST + 100);
		m.sc.rest += 4000; let owed = 4000; m.PLACE.correct = () => { m.sc.scrollTop += owed; owed = 0; }; m.PLACE.sizeEnd();
		assert.deepEqual([m.height(), end() - m.sc.scrollTop], [`${size}px`, below - ENDS + size], `a page above that gets its height is no room below the screen: the place takes that back first, and the end space shrinks by no more than the ${below} px the reader has below`); }
	const held = place.slice(place.indexOf('function o55pWrite('), place.indexOf('const o55pReserveEl')) + place.slice(place.indexOf('function o55pLetGo('), place.indexOf('const o55pBoxHeights')), told = place.slice(place.indexOf("root.addEventListener('scroll', e => {"), place.indexOf('const o55pJump'));
	const heights = read('kit.d/08-heights.js'), publish = heights.slice(heights.indexOf('HEIGHTS.place ='), heights.indexOf('HEIGHTS.owe ='));
	const shorterLast = (how, room) => {
		const { sc, end, body, PLACE, HEIGHTS } = page({ mounted: false, held: null });
		end.style.height = '280px';
		const max = () => sc.scrollHeight - VIEW, start = max() - room;
		let top = start;
		Object.defineProperty(sc, 'scrollTop', { get: () => top = Math.min(top, max()) });
		sc.scrollTo = ({ top: next }) => { top = Math.min(next, max()); };
		sc.getBoundingClientRect = () => ({ top: 0 });
		const key = make(); key.sc = sc;
		if (how === 'PageDown') key.key('PageDown');
		const at = sc.scrollTop, rowY = Math.min(at + 40, REST - 525);
		const row = { getBoundingClientRect: () => ({ top: rowY - sc.scrollTop, height: 40 }) };
		const blocks = sc.querySelectorAll;
		sc.querySelectorAll = q => q === '[data-workspace-block]' ? blocks() : [row];
		body.style = { set minHeight(h) { sc.rest = REST - 480 + parseFloat(h); } };
		PLACE.mode = how === 'hold' ? 'hold' : 'user';
		if (how === 'hold') { PLACE.anchor = { el: row, offset: row.getBoundingClientRect().top }; PLACE.own = top; }
		new Function('PLACE', 'HEIGHTS', 'sc', 'row', 'body', `
			const o55pShown = () => true, o55pScroller = () => sc, o55pPick = () => row, o55pResolve = a => a.el, o55pTop = el => el.getBoundingClientRect().top, o55pReserveH = () => 0;
			const pendingScroll = null, o55Landing = null, o55fsEdge = null, o55fsEdgeHeld = null, o55fsLandStep = null;
			const o55hBody = () => body, o55fsBare = () => false, o55fsShowNow = () => {}, o55fsShowFor = () => {};
			${held}
			${publish}
		`)(PLACE, HEIGHTS, sc, row, body);
		const delta = HEIGHTS.place([[{ id: 'last' }, { height: 150, last: 100 }]], how === 'wheel' ? sc : null);
		return [at, sc.scrollTop, how === 'wheel' ? at + delta : at, end.style.height, delta];
	};
	for (const room of [120, 500, 1200]) for (const how of ['reader', 'wheel', 'PageDown', 'hold']) {
		const at = REST + 280 - VIEW - (how === 'PageDown' ? Math.max(0, room - 787) : room);
		assert.deepEqual(shorterLast(how, room), [at, at, at, '848px', 0], how + ' sees the finished end space before the first read can clamp a shorter last page with ' + room + ' px left');
	}
	const reader = ({ at = 1000, row = 1100, long = 5000 } = {}) => {
		const m = { above: row, long, at, hear: null }, el = {}, sc = { clientHeight: VIEW, get scrollHeight() { return m.long; }, get scrollTop() { return m.at = Math.max(0, Math.min(m.at, m.long - VIEW)); }, scrollTo: ({ top }) => { m.at = Math.max(0, Math.min(top, m.long - VIEW)); }, querySelector: () => null };
		m.PLACE = { mode: 'hold', own: at, anchor: at < 1 ? { top: true } : { el, offset: row - at, near: [] }, user() { this.mode = 'user'; this.anchor = null; } };
		new Function('PLACE', 'root', 'o55pScroller', 'o55pShown', 'o55pResolve', 'o55pTop', 'o55pWatch', 'o55pReserveEl', 'o55pReserveH', 'o55pSetReserve', `let o55pScrollAt = 0;\n${held}\n${told}`)(m.PLACE, { addEventListener: (type, fn) => { m.hear = () => fn({ target: sc }); } }, () => sc, () => true, a => a.el, () => m.above - sc.scrollTop, () => {}, () => null, () => 0, () => {});
		m.seen = () => [m.PLACE.mode, sc.scrollTop, m.above - sc.scrollTop]; return m;
	};
	{ const m = reader(); m.PLACE.anchor.el = null;
		assert.equal(m.PLACE.correct(), 0, 'a lost anchor with no neighbor contributes zero to a step'); }
	for (const growth of [-1200, 40]) {
		const m = reader(); m.above += growth;
		assert.equal(m.PLACE.correct(), 0, 'a correction with ' + growth + ' px above the row leaves no second step');
		assert.equal(m.at, Math.max(0, 1000 + growth), 'the held position is still taken back, up to the top');
	}
	for (const [what, ask] of [['a size report', (m) => m.PLACE.correct()], ['a scroll event', (m) => m.hear()]]) {
		{ const m = reader(); m.at = 1300; ask(m); m.PLACE.correct(); assert.deepEqual(m.seen(), ['user', 1300, -200], `${what} in the middle of the reader's scroll: the place lets go, and the page isn't scrolled back`); }
		{ const m = reader(); m.at = 1300; m.above += 40; ask(m); m.PLACE.correct(); assert.deepEqual(m.seen(), ['user', 1300, -160], `${what}, with a size change in the same frame: the scroll still counts`); }
		{ const m = reader({ at: 0 }); m.at = 300; ask(m); m.PLACE.correct(); assert.deepEqual(m.seen().slice(0, 2), ['user', 300], `${what} while the reader scrolls away from the top: it isn't pulled back there`); }
		{ const m = reader(); m.above += 40; ask(m); m.PLACE.correct(); assert.deepEqual(m.seen(), ['hold', 1040, 100], `${what} after a real size change above, nobody scrolled: the row keeps its place`); }
		{ const m = reader(); m.at = 4100; ask(m); m.PLACE.correct(); assert.deepEqual(m.seen(), ['user', 4100, -3000], `${what} while the reader scrolls to the page's end: it isn't taken back either`); }
		{ const m = reader({ at: 4100, row: 4200 }); m.long -= 300; ask(m); m.PLACE.correct(); m.long += 300; m.PLACE.correct(); assert.deepEqual(m.seen(), ['hold', 4100, 100], `${what} after a list below got shorter for a moment and the browser had to move the page up: the row comes back to its place`); }
		{ const m = reader({ at: 4100, row: 4200 }); m.above -= 300; m.long -= 300; ask(m); m.PLACE.correct(); assert.deepEqual(m.seen(), ['hold', 3800, 100], `${what} after the page got shorter and the browser had to move its end up: that is no scroll of the reader, and the row keeps its place`);
			m.above += 40; m.long += 40; m.PLACE.correct(); assert.deepEqual(m.seen(), ['hold', 3840, 100], `${what}: and keeps it when the page grows again`); }
		{ const m = reader(); m.above += 40; m.at += 40; ask(m); m.above += 25; m.PLACE.correct(); assert.deepEqual(m.seen(), ['hold', 1065, 100], `${what} after someone moved the page along with the row: the place holds on, from the new position`); }
	}
	const busy = (o) => new Function('pendingScroll', 'o55pBar', 'o55Landing', 'o55pScrollAt', 'PLACE', 'HEIGHTS', 'o55fsLandStep', `${place.match(/\nconst o55pBusy = .*/)[0]}\nreturn !!o55pBusy();`)(false, false, null, -1e9, { navAt: -1e9 }, { going: null, ...o }, null);
	assert.deepEqual([busy({}), busy({ going: {} })], [false, true], 'and no place is noted while a wheel or End still waits for its landing');
	for (const end of [true, false]) {
		const sc = { isConnected: true, scrollTop: end ? 15687.2 : 0.8 }, holds = [];
		let deliver, rescheduled = 0;
		class Observer {
			constructor(fn) { deliver = fn; }
			observe(target) { assert.equal(target, sc); }
			disconnect() {}
		}
		const owner = { navAt: -1e9, mode: 'user', hold: () => holds.push(sc.scrollTop) };
		const settle = place.slice(place.indexOf('const o55pBusy ='), place.indexOf('function o55pSettleSoon('));
		const read = new Function('PLACE', 'ResizeObserver', 'o55pScroller', 'o55pShown', 'o55pInResize', 'o55pSettleSoon', 'HEIGHTS', `
			const pendingScroll = null, o55pBar = false, o55Landing = null, o55pScrollAt = -1e9, o55pSettle = 0;
			let o55fsLandStep = null;
			${settle}
			return { start: o55pReadSettled, landing: step => { o55fsLandStep = step; } };
		`)(owner, Observer, () => sc, () => true, fn => fn(), () => rescheduled++, {});
		read.start(sc);
		read.landing({ sc, end, n: 2 });
		deliver();
		assert.deepEqual(holds, [], 'a settled read queued before the landing cannot capture its unfinished smooth pixel');
		assert.equal(rescheduled, 1, 'the settled read stays scheduled until it can take the finished position');
		read.landing(null);
		sc.scrollTop = end ? 15688 : 0;
		read.start(sc);
		deliver();
		assert.deepEqual(holds, [sc.scrollTop], 'once the edge has settled the finished position is held');
	}
	console.log('PASS FO-265 the reader\'s place: a size report and a scroll event ask one question before they hold it, so a key\'s scroll is never taken back, and a real size change still is');
	const kit = read('kit.js');
	assert.match(read('kit.d/10-values.js'), /\n  const est = HEIGHTS\.section\(section, workspace\)\?\.inner \?\? HEIGHTS\.standIn\(\);\n  return `<section [^>]*style="contain-intrinsic-size:auto \$\{est\}px">/, 'a section is drawn at the height the owner knows, and one view high while nobody knows it');
	assert.match(kit, /\nestimatedWorkspaceHeight = workspace => HEIGHTS\.known\(workspace\)\?\.height \?\? HEIGHTS\.standIn\(\);\n/, 'a page not drawn yet stands at the height the owner knows, and one view high while nobody knows it, so no later page\'s heading shows in the view and then jumps away');
	assert.equal(/hostIsNarrow\(\) \?/.test(kit), false, 'no px a row is left there');
	console.log('PASS FO-265 undrawn pages and the end space: both come from the one owner of heights, and PageDown moves by its own step without asking it');
}
{
	const read = file => readFileSync(new URL('../../../onboarding/opus-5.5/' + file, import.meta.url), 'utf8');
	const kit = file => read('src/settings/' + file);
	const placement = kit('kit.d/15-placement.js'), base = read('base/script/pm4-settings-js.js');
	const between = (text, start, end) => {
		const i = text.indexOf(start), j = text.indexOf(end, i + 1);
		assert.ok(i >= 0 && j > i, start);
		return text.slice(i, j);
	};
	const landing = between(placement, 'let o55Landing', '/* Hand-written rows that only repeat');
	const after = between(base, 'function afterRender()', 'function syncWorkspaceChrome(');
	const open = (top = 0, section = null) => {
		const frames = new Set(), events = {}, writes = [], setup = [], target = { top, isConnected: true };
		const sc = { isConnected: true, clientHeight: 720, scrollHeight: 6000, scrollTop: 0, querySelector: () => ({}), querySelectorAll: () => [],
			scrollTo: ({ top }) => { writes.push(top); sc.scrollTop = top; } };
		const noop = () => {}, root = { contains: t => !!t.inside, querySelector: q => q === '#settings-document' ? sc : q === '[data-autofocus]' ? null : target, addEventListener: noop, removeEventListener: noop };
		const env = { root, o55fsCarry: (event, finish) => finish(), O55FS_EDGE_TEXT: 'input', O55FS_EDGE_OWN: '[role=listbox]', PM51: {}, state: { workspace: 'page', activeSection: {} }, diagnostics: { renderCount: 0 }, pendingScroll: { workspace: 'page', section },
			softRemount: false, preservedScrollTop: null, suppressScrollSpyUntil: 0, performance: { now: () => 0 }, cssEscape: id => id,
			scrollOffsetWithin: (s, el) => el.top + 26, jumpToWorkspace: (id, behavior) => sc.scrollTo({ top: target.top, behavior }), scrollToSection: () => sc.scrollTo({ top: target.top += 100 }),
			requestAnimationFrame: fn => frames.add(fn) && fn, cancelAnimationFrame: fn => frames.delete(fn),
			window: { addEventListener: (name, fn, opts) => { assert.equal(opts.capture && opts.passive, true); events[name] = fn; } },
			sizeSettingsEndSpace: () => setup.push('size'), setupScrollSpy: () => setup.push('spy'), syncWorkspaceChrome: noop,
			portalRoot: () => root, setupWorkspaceHydration: noop, setupAllSettingsVirtual: noop, armSectionReveal: noop, moveTabInks: noop };
		runInNewContext(landing + after, env);
		const input = (type, trusted = true, target = {}) => events[type]?.({ type, key: 'PageDown', isTrusted: trusted, target });
		const paint = () => { const ready = [...frames]; frames.clear(); ready.forEach(fn => fn()); };
		return { env, sc, writes, setup, target, input, paint };
	};
	{
		const m = open(810);
		m.input('keydown', false);
		assert.deepEqual(m.writes, [], 'synthetic input leaves the landing on its normal frame');
		m.env.afterRender();
		m.target.top += 60; m.paint(); m.paint();
		assert.deepEqual(m.writes, [810, 870], 'without input the landing still follows a target that moves');
	}
	for (const type of ['keydown', 'wheel', 'pointerdown', 'touchstart']) {
		const m = open(810);
		m.env.afterRender(); m.input(type); m.sc.scrollTop += 600;
		m.paint(); m.paint(); m.paint();
		assert.equal(m.sc.scrollTop, 1410, type + ' outside the root ends the follower before its first rest');
	}
	for (const [type, top, section] of [['keydown', 0], ['wheel', 0], ['keydown', 810], ['pointerdown', 810, 'group'], ['touchstart', 810]]) {
		const m = open(top, section);
		m.input(type);
		const expected = section ? [top, top + 100] : [top];
		assert.deepEqual(m.writes, expected, type + ' takes the pending destination before moving');
		assert.deepEqual(m.setup, [], 'only the landing was due before input');
		m.sc.scrollTop += 600;
		m.input('keydown'); m.env.afterRender(); m.paint(); m.paint(); m.paint();
		assert.deepEqual([m.setup, m.writes, m.sc.scrollTop], [['size', 'spy'], expected, expected.at(-1) + 600], 'the delayed frame still sets up the chapter and never lands twice');
	}
	console.log('PASS FO-265 pending destinations run before input and only an uninterrupted landing keeps following its target');
	const motion = kit('kit.d/20-motion.js'), search = kit('kit.js');
	const waiting = kit('kit.d/29-navigation-motion.js');
	const defer = () => {
		const m = open(), queue = new Set(), g = m.env;
		const later = fn => queue.add(fn) && fn, noop = () => {}, row = { classList: { add: () => m.glowed = true, remove: noop },
			getBoundingClientRect: () => ({ top: 1700 - m.sc.scrollTop, bottom: 1800 - m.sc.scrollTop, height: 100 }) };
		const tabs = [{ classList: { contains: () => false, toggle: noop }, dataset: { tab: 'chosen' }, setAttribute: noop }];
		const strip = { getBoundingClientRect: () => ({ top: 50 - m.sc.scrollTop }) };
		const page = { isConnected: true, querySelector: q => q === '.pm51-tabs' ? strip : {}, querySelectorAll: () => tabs };
		const old = g.root.querySelector;
		g.root.querySelector = q => q.startsWith('#setting-') ? row : q.includes('continuous-workspace-body') ? { querySelector: () => page } : old(q);
		g.root.querySelectorAll = () => [];
		g.window.setTimeout = later;
		g.PM51.setTab = noop; g.PM51.refresh = () => m.refreshed = true;
		m.sc.getBoundingClientRect = () => ({ top: 0, bottom: 720 });
		Object.assign(g, { setTimeout: later, clearTimeout: fn => queue.delete(fn), o55Still: () => false, document: { getElementById: () => ({ classList: { contains: () => true } }) },
			ResizeObserver: class { constructor(fn) { this.fn = fn; } observe() { later(this.fn); } disconnect() { queue.delete(this.fn); } },
			flashSearchHit: noop, matchMedia: () => ({ matches: false }), navigate: noop, goHome: noop, dispatchAction: noop, popoutClose: noop, o55Fresh: noop, pendingScroll: null });
		runInNewContext(between(motion, 'function o55KeepTabsInView(', "PM51.on('tab'") + waiting + between(search, 'flashSearchHit = function', 'const pm51OriginalAuditWithPlacement'), g);
		m.turn = () => { const batch = [...queue]; queue.clear(); batch.forEach(fn => fn()); };
		m.run = (top, prepare) => g.o55NavRun(() => { m.commits = (m.commits || 0) + 1; m.target.top = top; g.pendingScroll = { workspace: 'page' }; }, null, true, prepare);
		return m;
	};
	for (const inside of [false, true]) {
		const m = defer();
		m.run(900);
		m.input('keydown', true, { inside, closest: q => q.includes('input') });
		assert.equal(m.commits, inside ? 1 : undefined, 'an outside widget keeps its key while a Settings field still ends a jump as before');
	}
	for (const stage of ['acknowledgement', 'layout']) {
		const m = defer();
		m.run(700, () => true);
		if (stage === 'layout') { m.paint(); m.turn(); }
		assert.deepEqual(m.writes, []);
		m.input('keydown');
		assert.deepEqual(m.writes, [700], 'a key during ' + stage + ' starts on the chosen page');
		m.sc.scrollTop += 630; m.paint(); m.turn(); m.env.afterRender(); m.paint(); m.paint();
		assert.deepEqual([m.commits, m.sc.scrollTop], [1, 1330], 'the old continuation is spent');
	}
	{
		const m = defer();
		m.run(200);
		m.input('pointerdown', true, { closest: q => q.includes('navigate-domain') });
		assert.equal(m.commits, undefined, 'pressing the next chapter keeps the old choice replaceable');
		m.run(900);
		assert.deepEqual(m.writes, []);
		m.paint(); m.turn(); m.env.afterRender();
		assert.deepEqual([m.commits, m.writes], [1, [900]], 'rapid choices still coalesce');
	}
	for (const interrupt of [false, true]) {
		const m = defer();
		m.env.flashSearchHit('answer');
		if (interrupt) m.input('wheel');
		m.sc.scrollTop = 300;
		m.turn(); m.turn(); m.turn(); m.turn();
		assert.deepEqual([m.sc.scrollTop, m.glowed], [interrupt ? 300 : 1390, true], 'search highlights the row but only centers before the next input');
	}
	for (const interrupt of [false, true]) {
		const m = defer();
		m.env.PM51.switchTab('page', 'chosen');
		if (interrupt) m.input('keydown');
		m.sc.scrollTop = 300;
		m.paint(); m.turn();
		assert.deepEqual([m.sc.scrollTop, m.refreshed], [interrupt ? 300 : 38, true], 'a tab still changes but only pulls its strip into view before the next input');
	}
	for (const interrupt of [false, true]) {
		const m = defer(), g = m.env, reveals = [];
		g.closeOverlay = () => { m.closed = true; };
		g.PM51.revealSetting = id => reveals.push(id);
		const scoped = kit('kit.d/45-scoped.js');
		runInNewContext(between(scoped, 'PM51.goOwner = o55GoOwner;', '/* ---------- grouped lists').slice('PM51.goOwner = o55GoOwner;'.length), g);
		g.dispatchAction('o55-reveal', { dataset: { setting: 'details' } });
		assert.deepEqual([m.closed, ...reveals], [true], 'the inspector closes before showing its row');
		if (interrupt) m.input('wheel');
		m.turn();
		assert.deepEqual(reveals, interrupt ? [] : ['details'], 'a wheel after Show me releases its deferred reveal');
		g.PM51.revealSetting('deep-link');
		assert.equal(reveals.at(-1), 'deep-link', 'a fresh programmatic reveal still works after a wheel');
	}
	for (const interrupted of [false, true]) {
		const m = defer(), g = m.env, behaviors = [];
		m.sc.scrollTo = ({ behavior }) => behaviors.push(behavior);
		g.o55NavRun(() => g.jumpToWorkspace('page'), null, false);
		if (interrupted) m.input('wheel');
		m.paint(); m.turn();
		assert.deepEqual(behaviors, [interrupted ? 'auto' : undefined], 'an interrupted index jump must reach its destination synchronously');
	}
	const fitBar = (g, renderApp, fit) => {
		const frame = kit('managers/90-refine-frame.js');
		Object.assign(g, { renderApp, paintExplain() {}, rfBarFit: fit, rfBarFitAfterLayout: () => g.window.setTimeout(fit) });
		runInNewContext(between(frame, 'const rfRender = renderApp;', '/* ---- 6.'), g);
	};
	{
		const m = defer(), order = [];
		fitBar(m.env, () => order.push('draw'), () => order.push('fit'));
		m.env.o55NavRun(() => m.env.renderApp(), null, true);
		m.paint(); m.turn();
		assert.deepEqual(order, ['draw'], 'an uninterrupted chapter leaves its bar measurement until layout');
		m.turn();
		assert.deepEqual(order, ['draw', 'fit'], 'the ordinary bar measurement is still requested once');
	}
	const throughSwitch = (kind, from, amount = 900, view = 720) => {
		const m = defer(), g = m.env, fs = kit('kit.d/46-first-screen.js'), listeners = {};
		class Element {
			constructor(parentElement, kind) { Object.assign(this, { parentElement, kind, isConnected: true, nodeType: 1 }); }
			contains(n) { for (; n; n = n.parentElement) if (n === this) return true; return false; }
			closest(selector) {
				if (this.kind === 'link' && selector.includes('data-o55-nav-pending')) return this;
				if (this.kind === 'widget' && selector.includes('listbox')) return this;
				if (this.kind === 'text' && selector.includes('input')) return this;
				return null;
			}
		}
		const old = new Element(), sc = Object.assign(new Element(), m.sc), body = new Element();
		const origin = new Element(from === 'link' || from === 'outside' ? body : old, from);
		const find = g.root.querySelector;
		g.root.querySelector = selector => selector === '#settings-document' ? old.isConnected ? old : sc : find(selector);
		g.root.contains = n => n === origin && from !== 'outside';
		g.document.body = body;
		g.window.addEventListener = (name, fn) => (listeners[name] ||= []).push(fn);
		sc.scrollTo = o => { sc.scrollTop = o.top; };
		Object.assign(g, { Node: Element, Element, navigator: { platform: 'Linux' }, o55pZoom: () => 1, o55fsCold: () => kind === 'title', o55fsUnlaid: () => false, o55fsInteractive: () => true,
			o55fsEdgeScroll: node => { node.scrollTop = node.scrollHeight - node.clientHeight; }, o55fsMountNear: () => {}, o55fsFillNear: () => {}, o55fsShowNear: () => {}, HEIGHTS: { reach: () => false, through: () => 0 },
			getComputedStyle: n => n.kind === 'roster' ? { overflowY: 'auto', overscrollBehaviorY: 'contain' } : {} });
		runInNewContext(between(fs, 'const O55FS_STEP_KEYS', 'let o55fsStepAt') + between(fs, 'const O55FS_MAC', ';\n') + ';\n'
			+ between(fs, 'const o55fsCarried', "root.addEventListener('wheel', () => { o55fsEdge")
			+ between(fs, 'const O55FS_JUMP', '/* These global keys belong'), g);
		fitBar(g, () => { old.isConnected = false; origin.isConnected = from === 'link'; sc.scrollTop = 700; }, () => { sc.clientHeight = view; });
		g.o55NavRun(() => g.renderApp(), null, true);
		const send = (type, target) => {
			const e = { type, target, key: kind === 'end' ? 'End' : 'PageDown', isTrusted: true, cancelable: true, deltaMode: 0, deltaX: 0, deltaY: amount, preventDefault() { this.defaultPrevented = true; } };
			g.o55LandingInput(e); listeners[type].forEach(fn => fn(e));
		};
		if (kind === 'title') send('pointerdown', origin);
		send(kind === 'wheel' ? 'wheel' : 'keydown', kind === 'title' ? body : origin);
		m.turn();
		return sc.scrollTop;
	};
	assert.equal(throughSwitch('end', 'link'), 5280, 'End on the chosen link reaches the new document end even when warm');
	assert.equal(throughSwitch('key', 'link'), 1330, 'PageDown on the chosen link inside the wait steps the destination');
	assert.equal(throughSwitch('key', 'link', 900, 685), 1299, 'a bar that wraps before the new document is shown shortens its first step');
	assert.equal(throughSwitch('key', 'content', 900, 755), 1360, 'a shorter bar gives the new document its whole first step');
	assert.equal(throughSwitch('key', 'content'), 1330, 'a document key is still owned after its node was replaced');
	assert.equal(throughSwitch('title', 'content'), 1330, 'a title press across the swap gives the following body key to the new document');
	assert.equal(throughSwitch('wheel', 'content'), 1600, 'the destination gets a wheel over the previous document');
	assert.equal(throughSwitch('wheel', 'content', 80), 780, 'a short wheel cannot scroll a removed document natively');
	for (const other of ['outside', 'text', 'roster', 'widget']) assert.equal(throughSwitch('key', other), 700, other + ' keeps its own key');
	for (const other of ['outside', 'roster']) assert.equal(throughSwitch('wheel', other), 700, other + ' keeps its own wheel');
	console.log('PASS FO-265 input during a navigation wait, a search highlight or a tab change');
}
{
	const src = readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/27-place.js', import.meta.url), 'utf8');
	const pick = src.slice(src.indexOf('function o55pPick('), src.indexOf('function o55pKey('));
	const view = { top: 80, bottom: 680 }, rows = [];
	const sc = { getBoundingClientRect: () => view, querySelectorAll: () => rows };
	const row = (y, height) => {
		const r = { y, height, contains: n => n === r, getBoundingClientRect: () => ({ top: view.top + r.y, bottom: view.top + r.y + r.height, height: r.height, left: 0, width: 200 }) };
		rows.push(r);
		return r;
	};
	const at = (x, y) => rows.find(r => !r.covered && r.y <= y - view.top && y - view.top < r.y + r.height);
	const choose = new Function('document', 'o55pZoom', 'o55pUnitAt', 'o55pFixed', 'O55P_LINE', 'O55P_ACROSS', pick + '\nreturn o55pPick;')({ elementFromPoint: at }, () => 1, (sc, y) => at(100, y), r => r.sticky, 96, [.5]);
	const clipped = row(-14, 35), first = row(21, 48), second = row(69, 80);
	assert.equal(choose(sc), first, 'a growing row keeps its head in view even when the reading line falls in the following row');
	first.height += 800; second.y += 800;
	assert.equal(choose(sc), first, 'the same row owns its head when it is taller than the view');
	first.height = 48; second.y = 69;
	clipped.y = -1; clipped.height = 39; first.y = 38; second.y = 86;
	assert.equal(choose(sc), first, 'a head one pixel above the top is clipped and the head 38 px below stays');
	first.sticky = true;
	assert.equal(choose(sc), second, 'a sticky row cannot anchor the scrolling content');
	first.sticky = false; first.covered = true;
	assert.equal(choose(sc), second, 'a covered head and a clipped head are both passed over');
	clipped.y = 0; clipped.height = 21;
	assert.equal(choose(sc), clipped, 'a head exactly at the top is visible');
	rows.length = 0;
	const across = row(-100, 1200);
	assert.equal(choose(sc), across, 'without a visible row head the existing reading line still works');
	console.log('PASS FO-265 the first visible row head stays while that row grows');
}
{
	const src = readFileSync(new URL('../../../onboarding/opus-5.5/src/settings/kit.d/27-place.js', import.meta.url), 'utf8');
	const read = src.slice(src.indexOf('const o55pZoom'), src.indexOf('const PLACE ='));
	const correct = src.slice(src.indexOf('function o55pWrite('), src.indexOf('const o55pBoxHeights'));
	const fractionalRow = zoom => {
		const writes = [], sc = { scrollTop: 1000, offsetTop: 131, getBoundingClientRect: () => ({ top: 131 * zoom }),
			scrollTo({ top }) { writes.push(top); this.scrollTop = Math.round(top * zoom) / zoom; }, querySelector: () => null };
		const part = (parent, y) => ({ parentElement: parent, offsetParent: parent, y, get offsetTop() { return Math.round(this.y); }, scrollTop: 0 });
		const outer = part(sc, 990), inner = part(outer, 21), row = part(inner, 21.390625);
		const rest = () => outer.y + inner.y + row.y - sc.scrollTop;
		outer.getBoundingClientRect = () => ({ top: sc.getBoundingClientRect().top + zoom * (outer.y - sc.scrollTop + (outer.slide || 0) + 125 * (1 - (outer.scale || 1))) });
		row.getBoundingClientRect = () => ({ top: outer.getBoundingClientRect().top + zoom * (outer.scale || 1) *
			(inner.y + row.y - inner.scrollTop + (row.magnet || 0) + 30 * (1 - (row.scale || 1))) });
		const place = { mode: 'hold', own: sc.scrollTop };
		const style = n => ({ zoom, scale: n.scale ? (n === row ? '1 ' : '') + n.scale : 'none', transformOrigin: '50px ' + (n === row ? 30 : 125) + 'px',
			transform: n.slide ? 'matrix(1,0,0,1,0,' + n.slide + ')' : 'none', translate: n.magnet ? '1px ' + n.magnet + 'px' : 'none' });
		class Matrix { constructor(s) { this.m22 = 1; this.m42 = parseFloat(s.split(',')[5]); } }
		const top = new Function('document', 'getComputedStyle', 'DOMMatrixReadOnly', 'PLACE', 'o55pScroller', 'o55pShown', 'o55pResolve',
			read + correct + '\nreturn o55pTop;')({ body: {} }, style, Matrix, place, () => sc, () => true, a => a.el);
		place.anchor = { el: row, offset: top(row, sc) };
		return { outer, inner, row, writes, correct: () => place.correct(), read: () => top(row, sc), rest };
	};
	for (const zoom of [1, 1.25, 1.5]) {
		const grow = fractionalRow(zoom);
		grow.row.y += .625;
		grow.correct();
		assert.equal(grow.writes.length, 1, 'real growth of 0.625 px above the row is taken back');
		assert.ok(Math.abs(grow.rest() - 32.390625) < .5, 'the row stays within one half pixel after the correction');
		const m = fractionalRow(zoom);
		m.outer.y -= .546875; m.inner.y += .46875; m.row.y += .078125;
		assert.equal(m.rest(), 32.390625);
		m.correct();
		assert.deepEqual(m.writes, [], 'a stationary row is not scrolled when its rounded ancestor offsets change');
		m.outer.slide = 9.25; m.row.magnet = -2.5;
		assert.equal(m.read(), m.rest(), 'the section slide and the independent hover translation do not move the layout');
		m.outer.slide = 0; m.row.scale = .75;
		assert.equal(m.read(), m.rest(), 'a row scaled around its centre keeps its layout top');
		m.outer.scale = .5;
		assert.equal(m.read(), m.rest(), 'a scaled container changes the drawn distance to its child only');
		m.inner.scrollTop = 12;
		assert.equal(m.read(), m.rest(), 'an inner scroll does not shift the held position in the document');
		m.correct();
		assert.deepEqual(m.writes, [], 'interface zoom, motion and an inner scroll require no correction');
		m.outer.y += 8;
		m.correct();
		assert.deepEqual(m.writes, [1008], 'the correction uses layout pixels at each interface scale');
	}
	console.log('PASS FO-265 fractional row movement is measured before motion and interface zoom');
}

{
	const { wheelPairVerdict, neverBlankVerdict, endSpaceVerdict } = await import('../checks/perf-settings-chapter.check.mjs');
	const blank = (o = {}) => neverBlankVerdict([
		{ ch: 'code', way: 'up', late: true, by: 3000, start: 4, wheel: { waiting: 0, top: 9000 }, seen: [{ dt: 5, bands: 4, still: true }, { dt: 200, bands: 16, still: false }] },
		{ ch: 'code', way: 'up', late: false, by: 3000, start: 5, wheel: { waiting: 4, top: 9000 }, seen: [{ dt: 5, bands: 5, still: true }, { dt: 200, bands: 16, still: false }], ...o }
	], 'basic-dark normal')[1];
	assert.equal(blank().ok, true, 'the view standing far down is not an empty chapter, and the moved view is full');
	assert.equal(blank({ seen: [{ dt: 20, bands: 16, still: false }, { dt: 200, bands: 1, still: false }, { dt: 300, bands: 16, still: false }] }).ok, false, 'one moved frame of empty cards is red');
	assert.equal(blank({ way: 'down' }).ok, false, 'a wheel down has no finished wheel down to compare with here');
	assert.equal(blank({ wheel: { waiting: 0, top: 9000 } }).ok, false, 'nothing left to draw proves nothing');
	assert.equal(blank({ wheel: { waiting: 4, top: 100 } }).ok, false, 'a wheel up that did not start far down proves nothing');
	assert.equal(blank({ start: 1 }).ok, false, 'a far view that stood empty before the wheel is red');
	assert.equal(blank({ seen: [{ dt: 5, bands: 5, still: true }] }).ok, false, 'no frame of a moved view proves nothing');

	const pair = (o) => wheelPairVerdict([{ ch: 'code', first: 2, second: 4, later: 0, sizes: [1800, 3600], max: 17000, full: 5400, went: 5400, wheels: [{ waiting: 12 }, { waiting: 9 }], ...o }], 'basic-dark normal')[0];
	assert.equal(pair({}).ok, true);
	assert.equal(pair({ went: 5396 }).ok, false, '4 px short is red');
	assert.equal(pair({ went: 5397 }).ok, true, '3 px is inside the tolerance');
	assert.equal(pair({ wheels: [{ waiting: 12 }] }).ok, false, 'a lost wheel is red');
	assert.equal(pair({ wheels: [{ waiting: 12 }, { waiting: 0 }] }).ok, false, 'a second wheel into a finished page proves nothing');
	assert.equal(pair({ later: 1000, wheels: [{ waiting: 12 }, { waiting: 0 }] }).ok, true, 'a second wheel 1 s later may find everything drawn');

	const space = (o) => endSpaceVerdict([{ ch: 'code', kind: 'measured', heard: true, wheelWaiting: 0, landing: 618, finished: 618, waiting: 12, waitingAfter: 0, lastDrawn: false, seen: [618], ...o }], 'basic-dark normal')[0];
	assert.equal(space({}).ok, true);
	assert.equal(space({ landing: 390, seen: [390] }).ok, false, 'an end space that grows 228 px is red');
	assert.equal(space({ seen: [0, 618] }).ok, false, 'a measured chapter has the right height from its first frame');
	assert.equal(space({ heard: false }).ok, false, 'a page that never says its heights are ready has no measured chapter');
	assert.equal(space({ landing: null }).ok, false);
	assert.equal(space({ waiting: 0 }).ok, false);
	assert.equal(space({ waitingAfter: 2 }).ok, false);
	assert.equal(space({ kind: 'at once', heard: false, wheelWaiting: 12, seen: [0, 618] }).ok, true, 'a chapter never measured has to be right at rest after the wheel, not before it');
	assert.equal(space({ kind: 'at once', heard: false, wheelWaiting: 12, landing: 0, seen: [0] }).ok, false);
	assert.equal(space({ kind: 'at once', heard: true, wheelWaiting: 12 }).ok, false, 'measured before the wheel proves nothing about a chapter never measured');
	assert.equal(space({ kind: 'at once', heard: false, wheelWaiting: 0 }).ok, false);
	assert.equal(space({ kind: 'drawn', lastDrawn: true, seen: [0, 618] }).ok, true);
	assert.equal(space({ kind: 'drawn', lastDrawn: false }).ok, false);

	const { afterChangeVerdict } = await import('../checks/perf-settings-chapter.check.mjs');
	const after = (o) => afterChangeVerdict([{ change: 'density Compact', moment: 'while lists wait', ch: 'code', alters: true, applied: true, passed: true, waiting: 9, wheel: 5000, full: 5000, went: 5000, ...o }], 'basic-dark normal')[0];
	assert.equal(after({}).ok, true);
	assert.equal(after({ went: 4600 }).ok, false, 'an old height after a change is red');
	assert.equal(after({ applied: false }).ok, false);
	assert.equal(after({ passed: false }).ok, false, 'a change that alters heights has to be followed by a pass');
	assert.equal(after({ alters: false, passed: false }).ok, true, 'a change that alters no height needs none');
	assert.equal(after({ waiting: 0 }).ok, false);
	const tall = (o) => afterChangeVerdict([{ change: 'density Compact', moment: 'while lists wait', ch: 'code', alters: true, applied: true, passed: true, waiting: 9, wheel: 5000, full: 5000, went: 5000, tall: 18017, height: 18018, ...o }], 'basic-dark normal')[1];
	assert.equal(tall({}).ok, true);
	assert.equal(tall({ height: 18053 }).ok, false, 'an old height 36 px off is red though the wheel goes as far');
	assert.equal(tall({ waiting: 0 }).ok, false);
	assert.equal(tall({ ready: false }).ok, false, 'heights never measured before the change prove nothing');
	assert.equal(after({ ready: false }).ok, false);
	const { whileWaitingVerdict, lateFontVerdict, fontBytes } = await import('../checks/perf-settings-chapter.check.mjs');
	const still = (o) => whileWaitingVerdict([{ ch: 'code', signal: 'a font arrives', seen: { sent: true, before: 18000, waiting: 9, left: 0, frames: 40, moved: [], heights: [18000, 18001], ...o } }], 'basic-dark normal')[0];
	assert.equal(still({}).ok, true);
	assert.equal(still({ sent: false }).ok, false, 'no signal, nothing tested');
	assert.equal(still({ left: 3 }).ok, false, 'lists that were never filled prove nothing');
	assert.equal(still({ frames: 0 }).ok, false);
	assert.equal(still({ heights: [18000, 18900, 18000] }).ok, false, 'a height that jumps and comes back is red');
	assert.equal(still({ moved: [{ key: 'editor-files', by: 40 }] }).ok, false, 'a section that moves is red');
	const late = (o, page = {}) => lateFontVerdict([{ asked: true, passed: true, alters: 120, pages: [{ id: 'x', holds: true, kept: 900, drawn: 901, ...page }], ...o }], 'basic-dark normal')[0];
	assert.equal(late({}).ok, true);
	assert.equal(late({}, { kept: 780 }).ok, false, 'a height read before the font came is red');
	assert.equal(late({ asked: false }).ok, false);
	assert.equal(late({ passed: false }).ok, false);
	assert.equal(late({ loaded: false }).ok, false, 'a held face the finished page never loaded proves nothing');
	assert.equal(late({ alters: 0 }).ok, false, 'a font that alters nothing proves nothing');
	assert.equal(late({}, { holds: false }).ok, false);
	assert.equal(fontBytes('@font-face { font-family: "Kept"; src: url("data:font/woff2;base64,aGk=") format("woff2"); }', 'Kept').toString(), 'hi');
	assert.throws(() => fontBytes('', 'Kept'));
	const { idleVerdict, idleCost, settingsCost, settingsScript } = await import('../checks/perf-settings-chapter.check.mjs');
	assert.deepEqual(idleCost([{ name: 'Layout', ph: 'X' }, { name: 'Paint', ph: 'X' }, { name: 'Other', ph: 'X' }]), { style: 0, layout: 1, paint: 1 });
	const script = settingsScript(['<body>', '<script id="pm4-settings-js">', 'run();', '  Element.prototype.animate = function (frames, opts) {', '    return this.o55Animate(frames, opts);', '  };', '</script>', '<script>', 'other();', '</script>'].join('\n'));
	assert.deepEqual(script, { from: 2, to: 7, handOn: { from: 4, to: 6 } });
	assert.throws(() => settingsScript(['<script id="pm4-settings-js">', 'run();', '</script>'].join('\n')), 'a page without the wrapper says so');
	const stack = (lines) => lines.map((lineNumber) => ({ lineNumber }));
	const mark = (nodeId, ts, ...lines) => ({ name: 'StyleRecalcInvalidationTracking', ts, pid: 1, tid: 1, args: { data: { nodeId, nodeName: 'DIV', stackTrace: stack(lines) } } });
	const recalc = (ts, ...lines) => ({ name: 'UpdateLayoutTree', ph: 'X', ts, pid: 1, tid: 1, args: { beginData: { stackTrace: stack(lines) } } });
	const caused = (events) => { const c = settingsCost(events, new Set([7]), script); return [c.recalcs, c.forced]; };
	assert.deepEqual(caused([mark(7, 1), recalc(2)]), [1, 0], 'an element in Settings');
	assert.deepEqual(caused([mark(8, 1, 9), recalc(2)]), [0, 0], 'an element outside, switched by other code');
	assert.deepEqual(caused([mark(8, 1, 3), recalc(2)]), [1, 0], 'an element outside, switched by Settings code');
	assert.deepEqual(caused([mark(8, 1, 5, 9), recalc(2)]), [0, 0], 'another script\'s animation handed on by the wrapper');
	assert.deepEqual(caused([mark(8, 1, 5, 3), recalc(2)]), [1, 0], 'an animation Settings code starts itself');
	assert.deepEqual(caused([recalc(2, 3, 9)]), [1, 0], 'a Settings step that other code asked for');
	assert.deepEqual(caused([mark(7, 1), recalc(2), recalc(3)]), [1, 0], 'a cause counts for the one recalc after it');
	assert.deepEqual(caused([recalc(2, 3), { name: 'Layout', ph: 'X', ts: 3, pid: 1, tid: 1, args: { beginData: { stackTrace: stack([3]) } } }]), [1, 1]);
	const calm = { total: { style: 248, layout: 101, paint: 190 }, settings: { recalcs: 0, forced: 0, causes: {} }, all: { caret: 222 } };
	const drained = { drained: true, queued: 0, waiting: '' };
	const idle = (head, measured = true, warm = drained) => idleVerdict([{ measured, head, main: calm, warm: { head: warm, main: drained } }], 'basic-dark normal')[0];
	assert.equal(idle(calm).ok, true);
	assert.equal(idle({ ...calm, total: { style: 435, layout: 112, paint: 197 } }).ok, true, 'the total is printed and does not decide');
	assert.equal(idle({ ...calm, settings: { recalcs: 1, forced: 0, causes: {} } }).ok, false);
	assert.equal(idle({ ...calm, settings: { recalcs: 0, forced: 1, causes: {} } }).ok, false);
	assert.equal(idle(calm, false).ok, false);
	assert.equal(idle(calm, true, { drained: false, queued: 40, waiting: 'idle' }).ok, false, 'a warm-up queue that never empties is red');
	const { memoryVerdict } = await import('../checks/perf-settings-chapter.check.mjs');
	const heap = [['before Settings', 20e6], ['after 13 jumps', 29e6]];
	const held = (o) => memoryVerdict([{ head: { measured: true, changed: 10, made: 40, alive: 0, heap, ...o }, main: { alive: 0, heap } }], 'normal')[0];
	assert.equal(held({}).ok, true);
	assert.equal(held({ alive: 1 }).ok, false, 'a held copy is red');
	assert.equal(held({ made: 0 }).ok, false);
	assert.equal(held({ measured: false }).ok, false);
	assert.equal(held({ changed: 2 }).ok, false);

	const { heldReportsVerdict } = await import('../checks/perf-settings-chapter.check.mjs');
	const shown = { top: 2400, shown: 2, skipped: [] };
	const reports = (o) => heldReportsVerdict([{ ch: 'general', visited: false, load: 1, by: 2400, wheel: { waiting: 3 }, told: 12, seen: [shown, shown, shown, shown], ...o }], 'basic-dark normal')[0];
	assert.equal(reports({}).ok, true);
	assert.equal(reports({ seen: [shown, { ...shown, skipped: ['one'] }, shown, shown] }).ok, false, 'one frame with a partly empty view is red');
	assert.equal(reports({ told: 0 }).ok, false);
	assert.equal(reports({ seen: [shown, shown, shown] }).ok, false);
	assert.equal(reports({ seen: [shown, shown, shown, { ...shown, top: 0 }] }).ok, false, 'a view the wheel did not move proves nothing');

	const { galleryPlaceVerdict } = await import('../checks/perf-settings-chapter.check.mjs');
	const gallery = (unforced, held) => galleryPlaceVerdict({ unforced: { frames: 12, without: 0, came: true, row: 'theme', moved: 0, ...unforced }, held: { frames: 7, early: false, top: 807, row: { id: 'wallpaper', y: 38 }, came: true, after: 38, ...held } }, 'glass-light sandbox').map((c) => c.ok);
	assert.deepEqual(gallery({}, {}), [true, true]);
	assert.deepEqual(gallery({ moved: 1155 }, {}), [false, true], 'a top row that moves with no frame held is red');
	assert.deepEqual(gallery({}, { after: -1117 }), [true, false], 'a top row the arriving gallery pushes away is red');
	assert.deepEqual(gallery({ frames: 0 }, {}), [false, true]);
	assert.deepEqual(gallery({ came: false }, { came: false }), [false, false]);
	for (const unproven of [{ frames: 0 }, { early: true }, { top: 0 }, { row: null }, { after: null }]) assert.equal(gallery({}, unproven)[1], false, JSON.stringify(unproven));

	const { elsewhereVerdict } = await import('../checks/perf-settings-chapter.check.mjs');
	const elsewhere = (c) => elsewhereVerdict([{ ch: 'general', ready: true, applied: true, finished: 6737, height: 6737, waiting: 5, ...c }], 'basic-dark normal').map((row) => row.ok);
	assert.deepEqual(elsewhere({}), [true, true]);
	assert.deepEqual(elsewhere({ height: 9272 }), [false, true], 'a chapter that arrives at an estimate is red');
	for (const unproven of [{ ready: false }, { applied: false }, { height: null }, { finished: null }]) assert.equal(elsewhere(unproven)[0], false, JSON.stringify(unproven));
	assert.equal(elsewhere({ waiting: 0 })[1], false);

	const { keyJumpVerdict, narrowVerdict, rowTextVerdict, KEY_JUMP } = await import('../checks/perf-settings-chapter.check.mjs');
	const [end, , track, search] = KEY_JUMP.inputs;
	const jump = (o) => keyJumpVerdict([{ ch: 'code', input: end, late: false, bar: 0, seen: { waiting: 12, what: 'End' }, got: { went: 17000, target: null }, want: { went: 17000, target: null }, ...o }], 'basic-dark normal')[0];
	assert.equal(jump({}).ok, true);
	assert.equal(jump({ got: { went: 15500, target: null } }).ok, false, 'an End that stops short is red');
	assert.equal(jump({ input: KEY_JUMP.inputs[4], want: { went: 2376, target: null }, got: { went: 2231, target: null } }).ok, false, 'three PageDowns that land 145 px off are red');
	assert.equal(jump({ seen: null }).ok, false);
	assert.equal(jump({ seen: { waiting: 12, what: 'PageDown', top: 9 } }).ok, false, 'a page already 9 px down when the key comes is not the case');
	assert.equal(jump({ seen: { waiting: 0, what: 'End' } }).ok, false, 'a just-pressed case with nothing waiting proves nothing');
	assert.equal(jump({ late: true, seen: { waiting: 0, what: 'End' } }).ok, true);
	assert.equal(jump({ late: true }).ok, false, 'a complete case with lists still waiting is not one');
	assert.equal(jump({ want: { went: 0, target: null }, got: { went: 0, target: null } }).ok, false, 'an input that moves nothing proves nothing');
	assert.equal(jump({ input: track, bar: 0, seen: { waiting: 12, what: 'settings-document' } }).ok, false, 'no scroll bar, no press');
	assert.equal(jump({ input: track, bar: 16, seen: { waiting: 12, what: 'setting-row' } }).ok, false, 'a press beside the bar is not a press in it');
	assert.equal(jump({ input: track, bar: 16, seen: { waiting: 12, what: 'settings-document' } }).ok, true);
	assert.equal(jump({ input: search, got: { went: 9000, target: 300 }, want: { went: 9000, target: 120 } }).ok, false, 'the searched setting has to stand at the same height');
	assert.equal(jump({ input: search, got: { went: 9000, target: 120 }, want: { went: 9000, target: 120 } }).ok, true);
	const { landedThenStill, endThenVerdict } = await import('../checks/perf-settings-chapter.check.mjs');
	const at = (y) => ({ a: y, b: y + 100 });
	const film = (...rows) => rows.map((y, n) => [n * 100, at(y)]);
	assert.deepEqual(landedThenStill(film(0, 0, 300, 792, 792, 792, 792, 792), 100), { shown: true, landed: true, after: 200, moved: 0 }, 'a smooth scroll lands and stays');
	assert.equal(landedThenStill(film(0, 0, 792, 792, 792, 792, 0, 0), 100).moved, 792, 'a late jump after the landing is seen');
	assert.equal(landedThenStill(film(0, 0, 0, 0, 0, 0), 100).shown, false, 'a lost input never shows');
	const toEnd = (...rows) => rows.map((y, n) => [n * 100, at(y), y >= 792]);
	assert.deepEqual(landedThenStill(toEnd(0, 0, 791, 791, 791, 791, 792, 792), 100, true), { shown: true, landed: true, after: 500, moved: 0 }, 'the last pixel to the end is not a move');
	assert.equal(landedThenStill(toEnd(0, 0, 791, 791, 791, 791, 792, 792), 100).moved, 1, 'where the end is not the mark it is one');
	assert.equal(landedThenStill(toEnd(0, 0, 792, 792, 794, 794), 100, true).moved, 2, 'a move after the end is reached counts');
	assert.deepEqual(landedThenStill(toEnd(0, 0, 791, 791, 791, 791), 100, true), { shown: true, landed: false, after: 400, moved: null }, 'a page that stops short never stands');
	const endPair = (o) => endThenVerdict([{ ch: 'code', input: 'End then PageUp', sent: true, waiting: 9, heard: 0, known: true, moves: true, shown: true, landed: true, after: 90, moved: 0, off: 0, ...o }], 'basic-dark normal').map((row) => row.ok);
	assert.deepEqual(endPair({}), [true, true]);
	assert.deepEqual(endPair({ moved: 786 }), [false, true]);
	assert.deepEqual(endPair({ off: 1890 }), [true, false]);
	assert.deepEqual(endPair({ shown: false }), [false, true]);
	assert.deepEqual(endPair({ waiting: 0 }), [false, false]);
	assert.deepEqual(endPair({ heard: 1 }), [false, false]);
	assert.deepEqual(endPair({ known: false }), [false, false]);
	assert.deepEqual(endPair({ input: 'End and stay', end: 0 }), [true, true, true]);
	assert.deepEqual(endPair({ input: 'End and stay', end: 0, landed: false }), [false, true, true]);
	assert.deepEqual(endPair({ input: 'End and stay', end: 6 }), [true, true, false]);
	assert.deepEqual(endPair({ input: 'End and stay', end: 0, waiting: 0 }), [false, false, false]);

	const never = { ch: 'code', where: 5.5, late: false, wheel: 5000, full: 5000, fullTheme: 'basic-dark', went: 5000, waiting: 9, after: 60, from: 0, theme: 'basic-dark', opened: ['general', 'code'] };
	const narrow = (o) => narrowVerdict([{ ...never, asked: 720, panel: 720, ...o }], 'basic-dark normal')[0];
	assert.equal(narrow({}).ok, true);
	assert.equal(narrow({ panel: 722 }).ok, false, 'a page of another width proves nothing');
	assert.equal(narrow({ asked: 1920, panel: 1025 }).ok, true);
	assert.equal(narrow({ asked: 1920, panel: 720 }).ok, false);
	assert.equal(narrow({ went: 4000 }).ok, false);

	const words = (o) => rowTextVerdict([{ ...never, kind: 'Japanese', applied: true, ...o }], 'basic-dark normal')[0];
	assert.equal(words({}).ok, true);
	assert.equal(words({ applied: false }).ok, false, 'unchanged rows prove nothing');
	assert.equal(words({ went: 4000 }).ok, false);

	console.log('PASS FO-265 scroll rewrite: each new verdict fails on the fault and passes its neighbour');
}

{
	const { flingFilm, flingVerdict, FLING_FILM, lateCards, lateCardReading, listFinishVerdict, rosterPlace } = await import('../checks/perf-settings-chapter.check.mjs');
	const view = { width: 1920, height: 1080 }, box = { x: 627, y: 143, width: 685, height: 912 }, W = FLING_FILM.width, H = FLING_FILM.height, wheel = 1_000_000;
	const all = Array.from({ length: FLING_FILM.bands }, (_, k) => k), without = (...gone) => all.filter((k) => !gone.includes(k));
	const frame = (phase, inked = all, ground = () => 45) => {
		const data = Buffer.alloc(W * H * 4);
		for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
			const i = (y * W + x) * 4, band = Math.floor((y - 84) / 27), inDoc = x >= 313 && x < 656 && y >= 71 && y < 527;
			const ink = inDoc && inked.includes(band) && (y + phase) % 9 < 2 && (x + phase) % 9 < 6;
			const g = ink ? 210 : inDoc ? ground(band) : 20;
			data[i] = data[i + 1] = data[i + 2] = g; data[i + 3] = 255;
		}
		return encodePng({ width: W, height: H, data });
	};
	const at = (from, n, png) => Array.from({ length: n }, (_, k) => [from + k * 16.7, png]);
	const mask = (inked) => all.map((k) => (inked.includes(k) ? 1 : 0));
	const run = (seq, opts) => flingFilm(seq.map(([dt, png]) => ({ wall: wheel + dt, png })), { box, view, wheel, ...opts });
	const moveOk = (px) => flingVerdict({ committed: true, pending: 3, targetPending: true, wheel: 1200, wheelPending: 3, wheelTargetPending: true, sampled: true, start: 0, top: 2900, moved: 2900, height: 880, targetInView: true, empty: [] }, px)[3].ok;
	const SRC = frame(0), top = [0, 1, 2, 3], END = frame(4, top), BLANK = frame(4, []);
	const endFilm = [...at(-83.5, 5, SRC), ...at(16.7, 20, END)];
	const endDom = (settledAt, settled = mask(top)) => ({ dom: { source: mask(all), settled, settledAt, max: 1000 } });
	assert.equal(run(endFilm, endDom(1000)).atEnd, true);
	assert.equal(moveOk(run(endFilm, endDom(1000))), true, 'at the real end the strips that hold text are judged, however few');
	assert.equal(moveOk(run(endFilm, endDom(771))), false, '229 px short of the real end one occupied quarter still fails');
	assert.equal(moveOk(run(endFilm, endDom(997))), true, 'a wheel landing within its 3 px tolerance is at the end');
	assert.equal(moveOk(run(endFilm, endDom(996))), false, '4 px short is not the end');
	assert.equal(moveOk(run(endFilm, endDom(1000, mask([])))), false, 'a real end with no strip holding text cannot pass');
	assert.equal(moveOk(run([...at(-83.5, 5, SRC), ...at(16.7, 1, BLANK), ...at(33.4, 20, END)], endDom(1000))), false, 'one empty frame at the real end fails');

	const DST = frame(4), held = without(4, 10), mid = { dom: { source: mask(all), settled: mask(held), settledAt: 500, max: 1000 } };
	const rim = (png) => run([...at(-83.5, 5, SRC), ...at(16.7, 4, png), ...at(83.5, 20, DST)], mid);
	const late = rim(frame(4, held));
	assert.equal(late.bad.length, 0, 'a strip with no text or control is not a blank');
	assert.deepEqual(late.late, { ms: 66.8, strips: { 4: 66.8, 10: 66.8 } }, 'and it is listed with how long it was missing');
	assert.ok(rim(frame(4, without(2, 4, 10))).bad.length > 0, 'a strip with text missing is still a blank');
	const wide = run([...at(-83.5, 5, SRC), ...at(16.7, 4, frame(4, without(4, 5, 6))), ...at(83.5, 20, DST)], { dom: { source: mask(all), settled: mask(without(4, 5, 6)), settledAt: 500, max: 1000 } });
	assert.equal(wide.bad.length, 0, 'the quarter rule reads only the strips that hold something');
	assert.deepEqual(Object.keys(wide.late.strips), ['4', '5', '6']);
	const shifted = frame(4, held, (band) => (band >= 8 ? 90 : 45));
	assert.equal(run([...at(-83.5, 5, SRC), ...at(16.7, 4, shifted), ...at(83.5, 20, DST)], { ...mid, jump: true }).bad.length, 0, 'a frame nearer the finished view than the source view is judged by the finished page');
	const stale = frame(0, without(4), (band) => (band >= 8 ? 75 : 45));
	assert.ok(run([...at(-83.5, 5, SRC), ...at(16.7, 4, stale), ...at(83.5, 20, DST)], { ...mid, jump: true }).bad.length > 0, 'a frame nearer the source view is still judged by the source view');

	const label = 'basic-dark normal';
	const card = { name: 'Publisher', x0: 60, y0: 120, x1: 620, y1: 520 };
	const rimmed = (rimLit) => {
		const png = decodePng(frame(4, all));
		for (let y = 71; y < 527; y++) for (let x = 313; x < 656; x++) {
			const off = Math.min(...[card.y0, card.y1].map((edge) => Math.abs(y - Math.round((box.y + edge) * 0.5))), ...[card.x0, card.x1].map((edge) => Math.abs(x - Math.round((box.x + edge) * 0.5))));
			if (off <= 3) png.data.set(rimLit && off === 0 ? [255, 255, 255, 255] : [45, 45, 45, 255], (y * W + x) * 4);
		}
		return encodePng(png);
	};
	const RIM = rimmed(true), BARE = rimmed(false);
	const rimHeld = (frames) => run([...at(-83.5, 5, SRC), ...at(16.7, frames, BARE), ...at(16.7 * (frames + 1), 30, RIM)], { dom: { source: mask(all), settled: mask(all), settledAt: 500, max: 1000, cards: [card] } });
	const prompt = rimHeld(0), slow = rimHeld(6);
	assert.equal(prompt.cards.Publisher, 0, 'a rim drawn with the landing is on time');
	assert.ok(slow.cards.Publisher >= 80, `a rim held back is timed from the landing: ${slow.cards.Publisher}`);
	const film = (ms, name = 'Publisher') => ({ read: true, cards: { [name]: ms }, strips: 0 });
	const reading = (mine, main) => lateCardReading(mine, main, label);
	assert.equal(lateCards([{ px: slow }]).cards.Publisher, slow.cards.Publisher);
	const later = reading([film(400)], [film(100), film(150)]);
	assert.equal('ok' in later, false, 'a reading carries no verdict');
	assert.match(later.name, /reading only, no verdict/);
	assert.match(later.detail, /Publisher: 400 ms, main 150 ms, main's spread 50 ms/, 'both pages\' times are reported');
	assert.equal(later.spread, 'Publisher: 100 to 150 ms');
	assert.match(reading([film(0)], []).detail, /no card rim was late after the landing/);
	assert.match(reading([film(400)], [lateCards([])]).detail, /films could not be read/, 'an unread main film is said');
	assert.match(reading([], [film(0)]).detail, /no film of this page could be read/);
	assert.match(reading([film(400, 'Only here')], [film(0)]).detail, /Only here only on this page \(400 ms\); Publisher only on main/, 'a card one page shows is listed, never skipped silently');

	const sample = (landed, y, seen, waiting) => ({ height: 9000, waiting, landed, places: new Map([['row', y]]), inView: new Map([['row', seen]]) });
	const finish = (...samples) => listFinishVerdict([{ ch: 'code', where: 2.5, late: false, samples }], label)[0].ok;
	assert.equal(finish(sample(false, 100, 100, 9), sample(true, 100, 130, 0)), true, 'as drawn in the view is compared only from the landing on');
	assert.equal(finish(sample(false, 100, 100, 9), sample(true, 100, 100, 4), sample(true, 100, 102, 0)), false, 'a view that moves 2 px after the landing fails');
	assert.equal(finish(sample(false, 100, 100, 9), sample(false, 102, 100, 4), sample(true, 102, 100, 0)), false, 'a list growing 2 px before the landing fails');
	assert.equal(finish(sample(false, 100, 100, 9), sample(true, 100, 100, 4), sample(true, 102, 102, 0)), false, 'a list growing 2 px after the landing fails');
	assert.equal(finish(sample(false, 100, 100, 9), sample(false, 100, 100, 0)), false, 'a wheel that never lands fails');

	assert.equal(rosterPlace({ top: 9700, view: 900, max: 10000, rosterTop: 9500, rosterHeight: 500 }), 9100, 'near the page\'s end the roster sits lower, with a view of room below');
	assert.equal(rosterPlace({ top: 4000, view: 900, max: 10000, rosterTop: 4200, rosterHeight: 500 }), 4000, 'a centered roster with room stays');
	assert.equal(rosterPlace({ top: 10000, view: 900, max: 10000, rosterTop: 10400, rosterHeight: 400 }), null, 'a roster only in the last view has no such place');

	const scaled = (tops, more = {}) => scaledRowVerdict([{ scale: 125, zoom: 1.25, complete: true, at: 100, seen: tops.map((top) => ({ height: 40, drawn: 50, top })), ...more }], label)[0];
	assert.equal(scaled([100, 100.8, 99.2]).ok, true, 'a row within 1 screen px stays');
	assert.equal(scaled([100, 101.2]).ok, false, 'a row 1.2 screen px from where it stood fails');
	assert.equal(scaled([100, null]).ok, false, 'a row taken out of the page fails');
	assert.equal(scaled([100], { zoom: 1 }).ok, false, 'a page not at the scale proves nothing');
	assert.equal(scaled([100], { at: null }).ok, false, 'no row in view proves nothing');
	assert.equal(scaledRowVerdict([{ scale: 125, zoom: 1.25, complete: true, at: 100, seen: [{ height: 40, drawn: 40, top: 100 }] }], label)[0].ok, false, 'content above that kept its height proves nothing');

	const slid = (tops, more = {}) => slidingRowVerdict([{ resting: 100, pressed: 10, flipped: true, seen: tops.map((top) => ({ top })), ...more }], label)[0];
	assert.equal(slid([100, 100.5, 99.5]).ok, true, 'a row at its resting place passes');
	assert.equal(slid([100, 110]).ok, false, 'a row left where the slide drew it fails');
	assert.equal(slid([100], { pressed: 0 }).ok, false, 'a slide already over at the press proves nothing');
	assert.equal(slid([100], { flipped: false }).ok, false, 'a press that switched nothing proves nothing');
	assert.equal(slid([], { pressed: null }).ok, false, 'no sliding section caught proves nothing');

	const lateAt = (y) => ({ y, px: Math.round(y) });
	const heldLate = (after, more = {}) => lateHeightsVerdict([{ kind: 'wheel', moment: 'stopped', before: lateAt(300), moved: true, released: true, shrink: 977, mode: 'user with no anchor', after: after.map((y) => y == null ? null : lateAt(y)), ...more }], label)[0];
	const unmeasured = (row) => !row.ok && row.detail.startsWith('not measured: ');
	const red = (row) => !row.ok && !row.detail.startsWith('not measured: ');
	assert.equal(heldLate([300, 300.5]).ok, true, 'a row that stays while the pages above shrink passes');
	assert.ok(red(heldLate([-677, 300])), 'a row that left and came back after the view stopped fails');
	assert.equal(heldLate([300], { shrink: -2859 }).ok, true, 'pages above that grew are a real change');
	assert.ok(unmeasured(heldLate([300], { shrink: 0 })), 'pages above that kept their height prove nothing');
	assert.ok(unmeasured(heldLate([300], { moved: false })), 'a view that did not move proves nothing');
	assert.ok(unmeasured(heldLate([300], { released: false })), 'heights never released prove nothing');
	assert.ok(red(heldLate([null])), 'a row taken out of the page fails');
	assert.ok(unmeasured(heldLate([300], { before: null })), 'no row to follow proves nothing');
	assert.equal(heldLate([751.9], { before: lateAt(753.1) }).ok, true, 'one painted pixel is inside the limit');
	assert.ok(red(heldLate([302])), 'two painted pixels off fails');
	assert.ok(red(heldLate([298])), 'two painted pixels short fails');
	assert.ok(unmeasured(heldLate([300], { moment: 'in turn', groups: [900, 40] })), 'fewer than three pages in turn proves nothing');
	assert.ok(unmeasured(heldLate([300], { moment: 'in turn', groups: [900, 0, 40] })), 'a page that took no new height proves nothing');
	assert.equal(heldLate([300], { moment: 'in turn', groups: [900, -300, 40] }).ok, true, 'three pages in turn that leave the row pass');
	const flow = (px, ended = []) => px.map((at, i) => ({ px: at, y: at, t: i * 16, ended: ended.includes(i) }));
	const movingLate = (frames, more = {}) => heldLate([frames.at(-1).px], { moment: 'moving', before: lateAt(frames[0].px), frames, releasedAt: 1, bound: { step: 40, every: 16 }, ...more });
	assert.equal(movingLate(flow([100, 130, 170, 200, 200], [4])).ok, true, 'a row that only follows the key passes');
	assert.ok(red(movingLate(flow([100, 130, 110, 200]))), 'a frame against the key fails');
	assert.ok(red(movingLate(flow([100, 130, 800, 820]))), 'a jump past the scroll\u2019s own step fails');
	assert.equal(movingLate(flow([100, 130, 210]).map((frame, i) => i === 2 ? { ...frame, t: 48 } : frame)).ok, true, 'a missed frame carries two steps');
	assert.ok(red(movingLate(flow([100, 130, 160, 190], [2]))), 'a row that moves after the view came to rest fails');
	assert.ok(unmeasured(movingLate(flow([100, 130]), { bound: null })), 'no run to take the step from proves nothing');
	const nearEnd = (after, more = {}) => heldLate(after, { kind: 'standing still', moment: 'still', moved: false, room: 120, lastShrink: 210, lastDrawn: false, ...more });
	assert.equal(nearEnd([300]).ok, true, 'a row that stays near the end passes');
	assert.ok(red(nearEnd([510])), 'a row pulled by the end of the page fails');
	assert.ok(unmeasured(nearEnd([300], { lastDrawn: true })), 'a last page drawn before its height arrived proves nothing');
	assert.ok(unmeasured(nearEnd([300], { lastShrink: 100 })), 'a last page that lost less than the room below proves nothing');
	assert.equal(nearEnd([300], { room: 500, lastShrink: 708 }).ok, true, 'a row 500 px from the end that stays passes');
	assert.ok(unmeasured(nearEnd([300], { room: 500 })), 'a last page that lost less than 500 px proves nothing with 500 px below');

	const walk = (px, rested) => [...px, ...Array(6).fill(px.at(-1))].map((at, i) => ({ px: at, scroll: 1000 - at, over: i >= rested, all: true }));
	const first = (frames, more = {}) => firstMoveVerdict([{ input: 'page up', moved: true, frames, ...more }], label)[0];
	assert.equal(first(walk([50, 200, 450, 700, 700], 4)).ok, true, 'a row that only follows the key passes');
	assert.ok(red(first(walk([50, 450, 205, 700], 3))), 'a frame against the key fails');
	assert.equal(first(walk([50, 450, 449, 700], 3)).ok, true, 'one painted pixel against is inside the limit');
	assert.ok(red(first([...walk([50, 450, 700, 700], 2), { px: 690, scroll: 310, over: true, all: true }])), 'a row that moves after rest fails');
	assert.equal(first(walk([50, 450, 700], 9).concat(Array(30).fill({ px: 700, scroll: 300, over: false, all: true }))).ok, true, 'thirty still frames are a rest when no end event comes');
	assert.equal(first(walk([600, 300, 100, 100], 3), { input: 'page down' }).ok, true, 'a downward key moves the row up');
	assert.ok(red(first(walk([600, 300, 420, 100], 3), { input: 'wheel down' })), 'a frame against a downward wheel fails');
	assert.ok(unmeasured(first(walk([50, 50], 1), { moved: false })), 'an input that moved nothing proves nothing');
	assert.ok(unmeasured(first(walk([50, 200], 99))), 'a view never at rest proves nothing');
	assert.ok(unmeasured(first([], { gap: 'no row stood in view to follow' })), 'no row to follow proves nothing');

	assert.equal(first(walk([50, 200, 500, 611], 3), { input: 'long wheel up', asked: 561 }).ok, true, 'a wheel that lands where it asked passes');
	assert.ok(red(first(walk([50, 200, 700, 950], 3), { input: 'long wheel up', asked: 561 })), 'a wheel that lands past what it asked fails');
	assert.ok(red(first(walk([50, 200, 400, 400], 2), { input: 'long wheel up', asked: 561 })), 'a wheel that comes up short fails');
	assert.equal(heldLate([-677, 300], { kind: 'scroll bar' }).reading, true, 'a scroll bar row is a reading');
	assert.equal(heldLate([-677, 300]).reading, false, 'a wheel row is judged');

	assert.equal(nearEnd([0], { atEnd: true, before: lateAt(0), room: 500, lastShrink: 791 }).ok, true, 'a reader at the end who stays there passes');
	assert.ok(red(nearEnd([756], { atEnd: true, before: lateAt(0), room: 500, lastShrink: 791 })), 'a reader left far above the end fails');

	assert.ok(red(nearEnd([300], { sameCall: lateAt(640) })), 'a row moved by the heights call and put back by a later repair fails');
	assert.equal(nearEnd([300], { sameCall: lateAt(300) }).ok, true, 'a row the heights call leaves in place passes');

	console.log('PASS FO-265 scroll-check corrections: real end, strips with text, landing, roster place');
}
