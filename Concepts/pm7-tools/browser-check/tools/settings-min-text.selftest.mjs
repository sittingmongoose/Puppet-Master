// checks/settings-min-text's line-matrix decision: no browser (PM7KIT-LOOK-KNOB-NAMES, item 3, 2026-12-01).
// node tools/settings-min-text.selftest.mjs
// The decision itself was a command line until this fix -- `!!(t.args.looks || t.args.fitLooks || t.args.widths)` --
// so a run that named all ten looks at the default widths (`--set looks=all`, the full matrix) was treated as a
// narrowed run and skipped every listed retired entry its cells did not record, a typo in a context or a row key
// included: it passed where the same run with no knob fails.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DRAWN_WORDS, enteredCounts, fullLineMatrix, LINE_SIZES, retiredRecording, retiredWordsDrawn, tests } from '../checks/settings-min-text.check.mjs';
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

test('the places a retired word is drawn and the places entered are the same list', () => {
	const cells = { c: { 'a › b': [['button|Never']], other: [['button|Never']] } };
	const listed = (elsewhere) => new Map([[JSON.stringify(['a › b', 'button|Never']), { id: 'x.gone', elsewhere }]]);
	const hit = (setting, where, tag = 'button') => ({ word: 'Never', setting, where, tag });
	const place = (setting, state, tag = 'button') => ({ state, setting, tag });
	const faults = (elsewhere, hits) => retiredWordsDrawn(retiredRecording(cells, new Set(), listed(elsewhere), new Map()), hits);
	assert.deepEqual(faults(undefined, []), []);
	assert.equal(faults(undefined, [hit('', 'other')]).length, 1, 'drawn and nothing entered');
	const rightly = [place('', 'other'), place('y.other', 'other')];
	const both = [hit('', 'other'), hit('y.other', 'other')];
	assert.deepEqual(faults(rightly, both), []);
	assert.equal(faults(rightly, [...both, hit('', 'a › b')]).length, 1, 'an unmarked place entered excuses no other unmarked place');
	assert.equal(faults(rightly, [...both, hit('y.other', 'third')]).length, 1, 'the same setting in another state');
	assert.equal(faults(rightly, [...both, hit('y.other', 'other', 'option')]).length, 1, 'another kind of element');
	assert.equal(faults(rightly, [...both, hit('', 'other')]).length, 1, 'drawn twice, entered once');
	assert.equal(faults(rightly, [hit('y.other', 'other')]).length, 1, 'entered and not drawn');
});

test('every retired word at fault is named', () => {
	const cells = { c: { 'm › t': ['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Tidy up'].map((w) => [`span|${w}`]) } };
	const words = retiredRecording(cells, new Set(['m › t']), new Map(), new Map());
	const hits = [...words.keys()].flatMap((word) => Array.from({ length: 5 }, (_, i) => ({ word, setting: '', where: `s${i}`, tag: 'span' })));
	const faults = retiredWordsDrawn(words, hits);
	assert.equal(faults.length, 8);
	assert.ok(faults.some((f) => f.startsWith('"Tidy up"')) && faults[0].includes('and 2 more'), faults.join(' | '));
});

const element = (tag, text, children = []) => {
	const el = {
		tagName: tag.toUpperCase(),
		childNodes: text ? [{ nodeType: 3, textContent: text }] : children,
		textContent: text || children.map((c) => c.textContent).join(''),
		getAttribute: () => null,
		matches: () => false,
		closest: () => null,
		contains: (other) => other === el || children.some((c) => c.contains(other)),
		querySelectorAll: () => children.flatMap((c) => [c, ...c.querySelectorAll('*')]),
	};
	return el;
};

test('retired words are read without regard to capitals or soft hyphens', async () => {
	const panel = element('div', '', [element('button', 'TIDY UP MEMORIES'), element('span', 'Ne\u00adver'), element('span', 'Nevermore')]);
	globalThis.document = { querySelectorAll: (sel) => (sel.startsWith('#panel-settings,') ? [panel] : []) };
	try {
		const hits = await DRAWN_WORDS([['Tidy up memories', 'Never'], '']);
		assert.deepEqual(hits.map((h) => `${h.tag} ${h.word}`), ['button Tidy up memories', 'span Never']);
	} finally {
		delete globalThis.document;
	}
});

test('the rows of a retired state give their words too', () => {
	const cells = { c: { 'm › t': [['span|Tidy up']] } };
	const words = retiredRecording(cells, new Set(['m › t']), new Map(), new Map());
	assert.deepEqual([...words.keys()], ['Tidy up']);
});

test('an entered line count is owed by every look and size its entry names, in one of its states', () => {
	const entry = { row: 'span|Kept', lines: 2, states: ['a', 'b'], looks: ['basic-dark', 'retro-dark'], sizes: ['740x900'] };
	const drawn = (state) => JSON.stringify(['span|Kept', 2, state, 'basic-dark', '740x900']);
	const reached = new Set([drawn('b')]);
	const both = enteredCounts([entry], reached, ['basic-dark', 'retro-dark'], [[740, 900]]);
	assert.equal(both.named, 2);
	assert.equal(both.unreached.length, 1, 'the second look never reached it');
	assert.deepEqual(enteredCounts([entry], reached, ['basic-dark'], [[740, 900]]), { named: 1, unreached: [] });
	assert.equal(enteredCounts([entry], reached, ['basic-dark'], [[860, 900]]).named, 0);
	const one = { ...entry, states: ['a'], looks: ['basic-dark'] };
	const two = [one, { ...one, states: ['c'] }];
	assert.equal(enteredCounts(two, new Set([drawn('a')]), ['basic-dark'], [[740, 900]]).unreached.length, 1, 'the other state is never drawn');
	assert.deepEqual(enteredCounts(two, new Set([drawn('a'), drawn('c')]), ['basic-dark'], [[740, 900]]).unreached, []);
});

test('the size check validates the fitLooks alias before opening Settings', async () => {
	const t = {
		args: { only: 'size', fitLooks: 'nope' },
		app: { surfaces: () => ['normal'], open: () => assert.fail('opened Settings with a bad fitLooks') },
		viewport() {},
	};
	await assert.rejects(() => tests['FO-159 Settings text is 11 px or more (normal)'](t), /unknown look name nope/);
});
