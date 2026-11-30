// The box a Settings body rests at once its opening animation has ended. VIBE-KITREAD K5 (FO252-254-KIT-READ): the
// endpoint row (PM7PERF-R92-ENDPOINT-BOX) read the resting box two frames after the animation's `finished`, so a height
// change that landed on frame 3 or later — Glass's adoption through requestIdleCallback(mountHidden), a border removal, a
// section growth — was in neither side of the comparison: the body grew, the panel snapped, and |endBox - rest| was 0.
// The box is now read one per frame until it has held still for `stable` frames (or `cap` frames have gone by), and that
// box is what the opening's last frame is compared against.
//
// One rule, two callers: checks/perf-settings-chapter.check.mjs installs this function in the page (its source, assigned
// as window.__pscSettle) and collects the heights frame by frame; tools/settings-chapter.selftest.mjs calls the same
// function in node on constructed openings. Keep it self-contained: it is evaluated as source inside the page.
export const settleBox = ({ heights, stable = 4, cap = 30 }) => {
	const n = heights.length;
	let at = -1;
	for (let i = 0; i + stable <= n; i++) {
		let same = true;
		for (let k = 1; k < stable; k++) if (Math.abs(heights[i + k] - heights[i]) > 0.5) { same = false; break; }
		if (same) { at = i; break; }
	}
	const last = n ? heights[n - 1] : 0;
	const done = at >= 0 || n >= cap;
	const moved = n ? Math.max(...heights.map((h) => Math.abs(h - heights[0]))) : 0;
	return {
		done,
		stable: at >= 0,
		at: at >= 0 ? at : n - 1,
		height: at >= 0 ? heights[at] : last,
		read: n,
		moved: Math.round(moved * 100) / 100,
	};
};
