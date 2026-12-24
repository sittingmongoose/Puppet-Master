// checks/settings-min-text's line-matrix decision: no browser (PM7KIT-LOOK-KNOB-NAMES, item 3, 2026-12-01).
// node tools/settings-min-text.selftest.mjs
// The decision itself was a command line until this fix -- `!!(t.args.looks || t.args.fitLooks || t.args.widths)` --
// so a run that named all ten looks at the default widths (`--set looks=all`, the full matrix) was treated as a
// narrowed run and skipped every listed retired entry its cells did not record, a typo in a context or a row key
// included: it passed where the same run with no knob fails.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { enteredCounts, fullLineMatrix, LINE_SIZES, retiredRecording, retiredWordsDrawn, tests } from '../checks/settings-min-text.check.mjs';
import { LOOKS } from '../browser-check.config.mjs';
import { lookFilter } from '../helpers/look-filter.mjs';

test('the full matrix is all ten looks at all four line sizes, however it was asked for', () => {
	assert.equal(LOOKS.length, 10, 'the line matrix covers the ten looks of the config');
	assert.equal(fullLineMatrix(LOOKS, LINE_SIZES), true, 'a run with no knob compares the full matrix');
	// the review's B3: `--set looks=all` resolves to the same ten looks at the same default sizes
	assert.deepEqual(lookFilter({ looks: 'all' }), LOOKS);
	assert.equal(fullLineMatrix(lookFilter({ looks: 'all' }), LINE_SIZES), true, '--set looks=all at the default widths is the full matrix');
	assert.equal(fullLineMatrix([...LOOKS].reverse(), [...LINE_SIZES].reverse()), true, 'the order it was asked in does not matter');
});

test('a narrowed run is one that compares fewer looks or sizes than the matrix has', () => {
	assert.equal(fullLineMatrix(LOOKS, [[860, 900]]), false, '--set widths= for one size');
	assert.equal(fullLineMatrix(LOOKS, LINE_SIZES.slice(0, 3)), false);
	assert.equal(fullLineMatrix(['basic-dark'], LINE_SIZES), false, '--set looks= for one look');
	assert.equal(fullLineMatrix(LOOKS.slice(0, 9), LINE_SIZES), false);
	// four sizes, but one of them is not one of the four the baseline records: not the matrix either
	assert.equal(fullLineMatrix(LOOKS, [[1000, 900], ...LINE_SIZES.slice(1)]), false);
});

test('the retired-entry judgment reads the matrix, not the knobs that were typed', () => {
	const src = readFileSync(new URL('../checks/settings-min-text.check.mjs', import.meta.url), 'utf8');
	assert.doesNotMatch(src, /narrowed = !!\(/, 'the judgment is decided from the command line again');
	assert.doesNotMatch(src, /t\.args\.fitLooks \|\|/, 'nor from an alias');
	assert.match(src, /const heldHere = fullLineMatrix\(looks, sizes\) \?/);
});

test('a retired row is proven gone by its recorded words, wherever and however they are drawn', () => {
	const cells = { c: { 'a › b': [['button|Never']], 'other': [['button|Never']] } };
	const listed = (elsewhere) => new Map([[JSON.stringify(['a › b', 'button|Never']), { id: 'x.gone', elsewhere }]]);
	const hit = (setting, where) => ({ word: 'Never', setting, where, tag: 'button' });
	const judge = (elsewhere, hits) => retiredWordsDrawn(retiredRecording(cells, new Set(), listed(elsewhere), new Map()), hits, cells);
	assert.deepEqual(judge(undefined, []), []);
	assert.equal(judge(undefined, [hit('', 'other')]).length, 1, 'drawn without a setting mark');
	assert.equal(judge(undefined, [hit('y.other', 'other')]).length, 1, 'drawn as a setting the entry does not name');
	assert.deepEqual(judge([{ setting: 'y.other', recordedIn: 'other' }], [hit('y.other', 'other')]), []);
	assert.equal(judge([{ setting: 'y.other', recordedIn: 'other' }], [hit('y.other', 'other'), hit('z', 'other')]).length, 1, 'any further place');
	assert.equal(judge([{ setting: 'y.other', recordedIn: 'other' }], []).length, 1, 'the named setting draws nothing');
	assert.equal(judge([{ setting: 'y.other', recordedIn: 'nowhere' }], [hit('y.other', 'nowhere')]).length, 1, 'not in the recording');
	assert.equal(judge([{ setting: 'y.other' }], [hit('y.other', 'other')]).length, 1, 'neither recording nor commit');
	assert.deepEqual(judge([{ setting: 'y.other', commit: 'abc' }], [hit('y.other', 'other')]), []);
});

test('the rows of a retired state give their words too', () => {
	const cells = { c: { 'm › t': [['span|Tidy up']] } };
	const words = retiredRecording(cells, new Set(['m › t']), new Map(), new Map());
	assert.deepEqual([...words.keys()], ['Tidy up']);
});

test('an entered line count is owed by every look and size its entry names', () => {
	const entry = { row: 'span|Kept', lines: 2, looks: ['basic-dark', 'retro-dark'], sizes: ['740x900'] };
	const reached = new Set([JSON.stringify(['span|Kept', 2, 'basic-dark', '740x900'])]);
	const both = enteredCounts([entry], reached, ['basic-dark', 'retro-dark'], [[740, 900]]);
	assert.equal(both.named, 2);
	assert.equal(both.unreached.length, 1, 'the second look never reached it');
	assert.deepEqual(enteredCounts([entry], reached, ['basic-dark'], [[740, 900]]), { named: 1, unreached: [] });
	assert.equal(enteredCounts([entry], reached, ['basic-dark'], [[860, 900]]).named, 0);
});

test('the size check validates the fitLooks alias before opening Settings', async () => {
	const t = {
		args: { only: 'size', fitLooks: 'nope' },
		app: { surfaces: () => ['normal'], open: () => assert.fail('opened Settings with a bad fitLooks') },
		viewport() {},
	};
	await assert.rejects(() => tests['FO-159 Settings text is 11 px or more (normal)'](t), /unknown look name nope/);
});
