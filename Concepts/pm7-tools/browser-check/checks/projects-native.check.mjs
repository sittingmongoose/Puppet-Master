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
	async 'A real new Project sends Sign in now to its own Providers manager'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		await t.viewport(1920, 1080);
		const f = await t.app.open();
		await f.locator('#tab-projects').click();
		await f.locator('#pjxc .pjxc-row[data-pid="tastebook"]').click();
		await f.locator('[data-c-key="h:more"]').click();
		await f.getByRole('menu', { name: 'More for tastebook', exact: true }).getByText(/New project like this/i).click();
		await f.locator('[data-c-key="way:new"]').click();
		const name = f.locator('[data-pjx-key="name"]:visible');
		if (!await name.count()) await f.locator('[data-c-key="sec:where"]').click();
		await name.fill('Pine desk');
		await f.waitForFunction(() => window.PM_PROJECTS.split.state().s.d.name === 'Pine desk');
		if (!await f.evaluate(() => window.PM_PROJECTS.np.needsAfter(window.PM_PROJECTS.split.state().s))) {
			await f.locator('[data-c-key="where:runsOn:studio"]').click();
		}
		await f.locator('[data-c-key="rv:go"]').click();
		const signIn = f.locator('[data-c-key="f:signin"]');
		await signIn.waitFor({ state: 'visible', timeout: 12000 });
		const created = await f.evaluate(() => {
			const { split, get } = window.PM_PROJECTS;
			const p = get(split.state().sel);
			return { id: p.id, name: p.name };
		});
		await t.equal('the completion banner belongs to the created Project', created.name, 'Pine desk');
		await t.equal('tastebook is still open before using Sign in now', await f.locator('#projectMenuLabel').textContent(), 'tastebook');
		await signIn.click();
		await f.locator('#panel-settings.active [data-continuous-workspace-body="providers"][data-workspace-mounted="true"]').waitFor({ state: 'visible' });
		const receipt = await f.evaluate(() => {
			const { domain, workspace, home } = window.PM12_KIMI.getState();
			return { domain, workspace, home, id: window.PM7_SETTINGS_TOME.project()?.id };
		});
		await t.check('Sign in now paints Providers for Pine desk, not tastebook', !receipt.home && receipt.domain === 'ai' && receipt.workspace === 'providers' && receipt.id === created.id, JSON.stringify(receipt));
	},
	async 'Copy settings keeps archived and recovering destinations distinct from the open Project'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		await t.viewport(1920, 1080);
		for (const [id, lifecycle] of [['old-portfolio', 'archived'], ['recipe-app', 'recovery']]) {
			const f = await t.app.open();
			const key = 'general.interaction.sound-effects';
			const fixture = await f.evaluate(([id, key]) => {
				const active = window.PM7_SETTINGS_TOME.shellProject().id;
				const shell = window.PM12_KIMI.getState();
				shell.settingsTransferHistory.unshift({ action: 'Shell restore point', rollback_ref: 'shell-proof', rollback_available: true, kept: [] });
				shell.settingsTransferRollbacks['shell-proof'] = { settings: { ...shell.settings, [key]: !shell.settings[key] }, changed: shell.changed };
				window.PM12_KIMI.setState(shell);
				const setting = window.PM12_REFERENCE.byCat.general.settings.find((row) => row.id === key);
				const current = window.PM7_SETTINGS_TOME.projectSnapshot(id)?.settings[key] ?? setting.default;
				const value = !(current === true || current === 'On');
				window.PM_SETTINGS_PROJECT_SNAPSHOTS ||= {};
				window.PM_SETTINGS_PROJECT_SNAPSHOTS['transfer-proof'] = { label: 'Transfer proof source', settings: { [key]: value } };
				return { active, value, activeValue: window.PM12_KIMI.getState().settings[key] };
			}, [id, key]);
			await f.locator('#tab-projects').click();
			const row = f.locator('#pjxc .pjxc-row[data-pid="' + id + '"]');
			if (!await row.isVisible()) await f.locator('[data-c-key="g:archived"]').click();
			await row.click();
			await f.locator('[data-c-key="h:more"]').click();
			await f.getByRole('menu', { name: 'More for ' + id, exact: true }).getByText('Copy settings from another Project…', { exact: true }).click();
			await f.locator('#panel-settings.active .o55-xfer-start [data-action="pm51-transfer-start"][data-mode="copy"]').click();
			const dialog = f.locator('.o55g-win').last();
			const copiedInto = dialog.getByText('Copied into', { exact: true });
			await copiedInto.waitFor({ state: 'visible' });
			await t.check('Copied into names ' + id, (await copiedInto.evaluate(el => el.parentElement.parentElement.innerText)).includes(id));
			await dialog.locator('[data-action="pm51-transfer-w-source"][data-source="transfer-proof"]').click();
			const next = dialog.locator('.o55g-primary');
			await dialog.locator('.o55-xfer-cats').waitFor({ state: 'visible' });
			await next.click();
			await dialog.getByText('1 setting would change in ' + id + '.', { exact: false }).waitFor({ state: 'visible' });
			await next.click();
			await dialog.getByText('Use theirs', { exact: true }).waitFor({ state: 'visible' });
			await next.click();
			await dialog.getByText('Transfer proof source → ' + id, { exact: true }).waitFor({ state: 'visible' });
			await next.click();
			await dialog.waitFor({ state: 'hidden' });
			const result = await f.evaluate(([id, key]) => {
				const snapshot = window.PM7_SETTINGS_TOME.projectSnapshot(id);
				return { lifecycle: window.PM_PROJECTS.get(id).lifecycle, selected: window.PM7_SETTINGS_TOME.shellProject().id, openValue: window.PM12_KIMI.getState().settings[key], value: snapshot?.settings[key], destination: snapshot?.settingsSourceSnapshot?.destination_project_id };
			}, [id, key]);
			await t.check(id + ' receives the applied copy without opening it or writing the previously open Project', result.lifecycle === lifecycle && result.selected === fixture.active && result.openValue === fixture.activeValue && result.value === fixture.value && result.destination === id, JSON.stringify({ fixture, result }));
			const host = f.locator('#panel-settings [data-continuous-workspace-body="settings-transfer"]');
			const detached = host.locator('[data-action="pm51-transfer-rollback"][data-project-id="' + id + '"]');
			await detached.first().waitFor({ state: 'visible' });
			const stale = await detached.first().evaluate(el => ({ ...el.dataset }));
			const receipt = await f.evaluate(id => window.PM7_SETTINGS_TOME.projectSnapshot(id)?.settingsSourceSnapshot?.receipt_id, id);
			await t.check(id + ' rollback carries the persisted copy receipt', Boolean(receipt) && stale.receiptId === receipt);
			await f.evaluate(row => window.PM12_KIMI.dispatchAction(row.action, { ...row, receiptId: 'different-receipt' }), stale);
			await t.equal('a different ' + id + ' receipt cannot open a rollback confirmation', await f.locator('#pm-settings-portals [role="dialog"]').filter({ hasText: 'Roll back this change?' }).count(), 0);
			await t.check(id + ' visibly owns the active Transfer History with Explain off', await host.getByRole('heading', { name: 'Transfer history for ' + id, exact: true }).isVisible() && await f.locator('#pm-settings-root').getAttribute('data-rf-explain') !== 'on');
			await f.locator('#tab-dashboard').click();
			await f.locator('#tab-settings').click();
			const current = host.locator('[data-action="pm51-transfer-rollback"][data-project-id="' + fixture.active + '"]');
			await current.first().waitFor({ state: 'attached' });
			await t.equal('leaving Settings removes the detached rollback row', await detached.count(), 0);
			await t.check('returning leaves only the open Project History', (await host.getByText('Shell restore point', { exact: true }).count()) > 0 && (await host.getByText('Copied from Transfer proof source', { exact: true }).count()) === 0);
			const after = await f.evaluate(([stale, key]) => {
				window.PM12_KIMI.dispatchAction(stale.action, stale);
				const state = window.PM12_KIMI.getState();
				return { confirmation: [...document.querySelectorAll('#pm-settings-portals [role="dialog"]')].some(el => /Roll back this change/.test(el.textContent)), value: state.settings[key], available: state.settingsTransferHistory.find(row => row.rollback_ref === 'shell-proof')?.rollback_available };
			}, [stale, key]);
			await t.check('a stale ' + id + ' control cannot roll back the open Project', !after.confirmation && after.value === fixture.activeValue && after.available === true, JSON.stringify(after));
		}
	},
	async 'Explicit workflows honor the same opening guards as Projects Open'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		await t.viewport(1920, 1080);
		const f = await t.app.open();
		await f.locator('#tab-projects').click();
		const state = () => f.evaluate(() => ({
			page: window.PM_PAGES.current,
			active: window.PM_PROJECTS.all().find(p => p.active)?.id,
			shell: window.PM7_SETTINGS_TOME.shellProject()?.id,
			menu: Array.from(document.querySelectorAll('#projectMenu [data-project]'), row => row.dataset.project)
		}));
		const before = await state();
		for (const [id, actions, outcome] of [
			['old-portfolio', ['orch'], 'archived'],
			['recipe-app', ['orch'], '[data-plate="resume"] [data-c-key="rs:go"]'],
			['experiment', ['orch', 'plan'], '[data-plate="repair"] .pjx-choice'],
			['garden-notes', ['orch', 'plan'], 'Can’t open']
		]) {
			const row = f.locator('#pjxc .pjxc-row[data-pid="' + id + '"]');
			if (!await row.isVisible()) await f.locator('[data-c-key="g:archived"]').click();
			for (const action of actions) {
				await row.click();
				await f.locator('[data-c-key="p:' + action + '"]').click();
				const after = await state();
				await t.check(id + ' ' + action + ' does not navigate, activate the Project or add a picker row', after.page === 'projects' && after.active === before.active && after.shell === before.shell && JSON.stringify(after.menu) === JSON.stringify(before.menu), JSON.stringify({ before, after }));
				const isInline = outcome.startsWith('[');
				if (isInline) {
					await f.waitForFunction(selector => document.activeElement?.matches(selector), outcome);
				}
				const response = isInline ? f.locator(outcome).first() : f.locator('#rsStage .pmn-title').filter({ hasText: new RegExp(outcome, 'i') }).last();
				await response.waitFor({ state: 'visible' });
				await t.visible(response, id + ' ' + action + ' shows the normal opening response');
			}
		}
	},
	async 'Renaming the open Project updates names in already-opened Settings'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		await t.viewport(1920, 1080);
		const f = await t.app.open();
		if (await f.locator('#projectMenuLabel').textContent() !== 'tastebook') {
			await f.locator('#projectMenuBtn').click();
			await f.locator('#projectMenu [data-project="tastebook"]').click();
		}
		await f.locator('#tab-settings').click();
		await f.locator('#panel-settings .domain-link[data-domain="general"]').click();
		const pill = f.locator('#panel-settings .project-pill');
		await t.equal('the mounted Settings pill starts with the current Project name', (await pill.first().innerText()).trim(), 'tastebook');
		const route = () => f.evaluate(() => {
			const { home, domain, workspace } = window.PM12_KIMI.getState();
			return { home, domain, workspace };
		});
		const before = await route();
		await f.locator('#tab-projects').click();
		await f.locator('#pjxc .pjxc-row[data-pid="tastebook"]').click();
		await f.locator('[data-c-key="h:more"]').click();
		await f.getByRole('menu', { name: 'More for tastebook', exact: true }).getByText('Rename…', { exact: true }).click();
		const dialog = f.getByRole('dialog', { name: 'Rename tastebook' });
		await dialog.locator('input').fill('Kitchen notebook');
		await dialog.getByRole('button', { name: 'Rename', exact: true }).click();
		await dialog.waitFor({ state: 'hidden' });
		await f.waitForFunction(() => document.querySelector('#panel-settings .project-pill')?.textContent.trim() === 'Kitchen notebook');
		await t.equal('the Settings route survives a rename while its page is hidden', JSON.stringify(await route()), JSON.stringify(before));
		await f.locator('#tab-settings').click();
		await t.equal('the already-mounted Settings pill shows the renamed Project', (await pill.first().innerText()).trim(), 'Kitchen notebook');
		await t.equal('renaming does not reset the Settings route', JSON.stringify(await route()), JSON.stringify(before));
	},
	async 'Settings routes do not implicitly open Projects with unavailable folders or Computers'(t) {
		await t.emulate({ reducedMotion: 'reduce' });
		await t.viewport(1920, 1080);
		const f = await t.app.open();
		await f.locator('#tab-projects').click();
		const state = () => f.evaluate(() => ({
			page: window.PM_PAGES.current,
			active: window.PM_PROJECTS.all().find(p => p.active)?.id,
			shell: window.PM7_SETTINGS_TOME.project()?.id,
			target: window.PM12_KIMI.transferProject()?.id,
			menu: Array.from(document.querySelectorAll('#projectMenu [data-project]'), row => row.dataset.project)
		}));
		const before = await state();
		for (const id of ['experiment', 'garden-notes']) {
			const row = f.locator('#pjxc .pjxc-row[data-pid="' + id + '"]');
			const guard = id === 'experiment' ? f.locator('[data-plate="repair"] .pjx-choice').first() : f.locator('#rsStage .pmn-title').filter({ hasText: 'Can’t open garden-notes' }).last();
			for (const [name, open] of [
				['Project settings', () => f.locator('[data-c-key="h:settings"]').click()],
				['Backup settings', () => f.evaluate(id => window.PM_PROJECTS.ACTIONS.backup_settings.run(id), id)]
			]) {
				await row.click();
				await open();
				await guard.waitFor({ state: 'visible' });
				await t.visible(guard, id + ' ' + name + ' uses the same response as Open');
				await t.equal(id + ' ' + name + ' leaves the shell and picker unchanged', JSON.stringify(await state()), JSON.stringify(before));
			}
			await f.locator('[data-c-key="h:more"]').click();
			await f.getByRole('menu', { name: 'More for ' + id, exact: true }).getByText('Copy settings from another Project…', { exact: true }).click();
			await f.locator('#panel-settings.active .o55-xfer-start [data-action="pm51-transfer-start"][data-mode="copy"]').click();
			const wizard = f.locator('.o55g-win').last();
			const into = wizard.getByText('Copied into', { exact: true });
			await into.waitFor({ state: 'visible' });
			await t.check('Copy settings still names ' + id + ' in Copied into', (await into.evaluate(el => el.parentElement.parentElement.innerText)).includes(id));
			await t.equal(id + ' copy opens only the detached Transfer destination', JSON.stringify(await state()), JSON.stringify({ ...before, page: 'settings', target: id }));
			await wizard.locator('.o55g-close').click();
			await wizard.waitFor({ state: 'hidden' });
			await f.locator('#tab-projects').click();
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
