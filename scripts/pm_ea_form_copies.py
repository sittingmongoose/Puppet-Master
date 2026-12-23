#!/usr/bin/env python3
import argparse
import json
import sys
from functools import cached_property
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
EVENTS = 'Plans/event_family_registry.json'
STORAGE = 'Plans/storage_value_registry.json'
SHARED_VALUES = 'Plans/ea_shared_value_rules.json'
LOCAL = 'https://puppetmaster.local/'
SKIPPED_FOLDERS = {'_shards', 'ledgers'}
CONDITIONS = {'if', 'then', 'else', 'not'}
ANNOTATIONS = {'$anchor', '$comment', '$defs', '$id', '$schema', 'description', 'examples', 'title'}


def step(node, pointer):
    for part in pointer.lstrip('#').split('/')[1:]:
        part = part.replace('~1', '/').replace('~0', '~')
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def below(place, key):
    return place + '/' + str(key).replace('~', '~0').replace('/', '~1')


class Forms:
    def __init__(self, root):
        self.root = Path(root)
        self.documents = {}
        self.targets = {}
        self.resources = {}

    def document(self, path):
        if path not in self.documents:
            self.documents[path] = json.loads((self.root / path).read_text(encoding='utf-8'))
        return self.documents[path]

    @cached_property
    def paths(self):
        found = (path.relative_to(self.root) for path in (self.root / 'Plans').rglob('*.json'))
        return [path.as_posix() for path in sorted(found)
                if not SKIPPED_FOLDERS & set(path.parts) and not any(part.startswith('.') for part in path.parts)]

    @cached_property
    def by_identity(self):
        named = {}
        for path in self.paths:
            if path.endswith('.schema.json'):
                document = self.document(path)
                if isinstance(document, dict) and isinstance(document.get('$id'), str):
                    named.setdefault(document['$id'], path)
        return named

    def owner(self, reference):
        path, _, pointer = reference.partition('#')
        document = self.document(path)
        return (document, document), step(document, '#' + pointer)

    def embedded(self, document):
        if id(document) not in self.resources:
            found = {}
            waiting = [document]
            while waiting:
                node = waiting.pop()
                if isinstance(node, dict):
                    if isinstance(node.get('$id'), str):
                        found.setdefault(node['$id'], node)
                    waiting.extend(node.values())
                elif isinstance(node, list):
                    waiting.extend(node)
            self.resources[id(document)] = found
        return self.resources[id(document)]

    def target(self, home, reference):
        document, resource = home
        key = id(resource), reference
        if key not in self.targets:
            base, _, pointer = reference.partition('#')
            if base in self.embedded(document):
                resource = self.embedded(document)[base]
            elif base:
                local = base.removeprefix(LOCAL)
                document = resource = self.document(local if (self.root / local).is_file() else self.by_identity[base])
            self.targets[key] = (document, resource), step(resource, '#' + pointer)
        return self.targets[key]

    def spelled_out(self, home, node):
        while isinstance(node, dict):
            if isinstance(node.get('$id'), str):
                home = home[0], node
            if '$ref' not in node:
                break
            beside = {key: value for key, value in node.items() if key != '$ref' and key not in ANNOTATIONS}
            try:
                target_home, target = self.target(home, node['$ref'])
            except (KeyError, IndexError):
                break
            if beside:
                target_home, target = self.spelled_out(target_home, target)
                if any(key in target and target[key] != value for key, value in beside.items()) \
                        or target_home[1] is not home[1] and set(beside) - set(target):
                    break
                return target_home, {**target, **beside}
            home, node = target_home, target
        return home, node

    def differences(self, origin_home, origin, copy_home, copied, place='#', seen=None):
        seen = set() if seen is None else seen
        pair = id(origin), id(copied)
        if pair in seen:
            return
        origin_home, origin = self.spelled_out(origin_home, origin)
        copy_home, copied = self.spelled_out(copy_home, copied)
        if isinstance(origin, dict) and isinstance(copied, dict):
            seen.add(pair)
            named = place.rsplit('/', 1)[-1] in ('properties', 'patternProperties', 'dependentSchemas')
            keys = (set(origin) | set(copied)) - (set() if named else ANNOTATIONS)
            for key in sorted(keys):
                if key not in copied:
                    yield below(place, key) + ' is missing in the copy'
                elif key not in origin:
                    yield below(place, key) + ' is only in the copy'
                else:
                    yield from self.differences(origin_home, origin[key], copy_home, copied[key], below(place, key), seen)
        elif isinstance(origin, list) and isinstance(copied, list) and len(origin) == len(copied):
            for index, (left, right) in enumerate(zip(origin, copied)):
                yield from self.differences(origin_home, left, copy_home, right, below(place, index), seen)
        elif json.dumps(origin) != json.dumps(copied):
            yield place + ' differs'


def editions(row):
    return [row, *(row.get('payload_versions') or [])]


def reference_text(reference):
    if isinstance(reference, dict):
        return reference['path'] + reference.get('json_pointer', '#')
    return reference


def covers(selected, named):
    named = named.rstrip('#')
    return any(named in (reference.rstrip('#'), reference.partition('#')[0]) for reference in selected)


def index_rows(document):
    if isinstance(document, dict):
        yield '#', document
        for name, values in document.items():
            if isinstance(values, list):
                for position, value in enumerate(values):
                    yield f'#/{name}/{position}', value


def index_problems(forms, events, storage):
    rows = 0
    problems = []
    for path in forms.paths:
        if path == EVENTS or '"payload_schema_ref"' not in (forms.root / path).read_text(encoding='utf-8'):
            continue
        for place, row in index_rows(forms.document(path)):
            if not isinstance(row, dict) or 'payload_schema_ref' not in row or not isinstance(row.get('event_type'), str) \
                    or row['event_type'] not in events:
                continue
            rows += 1
            live = events[row['event_type']]
            where = f"{path}{place} {row['event_type']}"
            named = reference_text(row['payload_schema_ref'])
            if not covers({reference_text(item['payload_schema_ref']) for item in editions(live) if item.get('payload_schema_ref')}, named):
                problems.append(f'{where}: payload_schema_ref {named} is not selected by the registry')
            if 'payload_schema_id' in row and row['payload_schema_id'] not in {item.get('payload_schema_id') for item in editions(live)}:
                problems.append(f"{where}: payload_schema_id {row['payload_schema_id']} is not selected by the registry")
            for name in ('family_revision', 'revision'):
                if name in row and row[name] != live['family_revision']:
                    problems.append(f"{where}: {name} {row[name]} is not the registry's {live['family_revision']}")
            for name in ('source_schema_ref', 'application_source_schema_ref'):
                family = str(row.get('source_family_id', ''))
                if name.startswith('application_'):
                    family = family.removesuffix('_source') + '_application_source'
                if name in row and family in storage and row[name] != storage[family]['value_schema_ref']:
                    problems.append(f"{where}: {name} {row[name]} is not the stored form {storage[family]['value_schema_ref']}")
    return rows, problems


def stored_copy_problems(forms, storage):
    copies = 0
    composed = forms.document(SHARED_VALUES)['stored_compositions']
    problems = [f'{SHARED_VALUES}: composition {name} is no stored family' for name in composed if name not in storage]
    for name, row in storage.items():
        reference = row['value_schema_ref']
        path = reference.partition('#')[0]
        if 'value_schema' not in row or path == STORAGE or not (forms.root / path).is_file():
            continue
        home, origin = forms.owner(reference)
        copied = row['value_schema']
        copy_home = (copied, copied) if '$defs' in copied or '$id' in copied else home
        found = list(forms.differences(home, origin, copy_home, copied))
        if name in composed:
            if not found:
                problems.append(f'{STORAGE} {name}: equals {reference}, but is still listed as a composition')
            continue
        copies += 1
        problems += [f'{STORAGE} {name}: copy of {reference}: {item}' for item in found]
    return copies, composed, problems


def named_forms(node, place='#'):
    if isinstance(node, dict):
        identity = (node.get('properties') or {}).get('schema_id') if isinstance(node.get('properties'), dict) else None
        if isinstance(identity, dict) and isinstance(identity.get('const'), str) and node.get('additionalProperties') is False:
            yield place, identity['const'], node
        for key, value in node.items():
            yield from named_forms(value, below(place, key))
    elif isinstance(node, list):
        for position, value in enumerate(node):
            yield from named_forms(value, below(place, position))


def inner_copy_problems(forms, events, storage):
    origins = {}
    for row in events.values():
        for item in editions(row):
            if item.get('payload_schema_ref'):
                origins.setdefault(item['payload_schema_id'], set()).add(reference_text(item['payload_schema_ref']))
    files = {reference.partition('#')[0] for references in origins.values() for reference in references}
    files |= {row['value_schema_ref'].partition('#')[0] for row in storage.values()} - {STORAGE}
    copies = 0
    problems = []
    for path in sorted(files):
        if not (forms.root / path).is_file():
            continue
        document = forms.document(path)
        for place, identity, node in named_forms(document):
            references = origins.get(identity)
            if not references or covers(references, path + place):
                continue
            copies += 1
            reference = sorted(references)[0]
            home, origin = forms.owner(reference)
            problems += [f'{path}{place}: copy of {reference}: {item}' for item in forms.differences(home, origin, (document, document), node)]
    return copies, problems


def record_forms(forms, home, form):
    home, form = forms.spelled_out(home, form)
    if not isinstance(form, dict):
        return []
    if 'properties' in form:
        return [(home, form)]
    return [found for choice in form.get('anyOf') or () for found in record_forms(forms, home, choice)]


def reported_copy_problems(forms, storage):
    copies = 0
    problems = []
    for name, row in storage.items():
        reference = row['value_schema_ref']
        path = reference.partition('#')[0]
        if 'value_schema' not in row or path == STORAGE or not (forms.root / path).is_file():
            continue
        for home, form in record_forms(forms, *forms.owner(reference)):
            fields = form['properties']
            if 'payload' not in fields or 'owner_result' not in fields:
                continue
            for payload_home, payload in record_forms(forms, home, fields['payload']):
                for result_home, result in record_forms(forms, home, fields['owner_result']):
                    for field in sorted(set(payload['properties']) & set(result['properties'])):
                        origins = record_forms(forms, payload_home, payload['properties'][field])
                        copied = record_forms(forms, result_home, result['properties'][field])
                        if not origins:
                            continue
                        copies += 1
                        where = f'{reference} owner_result {field}: copy of the payload field: '
                        if len(origins) != len(copied):
                            problems.append(where + 'the number of record forms differs')
                        for origin, twin in zip(origins, copied):
                            problems += [where + item for item in forms.differences(*origin, *twin)]
    return copies, problems


def current_places(node, field, place='#'):
    if isinstance(node, dict):
        for key, value in node.items():
            if key in CONDITIONS or key.endswith('_compatibility_reader'):
                continue
            if key == 'properties' and isinstance(value, dict) and field in value:
                yield below(below(place, key), field), value[field]
            yield from current_places(value, field, below(place, key))
    elif isinstance(node, list):
        for position, value in enumerate(node):
            yield from current_places(value, field, below(place, position))


def shared_value_problems(forms, storage):
    values = 0
    problems = []
    for rule in forms.document(SHARED_VALUES)['rules']:
        documents = [(path, forms.document(path)) for path in rule['files']]
        documents += [(f'{STORAGE} {name} value_schema', storage[name]['value_schema']) for name in rule['stored_forms']]
        waiting = {item['form']: item['step'] for item in rule['open']}
        reached = set()
        for path, document in documents:
            for place, form in current_places(document, rule['field']):
                values += 1
                accepted = Draft202012Validator(form).is_valid(rule['value'])
                agrees = accepted == (rule['verdict'] == 'accepted')
                covering = [form for form in waiting if (path + place).startswith(form + '/')]
                reached.update(covering)
                if agrees and covering:
                    problems.append(f"{path}{place}: follows {rule['rule_id']}, but {covering[0]} is still listed as open")
                elif not agrees and not covering:
                    problems.append(f"{path}{place}: {rule['value']!r} is not {rule['verdict']} as {rule['rule_id']} says")
        problems += [f"{SHARED_VALUES}: open item {form} of {rule['rule_id']} names no form" for form in waiting if form not in reached]
        problems += [f"{SHARED_VALUES}: open item {form} of {rule['rule_id']} names no step" for form, step in waiting.items() if not step]
    return values, problems


def check(root=ROOT, changed=None):
    forms = Forms(root)
    forms.documents.update(changed or {})
    events = {row['event_type']: row for row in forms.document(EVENTS)['families']}
    storage = {row['family_id']: row for row in forms.document(STORAGE)['families']}
    rows, problems = index_problems(forms, events, storage)
    stored, composed, more = stored_copy_problems(forms, storage)
    inner, most = inner_copy_problems(forms, events, storage)
    reported, last = reported_copy_problems(forms, storage)
    values, open_values = shared_value_problems(forms, storage)
    problems += more + most + last + open_values
    return dict(status='fail' if problems else 'pass', index_rows=rows, stored_copies=stored, stored_compositions=composed,
                inner_copies=inner, reported_copies=reported, shared_values=values, problems=problems)


def main():
    parser = argparse.ArgumentParser(description='Compare every index row, stored form copy and inner payload copy with its origin, and every form with the shared value rules.')
    parser.add_argument('--root', type=Path, default=ROOT)
    result = check(parser.parse_args().root)
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'pass' else 1


if __name__ == '__main__':
    sys.exit(main())
