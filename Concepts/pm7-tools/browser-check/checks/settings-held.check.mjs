import { frames, goPage, listPages } from '../helpers/settings-pages.mjs';

const OVER = [
	'.drawer-wrap:not([data-closing])',
	'.overlay:not([data-closing])',
	'[data-pmw-overlay]:not([aria-hidden="true"])',
	'.pipe-pop',
].join(', ');
const action = id => '[data-action="pm51-' + id + '"]';
const PANELS = [
	['commands', action('commands-open')],
	['editor-runtime', action('o55-editor-customize')],
	['editor-runtime', action('o55-terminal-customize')],
	['app-input', '.pipe-open'],
	['source-manager', action('source-git-setup')],
	['source-manager', action('source-protected')],
	['settings-transfer', 'button:has-text("Save to a file")'],
	['backup', 'button:has-text("Test Recovery Kit")'],
];
const VISITED = ['notifications', 'project-settings'];
const KEPT = [['[data-pmu-prewarm]', 'the Usage board that is kept built for its next open']];
const SMALLEST = 20;

const DETACHED = `function (kept, smallest) {
	const roots = new Set();
	for (const node of this) {
		if (Object.hasOwn(node, 'constructor') || node.nodeType === 2 || node.isConnected) continue;
		const root = node.getRootNode({ composed: true });
		if (root.ownerDocument === document) roots.add(root);
	}
	const held = [];
	for (const root of roots) {
		const walker = document.createTreeWalker(root, NodeFilter.SHOW_ALL);
		let nodes = 1;
		while (walker.nextNode()) nodes++;
		const box = root.nodeType === 1 ? root : root.firstElementChild;
		if (nodes < smallest || (box && kept.some(selector => box.matches(selector)))) continue;
		held.push(nodes + ' ' + (box ? box.tagName.toLowerCase() + '.' + String(box.getAttribute('class')).trim().replace(/\\s+/g, '.') : root.nodeName));
	}
	return held.sort((a, b) => parseInt(b, 10) - parseInt(a, 10));
}`;

async function detached(t) {
	const session = await t.page.context().newCDPSession(t.page);
	try {
		for (let i = 0; i < 3; i++) await session.send('HeapProfiler.collectGarbage');
		const prototype = await session.send('Runtime.evaluate', { expression: 'Node.prototype', objectGroup: 'held' });
		const { objects } = await session.send('Runtime.queryObjects', { prototypeObjectId: prototype.result.objectId, objectGroup: 'held' });
		const { result, exceptionDetails } = await session.send('Runtime.callFunctionOn', { objectId: objects.objectId, functionDeclaration: DETACHED,
			arguments: [{ value: KEPT.map(([selector]) => selector) }, { value: SMALLEST }], returnByValue: true, objectGroup: 'held' });
		if (exceptionDetails) throw new Error(exceptionDetails.exception?.description || exceptionDetails.text);
		await session.send('Runtime.releaseObjectGroup', { objectGroup: 'held' });
		return result.value;
	} finally {
		await session.detach();
	}
}

async function openAt(f, pages, ws, selector) {
	for (const page of pages.filter(p => p.ws === ws)) {
		await goPage(f, page);
		const opener = f.locator(`[data-continuous-workspace-body="${ws}"]`).locator(selector).locator('visible=true').first();
		if (await opener.count()) { await opener.click(); return; }
	}
	throw new Error(`No opener ${selector} on the ${ws} pages`);
}

async function settled(f) {
	await f.waitForFunction(() => !(window.PM_BUSY && window.PM_BUSY()) && !document.querySelector('.tab-swap-a, .tab-swap-b, .o55-leaving, [data-closing]'));
	await f.evaluate(() => window.PM_HOVER_TAG_CONTROLLER.whenIdle());
	await f.evaluate(() => new Promise(done => requestIdleCallback(() => requestIdleCallback(done))));
	await frames(f);
}

export const tests = {
	async 'Closed panels and pages left behind are let go'(t) {
		await t.viewport(1440, 900);
		await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open({ sandbox: false });
		await f.locator('#tab-settings').click();
		await f.locator('#panel-settings.active .domain-link').first().waitFor({ state: 'visible' });
		const pages = await listPages(f, [...new Set([...PANELS.map(([ws]) => ws), ...VISITED])]);
		for (const [ws, selector] of PANELS) {
			await openAt(f, pages, ws, selector);
			await f.locator(OVER).first().waitFor({ state: 'visible' });
			await settled(f);
			await t.page.keyboard.press('Escape');
			await f.locator(OVER).first().waitFor({ state: 'hidden' });
			await settled(f);
		}
		for (const page of pages.filter(p => VISITED.includes(p.ws))) await goPage(f, page);
		await goPage(f, pages[0]);
		await f.locator('#pm-settings-root .domain-link').first().click();
		await settled(f);
		const held = await detached(t);
		await t.check('No removed tree of ' + SMALLEST + ' nodes or more is still held', held.length === 0,
			held.length + ' held: ' + held.slice(0, 12).join(' | '));
	},
};
