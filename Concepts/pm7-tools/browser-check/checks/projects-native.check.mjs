export const tests = {
	async 'Projects is owned by PMConcept7 and keeps the old controls'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open();
		await t.check('the app opens on Home without a review layer', await f.evaluate(() =>
			window.PM_PAGES.current === 'dashboard' && !document.querySelector('[data-pjx-read], [data-pjx-layer], .pc-dock, .pc-bar') && !window.PJX_HOST && !window.PJX
		));
		await t.equal('one native Projects root is available at shell boot', await f.locator('#panel-projects > .pjx-root').count(), 1);
		await t.quickClick(f.locator('#projectMenuBtn'));
		await f.locator('#projectMenu [data-project-all]').click();
		await t.visible(f.locator('#panel-projects.active #pjxc'), 'All projects opens native Split');
		const read = await f.evaluate(() => {
			const fact = document.querySelector('#pjxc .pjxc-facts .pmu-fact');
			return [getComputedStyle(fact).display, getComputedStyle(fact.querySelector('.pmu-factv')).textAlign];
		});
		await t.check('Split v3 is already laid out for reading', read[0] === 'contents' && ['left', 'start'].includes(read[1]), read.join(', '));
		const filters = f.locator('[data-c-key="lib:filter"]');
		const filterMenu = f.getByRole('menu', { name: 'Show and order', exact: true });
		const pick = (text) => filterMenu.getByRole('menuitem').getByText(text, { exact: true }).click();
		await t.quickClick(filters);
		await pick('C#');
		await f.locator('#pjxc .pjxc-row[data-pid="experiment"]').waitFor({ state: 'visible' });
		await t.equal('C# applies the stack filter', await f.locator('#pjxc .pjxc-row[data-pid]').count(), 1);
		await t.quickClick(filters);
		await pick('Clear search and filters');
		await f.locator('#pjxc .pjxc-row[data-pid="api-backend"]').waitFor({ state: 'visible' });
		await t.quickClick(filters);
		await filterMenu.getByRole('group', { name: 'Order', exact: true }).getByRole('menuitem', { name: 'Status', exact: true }).click();
		await f.locator('#pjxc .pjxc-row[data-pid="tastebook"]').first().waitFor({ state: 'visible' });
		await t.equal('explicit status order puts a running Project first', await f.locator('#pjxc .pjxc-group.is-place-this-computer .pjxc-row[data-pid]').first().getAttribute('data-pid'), 'tastebook');
		await t.quickClick(filters);
		await pick('Running');
		await f.locator('#pjxc .pjxc-row[data-pid="api-backend"]').waitFor({ state: 'visible' });
		await t.check('the Running filter excludes the missing-folder project', await f.locator('#pjxc .pjxc-row[data-pid="experiment"]').count() === 0);
		await t.quickClick(filters);
		await pick('Refresh projects');
		const refreshed = f.locator('#rsStage .pmn-title').filter({ hasText: /rescanned/i }).first();
		await refreshed.waitFor({ state: 'visible', timeout: 8000 });
		await t.visible(refreshed, 'Refresh rescans the project list');
		await t.quickClick(f.locator('[data-c-key="lib:new"]'));
		await t.visible(f.locator('[data-c-key="way:folder"]'), 'Open Folder lives in New Project');
		await f.locator('[data-c-key="way:new"]').click();
		await f.waitForFunction(() => document.activeElement?.closest('.pjx-np-sec[data-state="open"]'));
		if (await f.locator('.pjx-np-sec[data-step="start"]').getAttribute('data-state') !== 'open') {
			const section = f.locator('[data-c-key="sec:start"]');
			await section.evaluate((el) => el.closest('.pjxc-scroll').scrollTo({ top: 0, behavior: 'instant' }));
			await section.click();
		}
		const starts = f.locator('.pjx-np-start');
		await t.visible(starts.getByText('Web app · SvelteKit', { exact: true }), 'the SvelteKit starter remains');
		await t.visible(starts.getByText('API service · Axum', { exact: true }), 'the Axum starter remains');
		await t.visible(starts.getByText('Full-stack + Docker', { exact: true }), 'the full-stack starter remains');
	},
	async 'Archiving an idle Project keeps the shell and its archive in step'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open();
		await f.locator('#projectMenuBtn').click();
		await f.locator('#projectMenu [data-project="loom"]').click();
		await f.locator('#projectMenuBtn').click();
		await f.locator('#projectMenu [data-project-all]').click();
		await f.locator('#pjxc .pjxc-row[data-pid="loom"]').click();
		await f.locator('[data-c-key="h:more"]').click();
		await f.getByRole('menuitem', { name: /Archive/ }).first().click();
		await f.locator('#projectMenu [data-project="loom"]').waitFor({ state: 'detached' });
		await t.equal('the shell moves to the remaining Project', await f.locator('#projectMenuLabel').textContent(), 'tastebook');
		await t.visible(f.locator('#pjxc .pjxc-group.is-archived [data-pid="loom"]'), 'the archived Project is kept in the library');
		await f.locator('[data-c-key="h:unarchive"]').click();
		await f.locator('#projectMenu [data-project="loom"]').waitFor({ state: 'attached' });
		await t.equal('unarchive restores the Project without switching the shell again', await f.locator('#projectMenuLabel').textContent(), 'tastebook');
	},
	async 'Demo Studio runs the native Projects rescan and can hold its loader'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open();
		await f.evaluate(() => window.O55.studio.open('pip'));
		const hold = f.locator('[data-pmds-do="pip-hold"]');
		const rescan = f.locator('[data-pmds-do="pip-panel"]');
		await t.check('Demo Studio still offers the Projects wait', await rescan.isEnabled());
		await hold.click();
		await rescan.click();
		const refreshed = f.locator('#rsStage .pmn-title').filter({ hasText: /rescanned/i }).first();
		await refreshed.waitFor({ state: 'visible', timeout: 8000 });
		await t.equal('the Studio action routes to Projects', await f.evaluate(() => window.PM_PAGES.current), 'projects');
		const loader = f.locator('[data-c-key="lib:filter"][aria-busy="true"] [data-pml-busy]');
		await t.visible(loader, 'Hold keeps the loader visible after the rescan');
		await hold.click();
		await loader.waitFor({ state: 'detached' });
		await t.equal('releasing Hold clears the loader', await f.locator('[data-c-key="lib:filter"] [data-pml-busy]').count(), 0);
		await f.evaluate(() => window.O55.studio.close());
		await rescan.waitFor({ state: 'hidden' });
		await t.visible(f.locator('#panel-projects.active #pjxc'), 'native Projects remains visible after dismissing Studio');
	},
	async 'Project and work settings open their app-owned managers'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		for (const noProject of [false, true]) {
			const f = await t.app.open();
			for (const [project, key, domain, workspace] of [
				['harbor', 'h:settings', 'projects', 'project-settings'],
				['legacy-app', 'n:backup_overdue:1', 'system', 'backup'],
				['tastebook', 'f:signin', 'ai', 'providers'],
				['tastebook', 'p:worksettings', 'system', 'servers']
			]) {
				if (noProject) {
					await f.locator('#projectMenuBtn').click();
					await f.locator('#projectMenu .pjx-tb-noproj').click();
					await t.visible(f.locator('.pjx-npc-dock .pjx-npc'), 'the No project chat is docked before opening ' + workspace);
				}
				await f.locator('#tab-projects').click();
				await f.locator('#pjxc .pjxc-row[data-pid="' + project + '"]').click();
				if (key === 'f:signin') await f.evaluate((id) => {
					const { split, rerender } = window.PM_PROJECTS;
					split.state().flash[id] = { title: 'Project is ready', accounts: 1, computer: 'Studio Mac' };
					rerender();
				}, project);
				await f.locator('[data-c-key="' + key + '"]').click();
				await f.locator('#panel-settings.active #pm-settings-root').waitFor({ state: 'visible' });
				const route = await f.evaluate(() => {
					const { domain, workspace, home } = window.PM12_KIMI.getState();
					return { page: window.PM_PAGES.current, domain, workspace, home, project: window.PM7_SETTINGS_TOME.project()?.id };
				});
				const validDomain = route.domain === domain || (workspace === 'servers' && route.domain === 'servers-access');
				await t.check(workspace + ' opens its settings manager (No project chat ' + (noProject ? 'opened' : 'unopened') + ')', route.page === 'settings' && route.home === false && route.workspace === workspace && validDomain, JSON.stringify(route));
				if (workspace === 'project-settings') {
					await t.equal('Project settings uses the chosen Project', route.project, project);
					const catalog = f.locator('#panel-settings.active #section-all-settings input.all-settings-query');
					await catalog.waitFor({ state: 'visible', timeout: 8000 });
					await t.visible(catalog, 'The selected Project’s catalog is visible and searchable');
				}
			}
		}
	},
	async 'Harbor settings and copy actions paint the requested manager from another open Project'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		await t.viewport(1920, 1080);
		const f = await t.app.open();
		for (const [domain, workspace, manager] of [
			['projects', 'project-settings', '#section-all-settings input.all-settings-query'],
			['system', 'settings-transfer', '.o55-xfer-start [data-action="pm51-transfer-start"][data-mode="copy"]']
		]) {
			if (await f.locator('#projectMenuLabel').textContent() !== 'tastebook') {
				await f.locator('#projectMenuBtn').click();
				await f.locator('#projectMenu [data-project="tastebook"]').click();
			}
			await f.locator('#tab-projects').click();
			await f.locator('#pjxc .pjxc-row[data-pid="harbor"]').click();
			await t.equal(workspace + ' starts with tastebook still open', await f.locator('#projectMenuLabel').textContent(), 'tastebook');
			if (workspace === 'project-settings') await f.locator('[data-c-key="h:settings"]').click();
			else {
				await f.locator('[data-c-key="h:more"]').click();
				await f.getByRole('menu', { name: 'More for harbor', exact: true }).getByText('Copy settings from another Project…', { exact: true }).click();
			}
			await f.locator('#panel-settings.active #pm-settings-root').waitFor({ state: 'visible', timeout: 8000 });
			const target = f.locator('#panel-settings.active ' + manager);
			await target.waitFor({ state: 'visible', timeout: 5000 }).catch(() => {});
			const route = await f.evaluate(() => {
				const { domain, workspace, home } = window.PM12_KIMI.getState();
				return { domain, workspace, home, project: window.PM7_SETTINGS_TOME.project()?.id };
			});
			await t.check(workspace + ' names Harbor and is not Settings Home', route.home === false && route.domain === domain && route.workspace === workspace && route.project === 'harbor', JSON.stringify(route));
			await t.visible(target, workspace + ' paints its working control');
		}
	},
	async 'No-project chat gates Planning Wizard, PRD Builder and Orchestrator and keeps the active Project'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open();
		await t.quickClick(f.locator('#projectMenuBtn'));
		await f.locator('#projectMenu .pjx-tb-noproj').click();
		await t.visible(f.locator('.pjx-npc .pjx-npc-title'), 'No project is a working shell route');
		const notice = f.locator('.pjx-npc .pjx-npc-notice');
		for (const [start, title] of [
			[() => f.locator('#tab-wizard').click(), 'Plan it in the Planning Wizard'],
			[() => f.evaluate(() => window.PM_PAGES.go('wizard', 'prd_builder')), 'Write a PRD'],
			[() => f.locator('#tab-orchestrator').click(), 'Build it with the Orchestrator']
		]) {
			await start();
			await t.text(notice.locator('.pjx-notice-title'), title + ' needs a project');
			await t.text(notice.locator('[data-c-key="npc:need:go:0"]'), 'Make a project from this chat');
			await t.text(notice.locator('[data-c-key="npc:need:go:1"]'), 'Move this chat into a project');
			await notice.locator('[data-c-key="npc:need:not"]').click();
			await t.equal(title + ' stays in chat when deferred', await notice.count(), 0);
		}
		await t.equal('No project does not erase the selected Project', await f.locator('#projectMenuLabel').textContent(), 'tastebook');
	}
};
