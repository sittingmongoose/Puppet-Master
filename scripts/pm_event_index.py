import json
import re

EDITION_LIST = 'Plans/ea_payload_edition_fixtures.json'
STORAGE = 'Plans/storage_value_registry.json'
EDITION_OF_IDENTITY = re.compile(r'(?:\.v(\d+)|/(\d+\.\d+\.\d+)|@(\d+\.\d+\.\d+))(?=$|[@/#]|\.schema\.json)')


def schema_ids(form):
    fields = form.get('properties') if isinstance(form, dict) else None
    identity = fields.get('schema_id') if isinstance(fields, dict) else None
    if not isinstance(identity, dict):
        return []
    return [value for value in [identity.get('const'), *(identity.get('enum') or [])] if isinstance(value, str)]


def identity_values(form):
    own = form.get('$id') if isinstance(form, dict) else None
    return schema_ids(form) or [value for value in [own] if isinstance(value, str)]


def place_identity(document, pointer):
    parts = pointer.split('/')[1:]
    for length in range(len(parts), -1, -1):
        node = step(document, '/'.join(['', *parts[:length]]))
        if isinstance(node, dict) and isinstance(node.get('$id'), str):
            return ['#/'.join([node['$id'], *filter(None, ['/'.join(parts[length:])])])]
    return []


def without_edition(identity):
    return EDITION_OF_IDENTITY.sub('', identity)


def edition_of(identity):
    for major, *whole in EDITION_OF_IDENTITY.findall(identity):
        return major + '.0.0' if major else ''.join(whole)


def step(node, pointer):
    for part in pointer.lstrip('#').split('/')[1:]:
        part = part.replace('~1', '/').replace('~0', '~')
        if isinstance(node, list) and not part.isdecimal():
            node = {item['family_id']: item for item in node}[part]
        else:
            node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def editions(row):
    edition = {name: value for name, value in row.items() if name != 'kept_readers'}
    found = [edition]
    for kept in row.get('kept_readers', []):
        edition = dict(edition, **kept)
        found.append(edition)
    return found


def all_editions(path, rows='rows'):
    return [editions(row) for row in json.loads(path.read_text(encoding='utf-8'))[rows]]


def first_edition(row):
    return editions(row)[-1]


def first_editions(path, rows='rows'):
    return [found[-1] for found in all_editions(path, rows)]


def kept_payload_files(read, event_type):
    return [reader['path'] for edition in read(EDITION_LIST)['editions']
            if edition['event_type'] == event_type for reader in edition['readers']]


def forms_of_reader(read, edition, reader):
    if 'definition' in reader:
        yield f"{STORAGE}#/families/{reader['storage_family_id']}/value_schema/$defs/{reader['definition']}"
        return
    document = read(reader['path'])
    first = edition['json_pointer']
    yield reader['path'] + first
    names = set(map(without_edition, identity_values(step(document, first))))
    for name, form in document.get('$defs', {}).items():
        own = set(map(without_edition, identity_values(form)))
        if name.endswith('_compatibility_reader') and (names & own or not own):
            yield f"{reader['path']}#/$defs/{name}"


def kept_forms(read):
    kept = {}
    for edition in read(EDITION_LIST)['editions']:
        for reader in edition['readers']:
            kept.setdefault(edition['event_type'], []).extend(forms_of_reader(read, edition, reader))
    return kept


def payload_forms(root, event_type):
    def read(path):
        return json.loads((root / path).read_text(encoding='utf-8'))
    row, = [row for row in read('Plans/event_family_registry.json')['families'] if row['event_type'] == event_type]
    selected = row['payload_schema_ref']
    forms = {row['payload_schema_id']: (selected['path'], selected['json_pointer'])}
    for reference in kept_forms(read).get(event_type, []):
        path, _, pointer = reference.partition('#')
        forms.update((identity, (path, '#' + pointer)) for identity in identity_values(step(read(path), pointer)))
    return forms
