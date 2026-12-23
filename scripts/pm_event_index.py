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
