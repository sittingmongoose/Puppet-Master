// The state a Settings cell records its rows in is named by the chapter's, workspace's and tab's own ids, never by
// the words the rail draws. This is the lookup's contract on the recorded baseline.
// node tools/settings-app-input-state.selftest.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { test } from 'node:test';
import { APP_INPUT, appInputState } from '../helpers/settings-states.mjs';

const lines = JSON.parse(fs.readFileSync(new URL('../checks/settings-min-text.lines.json', import.meta.url), 'utf8'));

test('the App & Input workspace is named by its chapter and workspace ids', () => {
	assert.equal(appInputState({ [APP_INPUT]: [] }), APP_INPUT);
	assert.equal(appInputState({ 'home': [], [APP_INPUT]: [] }), APP_INPUT, 'after states that are not it');
});

test('the baseline contains cells that each name one App & Input workspace', () => {
	const cells = Object.entries(lines.cells);
	assert.ok(cells.length > 0, 'the text baseline contains no recorded cells');
	for (const [cell, recorded] of cells) {
		const names = Object.keys(recorded).filter((k) => k === APP_INPUT || k.startsWith(APP_INPUT + ' › '));
		assert.equal(names.length, 1, `${cell} names the workspace ${names.length} times: ${names.join(' | ')}`);
		assert.equal(appInputState(recorded), names[0], cell);
	}
});

test('a workspace or tab whose name only looks like it is not the state', () => {
	const base = { 'general › app-inputs': [], 'general › app-input › app-input': [], 'general › keys': [] };
	assert.equal(appInputState(base), '', 'the whole key is the state, never a prefix or a tab under it');
});

test('no App & Input state, or no baseline, is an empty name and never a throw', () => {
	assert.equal(appInputState({}), '');
	assert.equal(appInputState(undefined), '');
	assert.equal(appInputState(null), '');
});
