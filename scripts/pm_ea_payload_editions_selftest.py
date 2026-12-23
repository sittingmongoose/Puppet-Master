#!/usr/bin/env python3
import json
import unittest

import pm_ea_payload_editions as editions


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


if __name__ == '__main__':
    unittest.main()
