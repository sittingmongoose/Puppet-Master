import sys

BOUND = {}


def bind(event_type, schema_path):
    if 'pm_s2_dl300_events' in sys.modules:
        raise RuntimeError('pm_s2_dl300_events is already loaded; bind a payload edition before importing it')
    BOUND[event_type] = schema_path
