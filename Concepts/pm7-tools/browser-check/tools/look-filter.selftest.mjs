// PM7KIT-LOOK-KNOB-NAMES: one canonical --set looks= filter, the old per-check names still work,
// and an unknown look name is refused instead of silently filtering to nothing.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { lookFilter } from '../helpers/look-filter.mjs';
import { flingLooks, FLING_LOOKS } from '../checks/perf-settings-chapter.check.mjs';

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
});
