'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const filename = path.join(__dirname, 'pm7-qa2-source-probe.cjs');
const source = fs.readFileSync(filename, 'utf8');
const slots = 'Concepts/liquid-glass/opus-5.5/src/slots/';

function probe(cut) {
  let output = '';
  const process = { stdout: { write: text => { output += text; } } };
  const fixtureFs = {
    readFileSync(file, encoding) {
      const value = fs.readFileSync(file, encoding);
      if (file !== cut?.file) return value;
      assert.equal(value.split(cut.from).length, 2);
      return value.replace(cut.from, () => cut.to);
    },
  };
  vm.runInNewContext(source, {
    __dirname, console, process, require: name => name === 'fs' ? fixtureFs : require(name),
  }, { filename });
  return { report: JSON.parse(output), exitCode: process.exitCode };
}

test('QA2 source probe accepts the committed sources', () => {
  const { report, exitCode } = probe();
  assert.equal(exitCode, 0);
  assert.deepEqual(report.failures, []);
});

for (const [slot, unit] of [
  ['onboarding/opus-5.5/src/css/22-hover/G0601.css', 'G0601'],
  ['usage-redesign/src/css/20-board/G1238.css', 'G1238'],
]) {
  const file = path.resolve(__dirname, '..', slots + slot);
  for (const [change, declaration] of [['removed', ''], ['restored fill', 'background: red;']]) {
    test(`Glass hover source probe rejects ${unit} with ${change}`, () => {
      const { report, exitCode } = probe({ file, from: /background:\s*none;/, to: declaration });
      assert.equal(exitCode, 1);
      assert.deepEqual(report.failures, [`Glass hover painter ${unit} must declare background: none`]);
    });
  }
}

const js = path.resolve(__dirname, '..', 'Concepts/onboarding/opus-5.5/src/js');
for (const [name, file, from, to, failure] of [
  ['a focus mark the window holds', '14-window-hold.js', "'o55np-reticle', ", '', 'open window holds a part of the page it must leave free'],
  ['an app part the window leaves free', '14-window-hold.js', "'o55np-reticle', ", "'o55np-reticle', 'app', ", 'open window leaves part of the app awake'],
  ['an app that stays held after the close', '60-ui-core.js', "held.forEach((n) => n.removeAttribute('data-o55-held'));", '', 'modal holds leaked after close'],
]) {
  test(`window hold source probe rejects ${name}`, () => {
    const { report, exitCode } = probe({ file: path.join(js, file), from, to });
    assert.equal(exitCode, 1);
    assert.deepEqual(report.failures, [failure]);
  });
}

test('layer owner source probe rejects a redraw that loses a removal', () => {
  const file = path.resolve(__dirname, '..', 'Concepts/onboarding/opus-5.5/base/script/script-001.js');
  const { report, exitCode } = probe({ file, from: 'queueMicrotask(reconcile);', to: ';' });
  assert.equal(exitCode, 1);
  assert.deepEqual(report.failures, ['a layer removed before the next opened stayed registered']);
});
