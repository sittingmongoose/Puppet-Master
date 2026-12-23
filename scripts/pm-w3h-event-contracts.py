#!/usr/bin/env python3
"""Run the complete W3H checker over every positive and single-defect negative (ATS-1270, phase 2).

Usage: python3 scripts/pm-w3h-event-contracts.py [--json out.json] [--skip-numbers]

Each case names its boundary and expectation; a negative passes only when its FIRST refusal is the
target row (an acceptance, another row or an exception fails it). Also runs: the eager schema-reference
closure, the timestamp-field inventory, retained-read custody invariants (no receipt created, bytes
unchanged), and the shared NUMRULE corpus through the complete append/retry/retained routes at every
integer slot (scripts/pm_w3h_numbers.py). Exit 0 only when everything agrees.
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
import pm_w3h_payload_edition as edition_binding  # noqa: E402


def run_cases(m, outcome, cases):
    failures, rows_hit, per_family = [], {}, {}
    for cid, f, boundary, value, expected in cases:
        try:
            with m.exact_integer_digits():
                got = outcome(boundary, value)
        except Exception as exc:  # an exception is never a refusal
            failures.append(dict(case=cid, expected=expected, got=('exception', type(exc).__name__, str(exc)[:200])))
            continue
        ok = (got is None) if expected == ('accept',) else (got is not None and got[:2] == expected[1:])
        if not ok:
            failures.append(dict(case=cid, expected=expected, got=got))
        elif got is not None:
            rows_hit.setdefault(got[1], set()).add(f)
        per_family.setdefault(f, [0, 0])[0 if expected == ('accept',) else 1] += 1
    return failures, rows_hit, per_family


def drafted_edition_runs(families, skip_numbers):
    drafts = json.loads((ROOT / 'Plans/ea_payload_edition_fixtures.json').read_text())['editions']
    runs = {}
    for edition in drafts:
        if edition['event_type'] not in families:
            continue
        with tempfile.TemporaryDirectory(prefix='pm-w3h-edition-') as scratch:
            out = Path(scratch) / 'result.json'
            command = [sys.executable, '-B', str(Path(__file__).resolve()), '--json', str(out),
                       '--payload-edition', edition['event_type'] + '=' + edition['schema_path']]
            child = subprocess.run(command + (['--skip-numbers'] if skip_numbers else []), capture_output=True, text=True)
            got = json.loads(out.read_text()) if out.is_file() else {}
        runs[edition['edition_id']] = dict(
            event_type=edition['event_type'], schema_path=edition['schema_path'], exit_code=child.returncode,
            status='pass' if child.returncode == 0 and got.get('status') == 'pass' else 'fail',
            cases=got.get('cases'), failure_count=got.get('failure_count'), rows_unwitnessed=got.get('rows_unwitnessed'),
            numbers=(got.get('numbers') or {}).get('status'), failures=(got.get('failures') or [])[:25],
            stderr_tail=child.stderr[-2000:] if child.returncode else '')
    return runs


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--json', type=Path)
    parser.add_argument('--skip-numbers', action='store_true')
    parser.add_argument('--payload-edition', metavar='EVENT_TYPE=SCHEMA_PATH',
                        help='check this drafted payload edition in place of the registered schema of its W3H family')
    args = parser.parse_args()
    if args.payload_edition is not None:
        event_type, separator, schema_path = args.payload_edition.partition('=')
        if not separator or not event_type or not schema_path:
            parser.error('--payload-edition needs EVENT_TYPE=SCHEMA_PATH')
        edition_binding.bind(event_type, schema_path)
    import pm_w3h_events as m
    from pm_w3h_cases import all_cases, outcome
    started = time.monotonic()
    refs = m.assert_schema_closure()
    clocks = m.timestamp_inventory()
    registry = json.loads((ROOT / 'Plans/storage_value_registry.json').read_text())
    cases = all_cases(registry)
    failures, rows_hit, per_family = run_cases(m, outcome, cases)
    all_rows = [r[0] for phase, (_c, _t, rows) in m.ROWS.items() for r in rows]
    unwitnessed = [r for r in all_rows if r not in rows_hit and r not in m.ENTAILED]
    result = dict(
        status='pass' if not failures and not unwitnessed else 'fail',
        schema_references_resolved=refs, timestamp_fields={'/'.join(k[0]): dict(profile=v[0], row=v[1]) for k, v in clocks.items()},
        cases=len(cases), positives=sum(1 for x in cases if x[4] == ('accept',)), negatives=sum(1 for x in cases if x[4] != ('accept',)),
        rows=len(all_rows), rows_witnessed=len(rows_hit), rows_entailed=sorted(m.ENTAILED), rows_unwitnessed=unwitnessed,
        row_families={r: sorted(fs) for r, fs in sorted(rows_hit.items())},
        per_family={f: dict(positives=v[0], negatives=v[1]) for f, v in sorted(per_family.items())},
        failures=failures[:200], failure_count=len(failures))
    # Admission-aware mode (T222/T225): the oracles model membership synthetically; the live registry may
    # hold a family only as its exact, complete DL-077 admission (scripts/pm_ea_admission_mode.py).
    import pm_ea_admission_mode as admission_mode
    result['admission_mode'], refused = admission_mode.lane_gate(m.FAMILIES, ROOT)
    if refused:
        result['status'] = 'fail'
        result['failures'] = result['failures'] + [dict(case='admission_mode', why=line) for line in refused]
        result['failure_count'] += len(refused)
    if not args.skip_numbers:
        import pm_w3h_numbers as numbers
        result['numbers'] = numbers.run()
        if result['numbers']['status'] != 'pass':
            result['status'] = 'fail'
    if args.payload_edition is None:
        result['payload_editions'] = drafted_edition_runs(m.FAMILIES, args.skip_numbers)
        if any(run['status'] != 'pass' for run in result['payload_editions'].values()):
            result['status'] = 'fail'
    result['seconds'] = round(time.monotonic() - started, 1)
    text = json.dumps(result, indent=1, sort_keys=True, default=str)
    if args.json:
        args.json.write_text(text + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('row_families', 'per_family', 'failures')}, indent=1, default=str))
    for f in failures[:25]:
        print('FAIL', f, file=sys.stderr)
    return 0 if result['status'] == 'pass' else 1


if __name__ == '__main__':
    sys.exit(main())
