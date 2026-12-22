import importlib
import site
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[1]
USER_SITE = site.getusersitepackages()
if USER_SITE and USER_SITE not in sys.path and Path(USER_SITE).is_dir():
    sys.path.append(USER_SITE)
sys.path.insert(0, str(REPO / "scripts"))

events = importlib.import_module("pm_dch_events")
guard_witnesses = importlib.import_module("pm_dch_guard_witnesses")
round5 = importlib.import_module("pm_dch_round5_oracles")

FAMILY = "bundle.selection_forward_blocked"
INVENTORY = "stale date-time inventory"
ORACLE_SURFACES = ("types", "resolve")
WITNESS_SURFACES = ("scope", "types", "resolve", "recipe", "checkpoint_direct")
ACCEPTED = {"input_types_valid": lambda *args: True,
            "resolve_body": lambda *args: {"accepted": True},
            "valid_scope_partition": lambda *args: True,
            "checkpoint_joins": lambda *args: True,
            "record_number_rule": lambda *args: "strict-v4",
            "retry_outcome": lambda *args: "original_result"}
REFUSED = {"input_types_valid": lambda *args: False,
           "resolve_body": lambda *args: None,
           "valid_scope_partition": lambda *args: False,
           "checkpoint_joins": lambda *args: False,
           "record_number_rule": lambda *args: None,
           "retry_outcome": lambda *args: "invalid_input_type"}


def real_subject(product):
    subject = SimpleNamespace(**vars(events))
    subject.SELECTED_FAMILY = FAMILY
    for name, result in product.items():
        setattr(subject, name, result)
    return subject


def names_with(cases, surfaces, expected):
    return {case.name for case in cases if case.surface in surfaces and case.expected == expected}


class CaseExpectations(unittest.TestCase):
    def judged(self, builders, label, names):
        seen = []

        def check(ok, name):
            seen.append((bool(ok), name))

        found = [(name, case) for name, case in builders[label]() if name.split(": ", 1)[1] in names]
        self.assertTrue(found, label)
        self.assertEqual(len(found), len(names), label)
        events.run_corpora([(label, lambda: found)], check, False, INVENTORY)
        self.assertEqual(len(seen), len(found), label)
        return seen

    def assert_verdicts(self, seen, expected):
        wrong = [name for ok, name in seen if ok != expected]
        self.assertEqual(len(wrong), 0, wrong[:5])

    def test_every_case_is_judged_by_its_expected_verdict(self):
        oracles = round5.cases(real_subject({}))
        witnesses = guard_witnesses.cases(real_subject({}))
        oracle_negatives = names_with(oracles, ORACLE_SURFACES, False)
        oracle_strings = names_with(oracles, ("retry",), "invalid_input_type")
        witness_negatives = names_with(witnesses, WITNESS_SURFACES, False)
        witness_strings = names_with(witnesses, ("retry",), "invalid_input_type")
        for selected in (oracle_negatives, oracle_strings, witness_negatives, witness_strings):
            self.assertTrue(selected)
        for product, expected in ((ACCEPTED, False), (REFUSED, True)):
            builders = dict(events.corpus_builders(real_subject(product), None))
            self.assert_verdicts(self.judged(builders, "round 5 oracles", oracle_negatives | oracle_strings), expected)
            self.assert_verdicts(self.judged(builders, "guard-table witnesses", witness_negatives | witness_strings),
                                 expected)


class ImportSwitches(unittest.TestCase):
    def test_the_module_imports_without_a_silencing_switch(self):
        marks = ("# no" + "qa", "# type" + ": ignore", "# pyl" + "int:", "# pyr" + "ight:", "# is" + "ort:")
        source = Path(__file__).read_text(encoding="utf-8")
        offenders = [number for number, line in enumerate(source.splitlines(), 1)
                     if any(mark in line for mark in marks)]
        self.assertEqual([], offenders)
        for module in (events, guard_witnesses, round5):
            self.assertTrue(module.__name__.startswith("pm_dch_"), module.__name__)
            self.assertTrue(Path(module.__file__).resolve().is_relative_to(REPO / "scripts"), module.__file__)


SUITES = (("scripts", "test_pm_dch_case_expectations.py"),
          ("scripts", "test_pm_dch_checkpoint_physical_first.py"),
          ("scripts", "test_pm_dch_events_inventory.py"),
          ("scripts", "test_pm_dch_git_refusal.py"),
          ("scripts", "test_pm_dch_stale_cases.py"),
          *(("tests", path.name) for path in sorted((REPO / "tests").glob("test_pm_ea_admission_*.py"))))
PROBE = ("import sys\n"
         "import unittest\n"
         "loader = unittest.TestLoader()\n"
         "suite = loader.discover(sys.argv[1], sys.argv[2], sys.argv[1])\n"
         "print(len(loader.errors))\n"
         "print(suite.countTestCases())\n")


def discovered(folder, pattern, isolated):
    argv = [sys.executable] + (["-I"] if isolated else []) + ["-B", "-c", PROBE, str(REPO / folder), pattern]
    done = subprocess.run(argv, capture_output=True, text=True, timeout=900)
    try:
        errors, count = (int(value) for value in done.stdout.split())
    except ValueError:
        errors, count = -1, -1
    return done.returncode, errors, count, done.stderr[-2000:]


class IsolatedInterpreterSuites(unittest.TestCase):
    def test_every_dch_and_ea_suite_loads_under_isolated_mode(self):
        for folder, name in SUITES:
            code, errors, count, stderr = discovered(folder, name, isolated=True)
            plain_code, plain_errors, plain_count, plain_stderr = discovered(folder, name, isolated=False)
            self.assertEqual((0, 0, plain_count), (code, errors, count),
                             (folder, name, stderr, plain_code, plain_errors, plain_count, plain_stderr))

    def test_an_isolated_discovery_run_reaches_a_test(self):
        argv = [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", str(REPO / "scripts"),
                "-t", str(REPO / "scripts"), "-p", "test_pm_dch_stale_cases.py", "-k",
                "test_each_case_is_run_or_named"]
        done = subprocess.run(argv, capture_output=True, text=True, timeout=900)
        self.assertEqual(0, done.returncode, done.stderr[-3000:])
        self.assertIn("Ran 1 test", done.stderr)


if __name__ == "__main__":
    unittest.main()
