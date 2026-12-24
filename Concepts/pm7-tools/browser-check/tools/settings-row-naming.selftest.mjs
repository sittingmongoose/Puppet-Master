// FO-134's naming rule: a control named by its row still passes, and so does a purpose-named control inside a labelled
// editor — while an empty name, a generic one ("Select", "Choose…") and another row's label still fail.
// The rows below are what the stock page states (read from Providers › Models at 1920, PM7 build) and the shapes the
// PM7 lead ruled on (BASEWORDS-COMPOSITE, PM7KIT-681-PURPOSE-NAMED-PICKER).
import test from 'node:test';
import assert from 'node:assert/strict';
import { namingVerdict, isPurposeName, isListForm, modelPickerLabel } from '../helpers/settings-row-naming.mjs';

const OTHER = ['Theme', 'Everyday model', 'Service tried first', 'Randomness', 'Service and model'];

test('a control named by its row passes (the original FO-134 rule)', () => {
	for (const own of ['Theme', 'Everyday model', 'Say when a different model answered', 'Gemini cache lifetime'])
		assert.equal(namingVerdict({ id: 'x', own, named: own, group: '', nested: '', names: [own] }, OTHER).ok, true, own);
});

test('a control named by its own visible words and then its row passes', () => {
	const base = { id: 'x', own: 'Randomness', visible: 'Set a number', group: '', nested: '' };
	const named = 'Set a number: Randomness';
	const v = namingVerdict({ ...base, named, names: [named] }, OTHER);
	assert.equal(v.ok, true, v.why);
	assert.equal(v.why, 'its own words and its row');
	const otherRow = namingVerdict({ ...base, named: 'Set a number: Theme', names: ['Set a number: Theme'] }, OTHER);
	assert.equal(otherRow.ok, false, 'another row label fails');
	const withoutRow = namingVerdict({ ...base, named: 'Set a number', names: ['Set a number'] }, OTHER);
	assert.equal(withoutRow.ok, false, 'the visible words without the row label fail');
	assert.equal(withoutRow.why, 'generic name');
	for (const wrong of ['Set a number now: Randomness', 'Set a value: Randomness', 'Use automatic: Randomness']) {
		assert.equal(namingVerdict({ ...base, named: wrong, names: [wrong] }, OTHER).ok, false, `${wrong} fails`);
	}
	const theme = { id: 'x', own: 'Corner roundness', visible: "Use the theme's", group: '', nested: '' };
	const themeNamed = "Use the theme's: Corner roundness";
	assert.equal(namingVerdict({ ...theme, named: themeNamed, names: [themeNamed] }, OTHER).ok, true);
});

test('a list button that says its count after the name passes', () => {
	const v = namingVerdict({ own: 'Extra options for a service', named: 'Extra options for a service: No entries yet. Edit', group: '', nested: '', names: [] }, OTHER);
	assert.equal(v.ok, true, v.why);
	assert.equal(isListForm('Extra options for a service: No entries yet. Edit', 'Extra options for a service'), true);
	assert.equal(isListForm('Extra options for a service: two entries', 'Extra options for a service'), false);
});

test('the composite Model nicknames editor passes: its group carries the row label, its controls say what they do', () => {
	const names = ['Model the new nickname means', 'New nickname', 'Model for “fast”', 'Remove “fast”'];
	for (const named of names) {
		const v = namingVerdict({ id: 'setting-ai.models.model-alias', own: 'Model nicknames', named, group: 'Model nicknames', nested: '', names }, OTHER);
		assert.equal(v.ok, true, `${named}: ${v.why}`);
		assert.match(v.why, /purpose-named inside its group “Model nicknames”/);
	}
});

test('PM7KIT-NICKNAME-COLON-DUPES: two distinct colon nicknames stay whole and pass; two identical ones still fail', () => {
	const one = modelPickerLabel('Model for “proof: one”: Claude Sonnet 4.6, Model default', 'Model for “proof: one”');
	const two = modelPickerLabel('Model for “proof: two”: Claude Sonnet 4.6, Model default', 'Model for “proof: two”');
	assert.equal(one, 'Model for “proof: one”');
	assert.equal(two, 'Model for “proof: two”');
	assert.notEqual(one, two);
	const base = { id: 'setting-ai.models.model-alias', own: 'Model nicknames', group: 'Model nicknames', nested: '' };
	const distinct = ['Model the new nickname means', 'New nickname', one, two];
	for (const named of [one, two]) {
		const v = namingVerdict({ ...base, named, names: distinct }, OTHER);
		assert.equal(v.ok, true, `${named}: ${v.why}`);
	}
	const duplicated = ['Model the new nickname means', 'New nickname', one, one];
	const dupe = namingVerdict({ ...base, named: one, names: duplicated }, OTHER);
	assert.equal(dupe.ok, false, 'two identical colon nicknames are still duplicates');
	assert.match(dupe.why, /more than one control/);
});

test('a picker inside a labelled field passes even when neither the row nor the field label is on it', () => {
	const v = namingVerdict({ own: 'If the model fails', named: 'Add a backup model', group: '', nested: 'Service and model', names: ['Add a backup model'] }, OTHER);
	assert.equal(v.ok, true, v.why);
	assert.match(v.why, /purpose-named inside its field “Service and model”/);
});

test('an action slot can have its own exact name', () => {
	const add = { own: 'Model nicknames', group: 'Model nicknames', actionName: 'Add' };
	assert.equal(namingVerdict({ ...add, named: 'Add' }, OTHER).ok, true);
	assert.equal(namingVerdict({ ...add, named: 'Set a number' }, OTHER).why, 'generic name');
	assert.equal(namingVerdict({ own: 'Randomness', named: 'Set a number' }, OTHER).why, 'generic name');
});

test('an empty name fails', () => {
	for (const nested of ['', 'Service and model'])
		for (const group of ['', 'Model nicknames']) {
			const v = namingVerdict({ own: 'Model nicknames', named: '', group, nested, names: [''] }, OTHER);
			assert.equal(v.ok, false, `${group}/${nested}`);
			assert.equal(v.why, 'empty name');
		}
});

test('a generic name fails: "Select", "Choose…", and the kind of control', () => {
	for (const named of ['Select', 'Select…', 'Choose', 'Choose…', 'Choose a model…', 'Edit', 'Add', 'Dropdown', '  '])
		for (const nested of ['', 'Service and model']) {
			const v = namingVerdict({ own: 'Model nicknames', named, group: 'Model nicknames', nested, names: [named] }, OTHER);
			assert.equal(v.ok, false, `"${named}" must not pass`);
			assert.ok(['empty name', 'generic name'].includes(v.why), `${named}: ${v.why}`);
		}
});

test("another row's label fails, editor or not", () => {
	for (const named of ['Theme', 'Everyday model', 'Service and model']) {
		const inEditor = namingVerdict({ own: 'Model nicknames', named, group: 'Model nicknames', nested: '', names: [named] }, OTHER);
		assert.equal(inEditor.ok, false, `${named} in a composite editor`);
		assert.equal(inEditor.why, 'names a different row');
		const plain = namingVerdict({ own: 'Gemini cache lifetime', named, group: '', nested: '', names: [named] }, OTHER);
		assert.equal(plain.ok, false, named);
	}
});

test("a purpose name on a plain row still fails: only a labelled editor may name its controls for what they do", () => {
	const v = namingVerdict({ own: 'Theme', named: 'Appearance colors', group: '', nested: '', names: ['Appearance colors'] }, OTHER);
	assert.equal(v.ok, false);
	assert.equal(v.why, 'not named by its row');
});

test('the same purpose name twice in one row fails', () => {
	const v = namingVerdict({ own: 'Model nicknames', named: 'Model for “fast”', group: 'Model nicknames', nested: '', names: ['Model for “fast”', 'Model for “fast”'] }, OTHER);
	assert.equal(v.ok, false);
	assert.match(v.why, /more than one control/);
});

test('isPurposeName: names a purpose, never the inventory’s own label or a generic word', () => {
	assert.equal(isPurposeName('Model the new nickname means', 'Model nicknames', OTHER), true);
	assert.equal(isPurposeName('Model nicknames', 'Model nicknames', OTHER), false, 'its own row label');
	assert.equal(isPurposeName('Choose…', 'Model nicknames', OTHER), false);
	assert.equal(isPurposeName('Everyday model', 'Model nicknames', OTHER), false, "another row's label");
	assert.equal(isPurposeName('  ', 'Model nicknames', OTHER), false);
});

test('a row that states no label is not judged', () => {
	assert.equal(namingVerdict({ id: 'x', own: '', named: 'anything', group: '', nested: '', names: [] }, OTHER).ok, true);
});
