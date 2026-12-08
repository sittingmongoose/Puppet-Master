async function chooseLook(t, name) {
	await t.page.evaluate(async (look) => {
		const [family, mode] = look.split('-');
		const opts = { persist: false };
		if (family === 'nier') {
			window.PM_THEME.setMode(mode, opts);
			await window.PM_NIER.set(true, opts);
		} else {
			if (window.PM_NIER.on()) await window.PM_NIER.set(false, opts);
			window.PM_THEME.set(look, opts);
		}
	}, name);
	await t.page.waitForFunction((look) => window.PM_PROJECTS.look() === look && !window.PM_LOOK_COVERED?.(), name, { timeout: 20000 });
}

export function nativeTarget(url, base) {
	let cb = 0;
	return {
		async open(t, { width = null, reduced = true, currentPage = 'projects' } = {}) {
			await t.emulate({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
			await t.page.setViewportSize({ width: Number(width) || 1920, height: 1080 });
			const href = new URL(url);
			href.searchParams.set('o55', 'off');
			href.searchParams.set('cb', Date.now() + '-' + ++cb);
			await t.goto(href.href, { settleMs: 200 });
			const page = t.page;
			await page.waitForFunction(() => window.PM_PROJECTS?.split && window.__PM56_BOOT_OK && window.PM_PROJECT_BOX, null, { timeout: 60000 });
			await page.evaluate((current) => {
				const projects = window.PM_PROJECTS;
				if (window.PJX || document.querySelector('[data-pjx-read], [data-pjx-layer], .pc-dock, #pm7')) throw new Error('A review layer is still present in the product.');
				const reading = () => document.getElementById('pm7-css-projects-reading').sheet;
				window.PJX = Object.create(projects, { read: { value: {
					get() { return reading().disabled ? 'v2' : 'v3'; },
					set(v) { reading().disabled = v !== 'v3'; projects.rerender(); }
				} } });
				if (current !== 'boot') window.PM_PAGES.go(current);
			}, currentPage);
			if (currentPage !== 'boot') {
				const target = currentPage === 'projects' ? '#panel-projects.active #pjxc' : `#panel-${currentPage}.active`;
				await page.locator(target).waitFor({ state: 'visible', timeout: 25000 });
			}
			return page;
		},
		frame: (t) => t.page,
		width: (t, width) => t.page.setViewportSize({ width: Number(width) || 1920, height: t.page.viewportSize().height }),
		async scenario(t, name) {
			await t.page.evaluate((scenario) => window.PM_PROJECTS.resetFixture(scenario), name);
			await t.page.waitForTimeout(250);
		},
		async act(t, name) {
			if (name !== 'new') throw new Error('No native control for ' + name);
			await base.click(t, t.page, '[data-c-key="lib:new"]');
		},
		async moment(t, name) {
			await t.page.evaluate((id) => {
				const p = window.PM_PROJECTS;
				window.PM_PAGES.go('projects');
				p.split.moment(id);
			}, name);
			await t.page.waitForTimeout(250);
		},
		look: chooseLook
	};
}
