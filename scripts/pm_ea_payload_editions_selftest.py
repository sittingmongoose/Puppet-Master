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

    def test_a_key_is_built_from_its_parts(self):
        records = dict(row=dict(name='é/?', number=7))
        self.assertEqual(editions.side(records, 'a.v1:{row/name}:{row/number}'), 'a.v1:é/?:7')
        self.assertEqual(editions.side(records, 'a.v1:{row/name|base64url}~{row/number|twenty_digits}'), 'a.v1:w6kvPw~00000000000000000007')
        with self.assertRaises(KeyError):
            editions.side(records, '{row/name|unknown_way}')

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


class RoutesOfAStoredFamily(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names = [str(path.relative_to(editions.ROOT)) for path in sorted(editions.ROOT.glob(editions.VERSION_ROUTES))]
        cls.files = {name: editions.document_at(name) for name in names}

    def assert_named(self, path, document, *endings):
        found = [failure['problem'] for failure in editions.check_routes(path, document)[0]]
        self.assertEqual({ending for ending in endings if any(problem.endswith(ending) for problem in found)}, set(endings), found)
        self.assertTrue(all(problem.endswith(endings) for problem in found), found)

    def changed_routes(self):
        for path, document in self.files.items():
            for name, routes in document.items():
                for place, route in enumerate(routes if isinstance(routes, list) else []):
                    if 'schema_ref' in route:
                        yield path, document, name, routes[:place], route, routes[place + 1:]

    def test_the_registered_files_pass(self):
        self.assertTrue(self.files)
        for path, document in self.files.items():
            with self.subTest(path):
                self.assertEqual(editions.check_routes(path, document)[0], [])

    def test_a_written_edition_nobody_reads_is_named(self):
        for path, document, name, before, route, after in self.changed_routes():
            written = [editions.form_at(other['schema_ref']) for other in editions.routes(document, False)]
            if name == 'read_routes' and any(editions.is_edition(form, editions.identity_of(route)) for form in written):
                with self.subTest(path, unread=route['schema_ref']):
                    self.assert_named(path, {**document, name: before + after}, 'is written, but no reader reads its edition')

    def test_a_reader_that_names_no_edition_reads_none(self):
        for path, document in self.files.items():
            with self.subTest(path):
                unnamed = [{'schema_ref': route['schema_ref']} for route in document['read_routes']]
                self.assert_named(path, dict(document, read_routes=unnamed), 'is written, but no reader reads its edition')

    def test_a_form_of_another_edition_is_named(self):
        for path, document, name, before, route, after in self.changed_routes():
            if 'schema_version' in route:
                with self.subTest(path, route=name, form=route['schema_ref']):
                    other = {**document, name: before + [dict(route, schema_version='0.9.0')] + after}
                    found = [failure['problem'] for failure in editions.check_routes(path, other)[0]]
                    self.assertIn(route['schema_ref'] + ' is not the edition its route names', found)

    def test_another_key_and_a_silent_registry_row_are_named(self):
        for path, document in self.files.items():
            with self.subTest(path):
                self.assert_named(path, dict(document, key_shape=document['key_shape'] + ':{more}'), 'the key differs from the registry row')
                self.assert_named(path.replace('_version_routes', '_other_version_routes'), document, 'the registry row does not name this file')

    def test_a_registry_row_whose_edition_nobody_writes_is_named(self):
        for path, document in self.files.items():
            row, = (row for row in editions.document_at(editions.STORAGE_REGISTRY)['families'] if row['family_id'] == document['family_id'])
            root = dict(schema_id=row['value_schema_id'], schema_version=row['schema_version'])
            others = [route for route in editions.routes(document, False) if not editions.is_edition(editions.form_at(route['schema_ref']), root)]
            kept = {name: value for name, value in document.items() if name in ('family_id', 'key_shape', 'read_routes')}
            with self.subTest(path):
                self.assert_named(path, dict(kept, write_routes=others), 'no writer has the edition of the registry row')


if __name__ == '__main__':
    unittest.main()
