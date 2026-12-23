import sys

BOUND = {}


def bind(event_type, schema_path):
    if 'pm_w3h_events' in sys.modules:
        raise RuntimeError('pm_w3h_events is already loaded; bind a payload edition before importing it')
    BOUND[event_type] = schema_path
