const click = (t, f, key, opts) => t.app.click(t, f, `[data-c-key="${key}"]`, opts);

async function chooseNoProject(t, f) {
	await t.app.click(t, f, '#projectMenuBtn', { noScroll: true });
	await click(t, f, 'tb:noproj', { noScroll: true });
	await t.visible(f.locator('#pmw-chat56 > .pjx-npc-host .pjx-npc'), 'No project chat is beside the chat renderer');
}

export const tests = {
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
	async 'Settings opens from Project settings, Backup, Providers and Where work runs with and without a no-project chat'(t) {
		const f = await t.app.open(t);
		for (const noProject of [false, true]) {
			if (noProject) await chooseNoProject(t, f);
			for (const [label, key, project] of [
				['Project settings', 'h:settings', 'tastebook'],
				['Backup', 'n:backup_overdue:1', 'legacy-app'],
				['Providers', 'f:signin', 'tastebook'],
				['Where work runs', 'p:worksettings', 'tastebook'],
			]) {
				await t.app.page(t, f, 'projects');
				await f.evaluate(([project, key]) => {
					const { split, rerender } = window.PJX;
					split.select(project);
					if (key === 'f:signin') {
						split.state().flash[project] = { title: 'Project is ready', accounts: 1, computer: 'Studio Mac' };
						rerender();
					}
				}, [project, key]);
				await click(t, f, key);
				await t.visible(f.locator('#panel-settings.active #pm-settings-root'), `${label} opens Settings (no-project chat ${noProject ? 'open' : 'closed'})`);
				await t.equal(`${label} activates the Settings route`, await f.evaluate(() => window.PM_PAGES.current), 'settings');
				await f.locator('#rsStage .pmn-toast.n-sev-info:not(.pmn-leaving)').first().waitFor({ state: 'hidden', timeout: 15000 });
			}
		}
	},
};
