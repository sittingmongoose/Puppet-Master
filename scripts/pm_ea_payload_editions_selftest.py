#!/usr/bin/env python3
import copy
import importlib.util
import json
import unittest

import pm_dcw_registered_schemas as index_reader
import pm_ea_payload_editions as editions
import pm_event_index

SAMPLES = ('Plans/dt_event_contract_fixtures.json', 'Plans/dch_event_contract_fixtures.json',
           'Plans/event_index_consumer_adoption_fixtures.json')


def readiness():
    spec = importlib.util.spec_from_file_location('pm_implementation_readiness', editions.ROOT / 'scripts/pm-implementation-readiness.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def events_in(value):
    if isinstance(value, dict):
        if isinstance(value.get('payload'), dict) and isinstance(value.get('payload_schema_id'), str):
            yield value
        for child in value.values():
            yield from events_in(child)
    elif isinstance(value, list):
        for child in value:
            yield from events_in(child)


class OneFormInOneFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = json.loads((editions.ROOT / editions.FIXTURES).read_text())
        cls.registered = {}
        for edition in fixture['editions']:
            pointer = edition.get('json_pointer', '#')
            if pointer != '#':
                document = json.loads((editions.ROOT / edition['schema_path']).read_text())
                cls.registered[edition['edition_id']] = (document, pointer.rsplit('/', 1)[1])

    def test_a_root_that_refers_or_holds_no_form_is_accepted(self):
        for name, (document, _) in self.registered.items():
            with self.subTest(name):
                self.assertEqual(editions.root_repeats(document), [])

    def test_a_root_that_repeats_the_registered_definition_is_named(self):
        for name, (document, definition) in self.registered.items():
            form = document['$defs'][definition]
            if set(form) == {'$ref'}:
                continue
            with self.subTest(name):
                opened = {key: value for key, value in document.items() if key not in ('$ref', 'oneOf')} | form
                self.assertEqual(editions.root_repeats(opened), [key for key in form if key not in editions.NO_RULE])

    def test_a_root_that_repeats_only_the_field_names_is_named(self):
        document, _ = self.registered['E21-5-project']
        names = dict.fromkeys(document['$defs']['project']['properties'], {})
        self.assertEqual(editions.root_repeats({**document, 'properties': names}), ['properties'])


class KeptEditionsInTheReaders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        load = index_reader.m.load
        listed = {edition['event_type'] for edition in load(editions.FIXTURES)['editions']}
        cls.owners = {row['event_type']: row for row in load('Plans/event_family_registry.json')['families'] if row['event_type'] in listed}
        cls.selected, cls.kept = {}, {}
        for event_type, owner in cls.owners.items():
            for version in owner.get('payload_versions') or [owner]:
                scope, form = version.get('scope_kind', 'project'), version['payload_schema_ref']
                cls.selected[event_type, scope] = version['payload_schema_id'], cls.identity(form['path'], form['json_pointer'])
                for path in pm_event_index.kept_payload_files(load, event_type):
                    cls.kept[event_type, scope, path] = form['json_pointer'], cls.identity(path, form['json_pointer'])
        cls.originals = {}
        for path in SAMPLES:
            for event in events_in(load(path)):
                key = event['event_type'], event['scope_kind'], event['payload_schema_id']
                if key[0] in cls.owners and key[2] != cls.selected[key[:2]][0]:
                    cls.originals.setdefault(key, event)

    @staticmethod
    def identity(path, place):
        return index_reader.schema_identity(index_reader.pointer(index_reader.document_at(path), place))

    def edition(self, event_type, scope, identity):
        return index_reader.kept_edition(self.owners[event_type], dict(scope_kind=scope, payload_schema_id=identity))

    def test_each_kept_form_is_found_by_its_own_identity(self):
        self.assertEqual({event_type for event_type, _, _ in self.kept}, set(self.owners))
        for (event_type, scope, path), (place, identity) in self.kept.items():
            with self.subTest(event_type, scope=scope):
                selected, own = self.selected[event_type, scope]
                self.assertEqual(identity is None, own is None)
                self.assertIsNone(self.edition(event_type, scope, selected))
                self.assertIsNone(self.edition(event_type, scope, selected + '-unknown'))
                if identity is not None:
                    self.assertNotEqual(identity, selected)
                    self.assertEqual(self.edition(event_type, scope, identity), dict(payload_schema_id=identity, payload_schema_ref=dict(
                        path=path, json_pointer=place, schema_id=identity)))

    def test_an_identity_of_another_event_or_scope_is_not_found(self):
        for event_type, scope, _ in self.kept:
            own = {identity for (kind, reach, _), (_, identity) in self.kept.items() if (kind, reach) == (event_type, scope)}
            for _, identity in self.kept.values():
                if identity is not None and identity not in own:
                    with self.subTest(event_type, scope=scope, identity=identity):
                        self.assertIsNone(self.edition(event_type, scope, identity))

    def test_the_index_reader_reads_stored_originals_of_the_kept_editions(self):
        self.assertGreater(len(self.originals), 1)
        for (event_type, _, identity), event in self.originals.items():
            with self.subTest(event_type, identity=identity):
                index_reader.validate_registered(self.owners[event_type], event)

    def test_an_old_envelope_gets_the_kept_edition_its_payload_has(self):
        program = readiness()
        named = {event_type: set(program.event_family_kept_payload_schemas(owner)) for event_type, owner in self.owners.items()}
        for event_type, identities in named.items():
            self.assertEqual(len(identities), 1, event_type)
        found = {key: event for key, event in self.originals.items() if key[2] in named[key[0]]}
        self.assertGreater(len(found), 1)
        for (event_type, _, identity), event in found.items():
            with self.subTest(event_type, identity=identity):
                _, got, error = program.event_family_legacy_payload_schema(self.owners[event_type], event['payload'])
                self.assertEqual((got, error), (identity, None))
                changed = dict(copy.deepcopy(event['payload']), unknown_field=True)
                self.assertEqual(program.event_family_legacy_payload_schema(self.owners[event_type], changed),
                                 (None, None, 'legacy_payload_schema_invalid'))


class RecordsThatMustAgree(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = editions.document_at(editions.STORED_FIXTURES)
        cls.known = {edition['edition_id']: edition for edition in fixture['editions']}
        cls.comparisons = fixture['comparisons']

    def comparison(self, *cases, left=1, right=1):
        return dict(comparison_id='sample', records=dict(left=dict(value=dict(count=left)), right=dict(value=dict(count=right))),
                    equal=[[['left', 'count'], ['right', 'count']]], cases=list(cases))

    def problems(self, comparison):
        return editions.check_comparison(comparison, {})[0]

    def test_the_registered_comparisons_pass(self):
        self.assertTrue(self.comparisons)
        for comparison in self.comparisons:
            with self.subTest(comparison['comparison_id']):
                self.assertEqual(editions.check_comparison(comparison, self.known)[0], [])

    def test_a_value_that_differs_is_named(self):
        same = dict(case_id='same', changes=[], unequal=[])
        other = dict(case_id='other', changes=[dict(path=['right', 'count'], value=2)], unequal=['left/count'])
        self.assertEqual(self.problems(self.comparison(same, other)), [])
        overlooked, unproved = self.problems(self.comparison(same, dict(other, unequal=[]))), self.problems(self.comparison(same))
        self.assertEqual([(problem['case'], problem['got']) for problem in overlooked], [('other', ['left/count'])])
        self.assertEqual([problem['equalities'] for problem in unproved], [['left/count']])

    def test_a_number_is_not_a_yes(self):
        self.assertEqual(self.problems(self.comparison(dict(case_id='yes', changes=[], unequal=['left/count']), right=True)), [])

    def test_a_record_that_breaks_its_own_form_is_named(self):
        for comparison in self.comparisons:
            for name in editions.compared_sources(comparison, self.known)[1]:
                with self.subTest(comparison['comparison_id'], record=name):
                    broken = dict(comparison, cases=[dict(case_id='extra', changes=[dict(path=[name, 'unknown_field'], value=True)], unequal=[])])
                    found = editions.check_comparison(broken, self.known)[0][0]
                    self.assertEqual(list(found['invalid_records']), [name])

    def test_size_and_hashes_follow_the_value(self):
        comparison = dict(comparison_id='bytes', records=dict(whole=dict(value=dict(text='a')), facts=dict(bytes_of='whole'), kept=dict(value={})),
                          changes=[dict(path=['kept', name], value=value) for name, value in editions.byte_facts(dict(text='a')).items()],
                          equal=[[['kept', name], ['facts', name]] for name in editions.byte_facts({})])
        cases = [dict(case_id='same', changes=[], unequal=[]),
                 dict(case_id='longer', changes=[dict(path=['whole', 'text'], value='ab')], unequal=['kept/byte_size', 'kept/sha256', 'kept/blake3_id'])]
        self.assertEqual(self.problems(dict(comparison, cases=cases)), [])


if __name__ == '__main__':
    unittest.main()
