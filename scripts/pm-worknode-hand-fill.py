import hashlib
import importlib.util
import json
import shutil
from pathlib import Path

HAND = Path("/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/hand")
SKELETON = HAND / "skeleton"
CRATE = "crates/puppet-master-core"
PACKAGE = "puppet-master-core"
LEAP_DAYS = ("1972-06-30, 1972-12-31, 1973-12-31, 1974-12-31, 1975-12-31, 1976-12-31, 1977-12-31, 1978-12-31, "
             "1979-12-31, 1981-06-30, 1982-06-30, 1983-06-30, 1985-06-30, 1987-12-31, 1989-12-31, 1990-12-31, "
             "1992-06-30, 1993-06-30, 1994-06-30, 1995-12-31, 1997-06-30, 1998-12-31, 2005-12-31, 2008-12-31, "
             "2012-06-30, 2015-06-30, 2016-12-31")
GATE = "cargo test --workspace --locked && cargo clippy --workspace --all-targets --locked -- -D warnings"
SETUP_MAIL = "pm-build-coord mail 2026-12-03 23:51Z (crate path, package and setup commit confirmed)"


def load(name):
    return json.loads((HAND / "fixtures" / name).read_text(encoding="utf-8"))


def fixture(name):
    path = HAND / "fixtures" / name
    return {"path": f"fixtures/{name}", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


COMPILE_SPEC = importlib.util.spec_from_file_location("pm_worknode_compile", Path(__file__).with_name("pm-worknode-compile.py"))
WORKNODE_COMPILE = importlib.util.module_from_spec(COMPILE_SPEC)
COMPILE_SPEC.loader.exec_module(WORKNODE_COMPILE)


def check(check_id, test_target, surface, inputs, expected, fails, fixtures, oracle="unit", loop="changes"):
    return {
        "check_id": check_id, "loop_kind": loop, "level": "unit", "surface": surface, "inputs": inputs,
        "expected_result": expected,
        "completion_command": f"cargo test -p {PACKAGE} --test {test_target} {check_id} -- --exact",
        "required_artifact": None, "oracle": oracle, "fails_on_base_because": fails, "fixtures": fixtures,
    }


COMMON_ASSUMPTIONS = [
    {"key": "default:crate-layout", "kind": "default_answer",
     "value": f"One Rust cargo workspace; the core library crate is package {PACKAGE} at {CRATE} (Rust name "
              "puppet_master_core), as the plans name it.",
     "source_ref": SETUP_MAIL},
    {"key": "default:std-only", "kind": "default_answer",
     "value": "Product code uses the Rust standard library only. Tests read the JSON fixtures with serde_json, which "
              f"the setup commit lists as {PACKAGE}'s only dev-dependency. Add no crate; Cargo.toml and Cargo.lock "
              "stay unchanged.",
     "source_ref": "WorkNode lead default for hand-made bottom-layer WorkNodes; " + SETUP_MAIL},
    {"key": "stub:module-files", "kind": "stub",
     "value": "The setup commit already declares every hand-made module (lib.rs: pub mod event_time; pub mod "
              "exact_json; pub mod events; events.rs: pub mod failure_class; pub mod run_node_backoff_started;) "
              "with empty files. This WorkNode fills its own files and never edits lib.rs or events.rs.",
     "source_ref": SETUP_MAIL},
    {"key": "reading:reference-is-oracle", "kind": "reading",
     "value": "Fixture outcomes come from the plan's own reference checker at the pinned plan head. Where the plan "
              "text leaves an order or spelling open, the reference decides. A fixture row the Rust code cannot "
              "match is a stop-and-report, never a fixture edit.",
     "source_ref": "CV-1101 (scripts/pm_event_datetime.py) and CV-1100 (scripts/pm_event_numbers.py and its corpus)"},
    {"key": "reading:bootstrap-build-ticket", "kind": "reading",
     "value": "This is a bootstrap build ticket under the budget plan Jared approved on Dec 3, 2026. It is not a "
              "PlanCompile WorkNodeRecord, never enters Executor intake, and changes no plan unit's "
              "create_worknodes flag.",
     "source_ref": "Budget plan section 3.2 (hand-made bottom-layer WorkNodes); PNC-022"},
]

CONTRACT_GAPS = [
    "Every plan unit carries node_compile_hint.create_worknodes=false and CV-512 lists 'No ... WorkNode' as a "
    "negative constraint; bootstrap build tickets rely on the budget plan's approval, not on PlanCompile.",
    "acceptance_criteria in the canonical worknode_request are plain strings, so items, checks and fixtures live "
    "in the envelope and are rendered into strings for the canonical check.",
]


def item_of(w, item_id):
    return next(item for item in w["acceptance_items"] if item["item_id"] == item_id)


def edit_item(w, item_id, field, old, new):
    item = item_of(w, item_id)
    if old not in item[field]:
        raise SystemExit(f"{item_id} {field} lacks required text")
    item[field] = item[field].replace(old, new, 1)


def edit_check(w, item_id, old, new):
    check_value = item_of(w, item_id)["check"]
    if old not in check_value["expected_result"]:
        raise SystemExit(f"{item_id} expected_result lacks required text")
    check_value["expected_result"] = check_value["expected_result"].replace(old, new, 1)


def add_broken_copy(w, item_id, text):
    check_value = item_of(w, item_id)["check"]
    reason = check_value["fails_on_base_because"].rstrip(".")
    addition = "its rows also fail on a copy that " + text
    if addition not in reason:
        check_value["fails_on_base_because"] = reason + "; " + addition + "."


def postprocess(w):
    broken = {
        "WN-H-001-I01": "normalizes timestamp case",
        "WN-H-001-I02": "admits signed-zero offsets",
        "WN-H-001-I03": "reports Month before the trailing-LF Syntax error",
        "WN-H-001-I04": "treats LegacyNormalizationOutput as StorageUtcZ",
        "WN-H-001-I05": "accepts every timestamp",
        "WN-H-002-I01": "admits -0 at a current integer slot",
        "WN-H-002-I02": "compares 2^53+1 to its bound through binary64",
        "WN-H-002-I03": "compares raw key spellings instead of decoded keys",
        "WN-H-003-I01": "copies event_sequence into retry_count",
        "WN-H-003-I02": "caps event_sequence at u64::MAX",
        "WN-H-003-I03": "stops comparing fractions at digit 99",
    }
    for item_id, text in broken.items():
        if any(item["item_id"] == item_id for item in w["acceptance_items"]):
            add_broken_copy(w, item_id, text)
    if w["worknode_id"] == "WN-H-001":
        for constraint in w["negative_constraints"]:
            constraint["text"] = constraint["text"].replace(
                "never use a date library or microseconds", "never use a date library or truncate to microseconds")
        addition = (" When the checker is installed, later checks outside this ticket prove the pinned schema bytes, "
                    "the existing predicates and the registry hash stay unchanged, and negatives reach the installed "
                    "format checker through the validator.")
        w["unit_parts"][0]["leftover"] += addition
        for finding in w["findings"]:
            if finding["finding_id"] == "F-WN-H-001-envelope-composition":
                finding["text"] = finding["text"].replace(" CV-1101-A001..A004", addition + " CV-1101-A001..A004")
    elif w["worknode_id"] == "WN-H-002":
        edit_item(w, "WN-H-002-I01", "second_look", "No integer passes through f64 or i64:",
                  "No integer passes through lossy conversion or a global ceiling; exact, range-checked intermediate "
                  "arithmetic is allowed:")
        for index, line in enumerate(w["interface"]):
            if line.startswith("pub fn storage_uint64"):
                w["interface"][index] = line + "; it admits through current_integer with bounds "                     "0..=18446744073709551615, so -0 refuses integer_token"
        edit_item(w, "WN-H-002-I02", "action", "including a 4,400-digit integer,",
                  "including -0 under uint64, a 4,400-digit integer,")
        edit_item(w, "WN-H-002-I02", "result", "refuses -1 and 18446744073709551616 with integer_range;",
                  "refuses -0 with integer_token, and refuses -1 and 18446744073709551616 with integer_range;")
        edit_check(w, "WN-H-002-I02", "with every Err matched", "with the uint64 -0 row refusing integer_token and every Err matched")
    elif w["worknode_id"] == "WN-H-003":
        for index, line in enumerate(w["interface"]):
            if "parse refuses failure_class only for" in line:
                w["interface"][index] = line.replace(
                    "parse refuses failure_class only for graph_integrity, verification_failed, reviewer_findings and quota_exceeded",
                    "parse refuses every failure_class spelling other than the nine exact enum spellings, with no "
                    "trimming or case folding (closed schema validation), and among the nine recognized spellings "
                    "the only refusals are the four family refusals graph_integrity, verification_failed, "
                    "reviewer_findings and quota_exceeded")
        item_id = "WN-H-003-I04"
        edit_item(w, item_id, "action", "a valid payload padded with JSON whitespace immediately before its final closing brace to at least 64 MiB,",
                  "a valid payload padded with JSON whitespace immediately before its final closing brace to at "
                  "least 64 MiB and a same-size payload whose final padding byte is x,")
        edit_item(w, item_id, "result", "the malformed deep unknown value makes the bytes not one JSON object and is refused with field() None.",
                  "the malformed deep unknown value and the same-size final-padding x payload make the bytes not one "
                  "JSON object and are refused with field() None.")
        edit_check(w, item_id, "the malformed deep unknown input is refused with field() None;",
                   "the malformed deep unknown input and same-size final-padding x input are refused with field() None;")


def event_time(w):
    document = load("event_time_cases.json")
    rows = document["cases"]
    count = lambda test: sum(1 for row in rows if test(row))
    n_event = count(lambda r: r["profile"] == "event_record" and r["expect"] == "accept")
    n_storage = count(lambda r: r["profile"] == "storage_utc_z")
    n_storage_accept = count(lambda r: r["profile"] == "storage_utc_z" and r["expect"] == "accept")
    n_refuse = count(lambda r: r["profile"] == "event_record" and r["expect"] != "accept")
    n_owner = count(lambda r: r["profile"] in ("coordination_utc_z", "legacy_normalization_output"))
    assert n_event + n_refuse == count(lambda r: r["profile"] == "event_record")
    fx = [fixture("event_time_cases.json")]
    target = "event_time"
    source = f"{CRATE}/src/event_time.rs"
    empty = ("event_time.rs is empty on the base, so the test target fails to compile on the unresolved "
             "event_time::date_time, not on a fixture problem.")
    w["title"] = "Event date-time check with four owner profiles"
    w["request"]["objective"] = (
        f"{PACKAGE} gains event_time::date_time(value, profile). It accepts or refuses a timestamp string exactly as "
        "CV-1101's RFC 3339 predicate does under the chosen profile (event_record, storage_utc_z, "
        "coordination_utc_z, legacy_normalization_output), returns the caller's string unchanged on acceptance, and "
        "names the first broken rule on refusal.")
    w["request"]["gui_related"] = False
    w["interface"] = [
        "pub enum DateTimeProfile { EventRecord, StorageUtcZ, CoordinationUtcZ, LegacyNormalizationOutput } "
        "deriving Clone, Copy, Debug, PartialEq, Eq",
        "pub enum DateTimeRefusal { Syntax, Month, Day, Hour, Minute, Second, OffsetHour, OffsetMinute, LeapSecond, "
        "UtcZ, LegacyFraction } deriving Clone, Copy, Debug, PartialEq, Eq",
        "impl DateTimeRefusal { pub fn code(&self) -> &'static str } returning date_time_syntax, date_time_month, "
        "date_time_day, date_time_hour, date_time_minute, date_time_second, date_time_offset_hour, "
        "date_time_offset_minute, date_time_leap_second, date_time_utc_z, date_time_legacy_fraction",
        "pub fn date_time(value: &str, profile: DateTimeProfile) -> Result<&str, DateTimeRefusal>",
    ]
    original = w["acceptance_items"]
    w["acceptance_items"] = [
        dict(original[0],
             action="Call date_time with EventRecord on every event_record row of fixtures/event_time_cases.json "
                    "whose expect is accept: lowercase t and z, nonzero and signed-zero offsets, real leap seconds "
                    "on all 27 insertion days, leap seconds written with offsets of either sign "
                    "(2017-01-01T08:59:60+09:00, 2016-12-31T15:59:60-08:00 and 2016-12-31T23:29:60-00:30), the "
                    "last day of every month of 2026 (2026-01-31 through 2026-12-31, including 2026-02-28, "
                    "2026-07-31 and 2026-11-30), and a 30-digit fraction.",
             result="Every row returns Ok, and the returned &str equals the input byte for byte.",
             second_look="The returned slice is the caller's own string, never a rebuilt copy: the test checks the "
                         "returned pointer equals the input's, so case, zone spelling and every fraction digit are "
                         "kept.",
             still_works=f"cargo test -p {PACKAGE} still passes.",
             check=check("event_time_event_record_accepts", target,
                         source, [f"the {n_event} fixture rows with profile event_record and expect accept"],
                         f"All {n_event} rows return Ok with the input's own slice, and the test asserts it read "
                         f"exactly {n_event} rows.", empty, fx)),
        dict(original[1],
             action="Call date_time with StorageUtcZ on every storage_utc_z row of the fixture, including the same "
                    "instants written with +00:00, -00:00 and a lowercase z.",
             result="An uppercase-Z UTC string is accepted and returned unchanged; +00:00, -00:00, any other offset "
                    "and a lowercase z are refused with date_time_utc_z unless an earlier rule breaks first, as each "
                    "row's expect says.",
             second_look="For each row refused with date_time_utc_z, date_time with EventRecord accepts the same "
                         "value, so the refusal comes from the profile, not from the grammar.",
             still_works="The event_record rows keep passing.",
             check=check("event_time_storage_profile", target,
                         source, [f"all {n_storage} fixture rows with profile storage_utc_z"],
                         f"All {n_storage} rows match their expect value, with every Err matched against the "
                         "DateTimeRefusal variant its expect names as well as by code(); the test asserts it read "
                         f"exactly {n_storage} rows, and EventRecord accepts the value of every date_time_utc_z refusal.",
                         empty, fx)),
        dict(original[2],
             action="Call date_time with EventRecord on every event_record row whose expect is a refusal code: "
                    "missing zone, space separator, trailing LF, non-digit fraction bytes, February 30, the day after the "
                    "last day of each month of 2026 (2026-02-29, 2026-07-32, 2026-11-31 and the rest), hour 24, "
                    "minute 60, second 61, offset +24:00 and +23:60, false leap seconds such as "
                    "2026-06-30T23:59:60Z and 23:58:60 or the minute "
                    "before on an insertion day, 2017-01-01T00:29:60-00:30 (00:59:60 UTC once its negative offset "
                    "applies), and the rows that break two rules at once (for example "
                    "2026-13-32T00:00:00Z and 2026-01-01T23:59:61+24:00).",
             result="Each is refused with exactly the code its row expects. When several rules break, the first in "
                    "this order wins: syntax, month, day, hour, minute, second, offset_hour, offset_minute, "
                    "leap_second, utc_z, legacy_fraction.",
             second_look="A second 60 is admitted only at an IERS insertion second after applying the full signed "
                         "offset: 2016-12-31T15:59:60-08:00 is accepted and 2016-12-31T23:58:60Z is refused with "
                         "date_time_leap_second. The sign comes from the offset itself even when its hour is 00: "
                         "2016-12-31T23:29:60-00:30 is accepted under EventRecord and 2017-01-01T00:29:60-00:30 is "
                         "refused with date_time_leap_second. The test first asserts DateTimeRefusal::Syntax.code() == \"date_time_syntax\", DateTimeRefusal::Month.code() == \"date_time_month\", DateTimeRefusal::Day.code() == \"date_time_day\", DateTimeRefusal::Hour.code() == \"date_time_hour\", DateTimeRefusal::Minute.code() == \"date_time_minute\", DateTimeRefusal::Second.code() == \"date_time_second\", DateTimeRefusal::OffsetHour.code() == \"date_time_offset_hour\", DateTimeRefusal::OffsetMinute.code() == \"date_time_offset_minute\", DateTimeRefusal::LeapSecond.code() == \"date_time_leap_second\", DateTimeRefusal::UtcZ.code() == \"date_time_utc_z\", and DateTimeRefusal::LegacyFraction.code() == \"date_time_legacy_fraction\", and then matches "
                         "every Err against the variant for the row's expect, not only its code string.",
             still_works="Accepted rows of every profile keep passing.",
             check=check("event_time_refusals", target,
                         source, [f"the {n_refuse} fixture rows with profile event_record and a refusal code"],
                         f"All {n_refuse} rows return Err matching the DateTimeRefusal variant and code() their "
                         "expect names, all 11 variants are asserted against their exact code() strings, and the "
                         f"test asserts it read exactly {n_refuse} rows.", empty, fx)),
        dict(original[3],
             action="Call date_time on every coordination_utc_z and legacy_normalization_output row, and bind "
                    "date_time to the two-argument function type in the test.",
             result="coordination_utc_z behaves like storage_utc_z; legacy_normalization_output also requires "
                    "exactly nine fraction digits, checked after every other rule, so date_time_legacy_fraction is "
                    "returned only for a value that passes all the others. The profile is a required argument, so no "
                    "caller gets a stricter or looser profile by default.",
             second_look="The legacy profile refuses 2026-01-01T00:00:00.12345678Z, "
                         "2026-01-01T00:00:00.1234567890Z and 2026-01-01T00:00:00Z and accepts "
                         "2026-01-01T00:00:00.123456789Z; it refuses 2026-01-01T00:00:00.1234567890+00:00 with "
                         "date_time_utc_z and 2026-01-01T00:00:00.1234567890aZ with date_time_syntax, not with "
                         "date_time_legacy_fraction; and `let _: fn(&str, DateTimeProfile) -> Result<&str, "
                         "DateTimeRefusal> = date_time;` compiles.",
             still_works="The other profiles' rows keep passing.",
             check=check("event_time_owner_profiles", target,
                         source, [f"all {n_owner} fixture rows with profile coordination_utc_z or "
                                  "legacy_normalization_output"],
                         f"All {n_owner} rows match their expect value, with every Err matched against the "
                         "DateTimeRefusal variant its expect names as well as by code(); the test asserts it read "
                         f"exactly {n_owner} rows, and the function-type binding compiles.", empty, fx)),
        dict(original[4],
             action="Run every storage_utc_z row through date_time with StorageUtcZ, the profile Storage-assigned "
                    "timestamps such as observed_at_utc and persisted_at_utc use.",
             result="Every accepted value ends in an uppercase Z with no offset, and every value that carries an "
                    "offset or ends in a lowercase z is refused.",
             second_look="This property is checked from each value's own text, not from the expect column, so an "
                         f"implementation that accepts everything fails it; {n_storage_accept} of the rows are "
                         "accepted.",
             still_works=f"cargo test -p {PACKAGE} still passes.",
             check=check("event_time_persisted_utc", target,
                         source, [f"all {n_storage} fixture rows with profile storage_utc_z"],
                         f"Over all {n_storage} rows: each Ok value ends with 'Z' and has no '+' or '-' after the "
                         "seconds; each value with an offset or a lowercase z returns Err matched against the "
                         "DateTimeRefusal variant its expect names as well as by code(); exactly "
                         f"{n_storage_accept} rows return Ok; the test asserts it read exactly {n_storage} rows.",
                         empty, fx)),
    ]
    generated_ids = [row["id"] for row in document["generated_inputs"]]
    w["acceptance_items"].append({
        "item_id": "WN-H-001-I06", "source_acceptance_unit_ids": ["CV-1101-A001", "CV-1101-A002", "CV-1101-A003"],
        "action": "Build the generated boundary inputs from their recipes, asserting each row's bytes and fnv1a64: a "
                  "100,000-level nested-array text, one timestamp with a 100,000-digit fraction, one timestamp input "
                  "padded by fractional digits to at least 64 MiB, and a same-size timestamp whose final fraction "
                  "digit is a. Run each input under exactly the profiles its row lists: the nested-array text through "
                  "EventRecord and StorageUtcZ, the two accepted fractional timestamps through EventRecord, "
                  "StorageUtcZ and CoordinationUtcZ, and the same-size negative through those three and "
                  "LegacyNormalizationOutput, then drop every test-owned copy.",
        "result": "The nested-array text is refused with date_time_syntax under EventRecord and StorageUtcZ. The two "
                  "accepted fractional timestamps, timestamp-fraction-100000 and timestamp-fraction-64mib, return Ok "
                  "under EventRecord, StorageUtcZ and CoordinationUtcZ, each with a returned &str that is the input "
                  "itself with the same pointer and length. The same-size negative "
                  "timestamp-fraction-64mib-last-digit-a returns Err(DateTimeRefusal::Syntax) under all four "
                  "profiles, so LegacyNormalizationOutput reports the syntax error before its fraction-length rule. "
                  "The implementation scans without recursion, binary floating point, or a digit ceiling. Cleanup is "
                  "observed by each call returning after success and after refusal.",
        "second_look": "Pointer-and-length identity is asserted only for the two accepted fractional timestamps: for "
                       "timestamp-fraction-100000 and timestamp-fraction-64mib under each of EventRecord, StorageUtcZ "
                       "and CoordinationUtcZ, including the 64 MiB timestamp under CoordinationUtcZ, the returned &str "
                       "has the input's own pointer and length, not a copy or a shorter prefix. "
                       "timestamp-fraction-64mib-last-digit-a returns no &str: under each of the four profiles it is "
                       "Err(DateTimeRefusal::Syntax), matched by variant and by code().",
        "still_works": "All fixture-row checks keep passing.",
        "check": check("event_time_generated_input_bounds", target, source,
                       ["generated inputs: " + ", ".join(generated_ids)],
                       "Every generated input's built bytes and fnv1a64 match its row; the deep text returns "
                       "Err(DateTimeRefusal::Syntax) under EventRecord and StorageUtcZ; timestamp-fraction-100000 and "
                       "timestamp-fraction-64mib return Ok under EventRecord, StorageUtcZ and CoordinationUtcZ with the "
                       "input's own pointer and length; timestamp-fraction-64mib-last-digit-a returns "
                       "Err(DateTimeRefusal::Syntax) under EventRecord, StorageUtcZ, CoordinationUtcZ and "
                       "LegacyNormalizationOutput; each input runs under exactly the profiles its row lists; cleanup "
                       "is observed by each call returning on success and refusal, and the test names every generated "
                       "input.",
                       "the function or type is missing on the empty base; on a copy with a 4,096-digit timestamp cap "
                       "the two accepted fractional timestamps are refused while ordinary rows pass.", fx)})
    w["request"]["write_set_candidates"] = [source, f"{CRATE}/tests/{target}.rs",
                                            f"{CRATE}/tests/fixtures/event_time_cases.json"]
    w["request"]["implementation_surfaces"] = [source]
    w["request"]["read_set"] = sorted(set(w["request"]["read_set"]) | {"scripts/pm_event_datetime.py"})
    w["request"]["validator_candidates"] = [f"{CRATE}/tests/{target}.rs"]
    w["request"]["test_binding"]["completion_commands"] = [f"cargo test -p {PACKAGE} --test {target}", GATE]
    w["request"]["ordering"]["ordering_reason"] = (
        "Bottom layer: needs only the setup commit; built in parallel with WN-H-002; WN-H-003 waits for it.")
    w["request"]["ordering"]["unblocks"] = ["WN-H-003"]
    w["assumptions"] = COMMON_ASSUMPTIONS + [
        {"key": "version:iers-leap-seconds-c72", "kind": "version",
         "value": "Leap-second insertion days (second 60 is the last second of each, UTC): " + LEAP_DAYS +
                  ". Valid through 2027-06-28. A later insertion needs a new governed edition; never infer one from "
                  "a month boundary or the clock.",
         "source_ref": "scripts/pm_event_datetime.py _LEAP_DAYS (IERS Bulletin C72) at the pinned plan head"},
        {"key": "reading:typed-signature", "kind": "reading",
         "value": "Rust's &str argument and closed DateTimeProfile enum make the reference's date_time_type and "
                  "date_time_profile refusals impossible; the fixture lists those 8 corpus rows under excluded.",
         "source_ref": "fixtures/event_time_cases.json excluded"},
    ]
    w["negative_constraints"] = [item for item in w["negative_constraints"] if item["plan_unit_id"] == "CV-1101"] + [
        {"plan_unit_id": "CV-1101", "text": "Never parse through a float or floating-point epoch seconds, never "
                                            "round or truncate through floating point, and never use a date library "
                                            "or microseconds; exact integer day-number and second arithmetic is "
                                            "allowed, and fractions have no digit ceiling."},
    ]
    w["exact_tokens"] = ["date_time_syntax", "date_time_month", "date_time_day", "date_time_hour",
                         "date_time_minute", "date_time_second", "date_time_offset_hour", "date_time_offset_minute",
                         "date_time_leap_second", "date_time_utc_z", "date_time_legacy_fraction", "event_record",
                         "storage_utc_z", "coordination_utc_z", "legacy_normalization_output"]
    w["findings"] = [
        {"finding_id": "F-WN-H-001-gui-flag", "kind": "wrong", "plan_unit_id": "CV-253",
         "text": "The plan index marks every CV-253 acceptance record gui_related, including CV-253-A002 (persisted "
                 "timestamps are UTC with an uppercase Z), which is a storage rule with no screen. This WorkNode "
                 "builds only A002, so its gui_related is false. Owner question for CV-253: should A002 drop "
                 "gui_related?",
         "disposition": "open_gap", "severity": "low"},
        {"finding_id": "F-WN-H-001-envelope-inventory", "kind": "contract_gap", "plan_unit_id": "CV-1101",
         "text": "The inventory has a known stale resource pin; fix route: mechanical repin with the P re-install. "
                 "Before that repin the registered envelope validator fails with datetime_inventory_invalid; this "
                 "WorkNode's generated envelope rows come from the mechanically repinned copy.",
         "disposition": "open_gap", "severity": "medium"},
    ]
    composition = ("the EventRecord envelope validator composition (storage_utc_z on observed_at_utc and "
                   "persisted_at_utc, event_record on occurred_at_utc), installing the predicate as the registered "
                   "JSON Schema format checker, the Storage writer's persisted-timestamp binding, and selecting the "
                   "coordination_utc_z and legacy_normalization_output profiles in their owner contexts")
    w["unit_parts"][0]["coverage"] = "part"
    w["unit_parts"][0]["leftover"] += " Left for the same later WorkNode: " + composition + "."
    w["unit_parts"][1]["coverage"] = "part"
    w["unit_parts"][1]["leftover"] += " Left for the same later WorkNode: " + composition + "."
    w["findings"].append({"finding_id": "F-WN-H-001-envelope-composition", "kind": "split_or_merge",
        "plan_unit_id": "CV-1101",
        "text": "Left for a later WorkNode: " + composition + ". CV-1101-A001..A004 and CV-253-A002 close only "
                "after that WorkNode passes.",
        "disposition": "build_time", "severity": "low"})
    return w


def exact_json(w):
    document = load("exact_json_cases.json")
    rows = document["cases"]
    slot_ops = ("token", "slot", "integer", "boolean", "current_json_slot")
    in_i02 = lambda r: r["op"] in ("uint64", "current_json", "exact_integer") or "bounds" in r
    in_i03 = lambda r: r["op"] in ("parse", "parse_token", "json_number")
    in_i01 = lambda r: r["op"] in slot_ops and not in_i02(r)
    n01, n02, n03 = (sum(1 for r in rows if test(r)) for test in (in_i01, in_i02, in_i03))
    assert n01 + n02 + n03 == len(rows)
    fx = [fixture("exact_json_cases.json")]
    target = "exact_json"
    source = f"{CRATE}/src/exact_json.rs"
    empty = "exact_json.rs is empty on the base, so the test target fails to compile on the unresolved functions."
    w["title"] = "Exact JSON reading and current integer admission"
    w["request"]["objective"] = (
        f"{PACKAGE} gains exact_json: parse_exact reads JSON bytes keeping every number token exactly as written, and "
        "current_integer_token, current_integer, current_integer_value, storage_uint64, exact_boolean and "
        "current_json admit values at a typed slot as CV-1100 requires: never through binary64, no global ceiling, "
        "refusal codes as scripts/pm_event_numbers.py names them.")
    w["interface"] = [
        "pub enum JsonValue { Null, Bool(bool), Number(JsonNumber), String(String), Array(Vec<JsonValue>), "
        "Object(Vec<(String, JsonValue)>) } with object members in input order; Clone, Debug, PartialEq, Eq and Drop "
        "are implemented without recursion, with Debug keeping the derived enum shape while streaming it",
        "pub struct JsonNumber deriving Clone, Debug, PartialEq, Eq; impl JsonNumber { pub fn new(token: &str, "
        "integer: bool) -> Result<JsonNumber, NumberRefusal>; pub fn token(&self) -> &str; pub fn is_integer(&self) "
        "-> bool; pub fn exact_integer(&self) -> Option<ExactInteger> }",
        "pub struct ExactInteger of any size, deriving Clone, Debug, PartialEq, Eq, with Ord in numeric order; impl "
        "ExactInteger { pub fn from_decimal(text: &str) -> Option<ExactInteger>; pub fn to_decimal_string(&self) -> "
        "String; pub fn to_u64(&self) -> Option<u64> }. from_decimal accepts exactly 0 or -?[1-9][0-9]* and returns "
        "None for anything else (+1, 01, -0, empty, spaces); to_decimal_string gives that same canonical form; to_u64 "
        "returns None below 0 or above 18446744073709551615",
        "pub struct Bounds deriving Clone, Debug, PartialEq, Eq { pub minimum: Option<ExactInteger>, pub maximum: "
        "Option<ExactInteger> } with Bounds::none()",
        "pub enum CurrentValue { Null, Bool(bool), Integer(ExactInteger), Decimal { token: String, kind: String }, "
        "String(String), Array(Vec<CurrentValue>), Object(Vec<(String, CurrentValue)>) }; Clone, Debug, PartialEq, "
        "Eq and Drop are implemented without recursion, with Debug keeping the derived enum shape while streaming it",
        "dropping, cloning, comparing and formatting a returned 100,000-level JsonValue or CurrentValue each "
        "completes on a 2 MiB thread in a debug test build; because a type with Drop cannot have fields moved out "
        "(E0509), callers inspect by reference or use std::mem::take",
        "pub enum PathStep deriving Clone, Debug, PartialEq, Eq, Hash { Key(String), Index(usize) }",
        "pub enum NumberRefusal deriving Clone, Copy, Debug, PartialEq, Eq { JsonSyntax, JsonUtf8, JsonNonfinite, "
        "DuplicateKey, UnicodeScalar, JsonNumberToken, IntegerToken, IntegerType, IntegerRange, BooleanType }; "
        "impl NumberRefusal { pub fn code(&self) -> "
        "&'static str } returning json_syntax, json_utf8, json_nonfinite, duplicate_key, unicode_scalar, "
        "json_number_token, integer_token, integer_type, integer_range, boolean_type",
        "pub fn parse_exact(raw: &[u8]) -> Result<JsonValue, NumberRefusal>",
        "pub fn current_integer_token(token: &str, bounds: &Bounds) -> Result<ExactInteger, NumberRefusal>",
        "pub fn current_integer(value: &JsonValue, bounds: &Bounds) -> Result<ExactInteger, NumberRefusal>",
        "pub fn current_integer_value(value: &CurrentValue, bounds: &Bounds) -> Result<ExactInteger, NumberRefusal>",
        "pub fn storage_uint64(value: &JsonValue) -> Result<u64, NumberRefusal>",
        "pub fn exact_boolean(value: &JsonValue) -> Result<bool, NumberRefusal>",
        "pub fn current_json(raw: &[u8], numeric_kinds: &[(Vec<PathStep>, String)]) -> Result<CurrentValue, "
        "NumberRefusal>; a repeated numeric_kinds path resolves to its last entry, and valid non-integer number "
        "tokens are preserved lexically with no exponent-magnitude ceiling",
    ]
    original = w["acceptance_items"]
    w["acceptance_items"] = [
        dict(original[0],
             action="Run every token, slot, integer, boolean and current_json_slot row of "
                    "fixtures/exact_json_cases.json that has no bounds: 1.0, 1e0, 01, +1, -0, an empty token, a "
                    "space, a non-ASCII digit, true, \"1\", null, [] and {} where an integer or boolean is expected.",
             result="Each row returns what it expects. Through current_integer_token, every token outside 0 or "
                    "-?[1-9][0-9]* gives integer_token. At a parsed slot, fractions and exponents give integer_type "
                    "and -0 gives integer_token, while 01 and +1 are not JSON and give json_syntax from parse_exact. "
                    "Booleans, strings, null, arrays and objects give integer_type, and anything but true or false "
                    "at a boolean slot gives boolean_type.",
             second_look="No integer passes through f64 or i64: 9007199254740993, 18446744073709551616, "
                         "-9223372036854775809 and the 5,000-digit token-unbounded come back with their exact digits.",
             still_works=f"cargo test -p {PACKAGE} still passes.",
             check=check("exact_json_integer_admission", target,
                         source, [f"the {n01} rows with op token, slot, integer, boolean or current_json_slot and "
                                  "no bounds"],
                         f"All {n01} rows match expect and, where given, returns; every Err is matched against the "
                         "NumberRefusal variant its expect names as well as by code(); the test asserts it read "
                         f"exactly {n01} rows.", empty, fx)),
        dict(original[1],
             action="Run every uint64, current_json and exact_integer row and every row with bounds, including a "
                    "4,400-digit integer, 18446744073709551615 and 18446744073709551616, equal and out-of-range "
                    "bounds around +10^40 and -10^40, 9 and 11 against maximum 10, a dotted key beside the nested "
                    "path it spells, raw slot and integer rows at the large bounds 9007199254740992 and "
                    "9007199254740993, plus direct ExactInteger::from_decimal and to_u64 rows.",
             result="Integers keep their exact value with no global ceiling; storage_uint64 admits 0 through "
                    "18446744073709551615 and refuses -1 and 18446744073709551616 with integer_range; bounds are "
                    "compared exactly, including different digit lengths. ExactInteger::from_decimal returns None "
                    "for +1, 01, -0, empty and \" 1\"; to_u64 returns None at -1 and 18446744073709551616 and Some "
                    "at 0 and 18446744073709551615. ExactInteger's Ord directly asserts -10^40-1 < -10^40 < -11 < "
                    "-10 < -2 < 0 < 9 < 10 < 11 < 10^40 < 10^40+1, with every adjacent pair also asserted in reverse.",
             second_look="At a raw slot, a parsed integer and a current_json_slot alike, 9007199254740993 (2^53+1) "
                         "is accepted at maximum 9007199254740993 and refused with integer_range at maximum "
                         "9007199254740992, and 9007199254740992 is refused with integer_range at minimum "
                         "9007199254740993; at a raw slot and a parsed integer 9007199254740992 is also accepted at "
                         "minimum 9007199254740992. current_json keeps 1.5, "
                         "1e0, 1.0 and -0.0 as written, with kind float or the kind declared at that path. A "
                         "numeric_kinds path is a list of steps, never a dotted string: in "
                         "{\"a.b\":1.5,\"a\":{\"b\":2.5}} with [\"a.b\"] declared decimal, the member a.b reads "
                         "back as CurrentValue::Decimal { token: \"1.5\", kind: \"decimal\" } and the nested a then b "
                         "reads back as CurrentValue::Decimal { token: \"2.5\", kind: \"float\" }. The direct "
                         "ExactInteger rows assert the exact Option shape, not only a refusal code.",
             still_works="The integer admission rows keep passing.",
             check=check("exact_json_ranges", target,
                         source, [f"the {n02} rows with op uint64, current_json or exact_integer, or with bounds"],
                         f"All {n02} rows match expect and returns in the fixture's neutral form, with every Err matched "
                         "against the NumberRefusal variant its expect names as well as by code(); the dotted-key row "
                         "asserts both readbacks, a.b as decimal 1.5 of kind decimal and a then b as decimal 2.5 of "
                         "kind float; the raw slot and integer rows at 9007199254740992 and 9007199254740993 accept "
                         "at an equal minimum or maximum and refuse integer_range one past it; ExactInteger's Ord "
                         "chain -10^40-1 < -10^40 < -11 < -10 < -2 < 0 < 9 < 10 < 11 < 10^40 < 10^40+1 holds, with "
                         f"every adjacent pair also checked in reverse; the test asserts it read exactly {n02} rows.",
                         empty, fx)),
        {"item_id": "WN-H-002-I03", "source_acceptance_unit_ids": ["CV-1100-A001"],
         "action": "Run every parse, parse_token and json_number row: empty input, whitespace-only input, uppercase "
                   "hex escapes, NaN, Infinity, a UTF-8 BOM, invalid UTF-8, a duplicate key, duplicate spellings that "
                   "decode to the same unpaired-surrogate key, a literal supplementary-character key repeated as its "
                   "escaped surrogate pair, lone surrogate escapes, trailing data, 1e9999, 1e-9999, "
                   "the precedence rows that break two rules at once, the beyond-i128 integer "
                   "170141183460469231731687303715884105728 through both JsonNumber::new and parse_exact, and "
                   "JsonNumber::new on \"1\\n\" and \"\\t1.0\" beside parse_exact of the same bytes.",
         "result": "parse_exact refuses with json_utf8, json_syntax, json_nonfinite, duplicate_key or unicode_scalar "
                   "as each row expects, and returns accepted trees in the fixture's neutral form. Precedence: "
                   "invalid UTF-8 first; then, in reading order, syntax and non-finite errors and duplicate keys, a "
                   "duplicate reported only when its object closes (so {\"a\":1,\"a\":2, is json_syntax); lone "
                   "surrogates only after the whole text reads (so [\"\\ud800\", NaN] is json_nonfinite). "
                   "{\"\\ud800\":1,\"\\uD800\":2} refuses duplicate_key because duplicates are detected on the "
                   "decoded key before the deferred scalar check. {\"\U0001F600\":1,\"\\uD83D\\uDE00\":2} refuses "
                   "duplicate_key because the literal supplementary character and its escaped surrogate pair decode "
                   "to the same key, so keys are compared only after full decoding. JsonNumber::new never trims: "
                   "\"1\\n\" with integer true and \"\\t1.0\" with integer false are refused with json_number_token, "
                   "while parse_exact accepts the same bytes as the numbers 1 and 1.0, because JSON whitespace may "
                   "surround a whole text. On every accepted parse, "
                   "parse_token or json_number "
                   "row, every integer number asserts exact_integer() == Some with the exact integer's canonical "
                   "decimal digits (so -0 reads as 0), and every non-integer number asserts exact_integer().is_none().",
         "second_look": "Number tokens survive byte for byte: 1.0, 1e0, -0, 1e9999, 1e-9999 and "
                        "170141183460469231731687303715884105728 come back as written, with integer true only for "
                        "tokens without fraction or exponent; the beyond-i128 constructor and parse rows both assert "
                        "the same exact decimal digits. The uppercase-hex surrogate pair \\uD83D\\uDE00 reads as "
                        "one character, and \\u004A reads as J. The test first asserts NumberRefusal::JsonSyntax.code() == \"json_syntax\", NumberRefusal::JsonUtf8.code() == \"json_utf8\", NumberRefusal::JsonNonfinite.code() == \"json_nonfinite\", NumberRefusal::DuplicateKey.code() == \"duplicate_key\", NumberRefusal::UnicodeScalar.code() == \"unicode_scalar\", NumberRefusal::JsonNumberToken.code() == \"json_number_token\", NumberRefusal::IntegerToken.code() == \"integer_token\", NumberRefusal::IntegerType.code() == \"integer_type\", NumberRefusal::IntegerRange.code() == \"integer_range\", and NumberRefusal::BooleanType.code() == \"boolean_type\", and "
                        "then matches every Err against the variant for the row's expect, not only its code string.",
         "still_works": "The integer and range rows keep passing.",
         "check": check("exact_json_reading", target,
                        source, [f"the {n03} rows with op parse, parse_token or json_number"],
                        f"All {n03} rows match expect and returns; every Err is matched against the NumberRefusal "
                        "variant its expect names as well as by code(); every accepted integer number asserts "
                        "exact_integer() == Some with exact canonical decimal digits; every accepted non-integer "
                        "number asserts exact_integer().is_none(); the constructor and parse rows for "
                        "170141183460469231731687303715884105728 both read back those exact digits; JsonNumber::new "
                        "refuses \"1\\n\" and \"\\t1.0\" with json_number_token while parse_exact accepts the same "
                        "bytes; the literal and "
                        "escaped supplementary key row refuses duplicate_key; the test asserts "
                        f"it read exactly {n03} rows.", empty, fx)},
    ]
    generated_ids = [row["id"] for row in document["generated_inputs"]]
    w["acceptance_items"].append({
        "item_id": "WN-H-002-I04", "source_acceptance_unit_ids": ["CV-1100-A001"],
        "action": "Generate each fixture-described large input from its recipe, asserting its bytes and fnv1a64: "
                  "100,000-level nested arrays and objects, malformed deep inputs, 64 MiB wide objects with distinct "
                  "long keys, 64 MiB wide long-key objects whose first decoded key repeats at the end, and objects "
                  "with 100,000 distinct keys. Feed the parse_exact forms through parse_exact and the current forms "
                  "through current_json. On a thread with a 2 MiB stack in a debug test build, clone each of the four "
                  "accepted 100,000-level trees (array and object under both JsonValue and CurrentValue), compare "
                  "each clone with its original, replace each clone's leaf with a different leaf and compare again, "
                  "format each original with Debug into a String and compare it with text built without the "
                  "formatter under test, then drop every test-owned copy. On the same thread, build from the enum "
                  "constructors, under both JsonValue and CurrentValue, the wide value "
                  "{\"z\":[null,true,0,1.5,\"s\",[],{},{\"y\":null,\"b\":[]}],\"a\":false} (under CurrentValue, 0 is "
                  "Integer and 1.5 is Decimal { token: \"1.5\", kind: \"decimal\" }), clone it, format it with Debug, "
                  "and compare it and six unequal pairs with ==.",
        "result": "Each generated input's result matches its row's expect. For an accepted nested input, walking "
                  "down depth levels without recursion reaches the leaf, and that leaf equals the value the test "
                  "builds explicitly from the row's leaf_returns, never through the parser under test: "
                  "JsonValue::Number(JsonNumber::new(\"0\", true)) for both parse_exact trees, "
                  "CurrentValue::Integer(ExactInteger::from_decimal(\"0\")) for the current array chain, and "
                  "CurrentValue::Decimal { token: \"1.5\", kind: \"decimal\" } for the current object chain, whose "
                  "path of 100,000 k steps is declared decimal; current_json of 1.5 with the root path [] declared "
                  "decimal equals that explicit decimal leaf too. The late-duplicate "
                  "wide objects refuse duplicate_key. For each accepted wide object the member count equals keys, "
                  "members are in ascending key order, every returned key equals its generated key byte for byte in "
                  "input order under both APIs, and every value is the parsed 0. For each of the four accepted "
                  "100,000-level trees (array and object under JsonValue and CurrentValue), the clone equals the "
                  "original, the copy with a different leaf does not, and format!(\"{:?}\") of the original equals, "
                  "in full, text built without JsonValue's or CurrentValue's own Debug: the leaf text is `Number(` "
                  "then the JsonNumber's own Debug then `)`, `Integer(` then the ExactInteger's own Debug then `)`, "
                  "or `Decimal { token: \"1.5\", kind: \"decimal\" }`; for an array chain, `Array([` repeated depth "
                  "times, then the leaf text, then `])` repeated depth times; for an object chain, "
                  "`Object([(\"k\", ` (the row's key as its Debug text, a comma and one space) repeated depth "
                  "times, then the leaf text, then `)])` repeated depth times. For the wide value under each type, "
                  "the clone equals the original and keeps its order when read by index (members z then a; z holds "
                  "Null, Bool(true), the 0, the 1.5, String(\"s\"), an empty Array, an empty Object and the object "
                  "with members y then b); == is false for [0] against [0,0], {\"a\":0} against {\"a\":0,\"b\":0}, "
                  "{\"a\":0} against {\"b\":0}, {\"z\":0,\"a\":1} against {\"a\":1,\"z\":0}, [] against {}, and null "
                  "against false; and format!(\"{:?}\") equals exactly "
                  "`Object([(\"z\", Array([Null, Bool(true), Number(N0), Number(N1), String(\"s\"), Array([]), "
                  "Object([]), Object([(\"y\", Null), (\"b\", Array([]))])])), (\"a\", Bool(false))])` for JsonValue "
                  "and `Object([(\"z\", Array([Null, Bool(true), Integer(I0), Decimal { token: \"1.5\", kind: "
                  "\"decimal\" }, String(\"s\"), Array([]), Object([]), Object([(\"y\", Null), (\"b\", "
                  "Array([]))])])), (\"a\", Bool(false))])` for CurrentValue, where N0 and N1 are the Debug texts of "
                  "JsonNumber::new(\"0\", true) and JsonNumber::new(\"1.5\", false) and I0 is the Debug text of "
                  "ExactInteger::from_decimal(\"0\"). Dropping every tree completes on the 2 MiB thread. Malformed "
                  "deep inputs are refused, cleanup "
                  "runs after success and error, and every generated input with max_seconds (the six wide-object "
                  "inputs) finishes within 10 seconds. That 10-second bound applies in the test profile and is a "
                  "build-time bound, not plan behaviour.",
        "second_look": "The implementation uses explicit work stacks and hash-based key lookup rather than recursive "
                       "descent, recursive trait impls or quadratic key comparison; the test records wall time for "
                       "each of the six wide-object inputs and fails above 10 seconds in the test profile; the bound "
                       "is build-time, not plan behaviour. The deep-tree and wide-value clone, equality, inequality, "
                       "Debug formatting and drops all run on the same 2 MiB thread under both public recursive "
                       "types. Every expected leaf and Debug text comes from explicit constructors and the inner "
                       "JsonNumber and ExactInteger Debug, never from JsonValue's or CurrentValue's own Debug or from "
                       "current_json, so a lookup that ignores numeric_kinds, a formatter that writes array for "
                       "Array, drops the \", \" separators or reverses siblings, a clone that reverses siblings, and "
                       "an equality that skips length or key checks each fail.",
        "still_works": "All small fixture rows keep passing.",
        "check": check("exact_json_generated_input_bounds", target, source,
                       ["generated inputs: " + ", ".join(generated_ids)],
                       "Every generated input's built bytes and fnv1a64 match its row, and its result matches the "
                       "row's expect; accepted nested inputs are walked down depth levels without recursion to a "
                       "leaf equal to the explicit value built from leaf_returns, and current_json of 1.5 with root "
                       "path [] declared decimal equals the explicit decimal leaf; all four accepted 100,000-level "
                       "array and object trees under JsonValue and CurrentValue are cloned on a 2 MiB thread, each "
                       "clone equals its original and a copy whose leaf was changed does not, each original's complete "
                       "Debug text equals the derived-shape text built from the explicit leaf text without the "
                       "formatter under test, and every tree drop completes; under both types the wide value's clone "
                       "equals it and keeps its order by index, the six unequal pairs compare unequal, and its Debug "
                       "text equals the stated derived-shape text exactly; accepted wide objects have keys members in "
                       "ascending order with every returned key byte-equal to its generated key in input order and "
                       "every value parsed 0, both "
                       "late-duplicate wide objects refuse duplicate_key, cleanup runs on success and error, and the "
                       "six wide-object inputs finish within 10 seconds in the test profile as a build-time bound, "
                       "not plan behaviour.",
                       "the function or type is missing on the empty base; on a copy with a recursive tree drop the "
                       "deep-tree input cannot be dropped on the 2 MiB thread while ordinary rows pass.", fx)})
    w["request"]["write_set_candidates"] = [source, f"{CRATE}/tests/{target}.rs",
                                            f"{CRATE}/tests/fixtures/exact_json_cases.json"]
    w["request"]["implementation_surfaces"] = [source]
    w["request"]["read_set"] = sorted(set(w["request"]["read_set"]) | {"scripts/pm_event_numbers.py"})
    w["request"]["validator_candidates"] = [f"{CRATE}/tests/{target}.rs"]
    w["request"]["test_binding"]["completion_commands"] = [f"cargo test -p {PACKAGE} --test {target}", GATE]
    w["request"]["ordering"]["ordering_reason"] = (
        "Bottom layer: needs only the setup commit; built in parallel with WN-H-001; WN-H-003 waits for it.")
    w["request"]["ordering"]["unblocks"] = ["WN-H-003"]
    w["assumptions"] = COMMON_ASSUMPTIONS + [
        {"key": "reading:number-grammars", "kind": "reading",
         "value": "Integer token at a current slot: 0 or -?[1-9][0-9]* (no -0). JsonNumber token: integer "
                  "-?(0|[1-9][0-9]*); non-integer the full JSON number grammar and it must contain '.', 'e' or "
                  "'E'. Whitespace around the JSON text is the four JSON whitespace bytes only.",
         "source_ref": "scripts/pm_event_numbers.py INTEGER_TOKEN and JsonNumber"},
        {"key": "reading:typed-api", "kind": "reading",
         "value": "Five corpus rows feed Python-only types (a Decimal, a non-text parser input, a non-text token, a "
                  "non-text JsonNumber token, a non-bool JsonNumber flag); the typed Rust signatures cannot receive "
                  "them, so the fixture lists them under excluded.",
         "source_ref": "fixtures/exact_json_cases.json excluded"},
    ]
    w["exact_tokens"] = ["integer_token", "integer_type", "integer_range", "boolean_type", "json_syntax",
                         "json_utf8", "json_nonfinite", "duplicate_key", "unicode_scalar", "json_number_token"]
    w["findings"] = [
        {"finding_id": "F-WN-H-002-scope", "kind": "split_or_merge", "plan_unit_id": "CV-1100",
         "text": "Left for a later WorkNode: CV-1100-A002's other domains, together with CV-1100's JCS route "
                 "qualification and digest recipes; the digest clauses need CV-339/SP-236 canonical bytes.",
         "disposition": "build_time", "severity": "low"},
    ]
    w["unit_parts"][0]["coverage"] = "part"
    w["unit_parts"][0]["leftover"] = ("CV-1100-A002's distinct JCS, typed, physical, payload and local-source "
        "domains, plus the JCS route qualification and digest recipes in A003/A004, including CV-1100-A004's "
        "SP-1101 authenticated retained-recipe reading. A later canonical-hashing WorkNode must check those "
        "domains before CV-1100-A002 may close.")
    w["findings"][0]["text"] = ("Left for a later WorkNode: CV-1100-A002's other domains (distinct JCS, typed, "
        "physical, payload and local-source), together with CV-1100's JCS route qualification and digest recipes, "
        "including CV-1100-A004's SP-1101 authenticated retained-recipe reading; the successor canonical-hashing "
        "checks must pass before CV-1100-A002 closes.")
    return w


def backoff(w):
    document = load("backoff_started_payload_cases.json")
    rows = document["cases"]
    i01 = [r["id"] for r in rows if r["id"] in ("plan-positive", "authored-distinct-readback",
                                                "authored-distinct-readback-reordered-escaped")
           or r["id"].startswith("plan-missing_")]
    i03 = [r["id"] for r in rows if r["id"].startswith(("authored-ts-", "authored-until-"))
           or r["id"] in ("plan-F7-shape-LF-ts", "plan-F10-shape-valid-clock-backoff-before-observation")]
    i02 = [r["id"] for r in rows if r["id"] not in i01 and r["id"] not in i03]
    assert len(i01) + len(i02) + len(i03) == len(rows)
    pair_ids = [row["id"] for row in document["generated_inputs"] if row["kind"] == "payload_timestamp_pair"]
    generated_ids = [row["id"] for row in document["generated_inputs"] if row["kind"] != "payload_timestamp_pair"]
    assert len(pair_ids) == 2
    fx = [fixture("backoff_started_payload_cases.json")]
    target = "run_node_backoff_started"
    folder = f"{CRATE}/src/events"
    source = f"{folder}/run_node_backoff_started.rs"
    empty = ("run_node_backoff_started.rs is empty on the base, so the test target fails to compile on the "
             "unresolved events::run_node_backoff_started::parse.")
    w["title"] = "run.node_backoff_started payload boundary"
    w["request"]["objective"] = (
        f"{PACKAGE} gains events::run_node_backoff_started::parse(raw). It reads the payload with "
        "exact_json::parse_exact, accepts exactly the closed run.node_backoff_started@1.0.0 schema "
        "(Plans/event_payload_run_node_backoff_started.schema.json) with exact integers and the family's timestamp "
        "rules, and refuses anything else, naming the field at fault. At this payload boundary every "
        "failure_class spelling other than the nine exact enum spellings is refused, and among the nine only the "
        "four family-non-retryable classes graph_integrity, verification_failed, reviewer_findings and "
        "quota_exceeded refuse; structured_output_invalid, auth_expired and retry_count 0 are accepted here.")
    w["interface"] = [
        "events::failure_class: pub enum FailureClass { ProviderTransient, StructuredOutputInvalid, "
        "VerificationFailed, ReviewerFindings, AuthExpired, StorageIo, QuotaExceeded, RateLimited, GraphIntegrity } "
        "deriving Clone, Copy, Debug, PartialEq, Eq; impl FailureClass { pub fn as_str(&self) -> &'static str; pub "
        "fn from_wire(text: &str) -> Option<FailureClass> } using the schema's snake_case spellings exactly, with "
        "no trimming or case folding",
        "events::run_node_backoff_started: pub struct RunNodeBackoffStarted deriving Clone, Debug, PartialEq, Eq { "
        "pub project_id: String, pub event_sequence: ExactInteger, pub ts: String, pub run_id: String, pub node_id: "
        "String, pub attempt_id: String, pub replan_generation: ExactInteger, pub failure_class: FailureClass, pub "
        "backoff_until_utc: String, pub retry_count: ExactInteger }",
        "events::run_node_backoff_started: pub struct PayloadRefusal deriving Clone, Debug, PartialEq, Eq; impl "
        "PayloadRefusal { pub fn field(&self) -> "
        "Option<&str> } naming the payload field at fault (an unknown field's own name), or None when the bytes "
        "are not one JSON object (any parse_exact refusal, or a value that is not an object)",
        "events::run_node_backoff_started: pub fn parse(raw: &[u8]) -> Result<RunNodeBackoffStarted, PayloadRefusal>; "
        "schema_version must equal 1.0.0 on input and is not stored in the returned struct; parse refuses "
        "failure_class only for graph_integrity, verification_failed, reviewer_findings and quota_exceeded",
        "parse uses exact_json::parse_exact, then exact_json::current_integer with minimum 0 on each integer field "
        "so a refusal can name its field (never current_json), and event_time::date_time with "
        "DateTimeProfile::StorageUtcZ on ts and backoff_until_utc",
    ]
    original = w["acceptance_items"]
    w["acceptance_items"] = [
        dict(original[0],
             action="Parse the plan's positive payload, the distinct-readback payload, the same distinct-readback "
                    "members in reverse order with the key ts written as \\u0074s and the T of backoff_until_utc "
                    "written as \\u0054, then each of the 11 payloads with one required field removed.",
             result="plan-positive, authored-distinct-readback and authored-distinct-readback-reordered-escaped "
                    "are accepted, and each returned value equals a complete RunNodeBackoffStarted struct literal "
                    "holding exactly the ten interface fields with that payload's decoded values; for "
                    "authored-distinct-readback and its reordered escaped copy they are the same distinct fixture "
                    "values, not all one or equal timestamps, so member order and escapes do not change the "
                    "result. schema_version is validated as 1.0.0 on input only and is not a struct field. Each "
                    "payload missing a field is refused and field() names it.",
             second_look="Each expected value is a struct literal naming project_id, event_sequence, ts, run_id, "
                         "node_id, attempt_id, replan_generation, failure_class, backoff_until_utc and retry_count "
                         "and nothing else, with ExactInteger values from ExactInteger::from_decimal, so a returned "
                         "struct that also stores schema_version or any other field does not compile against it. "
                         "For authored-distinct-readback and authored-distinct-readback-reordered-escaped the same "
                         "literal holds project_id project-distinct, "
                         "event_sequence 7, ts 2026-11-04T12:00:01Z, run_id run-distinct, node_id node-distinct, "
                         "attempt_id attempt-distinct, replan_generation 3, failure_class RateLimited, "
                         "backoff_until_utc 2026-11-04T12:00:02Z and retry_count 2.",
             still_works="The event_time and exact_json tests still pass.",
             check=check("backoff_started_required_fields", target,
                         source, [f"the {len(i01)} rows: " + ", ".join(i01)],
                         "plan-positive, authored-distinct-readback and authored-distinct-readback-reordered-escaped "
                         "are accepted and each returned value equals a complete RunNodeBackoffStarted struct literal "
                         "with exactly the ten interface fields and the row's decoded values, the reordered escaped "
                         "row returning exactly the distinct-readback literal; schema_version is checked on input only; each plan-missing_* row is refused with field() equal to its defect_field; "
                         f"the test asserts it read exactly {len(i01)} rows.", empty, fx)),
        dict(original[1],
             action="Parse the closed-schema rows: an unknown secret field, schema_version 2.0.0 or a number, an "
                    "empty project_id, node_id, run_id or attempt_id, a numeric attempt_id, unknown, uppercase or "
                    "space-padded failure_class, all eight failure classes other "
                    "than provider_transient, negative, zero and 10^40 integers, -0 and float (1.0), exponent "
                    "(1e0), boolean (true) and string (\"1\") values in each of event_sequence, retry_count and "
                    "replan_generation with every other field valid, the number 7 in project_id, run_id, node_id, "
                    "ts, backoff_until_utc and failure_class, accepted escaped, non-ASCII and "
                    "whitespace-bearing ids, a duplicate key, a JSON array, and trailing bytes.",
             result="Each row is refused or accepted as it expects; graph_integrity, verification_failed, "
                    "reviewer_findings and quota_exceeded are the only payload refusals among the nine recognized "
                    "FailureClass spellings, every spelling outside the nine (unknown, uppercase or space-padded) is "
                    "refused at failure_class, and structured_output_invalid, auth_expired and retry_count 0 are accepted by "
                    "parse. A refusal's field() equals the row's defect_field, or is "
                    "None for the three rows without one (authored-duplicate-key, authored-not-an-object, "
                    "authored-trailing-bytes). Zero reads back exactly as 0 in retry_count and replan_generation; "
                    "zero, 18446744073709551615 and 18446744073709551616 are accepted at event_sequence because the "
                    "schema sets only minimum 0. On every accepted integer row, parsed.event_sequence, "
                    "parsed.retry_count and parsed.replan_generation read back the payload's exact decimal digits, "
                    "including 10^40 in each field. Each -0, float, exponent, boolean and string value in "
                    "event_sequence, retry_count or replan_generation is refused with field() naming that slot, and "
                    "the number 7 in project_id, run_id, node_id, ts, backoff_until_utc or failure_class is refused "
                    "with field() naming that field. "
                    "Escaped, non-ASCII and whitespace-bearing ids are accepted and "
                    "read back exactly after JSON decoding; owner identity validation stays in the later source join.",
             second_look="Each exact wire spelling is tested independently in both directions: "
                         "provider_transient/ProviderTransient, structured_output_invalid/StructuredOutputInvalid, "
                         "verification_failed/VerificationFailed, reviewer_findings/ReviewerFindings, "
                         "auth_expired/AuthExpired, storage_io/StorageIo, quota_exceeded/QuotaExceeded, "
                         "rate_limited/RateLimited and graph_integrity/GraphIntegrity. For each, from_wire(literal) "
                         "is Some(named variant) and named_variant.as_str() is the literal; "
                         "from_wire(\"PROVIDER_TRANSIENT\"), from_wire(\" provider_transient \") and "
                         "from_wire(\"not_a_failure_class\") are None. The "
                         "accepted integer rows assert decimal strings \"0\", \"18446744073709551615\", "
                         "\"18446744073709551616\" and the 41-digit 10^40 wherever those values appear.",
             still_works="The required-field rows keep passing.",
             check=check("backoff_started_closed_payload", target,
                         source, [f"the {len(i02)} rows: " + ", ".join(i02)],
                         "Every listed row matches expect; each refusal's field() equals its defect_field, or is None "
                         "when the row has none; every FailureClass literal is matched with its named variant "
                         "independently in both directions, and unknown, uppercase and space-padded spellings are None; accepted "
                         "authored-failure-class-* rows assert parsed.failure_class; zero retry_count and "
                         "replan_generation read back as 0; accepted rows assert exact decimal readback for "
                         "event_sequence, retry_count and replan_generation, including 10^40 in each; each -0, float, "
                         "exponent, boolean and string row in each of the three integer slots is refused with field() "
                         "naming that slot; each non-string 7 row is refused with field() naming its field; accepted "
                         "escaped, non-ASCII and whitespace-bearing ids read back exactly after decoding; the test "
                         f"asserts it read exactly {len(i02)} rows.", empty, fx)),
        {"item_id": "WN-H-003-I03", "source_acceptance_unit_ids": ["CV-512-A001"],
         "action": "Parse the timestamp rows: ts with a trailing LF, an offset, a lowercase z or t, February 30 or a "
                   "leap second with or without a fraction; backoff_until_utc with an offset, lowercase z, trailing "
                   "LF, impossible day, lowercase t, leap second with or without a fraction, earlier than ts, later by a 22nd fraction digit, earlier or later "
                   "only at fraction digit 100, equal with different trailing zeros, leading fractional zero before "
                   "a non-zero digit in either order, or on the next day. Then build the two generated inputs whose "
                   "256-digit ts and backoff_until_utc fractions differ only at fraction digit 129, one in each "
                   "direction, asserting each row's bytes and fnv1a64, and parse both.",
         "result": "ts and backoff_until_utc must pass event_time::date_time under StorageUtcZ, have no second "
                   "60, and use an uppercase T before comparison; backoff_until_utc is not before ts (until >= ts). "
                   "A lowercase t in either field is refused. The generated pair differing only at fraction digit "
                   "129 is accepted when backoff_until_utc holds the larger digit and refused with field() "
                   "backoff_until_utc when it holds the smaller one. For every accepted row and the accepted "
                   "generated input, parsed.ts and parsed.backoff_until_utc equal the input's raw strings byte for "
                   "byte.",
         "second_look": "The isolated February 28 observation makes the February 30 deadline test the deadline "
                        "calendar rule itself. 2016-12-31T23:59:60.5Z is refused in either field although StorageUtcZ "
                        "accepts it, because second 60 is read from the seconds digits, not from the end of the "
                        "string. The comparison is exact: date and time fields, then the fraction as a "
                        "decimal with trailing zeros ignored. .1000000000000000000001Z then .1000000000000000000002Z "
                        "is accepted, the reverse is refused, the same relation differing only at fraction digit 100 "
                        "is accepted in the later direction and refused in the earlier direction, and so is the "
                        "generated pair differing only at fraction digit 129 of 256, so no comparison may stop at a "
                        "fixed digit count; .5Z equals .500Z in both orders, .05Z after .5Z is refused, and .5Z after "
                        ".05Z is accepted. Every accepted row, including the accepted digit-100 row and the accepted "
                        "digit-129 generated input, reads both timestamp strings back byte for byte.",
         "still_works": "The closed-payload rows keep passing.",
         "check": check("backoff_started_timestamps", target,
                        source, [f"the {len(i03)} rows: " + ", ".join(i03),
                                 "generated inputs: " + ", ".join(pair_ids)],
                        "Every listed row and both generated digit-129 inputs match expect and, when refused, field() "
                        "equals its defect_field; each generated input's built bytes and fnv1a64 match its row; every "
                        "accepted row and the accepted generated input assert parsed.ts and parsed.backoff_until_utc "
                        "equal the input's raw strings byte for byte; the test asserts it read exactly "
                        f"{len(i03)} rows and names both generated inputs.", empty, fx)},
    ]
    w["acceptance_items"].append({
        "item_id": "WN-H-003-I04", "source_acceptance_unit_ids": ["CV-512-A001"],
        "action": "Generate the fixture-described large payload inputs from their recipes, asserting each row's "
                  "bytes and fnv1a64: a valid payload padded with JSON whitespace immediately before its final "
                  "closing brace to at least 64 MiB, a payload carrying an unknown field named nested with a "
                  "100,000-level nested value, the same payload whose deep nested value is malformed, and an unknown "
                  "field named nested holding a 100,000-distinct-key object. Feed each to parse and drop every "
                  "test-owned copy.",
        "result": "The 64 MiB padded valid payload is accepted with the same values as base_case plan-positive; "
                  "the well-formed deep and wide unknown values are refused with field() exactly Some(\"nested\"); "
                  "the malformed deep unknown value makes the bytes not one JSON object and is refused with field() "
                  "None. Cleanup runs after success and error, and the wide input finishes within 10 seconds in the "
                  "test profile as a build-time bound, not plan behaviour.",
        "second_look": "The parser does not recurse or retain a partial payload after refusal; the padded accepted "
                       "payload exercises the full input length rather than truncating whitespace.",
        "still_works": "All payload fixture rows keep passing.",
        "check": check("backoff_started_generated_input_bounds", target, source,
                       ["generated inputs: " + ", ".join(generated_ids)],
                       "Every listed generated input's built bytes and fnv1a64 match its row, and its outcome and "
                       "defect field match the row; the accepted 64 MiB payload equals parse(plan-positive); the malformed "
                       "deep unknown input is refused with field() None; cleanup runs on success and error, and the "
                       "100,000-key input finishes within 10 seconds in the test profile as a build-time bound, not "
                       "plan behaviour.",
                       "the function or type is missing on the empty base; on a copy with an 8 MiB payload cap the "
                       "64 MiB payload input fails while ordinary rows pass.", fx)})
    w["request"]["write_set_candidates"] = [source, f"{folder}/failure_class.rs", f"{CRATE}/tests/{target}.rs",
                                            f"{CRATE}/tests/fixtures/backoff_started_payload_cases.json"]
    w["request"]["implementation_surfaces"] = [source, f"{folder}/failure_class.rs"]
    w["request"]["read_set"] = sorted(set(w["request"]["read_set"]) | {
        "Plans/event_payload_run_node_backoff_started.schema.json", "Plans/executor_event_contract_fixtures.json",
        f"{CRATE}/src/event_time.rs", f"{CRATE}/src/exact_json.rs"})
    w["request"]["validator_candidates"] = [f"{CRATE}/tests/{target}.rs"]
    w["request"]["test_binding"]["completion_commands"] = [f"cargo test -p {PACKAGE} --test {target}", GATE]
    w["request"]["ordering"]["depends_on"] = ["WN-H-001", "WN-H-002"]
    w["request"]["ordering"]["required_before_start"] = ["WN-H-001", "WN-H-002"]
    w["request"]["ordering"]["ordering_reason"] = (
        "Reads payloads with WN-H-002's exact_json and checks timestamps with WN-H-001's event_time; both must "
        "land first.")
    w["request"]["dependency_refs"] = sorted(set(w["request"]["dependency_refs"]) | {"WN-H-001", "WN-H-002"})
    w["assumptions"] = COMMON_ASSUMPTIONS + [
        {"key": "reading:payload-boundary-only", "kind": "reading",
         "value": "Only what the payload bytes decide is built here. The plan fixture's context cases (admission, "
                  "source refs, fences, transport, identity, retry budget) and owner identity validation stay with "
                  "the EP-222 adapter WorkNode.",
         "source_ref": "Plans/executor_event_contract_fixtures.json run.node_backoff_started cases"},
        {"key": "reading:backoff-clock-uppercase-t", "kind": "reading",
         "value": "ts and backoff_until_utc are backoff clock observations in this family comparison, so both need an uppercase T before comparison.",
         "source_ref": "CV-512 timestamp paragraph; scripts/pm_executor_event_semantics.py instant(backoff=True)"},
    ]
    w["exact_tokens"] = ["run.node_backoff_started", "1.0.0", "provider_transient", "structured_output_invalid",
                         "verification_failed", "reviewer_findings", "auth_expired", "storage_io", "quota_exceeded",
                         "rate_limited", "graph_integrity"]
    w["findings"] = [
        {"finding_id": "F-WN-H-003-sequence-ceiling", "kind": "unsettled_detail", "plan_unit_id": "CV-512",
         "text": "The payload schema gives event_sequence minimum 0 and no maximum, and the reference accepts "
                 "18446744073709551616, while Storage sequence ids are uint64 (SP-1100). The boundary follows the "
                 "schema; the later source join refuses a value no Storage sequence can hold. Owner question for "
                 "CV-512: should the payload schema carry maximum 18446744073709551615?",
         "disposition": "open_gap", "severity": "low"},
        {"finding_id": "F-WN-H-003-boundary-scope", "kind": "split_or_merge", "plan_unit_id": "CV-512",
         "text": "Left for a later WorkNode: every unchecked CV-512 clause: immutable identity; the source-backed "
                 "reader; publication and withdrawal fences; Event Authority admission before current writes; "
                 "EventRecord envelope equality (project_id equals EventRecord.project_id, payload run_id and "
                 "attempt_id equal the corresponding envelope values when present, and scope_partition is "
                 "project~ plus unpadded base64url of UTF-8 project_id); SP-337 payload transport; EP-222 "
                 "RE02_timed_backoff and RL05_ordinal; EP-222 conditional minima beyond schema shape checks "
                 "(lifecycle classified_failure -> active, retry.body.classification_state=recorded, per-error "
                 "limits, budgets, clocks, deadlines, timer_creations=1 and worker_dispatches=0); legacy import "
                 "normalization Case L-5; SP-512 retained write-time editions; the restriction against secrets, "
                 "source bodies, local absolute paths and capability content; the standalone schema [Tt] boundary; "
                 "and the source-consistent trailing-LF and isolated schema-field negatives through the full semantic "
                 "checker. Those checks must pass before CV-512-A001 closes.",
         "disposition": "build_time", "severity": "low"},
    ]
    w["unit_parts"][1]["coverage"] = "part"
    w["unit_parts"][1]["leftover"] = ("Every unchecked CV-512 clause: immutable identity; the source-backed reader; "
        "publication and withdrawal fences; Event Authority admission before current writes; EventRecord envelope "
        "equality (project_id equals EventRecord.project_id, payload run_id and attempt_id equal the corresponding "
        "envelope values when present, and scope_partition is project~ plus unpadded base64url of UTF-8 project_id); "
        "SP-337 payload transport; EP-222 RE02_timed_backoff and RL05_ordinal; EP-222 conditional minima beyond "
        "schema shape checks (lifecycle classified_failure -> active, retry.body.classification_state=recorded, "
        "per-error limits, budgets, clocks, deadlines, timer_creations=1 and worker_dispatches=0); legacy import "
        "normalization Case L-5; SP-512 retained write-time editions; the restriction against secrets, source "
        "bodies, local absolute paths and capability content; the standalone schema [Tt] boundary; and the "
        "source-consistent trailing-LF and isolated schema-field negatives through the full semantic checker. Those "
        "checks must pass before CV-512-A001 closes.")
    w["findings"].append({"finding_id": "F-WN-H-003-content-restriction", "kind": "unsettled_detail",
        "plan_unit_id": "CV-512",
        "text": "CV-512 says payloads hold no secrets, source bodies, local absolute paths or capability content, "
                "but does not name which fields are covered, how a local path is recognized, or which refusal code "
                "applies. Owner "
                "question: what exact checkable rule should the payload boundary enforce?",
        "disposition": "open_gap", "severity": "medium"})
    return w


def main():
    for name, fill in (("WN-H-001", event_time), ("WN-H-002", exact_json), ("WN-H-003", backoff)):
        w = json.loads((SKELETON / f"{name}.json").read_text(encoding="utf-8"))
        w = fill(w)
        postprocess(w)
        w["request"]["acceptance_criteria"] = WORKNODE_COMPILE.render_criteria(w)
        w["status"] = "checked"
        w["creative"] = "none"
        w["contract_gaps"] = CONTRACT_GAPS
        w["provenance"]["runs"] += [
            {"stage": "nodeseed_candidate_drafting", "run_id": "vm.worknode-lead--worknode-create-20261203235341-9cf7",
             "model": "claude-opus-5-5", "account": "claude_jmtashjian", "round": 1, "verdict": None},
            {"stage": "candidate_review", "run_id": "vm.worknode-lead--delegate-1ef548680687594a",
             "model": "gemini-4-neon-high", "account": "antigravity_gmail", "round": 1, "verdict": "fail 9/8/2"},
            {"stage": "nodeseed_candidate_drafting", "run_id": "vm.worknode-lead--fix-20261204000418-e54e", "model": "claude-opus-5-5",
             "account": "claude_jmtashjian", "round": 2, "verdict": None},
            {"stage": "candidate_review", "run_id": "vm.worknode-lead--review-20261204001032-d76b",
             "model": "muse-wonder-full-1.0-high", "account": "muse", "round": 2, "verdict": "fail 0/2/4"},
            {"stage": "nodeseed_candidate_drafting", "run_id": "vm.worknode-lead--fix-20261204001140-f370", "model": "claude-opus-5-5",
             "account": "claude_jmtashjian", "round": 3, "verdict": None},
            {"stage": "candidate_review", "run_id": "vm.worknode-lead--review-20261204001951-fd7c",
             "model": "muse-wonder-full-1.0-high", "account": "muse", "round": 3, "verdict": "pass 0/0/0"},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fix-astra-1",
             "model": "swe-2-1-medium", "account": "devin", "round": 4, "verdict": None},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fix-astra-2",
             "model": "swe-2-1-medium", "account": "devin", "round": 5, "verdict": None},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fix-astra-3",
             "model": "swe-2-1-medium", "account": "devin", "round": 6, "verdict": None},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fix-astra-4",
             "model": "swe-2-1-medium", "account": "devin", "round": 7, "verdict": None},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fix-astra-5",
             "model": "swe-2-1-medium", "account": "devin", "round": 8, "verdict": None},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fix-astra-6",
             "model": "swe-2-1-medium", "account": "devin", "round": 9, "verdict": None},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fix-astra-7",
             "model": "swe-2-1-medium", "account": "devin", "round": 10, "verdict": None},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fix-astra-8",
             "model": "swe-2-1-medium", "account": "devin", "round": 11, "verdict": None},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fresh-1",
             "model": "claude-opus-5-5", "account": "claude_me", "round": 12, "verdict": None},
            {"stage": "nodeseed_candidate_drafting", "run_id": "WN-H-fresh-2",
             "model": "claude-opus-5-5", "account": "claude_me", "round": 13, "verdict": None},
        ]
        (HAND / f"{name}.json").write_text(json.dumps(w, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        shutil.copyfile(SKELETON / f"{name}.context.md", HAND / f"{name}.context.md")


main()
