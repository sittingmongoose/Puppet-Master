import fs from 'node:fs';

const dataUrl = new URL('../KNOWN-PRODUCT-ISSUES.json', import.meta.url);
let cached = null;

export function knownProductIssuesData() {
	if (!cached) cached = JSON.parse(fs.readFileSync(dataUrl, 'utf8'));
	return cached;
}

const deepEqual = (a, b) => {
	if (Object.is(a, b)) return true;
	if (Array.isArray(a) || Array.isArray(b)) {
		return Array.isArray(a) && Array.isArray(b) && a.length === b.length && a.every((x, i) => deepEqual(x, b[i]));
	}
	if (a && b && typeof a === 'object' && typeof b === 'object') {
		const ak = Object.keys(a), bk = Object.keys(b);
		return ak.length === bk.length && ak.every((k) => Object.prototype.hasOwnProperty.call(b, k) && deepEqual(a[k], b[k]));
	}
	return false;
};

// Every recorded path is required and every observed key must belong to one of those paths.
const pathsMatch = (object, paths = []) => {
	if (!object || typeof object !== 'object' || Array.isArray(object) || !paths.length) return false;
	const children = Map.groupBy(paths, ({ path }) => path[0]);
	if (Object.keys(object).length !== children.size) return false;
	return [...children].every(([key, entries]) => {
		if (!Object.hasOwn(object, key)) return false;
		const [leaf] = entries;
		if (leaf.path.length === 1) return entries.length === 1 && deepEqual(object[key], leaf.value);
		return pathsMatch(object[key], entries.map(({ path, value }) => ({ path: path.slice(1), value })));
	});
};

const testMatches = (issue, testName) => {
	if (issue.testPattern) return new RegExp(issue.testPattern).test(testName);
	const want = issue.test == null ? issue.check : `${issue.check} › ${issue.test}`;
	return testName === want;
};

const jsonDetailMatches = (match, detail) => {
	let object;
	try { object = JSON.parse(String(detail ?? '')); }
	catch { return false; }
	return pathsMatch(object, match.paths);
};

const readOffender = (line) => line.match(/^([^\s:]+): "([^"]*)" vs "([^"]*)" \(([^()]*)\)$/);

const namingOffendersMatch = (match, detail) => {
	const lines = String(detail ?? '').split('; ');
	if (lines.length !== match.offenders.length) return false;
	return lines.every((line, i) => {
		const m = readOffender(line);
		if (!m) return false;
		const want = match.offenders[i];
		return m[1] === want.id && m[2] === want.accessibleName && m[3] === want.own && m[4] === want.why;
	});
};

const pixelDiffMatches = (issue, match, rowName, detail) => {
	const row = rowName.match(new RegExp(issue.rowPattern));
	const numbers = String(detail ?? '').match(/^(\d+) px changed > 8 levels \(maxD=(\d+)\); (\{.*\})$/);
	if (!row || !numbers) return false;
	let summary;
	try { summary = JSON.parse(numbers[3]); }
	catch { return false; }
	const got = {
		look: row.groups && row.groups.look,
		surface: row.groups && row.groups.surface,
		changed: Number(row.groups && row.groups.changed),
		maxD: Number(numbers[2]),
	};
	if (got.changed !== Number(numbers[1])) return false;
	const rail = summary && summary["domain-rail"];
	if (!rail || rail.pinVsSettled !== got.changed || rail.maxD !== got.maxD) return false;
	return match.variants.some((variant) =>
		variant.look === got.look && variant.surface === got.surface &&
		Math.abs(variant.changed - got.changed) <= (variant.changedTolerance || 0) &&
		Number.isFinite(variant.maxD) && Math.abs(variant.maxD - got.maxD) <= (variant.maxDTolerance || 0) &&
		Array.isArray(variant.restVsPin) && variant.restVsPin.includes(rail.restVsPin) &&
		pathsMatch(summary, [
			...(variant.detailPaths || []),
			{ path: ['domain-rail'], value: { pinVsSettled: got.changed, maxD: got.maxD, restVsPin: rail.restVsPin } },
		]));
};

const rowGroupsMatch = (issue, match, rowName) => {
	if (!match.rowGroups) return true;
	const row = rowName.match(new RegExp(issue.rowPattern));
	if (!row || !row.groups) return false;
	return Object.entries(match.rowGroups).every(([key, value]) => row.groups[key] === String(value));
};

const matches = (issue, rowName, detail) => {
	const match = issue.match || {};
	if (!rowGroupsMatch(issue, match, rowName)) return false;
	if (match.type === 'json-detail') return jsonDetailMatches(match, detail);
	if (match.type === 'naming-offenders') return namingOffendersMatch(match, detail);
	if (match.type === 'pixel-diff') return pixelDiffMatches(issue, match, rowName, detail);
	return false;
};

export function classifyKnownProductIssue(testName, rowName, detail, data = knownProductIssuesData()) {
	const issue = (data.issues || []).find((x) => testMatches(x, testName) && new RegExp(x.rowPattern).test(rowName));
	if (!issue) return null;
	return {
		status: matches(issue, rowName, detail) ? 'known' : 'new',
		entry: issue.entry,
		expected: issue.expected,
		issue,
	};
}

export function annotateKnownProductIssue(testName, rowName, detail, data) {
	const hit = classifyKnownProductIssue(testName, rowName, detail, data);
	if (!hit) return detail;
	const text = String(detail ?? '');
	if (hit.status === 'known') return `known product issue, real-build list ${hit.entry}: ${text}`;
	// browser-check clips the summary at 500 characters and saves the original detail separately.
	const names = hit.issue.match?.type === 'naming-offenders'
		? text.split('; ').map((line) => {
			const match = readOffender(line);
			return match ? `${match[1]} (${match[3]})` : line.match(/^[^\s:]+(?=: )/)?.[0];
		}).filter(Boolean)
		: [];
	const offenders = names.length ? ` [${names.join(', ')}]` : '';
	return `new failure: numbers differ from the known product issue in real-build list ${hit.entry}${offenders} (expected ${hit.expected}): ${text}`;
}

export function wrapKnownProductIssueRecords(t, data) {
	if (!t || t.__pmKnownProductIssueRecords || typeof t.record !== 'function') return;
	t.__pmKnownProductIssueRecords = true;
	const record = t.record.bind(t);
	t.record = async (name, ok, detail, opts = {}) => record(
		name,
		ok,
		!ok ? annotateKnownProductIssue(t.test && t.test.name, name, detail, data) : detail,
		opts,
	);
}
