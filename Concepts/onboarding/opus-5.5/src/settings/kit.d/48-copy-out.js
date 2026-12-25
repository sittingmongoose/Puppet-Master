(function () {
  PM51.style(`
.pm51-copybox { display: block; width: 100%; box-sizing: border-box; min-height: 9.5em; resize: vertical; font-family: var(--font-mono, ui-monospace, monospace); font-size: 12px; line-height: 1.5; white-space: pre-wrap; overflow-wrap: anywhere; }
`);
  const clipboardBlocked = () => { try { const p = document.permissionsPolicy || document.featurePolicy; return !!p && typeof p.allowsFeature === 'function' && !p.allowsFeature('clipboard-write'); } catch (_e) { return false; } };
  const clipboardWrite = text => {
    if (clipboardBlocked() || !navigator.clipboard || typeof navigator.clipboard.writeText !== 'function') return Promise.resolve(false);
    try { return Promise.resolve(navigator.clipboard.writeText(text)).then(() => true, () => false); } catch (_e) { return Promise.resolve(false); }
  };
  const copyByHand = (text, what) => {
    const wrap = PM51.panel({ over: true, title: `Copy the ${what.toLowerCase()} yourself`, subtitle: 'Nothing was copied: this window may not use your clipboard.',
      body: PM51.note('Your clipboard is blocked here, as it is in a preview. The text below is selected: press Ctrl+C, or ⌘C on a Mac, then paste it where you need it.', 'attention')
        + PM51.panelSection(what, `<textarea class="form-textarea pm51-copybox" data-doctor-copybox readonly rows="8" spellcheck="false" aria-label="${a(what)}, to copy by hand">${h(text)}</textarea>`),
      closeLabel: 'Done' });
    const box = wrap && wrap.querySelector('[data-doctor-copybox]');
    if (box) {
      const pick = () => { try { box.focus({ preventScroll: true }); box.select(); } catch (_e) {} };
      box.addEventListener('focus', () => box.select());
      requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(pick)));
    }
    return wrap;
  };
  PM51.copyOut = (text, what, said) => clipboardWrite(text).then(ok => { if (ok) PM51.toast(`${what} copied`, said, 'info'); else copyByHand(text, what); return ok; });
})();
