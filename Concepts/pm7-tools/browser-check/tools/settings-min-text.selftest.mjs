// checks/settings-min-text's line-matrix decision: no browser (PM7KIT-LOOK-KNOB-NAMES, item 3, 2026-12-01).
// node tools/settings-min-text.selftest.mjs
// The decision itself was a command line until this fix -- `!!(t.args.looks || t.args.fitLooks || t.args.widths)` --
// so a run that named all ten looks at the default widths (`--set looks=all`, the full matrix) was treated as a
// narrowed run and skipped every listed retired entry its cells did not record, a typo in a context or a row key
// included: it passed where the same run with no knob fails.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DRAWN_WORDS, VALUE_SHAPES, enteredCounts, fullLineMatrix, LINE_SIZES, retiredControlsOf, retiredRecording, retiredWordsDrawn, tests, unnamedRetiredRows } from '../checks/settings-min-text.check.mjs';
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

const drawnAs = (about = {}) => ({ word: 'Never', settings: [], actions: [], control: true, name: '', where: 'other', tag: 'button', ...about });

test('retired words need a named value or a control with its own entered action', () => {
	const cells = { c: { 'a › b': [['button|Never']], 'a › c': [['button|Never']] } };
	const listed = new Map([['a › b', 'x.gone'], ['a › c', 'y.gone']].map(([state, id]) => [JSON.stringify([state, 'button|Never']), { id }]));
	const words = retiredRecording(cells, new Set(), listed, new Map());
	const faults = (about) => retiredWordsDrawn(words, [drawnAs(about)], new Set(['open-thing', 'pick']));
	assert.deepEqual(retiredWordsDrawn(words, []), []);
	assert.equal(faults({}).length, 1, 'says nothing about what it is');
	assert.deepEqual(faults({ actions: ['open-thing'] }), []);
	assert.match(faults({ actions: ['made-up'] })[0], /action not entered: made-up/);
	assert.deepEqual(faults({ settings: ['z.other'], name: 'z.other', control: false }), []);
	assert.equal(faults({ settings: ['z.other'], name: 'z.other' }).length, 1);
	assert.equal(faults({ actions: ['made-up', 'pick'], name: 'mark' }).length, 1);
	assert.equal(faults({ settings: ['z.nowhere'] }).length, 1, 'a setting the page does not have');
	assert.deepEqual(faults({ name: 'last rotation', control: false }), []);
	assert.equal(faults({ settings: ['x.gone'], name: 'last rotation', control: false }).length, 1, 'the retired control');
	assert.equal(faults({ actions: ['pick'], settings: ['z.other', 'y.gone'] }).length, 1, 'the other row with the same words retires its control too');
});

test('a retired row may name its control by action, and a row naming neither is a wrong entry', () => {
	const cells = { c: { 'm › t': [['button|Never']] } };
	const controls = retiredControlsOf({ actions: { 'button|Never': 'share' } });
	const words = retiredRecording(cells, new Set(['m › t']), new Map(), new Map([['m › t', controls]]));
	const faults = (action) => retiredWordsDrawn(words, [drawnAs({ actions: [action] })], new Set(['share', 'another']));
	assert.equal(faults('share').length, 1, 'the retired action');
	assert.deepEqual(faults('another'), []);
	assert.deepEqual(unnamedRetiredRows(cells.c['m › t'], controls), []);
	assert.deepEqual(unnamedRetiredRows(cells.c['m › t'], retiredControlsOf({})), ['button|Never']);
});

test('every retired word at fault is named', () => {
	const cells = { c: { 'm › t': ['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Tidy up'].map((w) => [`span|${w}`]) } };
	const controls = new Map([['m › t', Object.fromEntries(cells.c['m › t'].map(([row]) => [row, 'x.gone']))]]);
	const words = retiredRecording(cells, new Set(['m › t']), new Map(), controls);
	const hits = [...words.keys()].flatMap((word) => Array.from({ length: 5 }, (_, i) => drawnAs({ word, where: `s${i}`, tag: 'span' })));
	const faults = retiredWordsDrawn(words, hits);
	assert.equal(faults.length, 8);
	assert.ok(faults.some((f) => f.startsWith('"Tidy up"')) && faults[0].includes('and 2 more'), faults.join(' | '));
});

const element = (tag, text, children = [], attributes = {}) => {
	const el = {
		id: '',
		classList: { contains: () => false },
		parentElement: null,
		tagName: tag.toUpperCase(),
		childNodes: text ? [{ nodeType: 3, textContent: text }] : children,
		textContent: text || children.map((c) => c.textContent).join(''),
		getAttribute: (name) => attributes[name] ?? null,
		matches: () => false,
		closest: sel => sel.startsWith('button') && tag === 'button' ? el : null,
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

test('a missing pair builder is a failed check', () => {
	globalThis.window = { PM51: {} };
	try {
		assert.throws(() => VALUE_SHAPES(), /no PM51\.rows row builder/);
	} finally {
		delete globalThis.window;
	}
});

const VALUE = '[data-pm-value]';

test('every name of an element counts, and each hit carries what the element says it is', async () => {
	const panel = element('div', '', [element('button', 'Never', [], { title: 'Tidy up', 'data-setting-id': 'x.here' }), element('button', 'Never', [], { 'data-action': 'pick', 'data-value': 'Never' })]);
	globalThis.document = { querySelectorAll: (sel) => (sel.startsWith('#panel-settings,') ? [panel] : []) };
	globalThis.window = { PM51: { setting: (id) => (id === 'x.here' ? {} : null) } };
	try {
		const hits = await DRAWN_WORDS([['Never', 'Tidy up'], '']);
		assert.deepEqual(hits.map((h) => `${h.word}|${h.control}|${h.settings.join(',')}|${h.actions.join(',')}`), ['Never|true|x.here|', 'Tidy up|true|x.here|', 'Never|true||pick']);
	} finally {
		delete globalThis.document;
		delete globalThis.window;
	}
});

const inValueHalf = (value, name, tag) => {
	const row = element('div', '', [name, value]);
	const descendants = row.querySelectorAll;
	const unrelated = element('span', 'Nested label');
	unrelated.closest = sel => sel === '[data-pm-pair]' ? unrelated : null;
	name.closest = sel => sel === '[data-pm-pair]' ? row : null;
	row.querySelectorAll = sel => sel === '[data-pm-name]' ? [unrelated, name] : descendants(sel);
	const marked = { closest: (sel) => (sel === '[data-pm-pair]' ? row : null) };
	value.closest = (sel) => (sel === 'dd' && tag === 'dd' ? value : sel === VALUE && tag === 'span' ? marked : null);
	name.matches = (sel) => sel === 'dt';
	value.previousElementSibling = name;
	return row;
};

test('the value half of a name and value pair is named by its name, the name half is not', async () => {
	const pair = (name, value) => inValueHalf(element('span', value), element('span', name), 'span');
	const panel = element('div', '', [
		pair('Last rotation', 'Never'),
		pair('Never', 'Yesterday'),
		pair('', 'Never'),
		element('span', 'Never'),
		inValueHalf(element('dd', 'Never'), element('dt', 'Paired'), 'dd'),
	]);
	globalThis.document = { querySelectorAll: (sel) => (sel.startsWith('#panel-settings,') ? [panel] : []) };
	try {
		const hits = await DRAWN_WORDS([['Never'], '']);
		assert.deepEqual(hits.map((h) => h.name), ['last rotation', '', '', '', 'paired']);
	} finally {
		delete globalThis.document;
	}
});

const inside = (el, ancestors) => {
	let at = el;
	for (const up of ancestors) { at.parentElement = up; at = up; }
	return el;
};

test('a home says nothing for a control of its own, and speaks for words that have none', async () => {
	const home = element('div', '', [], { 'data-setting-id': 'x.here' });
	home.matches = () => false;
	const button = element('button', 'Never', [], { 'data-action': 'pick' });
	button.closest = () => button;
	const loose = element('span', 'Never');
	loose.closest = () => null;
	inside(button, [home]);
	inside(loose, [home]);
	const panel = element('div', '', [button, loose]);
	globalThis.document = { querySelectorAll: (sel) => (sel.startsWith('#panel-settings,') ? [panel] : []) };
	globalThis.window = { PM51: { setting: (id) => (id === 'x.here' ? {} : null) } };
	try {
		const hits = await DRAWN_WORDS([['Never'], '']);
		assert.deepEqual(hits.map((h) => `${h.tag}|${h.control}|${h.settings.join(',')}`), ['button|true|', 'span|false|x.here']);
		assert.deepEqual(hits.map(h => h.name), ['', 'x.here']);
		const retired = new Map([['Never', new Set(['x.gone'])]]);
		assert.equal(retiredWordsDrawn(retired, hits).length, 1);
		assert.deepEqual(retiredWordsDrawn(retired, hits, new Set(['pick'])), []);
	} finally {
		delete globalThis.document;
		delete globalThis.window;
	}
});

test('the rows of a retired state give their words too', () => {
	const cells = { c: { 'm › t': [['span|Tidy up']] } };
	const words = retiredRecording(cells, new Set(['m › t']), new Map(), new Map([['m › t', { 'span|Tidy up': 'x.gone' }]]));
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
