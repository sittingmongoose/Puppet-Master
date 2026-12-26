export function endTraceRecorder() {
	const log = window.__endTrace = { frames: [], writes: [], inputs: [], place: [], on: true };
	const view = () => document.querySelector('#pm-settings-root #settings-document');
	const caller = () => new Error().stack.split('\n').slice(4, 6).map((line) => line.trim().replace(/\(?(?:about|https?|file|blob)[^)]*?:(\d+):(\d+)\)?$/, '$1:$2').replace(/^at /, '')).join(' < ');
	const nameOf = (node) => node && (node.id || node.dataset?.sectionId || node.dataset?.workspaceBlock || node.tagName);
	const wrote = (how, node, asked, before, after) => { if (log.on) log.writes.push({ at: performance.now(), how, on: nameOf(node), asked, before, after, by: caller() }); };
	for (const method of ['scrollTo', 'scroll', 'scrollBy', 'scrollIntoView']) {
		const real = Element.prototype[method];
		Element.prototype[method] = function (...args) {
			const sc = view(), ours = this === sc || (method === 'scrollIntoView' && !!sc?.contains(this)), before = ours ? sc.scrollTop : null;
			const out = real.apply(this, args);
			if (ours) wrote(method, this, typeof args[0] === 'object' ? args[0]?.top : args[1] ?? args[0], before, sc.scrollTop);
			return out;
		};
	}
	const top = Object.getOwnPropertyDescriptor(Element.prototype, 'scrollTop');
	Object.defineProperty(Element.prototype, 'scrollTop', { configurable: true, get: top.get, set(value) {
		const ours = this === view(), before = ours ? top.get.call(this) : null;
		top.set.call(this, value);
		if (ours) wrote('scrollTop=', this, value, before, top.get.call(this));
	} });
	const focus = HTMLElement.prototype.focus;
	HTMLElement.prototype.focus = function (...args) {
		const sc = view(), before = sc?.scrollTop;
		focus.apply(this, args);
		if (sc && sc.scrollTop !== before) wrote('focus', this, null, before, sc.scrollTop);
	};
	const heard = (kind) => () => log.inputs.push({ at: performance.now(), kind });
	window.addEventListener('keydown', heard('key'), true);
	window.addEventListener('wheel', heard('wheel'), { capture: true, passive: true });
	if (window.__lab) window.__lab(`(() => { const real = { capture: PLACE.capture, correct: PLACE.correct }; const read = (why) => { const sc = o55pScroller(), a = PLACE.anchor, el = a && !a.top && a.el; return { at: performance.now(), why, mode: PLACE.mode, scrollTop: sc.scrollTop, viewTop: sc.getBoundingClientRect().top, anchor: el ? el.id : null, stored: a && a.offset, offsetSum: el ? o55pTop(el, sc) : null, exact: el ? el.getBoundingClientRect().top - sc.getBoundingClientRect().top : null }; }; PLACE.capture = function (...args) { const out = real.capture.apply(this, args); if (window.__endTrace.on) window.__endTrace.place.push(read('capture')); return out; }; PLACE.correct = function () { if (!window.__endTrace.on) return real.correct.apply(this); const before = read('before correct'); real.correct.apply(this); const after = read('after correct'); if (before.scrollTop !== after.scrollTop) window.__endTrace.place.push(before, after); }; })()`);
	const sample = () => {
		const sc = view();
		if (!sc) return;
		const box = sc.getBoundingClientRect(), rows = {};
		for (const node of sc.querySelectorAll('.setting-list > .setting-row[id], .settings-section[data-section-id], .workspace-block[id]')) {
			const own = node.getBoundingClientRect();
			if (!own.height || own.bottom <= box.top || own.top >= box.bottom || node.closest('details:not([open])')) continue;
			let slide = 0, offsetSum = -sc.scrollTop;
			for (let n = node; n && n !== sc; n = n.parentElement) { const { transform } = getComputedStyle(n); if (transform !== 'none') slide += new DOMMatrixReadOnly(transform).m42; }
			for (let n = node; n; n = n.offsetParent) offsetSum += n.offsetTop;
			for (let n = sc; n; n = n.offsetParent) offsetSum -= n.offsetTop;
			rows[node.id || node.dataset.sectionId] = [own.top - slide - box.top, offsetSum, own.height];
		}
		log.frames.push({ at: performance.now(), scrollTop: sc.scrollTop, scrollHeight: sc.scrollHeight, clientHeight: sc.clientHeight, viewTop: box.top, zoom: getComputedStyle(document.body).zoom, mode: window.__lab?.('PLACE.mode'), heard: window.__pscPasses || 0, rows });
	};
	const beforePaint = document.createElement('div');
	beforePaint.style.cssText = 'position:fixed;left:0;top:2px;width:1px;height:1px;visibility:hidden;pointer-events:none';
	document.body.append(beforePaint);
	let nudges = 0;
	new ResizeObserver(() => {
		if (!log.on) return;
		sample();
		requestAnimationFrame(() => { beforePaint.style.width = `${(nudges++ % 2) ? 1 : 2}px`; });
	}).observe(beforePaint);
}
export function endTraceReport() {
	const log = window.__endTrace;
	log.on = false;
	const last = log.inputs.at(-1);
	if (!last) return ['no input was heard'];
	const ms = (at) => Math.round((at - last.at) * 10) / 10, exact = (value) => Math.round(value * 10000) / 10000;
	const frames = log.frames.filter((frame) => frame.at >= last.at - 40);
	const head = ({ rows, at, ...frame }) => ({ ms: ms(at), ...frame });
	const changes = [];
	for (let i = 1; i < frames.length && changes.length < 40; i++) {
		const was = frames[i - 1], now = frames[i], moved = [];
		for (const [id, [top, offsetSum, height]] of Object.entries(now.rows)) {
			const old = was.rows[id];
			if (old && Math.abs(top - old[0]) > 0.05) moved.push({ id, top: [exact(old[0]), exact(top)], offsetSum: [exact(old[1]), exact(offsetSum)], height: [exact(old[2]), exact(height)] });
		}
		if (!moved.length && now.scrollTop === was.scrollTop && now.mode === was.mode) continue;
		changes.push({ was: head(was), now: head(now), rowsMoved: moved.length, by: [...new Set(moved.map((row) => exact(row.top[1] - row.top[0])))].slice(0, 6), first: moved.slice(0, 2) });
	}
	const since = (list) => list.filter((entry) => entry.at >= last.at - 100).slice(0, 60).map((entry) => ({ ...entry, at: ms(entry.at) }));
	return [`last input ${last.kind}, ${frames.length} frames`, `writes ${JSON.stringify(since(log.writes))}`, `place ${JSON.stringify(since(log.place))}`, ...changes.map((change) => `change ${JSON.stringify(change)}`)];
}
