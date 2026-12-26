function redrawWithFocus(host, draw) {
  const held = host.contains(document.activeElement) ? document.activeElement : null;
  const surface = held && (held.closest('.drawer-wrap,.overlay,.detail-inspector,.pm7-mem-sheet,[data-continuous-workspace-body]') || host);
  const place = held && placeInSurface(held, surface);
  draw();
  if (!surface?.isConnected || !held) return;
  if (document.activeElement !== held && document.activeElement !== document.body && surface.contains(document.activeElement)) return;
  const kept = held.isConnected && !held.disabled && !held.closest('[inert],[aria-hidden=true]') && held.getClientRects().length;
  const target = kept ? held : successorIn(surface, place);
  if (target !== document.activeElement) target.focus({ preventScroll: true });
}
