import { pathToFileURL } from 'node:url';

const click = (t, f, key, opts) => t.app.click(t, f, `[data-c-key="${key}"]`, opts);

const projectManagers = {
	'project-settings': '[data-action="all-settings-query"]',
	'settings-transfer': '[data-action="pm51-transfer-start"][data-mode="copy"]',
};

async function assertSettings(t, f, label, domain, workspace, project) {
	const marker = projectManagers[workspace];
	const route = await f.evaluate(({ workspace, marker }) => {
		const { domain, workspace: selected, home } = window.PM12_KIMI.getState();
		const scroller = document.querySelector('#panel-settings.active #settings-document');
		const body = scroller?.querySelector(`[data-continuous-workspace-body="${workspace}"][data-workspace-mounted="true"]`);
		const control = marker && body?.querySelector(marker);
		const box = control?.getBoundingClientRect(), clip = scroller?.getBoundingClientRect();
		const x = box && box.left + box.width / 2, y = box && box.top + box.height / 2;
		const painted = !!box && !!clip && box.width > 0 && box.height > 0 && x >= clip.left && x < clip.right
			&& y >= clip.top && y < clip.bottom && control.contains(document.elementFromPoint(x, y));
		return { page: window.PM_PAGES.current, domain, workspace: selected, home, painted, project: window.PM7_SETTINGS_TOME.project()?.id };
	}, { workspace, marker });
	await t.check(`${label} lands in ${domain}/${workspace}`, route.page === 'settings' && route.workspace === workspace && route.domain === domain, JSON.stringify(route));
	if (marker) {
		await t.equal(`${label} leaves Settings Home`, route.home, false);
		await t.check(`${label} paints the manager's own control in view`, route.painted, JSON.stringify(route));
		await t.equal('Settings uses the selected Project', route.project, project);
	}
}

async function chooseNoProject(t, f) {
	await t.app.click(t, f, '#projectMenuBtn', { noScroll: true });
	await click(t, f, 'tb:noproj', { noScroll: true });
	await t.visible(f.locator('#pmw-chat56 > .pjx-npc-host .pjx-npc'), 'No project chat is beside the chat renderer');
}

export const tests = {
	async 'The visible Projects row follows Orchestrator run #47'(t) {
		const main = t.args.runMain === '1';
		let f;
		if (main) {
			await t.emulate({ reducedMotion: 'reduce' });
			await t.goto(pathToFileURL(t.args.page).href + '?o55=off');
			f = t.page;
			await f.waitForFunction(() => window.PM_PAGES?.current && window.PM_DEMO?.on);
			await t.app.page(t, f, 'projects');
		} else f = await t.app.open(t);
		const row = f.locator(main
			? '#panel-projects.active [data-proj="tastebook"] [data-role="chip"]:visible'
			: '#panel-projects.active #pjxc [data-pid="tastebook"] .pjxc-row-line:visible');
		const status = async (state, label, topic = 'run.state') => {
			await f.evaluate(([state, topic]) => window.PM_DEMO.emit(topic, { state }), [state, topic]);
			await t.text(row, new RegExp(`Run #47 · ${label}`, 'i'));
		};
		await status('pending', 'Ready');
		await status('compiling', 'Running');
		await status('running', 'Running');
		await status('attention_required', 'Needs Attention', 'run.gate');
		await status('attention_required', 'Needs Attention');
		await status('blocked', 'Blocked');
		await status('recovering', 'Recovering');
		await status('degraded', 'Degraded');
		await status('paused', 'Paused');
		await status('complete', 'Complete');
		if (!main) {
			await f.evaluate(() => window.PM_DEMO.emit('run.state', { id: 'pcr-other', state: 'running' }));
			await t.text(row, /Run #47 · Complete/);
			await f.evaluate(() => window.PM_DEMO.director.ensure('c2_compiled'));
			await t.app.page(t, f, 'projects');
			await t.text(row, /Run #47 · Running/);
			await f.evaluate(() => window.PM_DEMO.run.pause());
			await t.text(row, /Run #47 · Paused/);
			await f.evaluate(() => window.PM_DEMO.run.resume());
			await t.text(row, /Run #47 · Running/);
			await f.evaluate(() => window.PM_DEMO.director.ensure('c3_run_complete'));
			await t.app.page(t, f, 'projects');
			await t.text(row, /Run #47 · Complete/);
			await t.text(f.locator('#pjxc [data-plate="now"] .pjxc-now-text'), /PR ready in Source Control/);
		}
	},
	async 'Projects is mounted at boot without replacing Home'(t) {
		const f = await t.app.open(t, { currentPage: 'boot' });
		await t.equal('PMConcept7 starts on Home', await f.evaluate(() => window.PM_PAGES.current), 'dashboard');
		await t.visible(f.locator('#panel-dashboard.active'), 'Home is visible at boot');
		await t.equal('exactly one Split v3 is ready', await f.locator('#panel-projects > .pjx-root[data-concept="c"] #pjxc').count(), 1);
		await t.check('no concept review strip or host objects exist', await f.evaluate(() => !window.PJX_HOST && !window.PJX.report && !document.querySelector('.pc-bar')));
		await f.evaluate(() => window.postMessage({ source: 'pjx-host', cmd: 'config', opt: 'before' }, '*'));
		await t.app.click(t, f, '#tab-projects', { noScroll: true });
		await t.visible(f.locator('#panel-projects.active #pjxc'), 'the Projects tab opens Split after a host message');
		await t.equal('Split stays v3', await f.evaluate(() => window.PJX.read.get()), 'v3');
	},
	async 'No project requires a project for Planning Wizard, PRD Builder and Orchestrator'(t) {
		const f = await t.app.open(t, { currentPage: 'dashboard' });
		await chooseNoProject(t, f);
		for (const [key, title] of [['plan', 'Plan it in the Planning Wizard'], ['prd', 'Write a PRD'], ['orch', 'Build it with the Orchestrator']]) {
			await click(t, f, `npc:need:${key}`, { noScroll: true });
			const notice = f.locator('.pjx-npc-notice');
			await t.text(notice.locator('.pjx-notice-title'), `${title} needs a project`);
			await t.text(notice.locator('[data-c-key="npc:need:go:0"]'), 'Make a project from this chat');
			await t.text(notice.locator('[data-c-key="npc:need:go:1"]'), 'Move this chat into a project');
			await click(t, f, 'npc:need:not', { noScroll: true });
			await t.equal(`${title} stays in the chat when deferred`, await notice.count(), 0);
		}
	},
	async 'Projects Settings links name the right manager with and without a no-project chat'(t) {
		if (t.args.routesMain === '1') {
			await t.emulate({ reducedMotion: 'reduce' });
			await t.goto(pathToFileURL(t.args.page).href + '?o55=off');
			const f = t.page;
			await f.waitForFunction(() => window.PM_PAGES?.current && window.PM12_KIMI?.getState && window.PM7_SETTINGS_TOME?.project);
			await t.app.page(t, f, 'settings');
			for (const [label, domain, workspace] of [
				['Main Project settings', 'projects', 'project-settings'],
				['Main Settings Transfer', 'system', 'settings-transfer'],
			]) {
				await f.locator(`#panel-settings.active .domain-list [data-action="navigate-domain"][data-domain="${domain}"]`).click();
				await f.waitForTimeout(350);
				await assertSettings(t, f, label, domain, workspace, 'tastebook');
			}
			return;
		}
		for (const noProject of [false, true]) {
			for (const [label, key, project, domain, workspace] of [
				['Project settings', 'h:settings', 'harbor', 'projects', 'project-settings'],
				['Backup', 'n:backup_overdue:1', 'legacy-app', 'system', 'backup'],
				['Providers', 'f:signin', 'tastebook', 'ai', 'providers'],
				['Where work runs', 'p:worksettings', 'tastebook', 'system', 'servers'],
				['Copy settings into', 'h:more', 'harbor', 'system', 'settings-transfer'],
			]) {
				const f = await t.app.open(t);
				if (projectManagers[workspace]) {
					await f.evaluate(() => window.O55.shell.selectProject('tastebook', 'tastebook'));
				}
				if (noProject) await chooseNoProject(t, f);
				await f.evaluate(([project, key]) => {
					const { split, rerender } = window.PJX;
					split.select(project);
					if (key === 'f:signin') {
						split.state().flash[project] = { title: 'Project is ready', accounts: 1, computer: 'Studio Mac' };
						rerender();
					}
				}, [project, key]);
				const expectedDomain = workspace === 'servers' && await f.locator('#pm-settings-root[data-rf-explain]').count()
					? 'servers-access' : domain;
				if (projectManagers[workspace]) {
					const active = await f.evaluate(() => window.PM7_SETTINGS_TOME.project()?.id);
					await t.check(`${label} starts with another project open`, active !== project, String(active));
				}
				await click(t, f, key);
				if (key === 'h:more') {
					const copy = f.locator('.pmr-menu.is-open [role="menuitem"]', { hasText: 'Copy settings from another Project' }).first();
					await t.app.click(t, f, copy, { wait: 350 });
				}
				await t.visible(f.locator('#panel-settings.active #pm-settings-root'), `${label} opens Settings (no-project chat ${noProject ? 'open' : 'closed'})`);
				await assertSettings(t, f, label, expectedDomain, workspace, project);
			}
		}
	},
	async 'Split keeps the library’s stack filter, status filter, status order and rescan'(t) {
		const f = await t.app.open(t);
		const pick = async (text) => {
			await click(t, f, 'lib:filter');
			const item = f.locator('.pmr-menu.is-open [role="menuitem"]', { hasText: text }).first();
			await t.app.click(t, f, item, { wait: 350 });
		};
		const rows = () => f.locator('#pjxc .pjxc-row[data-pid]:not(.is-unfinished):visible').evaluateAll((list) => list.map((el) => el.dataset.pid));
		await pick(/^Rust/);
		await t.equal('the Rust filter shows only the Rust demo projects', (await rows()).sort().join(','), 'loom,tastebook');
		await pick(/^Idle/);
		await t.equal('status and stack filters combine', (await rows()).join(','), 'loom');
		await pick('Clear search and filters');
		await t.check('clearing filters restores the library', (await rows()).length > 2);
		await pick(/^Status/);
		await t.equal('status order puts the working project first within this computer', (await rows())[0], 'tastebook');
		await pick(/^Refresh/);
		await t.text(f.locator('#rsStage .pmn-title').first(), /Rescanned [0-9]+ projects/);
	},
	async 'Reduced Motion stops Split’s arrival and row transitions on both inputs'(t) {
		const f = await t.app.open(t, { reduced: false });
		const motion = (project) => f.evaluate((id) => {
			window.PJX.split.select(id);
			const title = document.querySelector('#pjxc .pjxc-title');
			const row = document.querySelector('#pjxc .pjxc-row[aria-current]');
			return { arrival: getComputedStyle(title).animationName, row: getComputedStyle(row).transitionDuration };
		}, project);
		const normal = await motion('harbor');
		await t.check('the normal arrival still animates', normal.arrival !== 'none', JSON.stringify(normal));
		await t.emulate({ reducedMotion: 'reduce' });
		const media = await motion('tastebook');
		await t.check('the media preference stops Split motion', media.arrival === 'none' && media.row === '0s', JSON.stringify(media));
		await t.emulate({ reducedMotion: 'no-preference' });
		await f.evaluate(() => document.documentElement.setAttribute('data-motion', 'reduced'));
		const app = await motion('harbor');
		await t.check('the app preference stops Split motion', app.arrival === 'none' && app.row === '0s', JSON.stringify(app));
	},
};
