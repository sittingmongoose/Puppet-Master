from __future__ import annotations

import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, SchemaError
from jsonschema.validators import extend

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from pm_schema_verdicts import OncePerContent, SchemaVerdicts, check_schema_once, content_validator  # noqa: E402


class PlainText(str):
    pass


def counting_validator(schema):
    checked = []

    def exact_type(validator, wanted, instance, parent):
        checked.append(instance)
        yield from Draft202012Validator.VALIDATORS["const"](validator, wanted, type(instance).__name__, parent)

    return extend(Draft202012Validator, {"exactType": exact_type})(schema), checked


class SchemaVerdictTests(unittest.TestCase):
    def test_the_same_content_is_checked_once_and_keeps_its_verdict(self):
        validator, checked = counting_validator({"properties": {"count": {"exactType": "int"}}})
        verdicts = SchemaVerdicts(keep=8)
        self.assertEqual([verdicts.accepts(validator, {"count": 1}) for _ in range(3)], [True] * 3)
        self.assertEqual([verdicts.accepts(validator, {"count": "1"}) for _ in range(3)], [False] * 3)
        self.assertEqual(checked, [1, "1"])

    def test_values_that_only_look_alike_get_their_own_verdict(self):
        validator, _ = counting_validator({"properties": {"count": {"exactType": "int"}}})
        verdicts = SchemaVerdicts(keep=8)
        self.assertTrue(verdicts.accepts(validator, {"count": 1}))
        for lookalike in (1.0, True, "1"):
            with self.subTest(lookalike=repr(lookalike)):
                self.assertFalse(verdicts.accepts(validator, {"count": lookalike}))
        validator, checked = counting_validator({"properties": {"name": {"exactType": "str"}}})
        self.assertTrue(verdicts.accepts(validator, {"name": "a"}))
        self.assertFalse(verdicts.accepts(validator, {"name": PlainText("a")}))
        self.assertFalse(verdicts.accepts(validator, {"name": PlainText("a")}))
        self.assertEqual(len(checked), 3)

    def test_a_changed_instance_and_another_schema_are_checked_again(self):
        verdicts = SchemaVerdicts(keep=8)
        instance = {"count": 1}
        narrow = Draft202012Validator({"properties": {"count": {"maximum": 1}}})
        wide = Draft202012Validator({"properties": {"count": {"maximum": 2}}})
        self.assertTrue(verdicts.accepts(narrow, instance))
        instance["count"] = 2
        self.assertFalse(verdicts.accepts(narrow, instance))
        self.assertTrue(verdicts.accepts(wide, instance))

    def test_it_forgets_the_oldest_and_stays_right(self):
        validator, checked = counting_validator({"exactType": "int"})
        verdicts = SchemaVerdicts(keep=2)
        self.assertEqual([verdicts.accepts(validator, value) for value in (1, 2, 3, 1, "3")], [True] * 4 + [False])
        self.assertEqual(checked, [1, 2, 3, 1, "3"])

    def test_a_hash_is_computed_once_per_exact_content(self):
        computed = []

        def described(value):
            computed.append(value)
            return repr(value)

        once = OncePerContent(described, keep=2)
        row = {"revision": 1}
        self.assertEqual([once(row), once({"revision": 1})], ["{'revision': 1}"] * 2)
        self.assertEqual(len(computed), 1)
        self.assertEqual(once({"revision": True}), "{'revision': True}")
        row["revision"] = 2
        self.assertEqual(once(row), "{'revision': 2}")
        self.assertEqual(once({"revision": 1}), "{'revision': 1}")
        self.assertEqual(len(computed), 4)
        self.assertEqual([once(PlainText("a")), once(PlainText("a"))], ["'a'"] * 2)
        self.assertEqual(len(computed), 6)

    def test_a_broken_schema_is_refused_every_time_and_a_changed_one_is_read_again(self):
        schema = {"type": "object"}
        check_schema_once(Draft202012Validator, schema)
        self.assertTrue(content_validator(schema).is_valid({}))
        schema["type"] = "no such type"
        for _ in range(2):
            with self.assertRaises(SchemaError):
                check_schema_once(Draft202012Validator, schema)
        schema["type"] = "array"
        check_schema_once(Draft202012Validator, schema)
        self.assertFalse(content_validator(schema).is_valid({}))


if __name__ == "__main__":
    unittest.main()
