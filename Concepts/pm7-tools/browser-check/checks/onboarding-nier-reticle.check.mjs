// FO-253 round 4 (cheap review 3, streams/F/reviews/recheck3-fo253.md M1). A person in NieR Dark or NieR Light setup who
// presses Tab onto a control sees no focus mark at all. FO-253's always-on `html[data-o55-solid] body > [data-o55-held]
// { visibility: hidden !important }` (10-window.css) hid the NieR keyboard focus brackets (#o55np-reticle), because
// setInert stamped every direct child of body it did not exclude with data-o55-held, the reticle among them; and
// 14-nier-parts.css takes every :focus-visible outline away in NieR, so nothing was left to see. Main passed only because
// data-o55-solid stayed off there, so the reticle was never hidden. Evidence: cheap review 3's
// /mnt/Cursor/PuppetMaster-Evidence/tests/recheck3-fo253/nier-reticle/manifest.json (head 0 px over 20 levels, 4/4;
// main 144 px, 4/4).
//
// By the app's own controls, per surface (--set sandbox=0|1) and per look (--set looks=nier-dark,nier-light overrides):
// the look through Settings' Theme and "Light or dark" rows (helpers/settings-look.mjs), the window through Settings
// Home's Run Onboarding Again. Then, in the open window, a keyboard-only walk: take focus off everything (the screen's
// title, the heading the window focuses by script at tabindex="-1", where the brackets stand aside), keep that frame as
// the unfocused reference, press Tab until focus lands on the header's talk button (its visible name, "Plain English"),
// and read:
//   (0) the reference frame draws no bracket (nothing holds focus), so (3) cannot be won by a bracket already there;
//   (1) the reticle is not held: #o55np-reticle is not a body child carrying data-o55-held;
//   (2) the reticle shows: it computes visibility visible, carries data-on, and its opacity is 1;
//   (3) pixels: in the frame around the focused button, at least 20 pixels differ from the unfocused reference by more
//       than 20 levels in a channel (main's four corner brackets measured 144 there; the round 3 head measured 0);
//   (4) the app stays hidden: the app's own top-level parts (APP_IDS and APP_CLASSES: #pm-home-workspace, .app-shell,
//       #pmw-overlay, #pm56-layers, the wallpaper prints, the hover proxies and the rest) are held while the window is
//       open, and the chat's hosts #pmRoot, #pmOverlayRoot, #pm56Fx and their .pm56-host are not drawn (visibility hidden,
//       or opacity 0 on them or an ancestor: the hide is opacity 0 with content-visibility: hidden on each held part since FO-253 close, 2026-11-30).
//       This is the row that keeps the fix from loosening the hold: an exclusion that also let the app through would pass
//       (1) to (3) and fail here.
// Logged, not judged: every direct body child with its id, whether it is held and what it computes, and where it sits in
// z against the window, so the exclusion list this page needs is read from the page rather than remembered; and the Tab
// walk's own steps.
// --set tabwalks=N presses Tab at most N times (default 40). Red on affb7c0ab7 (0 px over 20 levels, the reticle held and
// hidden, both looks on both surfaces); green on the round 4 head.
import { setLookBySetting, guardPaintedLook } from '../helpers/settings-look.mjs';
import { decodePng } from '../helpers/activity-cover-pixels.mjs';
import { INSTALL_PAINTED } from '../helpers/painted-boxes.mjs';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const LOOKS_DEFAULT = ['nier-dark', 'nier-light'];
/* the control the Tab walk lands on: the header's talk-mode button, whose visible name is Plain English or Expert */
const TALK = '#pm-o55-onboarding .o55-talkslot .o55-talk';
/* The page's own app at the top of body: what the window must keep hidden (the window, its cover and scrim, the demo bar
   and the onboarding page's own layers are not the app; 60-ui-core.js setInert and 14-window-hold.js FREE own that list).
   The chat's hosts #pmRoot, #pmOverlayRoot and #pm56Fx sit under #pmw-overlay and #pm56-layers, so they are read on their
   own below. */
const APP_IDS = ['pm-home-workspace', 'floatingChat', 'pixelGrid', 'pmw-overlay', 'pm56-layers', 'pm7-performance-owner-work-anchor', 'fileContextMenu', 'lg-optics'];
const APP_CLASSES = ['app-shell', 'wpk-print', 'text-selection-palette'];

const bodyKids = () => [...document.body.children].map((n) => {
  const cs = getComputedStyle(n);
  return {
    id: n.id || '', tag: n.tagName.toLowerCase(), cls: typeof n.className === 'string' ? n.className.trim().split(/\s+/).slice(0, 2).join('.') : '',
    held: n.hasAttribute('data-o55-held'), inert: n.hasAttribute('inert'), vis: cs.visibility, z: cs.zIndex,
    box: (() => { const r = n.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; })(),
  };
});

const RETICLE = () => {
  const ret = document.getElementById('o55np-reticle');
  const active = document.activeElement;
  const name = (el) => (!el ? 'none' : el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '') + ' "' + (el.textContent || '').trim().slice(0, 24) + '"');
  const talk = document.querySelector('#pm-o55-onboarding .o55-talkslot .o55-talk');
  const tr = talk ? talk.getBoundingClientRect() : null;
  return {
    exists: !!ret,
    held: !!ret && ret.hasAttribute('data-o55-held'),
    vis: ret ? getComputedStyle(ret).visibility : null,
    opacity: ret ? getComputedStyle(ret).opacity : null,
    on: !!ret && ret.hasAttribute('data-on'),
    sideways: !!ret && ret.hasAttribute('data-o55nw-hide'),
    scroll: !!ret && ret.hasAttribute('data-scroll'),
    empty: !!ret && ret.hasAttribute('data-empty'),
    active: name(active),
    talkActive: !!talk && !!active && (active === talk || talk.contains(active)),
    talk: tr ? { left: tr.left, top: tr.top, right: tr.right, bottom: tr.bottom } : null,
  };
};

/* focus the screen's title (the heading the window focuses by script), where the brackets stand aside */
const FOCUS_TITLE = () => {
  const h = [...document.querySelectorAll('#pm-o55-onboarding .o55-title[tabindex="-1"]')].filter((n) => n.getClientRects().length);
  if (!h.length) return false;
  h.sort((a, b) => b.getBoundingClientRect().width * b.getBoundingClientRect().height - a.getBoundingClientRect().width * a.getBoundingClientRect().height);
  h[0].focus({ preventScroll: true });
  return document.activeElement === h[0];
};

/* the frame's own offset in the window, for a clip around a box read inside it */
async function offset(t, f) {
  if (f === t.page.mainFrame()) return { ox: 0, oy: 0 };
  const el = await f.frameElement().catch(() => null);
  const fb = el && (await el.boundingBox());
  return fb ? { ox: fb.x, oy: fb.y } : { ox: 0, oy: 0 };
}

/* the pixels of a clip that differ between two pictures by more than 20 levels in a channel, and the largest difference */
function beyond(a, b) {
  if (!a || !b || a.width !== b.width || a.height !== b.height) return { px: -1, max: 0, w: a ? a.width : 0, h: a ? a.height : 0 };
  let px = 0, max = 0;
  for (let i = 0; i < a.width * a.height * 4; i += 4) {
    const d = Math.max(Math.abs(a.data[i] - b.data[i]), Math.abs(a.data[i + 1] - b.data[i + 1]), Math.abs(a.data[i + 2] - b.data[i + 2]));
    if (d > max) max = d;
    if (d > 20) px++;
  }
  return { px, max, w: a.width, h: a.height };
}

async function cell(t, surface, look) {
  const tag = `${look} (${surface})`;
  await t.viewport(1440, 900);
  const f = await t.app.open({ sandbox: surface === 'sandbox', settleMs: 800 });
  await t.app.resetLayout();
  await f.locator('#tab-settings').click({ timeout: 15000 });
  await f.locator('#pm-settings-root').first().waitFor({ timeout: 15000 });
  await sleep(600);
  await setLookBySetting(t, f, look);
  /* NieR paints over Basic, so html[data-theme] stays basic-dark under it: the helper reads the look by PM_NIER and the
     mode, with a pixel sample of the page, not by the attribute alone */
  if (!(await guardPaintedLook(t, f, look, `${tag}: the look set is painted before the open`))) return;
  await f.locator('#pm-settings-root [data-action="home"]').first().click({ timeout: 10000 }).catch(() => {});
  await f.waitForFunction(() => !(window.PM_LOOK_COVERED && PM_LOOK_COVERED()), null, { timeout: 15000 }).catch(() => {});
  await sleep(800);

  /* the window, the way a person opens it */
  const replay = f.locator('#pm-settings-root [data-action="replay-onboarding"]').first();
  await replay.scrollIntoViewIfNeeded();
  await replay.click({ timeout: 10000 });
  await f.waitForFunction(() => document.documentElement.hasAttribute('data-o55-open'), null, { timeout: 15000 });
  await f.waitForFunction(() => { const r = document.getElementById('pm-o55-onboarding'); return !!r && !r.classList.contains('o55-opening') && !!document.querySelector('#pm-o55-onboarding .o55-pane > .o55-layer[data-screen]'); }, null, { timeout: 20000 });
  await sleep(1400);

  /* logged: what the page leaves at the top of body while its own window is open */
  const kids = await f.evaluate(bodyKids);
  t.log(`${tag}: body children while the window is open: ${JSON.stringify(kids)}`);
  const app = kids.filter((k) => APP_IDS.includes(k.id) || APP_CLASSES.includes(k.cls.split('.')[0]));
  const heldApp = app.filter((k) => k.held || k.vis === 'hidden');
  await f.evaluate(INSTALL_PAINTED);
  const hosts = await f.evaluate(() => {
    const all = [...new Set(['pmRoot', 'pmOverlayRoot', 'pm56Fx'].map((id) => document.getElementById(id)).filter(Boolean).concat([...document.querySelectorAll('.pm56-host')]))];
    /* not drawn: none of its boxes is (helpers/painted-boxes.mjs). A display: contents ancestor hides nothing: #pm56Fx
       sits in #pm56-layers, which has no box (FO-253 close round 2, neon-recheck-close F2) */
    const gone = (n) => !window.__paintedBoxes.drawn(n);
    return { n: all.length, hidden: all.filter(gone).length, drawn: all.filter((n) => !gone(n)).map((n) => n.id || n.className) };
  });

  /* the unfocused reference: nothing holds focus, so no bracket is drawn anywhere. The window focuses the screen's title
     by script (where the sandbox's policy refuses that focus, the first Tab reaches the same first control anyway) */
  const titleFocus = await f.evaluate(FOCUS_TITLE);
  if (!titleFocus) await f.evaluate(() => { const a = document.activeElement; if (a && a.blur) a.blur(); });
  await sleep(500);
  const quiet = await f.evaluate(RETICLE);
  const { ox, oy } = await offset(t, f);
  if (!quiet.talk) { await t.check(`${tag}: the header's talk button is on screen`, false, JSON.stringify(quiet), { hard: true }); return; }
  const clip = {
    x: Math.max(0, Math.round(quiet.talk.left + ox) - 14), y: Math.max(0, Math.round(quiet.talk.top + oy) - 14),
    width: Math.round(quiet.talk.right - quiet.talk.left) + 28, height: Math.round(quiet.talk.bottom - quiet.talk.top) + 28,
  };
  const before = decodePng(await t.page.screenshot({ clip }));
  await t.check(`${tag}: the reference frame draws no bracket (nothing holds focus)`, !quiet.on || Number(quiet.opacity) < 0.05 || quiet.sideways || quiet.vis === 'hidden', `the title took focus ${titleFocus}; data-on ${quiet.on}, opacity ${quiet.opacity}, visibility ${quiet.vis}, standing aside ${quiet.sideways}`);
  t.log(`${tag}: with nothing focused (the title took it: ${titleFocus}): the reticle ${JSON.stringify({ exists: quiet.exists, held: quiet.held, vis: quiet.vis, on: quiet.on, opacity: quiet.opacity, sideways: quiet.sideways })}; the reference clip ${JSON.stringify(clip)}`);

  /* Tab onto the control: a keyboard walk, as a person reaches it */
  const limit = Math.max(1, Number(t.args.tabwalks ?? 40));
  const steps = [];
  let landed = null;
  for (let i = 0; i < limit; i++) {
    await t.page.keyboard.press('Tab');
    await sleep(90);
    const s = await f.evaluate(RETICLE);
    steps.push({ tab: i + 1, active: s.active, talk: s.talkActive });
    if (s.talkActive) { landed = s; break; }
  }
  t.log(`${tag}: the Tab walk ${JSON.stringify(steps)}`);
  await t.check(`${tag}: Tab reaches the header's talk button`, !!landed, landed ? landed.active : `not after ${limit} presses: ${JSON.stringify(steps.map((s) => s.active))}`, { hard: true });
  if (!landed) return;
  await sleep(500);   /* the brackets' 110 ms fade and 150 ms glide are over: what is read is what has come to rest */
  const shown = await f.evaluate(RETICLE);
  const after = decodePng(await t.page.screenshot({ clip }));
  const diff = beyond(after, before);
  t.log(`${tag}: focused ${shown.active}: the reticle ${JSON.stringify({ exists: shown.exists, held: shown.held, vis: shown.vis, on: shown.on, opacity: shown.opacity, sideways: shown.sideways, scroll: shown.scroll, empty: shown.empty })}; around the button ${diff.px} pixels differ by more than 20 levels (largest ${diff.max}, clip ${diff.w}x${diff.h})`);
  await t.shot(`fo253r4-${look}-${surface}-focused`, `${tag}: the keyboard focus on the window's talk button`);

  await t.check(`${tag}: (1) the focus reticle is not held by the open: #o55np-reticle carries no data-o55-held`, shown.exists && !shown.held, shown.exists ? `data-o55-held ${shown.held}` : 'the page has no #o55np-reticle');
  await t.check(`${tag}: (2) the reticle shows: visibility visible, data-on, opacity 1`, shown.vis === 'visible' && shown.on && Number(shown.opacity) > 0.9, `visibility ${shown.vis}, data-on ${shown.on}, opacity ${shown.opacity}, standing aside ${shown.sideways}`);
  await t.check(`${tag}: (3) the reticle paints: at least 20 pixels around the focused button differ from the unfocused reference by more than 20 levels`, diff.px >= 20, `${diff.px} pixels over 20 levels in ${diff.w}x${diff.h} (largest ${diff.max})`);
  await t.check(`${tag}: (4) the app beneath stays hidden (${APP_IDS.concat(APP_CLASSES).join(', ')}, and the chat hosts)`, app.length >= 5 && heldApp.length === app.length && hosts.n > 0 && hosts.hidden === hosts.n,
    `${heldApp.length} of ${app.length} app parts hidden: ${JSON.stringify(app.map((k) => `${k.id || k.cls || k.tag} held ${k.held} vis ${k.vis}`))}; chat hosts ${hosts.hidden}/${hosts.n}${hosts.drawn && hosts.drawn.length ? ' (drawn: ' + hosts.drawn.join(', ') + ')' : ''}`);
}

export const tests = {};
for (const surface of ['normal', 'sandbox']) {
  tests[`FO-253 r4 the NieR focus reticle paints while onboarding is open (${surface})`] = async (t) => {
    if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
    const looks = t.args.looks ? String(t.args.looks).split(',').map((s) => s.trim()).filter(Boolean) : LOOKS_DEFAULT;
    for (const look of looks) await cell(t, surface, look);
  };
}
