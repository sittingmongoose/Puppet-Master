// The frames row (0) of checks/onboarding-close-cost.check.mjs reads, on constructed cycles (no browser):
// node tools/onboarding-close-cost.selftest.mjs
//
// VIBE-KITREAD K4 (FO252-254-KIT-READ): the row sampled eight frames from the open CALL (`fading(8)` right after
// `O.ui.open()`). The mount lands 250-450 ms after that call on a loaded host — the commit's own figure, 15-27 frames —
// so a held part whose opacity transition starts at the mount (NieR's Pod: "faded out after the mount and back in late")
// was outside the window, and on a loaded host the row could not be red for the fault it names. The watch now reads
// every frame from the call until eight after the window first settles, and eight after the close.
import assert from 'node:assert/strict';
import { fadeWindow } from '../helpers/fade-watch.mjs';

/* the old rule, as the row sampled at f1d4b290e4: eight frames from the open call, and eight from the close */
const asJudged = ({ start, close, n = 8 }) => {
	const out = [];
	for (let f = start; f < start + n; f++) out.push(f);
	if (close != null) for (let f = close; f < close + n; f++) out.push(f);
	return out;
};

/* the page at 60 Hz: open() at frame 0, the window settles at frame 18 (300 ms, inside the 250-450 ms the commit
   measured for the mount on a loaded host), the close called at frame 90 */
const open = 0, settle = 18, close = 90;
const frames = Array.from({ length: 140 }, (_, i) => i);
const pod = [18, 19, 20, 21, 22, 23, 24, 25];   /* the Pod's opacity transition: it starts at the mount, eight frames */

/* 1. the fault the row names, at the mount: K4 */
const old = asJudged({ start: open, close });
assert.equal(pod.some((f) => old.includes(f)), false, 'K4: the row as it sampled reads NO frame of a fade that starts at the mount (frames 18-25)');
const now = fadeWindow({ frames, settle, close });
assert.equal(pod.every((f) => now.includes(f)), true, 'K4: every frame of the mount\'s fade is now read');
assert.equal(fadeWindow({ frames: [settle], settle, close }).length, 1, 'the frame the window settles in is read');

/* 2. and the close is still sampled, eight frames from the call to it, as before */
const after = [90, 91, 92, 93, 94, 95, 96, 97];
assert.equal(after.every((f) => now.includes(f)), true, 'the eight frames from the close are read, as the row always did');
assert.equal(fadeWindow({ frames: [98], settle, close }).length, 0, 'and the ninth is not');
assert.equal(fadeWindow({ frames: [26], settle, close }).length, 0, 'eight frames after the settle is the end of the open side');

/* 3. a window that never settles: the whole open is read, so nothing that starts late is missed */
assert.equal(fadeWindow({ frames: [500], settle: null, close: null }).length, 1, 'with no settle seen yet every frame is read');
assert.equal(fadeWindow({ frames: [500], settle: null, close: 90 }).length, 0, 'and past the close\'s own eight frames it stops');

/* 4. the first frames are still read (the hide's own switch), as they were */
assert.equal(fadeWindow({ frames: [0, 1, 2, 3, 4, 5, 6, 7], settle, close }).length, 8, 'the eight frames from the open call are still read');

/* 5. the frames the check hands it are read one at a time during the cycle: the page asks about one frame and scans when
   it is told to, so the rule and the loop agree */
let scanned = 0;
for (let f = 0; f <= 100; f++) if (fadeWindow({ frames: [f], settle: f >= settle ? settle : null, close: f >= close ? close : null }).length) scanned++;
assert.equal(scanned, 26 + 8, 'the loop scans every frame of the open to eight after the settle (0-25, 26 frames) and the eight from the close');
console.log('PASS row (0) reads the frames of the mount (eight frames from the settle) as well as the close, where the eight frames from the open call missed a fade that starts at the mount (VIBE-KITREAD K4)');
