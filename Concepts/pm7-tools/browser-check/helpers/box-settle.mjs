// The box a Settings body rests at once its opening animation has ended. VIBE-KITREAD K5 (FO252-254-KIT-READ): the
// endpoint row (PM7PERF-R92-ENDPOINT-BOX) read the resting box two frames after the animation's `finished`, so a height
// change that landed on frame 3 or later — Glass's adoption through requestIdleCallback(mountHidden), a border removal, a
// section growth — was in neither side of the comparison: the body grew, the panel snapped, and |endBox - rest| was 0.
// The box is now read one per frame until it has held still for `stable` frames (or `cap` frames have gone by), and that
// box is what the opening's last frame is compared against.
//
// VIBE-KIT3 B-1 (VIBE-DRAFTREAD B-1): the rule returned `done` at the first run of `stable` equal frames, and the check
// stopped reading there, so a change on frame 4 or later was in neither side again: four equal frames, then a growth, and
// the row passed while the panel snapped. The read now runs its whole window — `cap` frames — after the first settle, and
// every frame past the settle run is judged against the box it settled at: `held` is false, and `after` names the first
// frame that passed the `bar` (1 px, the row's own) and the largest move seen in the window.
//
// One rule, two callers: checks/perf-settings-chapter.check.mjs installs this function in the page (its source, assigned
// as window.__pscSettle) and collects the heights frame by frame; tools/settings-chapter.selftest.mjs calls the same
// function in node on constructed openings. Keep it self-contained: it is evaluated as source inside the page.
export const settleBox = ({ heights, stable = 4, cap = 30, bar = 1 }) => {
	const n = heights.length;
	let at = -1;
	for (let i = 0; i + stable <= n; i++) {
		let same = true;
		for (let k = 1; k < stable; k++) if (Math.abs(heights[i + k] - heights[i]) > 0.5) { same = false; break; }
		if (same) { at = i; break; }
	}
	const settled = at >= 0;
	const last = n ? heights[n - 1] : 0;
	const height = settled ? heights[at] : last;
	/* every frame past the run that settled, against the box it settled at: a body that moves again there moved after the
	   row had stopped looking under the old rule, which is the panel's snap */
	let frame = null, px = 0, worst = 0;
	if (settled) for (let i = at + stable; i < n; i++) {
		const d = Math.round(Math.abs(heights[i] - height) * 100) / 100;
		if (d > worst) worst = d;
		if (frame === null && d > bar) { frame = i; px = d; }
	}
	const moved = n ? Math.max(...heights.map((h) => Math.abs(h - heights[0]))) : 0;
	return {
		done: n >= cap,
		stable: settled,
		at: settled ? at : n - 1,
		height,
		read: n,
		moved: Math.round(moved * 100) / 100,
		bar,
		after: { frame, px, worst },
		held: frame === null,
	};
};
