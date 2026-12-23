#!/usr/bin/env python3
"""Run the complete PNC-019 S2 DL-300 checker over every positive and single-defect negative (ATS-2301).

Usage: python3 scripts/pm-s2-dl300-event-contracts.py [--json out.json] [--skip-numbers]

Each case names its boundary and expectation; a negative passes only when its FIRST refusal is the target row
(an acceptance, another row or an exception fails it). Also runs: the eager schema-reference closure, the
timestamp-field inventory, retained-read custody invariants (no receipt created, bytes unchanged), the generated
tables' freshness, and the shared NUMRULE corpus through the complete append/retry/retained routes at every
integer slot (scripts/pm_s2_numbers.py). Exit 0 only when everything agrees.
"""
import argparse
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import pm_s2_payload_edition as edition_binding  # noqa: E402


def selected_editions(m, registry):
    refs = {row['family_id']: row['value_schema_ref'].split('#')[0] for row in registry['families'] if 'value_schema_ref' in row}
    chosen = {f: refs[m.FAMILY_ROWS[f]['storage_family_id']] for f in m.FAMILIES}
    return {f: path for f, path in chosen.items() if path != m.SCHEMA_PATHS[f]}


def selected_edition_run(selected, skip_numbers):
    with tempfile.TemporaryDirectory(prefix='pm-s2-edition-') as scratch:
        output = Path(scratch) / 'result.json'
        command = [sys.executable, '-B', str(Path(__file__).resolve()), '--json', str(output)]
        for event_type, path in sorted(selected.items()):
            command += ['--payload-edition', event_type + '=' + path]
        child = subprocess.run(command + (['--skip-numbers'] if skip_numbers else []), capture_output=True, text=True)
        got = json.loads(output.read_text()) if output.is_file() else {}
    return dict(
        editions=selected, exit_code=child.returncode,
        status='pass' if child.returncode == 0 and got.get('status') == 'pass' else 'fail',
        **{k: got.get(k) for k in ('cases', 'positives', 'negatives', 'per_family', 'failure_count', 'failures')},
        stderr_tail=child.stderr[-2000:] if child.returncode else '')


def run_cases(m, outcome, cases):
    failures, rows_hit, per_family = [], {}, {}
    for cid, f, boundary, value, expected in cases:
        try:
            with m.exact_integer_digits():
                got = outcome(boundary, value)
        except Exception as exc:  # an exception is never a refusal
            failures.append(dict(case=cid, expected=expected, got=('exception', type(exc).__name__, str(exc)[:200])))
            continue
        ok = (got is None) if expected == ('accept',) else (got is not None and tuple(got[:2]) == tuple(expected[1:]))
        if not ok:
            failures.append(dict(case=cid, expected=expected, got=got))
        elif got is not None:
            rows_hit.setdefault(got[1], set()).add(f)
        per_family.setdefault(f, [0, 0])[0 if expected == ('accept',) else 1] += 1
    return failures, rows_hit, per_family


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--json', type=Path)
    parser.add_argument('--skip-numbers', action='store_true')
    parser.add_argument('--payload-edition', metavar='EVENT_TYPE=SCHEMA_PATH', action='append', default=[],
                        help='check this publication edition in place of the 1.0.0 schema of its family; repeatable')
    args = parser.parse_args()
    for item in args.payload_edition:
        event_type, separator, schema_path = item.partition('=')
        if not separator or not event_type or not schema_path:
            parser.error('--payload-edition needs EVENT_TYPE=SCHEMA_PATH')
        edition_binding.bind(event_type, schema_path)
    import pm_s2_dl300_events as m
    from pm_s2_cases import all_cases, outcome
    started = time.monotonic()
    refs = m.assert_schema_closure()
    m.assert_fields_unique()
    clocks = m.timestamp_inventory()
    tables = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/pm-s2-table-generate.py'), '--check'],
                            capture_output=True, text=True)
    registry = json.loads((ROOT / 'Plans/storage_value_registry.json').read_text())
    cases = all_cases(registry)
    failures, rows_hit, per_family = run_cases(m, outcome, cases)
    all_rows = [r[0] for phase, (_c, _t, rows) in m.ROWS.items() for r in rows]
    unwitnessed = [r for r in all_rows if r not in rows_hit and r not in m.ENTAILED]
    result = dict(
        status='pass' if not failures and not unwitnessed and tables.returncode == 0 else 'fail',
        tables=tables.stdout.strip(),
        schema_references_resolved=refs,
        timestamp_fields={f: {'/'.join(k[0]): dict(profile=v[0], row=v[1]) for k, v in c.items()} for f, c in clocks.items()},
        cases=len(cases), positives=sum(1 for x in cases if x[4] == ('accept',)), negatives=sum(1 for x in cases if x[4] != ('accept',)),
        rows=len(all_rows), rows_witnessed=len(rows_hit), rows_entailed=sorted(m.ENTAILED), rows_unwitnessed=unwitnessed,
        row_families={r: sorted(fs) for r, fs in sorted(rows_hit.items())},
        per_family={f: dict(positives=v[0], negatives=v[1]) for f, v in sorted(per_family.items())},
        failures=failures[:200], failure_count=len(failures))
    if not args.skip_numbers:
        import pm_s2_numbers as numbers
        result['numbers'] = numbers.run()
        if result['numbers']['status'] != 'pass':
            result['status'] = 'fail'
    selected = {} if args.payload_edition else selected_editions(m, registry)
    if selected:
        result['selected_editions'] = selected_edition_run(selected, args.skip_numbers)
        if result['selected_editions']['status'] != 'pass':
            result['status'] = 'fail'
    result['seconds'] = round(time.monotonic() - started, 1)
    text = json.dumps(result, indent=1, sort_keys=True, default=str)
    if args.json:
        args.json.write_text(text + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('row_families', 'per_family', 'failures', 'timestamp_fields')},
                     indent=1, default=str))
    for f in failures[:25]:
        print('FAIL', f, file=sys.stderr)
    return 0 if result['status'] == 'pass' else 1


if __name__ == '__main__':
    sys.exit(main())
