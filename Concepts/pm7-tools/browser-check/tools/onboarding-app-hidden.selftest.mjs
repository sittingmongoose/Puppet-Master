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
const { groundDiff, groundVerdict } = await import('../checks/onboarding-app-hidden.check.mjs');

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

console.log('PASS the ground row judges a 15x15 block over FINAL60\'s 12 levels and a single 255-level dot, which its share (0.1 % of the area) passed (VIBE-KITREAD K1)');
