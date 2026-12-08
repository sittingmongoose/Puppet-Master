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
  let ctx = null;
  function widthOf(el) {
    if (!el) return 0;
    const text = el.textContent.trim(); if (!text) return 0;
    const cs = W.getComputedStyle(el);
    if (!ctx) ctx = D.createElement('canvas').getContext('2d');
    if (!ctx) return text.length * 7.2;
    ctx.font = cs.fontStyle + ' ' + cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
    return ctx.measureText(text).width + (parseFloat(cs.letterSpacing) || 0) * text.length;
  }

  /* mark the plates and facts. Split draws its plates again on every change, so the marks follow the page:
     a MutationObserver on the Projects panel. Its callback runs before the next paint, so a plate is never shown first
     one way and then the other; it writes an attribute only where it differs, and attributes are not observed. The
     pane changing width (the chat dragged wider, the library folding into its drawer) moves no markup, so a
     ResizeObserver on the panel and on the page's scroller asks again. */
  let ro = null, watched = null;
  const flag = (el, name, on) => { if (on !== el.hasAttribute(name)) el.toggleAttribute(name, on); };
  function mark() {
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
  PJX.observeFacts = (root) => {
    const mo = new W.MutationObserver(mark);
    mo.observe(root, { childList: true, subtree: true, characterData: true });
    if (W.ResizeObserver) {
      ro = new W.ResizeObserver(mark);
      ro.observe(root);
    }
    mark();
    D.fonts?.ready.then(mark);
  };
})(window);
