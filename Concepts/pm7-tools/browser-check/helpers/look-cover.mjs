// The wait for a look's cover to clear, with its two different misses kept apart.
//
// t.app.look paints the pair under PM_THEME_TRANSITION's cover so a film never shows the old-colour pane, and it returns
// only once the page's own PM_LOOK_COVERED() is false: a painted look can come before the page takes input back, and a
// click sent in between is swallowed (KIT-LOOKCOVER). That post-condition needs frames — PM_THEME_TRANSITION runs apply()
// on frames once the cover is in, and the cover lifts on frames — so it is the window's duty as much as the page's.
//
// VIBE-KIT4 A-3 (VIBE-DRAFTREAD A-3): under a window Chrome throttles (an occluded or minimised --host window) the
// page's rAF chain never completes, the cover never lifts, and the row failed the page after 20 s for a window that was
// never drawn. The wait now counts the page's own animation frames as it goes: a visible page's rAF ticks at vsync even
// when nothing is animating, so
//   - frames advancing and the cover still up is the page's — a cover that never lifts, failed by name;
//   - no frame at all for stallMs is the window's — could not judge, named with the count, and said after ~3 s instead of
//     20 s, because nothing after a coverless page can be trusted either way.
// One rule, three states: clear, could-not-judge, stuck. Kept in one file so the decision is pinned in node
// (tools/look-cover.selftest.mjs) and never re-implemented in the config.
//
// Both page functions are self-contained (they are serialised into the page on their own): readCover repeats the plate
// naming the config used to inline, so it needs nothing from this module's scope.
export const LOOK_COVER = { ms: 20000, poll: 250, stallMs: 3000 };

/* One reading: whether the page still holds the cover, how many animation frames it has counted since the wait began,
   and what holds the pointer. plate/calm/busy/theme are read on the same call, for the verdict's naming. */
export const readCover = () => {
	const say = (el) => {
		if (!el) return null;
		const b = el.getBoundingClientRect();
		return `#${el.id || el.className || el.tagName}${el.id ? '' : '.' + String(el.className?.baseVal ?? el.className)} at ${[b.left, b.top, b.width, b.height].map((v) => Math.round(v)).join(',')}${el.style && el.style.pointerEvents ? `, pointer-events ${el.style.pointerEvents}` : ', pointer-events not released'}`;
	};
	return {
		covered: !!(window.PM_LOOK_COVERED && PM_LOOK_COVERED()),
		frames: window.__kitCoverFrames || 0,
		busy: !!(window.PM_THEME_TRANSITION && PM_THEME_TRANSITION.busy && PM_THEME_TRANSITION.busy()),
		theme: document.documentElement.getAttribute('data-theme') || '',
		plate: say(document.getElementById('o55np-reboot')),
		calm: say(document.getElementById('o55np-calm'))
	};
};

/* The page's frame clock: one counter, started before the wait, so a window that is not drawn says so. */
export const armCoverFrames = () => { window.__kitCoverFrames = 0; const tick = () => { window.__kitCoverFrames++; requestAnimationFrame(tick); }; requestAnimationFrame(tick); };

const held = (read) => [read && read.plate && 'the NieR reboot plate ' + read.plate, read && read.calm && 'the calm cover ' + read.calm, read && read.busy && 'PM_THEME_TRANSITION.busy()'].filter(Boolean).join('; ');

/* The whole decision for one reading. state carries the wait so far: { startedAt, frames, advancedAt }.
   Returns { done, verdict, state }: done false means the wait goes on. */
export function coverStep(state, read, now, limits = LOOK_COVER) {
	const r = read || {};
	const advanced = Number.isFinite(r.frames) && r.frames > state.frames;
	const next = { ...state, frames: advanced ? r.frames : state.frames, advancedAt: advanced ? now : state.advancedAt };
	if (!r.covered) return { done: true, state: next, verdict: { state: 'clear', ok: true, ms: now - state.startedAt } };
	const why = held(r);
	const name = `PM_LOOK_COVERED() stayed true for ${now - state.startedAt} ms with the pointer held${why ? ' by ' + why : ''}${r.theme ? ` (data-theme ${r.theme})` : ''}`;
	if (now - next.advancedAt >= limits.stallMs) return {
		done: true, state: next,
		verdict: { state: 'could-not-judge', ok: false, ms: now - state.startedAt, frames: next.frames,
			detail: `could not judge: the page counted no animation frame for ${now - next.advancedAt} ms (${next.frames} in ${now - state.startedAt} ms), so PM_THEME_TRANSITION could not apply its write on frames and the cover had no frame to lift on (an occluded or throttled window, not a cover the page is failing to clear); ${name}` }
	};
	if (now - state.startedAt >= limits.ms) return {
		done: true, state: next,
		verdict: { state: 'stuck', ok: false, ms: now - state.startedAt, frames: next.frames,
			detail: `${name}; a press sent now would be lost (the page was drawn ${next.frames} animation frame(s) in that time, so this is a cover that never lifted)` }
	};
	return { done: false, state: next, verdict: null };
}

/* Drive it: install the frame clock, then poll until a verdict. f0 is the app's own frame (t.root or the app's frame). */
export async function waitCover(t, f0, name, limits = LOOK_COVER) {
	await f0.evaluate(armCoverFrames).catch(() => {});
	const startedAt = Date.now();
	let state = { startedAt, frames: 0, advancedAt: startedAt };
	for (;;) {
		const read = await f0.evaluate(readCover).catch(() => null);
		const now = Date.now();
		if (!read) return { state: 'could-not-judge', ok: false, ms: now - startedAt, frames: state.frames, detail: `could not judge: the page could not be read ${now - startedAt} ms into the cover wait (look ${name}); the cover's own state is unknown` };
		const step = coverStep(state, read, now, limits);
		if (step.done) return { ...step.verdict, read };
		state = step.state;
		await t.page.waitForTimeout(limits.poll);
	}
}
