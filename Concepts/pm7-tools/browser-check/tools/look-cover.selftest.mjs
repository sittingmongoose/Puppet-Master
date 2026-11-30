// t.app.look's cover wait (VIBE-KIT4 A-3, VIBE-DRAFTREAD A-3): the decision for one reading, and the wiring the config
// uses to reach it. No browser, no page: the wait is driven here with a scripted clock.
// node tools/look-cover.selftest.mjs
//
// What it pins. A look's cover lifts on frames, so a window Chrome throttles never lifts it for the window's own reason.
// Before this, the wait was one 20 s waitForFunction and then a hard fail that read as the page's fault. Now:
//   - the page counted no animation frame for stallMs -> could not judge, named with the count, at about 3 s;
//   - the page is being drawn and still holds the cover at 20 s -> a cover that never lifted, failed by name;
//   - a cover that clears at any point -> clear, as before, with the 20 s bound unchanged.
// The config's own text is pinned too, so a revert to the inline wait (which VIBE-DRAFTREAD ran) is red here.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import { LOOK_COVER, armCoverFrames, coverStep, readCover } from '../helpers/look-cover.mjs';

const misses = [];
function check(name, fn) { try { fn(); } catch (e) { misses.push(name + ': ' + e.message); } }

/* the wait as the config runs it: a scripted [ms, read] list, the same state the watcher keeps */
const run = (reads, limits = LOOK_COVER) => {
	let state = { startedAt: 0, frames: 0, advancedAt: 0 };
	for (const [now, read] of reads) {
		const step = coverStep(state, read, now, limits);
		if (step.done) return step.verdict;
		state = step.state;
	}
	const last = reads.at(-1);
	throw new Error(`the wait never decided: ${reads.length} readings, the last at ${last[0]} ms with the cover ${last[1].covered ? 'up' : 'clear'} and ${last[1].frames} frames counted`);
};
const cover = (frames, ms, extra = {}) => ({ covered: true, frames, busy: true, theme: 'nier-dark', plate: '#o55np-reboot at 0,0,1920,1080, pointer-events none', calm: null, ms, ...extra });
/* a drawn page: rAF ticks every frame, so 60 a second */
const drawn = (upTo, every = 250) => Array.from({ length: Math.ceil(upTo / every) + 1 }, (_, k) => [k * every, cover(Math.round((k * every) / 1000 * 60), upTo)]);

check('the bound is unchanged', () => {
	assert.equal(LOOK_COVER.ms, 20000, 't.app.look still waits 20 s at most');
	assert.ok(LOOK_COVER.stallMs > 0 && LOOK_COVER.stallMs < LOOK_COVER.ms, 'the stall is noticed well inside the bound: it is said in a few seconds, not after twenty');
	assert.ok(LOOK_COVER.poll > 0 && LOOK_COVER.poll <= 500, 'and it reads the page often enough to see a stall');
});

check('a cover that clears', () => {
	const v = run([[0, cover(0, 0)], [250, { covered: false, frames: 15 }]]);
	assert.equal(v.state, 'clear');
	assert.equal(v.ok, true, 'a clear cover is a pass, and adds no sleep');
	assert.equal(v.ms, 250, 'and it says how long it took');
});
check('the NieR reboot clears after its own transition', () => {
	assert.equal(run([[0, cover(0, 0)], [250, cover(15, 0)], [500, cover(30, 0)], [750, cover(45, 0)], [1000, { covered: false, frames: 60 }]]).state, 'clear', 'a look that takes a second to lift still passes');
});

check('a cover that never lifts on a page that is being drawn', () => {
	const v = run(drawn(20000));
	assert.equal(v.state, 'stuck', 'twenty seconds of drawn frames and the cover still up is the page\'s cover');
	assert.equal(v.ok, false, 'it fails, it is not a could-not-judge');
	assert.match(v.detail, /PM_LOOK_COVERED\(\) stayed true for 20000 ms with the pointer held by the NieR reboot plate/);
	assert.match(v.detail, /a press sent now would be lost/);
	assert.match(v.detail, /this is a cover that never lifted/, 'and it names what happened, so the next reader does not take it for a stalled window');
});
check('a slow page is still a page', () => {
	const slow = Array.from({ length: 81 }, (_, k) => [k * 250, cover(1 + Math.floor((k * 250) / 500), 0)]);
	assert.equal(run(slow).state, 'stuck', 'a page drawn at two frames a second is being drawn: its stuck cover is still its own');
});

check('a window that is not drawn', () => {
	const v = run([[0, cover(0, 0)], [250, cover(0, 0)], [1000, cover(0, 0)], [3000, cover(0, 0)]]);
	assert.equal(v.state, 'could-not-judge', 'no frame in three seconds is the window, not a cover the page is failing to clear');
	assert.equal(v.ok, false, 'could not judge is never a pass');
	assert.match(v.detail, /^could not judge: the page counted no animation frame for 3000 ms \(0 in 3000 ms\)/, 'and it says the reason, with the count');
	assert.match(v.detail, /an occluded or throttled window/, 'naming the window so a lane does not chase the page');
	assert.match(v.detail, /PM_LOOK_COVERED\(\) stayed true/, 'and the cover state it saw');
	assert.ok(v.ms < 5000, `it is said in ${v.ms} ms, not after a 20 s wait`);
});
check('a stall that recovers is not judged', () => {
	const reads = [[0, cover(0, 0)], [250, cover(0, 0)], [2500, cover(0, 0)], [3000, cover(3, 0)], [3250, { covered: false, frames: 18 }]];
	assert.equal(run(reads).state, 'clear', 'frames arriving again inside the stall window keep the wait going');
});
check('a page that cannot be read at all', () => {
	// the watcher turns an unreadable page into could-not-judge; its wording is the watcher's, so pin what it must say
	const src = readFileSync(new URL('../helpers/look-cover.mjs', import.meta.url), 'utf8');
	assert.match(src, /could not judge: the page could not be read \$\{now - startedAt\} ms into the cover wait/, 'an unreadable page is could-not-judge with its own reason, not a cover that never cleared');
});

check('the page functions carry nothing from the module', () => {
	const window = { PM_LOOK_COVERED: () => true, PM_THEME_TRANSITION: { busy: () => true }, __kitCoverFrames: 42 };
	const plate = { id: 'o55np-reboot', getBoundingClientRect: () => ({ left: 0, top: 0, width: 1920, height: 1080 }), style: { pointerEvents: 'none' } };
	const document = { documentElement: { getAttribute: () => 'nier-dark' }, getElementById: (id) => (id === 'o55np-reboot' ? plate : null) };
	const read = vm.runInNewContext('(' + readCover.toString() + ')()', { window, document, PM_LOOK_COVERED: window.PM_LOOK_COVERED, PM_THEME_TRANSITION: window.PM_THEME_TRANSITION });
	assert.deepEqual(JSON.parse(JSON.stringify(read)), { covered: true, frames: 42, busy: true, theme: 'nier-dark', plate: '#o55np-reboot at 0,0,1920,1080, pointer-events none', calm: null }, 'readCover runs in a page with only window and document: its plate naming is its own, so evaluate() can serialise it');
	const frames = [];
	const clock = { window: { __kitCoverFrames: 9 } };
	vm.runInNewContext('(' + armCoverFrames.toString() + ')()', { window: clock.window, requestAnimationFrame: (fn) => frames.push(fn) });
	assert.equal(frames.length, 1, 'armCoverFrames starts one clock');
	assert.equal(clock.window.__kitCoverFrames, 0, 'and zeroes the counter');
	frames[0](); frames[0]();
	assert.equal(frames.length, 3, 'each frame schedules the next');
});

check('the config uses it', () => {
	const cfg = readFileSync(new URL('../browser-check.config.mjs', import.meta.url), 'utf8');
	assert.match(cfg, /import \{ waitCover \} from '\.\/helpers\/look-cover\.mjs';/, 'look() takes the wait from helpers/look-cover.mjs');
	assert.match(cfg, /const cover = await waitCover\(t, f0, name\);/, 'and hands it the app\'s own frame');
	assert.match(cfg, /if \(cover\.ok\) t\.log\(`look \$\{name\}: cover clear \(PM_LOOK_COVERED\(\) false\) \$\{Date\.now\(\) - coverAt\} ms after the painted state`\);/, 'a clear cover is the log line it always was');
	assert.match(cfg, /else await t\.check\(`look \$\{name\} cover clears`, false, cover\.detail, \{ hard: true \}\);/, 'a cover that does not clear is the named check, hard, with the verdict\'s own detail');
	assert.equal(/waitForFunction\(\(\) => !\(window\.PM_LOOK_COVERED && PM_LOOK_COVERED\(\)\)/.test(cfg), false, 'the inline 20 s-only wait is gone: a stalled window has no way to say so in it');
	assert.equal(/PM_LOOK_COVERED\(\) stayed true for \$\{coverMs\} ms/.test(cfg), false, 'and the old failure text (which read as the page\'s fault) is gone with it');
});

if (misses.length) { console.error(misses.join('\n')); process.exit(1); }
console.log(`PASS look cover: a drawn page's stuck cover fails by name, a window that is not drawn is could-not-judge with the count, and a cover that clears passes (${LOOK_COVER.ms} ms bound, stall after ${LOOK_COVER.stallMs} ms)`);
