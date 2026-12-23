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
NO_RULE = {'$schema', '$id', '$comment', '$defs', 'title', 'description'}


def apply_change(value, change):
    *parents, last = change['path']
    target = value
    for key in parents:
        target = target[key]
    if change.get('delete'):
        del target[last]
    else:
        target[last] = copy.deepcopy(change['value'])


def storage_schema(document, family_id):
    row, = (item for item in document['families'] if item['family_id'] == family_id)
    schema = row['value_schema']
    if (schema['properties']['schema_version']['const'] != row['schema_version']
            or schema['properties']['schema_id']['const'] != row['value_schema_id']):
        raise ValueError(family_id + ': storage identity differs from value schema')
    return schema


def edition_validator(edition):
    document = json.loads((ROOT / edition['schema_path']).read_text())
    if 'storage_family_id' in edition:
        schema = storage_schema(document, edition['storage_family_id'])
        Draft202012Validator.check_schema(schema)
        if schema['properties']['schema_id']['const'] != edition['schema_id']:
            raise ValueError(edition['edition_id'] + ': storage edition differs')
        return Draft202012Validator(schema)
    Draft202012Validator.check_schema(document)
    if document.get('$id') != edition['schema_id']:
        raise ValueError(edition['edition_id'] + ': schema $id differs from the fixture schema_id')
    registry = Registry().with_resource(edition['schema_id'], Resource(document, specification=DRAFT202012))
    for path in edition.get('resources', []):
        document = json.loads((ROOT / path).read_text())
        resource = Resource(document, specification=DRAFT202012)
        registry = registry.with_resource(document['$id'], resource)
        registry = registry.with_resource('https://puppetmaster.local/' + path, resource)
    pointer = '' if edition['json_pointer'] == '#' else edition['json_pointer']
    return Draft202012Validator({'$ref': edition['schema_id'] + pointer}, registry=registry)


def root_repeats(document):
    return [keyword for keyword, value in document.items()
            if keyword not in NO_RULE and keyword != '$ref'
            and not (keyword in ('allOf', 'anyOf', 'oneOf') and all(set(branch) == {'$ref'} for branch in value))]


def leaf_errors(validator, instance):
    return [(error.validator, list(error.absolute_path)) for error in validator.iter_errors(instance)]


def check_edition(edition):
    failures = []
    for reader in edition['readers']:
        raw = (ROOT / reader['path']).read_bytes()
        if 'storage_family_id' in reader:
            schema = storage_schema(json.loads(raw), reader['storage_family_id'])
            old = schema['$defs'][reader['definition']]
            raw = json.dumps(old, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != reader['sha256']:
            failures.append(dict(edition=edition['edition_id'], reader=reader['path'], problem='reader bytes changed', sha256=digest))
    validator = edition_validator(edition)
    if edition.get('json_pointer', '#') != '#':
        repeated = root_repeats(json.loads((ROOT / edition['schema_path']).read_text()))
        if repeated:
            failures.append(dict(edition=edition['edition_id'], path=edition['schema_path'],
                                 problem='the file root repeats a form beside the registered definition', keywords=repeated))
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
