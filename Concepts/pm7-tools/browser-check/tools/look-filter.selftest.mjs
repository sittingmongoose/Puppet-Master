// PM7KIT-LOOK-KNOB-NAMES: one canonical --set looks= filter, the old per-check names still work,
// and an unknown look name is refused instead of silently filtering to nothing.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { lookFilter } from '../helpers/look-filter.mjs';
import { flingLooks, FLING_LOOKS, moreLooks, MORE_LOOKS } from '../checks/perf-settings-chapter.check.mjs';

test('canonical looks bounds the shared filter and the perf fling filter', () => {
	assert.deepEqual(lookFilter({ looks: 'basic-dark' }, { fallback: ['basic-dark', 'glass-dark'] }), ['basic-dark']);
	assert.deepEqual(flingLooks({ looks: 'basic-dark' }), ['basic-dark']);
});

test('legacy fitLooks/flingLooks names still work, with canonical looks winning', () => {
	assert.deepEqual(lookFilter({ fitLooks: 'glass-dark' }, { fallback: ['basic-dark'], legacy: ['fitLooks'] }), ['glass-dark']);
	assert.deepEqual(lookFilter({ looks: 'basic-dark', fitLooks: 'glass-dark' }, { fallback: ['retro-dark'], legacy: ['fitLooks'] }), ['basic-dark']);
	assert.deepEqual(flingLooks({ flingLooks: 'glass-light' }), ['glass-light']);
	assert.deepEqual(flingLooks({ looks: 'basic-dark', flingLooks: 'glass-light' }), ['basic-dark']);
});

test('all and defaults keep their old meaning', () => {
	assert.equal(lookFilter({ looks: 'all' }, { fallback: ['basic-dark'] }).length, 10);
	assert.deepEqual(flingLooks({}), FLING_LOOKS);
	assert.equal(flingLooks('all').length, 10);
});

test('an unknown look name is refused', () => {
	assert.throws(() => lookFilter({ looks: 'basic-dark,nope' }, { fallback: ['basic-dark'] }), /unknown look name.*nope/);
	assert.throws(() => flingLooks({ flingLooks: 'glass-light,nope' }), /unknown look name.*nope/);
	assert.throws(() => flingLooks({ looks: 'nope' }), /unknown look name.*nope/);
});


test('both kit checks wire the canonical filter in', () => {
	const minText = readFileSync(new URL('../checks/settings-min-text.check.mjs', import.meta.url), 'utf8');
	assert.match(minText, /lookFilter\(t\.args, \{ fallback: FIT_LOOKS, legacy: \['fitLooks'\] \}\)/);
	assert.match(minText, /lookFilter\(t\.args, \{ fallback: LOOKS, legacy: \['fitLooks'\] \}\)/);
	const perf = readFileSync(new URL('../checks/perf-settings-chapter.check.mjs', import.meta.url), 'utf8');
	assert.match(perf, /flingLooks\(t\.args\)/);
	assert.match(perf, /lookFilter\(t\.args, \{ fallback: LOOKS, all: ALL \}\)/);
	/* the R92 P1 More options row read its own list until PM7KIT-LOOK-KNOB-NAMES, so `--set looks=` never bounded it */
	assert.match(perf, /moreLooks\(t\.args\)/);
	assert.doesNotMatch(perf, /moreLooks \|\|/, 'the row reads its own default list instead of the filter');
});

test('the More options row takes the shared filter, its own name still working', () => {
	assert.deepEqual(moreLooks({}), MORE_LOOKS);
	assert.deepEqual(moreLooks({ looks: 'glass-dark' }), ['glass-dark']);
	assert.deepEqual(moreLooks({ moreLooks: 'glass-light' }), ['glass-light']);
	assert.deepEqual(moreLooks({ looks: 'basic-dark', moreLooks: 'glass-light' }), ['basic-dark'], 'the canonical name wins');
	assert.throws(() => moreLooks({ moreLooks: 'nope' }), /unknown look name.*nope/);
	assert.throws(() => moreLooks({ looks: 'nope' }), /unknown look name.*nope/);
});

test('no check splits a look knob itself, where a bad name would go unvalidated', () => {
	for (const name of ['perf-settings-chapter', 'settings-min-text']) {
		const src = readFileSync(new URL(`../checks/${name}.check.mjs`, import.meta.url), 'utf8');
		assert.doesNotMatch(src, /t\.args\.[A-Za-z]*[Ll]ooks[^;\n]*\.split\(/, `${name} splits a look knob its own way`);
	}
});
