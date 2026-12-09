(function (W) {
  'use strict';
  const PJX = W.PM_PROJECTS;
  if (!PJX) return;
  const D = W.document;

  /* c-v3.css gives the labels a column no wider than LABEL of the facts and a GAP before the values. The measure is
     the plate's own width, which stacking does not change, so a mark never flips back and forth. Text breaks at
     words, so a line holds a little less than its width: FILL of it. */
  const LABEL = 0.46, GAP = 18, LINES = 2, FILL = 0.92;

  /* how wide a piece of text is in an element's own face (each look has its own), without touching the layout */
  let ctx = null, fontEpoch = '', textWidths = new Map();
  const H = D.documentElement;
  function currentEpoch() {
    return (H.getAttribute('data-theme') || '') + '|' + (H.getAttribute('data-o55-nier') || '') + '|' + (H.getAttribute('data-text-size') || '');
  }
  function resetMetrics() { textWidths.clear(); }
  function specOf(el) {
    const ep = currentEpoch();
    if (ep !== fontEpoch) { fontEpoch = ep; resetMetrics(); }
    const cs = W.getComputedStyle(el);
    return {
      font: cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily,
      ls: parseFloat(cs.letterSpacing) || 0
    };
  }
  function widthOf(el) {
    if (!el) return 0;
    const text = el.textContent.trim(); if (!text) return 0;
    const sp = specOf(el);
    const cacheKey = sp.font + '\0' + sp.ls + '\0' + text;
    const hit = textWidths.get(cacheKey);
    if (hit !== undefined) return hit;
    if (!ctx) ctx = D.createElement('canvas').getContext('2d');
    const w = ctx ? (ctx.font = sp.font, ctx.measureText(text).width + sp.ls * text.length) : text.length * 7.2;
    if (textWidths.size > 600) textWidths.clear();
    textWidths.set(cacheKey, w);
    return w;
  }

  /* mark the plates and facts. Coalesce observer notifications into a single post-layout pass while visible so rapid
     mutations never force layout synchronously mid-render, and skip entirely while #panel-projects is inactive. */
  let ro = null, watched = null, queued = false, dirty = false;
  const flag = (el, name, on) => { if (on !== el.hasAttribute(name)) el.toggleAttribute(name, on); };
  function active() {
    if (H.hasAttribute('data-o55-solid')) return false;
    const pnl = D.getElementById('panel-projects');
    return !!(pnl && pnl.classList.contains('active'));
  }
  function mark() {
    queued = false;
    if (!active()) { dirty = true; return; }
    dirty = false;
    const changes = [];
    D.querySelectorAll('#pjxc .pjxc-facts').forEach((g) => {
      const w = g.clientWidth;
      const rows = Array.prototype.filter.call(g.children, (f) => f.classList.contains('pmu-fact'));
      if (!w || !rows.length) return;   // not laid out (hidden): leave it as it is
      const label = Math.min(w * LABEL, Math.max.apply(null, rows.map((f) => widthOf(f.querySelector('.pmu-factl')))));
      const col = Math.max(40, w - label - GAP);
      // a path is one line that never wraps (.pjxc-mid, in the code face): it needs its whole width, not two lines' worth
      const path = rows.map((f) => f.querySelector('.pmu-factv .pjxc-mid'));
      const need = rows.map((f, i) => (path[i] ? Math.ceil(widthOf(path[i])) + 1 : widthOf(f.querySelector('.pmu-factv'))));
      const stack = rows.length >= 3 && need.filter((n) => n > col).length * 2 > rows.length;
      changes.push([g, 'data-v3-stack', stack]);
      rows.forEach((f, i) => changes.push([f, 'data-v3-long', !stack && need[i] > (path[i] ? col : col * LINES * FILL)]));
    });
    changes.forEach(([el, attr, on]) => flag(el, attr, on));
    // the page's own box: its width is what the plates follow, and nothing marked here changes it
    const page = D.querySelector('#pjxc .pjxc-scroll');
    if (ro && page !== watched) { if (watched) ro.unobserve(watched); if (page) ro.observe(page); watched = page; }
  }
  function scheduleMark() {
    if (!active()) { dirty = true; return; }
    if (queued) return;
    queued = true;
    if (typeof W.PM_AFTER_LAYOUT === 'function') W.PM_AFTER_LAYOUT(mark);
    else W.requestAnimationFrame(mark);
  }
  PJX.observeFacts = (root) => {
    const mo = new W.MutationObserver(scheduleMark);
    mo.observe(root, { childList: true, subtree: true, characterData: true });
    if (W.ResizeObserver) {
      ro = new W.ResizeObserver(mark);
      ro.observe(root);
    }
    const lookMo = new W.MutationObserver(() => { resetMetrics(); if (active()) scheduleMark(); else dirty = true; });
    lookMo.observe(H, { attributes: true, attributeFilter: ['data-theme', 'data-o55-nier', 'data-text-size'] });
    W.PM_DEMO?.on('page.changed', ({ page }) => { if (page === 'projects' && dirty) scheduleMark(); });
    const flushSolid = () => { if (dirty && active()) scheduleMark(); };
    W.addEventListener('o55:solid-off', flushSolid);
    W.addEventListener('o55:onboarding-gone', flushSolid);
    scheduleMark();
    D.fonts?.ready.then(() => { resetMetrics(); scheduleMark(); });
    try { D.fonts?.addEventListener('loadingdone', () => { resetMetrics(); if (active()) scheduleMark(); else dirty = true; }); } catch (_) {}
  };
})(window);
