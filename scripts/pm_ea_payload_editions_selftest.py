#!/usr/bin/env python3
import json
import unittest

import pm_dcw_registered_schemas as index_reader
import pm_ea_payload_editions as editions
import pm_event_index

SAMPLES = ('Plans/dt_event_contract_fixtures.json', 'Plans/dch_event_contract_fixtures.json',
           'Plans/event_index_consumer_adoption_fixtures.json')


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


class KeptEditionsInTheIndexReader(unittest.TestCase):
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

    def test_stored_originals_of_the_kept_editions_are_read(self):
        originals = {}
        for path in SAMPLES:
            for event in events_in(index_reader.m.load(path)):
                key = event['event_type'], event['scope_kind'], event['payload_schema_id']
                if key[0] in self.owners and key[2] != self.selected[key[:2]][0]:
                    originals.setdefault(key, event)
        self.assertGreater(len(originals), 1)
        for (event_type, _, identity), event in originals.items():
            with self.subTest(event_type, identity=identity):
                index_reader.validate_registered(self.owners[event_type], event)


if __name__ == '__main__':
    unittest.main()
