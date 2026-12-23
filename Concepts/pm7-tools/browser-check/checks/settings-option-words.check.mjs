import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '../../../..');
const O55 = path.join(ROOT, 'Concepts/onboarding/opus-5.5/src/settings/o55');
const inventory = JSON.parse(fs.readFileSync(path.join(ROOT, 'Plans/settings_inventory.json'), 'utf8')).settings;
const bySetting = JSON.parse(fs.readFileSync(path.join(O55, 'labels.json'), 'utf8')).bySetting;
const DRAWN_BY_MODEL_PICKER = 'model_picker';
const labelled = inventory.filter((row) => row.option_labels && row.type !== DRAWN_BY_MODEL_PICKER);
const DRAWN = ['branching.worktrees.run-lineage-detail', 'branching.worktrees.run-lineage-kinds'];

async function settings(t, look, width) {
	await t.viewport(width, 900);
	const f = await t.app.open();
	await t.app.look(look);
	await f.locator('#tab-settings').click();
	await t.settle();
	return f;
}

export const tests = {};

tests['every choice reads the words written for it'] = async (t) => {
	const f = await settings(t, 'basic-dark', 1280);
	const read = await f.evaluate((ids) => ids.map(([id, options]) => ({
		id,
		own: PM51.rowMeta(id).options || {},
		shown: Object.fromEntries(options.map((o) => [o, PM51.valueLabel(id, o)])),
	})), labelled.map((row) => [row.id, Object.keys(row.option_labels)]));
	const wrong = [];
	for (const { id, own, shown } of read) {
		const written = labelled.find((row) => row.id === id).option_labels;
		for (const [option, words] of Object.entries(shown)) {
			const expected = own[option] ?? bySetting[id]?.[option] ?? written[option];
			const followsWith = `${expected} · `;
			if (words !== expected && !words.startsWith(followsWith)) wrong.push(`${id} ${option}: reads "${words}", written "${expected}"`);
		}
	}
	const choices = read.reduce((n, { shown }) => n + Object.keys(shown).length, 0);
	await t.check(`${read.length} settings, ${choices} choices read their own words`, read.length > 0 && wrong.length === 0, wrong.join('\n'));
};

tests['no two choices of one setting read the same'] = async (t) => {
	const f = await settings(t, 'basic-dark', 1280);
	const listed = inventory.map((row) => [row.id, (row.options || []).filter((o) => typeof o === 'string')]);
	const read = await f.evaluate((rows) => rows.flatMap(([id, options]) => {
		const { choices = [], valueChoices = [] } = PM51.rowMeta(id);
		return [options, choices, valueChoices].filter((list) => list.length > 1).map((list) => ({ id, words: list.map((o) => [o, PM51.valueLabel(id, o)]) }));
	}), listed);
	const same = read.flatMap(({ id, words }) => words.flatMap(([a, said], i) => words.slice(i + 1).filter(([, other]) => other === said).map(([b]) => `${id}: ${a} and ${b} both read "${said}"`)));
	await t.check(`${read.length} lists of choices, each choice its own words`, read.length > 0 && same.length === 0, same.join('\n'));
};

tests['the service lists offer ChatGPT / Codex and the OpenAI API key as two services'] = async (t) => {
	const f = await settings(t, 'basic-dark', 1280);
	const TRY_ORDER = 'ai.models.provider-priority', TRIED_FIRST = 'ai.models.default-provider';
	const read = await f.evaluate(([order, first]) => {
		const words = (id, option) => PM51.valueLabel(id, option);
		return {
			order: PM51.rowMeta(order).valueChoices.map((o) => [o, words(order, o)]),
			first: PM51.rowMeta(first).choices.map((o) => [o, words(first, o)]),
		};
	}, [TRY_ORDER, TRIED_FIRST]);
	for (const [list, offered] of Object.entries(read)) {
		const said = Object.fromEntries(offered);
		await t.check(`${list}: both services, each by its own name`, said.codex === 'ChatGPT / Codex' && said.openai === 'OpenAI API key', JSON.stringify(said));
	}
	const stored = inventory.find((row) => row.id === TRY_ORDER).default;
	const offered = Object.fromEntries(read.order);
	await t.check('the standard order is Claude, ChatGPT / Codex, Gemini API', stored.map((o) => offered[o]).join(', ') === 'Claude, ChatGPT / Codex, Gemini API', stored.join(', '));
	await f.evaluate((id) => PM51.revealSetting(id), TRY_ORDER);
	const row = f.locator(`[id="setting-${TRY_ORDER}"]`).first();
	await row.waitFor({ state: 'visible', timeout: 15000 });
	await t.settle();
	const text = (await row.innerText()).replace(/\s+/g, ' ');
	const places = ['Claude', 'ChatGPT / Codex', 'Gemini API'].map((name) => text.indexOf(name));
	await t.check('the row shows that order', places.every((at, i) => at >= 0 && (i === 0 || at > places[i - 1])) && !text.includes('OpenAI API key'), text);
};

for (const look of ['basic-dark', 'friendly-light', 'nier-dark', 'glass-light']) for (const width of [1280, 860]) {
	tests[`drawn rows ${look} ${width}`] = async (t) => {
		const f = await settings(t, look, width);
		for (const id of DRAWN) {
			await f.evaluate((i) => PM51.revealSetting(i), id);
			const row = f.locator(`[id="setting-${id}"]`).first();
			await row.waitFor({ state: 'visible', timeout: 15000 });
			await t.settle();
			await row.scrollIntoViewIfNeeded();
			const seen = await row.evaluate((el) => {
				const r = el.getBoundingClientRect();
				const clipped = [...el.querySelectorAll('*')].filter((n) => !n.children.length && n.textContent.trim() && n.scrollWidth > n.clientWidth + 1 && getComputedStyle(n).overflow !== 'visible' && getComputedStyle(n).textOverflow !== 'ellipsis').map((n) => n.textContent.trim());
				return { text: el.innerText, right: r.right, width: innerWidth, clipped };
			});
			const { type, option_labels: words, default: value } = inventory.find((r) => r.id === id);
			const expected = type === 'multiselect' ? Object.values(words) : [words[value]];
			const missing = expected.filter((w) => !seen.text.includes(w));
			await t.check(`${id}: shows its own words`, missing.length === 0, `missing ${missing.join(', ')} in: ${seen.text}`);
			await t.check(`${id}: fits, nothing clipped`, seen.right <= seen.width + 1 && seen.clipped.length === 0, JSON.stringify(seen));
			if (look === 'basic-dark') await t.crop(`${id.split('.').pop()}-${width}`, `[id="setting-${id}"]`, `${id} at ${width}`);
		}
	};
}
