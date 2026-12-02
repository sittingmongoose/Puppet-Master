import { LOOKS } from '../browser-check.config.mjs';

/* PM7KIT-LOOK-KNOB-NAMES: a look knob that is set names looks, or it fails. A value of commas or spaces used to run
   the check's own fallback looks (a filter of nothing silently became every look the check knows), an unknown name in
   an old knob was ignored whenever `looks` was set, and a name given twice ran its cells twice: each one ran more, or
   other, cells than were asked for. Every knob that is set is validated -- the one that wins and the aliases it beats
   alike -- so a bad value is refused before a browser opens; `all` is recognised after trimming; and a name repeated
   runs once. Leaving a knob out is how a check's own default looks are asked for. */
const namesOf = (key, value, all) => {
	const parts = String(value).split(',').map((s) => s.trim());
	if (parts.some((p) => !p)) throw new Error(`--set ${key}= names no look: give ${all.join(', ')}, all, or leave the knob out for this check's own default looks`);
	if (parts.length === 1 && parts[0] === 'all') return all.slice();
	if (parts.includes('all')) throw new Error(`--set ${key}= takes all on its own, not beside other looks`);
	const unknown = parts.filter((name) => !all.includes(name));
	if (unknown.length) throw new Error(`unknown look name ${unknown.join(', ')}; expected one of ${all.join(', ')}, or all`);
	return [...new Set(parts)];
};

// One look filter for kit checks: canonical `--set looks=`, with a check's old name kept as its alias.
export function lookFilter(args = {}, { fallback = [], legacy = [], all = LOOKS } = {}) {
	if (args === null || typeof args !== 'object' || Array.isArray(args)) throw new Error('lookFilter: expected a look arguments object');
	let chosen;
	for (const key of ['looks', ...legacy]) {
		if (args[key] === undefined || args[key] === null) continue;
		const names = namesOf(key, args[key], all);
		if (chosen === undefined) chosen = names;
	}
	return chosen === undefined ? fallback.slice() : chosen;
}
