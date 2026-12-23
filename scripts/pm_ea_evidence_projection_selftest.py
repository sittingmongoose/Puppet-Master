"""Real Markdown subject controls for the admission evidence writer (T265)."""

import contextlib
import copy
import importlib.util
import io
import json
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
ASSESSMENTS = ROOT / 'reports/event-authority-20261116/admission-merge-2'
SPEC = importlib.util.spec_from_file_location('admission_writer', ROOT / 'scripts/pm-ea-admission-writer.py')
WRITER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WRITER)


def citations(folder, event, criterion):
    doc = json.loads((ASSESSMENTS / folder / (event + '.json')).read_text())
    return [item for item in doc['rows'][0]['cells'][criterion]['evidence'] if item['path'].endswith('.md')]


class MarkdownSubjectTests(unittest.TestCase):
    def assert_own_subject(self, item, event, criterion):
        result = WRITER.refresh_evidence(item, event_type=event, criterion=criterion)
        self.assertEqual(result['unit'], item['unit'])
        self.assertEqual(result['line_start'], item['line_start'])

    def assert_wrong_subject(self, item, event, criterion):
        with self.assertRaisesRegex(WRITER.Gap, r'Markdown.*subject'):
            WRITER.refresh_evidence(item, event_type=event, criterion=criterion)

    def test_wizard_custody_heading_names_its_own_event(self):
        cases = {
            'producer': 2, 'redaction_custody': 2, 'consumers_checkpoints': 2, 'compatibility_withdrawal': 1,
        }
        for criterion, count in cases.items():
            items = [item for item in citations('depth', 'wizard.opened', criterion)
                     if item['unit'] == 'heading:Wizard Opened Original Custody']
            self.assertEqual(len(items), count)
            for item in items:
                with self.subTest(criterion=criterion, quote=item['quote'][:50]):
                    self.assert_own_subject(item, 'wizard.opened', criterion)
                    self.assert_wrong_subject(item, 'wizard.deferred_payload.loaded', criterion)

    def test_ds15_oracle_labels_cannot_borrow_another_family_unit(self):
        criterion = 'positive_negative_oracles'
        sibling, *_ = citations('depth', 'browser.context_captured', criterion)
        families = ('browser.context_share_revoked', 'browser.context_shared', 'catalog.update.started',
                    'catalog.update.completed', 'catalog.remove.started', 'catalog.remove.completed',
                    'tool.custom_headless.skipped')
        for event in families:
            with self.subTest(event=event):
                selected, *_ = citations('depth', event, criterion)
                self.assert_own_subject(selected, event, criterion)
                self.assert_wrong_subject(sibling, event, criterion)

    def test_ds15_oracle_label_requires_family_specific_proof_in_its_owner(self):
        event = 'catalog.update.completed'
        criterion = 'positive_negative_oracles'
        item, *_ = citations('depth', event, criterion)
        text = WRITER.file_text(item['path'])
        lines = text.splitlines(keepends=True)
        line = item['line_start'] - 1
        self.assertIn(event, lines[line])
        lines[line] = lines[line].replace(event, 'catalog.update.started')
        file_text = WRITER.file_text

        def replaced_line(path):
            return ''.join(lines) if path == item['path'] else file_text(path)

        with patch.object(WRITER, 'file_text', side_effect=replaced_line):
            self.assert_wrong_subject(item, event, criterion)

    def test_memory_retention_binds_the_assignment_inside_each_shared_unit(self):
        criterion = 'retention'
        for action, unit in (('completed', 'SP-636'), ('started', 'SP-637')):
            prune = f'memory.prune_archive.{action}'
            sweep = f'memory.verification_sweep.{action}'
            prune_items = [item for item in citations('depth', prune, criterion) if item['unit'] == unit]
            sweep_items = [item for item in citations('depth', sweep, criterion) if item['unit'] == unit]
            for event, items, sibling in ((prune, prune_items, sweep), (sweep, sweep_items, prune)):
                self.assertTrue(items)
                for item in items:
                    with self.subTest(event=event, line=item['line_start']):
                        self.assert_own_subject(item, event, criterion)
                    with self.subTest(event=sibling, sibling_line=item['line_start']):
                        self.assert_wrong_subject(item, sibling, criterion)

            # The policy phrase occurs in both paragraphs. The located line
            # must still belong to the cited family.
            shared_quote = 'Its event history selects RP-OPERATIONAL-2555D@1.0.0'
            for event, item, sibling in ((prune, prune_items[0], sweep), (sweep, sweep_items[0], prune)):
                self.assertIn(shared_quote, item['quote'])
                excerpt = dict(item, quote=shared_quote)
                with self.subTest(event=event, shared_quote=True):
                    self.assert_own_subject(excerpt, event, criterion)
                    self.assert_wrong_subject(excerpt, sibling, criterion)

    def test_goal_revision_custody_rejects_other_family_owners(self):
        criterion = 'redaction_custody'
        for event in ('goal.blocked', 'goal.completed'):
            with self.subTest(event=event):
                wrong, = citations('revisions', event, criterion)
                self.assertEqual(wrong['unit'], 'SP-271')
                self.assert_wrong_subject(wrong, event, criterion)
        for event, sibling in (('goal_run.blocked', 'goal_run.stopped'), ('goal_run.stopped', 'goal_run.blocked')):
            with self.subTest(event=event):
                selected = citations('revisions', event, criterion)[1]
                self.assert_own_subject(selected, event, criterion)
                self.assert_wrong_subject(selected, sibling, criterion)

    def test_goal_semantic_owner_accepts_its_row_and_explicit_routing_note(self):
        event = 'goal_run.certified'
        grade = ASSESSMENTS.parent.parent / 'event-authority-20261105/DG-OWN-C3-W5-part3-self-grade.json'
        row = json.loads(grade.read_text())['rows'][0]
        self.assertEqual(row['event_type'], event)
        for index in (2, 3):
            item = row['cells']['owner_doc']['evidence'][index]
            with self.subTest(index=index):
                result = WRITER.refresh_evidence(item, event_type=event, criterion='owner_doc')
                self.assertEqual(result['quote'], item['quote'])
                self.assertEqual(result['unit'], item['unit'])
                text = (ROOT / item['path']).read_text().splitlines()
                self.assertIn(item['quote'], '\n'.join(text[result['line_start'] - 1:result['line_end']]))
        routing_note = row['cells']['owner_doc']['evidence'][3]
        self.assert_wrong_subject(routing_note, event, 'positive_negative_oracles')
        self.assert_wrong_subject(routing_note, 'goal_run.stopped', 'owner_doc')
        sibling_clause = dict(routing_note, quote='the `goal_run.started` and `goal_run.cancelled` rows name theirs')
        self.assert_wrong_subject(sibling_clause, event, 'owner_doc')

        read_text = WRITER.file_text
        registry = json.loads(read_text(WRITER.REGISTRY))
        family = next(row for row in registry['families'] if row['event_type'] == event)
        family['semantic_owner_doc'] = 'Plans/Goal_Runtime_System.md#GRS-084'
        with patch.object(WRITER, 'file_text', side_effect=lambda path: (
                json.dumps(registry) if path == WRITER.REGISTRY else read_text(path))):
            self.assert_wrong_subject(routing_note, event, 'owner_doc')

    def test_goal_historical_owner_accepts_its_section_heading(self):
        event = 'goal_run.replanned'
        grade = ROOT / 'reports/event-authority-20261104/DG-self-grade.json'
        row = json.loads(grade.read_text())['rows'][3]
        self.assertEqual(row['event_type'], event)
        item = row['cells']['owner_doc']['evidence'][2]
        result = WRITER.refresh_evidence(item, event_type=event, criterion='owner_doc')
        self.assertEqual(result['quote'], item['quote'])
        self.assertEqual(result['unit'], item['unit'])
        self.assert_wrong_subject(item, event, 'positive_negative_oracles')

    def test_goal_shared_heading_binds_the_exact_oracle_table_row(self):
        criterion = 'positive_negative_oracles'
        stopped, = citations('revisions', 'goal_run.stopped', criterion)
        self.assert_own_subject(stopped, 'goal_run.stopped', criterion)
        self.assert_wrong_subject(stopped, 'goal_run.blocked', criterion)


class MovedAssessmentTests(unittest.TestCase):
    event = 'approval.denied'
    folder = 'reports/event-authority-20261116/admission-merge-2'
    former = f'{folder}/depth/{event}.json'
    current = f'{folder}/revisions/{event}.json'
    former_sha, current_sha = 'a' * 64, 'b' * 64

    def setUp(self):
        self.assessment = WRITER.load(self.current)
        self.row = self.citing(self.former)

    def citing(self, path):
        old_cell = {'status': 'PASS', 'citation': 'Plans/former.md:1', 'note': 'former'}
        return {
            'event_type': self.event, 'bucket': 'kept', 'disposition': 'KEEP_REGISTERED',
            'disposition_rationale': f'Owner text. Assessment {path} (sha256 {self.former_sha}); tail.',
            'evidence': {field: dict(old_cell) for field in WRITER.EVIDENCE_FIELDS},
            'owner_veto': 'kept', 'quality_notes': ['kept'], 'cohort_pins': {'kept': True},
        }

    def project(self, row, moved_by='DL-2627', path=None):
        return WRITER.project_disposition(row, self.assessment, path or self.current, self.current_sha, moved_by)

    def test_row_follows_its_moved_assessment_and_nothing_else_changes(self):
        before = copy.deepcopy(self.row)
        result = self.project(self.row)
        self.assertEqual(self.row, before)
        self.assertEqual(list(result), list(before))
        self.assertEqual({key for key in before if result[key] != before[key]},
                         {'disposition_rationale', 'evidence', 'quality_notes'})
        self.assertEqual(WRITER.cited_assessment(result), (self.current, self.current_sha))
        self.assertTrue(result['disposition_rationale'].startswith(
            f'Owner text. Assessment {self.current} (sha256 {self.current_sha}); tail. Evidence maintenance (DL-2627)'))
        self.assertNotIn('MERGE2-FIX2', result['disposition_rationale'])
        cells = self.assessment['rows'][0]['cells']
        self.assertEqual(result['evidence'], {field: WRITER.ledger_cell(cells[field], self.event)
                                              for field in WRITER.EVIDENCE_FIELDS})
        self.assertEqual(result['quality_notes'][:-1], ['kept'])
        for part in ('DL-2627', self.former, self.former_sha):
            self.assertIn(part, result['quality_notes'][-1])

    def test_move_and_decision_need_each_other(self):
        with self.assertRaisesRegex(WRITER.Gap, 'only with the decision'):
            self.project(self.row, moved_by=None)
        with self.assertRaisesRegex(WRITER.Gap, 'only with the decision'):
            self.project(self.citing(self.current))

    def tree_row(self, event=None):
        event = event or self.event
        row = json.loads((WRITER.REPO / WRITER.LEDGER_ROWS / ('ROW_' + event + '.json')).read_text())
        current, digest = WRITER.cited_assessment(row)
        former = f'{self.folder}/depth/{event}.json'
        back = copy.deepcopy(row)
        back['disposition_rationale'] = row['disposition_rationale'].replace(
            f'{current} (sha256 {digest})', f'{former} (sha256 {WRITER.sha256_file(WRITER.REPO / former)})')
        return back

    def follow(self, entries, check=False):
        output, writes = io.StringIO(), []
        with (patch.object(WRITER, 'merge2_dispositions', return_value=entries),
              patch.object(WRITER, 'write_dispositions', side_effect=lambda lines, updates: writes.append(updates)),
              patch.object(WRITER, 'write_text', side_effect=lambda path, text: writes.append((path, text))),
              contextlib.redirect_stdout(output)):
            code = WRITER.follow_moved_assessments(Namespace(report_dir=self.folder, check=check, out=None))
        return code, json.loads(output.getvalue()), writes

    def test_follow_refuses_a_record_the_frozen_check_refuses_and_writes_nothing(self):
        row = self.tree_row()
        record = WRITER.admission_record(self.event)
        for decision_ref, problems in (
                ('', ['decision_ref']),
                ('Plans/Decision_Log.md#DL-2600', ['decision_section_sha256', 'decision_ref_not_for_family']),
                ('Plans/Decision_Log.md#DL-999999', ['decision_ref']),
                ('Plans/Other.md#DL-2627', ['decision_ref'])):
            with self.subTest(decision_ref=decision_ref):
                code, result, writes = self.follow([(0, 'mirror', row, dict(record, decision_ref=decision_ref))])
                self.assertEqual(code, 1)
                self.assertEqual(result['status'], 'fail')
                self.assertEqual(result['errors'], [{'event_type': self.event, 'problems': problems}])
                self.assertEqual(writes, [])

    def test_follow_moves_each_real_row_with_its_decision_and_check_passes_afterwards(self):
        lines = (WRITER.REPO / WRITER.LEDGER).read_text().splitlines()
        for event in ('approval.denied', 'approval.granted', 'approval.requested',
                      'chat.thread_worktree_unbound', 'tool.denied', 'tool.invoked'):
            with self.subTest(event=event):
                row, record = self.tree_row(event), WRITER.admission_record(event)
                current = record['depth_assessment']['path']
                index = next(i for i, line in enumerate(lines) if json.loads(line)['event_type'] == event)
                check_code, check_result, check_writes = self.follow([(index, 'mirror', row, record)], check=True)
                self.assertEqual(check_code, 1)
                self.assertIn('disposition_cites_a_former_assessment', check_result['errors'][0]['problems'])
                self.assertEqual(check_writes, [])
                code, result, writes = self.follow([(index, 'mirror', row, record)])
                self.assertEqual(code, 0, result)
                self.assertEqual(result['moved'], [{'line': index + 1, 'event_type': event,
                                                    'from': f'{self.folder}/depth/{event}.json', 'to': current}])
                self.assertEqual(result['errors'], [])
                self.assertEqual(len(writes), 2)
                updated = writes[0][0][2]
                self.assertEqual(writes[1][0], WRITER.S6_SUMMARY)
                self.assertEqual(WRITER.cited_assessment(updated), (current, WRITER.sha256_file(WRITER.REPO / current)))
                self.assertEqual(WRITER.disposition_problems(updated, current), [])
                after_code, after_result, after_writes = self.follow([(index, 'mirror', updated, record)], check=True)
                self.assertEqual(after_code, 0)
                self.assertEqual(after_result, {'status': 'pass', 'moved': [], 'errors': [], 'check_only': True})
                self.assertEqual(after_writes, [])

    def test_follow_writes_nothing_when_one_of_two_rows_is_refused(self):
        lines = (WRITER.REPO / WRITER.LEDGER).read_text().splitlines()
        entries = []
        for event, decision_ref in (('approval.granted', None), ('approval.denied', 'Plans/Decision_Log.md#DL-2600')):
            record = WRITER.admission_record(event)
            if decision_ref is not None:
                record = dict(record, decision_ref=decision_ref)
            index = next(i for i, line in enumerate(lines) if json.loads(line)['event_type'] == event)
            entries.append((index, 'mirror/' + event, self.tree_row(event), record))
        code, result, writes = self.follow(entries)
        self.assertEqual(code, 1)
        self.assertEqual(result['status'], 'fail')
        self.assertEqual([item['event_type'] for item in result['moved']], ['approval.granted', 'approval.denied'])
        self.assertEqual(result['errors'], [{'event_type': 'approval.denied',
                                             'problems': ['decision_section_sha256', 'decision_ref_not_for_family']}])
        self.assertEqual(writes, [])

    def test_move_keeps_every_guard(self):
        with self.assertRaisesRegex(WRITER.Gap, 'cannot change a disposition'):
            self.project(dict(self.row, disposition='KEEP_QUARANTINED'))
        second = self.row['disposition_rationale'] + f' Also {self.current} (sha256 {self.current_sha}).'
        with self.assertRaisesRegex(WRITER.Gap, 'exactly one current assessment pin'):
            self.project(dict(self.row, disposition_rationale=second))
        self.assessment['rows'][0]['cells']['producer']['status'] = 'PARTIAL'
        with self.assertRaisesRegex(WRITER.Gap, 'not twelve PASS cells'):
            self.project(self.row)

    def test_unmoved_row_refreshes_its_digest_without_a_new_note(self):
        result = self.project(self.citing(self.current), moved_by=None)
        self.assertEqual(WRITER.cited_assessment(result), (self.current, self.current_sha))
        self.assertEqual(result['quality_notes'], ['kept'])
        self.assertIn('MERGE2-FIX2', result['disposition_rationale'])


if __name__ == '__main__':
    unittest.main()
