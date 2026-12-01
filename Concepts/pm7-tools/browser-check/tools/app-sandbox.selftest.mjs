// PM7KIT-APP-SANDBOXED-IGNORES-RUNNER: the kit's one surface helper sees browser-check's own --sandbox
// (t.sandboxed) as well as the kit's --set sandbox=. Under the runner switch there is no normal surface left:
// t.goto itself opens the page inside T3's sandboxed preview frame.
import test from 'node:test';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import configure from '../browser-check.config.mjs';

const configDir = fileURLToPath(new URL('..', import.meta.url));
const config = (args = {}) => configure({ args, configDir, log() {} });
const surfaceRead = (args, runnerSandbox, own = false) => {
	const helpers = config(args).helpers;
	const t = { sandboxed: runnerSandbox };
	return { sandboxed: helpers.sandboxed(t, own), surfaces: helpers.surfaces(t) };
};

test('the helper honours the runner sandbox, the kit switch, both, and a normal run', () => {
	assert.deepEqual(surfaceRead({}, true), { sandboxed: true, surfaces: ['sandbox'] }, 'bare --sandbox');
	assert.deepEqual(surfaceRead({ sandbox: 'true' }, false), { sandboxed: true, surfaces: ['sandbox'] }, '--set sandbox=true');
	assert.deepEqual(surfaceRead({ sandbox: 'true' }, true), { sandboxed: true, surfaces: ['sandbox'] }, 'both switches');
	assert.deepEqual(surfaceRead({}, false), { sandboxed: false, surfaces: ['normal', 'sandbox'] }, 'a normal run');
});

test('the kit switch still selects normal or a check-owned sandbox default when the runner is normal', () => {
	assert.deepEqual(surfaceRead({ sandbox: '0' }, false), { sandboxed: false, surfaces: ['normal'] }, '--set sandbox=0');
	assert.deepEqual(surfaceRead({}, false, true), { sandboxed: true, surfaces: ['normal', 'sandbox'] }, 'a check-owned sandbox default');
	assert.deepEqual(surfaceRead({ sandbox: '0' }, false, true), { sandboxed: false, surfaces: ['normal'] }, '--set sandbox=0 overrides the check default');
});

test('the runner sandbox cannot be switched back off by --set sandbox=0', () => {
	assert.deepEqual(surfaceRead({ sandbox: '0' }, true), { sandboxed: true, surfaces: ['sandbox'] }, '--sandbox plus --set sandbox=0');
});
