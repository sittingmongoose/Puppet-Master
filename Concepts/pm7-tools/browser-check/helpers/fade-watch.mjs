// The frames the fade watch of checks/onboarding-close-cost.check.mjs reads, row (0). VIBE-KITREAD K4
// (FO252-254-KIT-READ): the row sampled eight frames from the open CALL, but the mount lands 250-450 ms after that call
// on a loaded host (15-27 frames), so a held part whose opacity transition starts at the mount — NieR's Pod, "faded out
// after the mount and back in late" — was outside the window and the row passed a page with that fade.
//
// One rule, in two places: the check installs this function in the page (its source, `fadeWindow.toString()`) so the
// cycle asks it frame by frame as it runs, and tools/onboarding-close-cost.selftest.mjs calls the same function in node
// on constructed cycles. Keep it self-contained: it is evaluated as source inside the page.
export const fadeWindow = ({ frames, settle = null, close = null, n = 8 }) => {
	const out = [];
	for (const f of frames) {
		/* the open side: every frame from the call until `n` frames after the window first settles (until then none is
		   skipped, because the settle frame is not known yet); then the close's own `n` */
		const read = close == null || f < close ? (settle == null || f <= settle + n - 1) : f <= close + n - 1;
		if (read) out.push(f);
	}
	return out;
};

// Row (0)'s verdict, from the cycles' own reports. VIBE-KIT3 B-2 (VIBE-DRAFTREAD B-2): the row was `fades.length === 0`,
// so a cycle whose watch never ran — the rule not installed in the page (the install's only trace was a log line), or a
// page-side throw that killed the rAF chain — reported no fades and the row PASSED, saying "none" about frames it never
// read. A cycle that cannot say what it watched is not a pass: this names the missing rule (or the frames not read) and
// fails, and only cycles that read frames, from a page that had the rule, and that knew the frame the window settled at
// can clear the row. One rule, two callers: the check judges with it, tools/onboarding-close-cost.selftest.mjs pins it on
// constructed cycles (and runs the real CYCLE in a fake page, VIBE-KIT3 B-3).
export const fadeRowVerdict = ({ reads = [], rule = true } = {}) => {
	const list = Array.isArray(reads) ? reads : [];
	const fades = [...new Set(list.flatMap((r) => (r && r.fades) || []))];
	const blind = list.filter((r) => !r || r.byRule === false || !(r.watched > 0) || r.settle == null);
	const pass = rule === true && list.length > 0 && blind.length === 0 && fades.length === 0;
	let message;
	if (rule !== true) message = 'the fade watch\'s rule was not installed in the page (helpers/fade-watch.mjs), so no close read a frame and the row cannot say nothing faded';
	else if (!list.length) message = 'no close was measured on the page\'s own arm, so the row has no frames to judge';
	else if (blind.length) {
		const r = blind[0] || {};
		message = `${blind.length} of ${list.length} closes read no frame of the watch (${r.byRule === false ? 'the rule was gone from the page' : `read ${r.watched} frames${r.settle == null ? ', the window never reported settled' : ''}`}): the row cannot say nothing faded`;
	} else message = fades.join(', ') || 'none';
	return { pass, fades, blind: blind.length, message };
};
