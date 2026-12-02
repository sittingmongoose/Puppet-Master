// Scan the kit without starting any of the tools it inspects.
import { spawnSync } from 'node:child_process';
import { readdirSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const self = fileURLToPath(import.meta.url);
const root = resolve(process.argv[2] ?? fileURLToPath(new URL('../..', import.meta.url)));
const moduleName = 'child_process';
const methods = new Set(['spawn', 'spawnSync', 'execFile', 'execFileSync', 'exec', 'execSync', 'fork']);
const key = (node, computed) => !computed && node.type === 'Identifier' ? node.name : node.value;

function hidden(call, method) {
	const [, second, third] = call.arguments;
	const options = method === 'exec' || method === 'execSync' || second?.type === 'ObjectExpression' ? second : third;
	if (options?.type !== 'ObjectExpression' || call.arguments.some((arg) => arg.type === 'SpreadElement')) return false;
	for (const prop of options.properties.toReversed()) {
		// An unknown key or spread can override an earlier property.
		if (prop.type === 'SpreadElement') return false;
		const name = key(prop.key, prop.computed);
		if (name === undefined) return false;
		if (name === 'windowsHide') return prop.kind === 'init' && prop.value.type === 'Literal' && prop.value.value === true;
	}
	return false;
}

function inspect(tree, report) {
	const parents = new Map();
	const identifiers = new Map();
	function walk(node, parent) {
		parents.set(node, parent);
		if (node.type === 'Identifier') {
			if (!identifiers.has(node.name)) identifiers.set(node.name, []);
			identifiers.get(node.name).push(node);
		}
		for (const value of Object.values(node)) {
			for (const child of Array.isArray(value) ? value : [value]) {
				if (child?.type) walk(child, node);
			}
		}
	}
	walk(tree, null);

	const followed = new Set();
	function bind(binding, method, scope = tree) {
		if (binding.type === 'ObjectPattern' && method === '*') {
			for (const prop of binding.properties) {
				if (prop.type !== 'Property') report(prop, 'unsupported child_process destructuring');
				else {
					const name = key(prop.key, prop.computed);
					if (methods.has(name) || name === 'default') bind(prop.value, name === 'default' ? '*' : name, scope);
					else if (name === undefined) report(prop, 'unresolved child_process member');
				}
			}
			return;
		}
		if (binding.type !== 'Identifier') {
			report(binding, 'unsupported child_process binding');
			return;
		}
		for (const use of identifiers.get(binding.name)) {
			const parent = parents.get(use);
			if (use === binding || parent.type.startsWith('Import')) continue;
			if (use.start < scope.start || use.end > scope.end) continue;
			if (!parent.computed && (parent.key === use || parent.property === use)) continue;
			follow(use, method);
		}
	}

	function follow(node, method) {
		if (followed.has(node)) return;
		followed.add(node);
		const parent = parents.get(node);
		if (parent.type === 'AwaitExpression') follow(parent, method);
		else if (parent.type === 'VariableDeclarator' && parent.init === node) bind(parent.id, method);
		else if (parent.type === 'AssignmentPattern' && parent.right === node) bind(parent.left, method);
		else if (method === '*' && parent.type === 'MemberExpression' && parent.object === node) {
			const name = key(parent.property, parent.computed);
			if (methods.has(name) || name === 'default') follow(parent, name === 'default' ? '*' : name);
			else if (name === 'then') {
				const call = parents.get(parent);
				const callback = call.type === 'CallExpression' && call.callee === parent && call.arguments[0];
				if (callback?.params?.[0]) bind(callback.params[0], '*', callback);
				else report(parent, 'unsupported child_process import callback');
			} else report(parent, 'unsupported child_process member');
		} else if (method !== '*' && parent.type === 'CallExpression' && parent.callee === node) {
			if (!hidden(parent, method)) report(parent, method + ' requires windowsHide: true in its options');
		} else if (method !== '*' && parent.type === 'CallExpression' && parent.callee.name === 'promisify' && parent.arguments[0] === node) {
			follow(parent, method);
		} else report(node, 'unsupported child_process use');
	}

	for (const [node, parent] of parents) {
		if (node.type !== 'Literal' || (node.value !== moduleName && node.value !== 'node:' + moduleName)) continue;
		if (parent.type === 'ImportDeclaration') {
			for (const spec of parent.specifiers) {
				const name = spec.type === 'ImportSpecifier' ? key(spec.imported, false) : 'default';
				if (methods.has(name) || name === 'default') bind(spec.local, name === 'default' ? '*' : name);
			}
		} else if (parent.type === 'ImportExpression') follow(parent, '*');
		else if (parent.type === 'CallExpression' && parent.arguments[0] === node) follow(parent, '*');
		else if (parent.type.startsWith('Export')) report(node, 'unsupported child_process re-export');
	}
}

if (process.execArgv.includes('--expose-internals')) {
	// Node ships Acorn. Parse real argument lists and option objects without a kit dependency or npm install.
	const { parse } = createRequire(import.meta.url)('internal/deps/acorn/acorn/dist/acorn');
	const problems = [];
	for (const entry of readdirSync(root, { recursive: true, withFileTypes: true })) {
		if (!entry.isFile() || !/\.[cm]?js$/.test(entry.name)) continue;
		const file = join(entry.parentPath, entry.name);
		const source = readFileSync(file, 'utf8');
		inspect(parse(source, { ecmaVersion: 'latest', sourceType: 'module', locations: true }),
			(node, reason) => problems.push(`${relative(root, file)}:${node.loc.start.line}: ${reason}`));
	}
	if (problems.length) {
		console.error(problems.sort().join('\n'));
		process.exitCode = 1;
	} else console.log('PASS child-process calls hide their Windows consoles');
} else {
	const scan = spawnSync(process.execPath, ['--expose-internals', self, root], { stdio: 'inherit', windowsHide: true });
	if (scan.error) throw scan.error;
	process.exitCode = scan.status ?? 1;
}
