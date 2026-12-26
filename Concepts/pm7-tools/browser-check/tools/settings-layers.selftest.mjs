import { runInNewContext } from 'node:vm';
import { walkOpeners } from '../helpers/settings-openers.mjs';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import assert from 'node:assert/strict';

const remaining = [
	['../../../../chat-assistant-concepts/5.6 Pro/pm7-port/js/00-host.js', 6, 1, 0],
	['pm6-js-bottom.js', 1, 0, 3],
	['pm6-js-chat.js', 3, 0, 14],
	['pm6-js-cozy-shelves.js', 7, 0, 6],
	['pm6-js-dashboard.js', 2, 1, 9],
	['pm6-js-orchestrator.js', 2, 0, 2],
	['pm6-js-wizard.js', 1, 0, 1],
	['projects/split.js', 4, 2, 0],
	['pm7-t23-shell-adjustments.js', 3, 0, 13],
];

for (const [script, escape, tab, global] of remaining) {
	test(script + ' cannot add another page-local dismissal path', () => {
		const source = readFileSync(new URL('../../../onboarding/opus-5.5/base/script/' + script, import.meta.url), 'utf8');
		for (const [pattern, limit] of [
			[/\bEscape\b/g, escape],
			[/\bTab\b/g, tab],
			[/(?:window|document|body)\s*\.\s*addEventListener\(\s*['"](?:pointerdown|mousedown|click|keydown)['"]/g, global],
		]) {
			const lines = [...source.matchAll(pattern)].map(match => source.slice(0, match.index).split('\n').length);
			assert.ok(lines.length <= limit, script + ' ' + pattern + ' increased from ' + limit + ' to ' + lines.length + ' at ' + lines);
		}
	});
}

const fakeFrame = window => ({
	evaluate: (fn, arg) => runInNewContext('(' + fn + ')(arg)', { window, arg, requestAnimationFrame: cb => cb() }),
	waitForFunction: async fn => assert.ok(runInNewContext('(' + fn + ')()', { document: { querySelector: () => null } })),
});

test('the opener walk restores a changed catalog before trying a sibling and checks both close paths', async () => {
	let root, revision = 0;
	const catalog = new Set(['first', 'second']);
	const exercised = [];
	const openers = {
		state: () => ({ root, settings: true, layers: root ? 1 : 0 }),
		revision: () => revision,
		reset() { catalog.add('second'); revision++; },
		list: () => !root ? ['open'] : root === 'catalog' ? [...catalog] : ['save', 'show'],
		press(page, nested, key) {
			if (!this.list().includes(key)) return false;
			if (!nested) root = 'catalog';
			else if (root === 'catalog') root = key;
			else {
				exercised.push(root + ' ' + key);
				if (key === 'save') {
					catalog.delete('second');
					revision++;
					root = null;
				}
			}
			return true;
		}
	};
	const window = { settingsOpeners: openers, trackPress: () => [] };
	const frame = fakeFrame(window);
	const t = { log() {}, page: { keyboard: { press(key) { assert.equal(key, 'Escape'); root = null; } } } };
	const report = await walkOpeners(t, frame, { shell: true }, () => []);
	assert.deepEqual(report.faults, []);
	assert.deepEqual(exercised, ['first save', 'first show', 'second save', 'second show']);
	assert.equal(catalog.size, 2);
});

test('a late opener is checked after an earlier save changes the page and unchanged controls need no reset', async () => {
	const actions = Array.from({ length: 100 }, (_, i) => 'control-' + i);
	const last = actions.at(-1);
	for (const broken of [false, true]) {
		const pressed = [], observed = [];
		let revision = 0, resets = 0, complete = true;
		const openers = {
			state: () => ({ settings: true, layers: 0 }),
			revision: () => revision,
			reset() { complete = true; resets++; revision++; },
			list: () => complete ? actions : actions.slice(0, -1),
			press(page, nested, key) {
				if (!this.list().includes(key)) return false;
				if (key === actions[1]) { complete = false; revision++; }
				pressed.push(key);
				return true;
			}
		};
		const window = { settingsOpeners: openers };
		const frame = fakeFrame(window);
		const report = await walkOpeners({ log() {} }, frame, { shell: true }, (f, page, path, key) => {
			observed.push(key);
			return broken && key === last ? ['unregistered layer'] : [];
		});
		assert.deepEqual(pressed, actions);
		assert.deepEqual(observed, actions);
		assert.equal(resets, 1);
		assert.deepEqual(report.faults, broken ? [last + ' unregistered layer'] : []);
	}
});
