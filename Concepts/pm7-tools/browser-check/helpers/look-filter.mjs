import { LOOKS } from '../browser-check.config.mjs';

const splitLooks = (value) => String(value ?? '').split(',').map((s) => s.trim()).filter(Boolean);

// One look filter for kit checks: canonical `--set looks=`, with a check's old name kept as its alias.
export function lookFilter(args = {}, { fallback = [], legacy = [], all = LOOKS } = {}) {
	let raw = args.looks;
	for (const key of legacy) {
		if ((raw === undefined || raw === null || raw === '') && args[key] !== undefined && args[key] !== null && args[key] !== '') raw = args[key];
	}
	if (raw === undefined || raw === null || raw === '') return fallback.slice();
	if (String(raw) === 'all') return all.slice();
	const names = splitLooks(raw);
	if (!names.length) return fallback.slice();
	const unknown = names.filter((name) => !all.includes(name));
	if (unknown.length) throw new Error(`unknown look name ${unknown.join(', ')}; expected one of ${all.join(', ')}, or all`);
	return names;
}
