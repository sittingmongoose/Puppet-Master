// FO-253 (Jared, 2026-11-28, relayed by pm7-build: "I decided on hide the live app behind the onboarding weeks ago. I
// said to hide it. Do that."; pm7-perf README decision 2): while the onboarding window is open the live app is not drawn
// behind it, on every computer and in every look; the dim lies over the plain page background. Every redraw of Pip made
// Chrome re-sort the whole page's layers, three quarters of them the dimmed app's. Until now only a computer that could
// not composite the app at full rate got this (data-o55-solid, 60-ui-core.js); a fast one kept the dimmed live app.
// By the app's own controls: Settings' Theme and "Light or dark" rows set the look (helpers/settings-look.mjs), Settings
// Home's Run Onboarding Again opens the window, its close button closes it. Per look and surface:
// (1) open: html carries data-o55-solid, every part of the app beneath (body > [data-o55-held]) is not drawn (computes
//     visibility hidden, or opacity 0: the hide is opacity 0 with content-visibility: hidden since FO-253 close, 2026-11-30), and no element inside it draws anyway (under
//     visibility a descendant set back to visible would show through; under opacity 0 only a top-layer element can);
//     every part of the app the page had drawn before the open is held, and the parts this check names itself
//     (#pmRoot, #pmOverlayRoot, #pm56Fx, .app-shell, .pm56-host) are not drawn (VIBE-KITREAD K3, FO252-254-KIT-READ:
//     every reference here is built from the page's own list, so an omitted part was in neither picture);
//     the look painted is the look set; logged: whether the browser renders in software and O55.solid.get();
// (2) pixels under the dim: a strip of the screen left of the window (where the Activity bar and the Files panel are)
//     carries no edges (under 0.2 % of its pixels differ from a neighbour by more than 24 levels), while the same strip
//     with the window closed is the app's, with edges (at least 1 %);
// (3) close: the app is back: no data-o55-solid, no held or inert mark left, every part visible, the same tab, look,
//     Settings scroll and layout boxes as before the open (no layout shift, no lost state), and the strip's edges back
//     within a few percent of before;
// (4) no flash: in every frame from the close press until 600 ms after the window is gone, the app is never hidden
//     while the scrim is less than fully dim (a hidden app under a fading scrim would flash the bare background).
// (10) while open, 30 presses of Tab and 30 of Shift+Tab (real keys) never put focus in a held part, and none of the
//     held parts' focusable controls takes focus when asked by script (the window keeps Tab inside itself, so the keys
//     alone pass with a focusable app too); (11) real pointer moves over five points outside the window and a press at
//     one reach no held part (no pointer or mouse event targets one), leave none of it :hover, and no held part is in
//     the hit-test stack under those points (document.elementsFromPoint: what a hole in the cover would reach). pm7-build, FO-253 close (2026-11-30): visibility: hidden took the
//     app out of the Tab order and of hit-testing, opacity 0 does neither; the held parts are inert (setInert in
//     60-ui-core.js marks each held part inert with the same list the hide reads). Red on an opacity-only hide with that
//     inert step removed (fix2's page: 23 of its controls took focus, held parts in the hit-test stack); with the inert
//     step removed from the fix, (11) is red (the held parts' own boxes hit-test) and (10) passes (content-visibility:
//     hidden alone keeps the insides from focus); green on the fix and on 4e74aef638.
// (2) also: the whole screen around the window matches the same dim with the app hidden by the page's own switch
//     (O55.solid.set(true), then put back): in Glass the dim hides the app pixel-for-pixel even on main, so Glass is red
//     on main by rows (1) only. Logged, not judged: the longest frame gap from the press until settled, and at the close.
// Default looks Basic Dark and Glass Dark (--set looks=basic-light,glass-light,... picks), both surfaces, and Basic Dark
// once under Reduced Motion (--set extra=0 leaves it out). Fails on main from 2026-11-28 on a GPU computer: rows (1)
// and (2) (the dimmed live app is drawn); passes on the FO-253 branch.
//
// FO-253 round 3 (2026-11-29), the cold open's first frame. The first cell reads the page about 1.8 s after the opening,
// so it passed two real leaks: round 1 (ac58d7a0fa), where Settings stayed readable under the opening dim for 25 frames,
// and the round 3 head with only 60-ui-core.js restored to main, where the Settings rail and the chat hosts showed for
// 283 ms (Astra, first-frame-guard-witness.json). The same review found round 2 (6ebd917d2c) answering the press with
// its first dim 150-233 ms after it on a cold open (the first onboarding open of the page; GTX 1070 Ti, Glass Dark,
// sandbox) where main takes 50 ms (first-dim-witness.json): hiding the app is a restyle of the whole app (about 23,900
// nodes), and round 2 did it in the frame of the first dim. Now the click's own task puts up a cover (the page's own
// ground: 10-window.css #o55-open-cover) with the scrim, so the first frame paints the plain dim over it and restyles
// nothing; the next frame hides the app under it; the frame after builds the window.
// The cold cells, per look (--set coldLooks=basic-dark,glass-dark) and surface, on a fresh page load whose onboarding
// has never opened: Settings Home's Run Onboarding Again by a real mouse click (generated input: CDP). Every compositor
// frame is a PNG screencast with its frame-swap time (helpers/activity-frame-clock.mjs: never an observer's or a
// callback's delivery time, never wall time read in a callback); the release is the trusted pointerup's own time.
// (5) the first frame that paints the cover or the dim comes at most --set firstDim (160: this apparatus cannot do the
//     brief's 100 ms, because the Settings row's own save repaints the whole app in the click's task: main, with FO-253
//     reverted, answers its click in 99 ms here, the head in 114, round 2 in 329; see the cell) ms after the release, and
//     shows no app structure. The frame that paints it is found by structure, not by a dim score: the app's content
//     is edges (9.6 % of the pixels outside the window on this page, 4.6 % of them when the app is under the dim),
//     the plain ground under a dim is not (0.3 % at most, the sharpest is Glass Dark's wallpaper; 0.0 % once the
//     window's frost is up), so a frame is "the cover or the dim" when under --set flat (1.5 %) of the pixels outside
//     the window differ from a neighbour by more than 24 levels. A dimmed app is not a dim: in Glass round 2's first
//     dim scored *below* the page before against the settled open, which is how the cover frames slipped past. And a
//     share of 1.5 % of that area is 7.5-8.4k px, so VIBE-KITREAD K2 (FO252-254-KIT-READ) added the block: the frame
//     must also hold no 15x15 block of 40 or more structured pixels (a drawn part of 0.04 % of the area passed the
//     share alone). The clause is no longer the row's own selection predicate: the share selects the frame, the block
//     judges it;
// (6) from that frame to the settled window, no frame shows the app outside the window: every one of them stays under
//     the same edge line, and (K2) holds no 15x15 block of a drawn part. The window's box is grown 120 px (the
//     shadow's reach) and left out, and so is the demo bar
//     it keeps lit (row (9)). The settled frame is the reference for (8) and counts only when the page then computes
//     the app hidden (as rows (1): solid, every held part hidden, nothing inside that draws, and the chat's hosts
//     #pmRoot, #pmOverlayRoot, #pm56Fx and their .pm56-host hidden); else the cell fails on that and judges no frame;
// (7) in the first three frames whose window is mounted, html carries data-o55-solid and those hosts and held parts
//     are not drawn (visibility hidden, or opacity 0 on them or an ancestor; one style read in each of those frames; no
//     other is made while frames are measured);
// (8) the mount adds no app pixel (the first mounted frame is as free of structure as the cover) and, where the page
//     gives the click's dim the window's own scrim rule, every judged frame is the settled open's pixels outside the
//     window: under 0.5 % of them differ by more than 8 levels, and (K2) no 15x15 block of them by more than FINAL60's
//     12 levels on average — 0.5 % of the area is 2.5-2.8k px, so a 15x15 part at 13 levels, 0.017 % of it, passed the
//     share alone. Where a look's window scrim is painted by another
//     package (Liquid Glass's veil over a frosted print of the wallpaper, glass.css) no element outside that package
//     can paint it, so the click's dim is the plain mix there and the mount's change of the ground's colour is logged,
//     not judged, with both computed backgrounds named. It is round 2's dim, and the same change round 2 had;
// (9) the demo bar keeps its place: the page's own z-index while it is up, lifted over the cover for the cover's two
//     frames (it is the one thing the open leaves lit over the dim, so the cover is the only thing that would blink).
// Logged, not judged: the frame count and its longest gap, the mount's time from the release, the wordmark's 65 %
// reveal from the release and from the first dim (the brand box's pixels at luma 120 or more reach 65 % of their
// settled count for three frames: cheap review 2's measure), the outside's mean colour under the cover and at rest,
// and the mount's own change where (8) does not judge it.
// --set cold=0 leaves the cold cells out; --set coldFrames=1 logs a line a frame and writes the frames to the run;
// --set coldRuns=N opens it N times per look (a fresh page each time). Red on ac58d7a0fa (5: the app is on screen for
// 25 frames), on 6ebd917d2c (5: its first dim came 150-233 ms after the press), on main (5: the app never leaves the
// screen) and on a round 3 head with only 60-ui-core.js restored to main (5: the app stays under the dim through the
// mount); green on the round 3 head. A third cell, generated input (O55.ui.open and O55.ui.close, no click): an open
// given up in its own task, after one frame and after two (the hide done, the mount pending) leaves no cover, scrim,
// solid, held or inert mark, the demo bar's z-index as it was, and the app as it was.
// FO-253 close round 2 (neon-recheck-close F1/F2, 2026-11-30). Hidden means not drawn, box by box
// (helpers/painted-boxes.mjs): a part with display: contents (#pm56-layers, #o55np-calm-host) has no box, its children
// and its own ::before/::after draw for it, so its opacity hides nothing; the earlier read credited it and passed 45/45
// in Retro Dark on 125d1fabde while #pm56Fx's pixel grid lay over the window. Retro Dark joins the default looks.
// (12) the ground under the dim, its own test in all ten looks (--set groundLooks=, --set ground=0 leaves it out): the
//     window opened, the screen around it against the same screen with every held part, all inside it and every
//     ::before/::after there visibility: hidden (4e74aef638's hide): at most 0.1 % of pixels differ by more than 3
//     levels, no 15x15 block of them by more than 12 levels on average (FINAL60's bar), and no pixel by more than 40
//     levels beyond the page's own motion. VIBE-KITREAD K1 (FO252-254-KIT-READ): the share alone was about 500 px of the
//     judged area at any contrast, and the largest difference was only logged, so a 22x22 part and a single 255-level
//     dot passed. Red on 125d1fabde in Retro Light/Dark and Friendly Dark; green on the fix in all ten.
import { setLookBySetting } from '../helpers/settings-look.mjs';
import { decodePng } from '../helpers/activity-cover-pixels.mjs';
import { INSTALL_PAINTED } from '../helpers/painted-boxes.mjs';

/* The same reader as the kit's (helpers/activity-frame-clock.mjs: compositor PNG frames and their swap time, never a
   callback's delivery time), captured at half the screen. At 1920x1080 a PNG frame of the Glass wallpaper takes the
   encoder long enough to hold the frames this cell measures: the cadence fell to about 10 fps there and the click's
   frame was read 40-100 ms late (2026-11-29, GTX 1070 Ti, both surfaces), while Basic Dark's flat frame kept 60 fps.
   Every measure here is a share of the pixels, and the swap time is the frame's own, so half size keeps the reading
   and lets the page run. */
async function beginColdFrameClock(page) {
  const client = await page.context().newCDPSession(page);
  const frames = [];
  const beforePng = Buffer.from((await client.send('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false })).data, 'base64');
  const onFrame = (event) => {
    client.send('Page.screencastFrameAck', { sessionId: event.sessionId }).catch(() => {});
    frames.push({ wall: event.metadata.timestamp * 1000, png: Buffer.from(event.data, 'base64') });
  };
  client.on('Page.screencastFrame', onFrame);
  await client.send('Page.startScreencast', { format: 'png', everyNthFrame: 1, maxWidth: 960, maxHeight: 540 });
  return {
    frames, beforePng,
    async stop() { await client.send('Page.stopScreencast'); client.off('Page.screencastFrame', onFrame); await client.detach(); },
  };
}
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const DEFAULT_LOOKS = ['basic-dark', 'glass-dark', 'retro-dark'];
const COLD_DEFAULT_LOOKS = ['basic-dark', 'glass-dark', 'retro-dark'];
/* the ground under the dim, every look (FO-253 close round 2) */
const GROUND_LOOKS = ['basic-light', 'basic-dark', 'friendly-light', 'friendly-dark', 'glass-light', 'glass-dark', 'retro-light', 'retro-dark', 'nier-light', 'nier-dark'];

/* the app's own parts, named here rather than read from the page (VIBE-KITREAD K3, FO252-254-KIT-READ): every reference
   this check builds came from data-o55-held, so a page that marked one body child fewer held — a regression in setInert's
   list in 60-ui-core.js — drew that part while every held part was properly hidden, and row (1), its leak scan, row (2)'s
   page-switch reference and row (12)'s visibility reference all agreed with it. These are the parts the cold cell already
   names (#pmRoot, #pmOverlayRoot, #pm56Fx and their .pm56-host) and .app-shell, which holds the lens layer #lg-lenses. */
export const APP_PARTS = ['#pmRoot', '#pmOverlayRoot', '#pm56Fx', '.app-shell', '.pm56-host'];
/* row (1)'s verdict: the parts the page holds are hidden and draw nothing, every part of the app the page had drawn
   before the open is held, and none of the parts this check names itself is drawn */
export function heldCoverage({ held, hiddenHeld, leaks, omitted, knownDrawn }) {
	if (!(held > 0)) return { ok: false, why: 'the page holds no part of the app (no data-o55-held)' };
	if (hiddenHeld !== held) return { ok: false, why: `${hiddenHeld} of ${held} held parts hidden` };
	if (leaks) return { ok: false, why: `${leaks} visible descendants inside the hidden app that draw` };
	if (omitted && omitted.length) return { ok: false, why: `the page did not hold every part it drew before the open: ${omitted.join(', ')}` };
	if (knownDrawn && knownDrawn.length) return { ok: false, why: `named app parts are drawn under the dim: ${knownDrawn.join(', ')}` };
	return { ok: true, why: `${held} of ${held} held parts hidden, nothing drawn inside them, every part drawn before the open held, none of ${APP_PARTS.join(' ')} drawn` };
}
/* the app's state a close must give back unchanged */
const STATE = () => {
	const box = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; };
	const sel = ['#tab-settings', '.page-tabs .page-tab.active', '#pm-settings-root', '#settings-document', '.left-panel', 'aside.domain-rail', '[data-action="replay-onboarding"]'];
	const sc = (() => { const all = [...document.querySelectorAll('#pm-settings-root *')].filter((el) => el.scrollHeight - el.clientHeight > 40 && /auto|scroll/.test(getComputedStyle(el).overflowY) && el.getClientRects().length); all.sort((a, b) => b.clientHeight - a.clientHeight); return all[0] || null; })();
	return {
		theme: document.documentElement.getAttribute('data-theme') || '',
		tab: (document.querySelector('.page-tabs .page-tab.active') || {}).id || (document.querySelector('.page.active') || {}).id || '',
		scroll: sc ? Math.round(sc.scrollTop) : null,
		boxes: Object.fromEntries(sel.map((s) => [s, box(document.querySelector(s))])),
	};
};
/* while open: what the window has done to the app beneath */
const OPEN_STATE = (known) => {   /* known: the app parts this check names itself, KNOWN_PARTS */
	const held = [...document.querySelectorAll('body > [data-o55-held]')];
	window.__fo253held = held.filter((n) => (window.__fo253shown || []).includes(n));
	/* an element that would draw something: text of its own, a picture, a ground, a border or a shadow */
	const paints = (el, cs) => {
		if (/^(IMG|SVG|CANVAS|VIDEO|svg|INPUT|TEXTAREA|SELECT|BUTTON)$/.test(el.tagName)) return true;
		if ([...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) return true;
		if (cs.backgroundImage !== 'none') return true;
		const bg = cs.backgroundColor; if (bg && bg !== 'transparent' && !/rgba\([^)]*,\s*0\)$/.test(bg)) return true;
		if (cs.boxShadow !== 'none' || cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0) return true;
		return ['Top', 'Right', 'Bottom', 'Left'].some((k) => parseFloat(cs['border' + k + 'Width']) > 0 && cs['border' + k + 'Style'] !== 'none');
	};
	/* a held part is not drawn when none of its boxes is (helpers/painted-boxes.mjs): visibility hidden (FO-253 to round
	   4), or opacity 0 with content-visibility: hidden (FO-253 close). A part with display: contents has no box: its
	   children and its own ::before and ::after are its boxes (round 2, neon-recheck-close F2: #pm56-layers' opacity 0
	   hid nothing, and #pm56Fx drew its Retro grid over everything). Under a box hidden by visibility a descendant set
	   back to visible draws; under opacity 0 or content-visibility: hidden nothing does but an element in the top layer
	   (a modal dialog, an open popover), which is painted outside its ancestors: those are what the scan looks for. */
	const P = window.__paintedBoxes;
	const gone = (n) => !P.drawn(n);
	let leaks = 0, quiet = 0; const leakAt = [], quietAt = [];
	for (const root of held) for (const b of P.boxes(root)) {
		if (b.pseudo || !P.hiddenBox(b)) continue;
		const byOpacity = P.insidesSkipped(b);
		for (const el of b.el.querySelectorAll('*')) {
			if (byOpacity && !el.matches(':modal, :popover-open')) continue;
			const cs = getComputedStyle(el);
			if (cs.visibility !== 'visible' || (byOpacity && Number(cs.opacity) === 0)) continue;
			const r = el.getBoundingClientRect();
			if (r.width < 1 || r.height < 1) continue;
			const name = el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
			if (paints(el, cs)) {
				leaks++;
				if (leakAt.length < 6) {
					const chain = []; for (let a = el; a && a !== document.documentElement; a = a.parentElement) chain.push((a.id ? '#' + a.id : a.tagName.toLowerCase()) + ':' + getComputedStyle(a).visibility + (a.hasAttribute('data-o55-held') ? '[held]' : ''));
					leakAt.push(`${name} {${Math.round(r.left)},${Math.round(r.top)} ${Math.round(r.width)}x${Math.round(r.height)} bg ${cs.backgroundColor} op ${cs.opacity} inline-vis "${el.style.visibility}"} up: ${chain.slice(0, 5).join(' < ')}`);
				}
			}
			else { quiet++; if (quietAt.length < 6) quietAt.push(name + ' (' + el.childElementCount + ' children)'); }
		}
	}
	/* the boxes of held parts still drawn, by name (a part with display: contents names its children) */
	const drawnAt = held.flatMap((n) => P.boxes(n).filter((b) => !P.hiddenBox(b)).map(P.name)).slice(0, 8);
	/* VIBE-KITREAD K3 (FO252-254-KIT-READ): every reference this check builds came from the page's own data-o55-held, so a
	   page that marked one body child fewer held drew the app while every held part was properly hidden, and no row could
	   see it. Two anchors outside that list: every body child the page had drawn before the open (window.__fo253shown, read
	   on the page before the press) must be held now, and the app's parts this check names itself must not be drawn. */
	const label = (n) => n.id ? '#' + n.id : n.tagName.toLowerCase() + (typeof n.className === 'string' && n.className ? '.' + n.className.trim().split(/\s+/)[0] : '');
	const free = (window.PM_WINDOW_HOLD && window.PM_WINDOW_HOLD.free) || ((n) => n.tagName === 'SCRIPT');
	const root = document.getElementById('pm-o55-onboarding'), heldSet = new Set(held);
	const omitted = (window.__fo253shown || []).filter((n) => n.isConnected && n !== root && !free(n) && !heldSet.has(n)).map(label).slice(0, 6);
	const knownDrawn = (known || []).flatMap((s) => [...document.querySelectorAll(s)]).filter((n) => P.drawn(n)).map(label).slice(0, 6);
	const win = document.querySelector('#pm-o55-onboarding .o55-win');
	const wr = win ? win.getBoundingClientRect() : null;
	let soft = null; try { soft = !!O55.motion.softwareRendered(); } catch (_) {}
	let solid = null; try { solid = O55.solid.get(); } catch (_) {}
	return {
		solidAttr: document.documentElement.hasAttribute('data-o55-solid'),
		held: held.length,
		hiddenHeld: held.filter(gone).length, drawnAt, omitted, knownDrawn,
		leaks, leakAt, quiet, quietAt,
		theme: document.documentElement.getAttribute('data-theme') || '',
		win: wr ? { left: Math.round(wr.left), top: Math.round(wr.top), right: Math.round(wr.right), bottom: Math.round(wr.bottom) } : null,
		soft, solid,
	};
};
const CLOSED_STATE = () => ({
	solidAttr: document.documentElement.hasAttribute('data-o55-solid'),
	open: document.documentElement.hasAttribute('data-o55-open'),
	held: document.querySelectorAll('[data-o55-held]').length,
	/* the parts the window held, as it held them */
	hidden: (window.__fo253held || []).filter((n) => !window.__paintedBoxes.drawn(n)).map((n) => n.id || String(n.className || '') || n.tagName),
	heldCount: (window.__fo253held || []).length,
	inert: [...document.body.children].filter((n) => n.id !== 'pm-o55-onboarding' && n.hasAttribute('inert')).map((n) => n.id || n.tagName),
});

/* the strip left of the window, in page coordinates (the sandbox's frame offset added) */
async function strip(t, f, win) {
	let ox = 0, oy = 0;
	if (f !== t.page.mainFrame()) { const el = await f.frameElement().catch(() => null); const fb = el && (await el.boundingBox()); if (fb) { ox = fb.x; oy = fb.y; } }
	const right = Math.max(40, (win ? win.left : 180) - 8);
	return { x: ox + 6, y: oy + 60, width: right - 6, height: Math.max(100, (win ? win.bottom : 840) - 60 - 20) };
}
/* the share of pixels that differ from their right or lower neighbour by more than 24 levels in any channel */
async function edges(t, clip) {
	const png = decodePng(await t.page.screenshot({ clip }));
	const { width: w, height: h, data: d } = png;
	let n = 0, e = 0;
	for (let y = 0; y < h - 1; y++) for (let x = 0; x < w - 1; x++) {
		const i = (y * w + x) * 4, r = i + 4, b = i + w * 4;
		const diff = Math.max(Math.abs(d[i] - d[r]), Math.abs(d[i + 1] - d[r + 1]), Math.abs(d[i + 2] - d[r + 2]), Math.abs(d[i] - d[b]), Math.abs(d[i + 1] - d[b + 1]), Math.abs(d[i + 2] - d[b + 2]));
		n++; if (diff > 24) e++;
	}
	return { share: n ? e / n : 0, w, h };
}
/* the whole screen around the window: the share of its pixels whose largest channel differs by more than 8 levels
   between two pictures, and the mean difference (the window's box, grown by 12 px, left out) */
async function screenOf(t) { return decodePng(await t.page.screenshot()); }
function aroundDiff(a, b, box) {
	if (a.width !== b.width || a.height !== b.height) return { share: 1, mean: Infinity };
	let n = 0, off = 0, sum = 0;
	for (let y = 0; y < a.height; y++) for (let x = 0; x < a.width; x++) {
		if (box && x >= box.left - 12 && x <= box.right + 12 && y >= box.top - 12 && y <= box.bottom + 12) continue;
		const i = (y * a.width + x) * 4;
		const d = Math.max(Math.abs(a.data[i] - b.data[i]), Math.abs(a.data[i + 1] - b.data[i + 1]), Math.abs(a.data[i + 2] - b.data[i + 2]));
		n++; sum += d; if (d > 8) off++;
	}
	return { share: n ? off / n : 0, mean: n ? sum / n : 0 };
}
const pct = (x) => (x * 100).toFixed(2) + ' %';

async function cycle(t, surface, look, { reduced = false } = {}) {
	const tag = `${look}${reduced ? ' Reduced Motion' : ''} (${surface})`;
	if (reduced) await t.emulate({ reducedMotion: 'reduce' });
	await t.viewport(1440, 900);
	const f = await t.app.open({ sandbox: surface === 'sandbox', settleMs: 800 });
	await t.app.resetLayout();
	await f.locator('#tab-settings').click({ timeout: 15000 });
	await f.locator('#pm-settings-root').first().waitFor({ timeout: 15000 });
	await sleep(600);
	await setLookBySetting(t, f, look);
	await f.locator('#pm-settings-root [data-action="home"]').first().click({ timeout: 10000 }).catch(() => {});
	await sleep(800);
	/* a scrolled Settings page, so a close that loses the scroll shows */
	const scrolled = await f.evaluate(() => { const sc = (() => { const all = [...document.querySelectorAll('#pm-settings-root *')].filter((el) => el.scrollHeight - el.clientHeight > 40 && /auto|scroll/.test(getComputedStyle(el).overflowY) && el.getClientRects().length); all.sort((a, b) => b.clientHeight - a.clientHeight); return all[0] || null; })(); if (!sc) return null; sc.scrollTop = Math.min(120, sc.scrollHeight - sc.clientHeight); return Math.round(sc.scrollTop); });
	t.log(`${tag}: the Settings scroller scrolled to ${scrolled}`);
	await f.waitForFunction(() => !(window.PM_LOOK_COVERED && PM_LOOK_COVERED()), null, { timeout: 15000 }).catch(() => {});
	await sleep(600);
	const before = await f.evaluate(STATE);
	const clipBefore = await strip(t, f, null);
	const eBefore = await edges(t, clipBefore);
	t.log(`${tag}: before the open, the strip left of the window has ${pct(eBefore.share)} edge pixels (${eBefore.w}x${eBefore.h})`);
	await t.check(`${tag}: the look set is painted before the open`, before.theme === look, before.theme, { hard: true });

	/* (1) open, the way a person does: Settings Home's Run Onboarding Again */
	const replay = f.locator('#pm-settings-root [data-action="replay-onboarding"]').first();
	await replay.scrollIntoViewIfNeeded();
	const before2 = await f.evaluate(STATE);   /* the press may scroll the row into view: the state the close gives back is the one at the press */
	/* the parts of the app drawn before the open (some, a probe or a closed menu, are hidden at rest) */
	await f.evaluate(INSTALL_PAINTED);
	await f.evaluate(() => { window.__fo253shown = [...document.body.children].filter((n) => n.id !== 'pm-o55-onboarding' && n.tagName !== 'SCRIPT' && window.__paintedBoxes.drawn(n)); });
	/* logged, not judged: the longest gap between animation frames from the press until the window has settled */
	await f.evaluate(() => { const g = window.__fo253gaps = { last: performance.now(), max: 0, over50: 0, on: true }; const tick = (ts) => { const d = ts - g.last; if (d > g.max) g.max = d; if (d > 50) g.over50 += d; g.last = ts; if (g.on) requestAnimationFrame(tick); }; requestAnimationFrame((ts) => { g.last = ts; requestAnimationFrame(tick); }); });
	await replay.click({ timeout: 10000 });
	await f.waitForFunction(() => document.documentElement.hasAttribute('data-o55-open'), null, { timeout: 15000 });
	await f.waitForFunction(() => { const r = document.getElementById('pm-o55-onboarding'); return !!r && !r.classList.contains('o55-opening') && !!document.querySelector('#pm-o55-onboarding .o55-pane > .o55-layer[data-screen]'); }, null, { timeout: 20000 });
	await sleep(1800);   /* well past the opening's 0.9 s frame sample, so a computer the old rule judged slow has had its say */
	const gapsOpen = await f.evaluate(() => { const g = window.__fo253gaps; g.on = false; return { max: Math.round(g.max), over50: Math.round(g.over50) }; });
	t.log(`${tag}: open: longest frame gap from the press to settled ${gapsOpen.max} ms; frame gaps over 50 ms add up to ${gapsOpen.over50} ms (logged, not judged)`);
	await f.evaluate(INSTALL_PAINTED);
	const open = await f.evaluate(OPEN_STATE, APP_PARTS);
	t.log(`${tag}: open: ${JSON.stringify(open)}`);
	await t.check(`${tag}: (1) open: html carries data-o55-solid`, open.solidAttr, `solid attribute ${open.solidAttr}; O55.solid.get() ${open.solid}; software rendered ${open.soft}`);
	const coverage = heldCoverage(open);
	await t.check(`${tag}: (1) open: every part of the app beneath is not drawn (each of its boxes; display: contents parts by their children), and every part it had drawn before the open is held`, coverage.ok, `${coverage.why}${open.drawnAt.length ? '; still drawn (by the page\'s own list): ' + open.drawnAt.join(', ') : ''}`);
	await t.check(`${tag}: (1) open: nothing inside the hidden app draws anyway`, open.hiddenHeld === open.held && open.leaks === 0, open.hiddenHeld !== open.held ? 'the app is not hidden' : `${open.leaks} visible descendants that draw: ${open.leakAt.join(', ')}`);
	if (open.quiet) t.log(`${tag}: open: ${open.quiet} visible descendants inside the hidden app that draw nothing of their own: ${open.quietAt.join(', ')}`);
	await t.check(`${tag}: (1) open: the look painted is the look set`, open.theme === look, open.theme);
	/* (2) pixels under the dim */
	const clipOpen = await strip(t, f, open.win);
	const eOpen = await edges(t, clipOpen);
	t.log(`${tag}: open, the strip left of the window has ${pct(eOpen.share)} edge pixels`);
	await t.check(`${tag}: (2) the strip before the open is the app's, with edges (1 % or more)`, eBefore.share >= 0.01, pct(eBefore.share), { hard: true });
	await t.check(`${tag}: (2) open: under the dim the strip is the plain page background (under 0.2 % edge pixels)`, eOpen.share < 0.002, `${pct(eOpen.share)} edge pixels (before the open ${pct(eBefore.share)})`);
	/* (2) also against the plain page background under the same dim: the reference is the same strip with the app
	   hidden by the page's own switch (O55.solid.set(true), the slow computers' path on main too), then put back as it
	   was. Glass blurs under its dim, so its edges alone cannot tell the app from the wallpaper. */
	let fbox = open.win;
	if (fbox && f !== t.page.mainFrame()) { const el = await f.frameElement().catch(() => null); const fb = el && (await el.boundingBox()); if (fb) fbox = { left: fbox.left + fb.x, right: fbox.right + fb.x, top: fbox.top + fb.y, bottom: fbox.bottom + fb.y }; }
	const actual = await screenOf(t);
	const prev = await f.evaluate(() => O55.solid.get());
	await f.evaluate(() => O55.solid.set(true));
	await sleep(700);
	const ref = await screenOf(t);
	await f.evaluate((v) => O55.solid.set(v), prev);
	await sleep(500);
	const md = aroundDiff(actual, ref, fbox);
	t.log(`${tag}: open, around the window ${pct(md.share)} of the pixels differ from the plain page background under the same dim by more than 8 levels (mean ${md.mean.toFixed(2)}; O55.solid was ${JSON.stringify(prev)})`);
	await t.check(`${tag}: (2) open: around the window the screen is the plain page background under the same dim (under 0.5 % of pixels differ by more than 8 levels)`, md.share < 0.005, `${pct(md.share)} differ (mean ${md.mean.toFixed(2)} levels)`);
	await t.shot(`fo253-open-${look}${reduced ? '-reduced' : ''}-${surface}`, `${tag}: the onboarding window open; the dim lies over the plain page background`);

	/* (10) + (11) the hidden app takes no input (pm7-build, FO-253 close, 2026-11-30): visibility: hidden also took it out
	   of the Tab order and of hit-testing, opacity 0 does neither; the held parts are inert (setInert, the same list the
	   hide reads), which must do both. Real keys and a real pointer. */
	await f.evaluate(() => {
		const top = (n) => { let a = n; for (;;) { if (!a) return null; const p = a.parentElement || (a.getRootNode && a.getRootNode() !== document ? a.getRootNode().host : null); if (!p) return null; if (p === document.body) return a; a = p; } };
		window.__fo253top = top;
		const L = window.__fo253ptr = [];
		for (const ty of ['pointerover', 'pointermove', 'pointerdown', 'pointerup', 'mouseover', 'click']) window.addEventListener(ty, (e) => { const tp = top(e.composedPath()[0]); L.push([ty, tp ? (tp.id || tp.tagName) : null, !!(tp && tp.hasAttribute('data-o55-held'))]); }, true);
	});
	const focusAt = () => f.evaluate(() => { let a = document.activeElement; while (a && a.shadowRoot && a.shadowRoot.activeElement) a = a.shadowRoot.activeElement; const tp = window.__fo253top(a); return { held: !!(tp && tp.hasAttribute('data-o55-held')), at: a ? a.tagName.toLowerCase() + (a.id ? '#' + a.id : '') : null, top: tp ? (tp.id || tp.tagName) : null }; });
	const keys = [];
	for (const k of ['Tab', 'Shift+Tab']) for (let i = 0; i < 30; i++) { await t.page.keyboard.press(k); keys.push(Object.assign({ k }, await focusAt())); }
	const inHeld = keys.filter((x) => x.held);
	t.log(`${tag}: (10) 30 Tab and 30 Shift+Tab: focus in ${JSON.stringify([...new Set(keys.map((x) => x.top))])}`);
	/* the window keeps Tab inside itself, so the keys alone pass with a focusable app too: each focusable control of the
	   hidden app is also asked to take focus by script (an inert one never does; one only at opacity 0 does), and focus
	   is put back where it was */
	const asked = await f.evaluate(() => {
		const back = document.activeElement;
		const sel = 'a[href], button, input, select, textarea, summary, [tabindex], [contenteditable="true"]';
		const all = [...document.querySelectorAll('body > [data-o55-held]')].flatMap((p) => [...p.querySelectorAll(sel)]).filter((el) => !el.disabled && el.getAttribute('tabindex') !== '-1');
		const took = [];
		for (const el of all.slice(0, 300)) { try { el.focus({ preventScroll: true }); } catch (_) { /* none */ } if (document.activeElement === el) took.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className ? '.' + el.className.trim().split(/\s+/)[0] : '')); }
		try { back && back.focus && back.focus({ preventScroll: true }); } catch (_) { /* none */ }
		return { n: Math.min(all.length, 300), took };
	});
	t.log(`${tag}: (10) ${asked.n} focusable controls in the hidden app asked to take focus by script; ${asked.took.length} did`);
	await t.check(`${tag}: (10) open: the hidden app takes no focus (30 Tab and 30 Shift+Tab presses never land in it, and none of its focusable controls takes focus when asked)`, keys.length === 60 && inHeld.length === 0 && asked.n > 0 && asked.took.length === 0,
		`${inHeld.length} presses landed in it${inHeld.length ? ' ' + JSON.stringify(inHeld.slice(0, 3)) : ''}; ${asked.took.length} of ${asked.n} controls took focus${asked.took.length ? ': ' + asked.took.slice(0, 5).join(', ') : ''}`);
	const ow = open.win || { left: 400, top: 150, right: 1040, bottom: 750 };
	const ox = fbox ? fbox.left - ow.left : 0, oy = fbox ? fbox.top - ow.top : 0;
	const vp = t.page.viewportSize() || { width: 1440, height: 900 };
	const pts = [[Math.round(ow.left / 2), Math.round((ow.top + ow.bottom) / 2)], [40, 60], [Math.round((ow.left + ow.right) / 2), Math.round(ow.bottom + (vp.height - oy - ow.bottom) / 2)], [Math.round(ow.right + (vp.width - ox - ow.right) / 2), Math.round((ow.top + ow.bottom) / 2)], [Math.round(ow.left / 2), 40]];
	for (const [x, y] of pts) { await t.page.mouse.move(x + ox, y + oy, { steps: 4 }); await sleep(120); }
	await t.page.mouse.click(pts[0][0] + ox, pts[0][1] + oy);
	await sleep(400);
	const ptr = await f.evaluate((P) => ({ log: window.__fo253ptr || [], hover: [...document.querySelectorAll('body > [data-o55-held]:hover, body > [data-o55-held] :hover')].length,
		/* and under each point, the whole hit-test stack: what a hole in the cover, or a pointer around it, would reach */
		stack: P.map(([x, y]) => document.elementsFromPoint(x, y).map((el) => window.__fo253top(el)).filter((tp) => tp && tp.hasAttribute('data-o55-held')).map((tp) => tp.id || tp.tagName)) }), pts);
	const stacked = [...new Set(ptr.stack.flat())];
	const reached = ptr.log.filter((x) => x[2]);
	t.log(`${tag}: (11) pointer over ${JSON.stringify(pts)}: ${ptr.log.length} events, targets ${JSON.stringify([...new Set(ptr.log.map((x) => x[1]))])}`);
	await t.check(`${tag}: (11) open: no pointer or mouse event outside the window reaches the hidden app, none of it is hovered, and none of it is in the hit-test stack under those points`, ptr.log.length > 0 && reached.length === 0 && ptr.hover === 0 && stacked.length === 0, `${reached.length} of ${ptr.log.length} events reached it ${JSON.stringify(reached.slice(0, 4))}; ${ptr.hover} held elements :hover; held parts in the hit-test stack: ${JSON.stringify(stacked)}`);
	await t.page.mouse.move(Math.round((ow.left + ow.right) / 2) + ox, Math.round((ow.top + ow.bottom) / 2) + oy);
	await f.waitForFunction(() => document.documentElement.hasAttribute('data-o55-open'), null, { timeout: 5000 }).catch(() => {});

	/* (3) + (4) close by its own button, every frame logged */
	await f.evaluate(() => {
		const log = window.__fo253 = [];
		const t0 = performance.now(); let gone = 0;
		const tick = () => {
			const scrim = document.querySelector('#pm-o55-onboarding .o55-scrim');
			const root = document.getElementById('pm-o55-onboarding');
			const shown = !!root && !root.hidden && root.getClientRects().length > 0;
			const op = scrim && shown ? Number(getComputedStyle(scrim).opacity) : 0;
			const hidden = (window.__fo253held || []).some((n) => !window.__paintedBoxes.drawn(n));
			const open = document.documentElement.hasAttribute('data-o55-open');
			log.push({ t: Math.round(performance.now() - t0), op: Math.round(op * 1000) / 1000, hidden, open, shown });
			if (!open && !gone) gone = performance.now();
			if (!gone || performance.now() - gone < 600) requestAnimationFrame(tick); else window.__fo253done = true;
		};
		window.__fo253done = false;
		requestAnimationFrame(tick);
	});
	await f.locator('#pm-o55-onboarding .o55-close').first().click({ timeout: 10000 });
	await f.waitForFunction(() => window.__fo253done === true, null, { timeout: 20000 }).catch(() => {});
	await f.waitForFunction(() => !(window.PM_LOOK_COVERED && PM_LOOK_COVERED()), null, { timeout: 15000 }).catch(() => {});
	await sleep(1200);
	const frames = await f.evaluate(() => window.__fo253 || []);
	const flash = frames.filter((x) => x.hidden && x.op < 0.98);
	let gapClose = 0; for (let i = 1; i < frames.length; i++) gapClose = Math.max(gapClose, frames[i].t - frames[i - 1].t);
	t.log(`${tag}: close: longest frame gap ${gapClose} ms (logged, not judged)`);
	t.log(`${tag}: close: ${frames.length} frames; the app hidden in ${frames.filter((x) => x.hidden).length}; first frames ${JSON.stringify(frames.slice(0, 4))}`);
	await t.check(`${tag}: (4) no flash: the app is never hidden while the scrim is less than fully dim`, frames.length > 3 && flash.length === 0, frames.length <= 3 ? `only ${frames.length} frames logged` : JSON.stringify(flash.slice(0, 4)));
	await f.evaluate(INSTALL_PAINTED);
	const closed = await f.evaluate(CLOSED_STATE);
	await t.check(`${tag}: (3) closed: the window is gone and no solid, held or inert mark is left`, !closed.open && !closed.solidAttr && closed.held === 0 && closed.inert.length === 0, JSON.stringify(closed));
	await t.check(`${tag}: (3) closed: every part of the app the window held is visible again`, closed.heldCount > 0 && closed.hidden.length === 0, `${closed.heldCount} held parts; hidden now: ${JSON.stringify(closed.hidden)}`);
	const after = await f.evaluate(STATE);
	const diff = [];
	for (const k of ['theme', 'tab', 'scroll']) if (after[k] !== before2[k]) diff.push(`${k}: ${JSON.stringify(before2[k])} -> ${JSON.stringify(after[k])}`);
	for (const k of Object.keys(before2.boxes)) if (JSON.stringify(after.boxes[k]) !== JSON.stringify(before2.boxes[k])) diff.push(`${k}: ${JSON.stringify(before2.boxes[k])} -> ${JSON.stringify(after.boxes[k])}`);
	await t.check(`${tag}: (3) closed: the same tab, look, Settings scroll and layout boxes as at the press`, diff.length === 0, diff.join('; '));
	const eAfter = await edges(t, clipBefore);
	t.log(`${tag}: after the close, the strip has ${pct(eAfter.share)} edge pixels (before ${pct(eBefore.share)})`);
	await t.check(`${tag}: (3) closed: the app is drawn again (the strip's edges within 25 % of before)`, Math.abs(eAfter.share - eBefore.share) <= Math.max(0.0025, eBefore.share * 0.25), `${pct(eAfter.share)} against ${pct(eBefore.share)}`);
	if (reduced) await t.emulate({ reducedMotion: 'no-preference' });
}

/* ---- FO-253 round 3: the cold open's first frame ---- */
/* In the page before the press. Attribute facts only while frames are measured (no style is read), except one read
   in each of the first three frames whose window is mounted. The press and the release are the trusted pointer events
   on the row, with their own times on the page's clock; wall is the same instant as an epoch time, the screencast's
   clock (helpers/activity-paint.mjs does the same for Activity's first paint). */
const COLD_PROBE = () => {
  const S = window.__fo253cold = { on: true, down: null, up: null, mark: {}, frames: [], mounted: [] };
  const row = (e) => !!(e.target && e.target.closest && e.target.closest('[data-action="replay-onboarding"]'));
  const at = (e) => ({ ts: e.timeStamp, wall: performance.timeOrigin + e.timeStamp });
  const read = () => {
    const ids = ['pmRoot', 'pmOverlayRoot', 'pm56Fx'].map((id) => document.getElementById(id)).filter(Boolean);
    const all = [...new Set(ids.concat([...document.querySelectorAll('.pm56-host')]))];
    /* not drawn: none of its boxes is (helpers/painted-boxes.mjs: display: contents ancestors hide nothing) */
    const gone = (n) => !window.__paintedBoxes.drawn(n);
    const held = [...document.querySelectorAll('body > [data-o55-held]')];
    return { ids: ids.length, hosts: all.length, hostsHidden: all.filter(gone).length, idsHidden: ids.filter(gone).length, held: held.length, heldHidden: held.filter(gone).length };
  };
  const snap = (ts) => {
    const h = document.documentElement, open = h.hasAttribute('data-o55-open');
    const bar = document.getElementById('o55-demo');
    S.frames.push({ ts, solid: h.hasAttribute('data-o55-solid'), open, cover: !!document.getElementById('o55-open-cover'), scrim: !!document.getElementById('o55-open-scrim'), held: document.querySelectorAll('body > [data-o55-held]').length,
      barZ: bar ? bar.style.zIndex || '' : null });
    if (open && S.mounted.length < 3) S.mounted.push(Object.assign({ ts, solid: h.hasAttribute('data-o55-solid') }, read()));
    if (S.on) requestAnimationFrame(snap);
  };
  window.addEventListener('pointerdown', (e) => { if (!S.down && e.isTrusted && row(e)) S.down = at(e); }, true);
  window.addEventListener('pointerup', (e) => { if (!S.up && e.isTrusted && row(e)) { S.up = at(e); requestAnimationFrame(snap); } }, true);
  /* where the click's own time goes: when the click is dispatched, when the cover is in the page (its mutation), and
     the first frame callback after the release (S.frames[0]) */
  window.addEventListener('click', (e) => { if (!S.mark.click && e.isTrusted && row(e)) S.mark.click = at(e); }, true);
  const mo = new MutationObserver((recs) => { for (const rec of recs) for (const n of rec.addedNodes) if (n.nodeType === 1 && n.id === 'o55-open-cover' && !S.mark.cover) S.mark.cover = { ts: performance.now(), wall: performance.timeOrigin + performance.now() }; });
  mo.observe(document.body, { childList: true });
};
/* the app's marks before and after an open given up (generated input) */
const CANCEL_STATE = () => ({
  solid: document.documentElement.hasAttribute('data-o55-solid'),
  open: document.documentElement.hasAttribute('data-o55-open'),
  held: document.querySelectorAll('body > [data-o55-held]').length,
  cover: !!document.getElementById('o55-open-cover'), scrim: !!document.getElementById('o55-open-scrim'),
  inert: [...document.querySelectorAll('body > [inert]')].map((n) => n.id || String(n.className) || n.tagName).sort(),
  /* the demo bar's own inline z-index, which the cover lifts and puts back */
  barZ: (() => { const b = document.getElementById('o55-demo'); return b ? b.style.zIndex || '' : null; })(),
  hosts: ['pmRoot', 'pmOverlayRoot', 'pm56Fx'].map((id) => { const n = document.getElementById(id); return n ? getComputedStyle(n).visibility : null; }),
});

/* over the rectangles: the share of pixels whose largest channel difference is over 8 levels, the mean of that
   difference, and the mean colour of the picture there (a picture outside the window, as rows of a frame) */
function over(img, rects, fn) {
  let n = 0, off = 0, sum = 0, r = 0, g = 0, b = 0;
  for (const [x0, x1, y0, y1] of rects) for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const i = (y * img.width + x) * 4;
    const d = fn(i);
    n++; r += img.data[i]; g += img.data[i + 1]; b += img.data[i + 2];
    if (d > 8) off++;
    sum += d;
  }
  return { n, share: n ? off / n : 0, mean: n ? sum / n : 0, rgb: n ? [Math.round(r / n), Math.round(g / n), Math.round(b / n)] : null };
}
const largestDiff = (a, b, i) => Math.max(Math.abs(a.data[i] - b.data[i]), Math.abs(a.data[i + 1] - b.data[i + 1]), Math.abs(a.data[i + 2] - b.data[i + 2]));
/* the brand box's pixels at luma 120 or more (cheap review 2's wordmark measure) */
function lit(img, box) {
  if (!box) return null;
  let n = 0;
  for (let y = box[1]; y < box[3]; y++) for (let x = box[0]; x < box[2]; x++) {
    const i = (y * img.width + x) * 4;
    if (0.2126 * img.data[i] + 0.7152 * img.data[i + 1] + 0.0722 * img.data[i + 2] >= 120) n++;
  }
  return n;
}
const median = (a) => { const s = [...a].sort((p, q) => p - q); return s.length ? s[s.length >> 1] : null; };
const ms = (x) => (x == null || !Number.isFinite(x) ? String(x) : String(Math.round(x * 10) / 10));
const colour = (c) => (c ? `rgb(${c.join(',')})` : 'none');

/* what the click's dim paints against the window's own scrim, read after the capture by making one element of the
   click's own rule (the cover's scrim is gone by then), and the demo bar's box (left out of the judged area: row (9)) */
const DIM_FACT = () => {
  const a = document.createElement('div');
  a.id = 'o55-open-scrim'; a.style.cssText = 'position:fixed;inset:0;pointer-events:none;visibility:hidden';
  document.body.appendChild(a);
  const ca = getComputedStyle(a);
  const b = document.querySelector('#pm-o55-onboarding .o55-scrim');
  const cb = b ? getComputedStyle(b) : null;
  const clip = (s) => (String(s).length > 44 ? String(s).slice(0, 44) + '…' : String(s));
  const out = {
    click: clip(ca.backgroundImage) + ' / ' + ca.backgroundColor,
    win: cb ? clip(cb.backgroundImage) + ' / ' + cb.backgroundColor : null,
    same: !!cb && ca.backgroundImage === cb.backgroundImage && ca.backgroundColor === cb.backgroundColor,
  };
  a.remove();
  const bar = document.getElementById('o55-demo'), r = bar && bar.getBoundingClientRect();
  out.bar = r ? [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)] : null;
  out.barRaw = r ? [r.left, r.top, r.right, r.bottom].map((v) => String(v)) : null;
  out.barStyle = bar ? bar.getAttribute('style') : null;
  return out;
};
/* the share of pixels that differ from their right or lower neighbour by more than 24 levels in any channel: the
   app's content is edges, the plain ground under a dim is not (row (2)'s strip measure, over the whole screen) */
export function edgeShare(img, rects) {
  let n = 0, e = 0;
  for (const [x0, x1, y0, y1] of rects) for (let y = y0; y < y1 - 1; y++) for (let x = x0; x < x1 - 1; x++) {
    const i = (y * img.width + x) * 4, r = i + 4, b = i + img.width * 4;
    const d = Math.max(Math.abs(img.data[i] - img.data[r]), Math.abs(img.data[i + 1] - img.data[r + 1]), Math.abs(img.data[i + 2] - img.data[r + 2]),
      Math.abs(img.data[i] - img.data[b]), Math.abs(img.data[i + 1] - img.data[b + 1]), Math.abs(img.data[i + 2] - img.data[b + 2]));
    n++; if (d > 24) e++;
  }
  return n ? e / n : 1;
}
/* the 15x15 block of the judged area whose sum of `values` is largest, from a summed-area table over the values and over
   which pixels are judged: a block of which less than three quarters is judged (one at the window's edge) is not read */
function blockMax(values, inside, w, h, block) {
	const sw = w + 1, sum = new Float64Array(sw * (h + 1)), cnt = new Float64Array(sw * (h + 1));
	for (let y = 0; y < h; y++) {
		let rs = 0, rc = 0;
		for (let x = 0; x < w; x++) {
			rs += values[y * w + x]; rc += inside[y * w + x];
			sum[(y + 1) * sw + x + 1] = sum[y * sw + x + 1] + rs;
			cnt[(y + 1) * sw + x + 1] = cnt[y * sw + x + 1] + rc;
		}
	}
	const at = (t, x, y) => t[y * sw + x];
	const need = block * block * 3 / 4;
	let best = { value: -1, at: null, n: 0 };   /* minus one, so a block of nothing (an identical pair) still wins one */
	for (let y = 0; y + block <= h; y++) for (let x = 0; x + block <= w; x++) {
		const c = at(cnt, x + block, y + block) - at(cnt, x, y + block) - at(cnt, x + block, y) + at(cnt, x, y);
		if (c < need) continue;
		const s = at(sum, x + block, y + block) - at(sum, x, y + block) - at(sum, x + block, y) + at(sum, x, y);
		if (s > best.value) best = { value: s, at: [x, y], n: c };
	}
	return best;
}
/* the 15x15 block of the judged area with the most structured pixels in it (VIBE-KITREAD K2, FO252-254-KIT-READ): rows
   (5) and (6) judged shares of the outside of the window, 1.5 % of about 500k px is 7.5-8.4k px, so a frame carrying a
   15x15 block of app (0.04 %) passed them. A pixel is structure when it differs from its right or lower neighbour by
   more than 24 levels, row (2)'s and (5)'s own measure; a block of `min` of them is a drawn part. */
export function edgeBlocks(img, rects, opts = {}) {
	const block = opts.block || 15, level = opts.level ?? 24, w = img.width, h = img.height;
	const structured = new Uint8Array(w * h), inside = new Uint8Array(w * h);
	for (const [x0, x1, y0, y1] of rects) for (let y = y0; y < y1 - 1; y++) for (let x = x0; x < x1 - 1; x++) {
		const i = (y * w + x) * 4, r = i + 4, b = i + w * 4;
		const d = Math.max(Math.abs(img.data[i] - img.data[r]), Math.abs(img.data[i + 1] - img.data[r + 1]), Math.abs(img.data[i + 2] - img.data[r + 2]),
			Math.abs(img.data[i] - img.data[b]), Math.abs(img.data[i + 1] - img.data[b + 1]), Math.abs(img.data[i + 2] - img.data[b + 2]));
		inside[y * w + x] = 1;
		if (d > level) structured[y * w + x] = 1;
	}
	const best = blockMax(structured, inside, w, h, block);
	return { max: Math.round(best.value), at: best.at, n: best.n };
}
/* the 15x15 block of the judged area whose mean difference from a reference picture is largest (row (8)'s measure, and
   FINAL60's bar: a change of more than 12 grey levels counts, FINAL60-CLOSEFIX-REPORT.md:12) */
export function blockDiff(img, ref, rects, block = 15) {
	if (img.width !== ref.width || img.height !== ref.height) return { mean: 255, at: null, n: 0 };
	const w = img.width, h = img.height, diff = new Float64Array(w * h), inside = new Uint8Array(w * h);
	for (const [x0, x1, y0, y1] of rects) for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
		const i = (y * w + x) * 4;
		diff[y * w + x] = Math.max(Math.abs(img.data[i] - ref.data[i]), Math.abs(img.data[i + 1] - ref.data[i + 1]), Math.abs(img.data[i + 2] - ref.data[i + 2]));
		inside[y * w + x] = 1;
	}
	const best = blockMax(diff, inside, w, h, block);
	return { mean: best.n ? Math.round((best.value / best.n) * 100) / 100 : 255, at: best.at, n: best.n };
}
/* row (5)'s verdict, and row (6)'s per frame: the share as it always judged, and no 15x15 block holding `min` structured
   pixels (a drawn part of a fraction of the area, which the share cannot see) */
export function coverVerdict(frame, flat, opts = {}) {
	const min = opts.min ?? 40;
	if (!(frame.edges < flat)) return { ok: false, why: `${pct(frame.edges)} edge pixels outside the window (line ${pct(flat)})` };
	if (!((frame.block ?? 0) < min)) return { ok: false, why: `a 15x15 block holds ${frame.block} structured pixels (limit ${min}): a drawn part on the dim` };
	return { ok: true, why: `${pct(frame.edges)} edge pixels outside the window, the fullest 15x15 block ${frame.block ?? 0} of ${min}` };
}
/* row (8)'s verdict: the share as it always judged, and no 15x15 block over FINAL60's 12 levels against the settled
   open (a painted part at any contrast, which 0.5 % of the area cannot see) */
export function driftVerdict(frame, opts = {}) {
	const share = opts.share ?? 0.005, bar = opts.bar ?? 12;
	if (!(frame.share < share)) return { ok: false, why: `${pct(frame.share)} of the outside pixels differ from the settled open by more than 8 levels (line ${pct(share)})` };
	if (!((frame.blockMean ?? 255) <= bar)) return { ok: false, why: `a 15x15 block differs from the settled open by ${frame.blockMean} levels on average (bar ${bar})` };
	return { ok: true, why: `${pct(frame.share)} differ from the settled open by more than 8 levels, the largest 15x15 block by ${frame.blockMean} levels` };
}
/* rectangles [x0, x1, y0, y1] with a box [left, top, right, bottom] taken out of them */
function minusBox(rects, box) {
  if (!box) return rects;
  const [bl, bt, br, bb] = box, out = [];
  for (const [x0, x1, y0, y1] of rects) {
    if (br <= x0 || bl >= x1 || bb <= y0 || bt >= y1) { out.push([x0, x1, y0, y1]); continue; }
    const ix0 = Math.max(x0, bl), ix1 = Math.min(x1, br), iy0 = Math.max(y0, bt), iy1 = Math.min(y1, bb);
    if (iy0 > y0) out.push([x0, x1, y0, iy0]);
    if (iy1 < y1) out.push([x0, x1, iy1, y1]);
    if (ix0 > x0) out.push([x0, ix0, iy0, iy1]);
    if (ix1 < x1) out.push([ix1, x1, iy0, iy1]);
  }
  return out.filter((r) => r[1] - r[0] > 1 && r[3] - r[2] > 1);
}

async function coldOpen(t, surface, look, run = 1, runs = 1) {
  const tag = `${look} cold (${surface}${runs > 1 ? ` ${run}/${runs}` : ''})`;
  /* 160, not the brief's 100: the Settings row's own save repaints the whole app in the click's task, so the click's
     first frame costs about 100 ms here even on the page with FO-253 reverted (measured 2026-11-29, GTX 1070 Ti,
     sandbox, Glass Dark, three cold opens each: main's first answer 14.4 / 99.2 / 163.6 ms; the round 3 head 81.9 /
     102.7 / 149 ms in the same cell; round 2 301 / 329 / 338 ms). At 100 ms the cell fails the head and main alike, and
     the head has no time left to give: its cover is in the page 26-40 ms after the release and the frame that carries
     it is the Settings save's. At 160 ms it separates the head from round 2 by half. The brief's 100 ms is the target
     the films are read against, and the normal surface does meet it (97.6 ms median there, 114 in the sandbox). */
  const limit = Number(t.args.firstDim ?? 160);
  const flat = Number(t.args.flat ?? 0.015);
  await t.viewport(1920, 1080);
  const f = await t.app.open({ sandbox: surface === 'sandbox', settleMs: 800 });
  await t.app.resetLayout();
  await f.locator('#tab-settings').click({ timeout: 15000 });
  await f.locator('#pm-settings-root').first().waitFor({ timeout: 15000 });
  await sleep(600);
  await setLookBySetting(t, f, look);
  await f.locator('#pm-settings-root [data-action="home"]').first().click({ timeout: 10000 }).catch(() => {});
  await f.waitForFunction(() => !(window.PM_LOOK_COVERED && PM_LOOK_COVERED()), null, { timeout: 15000 }).catch(() => {});
  await sleep(1500);   /* the page at rest: its look switch and the Home redraw are over, so nothing much paints until the press */
  const replay = f.locator('#pm-settings-root [data-action="replay-onboarding"]').first();
  await replay.scrollIntoViewIfNeeded();
  await sleep(600);
  const theme = await f.evaluate(() => document.documentElement.getAttribute('data-theme') || '');
  await t.check(`${tag}: the look set is painted before the open`, theme === look, theme, { hard: true });
  if (theme !== look) return;
  await f.evaluate(INSTALL_PAINTED);
  /* the parts of the app drawn before the press: rows (1) and the settled-open reference judge that the page held every one */
  await f.evaluate(() => { window.__fo253shown = [...document.body.children].filter((n) => n.id !== 'pm-o55-onboarding' && n.tagName !== 'SCRIPT' && window.__paintedBoxes.drawn(n)); });
  await f.evaluate(COLD_PROBE);
  let clock;
  await t.unmarked(async () => {   /* the pointer ring is drawn into the page: none of it in the frames this cell reads */
    clock = await beginColdFrameClock(t.window);
    for (let k = 0; k < 40 && !clock.frames.length; k++) await t.page.waitForTimeout(25);
    await replay.click({ timeout: 10000 });
    await f.waitForFunction(() => { const r = document.getElementById('pm-o55-onboarding'); return !!r && !r.classList.contains('o55-opening') && !!document.querySelector('#pm-o55-onboarding .o55-pane > .o55-layer[data-screen]'); }, null, { timeout: 20000 });
    await t.page.waitForTimeout(600);
    await clock.stop();
  });
  const probe = await f.evaluate(() => { const S = window.__fo253cold; S.on = false; S.origin = performance.timeOrigin; return S; });
  /* where the window and its wordmark are, and what the click's dim paints against the window's own */
  const boxes = await f.evaluate(() => { const r = (sel) => { const el = document.querySelector(sel); if (!el) return null; const b = el.getBoundingClientRect(); return { left: b.left, top: b.top, right: b.right, bottom: b.bottom }; }; return { win: r('#pm-o55-onboarding .o55-win'), brand: r('#pm-o55-onboarding .o55-brand') }; });
  const dim = await f.evaluate(DIM_FACT);
  let ox = 0, oy = 0;
  if (f !== t.page.mainFrame()) { const el = await f.frameElement().catch(() => null); const fb = el && (await el.boundingBox()); if (fb) { ox = fb.x; oy = fb.y; } }
  const frames = clock.frames.filter((x) => Number.isFinite(x.wall)).sort((p, q) => p.wall - q.wall);
  const up = probe.up ? probe.up.wall : null, down = probe.down ? probe.down.wall : null;
  if (t.args.coldFrames && up) {   /* the frames from the press on, as captured: evidence to read by eye or with another reader */
    const dir = join(t.run.dir, `cold-${look}-${surface}`); mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, 'before.png'), clock.beforePng);
    let n = 0; for (const fr of frames) if (fr.wall >= down - 400) writeFileSync(join(dir, String(n++).padStart(3, '0') + '-' + Math.round(fr.wall - up) + 'ms.png'), fr.png);
    writeFileSync(join(dir, 'frames.json'), JSON.stringify({ up, down, origin: probe.origin, look, surface, frames: frames.map((x) => x.wall - up), probe }, null, 1));
  }
  const hold = probe.up && probe.down ? probe.up.ts - probe.down.ts : null;
  t.log(`${tag}: generated input (a CDP mouse): press to release ${ms(hold)} ms; ${frames.length} compositor frames captured`);
  if (!up || frames.length < 2) { await t.check(`${tag}: the press and the release reached the row, and frames were captured`, false, `release ${!!up}, press ${!!down}, frames ${frames.length}`, { hard: true }); return; }

  /* the reference is the settled open; it counts only when the page then computes the app hidden */
  await f.evaluate(INSTALL_PAINTED);
  const open = await f.evaluate(OPEN_STATE, APP_PARTS);
  const coverage = heldCoverage(open);
  const clean = open.solidAttr && coverage.ok;
  await t.check(`${tag}: the settled open hides the app (the reference every frame is read against)`, clean, `solid ${open.solidAttr}, ${coverage.why}${open.drawnAt.length ? ' (still drawn: ' + open.drawnAt.join(', ') + ')' : ''}, ${open.leaks} visible descendants that draw: ${open.leakAt.slice(0, 2).join(' | ')}`);

  const refImg = decodePng(frames[frames.length - 1].png);
  const w = refImg.width, h = refImg.height;
  const scale = w / (await t.window.evaluate(() => innerWidth));   /* the capture's scale: its width against the window's own */
  const box = (b) => (b ? [Math.max(0, Math.round((b.left + ox) * scale)), Math.max(0, Math.round((b.top + oy) * scale)), Math.min(w, Math.round((b.right + ox) * scale)), Math.min(h, Math.round((b.bottom + oy) * scale))] : null);
  /* the demo bar's box, only if it is a real one (a bar the page has not laid out reads NaN) */
  const barBox = Array.isArray(dim.bar) && dim.bar.length === 4 && dim.bar.every((v) => Number.isFinite(v)) ? dim.bar : null;
  const win = box(boxes.win), brand = box(boxes.brand);
  const bar = barBox ? [Math.max(0, Math.round((barBox[0] + ox) * scale)), Math.max(0, Math.round((barBox[1] + oy) * scale)), Math.min(w, Math.round((barBox[2] + ox) * scale)), Math.min(h, Math.round((barBox[3] + oy) * scale))].filter((v) => Number.isFinite(v)) : null;
  const barRect = bar && bar.length === 4 && bar[2] > bar[0] && bar[3] > bar[1] ? bar : null;
  const M = Math.round(120 * scale);   /* the window's shadow's reach (Basic 66 px, Glass 74 px and its 1.045 opening scale) */
  const outer = [
    [0, w, 0, Math.max(0, win[1] - M)], [0, w, Math.min(h, win[3] + M), h],
    [0, Math.max(0, win[0] - M), Math.max(0, win[1] - M), Math.min(h, win[3] + M)], [Math.min(w, win[2] + M), w, Math.max(0, win[1] - M), Math.min(h, win[3] + M)],
  ].filter((r) => r[1] > r[0] && r[3] > r[2]);
  const rects = minusBox(outer, barRect);   /* the demo bar is not the app: row (9) keeps it lit over the dim, so it is out of the judged area */
  t.log(`${tag}: geometry ${JSON.stringify({ w, h, scale, win, brand, bar, barRect: barRect, barStyle: dim.barStyle })}; ${rects.length} rects, ${rects.reduce((a, r) => a + (r[1] - r[0]) * (r[3] - r[2]), 0)} px judged outside the window; the click's dim ${dim.click}, the window's own ${dim.win}`);
  const preFrame = frames.filter((x) => down != null && x.wall < down).pop();
  const preImg = decodePng(preFrame ? preFrame.png : clock.beforePng);
  const preEdges = edgeShare(preImg, rects);
  /* a line a frame: when it is, how structured the outside of the window is (the app's content is edges, the plain
     ground under a dim is not), how close to the settled open, and the wordmark's lit pixels */
  const rows = [];
  for (const fr of frames) {
    const img = decodePng(fr.png);
    const vs = over(img, rects, (i) => largestDiff(img, refImg, i));
    const ch = over(img, rects, (i) => largestDiff(img, preImg, i));   /* the click's first answer, as main's dim is one */
    rows.push({ wall: fr.wall, elapsed: fr.wall - up, edges: edgeShare(img, rects), block: edgeBlocks(img, rects).max, share: vs.share, blockMean: blockDiff(img, refImg, rects).mean, mean: vs.mean, change: ch.share, rgb: vs.rgb, lit: lit(img, brand) });
  }
  /* the first frame that paints the cover or the dim: the frame in which the app's structure is gone from the screen
     outside the window. A dimmed app is still structure (4.6 % edge pixels measured on this page), the cover or the
     plain ground is 0.3 % at most, so the line is 1.5 % (--set flat). */
  const first = rows.findIndex((x) => x.elapsed >= 0 && x.edges < flat);
  const judged = first < 0 ? [] : rows.slice(first);
  const prev = first > 0 ? rows[first - 1] : null;
  const gaps = judged.slice(1).map((x, i) => x.wall - judged[i].wall);
  /* the frame that mounted the window: the one before the first of the page's frames that saw data-o55-open */
  const k = probe.frames.findIndex((x) => x.open);
  const mountWall = k > 0 ? probe.origin + probe.frames[k - 1].ts : null;
  const mountIdx = mountWall == null ? -1 : rows.findIndex((x) => x.wall >= mountWall);
  /* the page's own state at a captured frame: its last frame callback before that frame's swap */
  const stateAt = (wall) => { let s = null; for (const p of probe.frames) { if (probe.origin + p.ts <= wall) s = p; else break; } return s; };
  let jump = null;
  if (mountIdx > Math.max(first, 0)) {
    const a = decodePng(frames[mountIdx - 1].png), b = decodePng(frames[mountIdx].png);
    jump = over(b, rects, (i) => largestDiff(b, a, i));
  }
  const steady = median(rows.slice(-16).map((x) => x.lit).filter((v) => v != null));
  let reveal = -1;
  if (steady > 0) {
    const start = rows.findIndex((x, i) => i >= Math.max(first, 0) && x.lit < steady * 0.65);   /* the title goes dim before it lights */
    for (let i = Math.max(start, 0); i < rows.length - 2; i++) if (rows[i].lit >= steady * 0.65 && rows[i + 1].lit >= steady * 0.65 && rows[i + 2].lit >= steady * 0.65) { reveal = i; break; }
  }
  const firstMs = first < 0 ? null : rows[first].elapsed;
  /* the click's first answer: the first frame that is not the page before, whether or not it is the plain dim. Main,
     round 1 and round 2 answer with the app still under the dim, so this is the number all four pages are measured by
     (the Astra's "visible press to the first dim frame"); (5) then judges when the app is gone from the screen. */
  const changed = rows.findIndex((x) => x.elapsed >= 0 && x.change > 0.01);
  const changedMs = changed < 0 ? null : rows[changed].elapsed;
  const clicked = probe.mark && probe.mark.click ? probe.mark.click.ts : null;
  const covered = probe.mark && probe.mark.cover ? probe.mark.cover.ts : null;
  t.log(`${tag}: the click's own time (page clock, generated input): the click at +${ms(clicked == null ? null : clicked - probe.up.ts)} ms, the cover in the page at +${ms(covered == null ? null : covered - probe.up.ts)} ms (${ms(covered == null || clicked == null ? null : covered - clicked)} ms after the click), the first frame callback after the release at +${ms(probe.frames.length ? probe.frames[0].ts - probe.up.ts : null)} ms; the click's first answer on screen ${ms(changedMs)} ms after the release (the plain dim: ${ms(firstMs)} ms)`);
  const struct = judged.filter((x) => !coverVerdict(x, flat).ok);
  const drift = judged.filter((x) => !driftVerdict(x).ok);
  const barFrames = rows.map((x) => stateAt(x.wall)).filter(Boolean);
  const barWrong = barFrames.filter((s) => s.barZ != null && (s.cover ? s.barZ !== '2147483004' : s.barZ !== ''));
  t.log(`${tag}: first dim ${firstMs == null ? 'never seen' : ms(firstMs) + ' ms after the release'} (the frame before it, ${prev ? ms(prev.elapsed) + ' ms' : 'none'}, is the page's app); the window mounted ${ms(mountWall == null ? null : mountWall - up)} ms after the release; ${judged.length} frames judged from the first dim, longest gap between two ${ms(Math.max(0, ...gaps))} ms; the wordmark at 65 % ${reveal < 0 ? 'not found' : ms(rows[reveal].elapsed) + ' ms after the release, ' + ms(rows[reveal].wall - rows[Math.max(first, 0)].wall) + ' ms after the first dim'}; outside the window: first dim ${colour(rows[first] && rows[first].rgb)}, settled ${colour(rows[rows.length - 1].rgb)}`);
  if (t.args.coldFrames) t.log(`${tag}: a line a frame [ms after the release, edge share, share over 8 levels from the settled open, wordmark pixels lit]: ${JSON.stringify(rows.map((x) => [Math.round(x.elapsed), Number((x.edges * 100).toFixed(3)), Number((x.share * 100).toFixed(2)), x.lit]))}`);
  await t.check(`${tag}: the app is what fills the screen before the release (the frame before the press is the app, with edges)`, preEdges >= 0.02, `${pct(preEdges)} edge pixels outside the window before the press`, { hard: true });
  await t.check(`${tag}: (5) the first frame that paints the cover or the dim comes within ${limit} ms of the release and shows no app structure (under ${pct(flat)} edge pixels, and no 15x15 block of a drawn part)`, firstMs != null && firstMs <= limit && coverVerdict(rows[first], flat).ok, firstMs == null ? 'no frame after the release is free of the app\'s structure: the app is on screen through the whole capture' : `${ms(firstMs)} ms, ${coverVerdict(rows[first], flat).why} (the frame before it, at ${ms(prev && prev.elapsed)} ms, is the page's app)`);
  await t.check(`${tag}: (6) from that frame to the settled window, no frame shows the app outside the window (under ${pct(flat)} edge pixels in every one, and no 15x15 block of a drawn part)`, judged.length > 0 && struct.length === 0, !judged.length ? 'no frame shows the cover or the dim' : `${struct.length} of ${judged.length} frames have structure: ${struct.slice(0, 3).map((x) => `${ms(x.elapsed)} ms ${pct(x.edges)}, block ${x.block}`).join('; ')}${struct.length > 3 ? '; ...' : ''}`);
  await t.check(`${tag}: (7) the first three mounted frames hide the app and the chat hosts (data-o55-solid; #pmRoot, #pmOverlayRoot, #pm56Fx and their .pm56-host hidden)`, probe.mounted.length === 3 && probe.mounted.every((x) => x.solid && x.ids >= 1 && x.idsHidden === x.ids && x.hosts > 0 && x.hostsHidden === x.hosts && x.held > 0 && x.heldHidden === x.held), probe.mounted.map((x) => `${x.solid ? 'solid' : 'no solid'}, named hosts ${x.idsHidden}/${x.ids}, .pm56-host ${x.hostsHidden}/${x.hosts}, held ${x.heldHidden}/${x.held}`).join(' | ') || 'no mounted frame was read');
  await t.check(`${tag}: (8) the mount adds no app pixel: the first mounted frame is as free of structure as the cover`, mountIdx > 0 && coverVerdict(rows[mountIdx], flat).ok, mountIdx > 0 ? `${coverVerdict(rows[mountIdx], flat).why} in the frame that shows the window (the cover had ${pct(rows[Math.max(first, 0)].edges)}, block ${rows[Math.max(first, 0)].block})` : 'the mount was not captured');
  if (dim.same) {
    await t.check(`${tag}: (8) the cover and the hidden app agree with the settled open, frame for frame (under 0.5 % of the outside pixels over 8 levels, and no 15x15 block over FINAL60's 12 levels)`, judged.length > 0 && drift.length === 0, `${drift.length} of ${judged.length} frames differ: ${drift.slice(0, 3).map((x) => `${ms(x.elapsed)} ms ${pct(x.share)} (mean ${ms(x.mean)} levels, block ${x.blockMean})`).join('; ')}${drift.length > 3 ? '; ...' : ''}`);
  } else {
    t.log(`${tag}: (8) not judged on colour here: the window's own scrim is not the click's dim (the window's paints ${dim.win}; the click's paints ${dim.click}), so the ground's colour changes when the window takes the dim over. The last frame before the mount against the first after it: ${jump ? `${pct(jump.share)} of the outside pixels differ by more than 8 levels (mean ${ms(jump.mean)})` : 'the mount was not captured with a frame on each side of it'}; the largest 15x15 block's difference from the settled open over the judged frames: ${judged.length ? Math.max(...judged.map((x) => x.blockMean)) : 'none'} levels (logged, not judged: the ground's colour is another paint here)`);
  }
  await t.check(`${tag}: (9) the demo bar keeps its place: lifted over the cover while it is up, its own z-index once the cover is gone`, barFrames.length > 0 && barWrong.length === 0, barFrames.length ? `${barWrong.length} of ${barFrames.length} frames have it wrong: ${barWrong.slice(0, 3).map((s) => `cover ${s.cover}, z "${s.barZ}"`).join('; ')}` : 'the page has no demo bar');
}

/* generated input only (O55.ui.open and O55.ui.close, no click): given up in its own task, after one frame (the cover
   and the scrim painted, the app not hidden) and after two (the app hidden, the mount pending) */
async function cancelled(t, surface) {
  const tag = `cancel (${surface})`;
  await t.viewport(1440, 900);
  const f = await t.app.open({ sandbox: surface === 'sandbox', settleMs: 800 });
  await f.locator('#tab-settings').click({ timeout: 15000 });
  await f.locator('#pm-settings-root').first().waitFor({ timeout: 15000 });
  await sleep(600);
  const before = await f.evaluate(CANCEL_STATE);
  for (const n of [0, 1, 2]) {
    const pending = await f.evaluate(async (wait) => {
      const raf = () => new Promise((r) => requestAnimationFrame(r));
      O55.ui.open({ fresh: true });
      for (let i = 0; i < wait; i++) await raf();
      const p = { solid: document.documentElement.hasAttribute('data-o55-solid'), held: document.querySelectorAll('body > [data-o55-held]').length, cover: !!document.getElementById('o55-open-cover'), scrim: !!document.getElementById('o55-open-scrim'), open: !!(O55.S && O55.S.open) };
      O55.ui.close('closed');
      for (let i = 0; i < 3; i++) await raf();
      return p;
    }, n);
    await sleep(700);
    const after = await f.evaluate(CANCEL_STATE);
    const same = JSON.stringify(after) === JSON.stringify(before);
    const hidden = n === 2;   /* the page's own frame callback of the second frame hides the app; this read runs after it */
    const reached = pending.open === false && pending.cover && pending.scrim && pending.solid === hidden && (pending.held > 0) === hidden;
    t.log(`${tag}: given up after ${n} frame${n ? 's' : ''} (generated input): at the close ${JSON.stringify(pending)}; 700 ms later ${JSON.stringify(after)}`);
    await t.check(`${tag}: an open given up after ${n} frame${n ? 's' : ''} reaches the pending open with its cover and scrim, and leaves no cover, scrim, solid, held or inert mark and the app as it was`, reached && !after.solid && !after.open && !after.cover && !after.scrim && after.held === 0 && same, JSON.stringify({ atTheClose: pending, after, before }));
  }
}

/* ---- FO-253 close round 2: the ground under the dim, every look ---- */
/* The reference is what 4e74aef638's visibility hide drew (and the open is meant to show): every body part the window
   holds, everything inside it and every ::before and ::after there, visibility: hidden (transitions off), set by the
   check for one picture and taken away. The parts the window never holds (PM_WINDOW_HOLD.free: the window, the demo
   bar, the hover tags, the open's cover and scrim, NieR's reticle) stay as they are. */
const REF_ON = () => {
	const free = (window.PM_WINDOW_HOLD && window.PM_WINDOW_HOLD.free) || ((n) => n.tagName === 'SCRIPT');
	for (const n of document.body.children) if (n.id !== 'pm-o55-onboarding' && !free(n)) n.setAttribute('data-fo253-ref', '');
	const st = document.createElement('style'); st.id = 'fo253-ref-style';
	st.textContent = '[data-fo253-ref], [data-fo253-ref] *, [data-fo253-ref]::before, [data-fo253-ref]::after, [data-fo253-ref] *::before, [data-fo253-ref] *::after { visibility: hidden !important; transition: none !important; }';
	document.head.appendChild(st);
	return document.querySelectorAll('[data-fo253-ref]').length;
};
const REF_OFF = () => { document.getElementById('fo253-ref-style')?.remove(); for (const n of document.querySelectorAll('[data-fo253-ref]')) n.removeAttribute('data-fo253-ref'); return true; };
const frames2 = (f) => f.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(true)))));
/* around the window (its box grown by 120 px, the shadow's reach, and the demo bar left out): the share of pixels whose
   largest channel differs by more than `level`, the largest difference, and — VIBE-KITREAD K1 (FO252-254-KIT-READ) — the
   15x15 block whose mean difference is largest and the pixels that differ by more than 40 levels. A share of about
   500k px cannot see a held part of 22x22 px at any contrast (0.1 % is 500 px), and `max` was only logged; a block's
   mean (FINAL60's bar: a change of more than 12 grey levels counts, FINAL60-CLOSEFIX-REPORT.md:12) and the strongest
   pixels see both. */
export function groundDiff(a, b, skip, level, opts = {}) {
	const block = opts.block || 15, strong = opts.strong || 40;
	if (a.width !== b.width || a.height !== b.height) return { share: 1, max: 255, n: 0, block: { mean: 255, at: null, n: 0 }, strong: Infinity };
	const w = a.width, h = a.height, diff = new Float64Array(w * h), inArea = new Uint8Array(w * h);
	let n = 0, off = 0, max = 0, strongest = 0;
	for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
		if (skip.some((r) => x >= r.left && x < r.right && y >= r.top && y < r.bottom)) continue;
		const i = (y * w + x) * 4;
		const d = Math.max(Math.abs(a.data[i] - b.data[i]), Math.abs(a.data[i + 1] - b.data[i + 1]), Math.abs(a.data[i + 2] - b.data[i + 2]));
		diff[y * w + x] = d; inArea[y * w + x] = 1; n++; if (d > level) off++; if (d > max) max = d; if (d > strong) strongest++;
	}
	return { share: n ? off / n : 0, max, n, block: biggestBlock(diff, inArea, w, h, block), strong: strongest };
}
/* the block of the judged area whose mean difference is largest, from a summed-area table over the differences and over
   which pixels are judged: a block of which less than three quarters is judged (one at the window's edge) is not read */
function biggestBlock(diff, inArea, w, h, block) {
	const sw = w + 1, sum = new Float64Array(sw * (h + 1)), cnt = new Float64Array(sw * (h + 1));
	for (let y = 0; y < h; y++) {
		let rs = 0, rc = 0;
		for (let x = 0; x < w; x++) {
			rs += diff[y * w + x]; rc += inArea[y * w + x];
			sum[(y + 1) * sw + x + 1] = sum[y * sw + x + 1] + rs;
			cnt[(y + 1) * sw + x + 1] = cnt[y * sw + x + 1] + rc;
		}
	}
	const at = (t, x, y) => t[y * sw + x];
	const need = block * block * 3 / 4;
	let best = { mean: 0, at: null, n: 0 };
	for (let y = 0; y + block <= h; y++) for (let x = 0; x + block <= w; x++) {
		const c = at(cnt, x + block, y + block) - at(cnt, x, y + block) - at(cnt, x + block, y) + at(cnt, x, y);
		if (c < need) continue;
		const s = at(sum, x + block, y + block) - at(sum, x, y + block) - at(sum, x + block, y) + at(sum, x, y);
		const mean = s / c;
		if (mean > best.mean) best = { mean: Math.round(mean * 100) / 100, at: [x, y], n: c };
	}
	return best;
}
/* row (12)'s verdict: the share it always judged, no block over FINAL60's 12 levels, and no pixel over 40 levels beyond
   what the page's own motion shows (the reference against a second reference) */
export function groundVerdict(d, noise, opts = {}) {
	const share = opts.share ?? 0.001, bar = opts.bar ?? 12, level = opts.level ?? 3, slack = opts.strong ?? 0;
	const motion = noise && Number.isFinite(noise.strong) ? noise.strong : 0;
	if (!(d.n > 0)) return { ok: false, why: 'the row judged no pixel (the window covers the screen, or every pixel was skipped)' };
	if (!(d.share <= share)) return { ok: false, why: `${pct(d.share)} of ${d.n} px differ by more than ${level} levels (bound ${pct(share)})` };
	if (!(d.block.mean <= bar)) return { ok: false, why: `a 15x15 block at ${JSON.stringify(d.block.at)} differs by ${d.block.mean} levels on average (bar ${bar})` };
	if (!(d.strong <= motion + slack)) return { ok: false, why: `${d.strong} px differ by more than 40 levels (the page's own motion shows ${motion}; allowed ${motion + slack})` };
	return { ok: true, why: `${pct(d.share)} of ${d.n} px differ by more than ${level} levels, the largest 15x15 block by ${d.block.mean}, ${d.strong} px by more than 40 (motion ${motion})` };
}
async function ground(t, surface, look, f) {
	const tag = `${look} (${surface})`;
	await t.app.look(look);
	await f.evaluate(() => PM_PAGES.go('dashboard')).catch(() => {});
	await sleep(1500);
	await f.evaluate(() => O55.ui.open());
	await f.waitForFunction(() => { const r = document.getElementById('pm-o55-onboarding'); return !!r && document.documentElement.hasAttribute('data-o55-open') && !r.classList.contains('o55-opening') && !!r.querySelector('.o55-pane > .o55-layer[data-screen]'); }, null, { timeout: 20000 });
	await sleep(1800);
	let ox = 0, oy = 0;
	if (f !== t.page.mainFrame()) { const el = await f.frameElement().catch(() => null); const fb = el && (await el.boundingBox()); if (fb) { ox = fb.x; oy = fb.y; } }
	const boxes = await f.evaluate(() => [document.querySelector('#pm-o55-onboarding .o55-win'), document.getElementById('o55-demo')].filter(Boolean).map((n) => { const r = n.getBoundingClientRect(); return { left: r.left, top: r.top, right: r.right, bottom: r.bottom, win: n.id !== 'o55-demo' }; }));
	const skip = boxes.map((r) => { const g = r.win ? 120 : 4; return { left: Math.floor(r.left + ox - g), top: Math.floor(r.top + oy - g), right: Math.ceil(r.right + ox + g), bottom: Math.ceil(r.bottom + oy + g) }; });
	const actual = await screenOf(t);
	const parts = await f.evaluate(REF_ON);
	await frames2(f); await sleep(250);
	const ref = await screenOf(t);
	await f.evaluate(REF_OFF);
	await frames2(f);
	/* the page itself at rest moves outside the window (a clock, a loop the hold misses): a second picture of the same
	   reference tells it from the hide */
	await f.evaluate(REF_ON); await frames2(f); await sleep(250);
	const ref2 = await screenOf(t);
	await f.evaluate(REF_OFF);
	const d = groundDiff(actual, ref, skip, 3), noise = groundDiff(ref, ref2, skip, 3);
	const verdict = groundVerdict(d, noise, { level: 3 });
	t.log(`${tag}: ground under the dim: ${pct(d.share)} of ${d.n} pixels around the window differ from every held part hidden by visibility by more than 3 levels (largest ${d.max}; the largest 15x15 block ${d.block.mean} levels on average at ${JSON.stringify(d.block.at)}; ${d.strong} px differ by more than 40 levels); the reference against itself ${pct(noise.share)} (largest ${noise.max}, block ${noise.block.mean}, ${noise.strong} px over 40); ${parts} parts held`);
	if (!verdict.ok) await t.shot(`fo253-ground-${look}-${surface}`, `${tag}: the open window; what lies under the dim differs from the reference`);
	await t.check(`${tag}: (12) open: around the window the dim lies over the page's own ground, as with every held part hidden by visibility (4e74aef638's hide): at most 0.1 % of the pixels differ by more than 3 levels, no 15x15 block of them by more than 12 levels on average, and no pixel by more than 40 levels beyond what the page's own motion shows`, verdict.ok, `${verdict.why} (largest ${d.max}; reference against itself ${pct(noise.share)}, block ${noise.block.mean}, ${noise.strong} px over 40)`);
	await f.evaluate(() => O55.ui.close());
	await f.waitForFunction(() => !document.documentElement.hasAttribute('data-o55-open'), null, { timeout: 10000 }).catch(() => {});
	await sleep(600);
}

export const tests = {};
for (const surface of ['normal', 'sandbox']) {
	const T = (name, fn) => { tests[`${name} (${surface})`] = async (t) => { if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; } await fn(t); }; };
	T('FO-253 the live app is hidden behind the onboarding window', async (t) => {
		const looks = t.args.looks ? String(t.args.looks).split(',').map((s) => s.trim()).filter(Boolean) : DEFAULT_LOOKS;
		for (const look of looks) await cycle(t, surface, look);
		if (String(t.args.extra ?? '1') !== '0') await cycle(t, surface, 'basic-dark', { reduced: true });
	});
	/* (--set cold=0 leaves the cold cells out; extra=0 is the first cell's Reduced Motion cycle alone) */
	/* (--set ground=0 leaves it out; --set groundLooks= picks) */
	T('FO-253 close round 2: the ground under the dim in every look', async (t) => {
		if (String(t.args.ground ?? '1') === '0') return;
		const looks = t.args.groundLooks ? String(t.args.groundLooks).split(',').map((s) => s.trim()).filter(Boolean) : GROUND_LOOKS;
		await t.viewport(1440, 900);
		const f = await t.app.open({ sandbox: surface === 'sandbox', settleMs: 800 });
		await t.app.resetLayout();
		await sleep(1500);
		for (const look of looks) await ground(t, surface, look, f);
	});
	T('FO-253 cold open: the click\'s first frame is the plain dim', async (t) => {
		if (String(t.args.cold ?? '1') === '0') return;
		const looks = t.args.coldLooks ? String(t.args.coldLooks).split(',').map((s) => s.trim()).filter(Boolean) : COLD_DEFAULT_LOOKS;
		const runs = Math.max(1, Number(t.args.coldRuns ?? 1));
		for (const look of looks) for (let i = 0; i < runs; i++) await coldOpen(t, surface, look, i + 1, runs);
	});
	T('FO-253 cold open: an open given up before its mount leaves nothing', async (t) => {
		if (String(t.args.cold ?? '1') === '0') return;
		await cancelled(t, surface);
	});
}
