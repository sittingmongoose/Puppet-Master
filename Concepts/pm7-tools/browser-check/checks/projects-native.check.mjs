export const tests = {
	async 'Projects is owned by PMConcept7 and keeps the old controls'(t) {
		const f = await t.app.open();
		await t.check('the app opens on Home without a review layer', await f.evaluate(() =>
			window.PM_PAGES.current === 'dashboard' && !document.querySelector('[data-pjx-read], [data-pjx-layer], .pc-dock') && !window.PJX_HOST
		));
		await t.quickClick(f.locator('#projectMenuBtn'));
		await t.quickClick(f.locator('#projectMenu [data-project-all]'));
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
		await pick('Running');
		await f.locator('#pjxc .pjxc-row[data-pid="api-backend"]').waitFor({ state: 'visible' });
		await t.check('the Running filter excludes the missing-folder project', await f.locator('#pjxc .pjxc-row[data-pid="experiment"]').count() === 0);
		await t.quickClick(filters);
		await pick('Refresh projects');
		await t.visible(f.getByText('Projects rescanned', { exact: true }).first(), 'Refresh rescans the project list');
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
	async 'No-project chat gates Planning Wizard and keeps the active Project'(t) {
		const f = await t.app.open();
		await t.quickClick(f.locator('#projectMenuBtn'));
		await t.quickClick(f.locator('#projectMenu .pjx-tb-noproj'));
		await t.visible(f.locator('.pjx-npc .pjx-npc-title'), 'No project is a working shell route');
		await t.quickClick(f.locator('#tab-wizard'));
		await t.visible(f.locator('.pjx-npc .pjx-npc-notice'), 'Planning Wizard requires a Project');
		await t.equal('both conversion actions and Not now remain available', await f.locator('.pjx-npc-notice .pjx-btn').count(), 3);
		await t.equal('No project does not erase the selected Project', await f.locator('#projectMenuLabel').textContent(), 'tastebook');
	}
};
