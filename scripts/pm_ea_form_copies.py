#!/usr/bin/env python3
import argparse
import json
import re
import sys
from functools import cached_property
from pathlib import Path
from urllib.parse import urljoin

from jsonschema import Draft202012Validator

from pm_ea_admission_mode import section_at
from pm_event_index import (EDITION_LIST, STORAGE, edition_of, forms_of_reader, identity_values, kept_forms, place_identity, schema_ids, step,
                            without_edition)

ROOT = Path(__file__).resolve().parents[1]
EVENTS = 'Plans/event_family_registry.json'
SHARED_VALUES = 'Plans/ea_shared_value_rules.json'
DATED_DECISIONS = 'Plans/Decision_Log.md'
LOCAL = 'https://puppetmaster.local/'
SKIPPED_FOLDERS = {'_shards', 'ledgers'}
CONDITIONS = {'if', 'then', 'else', 'not'}
ANNOTATIONS = {'$anchor', '$comment', '$defs', '$id', '$schema', 'description', 'examples', 'title'}
NAMED_EDITION = re.compile(r'(?P<joint>@|\s)\s*`?(?P<edition>\d+\.\d+\.\d+)(?!\.?\d)')
FAMILY_BEFORE = re.compile(r'(?P<contract>contract\s+for\s+)?`?(?<![\w.])(?P<family>[a-z_0-9]+(?:\.[a-z_0-9]+)+)`?\s*\Z')
NAMED_FORM = re.compile(r'(?P<path>Plans/[\w./-]+?\.json)(?P<root>#(?P<pointer>/[\w$~/.-]*\w)?)?(?![\w/#])')
NAMED_IDENTITY = re.compile(r'(?<![\w./-])(?:https://puppetmaster\.local/|pm\.)[\w./-]*\w')
SENTENCE_END = re.compile(r'(?<=[.!?])[)"\'`]*\s+|\n\s*(?=[-|]\s|\d+\.\s|[a-z_]+:\s)|\s\|\s')
STATED_ROW = re.compile(r'the\s+[\w.]+\s+family\s+row\s+of\s+(?P<row>Plans/[\w./-]+\.json#/\w+/\d+)')
OPEN_STATEMENT = re.compile(r'OPEN: (?:(?!OPEN: ).)*?' + re.escape(SHARED_VALUES) + r' carries\b')
NAME = re.compile(r'\w+(?:[./-]\w+)*')
CALLED_KEPT = re.compile(r'\b(?:(?:kept|retained)\s+(?:\S+\s+)?(?:reader|resource|root)|old\s+reader|v\d+\s+reads\b)')


class NoDocument(KeyError):
    pass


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

    def files(self, pattern):
        found = (path.relative_to(self.root) for path in (self.root / 'Plans').rglob(pattern))
        return [path.as_posix() for path in sorted(found)
                if not SKIPPED_FOLDERS & set(path.parts) and not any(part.startswith('.') for part in path.parts)]

    @cached_property
    def paths(self):
        return self.files('*.json')

    @cached_property
    def indexes(self):
        return [path for path in self.paths if path != EVENTS and b'"payload_schema_ref"' in (self.root / path).read_bytes()]

    @cached_property
    def texts(self):
        return {path: (self.root / path).read_text(encoding='utf-8') for path in self.files('*.md') if path != DATED_DECISIONS}

    @cached_property
    def decisions(self):
        return (self.root / DATED_DECISIONS).read_text(encoding='utf-8')

    @cached_property
    def by_identity(self):
        named = {}
        for path in self.paths:
            if path.endswith('.schema.json'):
                document = self.document(path)
                if isinstance(document, dict) and isinstance(document.get('$id'), str):
                    named.setdefault(document['$id'], path)
        return named

    def holder(self, base, beside=''):
        for name in (base, urljoin(beside, base)):
            local = name.removeprefix(LOCAL)
            if (self.root / local).is_file():
                return local
            if name in self.by_identity:
                return self.by_identity[name]
        raise NoDocument(base)

    def owner(self, reference):
        base, _, pointer = reference.partition('#')
        document = self.document(self.holder(base))
        return (document, document), step(document, '#' + pointer)

    def identities(self, home, form):
        home, form = self.spelled_out(home, form)
        choices = (form.get('oneOf') or form.get('anyOf') or []) if isinstance(form, dict) else []
        return schema_ids(form) or [identity for choice in choices for identity in self.identities(home, choice)] or identity_values(form)

    def identities_at(self, reference):
        try:
            home, form = self.owner(reference)
        except (FileNotFoundError, IndexError, KeyError, TypeError, ValueError):
            return None
        return self.identities(home, form) or place_identity(home[0], reference.partition('#')[2])

    def names_at(self, reference):
        identities = self.identities_at(reference)
        return identities if identities is None else set(map(without_edition, identities))

    def same_names(self, left, right):
        names = self.names_at(left)
        return bool(names) and names == self.names_at(right)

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
                document = resource = self.document(self.holder(base, resource.get('$id', '')))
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


def payload_references(events):
    for event_type, row in events.items():
        for item in editions(row):
            if item.get('payload_schema_ref'):
                yield event_type, item['payload_schema_id'], reference_text(item['payload_schema_ref'])
            elif item.get('payload_schema'):
                yield event_type, item['payload_schema_id'], f"{EVENTS}#/families/{item['family_id']}/payload_schema"


def reference_text(reference):
    if isinstance(reference, dict):
        return reference['path'] + reference.get('json_pointer', '#')
    return reference


def root_choices(forms, path):
    root = forms.document(path)
    choices = [root] if '$ref' in root else root.get('oneOf') or root.get('anyOf') or [root]
    references = [choice.get('$ref', '') for choice in choices]
    return {path + reference if reference.startswith('#') else reference for reference in references}


def selects(forms, selected, named):
    path, _, pointer = named.partition('#')
    if pointer or path not in {reference.partition('#')[0] for reference in selected}:
        return named in selected
    return path in selected or root_choices(forms, path) == selected


def index_rows(document):
    if isinstance(document, dict):
        yield '#', document
        for name, values in document.items():
            if isinstance(values, list):
                for position, value in enumerate(values):
                    yield f'#/{name}/{position}', value


def event_rows(forms, events):
    for path in forms.indexes:
        for place, row in index_rows(forms.document(path)):
            if isinstance(row, dict) and 'payload_schema_ref' in row and isinstance(row.get('event_type'), str) and row['event_type'] in events:
                yield f"{path}{place} {row['event_type']}", row


def index_problems(forms, events, storage):
    kept = kept_editions(forms)
    rows = 0
    problems = []
    for where, row in event_rows(forms, events):
        rows += 1
        live = events[row['event_type']]
        named = reference_text(row['payload_schema_ref'])
        if not selects(forms, {reference_text(item['payload_schema_ref']).rstrip('#') for item in editions(live) if item.get('payload_schema_ref')}, named):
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
        problems += kept_reader_problems(forms, where, row, kept.get(row['event_type'], {}))
    return rows, problems


def kept_reader_problems(forms, where, row, registered):
    readers = row.get('kept_readers', [])
    listed = [reader.get('family_revision', reader.get('revision')) for reader in readers]
    problems = [f'{where}: kept_readers lacks {edition}, a kept edition of the registry' for edition in sorted(registered.keys() - set(listed))]
    for position, (edition, reader) in enumerate(zip(listed, readers)):
        if edition not in registered or edition in listed[:position]:
            problems.append(f'{where}: kept reader {edition} is one more than the registry keeps')
            continue
        kept = registered[edition]
        named = reference_text(reader.get('payload_schema_ref', ''))
        if not selects(forms, {reference.rstrip('#') for reference in kept}, named):
            problems.append(f"{where}: kept reader payload_schema_ref {named} is not the registry's {' and '.join(sorted(kept))}")
        if 'payload_schema_id' in reader and reader['payload_schema_id'] not in set().union(*kept.values()):
            problems.append(f"{where}: kept reader payload_schema_id {reader['payload_schema_id']} is not the identity of {edition}")
        for name in source_references(reader):
            if not forms.same_names(reader[name], row.get(name, '')):
                problems.append(f'{where}: kept reader {name} {reader[name]} is no edition of {row.get(name)}')
    return problems


def stored_origins(forms, storage):
    origins = {}
    problems = []
    for name, row in storage.items():
        reference = row['value_schema_ref']
        if 'value_schema' not in row:
            if row['status'] == 'materialized':
                problems.append(f'{STORAGE} {name}: is materialized without a copy of {reference}')
        elif reference.partition('#')[0] == STORAGE:
            if reference != f'{STORAGE}#/families/{name}/value_schema':
                problems.append(f'{STORAGE} {name}: {reference} is the form of another family')
        else:
            try:
                origins[name] = reference, *forms.owner(reference)
            except (FileNotFoundError, IndexError, KeyError):
                problems.append(f'{STORAGE} {name}: {reference} names no form')
    return origins, problems


def home_of_copy(copied, origin_home):
    return (copied, copied) if '$defs' in copied or '$id' in copied else origin_home


def stored_copy_problems(forms, storage):
    copies = 0
    composed = forms.document(SHARED_VALUES)['stored_compositions']
    origins, problems = stored_origins(forms, storage)
    problems += [f'{SHARED_VALUES}: composition {name} is no stored family' for name in composed if name not in storage]
    for name, (reference, home, origin) in origins.items():
        copied = storage[name]['value_schema']
        copy_home = home_of_copy(copied, home)
        found = list(forms.differences(home, origin, copy_home, copied))
        if name in composed:
            if not found:
                problems.append(f'{STORAGE} {name}: equals {reference}, but is still listed as a composition')
            continue
        copies += 1
        owned = {**home[0].get('$defs', {}), **origin.get('$defs', {})}
        for definition, form in copied.get('$defs', {}).items():
            if definition in owned:
                found += forms.differences(home, owned[definition], copy_home, form, below('#/$defs', definition))
        problems += [f'{STORAGE} {name}: copy of {reference}: {item}' for item in dict.fromkeys(found)]
    return copies, composed, problems


def source_references(reader):
    return [name for name in reader if name.endswith('source_schema_ref')]


def kept_editions(forms):
    kept = {}
    for record, references in kept_forms(forms.document).items():
        for reference in references:
            for identity in forms.identities_at(reference) or []:
                kept.setdefault(record, {}).setdefault(edition_of(identity), {}).setdefault(reference, set()).add(identity)
    return kept


def payload_origins(forms, events):
    origins = {}
    for _, identity, reference in payload_references(events):
        origins.setdefault(identity, set()).add(reference.rstrip('#'))
    kept = [reference for record, references in kept_forms(forms.document).items() if record in events for reference in references]
    sources = [reader[name] for _, row in event_rows(forms, events) for reader in row.get('kept_readers', []) for name in source_references(reader)]
    for reference in [*kept, *sources]:
        for identity in forms.identities_at(reference) or []:
            origins.setdefault(identity, set()).add(reference.rstrip('#'))
    return origins


def unnamed_form_problems(forms, events):
    kept = kept_forms(forms.document)
    named = [(event_type, reference) for event_type, _, reference in payload_references(events)]
    named += [(record, reference) for record, references in kept.items() for reference in references]
    problems = []
    for record, reference in dict.fromkeys(named):
        identities = forms.identities_at(reference)
        if not identities:
            problems.append(f"{reference}: the form of {record} {'is not there' if identities is None else 'has neither a schema_id value nor an $id'}")
    for edition in forms.document(EDITION_LIST)['editions']:
        for reader in edition['readers']:
            found = {edition_of(identity) for reference in forms_of_reader(forms.document, edition, reader) for identity in forms.identities_at(reference) or []}
            if not found or 'editions' in reader and found != set(reader['editions']):
                problems.append(f"{EDITION_LIST} {edition['edition_id']}: {reader['path']} holds the kept editions {sorted(found)}, not {reader.get('editions')}")
    return problems


def named_forms(node, identities, place='#'):
    if isinstance(node, dict):
        named = identities & set(schema_ids(node))
        if named:
            yield place, named, node
        for key, value in node.items():
            yield from named_forms(value, identities - named if named else identities, below(place, key))
    elif isinstance(node, list):
        for position, value in enumerate(node):
            yield from named_forms(value, identities, below(place, position))


def compared_documents(forms, origins, stored, storage):
    references = [*(reference for named in origins.values() for reference in named), *(reference for reference, _, _ in stored.values())]
    for path in sorted({forms.holder(reference.partition('#')[0]) for reference in references}):
        document = forms.document(path)
        yield path, (document, document), document
    for name, (_, home, _) in stored.items():
        copied = storage[name]['value_schema']
        yield f'{STORAGE} {name} ', home_of_copy(copied, home), copied


def inner_copy_problems(forms, events, storage):
    origins = payload_origins(forms, events)
    stored = stored_origins(forms, storage)[0]
    copies = 0
    problems = []
    for where, home, document in compared_documents(forms, origins, stored, storage):
        for place, identities, node in named_forms(document, origins.keys()):
            references = set().union(*map(origins.get, identities))
            if (where + place).rstrip('#') in references:
                continue
            for reference in sorted(references):
                origin_home, origin = forms.owner(reference)
                fields = forms.spelled_out(origin_home, origin)[1].get('properties', {})
                if node['properties'].keys() & fields.keys() - {'schema_id'}:
                    copies += 1
                    problems += [f'{where}{place}: copy of {reference}: {item}' for item in forms.differences(origin_home, origin, home, node)]
    return copies, problems + unnamed_payload_problems(forms, stored, origins.keys())


def unnamed_payload_problems(forms, stored, identities):
    return [f'{reference} payload: spells out fields without a registered identity'
            for reference, home, origin in stored.values()
            for record_home, record in record_forms(forms, home, origin) if 'payload' in record['properties']
            for _, payload in record_forms(forms, record_home, record['properties']['payload']) if not identities & set(schema_ids(payload))]


def record_forms(forms, home, form):
    home, form = forms.spelled_out(home, form)
    if not isinstance(form, dict):
        return []
    if 'properties' in form:
        return [(home, form)]
    return [found for choice in form.get('anyOf') or form.get('oneOf') or () for found in record_forms(forms, home, choice)]


def reported_copy_problems(forms, storage):
    copies = 0
    problems = []
    for reference, origin_home, stored_form in stored_origins(forms, storage)[0].values():
        for home, form in record_forms(forms, origin_home, stored_form):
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


def selected_forms(forms, events, storage):
    selected = {}
    stored = [(name, row['value_schema_id'], row['value_schema_ref']) for name, row in storage.items()
              if row.get('recovery_disposition', {}).get('authority_class') != 'derived_rebuildable']
    for _, identity, reference in [*payload_references(events), *stored]:
        for name in {identity, *(forms.identities_at(reference) or [])}:
            selected.setdefault(name, set()).add('#'.join(reference.partition('#')[::2]))
    return selected


def sentence(text, place):
    start = text.rfind('\n\n', 0, place) + 1
    end = text.find('\n\n', place)
    end = len(text) if end < 0 else end
    for found in SENTENCE_END.finditer(text, start, end):
        if found.start() > place:
            return text[start:found.start()]
        start = found.end()
    return text[start:end]


def heading(text, place):
    line = text.rfind('\n', 0, place) + 1
    if not text[line:place].lstrip().startswith('|'):
        return ''
    table = line
    while table and text[text.rfind('\n', 0, table - 1) + 1:table].lstrip().startswith('|'):
        table = text.rfind('\n', 0, table - 1) + 1
    return text[table:text.find('\n', table)].split('|')[text.count('|', line, place)]


def called_kept(text, place):
    return any(map(CALLED_KEPT.search, (sentence(text, place), heading(text, place))))


def named_editions(text, events):
    for found in NAMED_EDITION.finditer(text):
        before = FAMILY_BEFORE.search(text[max(0, found.start() - 160):found.start()])
        if before and before['family'] in events:
            selects = found['joint'] == '@' or bool(before['contract'])
            yield found.start(), selects, before['family'], found['edition'], events[before['family']]['family_revision']


class NamedForms:
    def __init__(self, forms, events, storage):
        self.forms = forms
        self.kept = kept_editions(forms)
        self.kept_places = {reference: identities for held in self.kept.values() for references in held.values() for reference, identities in references.items()}
        self.kept_identities = set().union(*self.kept_places.values())
        self.listed = set(map(without_edition, self.kept_identities))
        self.decided = self.listed | set(map(without_edition, selected_forms(forms, events, {})))
        self.selected = selected_forms(forms, events, storage)
        self.homes = {}
        self.places = {}
        for identity, references in self.selected.items():
            self.homes.setdefault(without_edition(identity), set()).update(references)
            for reference in references:
                self.places.setdefault(reference, set()).add(without_edition(identity))
        self.pointers = {reference.partition('#')[2] for reference in self.places}
        self.undecided = set()

    def may_be_kept(self, identities):
        return all(identity in self.kept_identities or without_edition(identity) not in self.listed for identity in identities)

    def earlier(self, identities):
        return [identity for identity in identities if without_edition(identity) in self.homes and identity not in self.selected]

    def names_and_fault(self, reference):
        if reference in self.places:
            return self.places[reference], None
        pointer = reference.partition('#')[2]
        there = self.forms.identities_at(reference)
        if there is None:
            return set(), ('a form that exists', False) if pointer in self.pointers else None
        names = self.homes.keys() & set(map(without_edition, there))
        right = set().union(*map(self.homes.get, names))
        earlier = self.earlier(there)
        if pointer in {home.partition('#')[2] for home in right} or self.decided & set(map(without_edition, earlier)):
            return names, (' and '.join(sorted(right)), self.may_be_kept(earlier))
        self.undecided.update([reference] if earlier else [])
        return set(), None


def text_problems(forms, events, storage, texts, registered=None):
    registered = registered or NamedForms(forms, events, storage)
    editions_named = forms_named = 0
    problems = []
    for path, text in texts.items():
        wrong = []

        def compare_edition(place, family, edition, right):
            if edition != right:
                wrong.append((place, f'{family} {edition}', right, edition in registered.kept.get(family, {edition})))

        for place, selects, family, edition, right in named_editions(text, events):
            editions_named += 1
            if selects:
                compare_edition(place, family, edition, right)
        for found in NAMED_FORM.finditer(text):
            place, reference = found.start(), f"{found['path']}#{found['pointer'] or ''}"
            if not found['root'] and reference not in registered.kept_places:
                continue
            names, fault = registered.names_and_fault(reference)
            if fault:
                wrong.append((place, found[0], *fault))
            if not names:
                continue
            forms_named += 1
            said = sentence(text, place)
            for identity in registered.earlier(NAMED_IDENTITY.findall(said)):
                if without_edition(identity) in names:
                    wrong.append((place, identity, 'another edition', registered.may_be_kept([identity])))
            for _, selects, family, edition, right in named_editions(said, events):
                if not selects:
                    compare_edition(place, family, edition, right)
        for place, named, right, may_be_kept in dict.fromkeys(wrong):
            if not may_be_kept or not called_kept(text, place):
                line = text.count('\n', 0, place) + 1
                problems.append(f"{path}:{line}: names {named}, the registry selects {right}{', and the sentence calls nothing a kept reader' * may_be_kept}")
    return editions_named, forms_named, list(dict.fromkeys(problems))


def stated_row_problems(forms, texts):
    stated = 0
    problems = []
    for path, text in texts.items():
        for found in STATED_ROW.finditer(text):
            unit = text[found.end():text.find('\n\n', found.end())]
            for name, value in forms.owner(found['row'])[1].items():
                clause = re.search(rf'(?m)(?:^\s*|; ){re.escape(name)}(?: in row order)?:? ', unit)
                if not clause or not isinstance(value, (str, int)) and not all(isinstance(item, str) for item in value):
                    continue
                stated += 1
                right = ', '.join(value) if isinstance(value, list) else str(value)
                if not re.match(re.escape(right) + r'(?=[;.\n]|$)', unit[clause.end():]):
                    line = text.count('\n', 0, found.end() + clause.end()) + 1
                    problems.append(f"{path}:{line}: {name} is not the value of {found['row']}: {right}")
    return stated, problems


def current_places(node, field, place='#'):
    if isinstance(node, dict):
        for key, value in node.items():
            if key in CONDITIONS or key.endswith('_compatibility_reader'):
                continue
            if key == 'properties' and isinstance(value, dict) and field in value:
                yield below(below(place, key), field), node, value[field]
            yield from current_places(value, field, below(place, key))
    elif isinstance(node, list):
        for position, value in enumerate(node):
            yield from current_places(value, field, below(place, position))


def selected_records(forms, events, storage):
    origins = stored_origins(forms, storage)[0]
    types = {}
    for event_type, row in events.items():
        for item in editions(row):
            if item.get('payload_schema_ref'):
                reference = reference_text(item['payload_schema_ref'])
                types.setdefault(item['payload_schema_id'], set()).add(event_type)
                yield reference, forms.owner(reference), {event_type}
    for family, row in storage.items():
        if family in origins:
            reference, home, form = origins[family]
        elif 'value_schema' in row:
            reference, form = f'{STORAGE} {family} value_schema#', row['value_schema']
            home = form, form
        else:
            continue
        payloads = [payload for record_home, record in record_forms(forms, home, form) if 'payload' in record['properties']
                    for _, payload in record_forms(forms, record_home, record['properties']['payload'])]
        named = [types[identity] for payload in payloads for identity in schema_ids(payload) if identity in types]
        yield reference, (home, form), set().union(*named) or {family}


def reached_nodes(forms, home, form, outside):
    waiting = [(home, form)]
    reached = {}
    while waiting:
        home, node = waiting.pop()
        if isinstance(node, list):
            waiting += [(home, item) for item in node]
        elif isinstance(node, dict) and id(node) not in reached:
            if isinstance(node.get('$id'), str):
                home = home[0], node
            reached[id(node)] = home[0], node
            if isinstance(node.get('$ref'), str):
                try:
                    waiting.append(forms.target(home, node['$ref']))
                except NoDocument:
                    outside.add(node['$ref'])
            waiting += [(home, value) for key, value in node.items() if key != '$defs']
    return reached


def names_value(text, value):
    return re.search(rf'(?<![\w.]){re.escape(str(value))}(?![\w.]*\w)', text) is not None


def open_names(forms, events, storage, value):
    known = events.keys() | storage.keys()
    said = [found[0] for found in OPEN_STATEMENT.finditer(forms.decisions) if names_value(found[0], value)]
    return {name for text in said for name in NAME.findall(text)
            if name != SHARED_VALUES and (name in known or name.startswith('Plans/') and name.endswith('.json'))}


def owner_problems(forms, rule):
    path, _, number = rule['owner'].partition('#')
    try:
        section = section_at(forms.decisions.encode(), number).decode()
    except ValueError:
        section = None
    if path != DATED_DECISIONS or section is None:
        return [f"{SHARED_VALUES}: the owner {rule['owner']} of {rule['rule_id']} is no decision"]
    if not names_value(section, rule['value']):
        return [f"{SHARED_VALUES}: the owner {rule['owner']} of {rule['rule_id']} does not name {rule['value']!r}"]
    return []


def carrying_nodes(forms, events, storage, fields):
    paths = {}
    carriers = {field: {} for field in fields}
    outside = set()
    for reference, (home, form), names in selected_records(forms, events, storage):
        paths[id(home[0])] = reference.partition('#')[0]
        for key, (document, node) in reached_nodes(forms, home, form, outside).items():
            for field in fields & node['properties'].keys() if isinstance(node.get('properties'), dict) else ():
                carriers[field].setdefault(id(document), (document, {}))[1].setdefault(key, set()).update(names)
    paths.update((id(document), path) for path, document in forms.documents.items())
    return {field: {paths[key]: held for key, held in found.items()} for field, found in carriers.items()}, outside


def shared_value_problems(forms, events, storage):
    values = 0
    problems = []
    rules = forms.document(SHARED_VALUES)['rules']
    carriers, outside = carrying_nodes(forms, events, storage, {rule['field'] for rule in rules})
    for rule in rules:
        problems += owner_problems(forms, rule)
        documents = dict(carriers[rule['field']])
        for path in rule['files']:
            if (forms.root / path).is_file():
                documents[path] = forms.document(path), None
            else:
                problems.append(f"{SHARED_VALUES}: {path} of {rule['rule_id']} is no file")
        waiting = {item['form']: item['step'] for item in rule['open']}
        reached = {}
        for path, (document, nodes) in documents.items():
            for place, node, form in current_places(document, rule['field']):
                if nodes is not None and id(node) not in nodes:
                    continue
                values += 1
                accepted = Draft202012Validator(form).is_valid(rule['value'])
                agrees = accepted == (rule['verdict'] == 'accepted')
                covering = [form for form in waiting if (path + place).startswith(form + '/')]
                for form in covering:
                    reached.setdefault(form, set()).update({path} if nodes is None else nodes[id(node)])
                if agrees and covering:
                    problems.append(f"{path}{place}: follows {rule['rule_id']}, but {covering[0]} is still listed as open")
                elif not agrees and not covering:
                    problems.append(f"{path}{place}: {rule['value']!r} is not {rule['verdict']} as {rule['rule_id']} says")
        problems += [f"{SHARED_VALUES}: open item {form} of {rule['rule_id']} names no form" for form in waiting if form not in reached]
        problems += [f"{SHARED_VALUES}: open item {form} of {rule['rule_id']} names no step" for form, step in waiting.items() if not step]
        listed, decided = set().union(*reached.values()), open_names(forms, events, storage, rule['value'])
        problems += [f"{SHARED_VALUES}: {name} is open in {rule['rule_id']}, but no decision says so" for name in sorted(listed - decided)]
        problems += [f"{SHARED_VALUES}: a decision keeps {name} open, but {rule['rule_id']} lists no item for it" for name in sorted(decided - listed)]
    return values, outside, problems


def compare(forms, texts):
    events = {row['event_type']: row for row in forms.document(EVENTS)['families']}
    storage = {row['family_id']: row for row in forms.document(STORAGE)['families']}
    problems = unnamed_form_problems(forms, events)
    rows, misindexed = index_problems(forms, events, storage)
    stored, composed, more = stored_copy_problems(forms, storage)
    inner, most = inner_copy_problems(forms, events, storage)
    reported, last = reported_copy_problems(forms, storage)
    values, outside, open_values = shared_value_problems(forms, events, storage)
    registered = NamedForms(forms, events, storage)
    editions_named, forms_named, misnamed = text_problems(forms, events, storage, texts, registered)
    stated, misstated = stated_row_problems(forms, texts)
    problems += misindexed + more + most + last + open_values + misnamed + misstated
    return dict(status='fail' if problems else 'pass', index_rows=rows, stored_copies=stored, stored_compositions_not_compared=composed,
                inner_copies=inner, reported_copies=reported, shared_values=values, references_outside_the_plans=len(outside), editions_named_in_texts=editions_named,
                forms_named_in_texts=forms_named, earlier_stored_forms_without_a_kept_list=sorted(registered.undecided), row_values_stated_in_texts=stated, problems=problems)


def check(root=ROOT, changed=None, texts=None):
    forms = Forms(root)
    forms.documents.update(changed or {})
    return compare(forms, forms.texts if texts is None else texts)


def main():
    parser = argparse.ArgumentParser(description='Compare every index row, stored form copy and inner payload copy with its origin, every form with the shared value rules, and every edition, form and row value that the plan texts name with the registries.')
    parser.add_argument('--root', type=Path, default=ROOT)
    result = check(parser.parse_args().root)
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'pass' else 1


if __name__ == '__main__':
    sys.exit(main())
