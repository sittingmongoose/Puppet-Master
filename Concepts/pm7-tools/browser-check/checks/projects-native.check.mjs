export const tests = {
	async 'Projects is owned by PMConcept7 and keeps the old controls'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open();
		await t.check('the app opens on Home without a review layer', await f.evaluate(() =>
			window.PM_PAGES.current === 'dashboard' && !document.querySelector('[data-pjx-read], [data-pjx-layer], .pc-dock') && !window.PJX_HOST
		));
		await t.quickClick(f.locator('#projectMenuBtn'));
		await f.locator('#projectMenu [data-project-all]').click();
		await t.visible(f.locator('#panel-projects.active #pjxc'), 'All projects opens native Split');
		const read = await f.evaluate(() => {
			const fact = document.querySelector('#pjxc .pjxc-facts .pmu-fact');
			return [getComputedStyle(fact).display, getComputedStyle(fact.querySelector('.pmu-factv')).textAlign];
		});
		await t.check('Split v3 is already laid out for reading', read[0] === 'contents' && ['left', 'start'].includes(read[1]), read.join(', '));
		const filters = f.locator('[data-c-key="lib:filter"]');
		const pick = (text) => f.locator('.pmr-menu.is-open [role="menuitem"]').filter({ hasText: text }).first().click();
		await t.quickClick(filters);
		await pick('C#');
		await f.locator('#pjxc .pjxc-row[data-pid="experiment"]').waitFor({ state: 'visible' });
		await t.equal('C# applies the stack filter', await f.locator('#pjxc .pjxc-row[data-pid]').count(), 1);
		await t.quickClick(filters);
		await pick('Clear search and filters');
		await f.locator('#pjxc .pjxc-row[data-pid="api-backend"]').waitFor({ state: 'visible' });
		await t.quickClick(filters);
		await f.getByRole('group', { name: 'Order', exact: true }).getByRole('menuitem', { name: 'Status', exact: true }).click();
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
		await t.quickClick(f.locator('[data-c-key="way:new"]'));
		if (await f.locator('.pjx-np-sec[data-step="start"]').getAttribute('data-state') !== 'open') {
			await t.quickClick(f.locator('[data-c-key="sec:start"]'));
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
	async 'No-project chat gates Planning Wizard and keeps the active Project'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open();
		await t.quickClick(f.locator('#projectMenuBtn'));
		await f.locator('#projectMenu .pjx-tb-noproj').click();
		await t.visible(f.locator('.pjx-npc .pjx-npc-title'), 'No project is a working shell route');
		await t.quickClick(f.locator('#tab-wizard'));
		await t.visible(f.locator('.pjx-npc .pjx-npc-notice'), 'Planning Wizard requires a Project');
		await t.equal('both conversion actions and Not now remain available', await f.locator('.pjx-npc-notice .pjx-btn').count(), 3);
		await t.equal('No project does not erase the selected Project', await f.locator('#projectMenuLabel').textContent(), 'tastebook');
	}
};
