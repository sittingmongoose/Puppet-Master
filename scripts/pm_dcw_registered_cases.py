"""B1 mixed-source witnesses; every capture retains nonmatching registered rows."""
import copy

import pm_dcw_event_oracles as m
from pm_dcw_index_fixtures import snapshot


def kept_original():
    frames = m.load('Plans/event_index_consumer_adoption_fixtures.json')['positive']['both_full_owner_joins']['generic']['current_source']['frames']
    return copy.deepcopy(next(f['event'] for f in frames if f['event']['event_type'] == 'run.started'))


def registered_row(event_type):
    return next(r for r in m.load('Plans/event_family_registry.json')['families'] if r['event_type'] == event_type)


def registered_original():
    event = kept_original()
    selected = registered_row(event['event_type'])['payload_schema_id']
    edition, = (e for e in m.load('Plans/ea_payload_edition_fixtures.json')['editions'] if e['schema_id'] == selected)
    example = edition['bases']['valid']
    event.update(payload_schema_id=selected,
                 payload=dict(example, **{k: v for k, v in event['payload'].items() if k != 'schema_version'}))
    return event


def first_edition_witness():
    event = kept_original()
    event['payload_schema_id'] = 'https://puppetmaster.local/schemas/event_payloads/run_started/1.0.0'
    event['payload'] = {k: event['payload'][k] for k in
                        ('run_id', 'project_id', 'runtime_mode', 'ts', 'requested_effective_snapshot_ref')}
    return event


def mixed(row, original=registered_original, mutate=None):
    value = copy.deepcopy(row['positive'])
    originals = list(value['authority']['events'].values())
    event = original()
    event['sequence_id'] = max(e['sequence_id'] for e in originals) + 1
    if mutate:
        mutate(event)
    value['index'], value['reader'] = snapshot(originals + [event], value['authority']['storage_instance_id'],
                                              value['authority']['recovery_epoch'])
    return value


def cases(row):
    result = []
    selected, kept = registered_original()['payload_schema_id'], kept_original()['payload_schema_id']
    editions = [('', registered_original), ('_v2', kept_original), ('_v1_reader', first_edition_witness)]
    variants = [('registered_run_started' + name, original, None, 'accept') for name, original in editions]
    variants += [('registered_unknown_field' + name, original, lambda e: e['payload'].update(unknown_field=True), 'index_source_payload')
                 for name, original in editions]
    variants += [
        ('registered_schema_id', registered_original, lambda e: e.update(payload_schema_id='urn:pm:unsupported-run-started'), 'index_source_dispatch'),
        ('registered_foreign_schema_id', registered_original, lambda e: e.update(payload_schema_id='pm.event_payload.approval_granted.v1'), 'index_source_dispatch'),
        ('registered_payload_version', registered_original, lambda e: e['payload'].update(schema_version='9.0.0'), 'index_source_payload'),
        ('registered_kept_payload_version', kept_original, lambda e: e['payload'].update(schema_version='9.0.0'), 'index_source_payload'),
        ('registered_unknown_version_id', registered_original, lambda e: e.update(payload_schema_id='https://puppetmaster.local/schemas/event_payloads/run_started/0.0.0'), 'index_source_dispatch'),
        ('registered_kept_payload_as_selected', kept_original, lambda e: e.update(payload_schema_id=selected), 'index_source_payload'),
        ('registered_selected_payload_as_kept', registered_original, lambda e: e.update(payload_schema_id=kept), 'index_source_payload'),
    ]
    for name, original, mutation, expected in variants:
        value = mixed(row, original, mutation)
        for operation in ('read', 'rebuild', 'compatibility_read'):
            scenario = copy.deepcopy(value)
            if operation == 'compatibility_read':
                scenario['event']['replay_policy'] = 'projector_replay_only'
            result.append(dict(case_id='round9_' + name + '_' + operation,
                               operation=operation, expected=expected, _value=scenario))
    return result
