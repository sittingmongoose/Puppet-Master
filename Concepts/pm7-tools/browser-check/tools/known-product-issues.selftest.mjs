import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { annotateKnownProductIssue, classifyKnownProductIssue, knownProductIssuesData, wrapKnownProductIssueRecords } from '../helpers/known-product-issues.mjs';
import { renderKnownProductIssuesMarkdown } from './known-product-issues-md.mjs';

const data = knownProductIssuesData();
const sw01Test = 'chat-sweep › SW01 first click in short window';
const sw01Row = 'SW01 leaves a Theme row that already holds Basic Dark unmarked in this project';
const sw01Detail = JSON.stringify({
	before: { theme: 'Basic Dark', mode: 'Auto', changed: [true, true] },
	changed: [true, false],
	writes: ['general.visual.theme-mode'],
});
const modelsTest = 'settings-base-words › FO-134 controls are named by their row (normal)';
const modelsRow = 'Models: 42 exposed controls have a row or purpose name';
const modelsDetail = 'ai.models.temperature: "Set a number" vs "Randomness" (generic name); ai.models.top-p: "Set a number" vs "Word-choice focus" (generic name); ai.models.max-output-tokens: "Set a number" vs "Longest answer" (generic name); ai.models.max-payload-size: "Set a number" vs "Largest request" (generic name)';
const glassTest = 'glass-pin-steady';
const glassRow = (look, surface, changed) => `${look} ${surface} wheel-rail: pixels behind left panels stay steady during wheel pin (${changed} px <= 20)`;
const glassDetail = (changed, maxD, rest) => `${changed} px changed > 8 levels (maxD=${maxD}); {"files-panel":{"pinVsSettled":0,"maxD":0,"restVsPin":0},"domain-rail":{"pinVsSettled":${changed},"maxD":${maxD},"restVsPin":${rest}}}`;
const namingData = {
	issues: [{
		entry: 'TEST-NAMING',
		check: 'settings-base-words',
		testPattern: '^settings-base-words › FO-134 controls are named by their row \\((?:normal|sandbox)\\)$',
		rowLabel: 'Models naming (every exposed value control)',
		rowPattern: '^Models: (?<controls>\\d+) exposed controls have a row or purpose name$',
		expected: 'test fixture: four buttons named "Set a number"',
		match: {
			type: 'naming-offenders',
			rowGroups: { controls: 42 },
			offenders: [
				{ id: 'ai.models.temperature', accessibleName: 'Set a number', own: 'Randomness', why: 'generic name' },
				{ id: 'ai.models.top-p', accessibleName: 'Set a number', own: 'Word-choice focus', why: 'generic name' },
				{ id: 'ai.models.max-output-tokens', accessibleName: 'Set a number', own: 'Longest answer', why: 'generic name' },
				{ id: 'ai.models.max-payload-size', accessibleName: 'Set a number', own: 'Largest request', why: 'generic name' },
			],
		},
	}],
};

test('the machine-readable list is the one the Markdown uses', () => {
	const md = fs.readFileSync(new URL('../KNOWN-PRODUCT-ISSUES.md', import.meta.url), 'utf8');
	assert.equal(md, renderKnownProductIssuesMarkdown(data));
	assert.equal(new Set(data.issues.map((x) => x.entry)).size, data.issues.length);
	for (const issue of data.issues) {
		assert.ok(issue.entry && issue.check && issue.rowPattern && issue.expected && issue.match);
		assert.ok(['json-detail', 'naming-offenders', 'pixel-diff'].includes(issue.match.type));
	}
});

test('the stock SW01 detail is known, and changed edit flags are new', () => {
	assert.equal(classifyKnownProductIssue(sw01Test, sw01Row, sw01Detail).status, 'known');
	const annotated = annotateKnownProductIssue(sw01Test, sw01Row, sw01Detail);
	assert.ok(annotated.startsWith('known product issue, real-build list RB-TL-1: '));
	const changed = JSON.stringify({ before: { theme: 'Basic Dark', mode: 'Auto', changed: [true, true] }, changed: [true, true], writes: ['general.visual.theme-mode'] });
	assert.equal(classifyKnownProductIssue(sw01Test, sw01Row, changed).status, 'new');
	assert.ok(annotateKnownProductIssue(sw01Test, sw01Row, changed).startsWith('new failure: numbers differ from the known product issue in real-build list RB-TL-1'));
});

test('a naming-offenders entry knows its four rows on either surface, and a changed name or count is new', () => {
	for (const surface of ['normal', 'sandbox']) {
		const testName = `settings-base-words › FO-134 controls are named by their row (${surface})`;
		assert.equal(classifyKnownProductIssue(testName, modelsRow, modelsDetail, namingData).status, 'known');
	}
	const changedName = modelsDetail.replace('vs "Randomness"', 'vs "Randomness control"');
	assert.equal(classifyKnownProductIssue(modelsTest, modelsRow, changedName, namingData).status, 'new');
	assert.equal(classifyKnownProductIssue(modelsTest, modelsRow.replace('42', '43'), modelsDetail, namingData).status, 'new');
});

test('the stock glass rail numbers are known only in their recorded surface and look', () => {
	assert.equal(classifyKnownProductIssue(glassTest, glassRow('glass-dark', 'normal', 6189), glassDetail(6189, 185, 58160)).status, 'known');
	assert.equal(classifyKnownProductIssue(glassTest, glassRow('glass-dark', 'sandbox', 6189), glassDetail(6189, 185, 58160)).status, 'known');
	assert.equal(classifyKnownProductIssue(glassTest, glassRow('glass-light', 'sandbox', 1701), glassDetail(1701, 237, 53684)).status, 'known');
	assert.equal(classifyKnownProductIssue(glassTest, glassRow('glass-dark', 'normal', 6236), glassDetail(6236, 180, 51531)).status, 'known');
	assert.equal(classifyKnownProductIssue(glassTest, glassRow('glass-dark', 'normal', 6400), glassDetail(6400, 185, 58160)).status, 'new');
	assert.equal(classifyKnownProductIssue(glassTest, glassRow('glass-light', 'normal', 1701), glassDetail(1701, 237, 53684)).status, 'new');
	assert.equal(classifyKnownProductIssue(glassTest, glassRow('glass-dark', 'normal', 6189), glassDetail(6189, 200, 58160)).status, 'new');
});

test('an unrelated failure is untouched and annotation never turns a failure into a pass', async () => {
	const unrelated = 'some other failure detail';
	assert.equal(annotateKnownProductIssue(sw01Test, 'another row', unrelated), unrelated);
	const calls = [];
	const t = {
		test: { name: sw01Test },
		record: async (name, ok, detail, opts) => { calls.push({ name, ok, detail, opts }); return !!ok; },
	};
	wrapKnownProductIssueRecords(t);
	assert.equal(await t.record(sw01Row, false, sw01Detail), false);
	assert.equal(calls[0].ok, false);
	assert.ok(calls[0].detail.startsWith('known product issue, real-build list RB-TL-1: '));
	assert.equal(await t.record(sw01Row, true, sw01Detail), true);
	assert.equal(calls[1].detail, sw01Detail);
});

test('a Glass variant without a numeric maxD cannot classify a failure as known', () => {
	const incomplete = structuredClone(data);
	const variants = incomplete.issues.find((issue) => issue.entry === 'RB-TL-3').match.variants;
	delete variants[0].maxD;
	const row = glassRow('glass-dark', 'normal', 6189);
	const detail = glassDetail(6189, 185, 58160);
	assert.equal(classifyKnownProductIssue(glassTest, row, detail, incomplete).status, 'new');
	variants[0].maxD = '185';
	assert.equal(classifyKnownProductIssue(glassTest, row, detail, incomplete).status, 'new');
});

test('unexpected detail keys and unrecorded rest-vs-pin counts classify as new', () => {
	const sw01 = JSON.parse(sw01Detail);
	for (const detail of [{ ...sw01, extra: true }, { ...sw01, before: { ...sw01.before, extra: true } }]) {
		assert.equal(classifyKnownProductIssue(sw01Test, sw01Row, JSON.stringify(detail)).status, 'new');
	}
	const row = glassRow('glass-dark', 'normal', 6189);
	const detail = glassDetail(6189, 185, 58160);
	for (const changed of [
		detail.replace('{"files-panel"', '{"extra":true,"files-panel"'),
		detail.replace('"files-panel":{', '"files-panel":{"extra":true,'),
		detail.replace('"domain-rail":{', '"domain-rail":{"extra":true,'),
		detail.replace('"restVsPin":0', '"restVsPin":1'),
		detail.replace('"restVsPin":58160', '"restVsPin":58161'),
		detail.replace(',"restVsPin":58160', ''),
	]) {
		assert.equal(classifyKnownProductIssue(glassTest, row, changed).status, 'new', changed);
	}
});

test('a new Models failure puts all four offender names before the 500-character summary clip', () => {
	const changed = modelsDetail.replace('vs "Randomness"', 'vs "Randomness control"');
	const detail = annotateKnownProductIssue(modelsTest, modelsRow, changed, namingData);
	const summary = detail.replace(/\s+/g, ' ').trim().slice(0, 499);
	assert.ok(summary.startsWith('new failure:'));
	assert.match(summary, /ai\.models\.max-payload-size.*Largest request/);
	assert.ok(detail.length > 500, 'browser-check saves the full detail alongside the summary');
	assert.ok(detail.endsWith(changed), 'the detail file keeps every original offender and reason');
});
