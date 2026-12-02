// FKITREAD-20261130-FIX-FIRST (2): settings-min-text found the state that holds the listed retired rows by
// matching two literal names ('General › App & Input' and 'General Appearance, desktop  › App & Input'), which
// are what the rail drew in the widths today's baseline was recorded at. A cell recorded at another width --
// --set widths=, or a re-recorded baseline -- names the same workspace from a different cut of the rail label,
// and every listed entry in that cell then failed as "state not reached" on a correct page.
//
// This is the lookup's contract on the recorded baseline and on the other cuts a width can produce.
//
// PM7KIT-SETTINGS-RAIL-LABEL-SELFTEST (3, 2026-11-30): the first test used to pin the exact set of two names the
// committed baseline holds, so a baseline re-recorded at another width -- a third valid cut of the rail label --
// failed a helper that accepts it. The two spellings stay here as examples, spelled out; what the recorded
// baseline must contain cells and each cell must name its App & Input workspace exactly once, whatever its label
// was cut to. Resolve each name from its full cell.
// node tools/settings-app-input-state.selftest.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { test } from 'node:test';
import { APP_INPUT, appInputState } from '../helpers/settings-states.mjs';

const lines = JSON.parse(fs.readFileSync(new URL('../checks/settings-min-text.lines.json', import.meta.url), 'utf8'));

test('the historical spellings resolve, kept as examples', () => {
	// the two cuts the committed baseline happens to hold: not the set a rerecorded one must copy
	const examples = ['General Appearance, desktop  › App & Input', 'General › App & Input'];
	for (const name of examples) assert.equal(appInputState({ [name]: [] }), name);
	assert.equal(appInputState({ [examples[0]]: [], [examples[1]]: [] }), examples[0], 'the first key in insertion order, as the lookup reads it');
});

test('the baseline contains cells that each name one App & Input workspace', () => {
	const cells = Object.entries(lines.cells);
	assert.ok(cells.length > 0, 'the text baseline contains no recorded cells');
	for (const [cell, recorded] of cells) {
		const names = Object.keys(recorded).filter((k) => k.endsWith(APP_INPUT));
		assert.equal(names.length, 1, `${cell} names the workspace ${names.length} times: ${names.join(' | ')}`);
		assert.equal(appInputState(recorded), names[0], cell);
	}
});

test('a cut the committed baseline does not hold resolves too, not only the two names it happens to hold', () => {
	// what the same workspace is named from another width's rail label (the label is cut to 28 characters)
	const other = 'General Appearance  › App & Input';
	assert.equal(appInputState({ [other]: [] }), other);
	assert.equal(appInputState({ 'home': [], [other]: [] }), other, 'after states that are not it');
});

test('a workspace whose name only looks like it is not the state', () => {
	const base = { 'General › App & Inputs': [], 'General › App & Input 2': [], 'General › Keys': [] };
	assert.equal(appInputState(base), '', 'the suffix is the workspace tab\'s words, not a prefix of them');
});

test('no App & Input state, or no baseline, is an empty name and never a throw', () => {
	assert.equal(appInputState({}), '');
	assert.equal(appInputState(undefined), '');
	assert.equal(appInputState(null), '');
});
