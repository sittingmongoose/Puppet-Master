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
