// checks/theme-family.check.mjs and the look switch it films, with no browser (PM7-THEMEFAMILY-UNFILMABLE-NORMAL).
// node tools/theme-family.selftest.mjs
//  1. On a recording, t.viewport(w, h) holds the page in a frame of that size, and asking for it after t.app.open()
//     loads the page again into that frame (browser-check's framedViewport): the frame the check holds dies on its
//     next locator (#tab-settings). The check must size before it opens the app.
//  2. looks.check.mjs switches the ten looks through t.app.look, whose persist path wrote PM_THEME.setMode/setFamily
//     straight through. Uncovered, a film shows the 50-140 ms old-colour pane the product's cover hides (FINAL60 F8).
//     The write goes through PM_THEME_TRANSITION, as the Settings pick does, and falls back to the direct write on a
//     page that has no transition.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import config from '../browser-check.config.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const kit = dirname(here);
const src = (rel) => readFileSync(`${kit}/${rel}`, 'utf8');

/* 1. theme-family sizes the window before it opens the app */
{
  const check = src('checks/theme-family.check.mjs');
  const open = check.indexOf('await t.app.open()');
  const sized = check.indexOf('await t.viewport(1390, 900)');
  assert.ok(open > 0 && sized > 0, 'the check opens the app and asks for its 1390x900 window');
  assert.ok(sized < open, 'theme-family sizes its window before it opens the app: on a recording a t.viewport after t.app.open() reloads the page into a new frame, and the frame the check holds then times out on #tab-settings');
  // The later sizes are live resizes of the frame the open created, so they may follow it (browser-check's framedViewport
  // resizes #__bc_viewport in place); the app is opened once, before all of them.
  assert.equal(check.split('await t.app.open(').length - 1, 1, 'the app is opened once');
  assert.ok(check.includes('for (const width of [740,860,1024,1280,1390,1920])') && check.indexOf('await t.viewport(width, 900)') > open, 'the widths matrix still runs after the open, as live resizes of its frame');
  assert.ok(check.indexOf('await t.viewport(1280, 500)') > open, 'the short-window size after the matrix resizes the open frame');
  console.log('PASS theme-family: the window is sized before the app opens, so a recording never reloads the framed page');
}

/* 2. t.app.look writes the pair under the theme transition's cover */
{
  const cfg = config({ args: { page: `${kit}/README.md` }, configDir: kit, log: () => {}, fleet: null, hostFiles: false });
  assert.equal(typeof cfg.helpers.look, 'function', 'the config still exports the look helper');

  // A constructed app page: the two theme globals, the transition, and the document attribute the helper reads back.
  const page = ({ transition = true, nierOn = false } = {}) => {
    const calls = [];
    const state = { theme: 'basic-dark' };
    const g = globalThis;
    const before = { document: g.document, window: g.window, PM_THEME: g.PM_THEME, PM_NIER: g.PM_NIER, PM_THEME_TRANSITION: g.PM_THEME_TRANSITION, PM_LOOK_COVERED: g.PM_LOOK_COVERED };
    g.window = g;
    g.document = { documentElement: { getAttribute: (n) => (n === 'data-theme' ? state.theme : null) } };
    g.PM_THEME = {
      setMode: (m) => { calls.push(['setMode', m]); state.theme = `${state.theme.split('-')[0]}-${m}`; },
      setFamily: (f) => { calls.push(['setFamily', f]); if (f === 'nier') throw new Error('NieR is a switch'); state.theme = `${f}-${state.theme.split('-')[1]}`; },
    };
    g.PM_NIER = { on: () => nierOn, set: async (on) => { calls.push(['nier', on]); nierOn = on; } };
    if (transition) g.PM_THEME_TRANSITION = (apply, hint) => { calls.push(['transition', hint]); apply(); };
    else delete g.PM_THEME_TRANSITION;
    g.PM_LOOK_COVERED = () => false;
    const restore = () => Object.assign(g, before);
    const t = {
      root: {
        evaluate: async (fn, arg) => fn(arg),
        waitForFunction: async () => true,
      },
      page: { waitForTimeout: async () => {} },
      log: () => {},
      check: (name, ok, detail) => ({ name, ok, detail }),
    };
    return { calls, state, t, restore };
  };

  // friendly-dark: one covered write, setMode/setFamily/setMode under it, the hint naming the look
  {
    const p = page();
    try {
      await cfg.helpers.look(p.t, 'friendly-dark');
      assert.deepEqual(p.calls.map((c) => c[0]), ['transition', 'setMode', 'setFamily', 'setMode'], 'the pair is written under one theme transition, not straight through (a film shows the old-colour pane otherwise)');
      assert.deepEqual(p.calls[0][1], { family: 'friendly', mode: 'dark' }, 'the transition is told the look it goes to, for the cover colours');
      assert.equal(p.state.theme, 'friendly-dark', 'the page ends on the look that was asked for');
    } finally { p.restore(); }
  }
  // a page without the transition: the direct write, unchanged
  {
    const p = page({ transition: false });
    try {
      await cfg.helpers.look(p.t, 'basic-light');
      assert.deepEqual(p.calls.map((c) => c[0]), ['setMode', 'setFamily', 'setMode'], 'a page with no PM_THEME_TRANSITION still paints the look, written straight through');
      assert.equal(p.state.theme, 'basic-light', 'and ends on it');
    } finally { p.restore(); }
  }
  // NieR is its own covered transition: negotiated before the pair is written under the cover
  {
    const p = page({ nierOn: true });
    try {
      await cfg.helpers.look(p.t, 'glass-light');
      assert.deepEqual(p.calls.map((c) => c[0]), ['nier', 'transition', 'setMode', 'setFamily', 'setMode'], 'leaving NieR happens in its reboot plate first, then the pair under the theme cover');
      assert.deepEqual(p.calls[0][1], false, 'the NieR switch is turned off');
    } finally { p.restore(); }
  }
  // looking /* under NieR keeps the switch on and writes through the cover
  {
    const p = page({ transition: true });
    try {
      await cfg.helpers.look(p.t, 'nier-dark');
      assert.deepEqual(p.calls.map((c) => c[0]), ['nier', 'transition', 'setMode', 'setFamily', 'setMode'], 'a NieR look turns the switch on first, then writes the pair under the cover');
      assert.deepEqual(p.calls[0][1], true, 'the NieR switch is turned on');
      assert.deepEqual(p.calls.find((c) => c[0] === 'transition')[1], { family: 'nier', mode: 'dark' }, 'the cover is told it goes to nier-dark');
    } finally { p.restore(); }
  }
  console.log('PASS look(): the persist path writes the family and mode under PM_THEME_TRANSITION\'s cover, NieR switched in its own covered transition first, and a page without one still paints');
}
