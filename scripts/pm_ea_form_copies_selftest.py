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


def document(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def loosened(source, *parts):
    for part in parts:
        for form in source['properties'][part]['anyOf']:
            form.pop('allOf', None)
            meta = form.get('properties', {}).get('meta', {})
            for rules in [meta, *meta.get('anyOf', [])]:
                rules.pop('allOf', None)


class FormCopies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        forms = copies.Forms(ROOT)
        cls.read = {path: forms.document(path) for path in [*forms.paths, copies.EVENTS, copies.STORAGE]
                    if path.endswith('.schema.json') or path in (copies.EVENTS, copies.STORAGE)}

    def problems(self, **changed):
        return copies.check(ROOT, {**self.read, **{path: value for path, value in changed.values()}}, {})['problems']

    def test_the_tree_agrees(self):
        self.assertEqual(copies.check(ROOT, dict(self.read))['problems'], [])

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
        self.assertTrue(found and all('_source/properties/payload/' in item for item in found), found)

    def test_a_reported_result_without_its_rules_is_reported_although_the_stored_copy_agrees(self):
        found = self.loosened_sources('owner_result')
        self.assertTrue(found and all('owner_result meta' in item for item in found), found)


class Texts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.forms = copies.Forms(ROOT)
        cls.events = {row['event_type']: row for row in cls.forms.document(copies.EVENTS)['families']}
        cls.storage = {row['family_id']: row for row in cls.forms.document(copies.STORAGE)['families']}
        cls.kept = [(row, reader) for _, row in copies.event_rows(cls.forms, cls.events) for reader in row.get('kept_readers', []) if 'source_schema_ref' in reader]

    def problems(self, text):
        return copies.text_problems(self.forms, self.events, self.storage, {'text': text})[-1]

    def test_an_earlier_edition_is_reported_unless_its_sentence_calls_it_kept(self):
        statements = ('Current selected assignment (2026-12-23): {0}@{1} is registered', 'Owner contract for {0}@{1} only', 'Exactly {0}@{1} is written',
                      'Closed payload contract for `{0}` {1} under this decision')
        self.assertGreater(len(self.kept), 1)
        for row, reader in self.kept:
            for statement in statements:
                with self.subTest(family=row['event_type'], statement=statement):
                    earlier = statement.format(row['event_type'], reader['family_revision'])
                    found, = self.problems(f'It stands here. {earlier}. A kept reader stays.')
                    self.assertIn(f"names {row['event_type']} {reader['family_revision']}, the registry selects {row['family_revision']}", found)
                    self.assertEqual(self.problems(f'It stands here. {earlier}, a kept reader. More.'), [])
                    self.assertEqual(self.problems(statement.format(row['event_type'], row['family_revision']) + '.'), [])

    def test_a_form_of_an_earlier_edition_is_reported_unless_its_sentence_calls_it_kept(self):
        for row, reader in self.kept:
            for name in [name for name in reader if name.endswith('_schema_ref')]:
                with self.subTest(family=row['event_type'], reference=name):
                    found, = self.problems(f'The strict form is {reader[name]}. Read it.')
                    self.assertIn(f'names {reader[name]}, the registry selects {row[name]}', found)
                    self.assertEqual(self.problems(f'The strict form is {row[name]}; {reader[name]} is the kept 1.0.0 reader.'), [])

    def test_an_identity_of_an_earlier_edition_beside_the_selected_form_is_reported(self):
        for row, reader in self.kept:
            with self.subTest(family=row['event_type']):
                statement = 'The closed payload is ' + row['payload_schema_ref'] + ' with schema_id {}.'
                found, = self.problems(statement.format(reader['payload_schema_id']))
                self.assertIn(f"names {reader['payload_schema_id']}", found)
                self.assertEqual(self.problems(statement.format(row['payload_schema_id'])), [])

    def test_an_edition_that_is_neither_selected_nor_kept_is_reported_beside_a_kept_reader(self):
        for row, reader in self.kept:
            with self.subTest(family=row['event_type']):
                statement = f"The source form of {row['event_type']} {{}} is {row['source_schema_ref']}; {reader['source_schema_ref']} is the kept 1.0.0 reader."
                found, = self.problems(statement.format('7.0.0'))
                self.assertIn(f"names {row['event_type']} 7.0.0, the registry selects {row['family_revision']}", found)
                self.assertEqual(self.problems(statement.format(row['family_revision'])), [])

    def test_a_form_named_in_a_file_that_does_not_hold_it_is_reported(self):
        for row, _ in self.kept:
            with self.subTest(family=row['event_type']):
                path, _, pointer = row['source_schema_ref'].partition('#')
                found, = self.problems(f'The strict form is {REQUESTED}#{pointer}, never another.')
                self.assertIn(f'names {REQUESTED}#{pointer}, the registry selects a form that exists', found)
                self.assertEqual(self.problems(f'The strict form is {path}#{pointer}, never another.'), [])

    def test_a_row_value_that_a_text_states_otherwise_is_reported(self):
        path, text = next((path, text) for path, text in self.forms.texts.items() if copies.STATED_ROW.search(text))
        stated, found = copies.stated_row_problems(self.forms, {path: text})
        self.assertGreater(stated, 100)
        self.assertEqual(found, [])
        listed = 'tool_pattern, requesting_context.\n'
        self.assertEqual(text.count(', ' + listed), 1)
        found, = copies.stated_row_problems(self.forms, {path: text.replace(', ' + listed, '.\n')})[1]
        self.assertIn('source_context_fields is not the value of Plans/dt_event_contracts.json', found)


class SharedValues(unittest.TestCase):
    def setUp(self):
        self.rules = document(copies.SHARED_VALUES)
        self.storage = {row['family_id']: row for row in document(copies.STORAGE)['families']}

    def problems(self, **changed):
        forms = copies.Forms(ROOT)
        forms.documents.update({copies.SHARED_VALUES: self.rules, **{path: value for path, value in changed.values()}})
        return copies.shared_value_problems(forms, self.storage)[1]

    def test_the_tree_agrees(self):
        self.assertEqual(self.problems(), [])

    def test_a_form_that_follows_while_its_open_item_stays_is_reported(self):
        path = 'Plans/evidence.schema.json'
        form = document(path)
        form['$defs']['CacheRecord']['properties']['cache_state']['enum'].append('expired_used_for_diff')
        found = self.problems(form=(path, form))
        self.assertEqual(len(found), 1, found)
        self.assertIn('still listed as open', found[0])
        self.rules['rules'][0]['open'] = []
        self.assertEqual(self.problems(form=(path, form)), [])

    def test_an_open_item_removed_before_its_form_follows_is_reported(self):
        for rule in self.rules['rules']:
            for position in range(len(rule['open'])):
                with self.subTest(form=rule['open'][position]['form']):
                    removed = rule['open'].pop(position)
                    found = self.problems()
                    rule['open'].insert(position, removed)
                    self.assertTrue(found and all(item.startswith(removed['form'] + '/') for item in found), found)

    def test_an_open_item_without_a_form_or_a_step_is_reported(self):
        self.rules['rules'][0]['open'] += [{'form': 'Plans/evidence.schema.json#/$defs/Nothing', 'step': 'the next renewal'}]
        self.rules['rules'][1]['open'][0]['step'] = ''
        found = self.problems()
        self.assertEqual([item.rsplit(' ', 2)[1:] for item in found], [['no', 'form'], ['no', 'step']])

    def test_a_stored_recovery_record_that_admits_episode_zero_is_reported(self):
        self.storage['recovery_anchor_record'] = copy.deepcopy(self.storage['recovery_anchor_record'])
        self.storage['recovery_anchor_record']['value_schema']['properties']['blocked_sequence']['minimum'] = 0
        found = self.problems()
        self.assertEqual(len(found), 1, found)
        self.assertIn('recovery_anchor_record', found[0])


if __name__ == '__main__':
    unittest.main()
