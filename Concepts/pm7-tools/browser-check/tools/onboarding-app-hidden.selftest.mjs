// The rows of checks/onboarding-app-hidden.check.mjs on constructed pictures and constructed rows (no browser):
// node tools/onboarding-app-hidden.selftest.mjs
//
// VIBE-KITREAD K1 (FO252-254-KIT-READ): row (12) judged one share of the screen around the window — 0.1 % of about
// 490-560k px, so about 500 px — and logged the largest difference (`d.max`) without judging it. A held part of 22x22
// px therefore passed at any contrast, and so did a single 255-level dot. The share of a large area cannot see a small,
// strong fault; a 15x15 block's mean (FINAL60's bar: a change of more than 12 grey levels counts,
// FINAL60-CLOSEFIX-REPORT.md:12) and the pixels over 40 levels can. The first half of this file records the false PASS
// as the row judged it at f1d4b290e4; the second half judges the same pictures with the block and the strong pixels.
import assert from 'node:assert/strict';
/* the check's own judges, as the row calls them (a dynamic import, so a missing one fails the assertion it belongs to
   and not the module's link) */
const { groundDiff, groundVerdict, heldCoverage, APP_PARTS, edgeShare, edgeBlocks, blockDiff, coverVerdict, driftVerdict } = await import('../checks/onboarding-app-hidden.check.mjs');

/* the judged area of a ground cell at 1440x900: the screen less the window grown by 120 px and the demo bar, about
   500k px there. Constructed flat: the plain ground under the dim. */
const W = 1440, H = 900;
const flat = (v = 26) => {
	const data = new Uint8Array(W * H * 4);
	for (let i = 0; i < W * H; i++) { data[i * 4] = v; data[i * 4 + 1] = v + 2; data[i * 4 + 2] = v + 5; data[i * 4 + 3] = 255; }
	return { width: W, height: H, data };
};
const add = (im, x, y, w, h, d) => {
	for (let yy = y; yy < y + h; yy++) for (let xx = x; xx < x + w; xx++) {
		const i = (yy * W + xx) * 4;
		for (let k = 0; k < 3; k++) im.data[i + k] = Math.min(255, im.data[i + k] + d);
	}
};
const skip = [];   /* the window (grown 120 px) and the demo bar are left out of the judged area: none in this picture */
/* the row as it judged at f1d4b290e4: a share of the area, and nothing else */
const shareOnly = (d) => d.share <= 0.001;

const ground = flat();

/* 1. the same picture twice: nothing differs, at any measure */
const clean = groundDiff(ground, flat(), skip, 3);
assert.equal(clean.share, 0, 'two identical pictures differ in no pixel');
assert.equal(clean.n, W * H, 'the whole picture is judged');
assert.equal(clean.max, 0, 'the largest difference is 0');
assert.equal(shareOnly(clean), true, 'the row as it judged passes the clean picture');

/* 2. FINAL60's own unit: a 15x15 block at 16 grey levels, a held part that escaped the hide. K1's 22x22 at any contrast
   is this, smaller: 225 px of 1,296,000. */
const block16 = flat();
add(block16, 700, 400, 15, 15, 16);
const k1 = groundDiff(ground, block16, skip, 3);
assert.ok(k1.share < 0.001, `K1: the share the row judged passes a 15x15 block at 16 levels: ${(k1.share * 100).toFixed(3)} % of ${k1.n} px`);
assert.equal(shareOnly(k1), true, 'K1: the row as it judged (a share only) PASSES a 15x15 painted part at 16 levels');
assert.ok(k1.block.mean > 12, `the block's mean is over FINAL60's 12-level bar: ${k1.block.mean.toFixed(2)} levels at ${JSON.stringify(k1.block.at)}`);
assert.equal(groundVerdict(k1, clean).ok, false, 'K1: the row must FAIL a 15x15 block over the bar');
assert.match(groundVerdict(k1, clean).why, /block/);

/* 2b. the bar's own edge: a change of 12 levels or less is not a change (FINAL60: "more than 12"). */
const block12 = flat();
add(block12, 700, 400, 15, 15, 12);
const at12 = groundDiff(ground, block12, skip, 3);
assert.equal(shareOnly(at12), true, 'the share passes 12 levels, as it should');
assert.equal(groundVerdict(at12, clean).ok, true, `12 levels is not over the bar: ${groundVerdict(at12, clean).why}`);

/* 3. one 255-level dot: 1 px of 1,296,000, a block mean of 1.13 levels, so neither the share nor the block sees it —
   the strongest pixels must. */
const dot = flat();
add(dot, 100, 100, 1, 1, 220);
const one = groundDiff(ground, dot, skip, 3);
assert.ok(one.share < 0.001, `K1: the share passes one dot: ${(one.share * 100).toFixed(4)} %`);
assert.ok(one.block.mean <= 12, `K1: the block's mean passes one dot: ${one.block.mean.toFixed(2)} levels`);
assert.equal(one.strong, 1, 'one pixel differs by more than 40 levels');
assert.equal(groundVerdict(one, clean).ok, false, 'K1: the row must FAIL a single 255-level dot in the judged area');
assert.match(groundVerdict(one, clean).why, /40 levels/);

/* 3b. and the page's own motion, which the reference against a second reference measures: as many strong pixels as it
   shows are not the open's fault. */
assert.equal(groundVerdict(one, { share: 0, n: W * H, block: { mean: 0, at: null, n: 0 }, strong: 1 }).ok, true,
	'a strong pixel the page moves outside the window is not a held part drawn over the dim');
assert.equal(groundVerdict(one, { share: 0, n: W * H, block: { mean: 0, at: null, n: 0 }, strong: 0 }).ok, false,
	'the same pixel with no motion in the reference is');

/* 4. a picture that is not the same size cannot be judged: a share of 1, a block of 255, strong of Infinity — never a pass */
const wrong = groundDiff(ground, { width: 10, height: 10, data: new Uint8Array(400) }, skip, 3);
assert.equal(wrong.n, 0, 'no pixel could be judged');
assert.equal(groundVerdict(wrong, clean).ok, false, 'an unjudgeable pair never passes');

/* 5. a zero-pixel area (every pixel skipped) is not a pass either */
assert.equal(groundVerdict(groundDiff(ground, flat(), [{ left: 0, top: 0, right: W, bottom: H }], 3), clean).ok, false,
	'with every pixel skipped the row judged nothing');

/* ---- VIBE-KITREAD K2 (FO252-254-KIT-READ): rows (5), (6) and (8) judged shares of the area outside the window, and row
   (5)'s "shows no app structure" clause was the row's own selection predicate. 1.5 % of about 500k px is 7.5-8.4k px
   and 0.5 % is 2.5-2.8k px: a frame carrying a 15x15 block of app (0.04 %) passed all three. The block sees it, and
   (8) also takes FINAL60's bar (the block's mean difference from the settled open, 12 levels) where the click's dim and
   the window's own scrim are the same paint. */
const rects = [[0, W, 0, H]];   /* the judged area as one rectangle: no window mounted in these pictures */
/* row (5) as it judged at f1d4b290e4: the frame is selected by its share, and the row then asserted that same selection */
const selects = (edges, flat = 0.015) => edges < flat;
/* a frame with a drawn glyph in it: a 12x12 patch of 30-level stripes, 72 px of structure in a 15x15 block, 0.008 % of
   the area */
const glyph = () => {
	const im = flat();
	for (let y = 400; y < 412; y += 2) for (let x = 700; x < 712; x++) {
		const i = (y * W + x) * 4;
		for (let k = 0; k < 3; k++) im.data[i + k] = Math.min(255, im.data[i + k] + 30);
	}
	return im;
};
const frame = glyph();
const share5 = edgeShare(frame, rects);
assert.ok(share5 < 0.015, `K2: the share row (5) judges passes a drawn glyph: ${(share5 * 100).toFixed(4)} % of the outside area (line 1.5 %)`);
assert.ok(share5 < 0.005, `K2: row (8)'s share passes it too: ${(share5 * 100).toFixed(4)} % (line 0.5 %)`);
assert.equal(selects(share5), true, 'K2: row (5) as it judged (the share that selects the frame, then asserted of the selected frame) PASSES a drawn glyph outside the window');
const blocks = edgeBlocks(frame, rects);
assert.ok(blocks.max >= 40, `the drawn glyph fills a 15x15 block with structure: ${blocks.max} px at ${JSON.stringify(blocks.at)}`);
assert.equal(coverVerdict({ edges: share5, block: blocks.max }, 0.015).ok, false, 'K2: row (5) must FAIL that frame, not select it and agree with itself');
assert.equal(coverVerdict({ edges: 0, block: 0 }, 0.015).ok, true, 'K2: the plain ground under the dim still passes row (5)');
const still = flat();
assert.equal(edgeBlocks(still, rects).max, 0, 'the plain ground has no structure in any block');
assert.equal(coverVerdict({ edges: 0, block: edgeBlocks(still, rects).max }, 0.015).ok, true, 'and it passes row (5) and (6)');

/* (8): the settled open as the reference — a 15x15 part at 13 levels is over FINAL60's bar, and its share of the area is
   under the 0.5 % the row judged */
const settled = flat();
const part = flat();
add(part, 300, 200, 15, 15, 13);
const drift = blockDiff(part, settled, rects);
assert.equal(drift.mean, 13, `the block's mean difference from the settled open is 13 levels at ${JSON.stringify(drift.at)}`);
assert.ok(225 / (W * H) < 0.005, 'the part is 0.017 % of the area, far under row (8)\'s 0.5 %');
assert.equal(driftVerdict({ share: 225 / (W * H), blockMean: drift.mean }).ok, false, 'K2: row (8) must FAIL a 15x15 part at 13 levels');
assert.equal(driftVerdict({ share: 225 / (W * H), blockMean: blockDiff(flat(), settled, rects).mean }).ok, true, 'and pass a frame that is the settled open');

/* ---- VIBE-KITREAD K3 (FO252-254-KIT-READ): every reference the check builds came from the page's own data-o55-held, so
   a page that marked one body child fewer held (a regression in setInert's list) drew that part while every held part was
   properly hidden — and row (1), its leak scan, row (2)'s page-switch reference and row (12)'s visibility reference all
   agreed with it. Constructed: the same open with one part left out of the held list. */
/* row (1) as it judged at f1d4b290e4 */
const coverageAsJudged = (o) => o.held > 0 && o.hiddenHeld === o.held && o.leaks === 0;
const good = { held: 8, hiddenHeld: 8, leaks: 0, omitted: [], knownDrawn: [] };
assert.equal(coverageAsJudged(good), true, 'the page that holds every part passes the row as it judged');
assert.equal(heldCoverage(good).ok, true, `and it passes the row with the coverage: ${heldCoverage(good).why}`);

/* an omitted body child: 7 of 7 held parts hidden, nothing inside them draws — the row as it judged passes it */
const omittedOne = { held: 7, hiddenHeld: 7, leaks: 0, omitted: ['#pm56-layers'], knownDrawn: [] };
assert.equal(coverageAsJudged(omittedOne), true, 'K3: row (1) as it judged PASSES a page that held 7 parts and drew an eighth it never marked');
assert.equal(heldCoverage(omittedOne).ok, false, 'K3: the row must FAIL it: the part the page did not hold was drawn outside every reference');
assert.match(heldCoverage(omittedOne).why, /did not hold/);

/* the same page with the omission put on the page's free list instead: the held list is complete, and only the parts the
   check names itself can see it */
const freeListed = { held: 7, hiddenHeld: 7, leaks: 0, omitted: [], knownDrawn: ['#pm56Fx'] };
assert.equal(coverageAsJudged(freeListed), true, 'K3: row (1) as it judged PASSES a page whose free list excuses an app part');
assert.equal(heldCoverage(freeListed).ok, false, 'K3: a named app part drawn under the dim must fail the row');
assert.match(heldCoverage(freeListed).why, /named app parts/);

/* the parts the check names itself are the ones the cold cell already names, plus .app-shell (the lens layer's holder) */
assert.deepEqual(APP_PARTS, ['#pmRoot', '#pmOverlayRoot', '#pm56Fx', '.app-shell', '.pm56-host'], 'K3: the app parts the check names itself');

/* and a page that holds nothing at all is not a pass either, as before */
assert.equal(heldCoverage({ held: 0, hiddenHeld: 0, leaks: 0, omitted: [], knownDrawn: [] }).ok, false);
assert.equal(heldCoverage({ held: 8, hiddenHeld: 8, leaks: 1, omitted: [], knownDrawn: [] }).ok, false, 'a visible descendant that draws still fails');

console.log('PASS row (1) fails a page that held one part fewer than it drew, and a page whose free list excuses an app part (VIBE-KITREAD K3)');
console.log('PASS the ground row judges a 15x15 block over FINAL60\'s 12 levels and a single 255-level dot, which its share (0.1 % of the area) passed (VIBE-KITREAD K1)');
console.log('PASS the cold rows judge a 15x15 block of structure (a drawn glyph, 0.008 % of the area) and, in (8), a 15x15 part over FINAL60\'s 12 levels, which their shares (1.5 % and 0.5 %) and row (5)\'s own selection passed (VIBE-KITREAD K2)');
