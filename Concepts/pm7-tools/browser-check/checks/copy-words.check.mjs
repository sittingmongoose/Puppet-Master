const MODES = ['takes', 'refuses', 'absent'];
const LAYER = '#pm-o55-onboarding .o55-layer:not(.o55-out)';
const SERVERS = '[data-continuous-workspace-body="servers"]';
const SOURCE = '[data-continuous-workspace-body="source-manager"]';
const DOCTOR = '[data-continuous-workspace-body="doctor"]';
const NOTHING = 'Nothing was copied: this window may not use your clipboard.';
const SANDBOX_FOCUS = /Permissions policy violation: focus-without-user-activation/;

const sleep = (f, ms) => f.waitForTimeout(ms);
const claimsCopy = (words) => /\bcopied\b/i.test(words.replaceAll(NOTHING, ''));

async function install(f) {
	await f.evaluate(() => {
		if (window.__copyWords) return;
		const seen = (window.__copyWords = { said: [], taken: [], tried: 0, mode: 'takes' });
		const note = (words) => { if (words) seen.said.push(String(words).replace(/\s+/g, ' ').trim()); };
		const notify = window.PM_TITLEBAR_NOTIFY;
		if (notify && typeof notify.push === 'function') {
			const push = notify.push.bind(notify);
			notify.push = (item, ...rest) => { note(typeof item === 'string' ? item : [item.title, item.body].filter(Boolean).join(' — ')); seen.severity = typeof item === 'string' ? '' : item.type || ''; return push(item, ...rest); };
		}
		const native_toast = window.toast;
		if (typeof native_toast === 'function') {
			window.toast = Object.assign((item, options, type) => { note(typeof item === 'string' ? item : [item.title, item.body].filter(Boolean).join(' — ')); seen.severity = (typeof item === 'string' ? type : item.severity || item.type) || ''; return native_toast(item, options, type); }, native_toast);
		}
		const toasts = '.o55-toast, .pmw-toast, .toast-stack .toast, [aria-live]:not(.o55-layer):not(body)';
		const read = (toast) => {
			if (!toast || toast.textContent.length >= 600) return;
			note(toast.matches('.toast-stack .toast') ? [...toast.children].map((child) => child.textContent).join(' — ') : toast.textContent);
		};
		new MutationObserver((records) => {
			for (const record of records) {
				const node = record.target.nodeType === 1 ? record.target : record.target.parentElement;
				read(node && node.closest && node.closest(toasts));
				for (const added of record.addedNodes) if (added.nodeType === 1) [added, ...added.querySelectorAll(toasts)].filter((e) => e.matches(toasts)).forEach(read);
			}
		}).observe(document.documentElement, { childList: true, characterData: true, subtree: true });
		const policy = { allowsFeature: () => true };
		Object.defineProperty(document, 'permissionsPolicy', { configurable: true, get: () => policy });
		const clipboards = {
			takes: { writeText: (text) => { seen.taken.push(String(text)); return Promise.resolve(); } },
			refuses: { writeText: () => { seen.tried++; return Promise.reject(new Error('clipboard refused')); } },
			absent: undefined,
		};
		Object.defineProperty(navigator, 'clipboard', { configurable: true, get: () => clipboards[seen.mode] });
		const native = document.execCommand.bind(document);
		const selected = () => {
			const field = document.activeElement;
			return field && 'selectionStart' in field && field.value ? field.value.slice(field.selectionStart, field.selectionEnd) : String(getSelection());
		};
		document.execCommand = (command, ...rest) => {
			if (command !== 'copy') return native(command, ...rest);
			if (seen.mode === 'takes') seen.taken.push(selected());
			if (seen.mode === 'refuses') seen.tried++;
			return seen.mode === 'takes';
		};
	});
}
const setMode = (f, mode) => f.evaluate((mode) => { __copyWords.mode = mode; __copyWords.said.length = 0; __copyWords.taken.length = 0; __copyWords.tried = 0; }, mode);
const heard = (f) => f.evaluate(() => ({ said: [...new Set(__copyWords.said)], taken: __copyWords.taken.slice(), tried: __copyWords.tried, severity: __copyWords.severity || '' }));

const sheets = (f) => f.evaluate(() => [...document.querySelectorAll('.drawer-wrap:not([data-closing]) .pm51-panel-title, .overlay .dialog-title')].filter((e) => e.getClientRects().length).map((e) => e.textContent.trim()));
const handBox = (f) => f.evaluate(() => {
	const box = [...document.querySelectorAll('.drawer-wrap:not([data-closing]) textarea[readonly][data-doctor-copybox]')].filter((e) => e.getClientRects().length).pop();
	if (!box) return null;
	const r = box.getBoundingClientRect();
	const top = document.elementFromPoint(r.left + r.width / 2, r.top + Math.min(r.height / 2, 30));
	const panel = box.closest('aside.drawer');
	return {
		value: box.value,
		title: panel.querySelector('.pm51-panel-title').textContent.trim(),
		words: panel.innerText.replace(/\s+/g, ' '),
		onTop: top === box || box.contains(top),
		selected: document.activeElement === box && box.selectionStart === 0 && box.selectionEnd === box.value.length,
	};
});
async function boxReady(f) {
	await f.waitForFunction(() => {
		const box = [...document.querySelectorAll('.drawer-wrap:not([data-closing]) textarea[data-doctor-copybox]')].pop();
		return !!box && document.activeElement === box && box.selectionEnd === box.value.length && box.closest('.drawer-wrap').classList.contains('is-settled');
	}, null, { timeout: 4000 }).catch(() => {});
}
async function closeSheets(f, page) {
	for (let i = 0; i < 6 && (await sheets(f)).length; i++) {
		await page.keyboard.press('Escape');
		await sleep(f, 450);
	}
}

async function settingsPage(t) {
	await t.viewport(1440, 900);
	const sandbox = t.app.sandboxed(false);
	await t.context.grantPermissions(['clipboard-read', 'clipboard-write']).catch(() => {});
	const f = await t.app.open({ settleMs: 1500, sandbox });
	await f.locator('#tab-settings').click();
	await f.waitForSelector('#pm-settings-root .domain-link[data-domain="system"]', { timeout: 15000 });
	await install(f);
	return f;
}
async function serversTab(f, tab) {
	await f.evaluate(() => PM51.go('system', 'servers'));
	const button = f.locator(`[role="tab"][data-action="pm51-tab"][data-manager="servers"][data-tab="${tab}"]`).first();
	await button.waitFor({ timeout: 15000 });
	await sleep(f, 700);
	await button.click();
	await sleep(f, 700);
}
async function sourceTab(f, tab) {
	await f.evaluate(() => PM51.go('source', 'source-manager'));
	const button = f.locator(`[role="tab"][data-manager="source-manager"][data-tab="${tab}"]`).first();
	await button.waitFor({ timeout: 15000 });
	await sleep(f, 900);
	await button.click();
	await sleep(f, 900);
}
async function doctor(f) {
	await f.evaluate(() => PM51.go('system', 'doctor'));
	await f.locator(`${DOCTOR}[data-workspace-mounted="true"]`).first().waitFor({ timeout: 15000 });
	await sleep(f, 900);
}
async function click(locator) {
	await locator.scrollIntoViewIfNeeded();
	await locator.click();
}

async function judgeSetting(t, f, { name, open, press, what, closes }) {
	let copied = '';
	for (const mode of MODES) {
		await closeSheets(f, t.page);
		await open();
		await setMode(f, mode);
		const under = closes ? [] : await sheets(f);
		await press();
		if (mode !== 'takes') await boxReady(f);
		await sleep(f, 500);
		const got = await heard(f);
		const box = await handBox(f);
		const claimed = got.said.filter(claimsCopy);
		if (mode === 'takes') {
			copied = got.taken[0] || '';
			await t.check(`${name}, clipboard takes it: the text is on the clipboard`, got.taken.length === 1 && !!copied, JSON.stringify(got));
			await t.check(`${name}, clipboard takes it: "copied" is said`, claimed.length >= 1, JSON.stringify(got.said));
			await t.check(`${name}, clipboard takes it: no box to copy by hand`, !box, box && box.title);
			continue;
		}
		await t.check(`${name}, clipboard ${mode}: nothing says it was copied`, !claimed.length, JSON.stringify(got.said));
		await t.check(`${name}, clipboard ${mode}: a box says so and holds the text, selected and on top`, !!box && box.value === copied && box.title === `Copy the ${what} yourself` && box.words.includes(NOTHING) && box.onTop && box.selected, JSON.stringify(box));
		if (!box) continue;
		if (mode === 'refuses') await f.locator('.drawer-wrap:not([data-closing]) aside.drawer .pm51-panel-foot .btn', { hasText: 'Done' }).last().click();
		else await t.page.keyboard.press('Escape');
		await sleep(f, 600);
		const left = await sheets(f);
		await t.check(`${name}, clipboard ${mode}: ${mode === 'refuses' ? 'Done' : 'Escape'} closes the box and leaves what was open`, !(await handBox(f)) && JSON.stringify(left) === JSON.stringify(under), JSON.stringify({ under, left }));
	}
}

const SETTINGS = {
	'Servers: Copy public key on a key row': (f, page) => ({
		what: 'public key',
		open: () => serversTab(f, 'servers'),
		press: () => click(f.locator(`${SERVERS} [data-action="pm51-servers-copy-text"]`, { hasText: 'Copy public key' }).first()),
	}),
	'Servers: Copy inside a key’s details': (f) => ({
		what: 'public key',
		open: async () => {
			await serversTab(f, 'servers');
			await click(f.locator(`${SERVERS} .o55-srv-keys [aria-label^="More for "]`).first());
			await sleep(f, 500);
			await f.locator('.pm51-menu-item', { hasText: 'Details' }).first().click();
			await sleep(f, 900);
		},
		press: () => f.locator('.drawer-wrap:not([data-closing]) [data-action="pm51-servers-copy-text"]').first().click(),
	}),
	'Servers: Copy link while pairing a device': (f) => ({
		what: 'link',
		open: async () => {
			await serversTab(f, 'devices');
			await click(f.locator(`${SERVERS} [data-action="pm51-servers-pair"]`).first());
			await sleep(f, 900);
		},
		press: () => f.locator('.overlay [data-action="pm51-servers-pair-copy"]').first().click(),
	}),
	'Source Control: Copy link on a service': (f) => ({
		what: 'link',
		open: () => sourceTab(f, 'services'),
		press: async () => {
			await click(f.locator(`${SOURCE} .pm51-detail-actions [aria-label="More actions"]`).first());
			await sleep(f, 500);
			await f.locator('.pm51-menu-item', { hasText: 'Copy link' }).first().click();
		},
	}),
	'Source Control: Copy link beside the pipelines': (f) => ({
		what: 'link',
		open: () => sourceTab(f, 'actions'),
		press: () => click(f.locator(`${SOURCE} [data-action="pm51-source-open-external"]`).first()),
	}),
	'Source Control: Copy folder path on a worktree': (f) => ({
		what: 'folder path',
		open: () => sourceTab(f, 'repos'),
		press: async () => {
			await click(f.locator(`${SOURCE} [data-action="pm51-source-worktree-menu"]`).first());
			await sleep(f, 500);
			await f.locator('.pm51-menu-item', { hasText: 'Copy folder path' }).first().click();
		},
	}),
	'Settings row details: copy the setting name': (f) => ({
		what: 'setting name',
		open: async () => {
			await sourceTab(f, 'repos');
			await f.evaluate(() => {
				const button = [...document.querySelectorAll('[data-action="setting-details"]')].find((e) => e.getClientRects().length);
				button.click();
			});
			await sleep(f, 900);
			await f.evaluate(() => { const fold = document.querySelector('.o55-insp-tech'); if (fold) fold.open = true; });
		},
		press: () => click(f.locator('[data-action="o55-copy-id"]').filter({ visible: true }).first()),
	}),
	'Doctor: Copy checkup summary': (f) => ({
		what: 'checkup summary',
		open: async () => {
			await doctor(f);
			const button = f.locator('[data-action="pm51-doctor-copy"]').first();
			if (await button.isVisible()) return;
			await button.evaluate((e) => e.closest('details:not([open])').querySelector(':scope > summary').click());
			await sleep(f, 300);
		},
		press: () => click(f.locator('[data-action="pm51-doctor-copy"]').first()),
	}),
	'Doctor: Copy support details': (f) => ({
		what: 'support details',
		closes: true,
		open: async () => {
			await doctor(f);
			const collect = f.locator(`${DOCTOR} button`, { hasText: 'Collect support details' }).first();
			if (!(await collect.isVisible())) await collect.evaluate((e) => e.closest('details:not([open])').querySelector(':scope > summary').click());
			await sleep(f, 300);
			await click(collect);
			await f.locator('.drawer-wrap:not([data-closing]) aside.drawer[aria-label="Support details"]').last().waitFor({ state: 'visible', timeout: 6000 });
			await sleep(f, 600);
		},
		press: () => f.locator('.drawer-wrap:not([data-closing]) .pm51-panel-foot .btn.primary', { hasText: 'Copy support details' }).last().click(),
	}),
};

export const tests = {};
for (const [name, make] of Object.entries(SETTINGS)) {
	tests[`${name}: says copied only when the clipboard took it`] = async (t) => {
		const f = await settingsPage(t);
		await judgeSetting(t, f, { name, ...make(f, t.page) });
	};
}

const sandboxConsole = async (t) => {
	if (t.app.sandboxed(false)) await t.noConsoleErrors('console (sandbox focus policy)', { allow: [SANDBOX_FOCUS] });
};

async function setupPage(t, screen) {
	await t.viewport(1440, 900);
	const f = await t.app.open({ onboarding: true, query: `o55=screen=${screen}`, sandbox: t.app.sandboxed(false) });
	await f.waitForSelector(LAYER, { timeout: 20000 });
	await sleep(f, 1500);
	await install(f);
	return f;
}
async function step(f, action, arg) {
	const selector = `${LAYER} [data-o55-do="${action}"]${arg ? `[data-arg="${arg}"]` : ''}`;
	await f.locator(selector).first().click({ timeout: 20000 });
	await sleep(f, 900);
}
async function readableOnScreen(f, words) {
	await f.waitForFunction(() => !document.querySelector('.o55-toast, .pmn-toast'), null, { timeout: 8000 }).catch(() => {});
	return f.evaluate((words) => {
		const layer = document.querySelector('#pm-o55-onboarding .o55-layer:not(.o55-out)') || document.body;
		return layer.innerText.replace(/\s+/g, ' ').includes(words);
	}, words);
}

const SETUP = {
	'Online copy sign-in: Copy address': { screen: 'online-signin', reach: async (f) => { await step(f, 'signIn'); await step(f, 'code'); }, button: ['copyPage'] },
	'AI account sign-in: Copy address': { screen: 'ai', reach: async (f) => { await step(f, 'signin', 'codex'); await step(f, 'noBrowser', 'codex'); }, button: ['copySigninPage', 'codex'] },
	'Free service sign-in: Copy address': { screen: 'ai-none', reach: async (f) => { await step(f, 'pick', 'free'); await step(f, 'next'); await step(f, 'route', 'free-openrouter'); await step(f, 'fnoBrowser', 'free-openrouter'); }, button: ['fcopyPage', 'free-openrouter'] },
};

const REFUSAL = `${NOTHING} Type this address into a browser on any device: `;
for (const [name, entry] of Object.entries(SETUP)) {
	for (const mode of MODES) {
		tests[`${name}, clipboard ${mode}: says copied only when the clipboard took it`] = async (t) => {
			const f = await setupPage(t, entry.screen);
			await entry.reach(f);
			await setMode(f, mode);
			await step(f, ...entry.button);
			const got = await heard(f);
			const claimed = got.said.filter(claimsCopy);
			if (mode === 'takes') {
				const address = (got.taken[0] || '').replace(/^https?:\/\//, '').replace(/\/$/, '');
				await t.check(`${name}, clipboard takes it: the address is on the clipboard and "copied" is said`, !!address && claimed.length === 1 && claimed[0].includes(address), JSON.stringify(got));
				return sandboxConsole(t);
			}
			const address = (got.said.find((words) => words.startsWith(REFUSAL)) || '').slice(REFUSAL.length);
			await t.check(`${name}, clipboard ${mode}: nothing says it was copied`, !claimed.length, JSON.stringify(got.said));
			await t.check(`${name}, clipboard ${mode}: the message says so and names the address`, !!address, JSON.stringify(got.said));
			await t.check(`${name}, clipboard ${mode}: the address is still readable once the message is gone`, !!address && (await readableOnScreen(f, address)), address);
			await sandboxConsole(t);
		};
	}
}

async function appPage(t) {
	await t.viewport(1440, 900);
	const f = await t.app.open({ settleMs: 1500, sandbox: t.app.sandboxed(false) });
	await install(f);
	return f;
}
const visible = (f, selector) => f.locator(selector).filter({ visible: true }).first();
const escape = async (t, f) => { await t.page.keyboard.press('Escape'); await sleep(f, 350); };
async function moreMenuWith(t, f, label) {
	const count = await f.locator('[aria-label="More"]').filter({ visible: true }).count();
	for (let i = 0; i < count; i++) {
		await f.locator('[aria-label="More"]').filter({ visible: true }).nth(i).click();
		await sleep(f, 400);
		const item = f.locator('[role="menuitem"]', { hasText: label }).filter({ visible: true }).first();
		if (await item.count()) return item;
		await escape(t, f);
	}
	throw new Error(`no More menu holds ${label}`);
}
const openPanel = async (f, spec) => {
	await f.locator('#tab-dashboard').click();
	await f.evaluate((spec) => PM_HOME.open(Object.assign({ mode: 'keep' }, spec)), spec);
	await sleep(f, 1500);
};

const ELSEWHERE = {
	'Work popover: Copy command': {
		success: /^Copied: /,
		typed: true,
		arrange: async (t, f) => {
			if (await visible(f, '[data-work-act="copy"]').count()) return;
			if (!(await visible(f, '[data-work-tab="processes"]').count())) {
				await visible(f, '[data-work-group] [data-status-action]').click();
				await sleep(f, 700);
			}
			await visible(f, '[data-work-tab="processes"]').click();
			await sleep(f, 500);
			if (await visible(f, '[data-work-act="copy"]').count()) return;
			await visible(f, '[data-work-x]').click();
			await sleep(f, 500);
		},
		press: (t, f) => visible(f, '[data-work-act="copy"]').click(),
	},
	'New Project sign-in: Copy address': {
		success: /Address copied|Copy address/,
		stays: true,
		typed: true,
		arrange: async (t, f) => {
			const link = f.locator('[data-c-key$=":copypage"]').filter({ visible: true });
			if (await link.count()) return;
			await f.locator('#tab-projects').click();
			await sleep(f, 1200);
			const key = async (name) => {
				await f.locator(`[data-c-key="${name}"]`).filter({ visible: true }).first().click();
				await sleep(f, 1000);
			};
			for (const name of ['lib:new', 'way:new', 'sec:online', 'online:mode:make', 'make1:change', 'disc:osvc-others']) await key(name);
			await f.getByText('Cloud or Data Center', { exact: true }).filter({ visible: true }).first().click();
			await sleep(f, 1000);
			await key('make1:go');
		},
		press: (t, f) => f.locator('[data-c-key$=":copypage"]').filter({ visible: true }).first().click(),
	},
	'Settings page options: Copy deep link': {
		success: /Deep link copied/,
		typed: true,
		arrange: async (t, f) => {
			await f.locator('#tab-settings').click();
			await f.evaluate(() => PM51.go('system', 'servers'));
			await sleep(f, 900);
			await f.locator('.page-options-btn').click();
			await sleep(f, 500);
		},
		press: (t, f) => f.locator('.popover button, .pm51-menu-item', { hasText: 'Copy deep link' }).filter({ visible: true }).first().click(),
	},
	'Orchestrator: the run id chip': {
		success: /Copied focused_run_id/,
		typed: true,
		arrange: async (t, f) => { await f.locator('#tab-orchestrator').click(); await sleep(f, 1000); },
		press: (t, f) => f.locator('#pm6OrchRunChip').click(),
	},
	'File menu: Copy path': {
		success: /^Copied /,
		typed: true,
		arrange: async (t, f) => {
			await f.locator('#tab-dashboard').click();
			if (!(await visible(f, '.fm-row[data-path]').count())) await visible(f, '[data-ab-id="files"]').click();
			await sleep(f, 800);
			if (!(await visible(f, '.fm-row[data-path="src/main.rs"]').count())) await visible(f, '.fm-row[data-path="src"]').click();
			await sleep(f, 500);
			await visible(f, '.fm-row[data-path="src/main.rs"]').click({ button: 'right' });
			await sleep(f, 500);
		},
		press: async (t, f) => {
			await visible(f, '#fileContextMenu :text-is("Copy path")').hover();
			await sleep(f, 500);
			await f.locator('[data-demo-action="cmd.file.copy_path"]', { hasText: 'Copy relative path' }).filter({ visible: true }).first().click();
		},
	},
	'Editor tab: Copy path': {
		success: /Path copied/,
		typed: true,
		arrange: (t, f) => openPanel(f, { kind: 'editor', path: 'src/main.rs' }),
		press: async (t, f) => (await moreMenuWith(t, f, 'Copy path')).click(),
	},
	'Plan: Copy Markdown': {
		success: /Markdown copied/,
		arrange: (t, f) => openPanel(f, { kind: 'plan', state: { plan: 'ap-index' } }),
		press: (t, f) => visible(f, '[aria-label="Copy Markdown"]').click(),
	},
	'Document: Copy': {
		success: /Copied /,
		arrange: (t, f) => openPanel(f, { kind: 'document', id: 'wonder-source:latest-query-fence', label: 'Latest-query fence' }),
		press: (t, f) => visible(f, '.pmw-hbtn[aria-label="Copy"]').click(),
	},
	'Chat: copy a message': {
		success: /Message copied/,
		refusal: /Copy unavailable/,
		tick: '[data-action="copy-message"].is-copied',
		arrange: async (t, f) => { await f.locator('#tab-dashboard').click(); await sleep(f, 1200); },
		press: async (t, f) => {
			const message = f.locator('.message', { has: f.locator('[data-action="copy-message"]') }).last();
			await message.scrollIntoViewIfNeeded();
			await message.hover();
			await t.quickClick(message.locator('[data-action="copy-message"]'));
		},
	},
	'Terminal: copy a selection': {
		success: /^Copied$/,
		silent: true,
		arrange: async (t, f) => {
			await openPanel(f, { kind: 'terminal', id: 'terminal:t2' });
			const screen = visible(f, '.pmt-body');
			const box = await screen.boundingBox();
			await t.page.mouse.move(box.x + 20, box.y + box.height / 3);
			await t.page.mouse.down();
			await t.page.mouse.move(box.x + 320, box.y + box.height / 3, { steps: 6 });
			await t.page.mouse.up();
			await sleep(f, 300);
		},
		press: (t) => t.page.keyboard.press('Control+Shift+C'),
	},
};

for (const [name, entry] of Object.entries(ELSEWHERE)) {
	tests[`${name}: says copied only when the clipboard took it`] = async (t) => {
		const f = await appPage(t);
		let copied = '';
		for (const mode of MODES) {
			await entry.arrange(t, f);
			await setMode(f, mode);
			await entry.press(t, f);
			await sleep(f, 500);
			const ticks = entry.tick ? await f.locator(entry.tick).count() : 0;
			const got = await heard(f);
			const claimed = got.said.filter((words) => entry.success.test(words) && claimsCopy(words));
			if (mode === 'takes') {
				copied = got.taken[0] || '';
				await t.check(`${name}, clipboard takes it: "copied" is said`, claimed.length >= 1, JSON.stringify(got));
				if (entry.tick) await t.check(`${name}, clipboard takes it: the button shows its tick`, ticks === 1, String(ticks));
			} else {
				if (mode === 'refuses') await t.check(`${name}, clipboard refuses: the clipboard was asked`, got.tried > 0, JSON.stringify(got));
				await t.check(`${name}, clipboard ${mode}: nothing says it was copied`, !got.said.some(claimsCopy), JSON.stringify(got.said));
				const refusal = entry.refusal || new RegExp(NOTHING);
				await t.check(`${name}, clipboard ${mode}: the refusal is said`, got.said.some((words) => refusal.test(words)), JSON.stringify(got.said));
				await t.check(`${name}, clipboard ${mode}: the refusal is not styled as a success`, got.severity !== 'success', got.severity);
				if (entry.tick) await t.check(`${name}, clipboard ${mode}: no tick on the button`, ticks === 0, String(ticks));
				if (entry.typed) t.log(`after the message is gone, ${name}, clipboard ${mode}: ${(await readableOnScreen(f, copied)) ? 'still readable' : 'NOT on screen'}: ${copied.slice(0, 120)}`);
			}
			if (!entry.stays) await escape(t, f);
			await sleep(f, 1600);
		}
		await sandboxConsole(t);
	};
}

const clipboardOf = (t) => (t.window || t.page).evaluate(() => navigator.clipboard.readText());
tests['A real clipboard still takes the copy, and the page says so'] = async (t) => {
	if (t.app.sandboxed(false)) return t.check('the sandbox has no clipboard to read back', true);
	const f = await settingsPage(t);
	await f.evaluate(() => { delete navigator.clipboard; delete document.permissionsPolicy; document.execCommand = Document.prototype.execCommand.bind(document); __copyWords.said.length = 0; });
	await serversTab(f, 'servers');
	const button = f.locator(`${SERVERS} [data-action="pm51-servers-copy-text"]`, { hasText: 'Copy public key' }).first();
	const key = await button.getAttribute('data-text');
	await click(button);
	await sleep(f, 600);
	await t.check('Settings: the clipboard holds the public key', !!key && (await clipboardOf(t)) === key, key);
	await t.check('Settings: the page says it copied', (await heard(f)).said.some(claimsCopy), JSON.stringify((await heard(f)).said));
	const setup = await setupPage(t, 'online-signin');
	await setup.evaluate(() => { delete navigator.clipboard; delete document.permissionsPolicy; document.execCommand = Document.prototype.execCommand.bind(document); });
	await step(setup, 'signIn');
	await step(setup, 'code');
	await setup.evaluate(() => { __copyWords.said.length = 0; });
	await step(setup, 'copyPage');
	const got = (await heard(setup)).said.find((words) => words.startsWith('Address copied: ')) || '';
	const onClipboard = await clipboardOf(t);
	await t.check('Setup: the clipboard holds the address the page names', !!got && onClipboard.startsWith('https://') && got.includes(onClipboard.replace(/^https:\/\//, '').replace(/\/$/, '')), JSON.stringify({ got, onClipboard }));
};
