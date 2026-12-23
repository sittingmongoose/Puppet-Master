import json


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
    return [reader['path'] for edition in read('Plans/ea_payload_edition_fixtures.json')['editions']
            if edition['event_type'] == event_type for reader in edition['readers']]


def payload_forms(root, event_type):
    def read(path):
        return json.loads((root / path).read_text(encoding='utf-8'))
    row, = [row for row in read('Plans/event_family_registry.json')['families'] if row['event_type'] == event_type]
    selected = row['payload_schema_ref']
    forms = {row['payload_schema_id']: (selected['path'], selected['json_pointer'])}
    for path in kept_payload_files(read, event_type):
        document = read(path)
        forms[document['$id']] = (path, '#')
        forms.update((form['$id'], (path, '#/$defs/' + name)) for name, form in document['$defs'].items() if '$id' in form)
    return forms
