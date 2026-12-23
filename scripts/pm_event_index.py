import json


def first_edition(row):
    kept = row.get('kept_readers')
    edition = dict(row, **kept[0]) if kept else dict(row)
    edition.pop('kept_readers', None)
    return edition


def first_editions(path, rows='rows'):
    return [first_edition(row) for row in json.loads(path.read_text(encoding='utf-8'))[rows]]
