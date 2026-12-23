import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import pm_ea_form_copies as copies  # noqa: E402

TOOL = 'Plans/tool_invoked.v2.schema.json'
REQUESTED = 'Plans/event_payloads/s2/approval_chat_tool_requested.v2.schema.json'
TREE = copies.Forms(ROOT)
EVENT_ROWS = {row['event_type']: row for row in TREE.document(copies.EVENTS)['families']}
STORED_ROWS = {row['family_id']: row for row in TREE.document(copies.STORAGE)['families']}
ORIGINS = copies.payload_origins(TREE, EVENT_ROWS)
SELECTED_FORMS = copies.selected_forms(TREE, EVENT_ROWS, {})
KEPT_EDITIONS = copies.kept_editions(TREE)
KEPT_FORMS = [(record, edition, reference) for record, held in KEPT_EDITIONS.items() for edition, references in held.items() for reference in references]
KEPT = [(row, reader) for _, row in copies.event_rows(TREE, EVENT_ROWS) for reader in row.get('kept_readers', []) if 'source_schema_ref' in reader]


def document(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def file_of(reference):
    return reference.partition('#')[0]


def with_changed(changed):
    forms = copies.Forms(ROOT)
    forms.__dict__.update({name: getattr(TREE, name) for name in ('paths', 'indexes', 'by_identity')}, documents={**TREE.documents, **changed})
    return forms


def loosened(source, *parts):
    for part in parts:
        for form in source['properties'][part]['anyOf']:
            form.pop('allOf', None)
            meta = form.get('properties', {}).get('meta', {})
            for rules in [meta, *meta.get('anyOf', [])]:
                rules.pop('allOf', None)


class FormCopies(unittest.TestCase):
    def problems(self, **changed):
        return copies.compare(with_changed(dict(changed.values())), {})['problems']

    def test_the_tree_agrees_and_its_compositions_are_named_as_not_compared(self):
        result = copies.check(ROOT)
        self.assertEqual(result['problems'], [])
        self.assertEqual(result['stored_compositions_not_compared'], document(copies.SHARED_VALUES)['stored_compositions'])

    def test_an_index_row_that_names_the_earlier_form_is_reported(self):
        path = 'Plans/dch_event_contracts.json'
        index = document(path)
        row, = [value for _, value in copies.index_rows(index) if isinstance(value, dict)
                and value.get('event_type') == 'chat.thread_worktree_unbound' and 'payload_schema_ref' in value]
        named = row['payload_schema_ref']
        text = json.dumps(named).replace('.v2.schema.json', '.schema.json')
        self.assertNotEqual(json.loads(text), named)
        row['payload_schema_ref'] = json.loads(text)
        found = self.problems(index=(path, index))
        self.assertTrue(found and all('chat.thread_worktree_unbound' in item for item in found), found)

    def test_an_index_row_that_names_only_a_file_is_right_when_its_root_is_exactly_the_selected_form(self):
        files = set()
        for path in TREE.indexes:
            index, cut = document(path), []
            for place, row in copies.index_rows(index):
                named = row.get('payload_schema_ref') if isinstance(row, dict) and row.get('event_type') in EVENT_ROWS else None
                if isinstance(named, str) and '#' not in named:
                    files.add(named)
                elif isinstance(named, str) and row.get('kept_readers'):
                    row['payload_schema_ref'] = file_of(named)
                    cut.append(f"{path}{place} {row['event_type']}: payload_schema_ref {file_of(named)} is not selected by the registry")
            if cut:
                found = copies.index_problems(with_changed({path: index}), EVENT_ROWS, STORED_ROWS)[1]
                self.assertEqual([item for item in found if 'is not selected' in item], cut)
        joined = [path for path in sorted(files) if len(document(path).get('oneOf', [])) > 1]
        self.assertGreater(len(joined), 10)
        shortened = {path: document(path) for path in joined}
        for form in shortened.values():
            form['oneOf'].pop()
        found = copies.index_problems(with_changed(shortened), EVENT_ROWS, STORED_ROWS)[1]
        self.assertEqual([path for path in joined if not any(f' {path} is not selected' in item for item in found)], [])

    def test_a_kept_reader_that_names_another_record_is_reported(self):
        path = 'Plans/dt_event_contracts.json'
        index = document(path)
        readers = [(row, reader) for _, row in copies.index_rows(index) if isinstance(row, dict) for reader in row.get('kept_readers', [])]
        self.assertGreater(len(readers), 1)
        first, second = readers[:2]
        first[1]['source_schema_ref'], second[1]['source_schema_ref'] = second[1]['source_schema_ref'], first[1]['source_schema_ref']
        found = copies.index_problems(with_changed({path: index}), EVENT_ROWS, STORED_ROWS)[1]
        self.assertEqual([item.split(' ')[1:6] for item in found], [[f"{row['event_type']}:", 'kept', 'reader', 'source_schema_ref', reader['source_schema_ref']] for row, reader in (first, second)])

    def index_rows_with_kept_editions(self):
        for path in TREE.indexes:
            for place, row in copies.index_rows(TREE.document(path)):
                if isinstance(row, dict) and row.get('event_type') in KEPT_EDITIONS and 'payload_schema_ref' in row:
                    yield path, place, row

    def found_with_readers(self, path, place, readers):
        index = document(path)
        row = copies.step(index, place)
        row.pop('kept_readers', None)
        row.update(readers)
        return [item.split(': ', 1)[1] for item in copies.index_problems(with_changed({path: index}), EVENT_ROWS, STORED_ROWS)[1]]

    def test_an_index_row_names_exactly_the_kept_editions_of_the_registry(self):
        rows = list(self.index_rows_with_kept_editions())
        self.assertGreater(len({path for path, _, _ in rows}), 1)
        for path, place, row in rows:
            readers, live = row['kept_readers'], EVENT_ROWS[row['event_type']]['family_revision']
            name = 'family_revision' if 'family_revision' in readers[0] else 'revision'
            for position, reader in enumerate(readers):
                lacks = f'kept_readers lacks {reader[name]}, a kept edition of the registry'
                more = 'kept reader {} is one more than the registry keeps'
                others = readers[:position] + readers[position + 1:]
                for label, changed, wanted in (
                        ('as it is', dict(kept_readers=readers), []), ('one missing', dict(kept_readers=others), [lacks]),
                        ('one too many', dict(kept_readers=readers + [{**reader, name: '9.0.0'}]), [more.format('9.0.0')]),
                        ('the selected edition', dict(kept_readers=readers + [{**reader, name: live}]), [more.format(live)]),
                        ('one twice', dict(kept_readers=readers + [reader]), [more.format(reader[name])]),
                        ('another in its place', dict(kept_readers=others + [{**reader, name: '9.0.0'}]), [lacks, more.format('9.0.0')])):
                    with self.subTest(event=row['event_type'], change=label):
                        self.assertEqual(self.found_with_readers(path, place, changed), wanted)
            with self.subTest(event=row['event_type'], change='no list at all'):
                self.assertEqual(len(self.found_with_readers(path, place, {})), len(readers))

    def test_an_index_row_of_an_event_with_several_kept_editions_names_each_of_them(self):
        path, index = next((path, document(path)) for path in TREE.indexes if any(path == home for home, _, _ in self.index_rows_with_kept_editions()))
        list_name = next(place for home, place, _ in self.index_rows_with_kept_editions() if home == path).split('/')[1]
        several = [(event, held) for event, held in KEPT_EDITIONS.items() if len(held) > 1]
        self.assertGreater(len(several), 1)
        for event, held in several:
            readers = [dict(revision=edition, payload_schema_ref=reference.rstrip('#')) for edition, references in held.items() for reference in references]
            for kept in [readers, *([one] for one in readers), []]:
                with self.subTest(event=event, kept=[reader['revision'] for reader in kept]):
                    row = dict(event_type=event, payload_schema_ref=EVENT_ROWS[event]['payload_schema_ref'], kept_readers=kept)
                    changed = {**index, list_name: [*index[list_name], row]}
                    found = copies.index_problems(with_changed({path: changed}), EVENT_ROWS, STORED_ROWS)[1]
                    missing = sorted(held.keys() - {reader['revision'] for reader in kept})
                    self.assertEqual([item.split(': ', 1)[1] for item in found], [f'kept_readers lacks {edition}, a kept edition of the registry' for edition in missing])

    def test_a_form_of_an_event_that_does_not_name_itself_is_reported(self):
        references = {reference for _, _, reference in copies.payload_references(EVENT_ROWS)} | {reference for _, _, reference in KEPT_FORMS}
        spelled = {reference for reference in references if copies.schema_ids(TREE.spelled_out(*TREE.owner(reference))[1])}
        self.assertGreater(min(len(spelled), len(references - spelled)), 100)

        def without(node, *names):
            if isinstance(node, list):
                return [without(item, *names) for item in node]
            if not isinstance(node, dict):
                return node
            return {key: without(value, *names) for key, value in node.items() if key not in names or not isinstance(value, (str, dict))}
        documents = {path: form for path, form in TREE.documents.items() if path.endswith('.schema.json') or path in (copies.EVENTS, copies.STORAGE)}
        for names, wanted in ((('$id',), references - spelled), (('$id', 'schema_id'), references)):
            with self.subTest(taken_out=names):
                found = copies.unnamed_form_problems(with_changed({path: without(form, *names) for path, form in documents.items()}), EVENT_ROWS)
                self.assertEqual({item.split(': ', 1)[0] for item in found if item.endswith('neither a schema_id value nor an $id')}, wanted)

    def test_a_stored_copy_that_lost_its_required_fields_is_reported(self):
        for family in ('ea_s2_approval_chat_tool_requested_publication', 'ea_s2_approval_chat_tool_resolved_publication',
                       'ea_w3h_goal_continuation_evaluated_publication'):
            with self.subTest(family=family):
                storage = document(copies.STORAGE)
                row, = [value for value in storage['families'] if value['family_id'] == family]
                row['value_schema']['required'] = []
                found = self.problems(storage=(copies.STORAGE, storage))
                self.assertTrue(found and all(family in item for item in found), found)

    def test_an_owner_form_that_moved_without_its_copy_is_reported(self):
        form = document(REQUESTED)
        form['$defs']['publication']['additionalProperties'] = True
        found = self.problems(form=(REQUESTED, form))
        self.assertTrue(found and all('ea_s2_approval_chat_tool_requested_publication' in item for item in found), found)

    def test_a_composition_that_is_not_listed_is_compared_as_a_copy(self):
        rules = document(copies.SHARED_VALUES)
        rules['stored_compositions'].remove('onboarding_state')
        rules['stored_compositions'].append('nothing')
        found = self.problems(rules=(copies.SHARED_VALUES, rules))
        self.assertEqual({'onboarding_state' in item for item in found[1:]}, {True})
        self.assertIn('composition nothing is no stored family', found[0])

    def loosened_sources(self, *parts):
        form, storage = document(TOOL), document(copies.STORAGE)
        for name in ('tool_invoked_source', 'tool_invoked_application_source'):
            loosened(form['$defs'][name], *parts)
            row, = [value for value in storage['families'] if value['family_id'] == 'dt_' + name]
            loosened(row['value_schema'], *parts)
        return self.problems(form=(TOOL, form), storage=(copies.STORAGE, storage))

    def test_an_inner_payload_copy_without_its_rules_is_reported_although_the_stored_copy_agrees(self):
        found = self.loosened_sources('payload', 'owner_result')
        self.assertTrue(found and all('/properties/payload/' in item for item in found), found)

    def test_a_reported_result_without_its_rules_is_reported_although_the_stored_copy_agrees(self):
        found = self.loosened_sources('owner_result')
        self.assertTrue(found and all('owner_result meta' in item for item in found), found)


class PayloadCopies(unittest.TestCase):
    def setUp(self):
        self.registry = document(copies.STORAGE)
        self.stored = {row['family_id']: row for row in self.registry['families']}
        self.files = {path: document(path) for path in {file_of(row['source_schema_ref']) for row, _ in KEPT}}

    def problems(self):
        forms = with_changed({**self.files, copies.STORAGE: self.registry})
        return [*copies.stored_copy_problems(forms, self.stored)[-1], *copies.inner_copy_problems(forms, EVENT_ROWS, self.stored)[-1]]

    def reported_places(self):
        return {item.partition(': ')[0] for item in self.problems()}

    def sources(self):
        for row, _ in KEPT:
            for name in ('source_schema_ref', 'application_source_schema_ref'):
                for stored in self.stored.values():
                    if stored['value_schema_ref'] == row.get(name):
                        path, _, pointer = row[name].partition('#')
                        yield row, row[name], f"{copies.STORAGE} {stored['family_id']} ", copies.step(self.files[path], pointer), stored['value_schema']

    def test_every_opened_payload_copy_is_reported(self):
        documents = {**self.files, **{where: copied for _, _, where, _, copied in self.sources()}}
        opened = {where + place: node for where, form in documents.items() for place, named, node in copies.named_forms(form, ORIGINS.keys())
                  if not any(where + place in ORIGINS[identity] for identity in named)}
        self.assertGreaterEqual(len(opened), 28)
        for node in opened.values():
            self.assertIs(node['additionalProperties'], False)
            node['additionalProperties'] = True
        self.assertEqual(opened.keys() - self.reported_places(), set())

    def test_a_condition_is_a_copy_only_when_it_names_more_than_the_identity(self):
        conditions = []
        for row, reference, _, owned, copied in self.sources():
            named = {'schema_id': {'const': row['payload_schema_id']}}
            rule = {'if': {'properties': {'payload': {'properties': named, 'required': ['schema_id']}}, 'required': ['payload']}, 'then': {'required': ['payload']}}
            owned['allOf'] = copied['allOf'] = [*owned['allOf'], rule]
            fields = copies.step(self.files[file_of(reference)], row['payload_schema_ref'].partition('#')[2])['properties']
            conditions.append((named, next({name: fields[name]} for name in fields if name != 'schema_id')))
        self.assertGreater(len(conditions), 5)
        self.assertEqual(self.problems(), [])
        for named, further in conditions:
            named.update(further)
        self.assertEqual(len([place for place in self.reported_places() if place.endswith('/if/properties/payload')]), 2 * len(conditions))

    def test_a_payload_that_lost_its_identity_is_reported(self):
        sources = list(self.sources())
        for form in [form for source in sources for form in source[-2:]]:
            for payload in form['properties']['payload']['anyOf']:
                payload.get('properties', {}).pop('schema_id', None)
        self.assertEqual({place for place in self.reported_places() if place.endswith(' payload')}, {f'{reference} payload' for _, reference, _, _, _ in sources})

    def test_a_definition_that_a_stored_copy_brings_along_is_compared(self):
        changed = set()
        for name, row in self.stored.items():
            if file_of(row['value_schema_ref']) != copies.STORAGE:
                for definition, form in row.get('value_schema', {}).get('$defs', {}).items():
                    if definition.endswith('_compatibility_reader'):
                        form['minProperties'] = 99
                        changed.add((name, definition))
        self.assertGreater(len(changed), len(KEPT))
        found = self.problems()
        self.assertEqual([(name, definition) for name, definition in changed if not any(f' {name}' in item and f'#/$defs/{definition}' in item for item in found)], [])

    def test_a_stored_copy_named_by_an_identifier_is_compared(self):
        named = [name for name, row in self.stored.items() if 'value_schema' in row and file_of(row['value_schema_ref']) in TREE.by_identity]
        self.assertGreaterEqual(len(named), 73)
        for name in named:
            self.stored[name]['value_schema']['minProperties'] = 99
        self.assertEqual({f'{copies.STORAGE} {name}' for name in named} - self.reported_places(), set())

    def test_a_materialized_row_without_its_copy_or_without_a_form_is_reported(self):
        sources = [where.split(' ')[1] for _, _, where, _, _ in self.sources()]
        own = [name for name, row in self.stored.items() if file_of(row['value_schema_ref']) == copies.STORAGE]
        del self.stored[sources[0]]['value_schema']
        self.stored[sources[1]]['value_schema_ref'] = 'Plans/nothing.schema.json#/$defs/nothing'
        self.stored[sources[2]]['value_schema_ref'] += '_of_nothing'
        self.stored[own[0]]['value_schema_ref'] = self.stored[own[1]]['value_schema_ref']
        found = {item.split(' ')[1].rstrip(':'): item for item in self.problems()}
        self.assertEqual(found.keys(), {*sources[:3], own[0]})
        self.assertIn('is materialized without a copy', found[sources[0]])
        self.assertIn('names no form', found[sources[1]])
        self.assertIn('names no form', found[sources[2]])
        self.assertIn('is the form of another family', found[own[0]])

    def test_a_root_is_compared_with_the_definition_that_the_registry_selects(self):
        roots = {}
        for reference in sorted(set().union(*ORIGINS.values())):
            path, _, pointer = reference.partition('#')
            identities = copies.schema_ids(TREE.document(path)) if pointer else []
            if identities and ORIGINS.keys() >= set(identities):
                roots.setdefault(len(identities), path)
        self.assertLessEqual({1, 2}, roots.keys())
        for number, path in roots.items():
            with self.subTest(identities=number, path=path):
                self.files = {path: {**document(path), 'additionalProperties': True}}
                self.assertEqual(self.reported_places(), {path + '#'})


class Texts(unittest.TestCase):
    def problems(self, text):
        return copies.text_problems(TREE, EVENT_ROWS, STORED_ROWS, {'text': text})[-1]

    def test_an_earlier_edition_is_reported_unless_its_sentence_calls_it_kept(self):
        statements = ('Current selected assignment (2026-12-23): {0}@{1} is registered', 'Owner contract for {0}@{1} only', 'Exactly {0}@{1} is written',
                      'Closed payload contract for `{0}` {1} under this decision')
        self.assertGreater(len(KEPT), 1)
        for row, reader in KEPT:
            for statement in statements:
                with self.subTest(family=row['event_type'], statement=statement):
                    earlier = statement.format(row['event_type'], reader['family_revision'])
                    found, = self.problems(f'It stands here. {earlier}. A kept reader stays.')
                    self.assertIn(f"names {row['event_type']} {reader['family_revision']}, the registry selects {row['family_revision']}", found)
                    self.assertEqual(self.problems(f'It stands here. {earlier}, a kept reader. More.'), [])
                    self.assertEqual(self.problems(statement.format(row['event_type'], row['family_revision']) + '.'), [])

    def test_a_form_of_an_earlier_edition_is_reported_unless_its_sentence_calls_it_kept(self):
        for row, reader in KEPT:
            for name in [name for name in reader if name.endswith('_schema_ref')]:
                with self.subTest(family=row['event_type'], reference=name):
                    found, = self.problems(f'The strict form is {reader[name]}. Read it.')
                    self.assertIn(f'names {reader[name]}, the registry selects {row[name]}', found)
                    self.assertEqual(self.problems(f'The strict form is {row[name]}; {reader[name]} is the kept 1.0.0 reader.'), [])

    def reported(self, sentences):
        found = copies.text_problems(TREE, EVENT_ROWS, STORED_ROWS, dict(enumerate(sentences)))[-1]
        return {number: [item.split(': ', 1)[1] for item in found if item.startswith(f'{number}:')] for number in range(len(sentences))}

    def test_every_kept_edition_of_the_registry_is_reported_unless_its_sentence_calls_it_kept(self):
        self.assertEqual({record for record, _, _ in KEPT_FORMS}, {edition['event_type'] for edition in document(copies.EDITION_LIST)['editions']})
        named = [(record, name) for record, _, reference in KEPT_FORMS for name in dict.fromkeys((reference, reference.removesuffix('#')))]
        named += [(record, f'{record}@{edition}') for record, edition, _ in KEPT_FORMS if record in EVENT_ROWS]
        found = self.reported([f'The writer stores the closed payload of {name}.' for _, name in named])
        kept = self.reported([f'The kept reader is {name}.' for _, name in named])
        for number, (record, name) in enumerate(named):
            with self.subTest(record=record, named=name):
                problem, = found[number]
                self.assertTrue(problem.startswith(f"names {name.replace('@', ' ')}, the registry selects "), problem)
                self.assertEqual(kept[number], [])
        selected = [reference for record in KEPT_EDITIONS for item in copies.editions(EVENT_ROWS.get(record, {})) if item.get('payload_schema_ref')
                    for reference in [copies.reference_text(item['payload_schema_ref'])]]
        selected += [STORED_ROWS[record]['value_schema_ref'] for record in KEPT_EDITIONS if record in STORED_ROWS]
        self.assertGreaterEqual(len(selected), len(KEPT_EDITIONS))
        self.assertEqual({number: found for number, found in self.reported([f'The writer stores the closed payload of {name}.' for name in selected]).items() if found}, {})

    def test_every_other_form_of_a_selected_event_is_reported_wherever_it_stands(self):
        names = set(map(copies.without_edition, SELECTED_FORMS))
        kept = {identity for held in KEPT_EDITIONS.values() for references in held.values() for identities in references.values() for identity in identities}
        listed = set(map(copies.without_edition, kept))
        others = {}
        for path in TREE.paths:
            form = TREE.document(path) if path.endswith('.schema.json') else {}
            for reference in [path + '#', *(f'{path}#/$defs/{name}' for name in form.get('$defs', {}))] if form else []:
                earlier = [identity for identity in TREE.identities_at(reference) if identity not in SELECTED_FORMS and copies.without_edition(identity) in names]
                if earlier:
                    others[reference] = all(identity in kept or copies.without_edition(identity) not in listed for identity in earlier)
        self.assertGreaterEqual(len(others), 50)
        self.assertGreaterEqual(list(others.values()).count(False), 1)
        found = self.reported([f'The writer stores the closed payload of {reference}.' for reference in others])
        called = self.reported([f'The kept reader is {reference}.' for reference in others])
        for number, (reference, may_be_kept) in enumerate(others.items()):
            with self.subTest(form=reference):
                self.assertEqual(len(found[number]), 1)
                self.assertTrue(found[number][0].startswith(f'names {reference}, the registry selects '))
                self.assertEqual(len(called[number]), int(not may_be_kept))

    def test_a_reader_is_called_kept_by_its_column_heading_or_by_its_own_edition(self):
        table = '| record | {} | {} |\n|---|---|---|\n| one | `two` | three |\n| four | `{}` | five |'
        for record, edition, reference in KEPT_FORMS:
            major = edition.split('.')[0]
            sentences = [(table.format('old reader pointer', 'writer', reference), 0), (table.format('writer pointer', 'old reader', reference), 1),
                         (f'Version: v{major} reads only through `{reference}`.', 0), (f'The consumer reads only through `{reference}`.', 1),
                         (f'The v{major} payload root is `{reference}`.', 1), (f'The old payload root is `{reference}`.', 1)]
            found = self.reported([said for said, _ in sentences])
            with self.subTest(record=record, form=reference):
                self.assertEqual([len(found[number]) for number in range(len(sentences))], [wanted for _, wanted in sentences])

    def test_an_identity_of_an_earlier_edition_beside_the_selected_form_is_reported(self):
        for row, reader in KEPT:
            with self.subTest(family=row['event_type']):
                statement = 'The closed payload is ' + row['payload_schema_ref'] + ' with schema_id {}.'
                found, = self.problems(statement.format(reader['payload_schema_id']))
                self.assertIn(f"names {reader['payload_schema_id']}", found)
                self.assertEqual(self.problems(statement.format(row['payload_schema_id'])), [])

    def test_an_edition_that_is_neither_selected_nor_kept_is_reported_beside_a_kept_reader(self):
        for row, reader in KEPT:
            with self.subTest(family=row['event_type']):
                statement = f"The source form of {row['event_type']} {{}} is {row['source_schema_ref']}; {reader['source_schema_ref']} is the kept 1.0.0 reader."
                found, = self.problems(statement.format('7.0.0'))
                self.assertIn(f"names {row['event_type']} 7.0.0, the registry selects {row['family_revision']}", found)
                self.assertEqual(self.problems(statement.format(row['family_revision'])), [])

    def test_a_form_named_in_a_file_that_does_not_hold_it_is_reported(self):
        for row, _ in KEPT:
            with self.subTest(family=row['event_type']):
                path, _, pointer = row['source_schema_ref'].partition('#')
                found, = self.problems(f'The strict form is {REQUESTED}#{pointer}, never another.')
                self.assertIn(f'names {REQUESTED}#{pointer}, the registry selects a form that exists', found)
                self.assertEqual(self.problems(f'The strict form is {path}#{pointer}, never another.'), [])

    def test_a_row_value_that_a_text_states_otherwise_is_reported(self):
        path, text = next((path, text) for path, text in TREE.texts.items() if copies.STATED_ROW.search(text))
        stated, found = copies.stated_row_problems(TREE, {path: text})
        self.assertGreater(stated, 100)
        self.assertEqual(found, [])
        listed = 'tool_pattern, requesting_context.\n'
        self.assertEqual(text.count(', ' + listed), 1)
        found, = copies.stated_row_problems(TREE, {path: text.replace(', ' + listed, '.\n')})[1]
        self.assertIn('source_context_fields is not the value of Plans/dt_event_contracts.json', found)


class SharedValues(unittest.TestCase):
    def setUp(self):
        self.rules = document(copies.SHARED_VALUES)
        self.label, self.number = self.rules['rules']
        self.storage = dict(STORED_ROWS)

    def problems(self, decisions=TREE.decisions, **changed):
        forms = with_changed({copies.SHARED_VALUES: self.rules, **dict(changed.values())})
        forms.decisions = decisions
        return copies.shared_value_problems(forms, EVENT_ROWS, self.storage)[2]

    def test_the_tree_agrees(self):
        self.assertEqual(self.problems(), [])

    def test_a_form_that_follows_while_its_open_item_stays_is_reported(self):
        path = 'Plans/evidence.schema.json'
        form = document(path)
        form['$defs']['CacheRecord']['properties']['cache_state']['enum'].append('expired_used_for_diff')
        found = self.problems(form=(path, form))
        self.assertEqual(len(found), 1, found)
        self.assertIn('still listed as open', found[0])
        self.label['open'] = []
        self.assertEqual(self.problems(form=(path, form)), [f'{copies.SHARED_VALUES}: a decision keeps {path} open, but expired-cache-entry-label lists no item for it'])

    def test_an_open_item_removed_before_its_form_follows_is_reported(self):
        for rule in self.rules['rules']:
            for position, removed in enumerate(list(rule['open'])):
                with self.subTest(form=removed['form']):
                    rule['open'].pop(position)
                    found = self.problems()
                    rule['open'].insert(position, removed)
                    places = [item for item in found if item.startswith(removed['form'] + '/')]
                    self.assertTrue(places, found)
                    self.assertTrue(all('a decision keeps' in item for item in set(found) - set(places)), found)

    def test_an_open_item_without_a_form_or_a_step_is_reported(self):
        self.label['open'] += [{'form': 'Plans/evidence.schema.json#/$defs/Nothing', 'step': 'the next renewal'}]
        self.number['open'][0]['step'] = ''
        found = self.problems()
        self.assertEqual([item.rsplit(' ', 2)[1:] for item in found], [['no', 'form'], ['no', 'step']])

    def test_a_file_taken_away_together_with_its_open_item_is_reported(self):
        path = 'Plans/evidence.schema.json'
        self.label['files'].remove(path)
        waiting = self.label.pop('open')
        self.label['open'] = []
        kept_open = f'{copies.SHARED_VALUES}: a decision keeps {path} open, but expired-cache-entry-label lists no item for it'
        self.assertEqual(self.problems(), [kept_open])
        gone = path.replace('evidence', 'evidence_that_is_gone')
        self.label['files'].append(gone)
        self.label['open'] = [dict(item, form=item['form'].replace(path, gone)) for item in waiting]
        self.assertEqual(self.problems(), [f'{copies.SHARED_VALUES}: {gone} of expired-cache-entry-label is no file',
                                           f"{copies.SHARED_VALUES}: open item {self.label['open'][0]['form']} of expired-cache-entry-label names no form", kept_open])

    def test_the_open_record_of_the_decision_and_the_list_name_the_same_records(self):
        statement, = [found[0] for found in copies.OPEN_STATEMENT.finditer(TREE.decisions) if copies.names_value(found[0], self.number['value'])]
        for name in ('node.blocked', 'node.unblocked', 'approval.timeout'):
            with self.subTest(name=name):
                self.assertIn(f' {name},', statement)
                shorter = TREE.decisions.replace(statement, statement.replace(f' {name},', ''))
                self.assertEqual(self.problems(shorter), [f'{copies.SHARED_VALUES}: {name} is open in first-blocked-episode-is-one, but no decision says so'])
        longer = TREE.decisions.replace(statement, statement.replace('OPEN: ', 'OPEN: run.started, '))
        self.assertEqual(self.problems(longer), [f'{copies.SHARED_VALUES}: a decision keeps run.started open, but first-blocked-episode-is-one lists no item for it'])

    def test_the_owner_is_a_decision_that_names_the_value(self):
        right = self.label['owner']
        for owner, reason in ((copies.DATED_DECISIONS + '#DL-999999', 'is no decision'), ('Plans/Contracts_V0.md#CV-613', 'is no decision'),
                              (self.number['owner'], "does not name 'expired_used_for_diff'")):
            with self.subTest(owner=owner):
                self.label['owner'] = owner
                found, = self.problems()
                self.assertTrue(found.endswith(reason) and owner in found, found)
        self.label['owner'] = right
        self.assertEqual(self.problems(), [])
        self.assertFalse(copies.names_value('Both move from 1.0.0 to 2.0.0.', 0))
        self.assertTrue(copies.names_value('No writer ever stored a 0.', 0))

    def test_a_stored_recovery_record_that_admits_episode_zero_is_reported(self):
        self.storage['recovery_anchor_record'] = copy.deepcopy(self.storage['recovery_anchor_record'])
        self.storage['recovery_anchor_record']['value_schema']['properties']['blocked_sequence']['minimum'] = 0
        found = self.problems()
        self.assertEqual(len(found), 1, found)
        self.assertIn('recovery_anchor_record', found[0])

    def test_a_field_behind_a_reference_of_a_selected_record_is_found_without_a_list_of_files(self):
        carriers, _ = copies.carrying_nodes(TREE, EVENT_ROWS, STORED_ROWS, {self.number['field']})
        records = {path: set().union(*held.values()) for path, (_, held) in carriers[self.number['field']].items()}
        self.assertEqual(self.number['files'], [])
        self.assertLessEqual({'node.blocked', 'node.unblocked', 'recovery_anchor_record', 'executor_filesafe_invocation_binding'}, set().union(*records.values()))
        self.assertEqual(records['Plans/dt_event_contracts.schema.json'], {'approval.timeout'})


if __name__ == '__main__':
    unittest.main()
