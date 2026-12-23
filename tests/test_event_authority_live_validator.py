import copy
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_event_authority_holding_bucket as holding  # noqa: E402

AUDIT = holding.AUDIT
REPO = holding.REPO
VALIDATOR = holding.VALIDATOR
copy_inputs = holding.copy_inputs
pin_dl412_fixture = holding.pin_dl412_fixture


class LiveValidatorIntegrityTests(unittest.TestCase):
    """C5-01: real executable bytes, legacy records, unchanged old predicates."""

    ERROR = 'post-August amendment receipt identity, authority or hash mismatch'

    def test_actual_cli_comment_crlf_and_other_executable_changes_fail_closed(self):
        import ast
        spec = importlib.util.spec_from_file_location('cli_source', REPO / VALIDATOR)
        v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
        tree = ast.parse((REPO / VALIDATOR).read_bytes())
        required = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == 'required_paths' for t in n.targets))
        paths = {p.relative_to(REPO) for p in eval(compile(ast.Expression(required), 'inputs', 'eval'), vars(v)).values()}
        paths.update([VALIDATOR, Path('Plans/Decision_Log.md'), Path(v.HOLDING_RECEIPT),
                      Path(v.POST_AUGUST_RECEIPT), Path(v.MULTI_FAMILY_RECEIPT),
                      AUDIT / 'closed-world-census/admission/CENSUS_ADMISSION_RULE_V2.json'])
        for record in (REPO / v.POST_AUGUST_RECORD_DIR).glob('*.json'):
            paths.add(record.relative_to(REPO))
            paths.add(Path(json.loads(record.read_bytes())['depth_assessment']['path']))
        with tempfile.TemporaryDirectory(dir=os.environ.get('PM_TEST_EVIDENCE_DIR')) as folder:
            root = Path(folder)
            copy_inputs(paths, root)
            pin_dl412_fixture(root)
            executable = root / VALIDATOR; original = executable.read_bytes()
            receipt_path = root / v.MULTI_FAMILY_RECEIPT; pinned_receipt = receipt_path.read_bytes()
            output = executable.parent / 'receipts/event_authority_validator_receipt.json'
            for mode in ['baseline', 'comment', 'crlf', 'one-byte', 'appended-bytes']:
                with self.subTest(mode=mode):
                    executable.write_bytes(original if mode == 'baseline' else self.changed(original, mode))
                    output.unlink(missing_ok=True)
                    proc = subprocess.run([sys.executable, '-I', '-B', str(executable)], capture_output=True, text=True)
                    self.assertEqual(proc.returncode, 1, proc.stderr)
                    self.assertFalse(proc.stderr)
                    result = json.loads(output.read_bytes())
                    self.assertFalse(result['pass'])
                    self.assertEqual(receipt_path.read_bytes(), pinned_receipt)
                    if mode == 'baseline':
                        self.assertTrue(result['named_checks']['holding_bucket_valid'])
                        self.assertIn('coordination.agent_registered', result['named_checks']['post_august_admitted'])
                        continue
                    failures = {f['error']: f for f in result['failures']}
                    self.assertEqual(result['named_checks']['post_august_admitted'], [])
                    self.assertFalse(result['named_checks']['holding_bucket_valid'])
                    self.assertIsNone(result['input_pins']['post_august_admission_receipt_sha256'])
                    self.assertEqual(failures['post_august_admission_incomplete']['issues'],
                                     ['post-August amendment receipt invalid: ' + self.ERROR])
                    self.assertEqual(failures['holding_bucket_invalid']['issues'],
                                     ['holding authority/receipt invalid: ' + self.ERROR])

    def fixture(self, kind):
        c = kind(); c.setUp(); self.addCleanup(c.doCleanups)
        if kind is holding.PostAugustAdmissionTests:
            for et in c.STEP: (c.record_dir / (et + '.json')).unlink()
        # Hash a scratch copy of the executing module, never edit a checkout.
        executable = c.root / VALIDATOR; executable.parent.mkdir(parents=True, exist_ok=True)
        executable.write_bytes(Path(c.v.__file__).read_bytes()); c.v.__file__ = str(executable)
        return c, executable

    @staticmethod
    def changed(raw, mode):
        if mode == 'one-byte':
            pos = raw.index(b'#'); changed = b'?' if raw[pos + 1:pos + 2] != b'?' else b'!'
            return raw[:pos + 1] + changed + raw[pos + 2:]
        if mode == 'comment': return raw + b'\r\n# C5 executable-only negative\r\n'
        if mode == 'crlf': return raw + b'\r\n'
        return raw + b'\r\n# additional appended bytes: 0123456789\r\n'

    def test_live_executable_mutations_reject_legacy_admission_and_holding(self):
        for kind in [holding.PostAugustAdmissionTests, holding.HoldingBucketTests]:
            for mode in ['one-byte', 'comment', 'crlf', 'appended-bytes']:
                with self.subTest(kind=kind.__name__, mode=mode):
                    c, executable = self.fixture(kind)
                    before = c.check()
                    self.assertEqual(before[0], set(c.POST)) if kind is holding.PostAugustAdmissionTests else self.assertEqual(before[2], [])
                    receipt = (c.root / c.v.MULTI_FAMILY_RECEIPT).read_bytes()
                    original = executable.read_bytes(); executable.write_bytes(self.changed(original, mode))
                    self.assertNotEqual(c.v.sha256_file(executable), json.loads(receipt)['validator_after_sha256'])
                    self.assertEqual((c.root / c.v.MULTI_FAMILY_RECEIPT).read_bytes(), receipt)
                    self.assertEqual(c.v.post_august_validator_pin(), c.v.third_change_validator_pin())  # a broken DL-412 link presents what the later links present (the live hash when they break too)
                    if kind is holding.PostAugustAdmissionTests:
                        self.assertEqual(c.check(), (set(), ['post-August amendment receipt invalid: ' + self.ERROR], None))
                    else:
                        self.assertEqual(c.check()[2], ['holding authority/receipt invalid: ' + self.ERROR])
                    # No cached observer may survive a restore or subsequent mutation.
                    executable.write_bytes(original); self.assertEqual(c.check(), before)
                    executable.write_bytes(self.changed(original, mode))
                    with self.assertRaisesRegex(ValueError, self.ERROR): c.v.post_august_receipt_state()

    def test_forged_byte_links_reject_without_other_receipt_faults(self):
        for key in ['validator_before_sha256', 'validator_after_sha256']:
            for value in [None, False, 0, [], {}, '0' * 64]:
                with self.subTest(key=key, value=value):
                    c, executable = self.fixture(holding.PostAugustAdmissionTests)
                    self.assertEqual(c.check()[0], set(c.POST))
                    path = c.root / c.v.MULTI_FAMILY_RECEIPT; good = json.loads(path.read_bytes())
                    forged = copy.deepcopy(good); forged[key] = value
                    self.assertEqual([k for k in good if good[k] != forged[k]], [key])
                    path.write_text(json.dumps(forged))
                    pin_dl412_fixture(c.root)
                    self.assertEqual(c.v.post_august_validator_pin(), c.v.third_change_validator_pin())  # a broken DL-412 link presents what the later links present (the live hash when they break too)
                    self.assertEqual(c.check(), (set(), ['post-August amendment receipt invalid: ' + self.ERROR], None))

    def test_missing_unreadable_and_nonobject_receipt_fail_with_the_old_message(self):
        for raw in [None, b'{', b'null', b'false', b'[]', b'0', b'"false"']:
            with self.subTest(raw=raw):
                c, executable = self.fixture(holding.PostAugustAdmissionTests)
                path = c.root / c.v.MULTI_FAMILY_RECEIPT
                if raw is None: path.unlink()
                else: path.write_bytes(raw)
                if raw is not None: pin_dl412_fixture(c.root)
                self.assertEqual(c.check(), (set(), ['post-August amendment receipt invalid: ' + self.ERROR], None))

    def test_unrelated_receipt_semantics_do_not_reach_legacy_predicates(self):
        for key, value in [('schema_id', 'forged'), ('authority_ref', 'missing'),
                           ('authority_section_sha256', '0' * 64), ('lander_task', None),
                           ('prior_receipt', None), ('seal_authorized', True)]:
            with self.subTest(key=key):
                c, executable = self.fixture(holding.PostAugustAdmissionTests); before = c.check()
                path = c.root / c.v.MULTI_FAMILY_RECEIPT; receipt = json.loads(path.read_bytes())
                receipt[key] = value; path.write_text(json.dumps(receipt))
                pin_dl412_fixture(c.root)
                self.assertEqual(c.check(), before)


    def test_spec_lock_anchor_missing_wrong_duplicate_or_elsewhere_fails_closed(self):
        for mode in ['missing-file', 'missing-entry', 'wrong-hash', 'duplicate', 'elsewhere',
                     'uppercase-hash', 'trailing-LF-path', 'array-hash', 'null-files']:
            with self.subTest(mode=mode):
                c, executable = self.fixture(holding.PostAugustAdmissionTests)
                self.assertEqual(c.check()[0], set(c.POST))
                lock = c.root / 'Plans/Spec_Lock.json'
                obj = json.loads(lock.read_bytes()); entries = obj['canonical_ssot_hashes']['files']
                if mode == 'missing-file': lock.unlink()
                else:
                    if mode == 'missing-entry': entries.clear()
                    elif mode == 'wrong-hash': entries[0]['sha256'] = '0' * 64
                    elif mode == 'duplicate': entries.append(copy.deepcopy(entries[0]))
                    elif mode == 'elsewhere': entries[0]['path'] = 'reports/elsewhere.json'
                    elif mode == 'uppercase-hash': entries[0]['sha256'] = entries[0]['sha256'].upper()
                    elif mode == 'trailing-LF-path': entries[0]['path'] += '\n'
                    elif mode == 'array-hash': entries[0]['sha256'] = [entries[0]['sha256']]
                    else: obj['canonical_ssot_hashes']['files'] = None
                    lock.write_text(json.dumps(obj))
                self.assertEqual(c.v.post_august_validator_pin(), c.v.third_change_validator_pin())  # a broken DL-412 link presents what the later links present (the live hash when they break too)
                self.assertEqual(c.check(), (set(), ['post-August amendment receipt invalid: ' + self.ERROR], None))

    def test_changed_receipt_bytes_fail_against_the_unchanged_anchor(self):
        c, executable = self.fixture(holding.PostAugustAdmissionTests)
        self.assertEqual(c.check()[0], set(c.POST))
        path = c.root / c.v.MULTI_FAMILY_RECEIPT
        lock = c.root / 'Plans/Spec_Lock.json'; trusted = lock.read_bytes()
        receipt = json.loads(path.read_bytes()); receipt['notes'].append('unanchored byte edit')
        path.write_text(json.dumps(receipt))
        self.assertEqual(lock.read_bytes(), trusted)
        self.assertEqual(c.v.post_august_validator_pin(), c.v.third_change_validator_pin())  # a broken DL-412 link presents what the later links present (the live hash when they break too)
        self.assertEqual(c.check(), (set(), ['post-August amendment receipt invalid: ' + self.ERROR], None))

    def test_actual_cli_combined_forged_receipts_and_altered_bytes_fail_closed(self):
        import ast
        spec = importlib.util.spec_from_file_location('cli_forgery_source', REPO / VALIDATOR)
        v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
        tree = ast.parse((REPO / VALIDATOR).read_bytes())
        required = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == 'required_paths' for t in n.targets))
        paths = {p.relative_to(REPO) for p in eval(compile(ast.Expression(required), 'inputs', 'eval'), vars(v)).values()}
        paths.update([VALIDATOR, Path('Plans/Decision_Log.md'), Path(v.HOLDING_RECEIPT),
                      Path(v.POST_AUGUST_RECEIPT), Path(v.MULTI_FAMILY_RECEIPT),
                      AUDIT / 'closed-world-census/admission/CENSUS_ADMISSION_RULE_V2.json'])
        for record in (REPO / v.POST_AUGUST_RECORD_DIR).glob('*.json'):
            paths.add(record.relative_to(REPO))
            paths.add(Path(json.loads(record.read_bytes())['depth_assessment']['path']))
        with tempfile.TemporaryDirectory(dir=os.environ.get('PM_TEST_EVIDENCE_DIR')) as folder:
            root = Path(folder)
            copy_inputs(paths, root)
            pin_dl412_fixture(root)
            executable = root / VALIDATOR; pristine = executable.read_bytes()
            path = root / v.MULTI_FAMILY_RECEIPT; baseline = path.read_bytes()
            lock = root / 'Plans/Spec_Lock.json'; trusted = lock.read_bytes()
            retained = [root / v.POST_AUGUST_RECEIPT, *(root / v.POST_AUGUST_RECORD_DIR).glob('*.json')]
            saved = {p: p.read_bytes() for p in retained}
            output = executable.parent / 'receipts/event_authority_validator_receipt.json'
            for mode in ['baseline', 'two-field', 'forged-full', 'repinned-full', 'restore']:
                with self.subTest(mode=mode):
                    altered = mode not in ['baseline', 'restore']
                    raw = pristine + (b'\r\n# cycle6 executable-byte integrity negative\r\n' if altered else b'')
                    executable.write_bytes(raw)
                    receipt = json.loads(baseline)
                    if mode == 'two-field':
                        receipt = {'validator_before_sha256': receipt['validator_before_sha256'],
                                   'validator_after_sha256': hashlib.sha256(raw).hexdigest()}
                    elif altered:
                        receipt['validator_after_sha256'] = hashlib.sha256(raw).hexdigest()
                        if mode == 'forged-full':
                            receipt.update(schema_id='forged', authority_ref='forged', author_task='forged', prior_receipt={})
                    path.write_bytes(baseline if not altered else json.dumps(receipt).encode())
                    self.assertEqual(lock.read_bytes(), trusted)
                    proc = subprocess.run([sys.executable, '-I', '-B', str(executable)], capture_output=True, text=True)
                    self.assertEqual(proc.returncode, 1, proc.stderr); self.assertFalse(proc.stderr)
                    result = json.loads(output.read_bytes())
                    self.assertFalse(result['pass'])
                    self.assertEqual(saved, {p: p.read_bytes() for p in retained})
                    if not altered:
                        self.assertIn('coordination.agent_registered', result['named_checks']['post_august_admitted'])
                        self.assertTrue(result['named_checks']['holding_bucket_valid'])
                        continue
                    self.assertEqual(result['named_checks']['post_august_admitted'], [])
                    self.assertFalse(result['named_checks']['holding_bucket_valid'])
                    self.assertIsNone(result['input_pins']['post_august_admission_receipt_sha256'])
                    failures = {f['error']: f for f in result['failures']}
                    self.assertEqual(failures['post_august_admission_incomplete']['issues'],
                                     ['post-August amendment receipt invalid: ' + self.ERROR])
                    self.assertEqual(failures['holding_bucket_invalid']['issues'],
                                     ['holding authority/receipt invalid: ' + self.ERROR])



    def test_actual_cli_strict_bridge_json_inputs_fail_closed(self):
        """The bridge rejects ambiguous/non-JSON bytes even with an exact raw-byte anchor."""
        import ast
        spec = importlib.util.spec_from_file_location('strict_cli_source', REPO / VALIDATOR)
        v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
        tree = ast.parse((REPO / VALIDATOR).read_bytes())
        required = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == 'required_paths' for t in n.targets))
        paths = {p.relative_to(REPO) for p in eval(compile(ast.Expression(required), 'inputs', 'eval'), vars(v)).values()}
        paths.update([VALIDATOR, Path('Plans/Decision_Log.md'), Path(v.HOLDING_RECEIPT),
                      Path(v.POST_AUGUST_RECEIPT), Path(v.MULTI_FAMILY_RECEIPT),
                      AUDIT / 'closed-world-census/admission/CENSUS_ADMISSION_RULE_V2.json'])
        for record in (REPO / v.POST_AUGUST_RECORD_DIR).glob('*.json'):
            paths.add(record.relative_to(REPO))
            paths.add(Path(json.loads(record.read_bytes())['depth_assessment']['path']))
        with tempfile.TemporaryDirectory(dir=os.environ.get('PM_TEST_EVIDENCE_DIR')) as folder:
            root = Path(folder)
            copy_inputs(paths, root)
            executable = root / VALIDATOR
            receipt = root / v.MULTI_FAMILY_RECEIPT
            baseline_receipt = receipt.read_bytes()
            pin_dl412_fixture(root)
            lock = root / 'Plans/Spec_Lock.json'; baseline_lock = lock.read_bytes()
            output = executable.parent / 'receipts/event_authority_validator_receipt.json'
            saved = {root / rel: (root / rel).read_bytes() for rel in paths if rel != Path(v.MULTI_FAMILY_RECEIPT)}
            controls = []
            for target, baseline in [('lock', baseline_lock), ('receipt', baseline_receipt)]:
                text = baseline.decode('utf-8').rstrip()
                variants = [('duplicate-root', text[:-1] + ',"extra":1,"extra":2}'),
                            ('duplicate-deep', text[:-1] + ',"extra":{"items":[{"k":1,"k":2}]}}')]
                if target == 'lock':
                    obj = json.loads(baseline); ssot = json.dumps(obj['canonical_ssot_hashes'])
                    entry = obj['canonical_ssot_hashes']['files'][0]; encoded = json.dumps(entry)
                    variants += [('duplicate-canonical-ssot', '{"canonical_ssot_hashes":null,"canonical_ssot_hashes":' + ssot + '}'),
                                 ('duplicate-files', '{"canonical_ssot_hashes":{"files":[' + encoded + ',' + encoded + '],"files":[' + encoded + ']}}')]
                    for field in ['path', 'sha256']:
                        duplicate_entry = encoded[:-1] + ',' + json.dumps(field) + ':' + json.dumps(entry[field]) + '}'
                        variants.append(('duplicate-entry-' + field, '{"canonical_ssot_hashes":{"files":[' + duplicate_entry + ']}}'))
                else:
                    obj = json.loads(baseline)
                    for field in ['validator_before_sha256', 'validator_after_sha256']:
                        variants.append(('duplicate-' + field, text[:-1] + ',' + json.dumps(field) + ':' + json.dumps(obj[field]) + '}'))
                for token in ['NaN', 'Infinity', '-Infinity']:
                    for value in [token, '{"nested":' + token + '}', '[{"nested":' + token + '}]']:
                        variants.append(('constant-' + value, text[:-1] + ',"extra":' + value + '}'))
                variants += [('BOM', b'\xef\xbb\xbf' + baseline), ('garbage', text + ' trailing'),
                             ('second-root', text + '{}'), ('invalid-utf8', baseline + b'\xff'),
                             ('broken', '{')]
                variants += [('root-' + raw, raw) for raw in ['null', '[]', 'false', '0', '1.0', '"false"']]
                controls += [(target + '-' + name, target, raw, False) for name, raw in variants]
            controls.insert(0, ('baseline', 'lock', baseline_lock, True))
            controls.append(('restore', 'lock', baseline_lock, True))
            for name, target, raw, success in controls:
                with self.subTest(case=name):
                    receipt.write_bytes(baseline_receipt); lock.write_bytes(baseline_lock)
                    data = raw.encode('utf-8') if isinstance(raw, str) else raw
                    if target == 'receipt':
                        receipt.write_bytes(data)
                        pin_dl412_fixture(root)  # observes the exact malformed bytes, avoiding a stale-anchor defect
                    else:
                        lock.write_bytes(data)
                    observed_receipt, observed_lock = receipt.read_bytes(), lock.read_bytes()
                    output.unlink(missing_ok=True)
                    proc = subprocess.run([sys.executable, '-I', '-B', str(executable)], capture_output=True, text=True)
                    self.assertEqual(proc.returncode, 1, proc.stderr); self.assertFalse(proc.stderr)
                    result = json.loads(output.read_bytes())
                    self.assertEqual(saved, {p: p.read_bytes() for p in saved})
                    self.assertEqual(receipt.read_bytes(), observed_receipt); self.assertEqual(lock.read_bytes(), observed_lock)
                    self.assertEqual(result['named_checks']['holding_bucket_valid'], success)
                    if success:
                        self.assertIn('coordination.agent_registered', result['named_checks']['post_august_admitted'])
                    else:
                        self.assertEqual(result['named_checks']['post_august_admitted'], [])
                    if not success:
                        self.assertIsNone(result['input_pins']['post_august_admission_receipt_sha256'])
                        failures = {f['error']: f for f in result['failures']}
                        self.assertEqual(failures['post_august_admission_incomplete']['issues'],
                                         ['post-August amendment receipt invalid: ' + self.ERROR])
                        self.assertEqual(failures['holding_bucket_invalid']['issues'],
                                         ['holding authority/receipt invalid: ' + self.ERROR])


if __name__ == "__main__":
    unittest.main()
