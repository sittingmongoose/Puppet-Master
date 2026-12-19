#!/usr/bin/env python3
import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = 'Plans/ea_payload_edition_fixtures.json'


def apply_change(value, change):
    *parents, last = change['path']
    target = value
    for key in parents:
        target = target[key]
    if change.get('delete'):
        del target[last]
    else:
        target[last] = copy.deepcopy(change['value'])


def edition_validator(edition):
    document = json.loads((ROOT / edition['schema_path']).read_text())
    Draft202012Validator.check_schema(document)
    if document.get('$id') != edition['schema_id']:
        raise ValueError(edition['edition_id'] + ': schema $id differs from the fixture schema_id')
    registry = Registry().with_resource(edition['schema_id'], Resource(document, specification=DRAFT202012))
    pointer = '' if edition['json_pointer'] == '#' else edition['json_pointer']
    return Draft202012Validator({'$ref': edition['schema_id'] + pointer}, registry=registry)


def leaf_errors(validator, instance):
    return [(error.validator, list(error.absolute_path)) for error in validator.iter_errors(instance)]


def check_edition(edition):
    failures = []
    for reader in edition['readers']:
        digest = hashlib.sha256((ROOT / reader['path']).read_bytes()).hexdigest()
        if digest != reader['sha256']:
            failures.append(dict(edition=edition['edition_id'], reader=reader['path'], problem='reader bytes changed', sha256=digest))
    validator = edition_validator(edition)
    for case in edition['cases']:
        instance = copy.deepcopy(edition['bases'][case['base']])
        for change in case['changes']:
            apply_change(instance, change)
        errors = leaf_errors(validator, instance)
        expect = case['expect']
        if expect == 'accept':
            ok = errors == []
        else:
            ok = errors == [(expect['keyword'], expect['instance_path'])]
        if not ok:
            failures.append(dict(edition=edition['edition_id'], case=case['case_id'], expected=expect, got=errors))
    return failures, len(edition['cases'])


def main():
    parser = argparse.ArgumentParser(description='Validate drafted Event Authority payload editions against their single-defect fixtures.')
    parser.add_argument('--edition', action='append', help='edition_id to check; repeatable; default all')
    args = parser.parse_args()
    fixture = json.loads((ROOT / FIXTURES).read_text())
    editions = [e for e in fixture['editions'] if not args.edition or e['edition_id'] in args.edition]
    failures, cases = [], 0
    for edition in editions:
        found, count = check_edition(edition)
        failures += found
        cases += count
    print(json.dumps(dict(status='pass' if not failures else 'fail', editions=[e['edition_id'] for e in editions],
                          cases=cases, failures=failures), indent=2))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
