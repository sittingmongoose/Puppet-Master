// The More options probe of checks/perf-settings-chapter.check.mjs (ARM_MORE) on a constructed page (no browser):
// node tools/more-options-arm.selftest.mjs
//
// VIBE-KITREAD K7 (FO252-254-KIT-READ): nothing in tools/ witnessed the logic F added to PM7PERF-R92-ENDPOINT-BOX and
// PM7PERF-R92-GLASS-ADOPTION. Three of its decisions are the row's whole judgement and a later edit could reverse any of
// them in silence:
//   boxAt      the opening's last frame is a RECT at the keyframe's height, read with that height on the element for one
//              read and taken off again — not scrollHeight, which counts a section the reveal has not shown yet (10 px
//              down: inside the scrollable overflow, outside the painted box);
//   revealShift  a row's drawn position is its rect less its section block's translateY, because the reveal's 260 ms can
//              outlast the opening's 245-255 ms;
//   endBox     the box the opening's final frame paints, taken from the animation's last keyframe.
// The page is a fake DOM under node's vm (the pattern tools/glass-show-watch.selftest.mjs uses for the page probes): the
// same function the check evaluates in the browser, driven through one opening by hand.
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { ARM_MORE } from '../checks/perf-settings-chapter.check.mjs';
import { settleBox } from '../helpers/box-settle.mjs';

/* one fake element: a rect (its height is the height style it is given, else the resting height), its computed style, its
   own closest/querySelector(All)/matches/attributes */
const frames = [];
const el = (tag, extra = {}) => Object.assign(Object.create(prototype), {
	tagName: tag.toUpperCase(), id: '', className: '', children: [], parentElement: null, attributes: new Set(), style: {},
	restH: 758.3, rectW: 600, rectTop: 100,
	getBoundingClientRect() { const height = this.style.height !== undefined ? parseFloat(this.style.height) : this.restH; return { width: this.rectW, height, top: this.rectTop, bottom: this.rectTop + height }; },
	getAttribute(n) { return this.attributes.has(n) ? this.attrs?.[n] ?? '' : null; },
	setAttribute(n, v) { this.attributes.add(n); },
	hasAttribute(n) { return this.attributes.has(n); },
	closest(sel) { return sel === '.section-block' ? this.block || null : sel === 'details.pm51-advanced > summary' && this.isSummary ? this : null; },
	matches(sel) { return sel === '.pm51-advanced-body' ? this.isMoreBody === true : false; },
	querySelector(sel) { return sel === ':scope > .pm51-advanced-body' ? this.moreBody || null : null; },
	querySelectorAll(sel) {
		if (sel === 'section.settings-section') return this.sections || [];
		if (sel === '.setting-row') return this.rows || [];
		if (sel === '[data-o55-fill="pending"]') return (this.pending || []);
		return [];
	},
	getAnimations() { return []; },
	focus() {},
	scrollIntoView() {},
}, extra);
/* every element inherits from this, so ARM_MORE's patch of Element.prototype.animate is what a body's animate() reaches */
const prototype = { animate: null };
const css = (n) => ({
	transform: (n.blockCss && n.blockCss.transform) || 'none',
	getPropertyValue(name) { return (n.borders && n.borders[name]) || '0'; },
});
let root, details, body, summary, block, row, section;
function page() {
	frames.length = 0;
	root = el('div'); root.id = 'pm-settings-root';
	details = el('details', { className: 'pm51-advanced' }); details.open = false;
	summary = el('summary', { isSummary: true }); summary.parentElement = details;
	body = el('div', { className: 'pm51-advanced-body', isMoreBody: true });
	body.parentElement = details; details.moreBody = body;
	details.querySelector = (sel) => (sel === ':scope > .pm51-advanced-body' ? body : null);
	summary.parentElement = details;
	/* a section block translated 10 px down by the reveal, holding one row whose rect includes that 10 px */
	block = el('div', { className: 'section-block', blockCss: { transform: 'matrix(1, 0, 0, 1, 0, 10)' } });
	section = el('section', { className: 'settings-section' }); section.attributes.add('data-lg-kind');
	section.attrs = { 'data-section-id': 'code' }; section.borders = { 'border-top-width': '1px', 'border-right-width': '1px', 'border-bottom-width': '1px', 'border-left-width': '1px' };
	row = el('div', { className: 'setting-row' }); row.id = 'setting-x'; row.block = block; row.restH = 20; row.rectTop = 850;
	body.sections = [section]; body.rows = [row]; body.pending = []; body.scrollHeight = 778.3;
	root.contains = (n) => n === summary || n === details || n === body;
	Element_stub.prototype.animate = function (keyframes) { const a = origAnimate(keyframes); this.__anim = a; return a; };
}
/* the vm's Element.prototype.animate original: a fake animation whose last keyframe is the given height */
const Element_stub = { prototype };   /* the one prototype every fake element inherits from */
function origAnimate(keyframes) {
	const end = keyframes[keyframes.length - 1];
	let release;
	const finished = new Promise((res, rej) => { release = { res, rej }; });
	return { effect: { getKeyframes: () => [{ height: '0px' }, { height: end }] }, finished, release };
}
function context() {
	const listeners = { click: [], documentClick: [] };
	const ctx = vm.createContext({
		document: {
			documentElement: { dataset: { motion: 'full' }, hasAttribute: () => false },
			getElementById: (id) => (id === 'pm-settings-root' ? root : null),
			addEventListener: (ty, fn) => listeners.documentClick.push(fn),
			removeEventListener: () => {},
		},
		Element: Element_stub,
		getComputedStyle: css,
		matchMedia: () => ({ matches: false }),
		requestAnimationFrame: (fn) => { frames.push(fn); return frames.length; },
		queueMicrotask: (fn) => queueMicrotask(fn),
		Promise,
		parseFloat,
		Number,
		String,
		Object,
		RegExp,
		Math,
	});
	ctx.window = ctx;
	ctx.window.addEventListener = (ty, fn) => listeners.click.push(fn);
	ctx.window.removeEventListener = () => {};
	ctx.window.PM51 = { revealSetting: () => 'o55fs.pending' };
	ctx.__listeners = listeners;
	vm.runInContext('window.__pscSettle = ' + settleBox.toString(), ctx);
	return ctx;
}
const drain = (n) => { for (let i = 0; i < n; i++) { const q = frames.splice(0); for (const fn of q) fn(); } };


/* one opening, by hand: the click's own frame, the animation's first frame, then finished. transform: the section block's
   computed transform, which is the reveal's own 10 px translateY while it waits (will-reveal) or runs (is-revealed). */
async function opening({ transform, end = 768, growAt = null, grow = 0 }) {
	page();
	block.blockCss = { transform };
	const ctx = context();
	vm.runInContext('(' + String(ARM_MORE) + ')()', ctx);
	const click = ctx.__listeners.click[0];
	click({ target: summary });
	assert.equal(ctx.window.__pscMore.attempts.length, 1, 'the click started one attempt');
	assert.equal(ctx.window.__pscMore.attempts[0].pendingClick, 0, 'no section was pending at the click');
	/* the disclosure's default action runs inside the click's own task, as the browser runs it, so the click's frame finds
	   A.animations set and does not collect: one resting-box read, from the animation's 'finished' (with the animation
	   after the drain instead, the frame collected a native opening and the fake read the box twice per frame) */
	details.open = true;
	body.animate(['0px', end + 'px'], 250);
	drain(1);
	assert.ok(ctx.window.__pscMore.attempts[0].sections, 'the click\'s own frame read the sections');
	const A = ctx.window.__pscMore.attempts[0];
	assert.equal(A.animations, 1, 'the opening\'s animation was seen');
	assert.equal(A.endpoint, end, 'its last keyframe is the endpoint');
	drain(1);
	body.__anim.release.res();
	await new Promise((r) => setTimeout(r, 0));
	assert.ok(Array.isArray(A.heights), 'the resting box is read frame by frame');
	assert.equal(A.endBox && A.endBox.height, end, 'K7: endBox is the box the keyframe paints (boxAt puts the height on the rect for one read)');
	assert.equal(body.style.height, undefined, 'and the height is taken off again in the same task, so no frame paints it');
	/* the whole window, frame by frame: a growth at `growAt` lands between two of the read's own frames */
	for (let i = 0; i < 30; i++) { if (growAt != null && i === growAt) body.restH += grow; drain(1); }
	assert.equal(A.done, true, 'the settle ended');
	return { A, ctx, body, row };
}

/* 1. the reveal is mid-flight: the row is drawn 10 px down (rect bottom 870 against the body's top 100: 770 past the 768
   px endpoint) and the probe takes the block's translateY off before calling it clipped */
const one = await opening({ transform: 'matrix(1, 0, 0, 1, 0, 10)' });
assert.equal(one.row.getBoundingClientRect().bottom - one.body.getBoundingClientRect().top, 770, 'the row is drawn 770 px below the body top');
assert.equal(one.A.clipped.length, 0, 'K7: the row drawn 10 px down by the reveal is NOT clipped by the 768 px endpoint (revealShift took the translateY off)');
assert.deepEqual([one.A.settle.stable, one.A.settle.height], [true, 758.3], 'K7: the body is seen to rest at its own rect (758.3), not at scrollHeight (778.3)');
assert.equal(one.A.rest.height, one.A.settle.height, 'and rest is that settled box');
assert.equal(one.A.natural, 778.3, 'scrollHeight counted the un-revealed section: 778.3 against 758.3, the 10 px the row names');
assert.equal(one.A.rows, 1, 'one row was read');

/* 2. the negative control for the same number: with no translate on the block the row is clipped, so the collection does
   judge it and the pass above is the shift's doing */
const two = await opening({ transform: 'none' });
assert.equal(two.A.clipped.length, 1, 'K7: at rest the same row is clipped by the 768 px endpoint, so the row does judge clipping');
assert.equal(two.A.clipped[0].id, 'setting-x', 'and it names the row');

/* 3. the endpoint read as scrollHeight would not be the keyframe's box: 778.3 is past the 768 the animation paints */
assert.ok(one.A.natural > one.A.endBox.height, 'a scrollHeight read would put the opening 10.3 px short of the body it paints');

/* 4. VIBE-KIT3 B-1 (VIBE-DRAFTREAD B-1): a body that holds four frames and then grows 10 px. The old rule answered `done`
   at the fourth equal frame and the check stopped reading there, so this is the state the row could not see; the read now
   runs its whole window and keeps the frame the box moved in. */
const late = await opening({ transform: 'none', end: 758.3, growAt: 5, grow: 10 });
assert.equal(late.A.heights.length, 30, 'B-1: the read runs its whole thirty-frame window, not the four frames that settled');
assert.equal(late.A.settle.read, 30, 'and reports every frame it read');
assert.deepEqual([late.A.settle.at, late.A.settle.height], [0, 758.3], 'B-1: the settle is still the first four equal frames, at the box it settled at');
assert.equal(late.A.settle.held, false, 'B-1: the body moved after it had settled, and the settle says so');
assert.deepEqual([late.A.settle.after.frame, late.A.settle.after.px], [5, 10], 'B-1: it names the frame (5) and the distance (10 px)');
assert.equal(late.A.settle.after.worst, 10, 'and the largest move seen in the window');
assert.equal(late.A.rest.height, 758.3, 'rest is the box it settled at, not the grown one: the endpoint row alone compares 758.3 with 758.3');
assert.equal(Math.abs((late.A.endBox && late.A.endBox.height) - late.A.rest.height) <= 1, true, 'B-1: the endpoint row PASSES this page, which is why the clause above it was needed');
assert.equal(late.A.settle.held, false, 'B-1: the row fails by name on the box moving after it settled');

one.ctx.window.__pscMore.stop();
two.ctx.window.__pscMore.stop();
late.ctx.window.__pscMore.stop();
assert.equal(typeof one.ctx.window.__pscMore.stop, 'function', 'stop() is callable');
console.log('PASS ARM_MORE: the opening ends on a rect at the keyframe\'s height (not scrollHeight), the reveal\'s translateY is taken off a row\'s drawn position (clipped at rest, not mid-reveal), rest is the box the body settles at (VIBE-KITREAD K7), and the read runs its whole window so a body that grows on frame 5 after it settled is named (VIBE-KIT3 B-1)');
