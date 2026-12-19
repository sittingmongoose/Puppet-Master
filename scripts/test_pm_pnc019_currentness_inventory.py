#!/usr/bin/env python3
from __future__ import annotations
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
TOOL = HERE / "pm_pnc019_currentness.py"


def load():
    name = "pm_pnc019_currentness_inventory_under_test"
    spec = importlib.util.spec_from_file_location(name, TOOL)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def build_root(base):
    root = base / "repo"
    (root / "Plans").mkdir(parents=True)
    (root / "Plans/00-plans-index.md").write_text(
        "See Plans/alpha.jsonl and Plans/beta.json for the machine inputs.\n", encoding="utf-8")
    (root / "Plans/alpha.jsonl").write_text("{}\n", encoding="utf-8")
    (root / "Plans/beta.json").write_text("{}\n", encoding="utf-8")
    (root / "Plans/gamma.jsonl").write_text("{}\n", encoding="utf-8")
    (root / "Plans/event_family_registry.json").write_text(
        json.dumps({"families": [{"event_type": "a.b", "payload_schema_ref": {"path": "Plans/beta.json"}}]}),
        encoding="utf-8")
    return root


class SelectorJsonlAlternation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = build_root(Path(self.tmp.name).resolve())

    def derived(self, index_text):
        (self.root / "Plans/00-plans-index.md").write_text(index_text, encoding="utf-8")
        return self.tool.event_authority_machine_inputs_from_selector(self.root, b'{"sources": []}')

    def test_a_jsonl_named_by_the_index_is_required(self):
        self.assertIn("Plans/alpha.jsonl", self.derived(
            "See Plans/alpha.jsonl and Plans/beta.json for the machine inputs.\n"))

    def test_a_json_named_by_the_index_is_still_required(self):
        self.assertIn("Plans/beta.json", self.derived(
            "See Plans/alpha.jsonl and Plans/beta.json for the machine inputs.\n"))

    def test_a_jsonl_the_index_does_not_name_is_not_required(self):
        self.assertNotIn("Plans/gamma.jsonl", self.derived(
            "See Plans/alpha.jsonl and Plans/beta.json for the machine inputs.\n"))

    def test_a_jsonl_name_without_its_file_is_not_required(self):
        self.assertNotIn("Plans/delta.jsonl", self.derived(
            "See Plans/alpha.jsonl, Plans/beta.json and Plans/delta.jsonl.\n"))


class NonMarkdownCitationBinding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "repo"
        (self.root / "Plans").mkdir(parents=True)
        (self.root / "Plans/fixture_events.json").write_text(json.dumps(
            {"meta": {"owner": "unrelated"},
             "families": [{"event_type": "alpha.beta", "note": "the family row"}]}), encoding="utf-8")
        (self.root / "Plans/event_family_registry.json").write_text(json.dumps({"families": [
            {"event_type": "alpha.beta", "family_id": "FX-1", "source_refs": ["Plans/owners.json"]}]}),
            encoding="utf-8")
        (self.root / "Plans/owners.json").write_text(json.dumps({"owner": "unrelated"}), encoding="utf-8")

    def passes(self, item):
        cell = {"status": "PASS", "evidence": [item]}
        return self.tool._depth_cell_passes(
            self.root, cell, criterion="producer", event_type="alpha.beta", family_id="FX-1",
            citations=self.tool._DepthCitations(self.root))

    def test_the_cited_value_naming_the_family_passes(self):
        self.assertTrue(self.passes({"path": "Plans/fixture_events.json", "unit": "#/families/0"}))

    def test_a_file_naming_the_family_elsewhere_refuses(self):
        self.assertFalse(self.passes({"path": "Plans/fixture_events.json", "unit": "#/meta"}))

    def test_a_citation_without_a_pointer_refuses(self):
        self.assertFalse(self.passes({"path": "Plans/fixture_events.json"}))

    def test_an_unresolvable_pointer_refuses(self):
        self.assertFalse(self.passes({"path": "Plans/fixture_events.json", "unit": "#/families/9"}))

    def test_a_registered_owner_reference_passes(self):
        self.assertTrue(self.passes({"path": "Plans/owners.json"}))

    def test_a_registered_owner_reference_for_another_path_refuses(self):
        self.assertFalse(self.passes({"path": "Plans/fixture_events.json", "unit": "#/meta"}))


class SourceExclusionReading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "repo"
        self.keep = [
            "Plans/alpha.jsonl",
            "Plans/.plan_migration/pds/anchor_aliases.json",
            "Plans/.plan_migration/pds/original_hashes.json",
            "Plans/ledgers/v2/ledger_registry.json",
            "Plans/ledgers/v2/schemas/plan_unit.schema.json",
        ]
        self.drop = [
            "Plans/ledgers/v2/pldg-1/state/current.json",
            "Plans/ledgers/v2/pldg-1/records/design_atoms.jsonl",
        ]
        for relative in self.keep + self.drop:
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("{}\n", encoding="utf-8")
        (self.root / "Plans/00-plans-index.md").write_text(
            "Inputs: " + ", ".join(self.keep + self.drop) + ".\n", encoding="utf-8")
        (self.root / "Plans/event_family_registry.json").write_text(
            json.dumps({"families": []}), encoding="utf-8")
        selector = {"sources": [{"path": "Plans/ledgers/v2/ledger_registry.json"},
                                {"path": "Plans/ledgers/v2/schemas/plan_unit.schema.json"}]}
        path = self.root / self.tool.EA_HISTORICAL_INVENTORY_REL_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(selector), encoding="utf-8")

    def required(self):
        with mock.patch.object(self.tool, "event_authority_selector_pin_problem", lambda raw: None):
            return self.tool.event_authority_required_sources(self.root)

    def test_every_declared_exclusion_has_exactly_one_reading(self):
        declared = [row["pattern"] for row in self.tool.EA_SOURCE_EXCLUSIONS]
        self.assertEqual(sorted(declared), sorted(self.tool.EA_SOURCE_EXCLUSION_READINGS))
        self.assertEqual(len(declared), len(set(declared)))

    def test_a_declared_entry_without_a_reading_refuses(self):
        with mock.patch.object(self.tool, "EA_SOURCE_EXCLUSIONS",
                               list(self.tool.EA_SOURCE_EXCLUSIONS) + [{"pattern": "Plans/undeclared/**", "reason": "x"}]):
            with self.assertRaises(self.tool.ClosureInputError):
                self.tool.event_authority_excluded_inputs(self.root, ["Plans/alpha.jsonl"])

    def test_an_index_named_ledger_state_file_is_excluded(self):
        self.assertNotIn("Plans/ledgers/v2/pldg-1/state/current.json", self.required())

    def test_an_index_named_excluded_jsonl_is_excluded(self):
        self.assertNotIn("Plans/ledgers/v2/pldg-1/records/design_atoms.jsonl", self.required())

    def test_an_index_named_jsonl_outside_the_exclusions_is_required(self):
        self.assertIn("Plans/alpha.jsonl", self.required())

    def test_the_four_registered_exception_files_are_required(self):
        for relative in ("Plans/.plan_migration/pds/anchor_aliases.json",
                         "Plans/.plan_migration/pds/original_hashes.json",
                         "Plans/ledgers/v2/ledger_registry.json",
                         "Plans/ledgers/v2/schemas/plan_unit.schema.json"):
            self.assertIn(relative, self.required())

    def test_a_short_exception_set_refuses(self):
        path = self.root / self.tool.EA_HISTORICAL_INVENTORY_REL_PATH
        path.write_text(json.dumps({"sources": [{"path": "Plans/ledgers/v2/ledger_registry.json"}]}),
                        encoding="utf-8")
        with self.assertRaises(self.tool.ClosureInputError):
            self.required()


class BoundTreeFromCheckedCommit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "repo"
        (self.root / "audit").mkdir(parents=True)
        (self.root / "records").mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@t.t")
        self.git("config", "user.name", "t")
        self.write("audit/kept.md", b"kept\n")
        self.write("audit/receipts/ignored.md", b"ignored by prefix\n")
        self.write("audit/__pycache__/cached.txt", b"cached\n")
        self.write("audit/compiled.pyc", b"compiled\n")
        self.write("records/one.json", b"{}\n")
        self.git("add", "audit", "records")
        self.git("commit", "-qm", "trees")
        self.patches = [
            mock.patch.object(self.tool, "EA_CLOSURE_BOUND_TREES", ("audit", "records")),
            mock.patch.object(self.tool, "EA_CLOSURE_UNBOUND_PREFIXES", ("audit/receipts/",)),
            mock.patch.object(self.tool, "EA_CLOSURE_BOUND_FILES", ("declared/file.json",)),
        ]
        for patch in self.patches:
            patch.start()
            self.addCleanup(patch.stop)

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True, text=True)

    def write(self, relative, raw):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    def bound(self):
        return self.tool.closure_bound_input_paths(
            self.root, token_ledger_path="ledger/TOKEN_DISPOSITIONS.jsonl", depth_assessment_paths=["reports/depth.json"])

    def disk_walk(self):
        import os
        paths = set()
        for tree in ("audit", "records"):
            for dirpath, dirnames, filenames in os.walk(self.root / tree):
                dirnames[:] = sorted(name for name in dirnames if name != "__pycache__")
                for name in sorted(filenames):
                    if name.endswith(".pyc"):
                        continue
                    relative = (Path(dirpath) / name).relative_to(self.root).as_posix()
                    if any(relative.startswith(prefix) for prefix in ("audit/receipts/",)):
                        continue
                    paths.add(relative)
        return sorted(paths | {"declared/file.json", "ledger/TOKEN_DISPOSITIONS.jsonl", "reports/depth.json"})

    def test_a_tracked_file_in_the_bound_tree_is_bound(self):
        self.assertIn("audit/kept.md", self.bound())
        self.assertIn("records/one.json", self.bound())

    def test_an_untracked_file_in_the_bound_tree_is_not_bound(self):
        self.write("audit/untracked.md", b"untracked\n")
        self.assertNotIn("audit/untracked.md", self.bound())
        self.assertIn("audit/untracked.md", self.disk_walk())
        self.assertEqual(sorted(set(self.disk_walk()) - set(self.bound())), ["audit/untracked.md"])

    def test_a_staged_but_uncommitted_file_is_not_bound(self):
        self.write("audit/staged.md", b"staged\n")
        self.git("add", "audit/staged.md")
        self.assertNotIn("audit/staged.md", self.bound())

    def test_a_modified_tracked_file_is_still_bound(self):
        before = self.tool._sha_rel(self.root, "audit/kept.md")
        self.write("audit/kept.md", b"changed\n")
        self.assertIn("audit/kept.md", self.bound())
        self.assertNotEqual(self.tool._sha_rel(self.root, "audit/kept.md"), before)

    def test_the_pycache_and_pyc_filters_still_apply(self):
        self.assertNotIn("audit/__pycache__/cached.txt", self.bound())
        self.assertNotIn("audit/compiled.pyc", self.bound())

    def test_the_unbound_prefix_is_still_filtered(self):
        self.assertNotIn("audit/receipts/ignored.md", self.bound())

    def test_the_declared_files_and_the_callers_inputs_are_still_bound(self):
        bound = self.bound()
        for relative in ("declared/file.json", "ledger/TOKEN_DISPOSITIONS.jsonl", "reports/depth.json"):
            self.assertIn(relative, bound)

    def test_a_root_without_git_refuses(self):
        plain = Path(self.tmp.name).resolve() / "plain"
        (plain / "audit").mkdir(parents=True)
        (plain / "audit/x.md").write_bytes(b"x\n")
        with self.assertRaises(self.tool.ClosureInputError):
            self.tool.closure_bound_input_paths(plain, token_ledger_path="t.jsonl", depth_assessment_paths=[])


class FencedDeclarationExample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def declare(self, enclosure):
        return self.tool._DepthCitations.group_declaration(enclosure)

    def test_a_fenced_example_does_not_govern_the_enclosure(self):
        enclosure = (
            b"# Depth assessment\n\n"
            b"```text\n"
            b"for the exact 4 names in Plans/illustrative.json the depth is shown.\n"
            b"```\n\n"
            b"for the 51 Browser families of CV-2500..CV-2550 and SP-2500..SP-2550 the depth holds.\n"
        )
        declaration = self.declare(enclosure)
        self.assertEqual(declaration[0], "owner_ranges")
        self.assertEqual(declaration[1].groups(), (b"51", b"2500", b"2550", b"2500", b"2550"))

    def test_a_manifest_declaration_after_a_closed_fence_still_governs(self):
        enclosure = (
            b"# Depth assessment\n\n"
            b"~~~\n"
            b"for the 3 Browser families of CV-1..CV-3 and SP-1..SP-3 here is an example.\n"
            b"~~~\n\n"
            b"for the exact 6 names in Plans/manifest.json the depth holds.\n"
        )
        declaration = self.declare(enclosure)
        self.assertEqual(declaration[0], "manifest")
        self.assertEqual(declaration[1].groups(), (b"6", b"Plans/manifest.json"))

    def test_an_unclosed_fence_masks_to_the_end(self):
        enclosure = (
            b"# Depth assessment\n\n"
            b"```text\n"
            b"for the exact 6 names in Plans/manifest.json the depth holds.\n"
        )
        self.assertIsNone(self.declare(enclosure))

    def test_a_planunit_record_declaration_governs(self):
        enclosure = (
            b"# Depth assessment\n\n"
            b"```yaml\n"
            b"plan_unit_id: ATS-1221\n"
            b"canonical_text: 'for the exact 21 names in Plans/w3c_plan.json the depth holds.\n"
            b"```\n\n"
            b"The depth holds.\n"
        )
        declaration = self.declare(enclosure)
        self.assertEqual(declaration[0], "manifest")
        self.assertEqual(declaration[1].groups(), (b"21", b"Plans/w3c_plan.json"))

    def test_a_yaml_fence_without_a_plan_unit_id_stays_masked(self):
        enclosure = (
            b"# Depth assessment\n\n"
            b"```yaml\n"
            b"the exact 21 names in Plans/w3c_plan.json are an example.\n"
            b"```\n\n"
            b"The depth holds.\n"
        )
        self.assertIsNone(self.declare(enclosure))

    def test_a_longer_closing_fence_closes_the_region(self):
        enclosure = (
            b"# Depth assessment\n\n"
            b"````text\n"
            b"for the exact 6 names in Plans/manifest.json the depth holds.\n"
            b"```\n"
            b"`````\n\n"
            b"for the exact 2 names in Plans/real.json the depth holds.\n"
        )
        declaration = self.declare(enclosure)
        self.assertEqual(declaration[0], "manifest")
        self.assertEqual(declaration[1].groups(), (b"2", b"Plans/real.json"))


class WrappedExceptionClause(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def document(self, clause):
        return (
            b"# Depth\n\n"
            b"this is a depth matrix for exactly the 3 depth families: `a.b`, `c.d`, `e.f`.\n\n"
            b"## WU-1 - shared oracles of the depth families\n\n"
            b"```yaml\n"
            b"plan_unit_id: 'WU-1'\n"
            b"```\n\n"
            + clause +
            b"QUOTE-ANCHOR.\n"
        )

    def shared(self, clause):
        raw = self.document(clause)
        windows = self.tool._DepthPlanWindows(raw, True)
        lines = raw.split(b"\n")
        first = next(index for index, line in enumerate(lines, 1) if b"for every family" in line)
        last = next(index for index, line in enumerate(lines, 1) if b"QUOTE-ANCHOR." in line)
        contexts = list(windows.contexts(first, last, b"QUOTE-ANCHOR.", None, normalized=False))
        self.assertEqual(len(contexts), 1)
        return contexts[0].shared_members

    def test_a_clause_wrapped_across_lines_still_subtracts(self):
        clause = b"The oracle holds for every family\nexcept `a.b`, as recorded.\n"
        self.assertEqual(self.shared(clause), frozenset({b"c.d", b"e.f"}))

    def test_a_clause_that_does_not_start_its_line_still_subtracts(self):
        clause = b"The rule reads: for every family except `a.b`, as recorded.\n"
        self.assertEqual(self.shared(clause), frozenset({b"c.d", b"e.f"}))

    def test_a_line_leading_clause_still_subtracts(self):
        clause = b"for every family except `a.b`, as recorded.\n"
        self.assertEqual(self.shared(clause), frozenset({b"c.d", b"e.f"}))

    def test_an_exception_outside_the_scope_fails_closed(self):
        clause = b"The rule reads: for every family except `z.z`, as recorded.\n"
        self.assertEqual(self.shared(clause), frozenset())


class LegacyChildSectionName(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def document(self, preamble):
        return (
            b"# Depth\n\n"
            b"## Depth rule\n\n"
            + preamble +
            b"QUOTE-ANCHOR.\n\n"
            b"## ATS-1 - Depth rule\n\n"
            b"```yaml\n"
            b"plan_unit_id: 'ATS-1'\n"
            b"```\n"
        )

    def legacy(self, preamble):
        raw = self.document(preamble)
        windows = self.tool._DepthPlanWindows(raw, True)
        index = next(i for i, heading in enumerate(windows.headings)
                     if heading[2].strip() == b"Depth rule")
        return windows.legacy_section(index)

    def test_a_declaring_parent_does_not_take_the_child_name(self):
        preamble = b"for the exact 6 names in Plans/manifest.json the depth holds.\n\n"
        stop, enclosure, compiled = self.legacy(preamble)
        self.assertIsNone(compiled)
        self.assertIn(b"for the exact 6 names", enclosure)

    def test_a_parent_without_a_declaration_still_takes_the_child_name(self):
        preamble = b"The depth rule is described here.\n\n"
        stop, enclosure, compiled = self.legacy(preamble)
        self.assertEqual(compiled, b"ATS-1")


class OwnerReferenceFallback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve() / "repo"
        (self.root / "Plans").mkdir(parents=True)
        (self.root / "Plans/event_family_registry.json").write_text(json.dumps({"families": [{
            "event_type": "a.b",
            "family_id": "event-family-a-b",
            "source_refs": [
                "Plans/declared.schema.json#/$defs/thing",
                "Plans/bare.schema.json",
            ],
        }]}), encoding="utf-8")
        for name in ("declared", "bare", "other"):
            (self.root / f"Plans/{name}.schema.json").write_text(
                json.dumps({"$defs": {"thing": {"type": "object"}, "other": {"type": "string"}}}), encoding="utf-8")
        self.citations = self.tool._DepthCitations(self.root, None)

    def tearDown(self):
        self.tmp.cleanup()

    def passes(self, path, pointer=None, key="unit"):
        item = {"path": path}
        if pointer is not None:
            item[key] = pointer
        return self.citations.json_value_names_family(path, item, "a.b", (b"a.b",))

    def test_the_declared_pointer_reference_passes(self):
        self.assertTrue(self.passes("Plans/declared.schema.json", "#/$defs/thing"))

    def test_the_same_path_with_another_pointer_refuses(self):
        self.assertFalse(self.passes("Plans/declared.schema.json", "#/$defs/other"))

    def test_a_bare_reference_keeps_passing_a_pointer_citation(self):
        self.assertTrue(self.passes("Plans/bare.schema.json", "#/$defs/thing"))

    def test_a_pointer_reference_is_not_matched_by_its_bare_path(self):
        self.assertFalse(self.passes("Plans/declared.schema.json"))

    def test_a_bare_reference_without_a_pointer_still_passes(self):
        self.assertTrue(self.passes("Plans/bare.schema.json"))

    def test_a_bare_path_with_no_reference_refuses(self):
        self.assertFalse(self.passes("Plans/other.schema.json"))


class ProducerSourceParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load()
        spec = importlib.util.spec_from_file_location("producer_under_test", HERE / "pm-event-authority-currentness.py")
        cls.producer = importlib.util.module_from_spec(spec)
        sys.modules["producer_under_test"] = cls.producer
        spec.loader.exec_module(cls.producer)

    def required(self):
        return set(self.tool.event_authority_required_sources(self.producer.ROOT))

    def produced(self):
        return {path.relative_to(self.producer.ROOT).as_posix() for path in self.producer.source_paths()}

    def test_the_producer_and_the_closure_count_the_same_sources(self):
        self.assertEqual(self.produced(), self.required())

    def test_the_producer_machine_inputs_are_the_closure_machine_class(self):
        required = self.tool.event_authority_required_sources(self.producer.ROOT)
        self.assertEqual(
            self.producer.machine_paths(),
            {path for path, authority in required.items() if authority == self.tool.EA_MACHINE_INPUT_CLASS},
        )

    def test_a_new_unexcluded_machine_input_reaches_both_sets(self):
        new = "Plans/fixture_new_input.json"
        for module in (self.producer.ea_closure, self.tool):
            original = module.event_authority_machine_input_candidates
            self.addCleanup(setattr, module, "event_authority_machine_input_candidates", original)
            module.event_authority_machine_input_candidates = (
                lambda root, *, original=original, **kwargs: set(original(root, **kwargs)) | {new}
            )
        self.assertIn(new, self.producer.machine_paths())
        self.assertIn(new, self.tool.event_authority_required_sources(self.producer.ROOT))


if __name__ == "__main__":
    unittest.main(verbosity=2)
