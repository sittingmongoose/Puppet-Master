// R150 K-P1 (a negative control, run explicitly): the flick route must fail a page that cancels every wheel tick and
// scrolls nothing — the exact page the two acted rows passed before K-P1.
// The fault is installed on the page itself, right after the route's own load: a capture-phase wheel listener on window
// calls preventDefault() on every trusted tick, so the product's own listener finds defaultPrevented and returns, and
// Chrome scrolls nothing. The page therefore acts on the ticks and does not move.
// Everything else is the route's own: its recorder, its CDP scroll gesture, its judges, its film off (--set flickFilm=0),
// which is the state K-P1 was found in.
// Expected result: per flick, the shape row passes, the "page cancelled the crossing tick" row passes, the "every tick
// after the first" row passes, and the K-P1 travel row FAILS by name ("the view moved with the gesture"). Any other
// failure, a passing travel row, or no travel row at all, means this run proves nothing.
import { wheelFlickRoute } from '../checks/perf-settings-chapter.check.mjs';

const TRAVEL = /the view moved with the gesture/;
const CROSSED = /: the page cancelled the tick that crosses half a view$/;
const OWNED = /: every tick after the first was still cancelable, and cancelled too/;

export default async function (t) {
	t.args.flickFilm = '0';
	const rows = [], open = t.app.open, check = t.check;
	t.check = function (name, ok, ...rest) { rows.push({ name: String(name), ok: !!ok }); return check.call(this, name, ok, ...rest); };
	t.app.open = async (...args) => {
		const f = await open.apply(t.app, args);
		const armed = await f.evaluate(() => {
			window.__pscSwallow = 0;
			window.addEventListener('wheel', (e) => { if (!e.isTrusted) return; window.__pscSwallow++; e.preventDefault(); }, { capture: true, passive: false });
			return true;
		}).catch(() => false);
		await t.check('R150 K-P1: the fault page swallows the wheel before the product sees it', armed === true, armed === true ? 'a capture-phase preventDefault on every trusted tick' : 'could not install the fault');
		return f;
	};
	await wheelFlickRoute(t, 'normal', { film: false, flicks: 2 });
	const travel = rows.filter((r) => TRAVEL.test(r.name)), failures = rows.filter((r) => !r.ok);
	const crossed = rows.filter((r) => CROSSED.test(r.name)), owned = rows.filter((r) => OWNED.test(r.name));
	await t.check('R150 K-P1: the route drove its judged flicks over the swallowed page', crossed.length === 2 && owned.length === 2, `${rows.length} row(s), ${crossed.length} crossing row(s), ${owned.length} sequence row(s)`);
	await t.check('R150 K-P1: the action rows passed on a page that never scrolled (the false pass this row closes)', crossed.every((r) => r.ok) && owned.every((r) => r.ok), `${crossed.map((r) => `${r.ok ? 'PASS' : 'FAIL'} ${r.name}`).join(' | ')}`);
	await t.check('R150 K-P1: every flick has a travel row, and it failed by name', travel.length === 2 && travel.every((r) => !r.ok), travel.length ? travel.map((r) => `${r.ok ? 'PASS' : 'FAIL'} ${r.name}`).join(' | ') : 'no travel row: the judge does not require travel');
	await t.check('R150 K-P1: nothing but the travel rows failed', failures.length === 2 && failures.every((r) => TRAVEL.test(r.name)), failures.length ? failures.map((r) => r.name).join(' | ') : 'no failure at all');
}
