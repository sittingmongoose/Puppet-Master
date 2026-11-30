// helpers/painted-boxes.mjs on a constructed DOM (no browser): node tools/painted-boxes.selftest.mjs
//
// VIBE-KITREAD K7 (FO252-254-KIT-READ): nothing in tools/ pinned what a hidden part of the app actually draws with. The
// helper is what FO-253 close round 2 rewrote — a node with display: contents has no box, so its opacity and
// content-visibility hide nothing; its children and its own ::before/::after draw for it — and that rewrite is what makes
// row (1) able to see #pm56Fx's pixel grid over the window (neon-recheck-close F2: the earlier read credited the
// contents ancestor and passed 45/45 while the grid lay over the window). A later edit to the helper would reverse it in
// silence. This file runs the helper's own page function in a fake DOM and pins each rule.
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { INSTALL_PAINTED } from '../helpers/painted-boxes.mjs';

/* a node of the fake DOM: its computed style, its rendered pseudos, its children, its parent */
const node = (tag, cs = {}, extra = {}) => ({
	nodeType: 1, tagName: tag.toUpperCase(), id: '', className: '', children: [], parentElement: null, pseudo: {}, style: {},
	...extra,
	cs: { display: 'block', opacity: '1', visibility: 'visible', contentVisibility: 'visible', content: 'normal', ...cs },
});
const child = (parent, tag, cs, extra) => { const n = node(tag, cs, extra); parent.children.push(n); n.parentElement = parent; return n; };
const pseudoOf = (n, p, cs) => { n.pseudo[p] = cs; return n; };
const cssOf = (n, p) => {
	const c = p ? (n.pseudo[p] || { content: 'none', display: 'inline' }) : n.cs;
	return { display: c.display || 'block', opacity: c.opacity || '1', visibility: c.visibility || 'visible', contentVisibility: c.contentVisibility || 'visible', content: c.content || 'normal' };
};
/* one fake page per case: the helper installs itself on window.__paintedBoxes and never reinstalls */
const install = () => {
	const html = node('html');
	const ctx = vm.createContext({ document: { documentElement: html }, getComputedStyle: cssOf });
	ctx.window = ctx;
	assert.equal(vm.runInContext('(' + String(INSTALL_PAINTED) + ')()', ctx), true, 'the helper installs');
	return { html, P: ctx.window.__paintedBoxes };
};

/* 1. a plain element with a box: one box, drawn */
{
	const { html, P } = install();
	const n = child(html, 'div');
	assert.equal(P.boxes(n).length, 1, 'an element with a box draws with it');
	assert.equal(P.boxes(n)[0].el, n, 'and it is its own');
	assert.equal(P.drawn(n), true, 'so it is drawn');
	assert.equal(P.hiddenBox(P.boxes(n)[0]), false, 'its box is not hidden');
	assert.equal(P.insidesSkipped(P.boxes(n)[0]), false, 'and nothing inside it is skipped');
}

/* 2. display: contents with opacity 0: its opacity hides NOTHING (FO-253 close round 2's F2). The part is drawn, by its
   child's box; this is exactly the reading that let #pm56Fx's grid over the window pass before the rewrite. */
{
	const { html, P } = install();
	const contents = child(html, 'div', { display: 'contents', opacity: '0' }, { id: 'pm56-layers' });
	const lay = child(contents, 'div', {}, { id: 'pm56Fx' });
	assert.equal(P.boxes(contents).length, 1, 'a display: contents node draws with its children');
	assert.equal(P.boxes(contents)[0].el, lay, 'the child holds the box');
	assert.equal(P.drawn(contents), true, 'K7: a display: contents ancestor at opacity 0 is DRAWN while its child has a box');
	assert.equal(P.hiddenBox(P.boxes(contents)[0]), false, 'and its child\'s box is not hidden by that opacity');
	assert.equal(P.name(P.boxes(contents)[0]), '#pm56Fx', 'the child is named');
}

/* 3. the same, with the child itself hidden: the part is not drawn */
{
	const { html, P } = install();
	const contents = child(html, 'div', { display: 'contents', opacity: '0' });
	const kid = child(contents, 'div', { opacity: '0' });
	assert.equal(P.drawn(contents), false, 'with its child at opacity 0 the contents node draws nothing');
	assert.equal(P.insidesSkipped(P.boxes(contents)[0]), true, 'and nothing inside that box can draw but the top layer');
}

/* 4. a display: contents node's own rendered ::before is one of its boxes, named with its pseudo */
{
	const { html, P } = install();
	const contents = child(html, 'div', { display: 'contents' }, { id: 'o55np-calm-host' });
	pseudoOf(contents, '::before', { content: '""', display: 'block' });
	const boxes = P.boxes(contents);
	assert.equal(boxes.length, 1, 'the rendered ::before is the part\'s only box');
	assert.equal(boxes[0].el, contents, 'on the part itself');
	assert.equal(boxes[0].pseudo, '::before', 'as its ::before');
	assert.equal(P.name(boxes[0]), '#o55np-calm-host::before', 'named with the pseudo');
	assert.equal(P.drawn(contents), true, 'so a contents part with only a rendered pseudo is drawn');
	pseudoOf(contents, '::before', { content: 'none', display: 'block' });
	const { P: P2, html: h2 } = install();
	const c2 = child(h2, 'div', { display: 'contents' }, { id: 'o55np-calm-host' });
	pseudoOf(c2, '::before', { content: 'none', display: 'block' });
	assert.equal(P2.boxes(c2).length, 0, 'a ::before with content: none is no box');
	assert.equal(P2.drawn(c2), false, 'and a contents part with no children and no rendered pseudo draws nothing');
}

/* 5. display: none above it: no boxes at all */
{
	const { html, P } = install();
	const gone = child(html, 'div', { display: 'none' });
	const kid = child(gone, 'span');
	assert.equal(P.boxes(gone).length, 0, 'display: none has no box');
	assert.equal(P.boxes(kid).length, 1, 'the child still has its own box');
	assert.equal(P.hiddenBox(P.boxes(kid)[0]), true, 'but a box above it at display: none hides it');
	assert.equal(P.drawn(kid), false, 'so the child is not drawn');
}

/* 6. opacity 0 and content-visibility: hidden on an ancestor: the child inside is hidden either way */
{
	const { html, P } = install();
	for (const cs of [{ opacity: '0' }, { contentVisibility: 'hidden' }]) {
		const parent = child(html, 'div', cs);
		const kid = child(parent, 'span');
		assert.equal(P.drawn(kid), false, `a child under ${JSON.stringify(cs)} is not drawn`);
		assert.equal(P.insidesSkipped(P.boxes(kid)[0]), true, `and nothing inside it can draw (${JSON.stringify(cs)})`);
	}
}

/* 7. the walk passes over display: contents ancestors and reads the box above them (FO-253 close round 2) */
{
	const { html, P } = install();
	const shell = child(html, 'div', { opacity: '0' }, { className: 'app-shell' });
	const contents = child(shell, 'div', { display: 'contents' });
	const kid = child(contents, 'span');
	assert.equal(P.boxes(kid).length, 1, 'the child holds a box');
	assert.equal(P.hiddenBox(P.boxes(kid)[0]), true, 'K7: an opacity-0 ancestor is seen THROUGH a display: contents ancestor');
	assert.equal(P.drawn(contents), false, 'so the contents part is not drawn either');
}

/* 8. visibility is not inherited by this helper: a descendant that sets visibility back to visible is drawn, which is the
   case row (1)'s own style read looks for (a top layer, or a stronger rule inside a visibility-hidden hide) */
{
	const { html, P } = install();
	const hidden = child(html, 'div', { visibility: 'hidden' });
	const back = child(hidden, 'span', { visibility: 'visible' });
	assert.equal(P.drawn(back), true, 'K7: a descendant set back to visible under a visibility: hidden ancestor is DRAWN');
	assert.equal(P.drawn(hidden), false, 'the ancestor itself is not');
}

/* 9. a display: contents part at opacity 0 whose only rendered box is its own ::after: it is DRAWN by that pseudo (the
   part's own opacity is not consulted for the pseudo, which is why 60-ui-core.js marks the part data-o55-contents and
   hides its ::before/::after) */
{
	const { html, P } = install();
	const n = child(html, 'div', { display: 'contents', opacity: '0' }, { id: 'pm56-layers' });
	pseudoOf(n, '::after', { content: '""', display: 'block' });
	const pseudoBox = P.boxes(n).find((b) => b.pseudo === '::after');
	assert.ok(pseudoBox, 'the ::after is a box');
	assert.equal(P.drawn(n), true, 'K7: a contents part at opacity 0 with a rendered ::after is DRAWN, by the pseudo');
	assert.equal(P.hiddenBox(pseudoBox), false, 'the pseudo\'s own style is what hides it');
	pseudoOf(n, '::after', { content: '""', display: 'block', visibility: 'hidden' });
	assert.equal(P.hiddenBox(P.boxes(n).find((b) => b.pseudo === '::after')), true, 'and a pseudo at visibility: hidden hides it');
}

console.log('PASS painted-boxes: a display: contents part draws by its children and its rendered pseudos (its own opacity hides nothing), a box above them is seen through it, and visibility set back to visible is drawn (VIBE-KITREAD K7)');
