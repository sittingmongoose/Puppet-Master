#!/usr/bin/env python3
import argparse
import base64
import copy
import hashlib
import json
import re
import sys
from functools import cache
from pathlib import Path

from blake3 import blake3
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

from pm_event_numbers import APP_PHYSICAL, storage_value_bytes

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = 'Plans/ea_payload_edition_fixtures.json'
STORED_FIXTURES = 'Plans/stored_value_edition_fixtures.json'
STORAGE_REGISTRY = 'Plans/storage_value_registry.json'
VERSION_ROUTES = 'Plans/*_version_routes.json'
IDENTITY = ('schema_id', 'schema_version')
SITE = 'https://puppetmaster.local/'
NAMED_PART = re.compile(r'\{([^{}|]+)(?:\|([^{}|]+))?\}')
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


@cache
def document_at(path):
    return json.loads((ROOT / path).read_text())


@cache
def schema_at(path):
    document = document_at(path)
    Draft202012Validator.check_schema(document)
    return document


def storage_schema(document, family_id):
    row, = (item for item in document['families'] if item['family_id'] == family_id)
    schema = row['value_schema']
    if (schema['properties']['schema_version']['const'] != row['schema_version']
            or schema['properties']['schema_id']['const'] != row['value_schema_id']):
        raise ValueError(family_id + ': storage identity differs from value schema')
    return schema


def edition_validator(edition):
    if 'storage_family_id' in edition:
        schema = storage_schema(document_at(edition['schema_path']), edition['storage_family_id'])
        Draft202012Validator.check_schema(schema)
        if schema['properties']['schema_id']['const'] != edition['schema_id']:
            raise ValueError(edition['edition_id'] + ': storage edition differs')
        return Draft202012Validator(schema)
    document = schema_at(edition['schema_path'])
    if document.get('$id') != edition['schema_id']:
        raise ValueError(edition['edition_id'] + ': schema $id differs from the fixture schema_id')
    registry = Registry().with_resource(edition['schema_id'], Resource(document, specification=DRAFT202012))
    for path in edition.get('resources', []):
        document = document_at(path)
        resource = Resource(document, specification=DRAFT202012)
        registry = registry.with_resource(document['$id'], resource)
        registry = registry.with_resource(SITE + path, resource)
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
        repeated = root_repeats(document_at(edition['schema_path']))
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


def part(value, path):
    for key in path:
        if isinstance(key, dict):
            value, = (item for item in value if key.items() <= item.items())
        else:
            value = value[key]
    return value


def byte_facts(value):
    body = storage_value_bytes(value, profile=APP_PHYSICAL)
    return dict(byte_size=len(body), sha256=hashlib.sha256(body).hexdigest(), blake3_id=blake3(body).hexdigest())


def compared_sources(comparison, editions):
    values, validators = {}, {}
    for name, source in comparison['records'].items():
        if 'edition_id' in source:
            edition = editions[source['edition_id']]
            values[name], validators[name] = edition['bases'][source['base']], edition_validator(edition)
        elif 'path' in source:
            values[name] = part(document_at(source['path']), source['place'])
            validators[name] = edition_validator(source)
        elif 'value' in source:
            values[name] = source['value']
    return values, validators


def shown_text(value):
    return value if isinstance(value, str) else json.dumps(value)


def unpadded_base64url(value):
    return base64.urlsafe_b64encode(value.encode()).decode().rstrip('=')


def twenty_digits(value):
    return f'{value:020d}'


WAYS_TO_WRITE = {None: shown_text, 'base64url': unpadded_base64url, 'twenty_digits': twenty_digits}


def side(records, expression):
    if isinstance(expression, str):
        return NAMED_PART.sub(lambda named: WAYS_TO_WRITE[named[2]](part(records, named[1].split('/'))), expression)
    return part(records, expression)


def equality_name(pair):
    return '/'.join(pair[0])


def unequal(records, pairs):
    return [equality_name(pair) for pair in pairs
            if len({json.dumps(side(records, expression), sort_keys=True) for expression in pair}) > 1]


def check_comparison(comparison, editions):
    failures, broken = [], set()
    values, validators = compared_sources(comparison, editions)
    for case in comparison['cases']:
        records = copy.deepcopy(values)
        for change in comparison.get('changes', []) + case['changes']:
            apply_change(records, change)
        invalid = {name: errors for name, validator in validators.items() if (errors := leaf_errors(validator, records[name]))}
        records.update({name: byte_facts(records[source['bytes_of']])
                        for name, source in comparison['records'].items() if 'bytes_of' in source})
        got = unequal(records, comparison['equal'])
        broken.update(got)
        if invalid or got != case['unequal']:
            failures.append(dict(comparison=comparison['comparison_id'], case=case['case_id'],
                                 expected=case['unequal'], got=got, invalid_records=invalid))
    unproved = [name for name in map(equality_name, comparison['equal']) if name not in broken]
    if unproved:
        failures.append(dict(comparison=comparison['comparison_id'], problem='no case breaks these equalities', equalities=unproved))
    return failures, len(comparison['cases'])


def routes(document, reading):
    for name, value in document.items():
        if (name == 'read_routes') == reading:
            yield from (route for route in (value if isinstance(value, list) else [value])
                        if isinstance(route, dict) and 'schema_ref' in route)


def named_by_its_path(address):
    return Resource(schema_at(address.removeprefix(SITE)), specification=DRAFT202012)


def form_at(reference):
    path, _, pointer = reference.partition('#')
    document = schema_at(path)
    registry = Registry(retrieve=named_by_its_path).with_resource(document['$id'], Resource(document, specification=DRAFT202012))
    return Draft202012Validator({'$ref': document['$id'] + '#' + pointer}, registry=registry)


def refused_names(form, identity):
    return {error.absolute_path[0] for error in form.iter_errors(identity) if error.absolute_path}


def is_edition(form, identity):
    other = {name: value + '?' for name, value in identity.items()}
    return not refused_names(form, identity) and refused_names(form, other) >= set(identity)


def identity_of(route):
    return {name: route[name] for name in IDENTITY if name in route}


def check_routes(path, document):
    family, = (row for row in document_at(STORAGE_REGISTRY)['families'] if row['family_id'] == document['family_id'])
    written, read = list(routes(document, False)), list(routes(document, True))
    readable = [identity for identity in map(identity_of, read) if len(identity) == len(IDENTITY)]
    problems = []
    if family['key_shape'] != document['key_shape']:
        problems.append('the key differs from the registry row')
    if path not in json.dumps(family):
        problems.append('the registry row does not name this file')
    if not any(is_edition(form_at(route['schema_ref']), dict(schema_id=family['value_schema_id'], schema_version=family['schema_version']))
               for route in written):
        problems.append('no writer has the edition of the registry row')
    for route in written + read:
        if not is_edition(form_at(route['schema_ref']), identity_of(route)):
            problems.append(route['schema_ref'] + ' is not the edition its route names')
    for route in written:
        if not any(is_edition(form_at(route['schema_ref']), identity) for identity in readable):
            problems.append(route['schema_ref'] + ' is written, but no reader reads its edition')
    return [dict(routes=path, problem=problem) for problem in problems], len(written) + len(read)


def main():
    parser = argparse.ArgumentParser(description='Validate drafted Event Authority payload editions and stored value editions against their '
                                                 'single-defect fixtures, the records that must agree against each other, and the '
                                                 'version routes of a stored family against its forms and its registry row.')
    parser.add_argument('--edition', action='append', help='edition_id, comparison_id or routes file to check; repeatable; default all')
    args = parser.parse_args()
    fixtures = [document_at(path) for path in (FIXTURES, STORED_FIXTURES)]
    known = {edition['edition_id']: edition for fixture in fixtures for edition in fixture['editions']}
    checks = [(edition['edition_id'], check_edition, (edition,)) for fixture in fixtures for edition in fixture['editions']]
    checks += [(comparison['comparison_id'], check_comparison, (comparison, known))
               for fixture in fixtures for comparison in fixture.get('comparisons', [])]
    routed = [str(path.relative_to(ROOT)) for path in sorted(ROOT.glob(VERSION_ROUTES))]
    checks += [(path, check_routes, (path, document_at(path))) for path in routed]
    chosen = [check for check in checks if not args.edition or check[0] in args.edition]
    failures, cases = [], 0
    for _, check, arguments in chosen:
        found, count = check(*arguments)
        failures += found
        cases += count
    print(json.dumps(dict(status='pass' if not failures else 'fail', editions=[name for name, _, _ in chosen],
                          cases=cases, failures=failures), indent=2))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
