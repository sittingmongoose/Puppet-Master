// FO-134's naming rule for a Settings row's value control, as one pure function (settings-base-words checks it).
//
// The rule's job: a control must not be named by the inventory instead of the row ("Show Actual Model Used" where the
// row says "Say when a different model answered"). It must not become the opposite fault either — a false stop on a
// purpose-named control inside a labelled row, which is correct product naming and the PM7 lead's 2026-11-30 ruling:
// a composite editor names its group after the row ("Model nicknames") and each control inside it for what that control
// does ("Model the new nickname means", "New nickname"); a labelled field inside a row names its picker for what it
// does ("Add a backup model" under "Service and model"). Rows BASEWORDS-COMPOSITE and PM7KIT-681-PURPOSE-NAMED-PICKER.
//
// So a control passes when its accessible name is:
//   - the row's own label ("Theme"), the original FO-134 rule; or
//   - the control's own visible words, then its row's label ("Set a number: Randomness"); or
//   - the row's list form, "<row>: N items. Edit"; or
//   - a purpose name, in a row that is a labelled editor: its value slot shows a group/list/field whose label IS the
//     row's label ("Model nicknames"), or the control sits inside a labelled field of its own ("Service and model").
//     Then only when the name is non-empty, not generic ("Select", "Choose…"), names no other row on the page, and is
//     unique in its row.
// Anything else fails, and the failure says which: empty, generic, another row's label, or the inventory's.

const trim = (s) => String(s == null ? '' : s).replace(/\s+/g, ' ').trim();

// A name that names the kind of control, not what it does: it could sit on anything, so it cannot stand in for a label.
const GENERIC = new Set([
	'select', 'select…', 'select...', 'select an option', 'select option', 'select a model…', 'select a model...',
	'choose', 'choose…', 'choose...', 'choose an option', 'choose option', 'choose a model…', 'choose a model...',
	'pick', 'pick…', 'pick...', 'pick an option', 'change', 'change…', 'change...', 'edit', 'edit…', 'edit...',
	'add', 'add…', 'add...', 'open', 'open…', 'open...', 'more', 'more…', 'more...', 'options', 'option', 'settings',
	'setting', 'value', 'field', 'control', 'dropdown', 'drop-down', 'menu', 'item', 'button', 'checkbox', 'input',
	'toggle', 'switch', 'none', 'default', 'custom', 'set a value', 'set a number',
]);

const hasWord = (s) => /[a-z0-9]/i.test(s);
const same = (a, b) => trim(a).toLowerCase() === trim(b).toLowerCase() && !!trim(a);

// The row's list form: a button that says its count after the name ("Name: 3 items. Edit").
export function isListForm(name, own) {
	return name.startsWith(own + ': ') && name.endsWith('. Edit');
}

export function modelPickerLabel(accessibleName, label) {
	const named = trim(accessibleName), base = trim(label);
	if (!base) return named;
	return named === base || named.startsWith(base + ': ') ? base : named;
}

// Is this a name for what the control does, given the row it sits in and the page's other rows?
export function isPurposeName(name, own, otherRowLabels = []) {
	const n = trim(name);
	if (!n || !hasWord(n)) return false;
	if (same(n, own)) return false;
	if (GENERIC.has(n.toLowerCase())) return false;
	return !otherRowLabels.some((o) => same(n, o));
}

// row: { id, own, named, visible, group, nested, names }   gathered from the page by the check
//   own     the row's own visible label (its .setting-label's own text)
//   named   the control's accessible name (a model picker can append its selected value)
//   visible the control's own visible words
//   actionName  the expected name of a known action in this slot, else ''
//   group   the label of a visible group/list/field in the row's value slot that is named after the row, else ''
//   nested  the label of a labelled field this control sits inside within the row, else ''
//   names   every name the row's value slot states (uniqueness)
// otherRowLabels: the own labels of the page's other rows ("names a different row still fails")
// returns { ok, why } — why says which rule decided it, for the failure line
export function namingVerdict(row, otherRowLabels = []) {
	const own = trim(row && row.own);
	const named = trim(row && row.named);
	if (!own) return { ok: true, why: 'no own label' };            // nothing to compare: the row states no label
	if (named && named === trim(row.actionName)) return { ok: true, why: 'names its action' };
	const visible = trim(row && row.visible);
	if (visible && named === `${visible}: ${own}`) return { ok: true, why: 'its own words and its row' };
	if (named === own) return { ok: true, why: 'named by its row' };
	if (named && isListForm(named, own)) return { ok: true, why: 'list count after its name' };
	const group = trim(row && row.group);
	const nested = trim(row && row.nested);
	const names = Array.isArray(row && row.names) ? row.names.map(trim) : [];
	const unique = names.filter((x) => x === named).length <= 1;
	const editor = (group && same(group, own) ? `its group “${group}”` : '') || (nested ? `its field “${nested}”` : '');
	if (editor && isPurposeName(named, own, otherRowLabels) && unique)
		return { ok: true, why: `purpose-named inside ${editor}` };
	if (!named) return { ok: false, why: 'empty name' };
	if (GENERIC.has(named.toLowerCase())) return { ok: false, why: 'generic name' };
	if (otherRowLabels.some((o) => same(named, o))) return { ok: false, why: 'names a different row' };
	if (!unique) return { ok: false, why: 'the same name on more than one control in the row' };
	if (!editor) return { ok: false, why: 'not named by its row' };
	return { ok: false, why: 'not a purpose name' };
}
