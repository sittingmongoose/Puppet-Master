// browser-check config for the Projects concept (Split v3), a runtime layer over PMConcept7.
//   python3 Concepts/projects-redesign/opus-5.5/tools/build_standalone.py <dir>      (writes <dir>/projects-concepts.html)
//   browser-check run Concepts/projects-redesign/opus-5.5/tools/checks --set page=<dir>/projects-concepts.html
// The single file carries PMConcept7 in the review page's frame (#pm7, srcdoc), so it opens as file:// with no server.
// Every helper below reaches into that frame; the review strip stays outside it, as it does for Jared.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

export const LOOKS = ['basic', 'friendly', 'retro', 'glass', 'nier'].flatMap((f) => [`${f}-dark`, `${f}-light`]);

function integratedMoment(name) {
	const { emit, np, split } = window.PJX;
	const entry = {
		agent: { text: 'https://github.com/maplecraft/plant-journal' },
		contribute: { text: 'https://github.com/maplecraft/plant-journal' },
		foundonline: { way: 'folder', folder: '~/Code/budget-tracker' },
		gamejam: { way: 'folder', folder: '~/Code/game-jam' },
		newdevice: { way: 'device', device: 'office' },
	}[name];
	if (entry) {
		emit('need-new', { ...entry, fresh: true });
		if (name === 'agent') {
			const s = split.session();
			np.set(s, 'backup.dest', 'gdrive', true);
			s.ui.agent = { allowed: false };
			s.ui.open = null;
			s.ui.entered = true;
			s.changed();
		}
		return;
	}
	if (name === 'fromchat' || name === 'chatmove') {
		emit('need-chat', { id: 'chat-printer', kind: name === 'fromchat' ? 'chooser' : 'move' });
		return;
	}
	if (name === 'backupsetup') {
		emit('need-backup', { id: 'docs-site', step: 'setup' });
		return;
	}
	const project = { work: 'tastebook', photosorter: 'photo-sorter' }[name];
	if (!project) throw new Error(`unknown integrated Projects moment ${name}`);
	split.select(project, { focus: 'page' });
	const plate = document.querySelector(`#pjxc [data-plate="${name === 'work' ? 'work' : 'online'}"]`);
	plate?.scrollIntoView({ block: 'nearest' });
}

export default (ctx) => {
	const page = ctx.args.page;
	if (!page) throw new Error('pass --set page=<dir>/projects-concepts.html (build it with tools/build_standalone.py <dir>)');
	const url = /^[a-z][a-z0-9+.-]+:/i.test(page) ? page : pathToFileURL(path.resolve(page)).href;
	if (/^file:/.test(url) && !fs.existsSync(new URL(url))) throw new Error(`no built page at ${page}`);
	const integrated = ctx.args.integrated === '1';
	ctx.log(`page ${url}`);
	let cb = 0;
	return {
		name: 'projects-concept',
		pageUrl: url,
		isolate: true,
		viewport: { width: 1920, height: 1080 },
		testTimeoutMs: 600000,
		lateWorkMs: 3000,
		consoleErrors: { fail: true, allow: [] },
		failedRequests: { fail: false },
		helpers: {
			/* Load the review page fresh, wait for the layer to answer, and return PMConcept7's frame (a Playwright Frame). */
			async open(t, { width = null, reduced = true, currentPage = null } = {}) {
				// P-J1113-T1: reduced:false used to skip emulate. The previous test's reduce stays on
				// run.media, and the next goto puts it back, so "without Reduced Motion" still ran reduced.
				await t.emulate({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
				if (integrated) {
					await t.goto(`${url}${url.includes('?') ? '&' : '?'}o55=off&cb=${Date.now()}-${++cb}`, { settleMs: 200 });
					const f = t.page;
					await f.waitForFunction(() => window.PJX?.booted && window.PJX?.split && window.PM_PAGES?.current, null, { timeout: 60000 });
					if (width) await t.app.width(t, width);
					if (currentPage !== 'boot') {
						const name = currentPage || 'projects';
						await t.app.page(t, f, name);
						await f.locator(name === 'projects' ? '#panel-projects.active #pjxc' : `#panel-${name}.active`).waitFor({ state: 'visible' });
					}
					return f;
				}
				await t.goto(`${url}${url.includes('?') ? '&' : '?'}cb=${Date.now()}-${++cb}`, { settleMs: 200 });
				await t.until('layer ready', () => !!(window.PJX_HOST && window.PJX_HOST.isLive()), null, { timeout: 90000, hard: true });
				if (width) await t.page.selectOption('#width', String(width));
				const f = t.page.frame({ name: 'pm7' }) || t.page.frames().find((x) => x !== t.page.mainFrame());
				await f.waitForFunction(() => !!(window.PJX && window.PJX.split && document.querySelector('#pjxc')), null, { timeout: 60000 });
				return f;
			},
			frame(t) { return integrated ? t.page : t.page.frames().find((x) => x !== t.page.mainFrame()); },
			/* a real mouse press on a control inside PMConcept7's frame. The frame keeps animating (the chat's working card,
			   Home's live readings), so Playwright's two-still-frames wait never settles there: press it the way a person does */
			async click(t, f, sel, o = {}) {
				const l = typeof sel === 'string' ? f.locator(sel, o.hasText ? { hasText: o.hasText } : undefined).first() : sel;
				// (noScroll: menus and the title bar, which a scroll would move or close)
				if (!o.noScroll) {
					// The shared click is private. Match its rule: move only ancestors that hide
					// the target. Repeat for sticky cards whose box stays put until their boundary.
					await l.evaluate((e) => {
						for (let a = e.parentElement; a; a = a.parentElement) {
							const s = getComputedStyle(a);
							for (let i = 0; i < 8; i++) {
								const r = e.getBoundingClientRect(), b = a.getBoundingClientRect();
								const footer = document.getElementById('pm7GlobalStatusBar')?.getBoundingClientRect();
								const xCenter = r.left + r.width / 2;
								const lowerEdge = footer?.height > 0 && footer.top >= 0 && footer.bottom >= innerHeight - 1
									&& xCenter >= footer.left && xCenter <= footer.right ? footer.top : innerHeight;
								const top = Math.max(0, b.top + a.clientTop), bottom = Math.min(lowerEdge, b.top + a.clientTop + a.clientHeight);
								const left = Math.max(0, b.left + a.clientLeft), right = Math.min(innerWidth, b.left + a.clientLeft + a.clientWidth);
								const dy = /auto|scroll|hidden/.test(s.overflowY) && a.scrollHeight > a.clientHeight ? (r.top < top ? r.top - top : r.bottom > bottom ? r.bottom - bottom : 0) : 0;
								const dx = /auto|scroll|hidden/.test(s.overflowX) && a.scrollWidth > a.clientWidth ? (r.left < left ? r.left - left : r.right > right ? r.right - right : 0) : 0;
								if (!dx && !dy) break;
								const x = a.scrollLeft, y = a.scrollTop;
								a.scrollBy({ left: dx, top: dy, behavior: 'instant' });
								if (a.scrollLeft === x && a.scrollTop === y) break;
								if (dy && a.scrollTop !== y && Math.abs(e.getBoundingClientRect().top - r.top) < 1) {
									a.scrollBy({ top: Math.sign(dy) * a.clientHeight, behavior: 'instant' });
								}
							}
						}
					}).catch(() => {});
					await t.page.waitForTimeout(80);
				}
				if (o.noScroll) await f.evaluate(() => { document.documentElement.scrollTop = 0; document.body.scrollTop = 0; }).catch(() => {});
				await t.quickClick(l, { hover: o.hover == null ? 90 : o.hover });
				// the app shell never scrolls itself: put its root back where a person sees it
				if (!o.noScroll) await f.evaluate(() => { document.documentElement.scrollTop = 0; document.body.scrollTop = 0; }).catch(() => {});
				await t.page.waitForTimeout(o.wait == null ? 200 : o.wait);
			},
			/* a checkbox is pressed where a person presses it: on its label */
			async tick(t, f, key) { await t.app.click(t, f, `label:has(> input[data-c-key="${key}"])`); },
			/* wait for a condition inside PMConcept7's frame (t.until looks at the top page) */
			async until(t, f, name, fn, arg, timeout = 20000) {
				const ok = await f.waitForFunction(fn, arg, { timeout }).then(() => true).catch(() => false);
				return t.check(name, ok, ok ? '' : 'not true within ' + timeout + ' ms');
			},
			async menuPick(t, f, text) { await t.app.click(t, f, '.pmr-menu.is-open [role="menuitem"]', { hasText: text, wait: 350, noScroll: true }); },
			/* the review strip's own controls (outside the frame) */
			async moment(t, name) {
				if (integrated) await t.page.evaluate(integratedMoment, name);
				else await t.page.selectOption('#moment', name);
				await t.page.waitForTimeout(250);
			},
			async act(t, name) {
				if (integrated && name === 'new') {
					await t.app.click(t, t.page, t.page.locator('[data-c-key="lib:new"]:visible, [data-c-key="h:new"]:visible').first());
				} else if (integrated) throw new Error(`unknown integrated Projects action ${name}`);
				else await t.page.click(`.pc-bar [data-act="${name}"]`);
				await t.page.waitForTimeout(250);
			},
			async width(t, width) {
				if (integrated) await t.viewport(Number(width || 1920), t.page.viewportSize().height);
				else await t.page.selectOption('#width', String(width));
			},
			async scenario(t, scenario) {
				if (integrated) await t.page.evaluate((x) => window.PJX.setScenario(x), scenario);
				else await t.page.selectOption('#scenario', scenario);
			},
			async page(t, f, name) { await f.evaluate((n) => window.PM_PAGES && window.PM_PAGES.go(n), name); await t.page.waitForTimeout(350); },
			/* one of the ten looks through the strip's Look menu (PMConcept7's own theme menu inside) */
			async look(t, name) {
				if (integrated) {
					await t.page.evaluate(async (look) => {
						const [family, mode] = look.split('-'), opts = { persist: false };
						if (family === 'nier') {
							window.PM_THEME.setMode(mode, opts);
							await window.PM_NIER.set(true, opts);
						} else {
							if (window.PM_NIER?.on()) await window.PM_NIER.set(false, opts);
							window.PM_THEME.set(look, opts);
						}
					}, name);
					await t.page.waitForFunction((look) => window.PJX.look() === look && !window.PM_LOOK_COVERED?.(), name, { timeout: 20000 });
				} else {
					await t.page.selectOption('#look', name);
					await t.page.waitForFunction(() => !document.getElementById('look').disabled, null, { timeout: 20000 }).catch(() => {});
				}
				await t.page.waitForTimeout(400);
			}
		}
	};
};
