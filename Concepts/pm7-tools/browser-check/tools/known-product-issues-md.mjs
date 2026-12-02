import fs from 'node:fs';
import { isMainModule } from '../helpers/is-main.mjs';
import { knownProductIssuesData } from '../helpers/known-product-issues.mjs';

const mdUrl = new URL('../KNOWN-PRODUCT-ISSUES.md', import.meta.url);
const cell = (s) => String(s ?? '').replace(/\|/g, '\\|').replace(/\s+/g, ' ').trim();

export function renderKnownProductIssuesMarkdown(data = knownProductIssuesData()) {
	const rows = data.issues.map((issue) =>
		`| \`${cell(issue.check)}\` | ${cell(issue.rowLabel)} | ${cell(issue.expected)} | ${cell(issue.entry)} |`);
	return `# PM7 kit: known product issues

<!-- Generated from KNOWN-PRODUCT-ISSUES.json by tools/known-product-issues-md.mjs. Edit the JSON, then regenerate this file. -->

PMConcept7 is frozen (Jared, 2026-11-28: polish is redone in the real build). A kit row that fails because the product really has the defect it names stays red: it is never masked, skipped or loosened, so a later regression still shows. The rows below are known product issues. Each is logged on the real-build list (\`${data.realBuildList}\`). When one of these rows fails with the numbers given here, the kit prints it as "known product issue, real-build list <entry>", still as a failure. When it fails with different numbers the kit prints it as a new failure; when it passes, look again.

| Check | Row | Expected result on the stock page | Real-build list entry |
|---|---|---|---|
${rows.join('\n')}

The first two rows read this way once \`fix/pm7-kit-day2-20261130\` and \`fix/pm7-kit-basewords-20261130\` land; before that, main's copies of those checks do not yet reach these defects.
`;
}

export function writeKnownProductIssuesMarkdown(data) {
	const text = renderKnownProductIssuesMarkdown(data);
	fs.writeFileSync(mdUrl, text);
	return text;
}

if (isMainModule(import.meta.url)) {
	const check = process.argv.includes('--check');
	const text = renderKnownProductIssuesMarkdown();
	let current = '';
	try { current = fs.readFileSync(mdUrl, 'utf8'); } catch {}
	if (check) {
		if (current !== text) {
			console.error('KNOWN-PRODUCT-ISSUES.md is not generated from KNOWN-PRODUCT-ISSUES.json; run node tools/known-product-issues-md.mjs');
			process.exit(1);
		}
		console.log('PASS KNOWN-PRODUCT-ISSUES.md matches KNOWN-PRODUCT-ISSUES.json');
	} else {
		writeKnownProductIssuesMarkdown();
		console.log('wrote KNOWN-PRODUCT-ISSUES.md');
	}
}
