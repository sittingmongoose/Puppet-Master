// What a part of the page draws with, and whether that is drawn: evaluate INSTALL_PAINTED in the page (once per
// document), then use window.__paintedBoxes. FO-253 close round 2 (neon-recheck-close F2): a node with display: contents
// has no box of its own, so its opacity, content-visibility and the like hide nothing; its children and its own ::before
// and ::after draw for it. Crediting opacity 0 on such an ancestor certified #pm56Fx (inside #pm56-layers) as hidden
// while its Retro pixel grid lay over the whole screen.
//   boxes(n)        the boxes n draws with: [{ el }] for an element with a box; for display: contents, its rendered
//                   ::before/::after ({ el, pseudo }) and its children's boxes; [] for display: none
//   hiddenBox(b)    the box is not drawn: display none on it or above, opacity 0 on it, visibility hidden on it, or a
//                   box above it at opacity 0 or skipping its contents (content-visibility: hidden); display: contents
//                   ancestors are passed over
//   insidesSkipped(b)  nothing inside the box can draw but the top layer: opacity 0 on it or above, or
//                   content-visibility: hidden on it or above (a descendant can undo visibility, never these)
//   drawn(n)        some box of n is drawn
export const INSTALL_PAINTED = () => {
	if (window.__paintedBoxes) return true;
	const css = (n, p) => getComputedStyle(n, p || null);
	const rendered = (n, p) => { const cs = css(n, p); return !!cs.content && cs.content !== 'none' && cs.content !== 'normal' && cs.display !== 'none'; };
	const boxes = (n) => {
		if (!n || n.nodeType !== 1) return [];
		const cs = css(n);
		if (cs.display === 'none') return [];
		if (cs.display !== 'contents') return [{ el: n }];
		const out = [];
		for (const p of ['::before', '::after']) if (rendered(n, p)) out.push({ el: n, pseudo: p });
		for (const c of n.children) out.push(...boxes(c));
		return out;
	};
	/* walks the boxes above (from start), passing over display: contents; returns 'none', 'effect' or '' */
	const above = (start) => {
		for (let a = start; a && a !== document.documentElement; a = a.parentElement) {
			const c = css(a);
			if (c.display === 'none') return 'none';
			if (c.display === 'contents') continue;
			if (Number(c.opacity) === 0 || c.contentVisibility === 'hidden') return 'effect';
		}
		return '';
	};
	const hiddenBox = (b) => {
		const own = css(b.el, b.pseudo);
		if (own.display === 'none' || Number(own.opacity) === 0 || own.visibility === 'hidden') return true;
		return !!above(b.pseudo ? b.el : b.el.parentElement);
	};
	const insidesSkipped = (b) => {
		const own = css(b.el, b.pseudo);
		if (Number(own.opacity) === 0 || (!b.pseudo && own.contentVisibility === 'hidden')) return true;
		return above(b.pseudo ? b.el : b.el.parentElement) !== '';
	};
	const drawn = (n) => boxes(n).some((b) => !hiddenBox(b));
	const name = (b) => (b.el.id ? '#' + b.el.id : b.el.tagName.toLowerCase() + (typeof b.el.className === 'string' && b.el.className ? '.' + b.el.className.trim().split(/\s+/)[0] : '')) + (b.pseudo || '');
	window.__paintedBoxes = { boxes, hiddenBox, insidesSkipped, drawn, name };
	return true;
};
