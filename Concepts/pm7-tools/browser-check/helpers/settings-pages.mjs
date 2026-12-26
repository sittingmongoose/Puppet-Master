export const frames = f => f.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done()))));

export async function goPage(f, page) {
	await f.evaluate((p) => window.PM51.go(p.domain, p.ws), page);
	if (page.ws) {
		await f.locator(`[data-continuous-workspace-body="${page.ws}"][data-workspace-mounted="true"]`).first().waitFor({ timeout: 15000 });
		await f.evaluate((p) => {
			const tab = p.tab && document.querySelector(`[data-continuous-workspace-body="${p.ws}"] .manager-tab[data-tab="${p.tab}"]`);
			if (tab && !tab.classList.contains('active')) tab.click();
		}, page);
		await f.waitForFunction((p) => {
			if (document.querySelector('.tab-swap-a, .tab-swap-b')) return false;
			const manager = document.querySelector(`[data-continuous-workspace-body="${p.ws}"] .pm51-mgr`);
			if (!manager) return true;
			if (manager.querySelectorAll(':scope > .manager-body').length !== 1) return false;
			const active = manager.querySelector(':scope > .pm51-tabs .manager-tab.active');
			return !p.tab || (!!active && active.getAttribute('data-tab') === p.tab);
		}, page, { timeout: 8000 });
		await f.evaluate((p) => {
			const body = document.querySelector(`[data-continuous-workspace-body="${p.ws}"]`);
			for (const d of body.querySelectorAll('details.pm51-advanced')) d.open = true;
			if (window.PM51.fillDisclosure) window.PM51.fillDisclosure(body);
		}, page);
	}
	await frames(f);
	await f.evaluate(() => Promise.allSettled(document.getElementById('panel-settings').getAnimations({ subtree: true })
		.filter((a) => a.playState === 'running' && Number.isFinite(a.effect?.getComputedTiming().endTime)).map((a) => a.finished)));
	await frames(f);
}

export async function listPages(f, wanted = null) {
	const pages = [{ domain: 'home', ws: '', tab: '' }];
	const domains = await f.evaluate(() => [...new Set([...document.querySelectorAll('#pm-settings-root .domain-link[data-domain]')].map((el) => el.getAttribute('data-domain')))]);
	for (const domain of domains) {
		await f.evaluate((d) => window.PM51.go(d, '__domain__'), domain);
		await f.locator('#pm-settings-root .workspace-tab[data-workspace]').first().waitFor({ state: 'attached' });
		const spaces = await f.evaluate(() => [...document.querySelectorAll('#pm-settings-root .workspace-tab[data-workspace]')].map((el) => el.getAttribute('data-workspace')));
		for (const ws of spaces) {
			if (wanted && !wanted.includes(ws)) continue;
			await goPage(f, { domain, ws, tab: '' });
			const tabs = await f.evaluate((w) => [...document.querySelectorAll(`[data-continuous-workspace-body="${w}"] .manager-tab[data-tab]`)].map((el) => el.getAttribute('data-tab')), ws);
			for (const tab of tabs.length ? tabs : ['']) pages.push({ domain, ws, tab });
		}
	}
	return pages;
}
