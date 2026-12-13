#!/usr/bin/env python3
import argparse
import base64
import copy
import fnmatch
import json
import re
import sys
import tomllib
from pathlib import Path
from urllib.parse import SplitResult, unquote, urljoin, urlsplit, urlunsplit

import yaml
from jsonschema import Draft202012Validator
from jsonschema import validators as schema_validators
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pm_approval_scope_key as K
import pm_approval_scope_resources as resources
import pm_event_numbers as numbers

FIXTURES = "Plans/approval_scope_contract_fixtures.json"
PERMISSIONS = "Plans/Permissions_System.md"
STORAGE = "Plans/storage-plan.md"
WEB_CONTRACTS = "Plans/web_operation_contracts.schema.json"
WEB_OPERATION = {"websearch": "search", "webfetch": "read", "webextract": "extract", "webcrawl": "crawl", "webmap": "map"}
DOMAIN_KEYED = ("webextract", "webcrawl", "webmap")
REQUIRED_CONTEXTS = (
    "project.blocked.tool", "project.blocked.approval", "project.blocked.deny_without_grant",
    "typed_chat.application.chat", "typed_chat.application.goal", "typed_chat.application.crew",
    "typed_chat.application.plan", "typed_chat.application.scheduled", "typed_chat.project",
    "executor.unit", "executor.host_command", "concern.decision", "goal.approval_request",
    "domain.command_filesafe", "domain.file", "domain.directory", "domain.scm", "domain.ci", "domain.docker",
    "domain.kubernetes", "domain.direct_owner", "gate.remote", "gate.external_directory", "denial.application_or_project",
    "cross_boundary.source", "cross_boundary.receiver",
    "route.discovery", "route.web_invocation", "route.web_session_declaration", "route.plugin", "route.skill",
    "route.provider", "route.a2a_bridge",
    "durable.always_project", "durable.always_computer", "durable.always_everywhere",
)
PS_COLUMNS = ("Registration", "Context", "Owner and writer", "Companion", "Owner recipe", "Source key",
              "Integrity and edition checks", "Recovery reader", "Fixtures", "Activation")
SP_COLUMNS = ("Registration", "Storage instance and partition", "Physical binding", "Commit order", "Retention and holds")
COPY_COLUMNS = ("Copy consumer", "Owner schema locations", "Source registration", "Partition")
STORAGE_REGISTRY = "Plans/storage_value_registry.json"
PS_FIELDS = ("id", "context", "owner_writer", "companion", "owner_recipe", "source_key", "checks", "recovery_reader",
             "fixtures", "activation")
SP_FIELDS = ("id", "storage_partition", "physical_binding", "commit_order", "retention")
ACTIVATION = "companion, Storage binding, producer"


class Report:
    def __init__(self):
        self.checks = 0
        self.failures = []
        self.sections = {}
        self.current = "setup"

    def section(self, name):
        self.current = name
        self.sections.setdefault(name, 0)

    def ok(self, condition, label, **detail):
        self.checks += 1
        self.sections[self.current] = self.sections.get(self.current, 0) + 1
        if not condition:
            self.failures.append({"error": "approval_scope_contract_check_failed", "section": self.current,
                                  "check": label, **detail})
        return bool(condition)

    def equal(self, actual, expected, label):
        return self.ok(actual == expected, label, expected=expected, actual=actual)

    def refused(self, call, code, label):
        try:
            call()
        except K.Refused as error:
            return self.ok(code is None or error.code == code, label, expected=code, actual=error.code)
        return self.ok(False, label, expected=code, actual="accepted")


class DuplicateMember(ValueError):
    pass


def unique_object(pairs):
    out = {}
    for name, value in pairs:
        if name in out:
            raise DuplicateMember("duplicate key " + name)
        out[name] = value
    return out


def decode_record(data, label):
    if not isinstance(data, (bytes, bytearray, str)):
        raise K.Refused("record_undecodable", label)
    try:
        return json.loads(data, object_pairs_hook=unique_object)
    except DuplicateMember:
        raise K.Refused("duplicate_member", label) from None
    except (ValueError, RecursionError):
        raise K.Refused("record_undecodable", label) from None


def decode_stored(data, label):
    if not isinstance(data, (bytes, bytearray)):
        raise K.Refused("record_undecodable", label)
    value = decode_record(data, label)
    try:
        canonical = K.stored_bytes(value)
    except (UnicodeEncodeError, TypeError, ValueError):
        raise K.Refused("record_undecodable", label) from None
    if canonical != bytes(data):
        raise K.Refused("record_noncanonical", label)
    return value


VALIDATOR_TRACE = []
TRACING = [0]
SHARED_VALIDATOR_NAMES = set()


def shared_validator(name):
    SHARED_VALIDATOR_NAMES.add(name)

    def wrap(function):
        def traced(*args, **kwargs):
            if TRACING[0]:
                VALIDATOR_TRACE.append(name)
            return function(*args, **kwargs)
        traced.validator = name
        traced.__name__ = function.__name__
        traced.__wrapped__ = function
        return traced
    return wrap


def reached(call):
    start = len(VALIDATOR_TRACE)
    TRACING[0] += 1
    try:
        call()
        outcome = "resolved"
    except K.Refused as error:
        outcome = error.code
    except Exception as error:
        outcome = "raised " + type(error).__name__
    finally:
        TRACING[0] -= 1
    names = VALIDATOR_TRACE[start:]
    del VALIDATOR_TRACE[start:]
    return outcome, sorted(set(names))


def load_json(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"), object_pairs_hook=unique_object)


DOCUMENTS = {}


def file_identity(root, path):
    location = root / path
    stat = location.stat()
    return str(location), stat.st_mtime_ns, stat.st_size


def stable_document(root, path):
    identity = file_identity(root, path)
    if identity not in DOCUMENTS:
        DOCUMENTS[identity] = load_json(root, path)
    return DOCUMENTS[identity]


RecordValidator = schema_validators.extend(
    Draft202012Validator, type_checker=Draft202012Validator.TYPE_CHECKER.redefine("integer", lambda checker, value: type(value) is int))
VALIDATORS = {}


def cached_validator(registry, schema):
    identity = (id(registry), json.dumps(schema, sort_keys=True))
    cached = VALIDATORS.get(identity)
    if cached is None or cached[0] is not registry:
        cached = (registry, RecordValidator(schema, registry=registry))
        VALIDATORS[identity] = cached
    return cached[1]


def one(base, index, value):
    out = copy.deepcopy(base)
    if out[index] == value:
        raise AssertionError(f"mutation at {index} keeps its value")
    out[index] = value
    return out


def registry_of(fx):
    return K.Registry(fx["owner_recipes"], fx["protected_slots"])


def base_inputs(fx):
    data = fx["vectors"]
    tuples = data["root_tuples"]
    p, b, z = tuples["p"], tuples["b"], tuples["z"]
    records = data["records"]
    s1 = K.effect_subject("bash.exec", "bash", "greet", ["process", "/bin/sh"], "repo", "wt",
                          K.roots("11", [p]), data["command_detail"])
    s2 = K.effect_subject("file.read", "read", "check", ["file", "b", "/books/a"], None, None,
                          K.roots("11", [b]), ["read"])
    s3 = K.rule_subject("rule.exact", K.rule_axis(["tools"], "exact", "bash"), "git *", "allow", None, None)
    return p, b, z, records, s1, s2, s3


def check_vectors(report, fx):
    report.section("vectors")
    data = fx["vectors"]
    expected = data["expected"]
    p, b, z, records, s1, s2, s3 = base_inputs(fx)
    e1, e2, e3, e3c, e4 = (records[name] for name in ("e1", "e2", "e3", "e3c", "e4"))

    def row_values(name, out, sh=None):
        row = expected[name]
        actual = ([sh] if "sh" in row else []) + [out[0], out[1]] + ([out[2]] if "wire" in row else [])
        wanted = ([row["sh"]] if "sh" in row else []) + [row["raw_length"], row["wire_length"]] + (
            [row["wire"]] if "wire" in row else [])
        report.equal(actual, wanted, name)

    def show(name, record, subject, chat=False):
        full = K.bind(record, subject)
        row_values(name, K.key(full), full["sh"])
        if chat:
            alt = dict(full, r="R9")
            report.ok(K.key(full)[2] != K.key(alt)[2] and K.key(K.drop_run(full)) == K.key(K.drop_run(alt)),
                      name + " differs by run only before projection and not after")
            row_values(name + "-R9", K.key(alt))
            row_values(name + "-P", K.key(K.drop_run(full)))
        return full

    def check(label, base, record, subject):
        other = K.bind(record, subject)
        report.ok(K.key(base)[2] != K.key(other)[2], label + " changes the key")
        if "r" in base:
            report.ok(K.key(dict(base, r="R9"))[2] != K.key(dict(other, r="R9"))[2], label + " changes the R9 key")
            report.ok(K.key(K.drop_run(base))[2] != K.key(K.drop_run(other))[2], label + " changes the projection")
        row_values(label, K.key(other), other["sh"])
        return other

    a1 = show("E1", e1, s1, True)
    a2 = show("E2", e2, s2, True)
    a3 = show("E3", e3, s3)
    a3c = show("E3C", e3c, s3)
    a4 = show("E4", e4, s1, True)
    check("purpose", a1, e1, one(s1, 3, "verify"))
    check("target", a2, e2, one(s2, 4, ["file", "b", "/books/c"]))
    check("action", a3, e3, one(s3, 4, "ask"))
    check("kind", a3c, dict(e3c, ck="execution_host"), s3)
    pair = one(s2, 7, K.roots("11", [b, z]))
    two = check("add-root", a2, e2, pair)
    check("second-root", two, e2, one(pair, 7, K.roots("11", [b, one(z, 2, "y")])))
    check("grant", two, e2, one(pair, 7, K.roots("11", [b, one(z, 4, "gz2")])))
    check("revision", two, e2, one(pair, 7, K.roots("11", [b, one(z, 6, "3")])))
    report.equal(K.J(pair), K.J(one(s2, 7, K.roots("11", [z, b]))), "root input order is immaterial")
    check("worktree", a1, e1, one(s1, 6, "wt2"))
    for code, value in {"rb": "none", "ap": "policy", "ra": "V", "ri": "Q2", "ei": "I2", "m": "plan"}.items():
        report.ok(K.key(a2)[2] != K.key(dict(a2, **{code: value}))[2], "E2 changes with " + code)
    for size in (255, 256, 257, 261, 262):
        grown = dict(a1, t="T" * (size - K.key(a1)[0] + 1))
        report.equal(K.key(grown)[:2], (size, size if size <= 256 else 81), f"thread growth to {size}")
        del grown["r"]
        report.equal(K.key(grown)[:2], (size - 5, size - 5 if size - 5 <= 256 else 81),
                     f"projection of thread growth to {size}")
    empty = one(one(s2, 4, ["file", None, "/home/user/manual"]), 7, K.roots("11", []))
    a0 = show("empty", e2, empty)
    check("empty-revision", a0, e2, one(empty, 7, K.roots("12", [])))
    report.ok(K.key(a0) != K.key(K.bind(e2, one(empty, 7, None))), "null roots differ from the empty set")
    extra = [["H", "E", str(i), K.H(K.J(["root", str(i)])), "g" + str(i), "granted_directory", "1", "read"]
             for i in range(9999)]
    many = K.roots("11", [p] + extra)
    large = show("many", e1, one(s1, 7, many), True)
    report.ok(K.key(a1)[:2] == K.key(large)[:2] == (248, 248) and a1["sh"] != large["sh"],
              "one root and 10,000 roots keep the same key length with different digests")
    report.ok(len(many[2]) == 10000 and many[2][-1] == p, "the last sorted tuple is p")
    report.equal(K.bind(e1, one(s1, 7, K.roots("11", list(reversed(many[2]))))), large, "reordering 10,000 roots")
    for index, value in enumerate(["H2", "E2", "p2", K.H(b"changed"), "gp2", "granted_directory", "8", "read"]):
        changed = K.bind(e1, one(s1, 7, K.roots("11", extra + [one(p, index, value)])))
        report.ok(changed["sh"] != large["sh"], f"last tuple field {index} changes sh among 10,000")
    report.refused(lambda: K.roots("11", [p, p]), "duplicate_root_tuple", "duplicate tuple refused")
    report.refused(lambda: K.roots("11", [p, one(p, 7, "read")]), "conflicting_root_tuple", "conflicting tuple refused")
    report.refused(lambda: K.roots("11", [p, one(one(p, 4, "gp9"), 3, K.H(b"other"))]), "conflicting_root_tuple",
                   "conflicting digest for one root refused")
    for bad in ("011", "1.0", "-1", "", 11, "x"):
        report.refused(lambda bad=bad: K.roots(bad, []), "unverifiable_revision", f"set revision {bad!r} refused")
    report.refused(lambda: K.roots("11", [one(p, 6, "07")]), "unverifiable_revision", "grant revision refused")
    report.refused(lambda: K.roots("11", [one(p, 6, None)]), "unverifiable_revision", "missing grant revision refused")
    report.refused(lambda: K.roots("11", [one(p, 3, "ABC")]), "root_digest", "invalid root digest refused")
    report.refused(lambda: K.roots("11", [p], host="H", environment="E9"), "root_context_mismatch",
                   "root outside the authenticated context refused")
    report.ok(K.roots(None, []) != K.roots("0", []), "null set revision differs from revision 0")
    report.refused(lambda: K.roots(None, [p], set_only=True), "set_only_without_revision",
                   "set-only versioning without a set revision refused")
    report.ok(len(K.key(a1)[2]) == 248 and len(K.key(a4)[2]) == 81, "readable and overflow tiers")
    return {"a1": a1, "a2": a2, "a3": a3, "a3c": a3c, "a4": a4, "s1": s1, "s2": s2, "s3": s3, "p": p, "e1": e1}


def check_serializer(report, fx, base):
    report.section("serializer")
    a1 = base["a1"]
    for text, wanted in fx["serializer"]["escapes"]:
        report.equal(K.escape(text), wanted, "escape " + repr(text))
        report.equal(K.unescape(wanted), text, "unescape " + repr(wanted))
    for bad, code in fx["serializer"]["refused_escapes"]:
        report.refused(lambda bad=bad: K.unescape(bad), code, "refuse escape " + repr(bad))
    for value in ("a:b", "a.b", "a_b", "a b", "a\nb", "é", "_3a", "__"):
        record = dict(a1, t=value)
        wire = K.key(record)[2]
        report.equal(K.parse(wire)["t"], value, "round trip of " + repr(value))
        report.ok(":" not in K.escape(value) and K.escape(value).count(".") == value.count("."),
                  "separator escaping of " + repr(value))
    for value, code in ((["a"], "non_scalar_member"), ({"a": 1}, "non_scalar_member"), (7, "non_scalar_member"),
                        (True, "non_scalar_member"), (None, "non_scalar_member"), ("", "empty_member"),
                        ("\ud800", "lone_surrogate")):
        report.refused(lambda value=value: K.key(dict(a1, t=value)), code, "refuse member value " + repr(value))
    report.refused(lambda: K.key(dict(a1, zz="x")), "unregistered_member", "unregistered member refused")
    report.refused(lambda: K.key(dict(a1, rh="x")), "unregistered_member", "rh member refused")
    report.refused(lambda: K.key({k: v for k, v in a1.items() if k != "s"}), "scope_project_mismatch",
                   "Project without s refused")
    report.refused(lambda: K.key(dict(a1, k="application")), "scope_project_mismatch", "application with s refused")
    report.refused(lambda: K.key(dict(a1, k="app")), "scope_kind", "unknown scope kind refused")
    report.refused(lambda: K.key({k: v for k, v in a1.items() if k != "c"}), "computer_pair", "ck without c refused")
    report.refused(lambda: K.key(dict(a1, ck="desktop")), "computer_kind", "unknown Computer kind refused")
    report.refused(lambda: K.key({k: v for k, v in a1.items() if k != "sh"}), "core_member_missing", "missing sh")
    report.refused(lambda: K.key(dict(a1, sh="A" * 64)), "subject_digest", "uppercase digest refused")
    wire = K.key(a1)[2]
    report.equal(K.parse(wire), a1, "readable wire parses to its record")
    report.refused(lambda: K.parse("v.2:" + wire[4:]), "unknown_version", "unknown version refused")
    report.refused(lambda: K.parse(wire.replace(":s.P:", ":s.P:s.Q:", 1)), "repeated_member", "repeated code refused")
    swapped = wire.replace("k.project:s.P", "s.P:k.project", 1)
    report.refused(lambda: K.parse(swapped), "reordered_member", "reordered codes refused")
    report.refused(lambda: K.parse(wire.replace("ak.assistant__agent", "ak.assistant_5fagent")), "over_escape",
                   "over-escaped underscore refused")
    report.refused(lambda: K.parse(wire.replace("t.T", "t._54")), "over_escape", "over-escaped letter refused")
    report.refused(lambda: K.parse(wire.replace("t.T", "t._3A")), "malformed_escape", "uppercase hex refused")
    report.refused(lambda: K.parse(wire.replace("t.T", "t._c3")), "malformed_utf8", "malformed UTF-8 refused")
    report.refused(lambda: K.parse(wire.replace("t.T", "t")), "malformed_pair", "pair without dot refused")
    report.refused(lambda: K.parse("v.1:k.project:s.P:rh." + "0" * 64), "reserved_rh", "rh outside overflow refused")
    report.refused(lambda: K.parse("v.1:k.project:rh." + "0" * 63), "reserved_rh", "short rh refused")
    report.refused(lambda: K.parse("v.1:k.application:rh." + "0" * 64 + "0"), "reserved_rh", "long overflow refused")
    report.refused(lambda: K.parse(wire + "\n"), "wire_grammar", "terminal LF refused")
    report.refused(lambda: K.parse("_" + wire), "wire_grammar", "leading underscore refused")
    overflow = K.key(base["a4"])[2]
    report.equal(K.parse(overflow), {"overflow": True, "k": "project", "rh": overflow.rsplit(".", 1)[1]},
                 "overflow wire never parses into a member map")
    report.refused(lambda: K.verify(dict(base["a4"], t="other"), overflow), "key_map_mismatch",
                   "overflow verification needs the exact map")
    short = dict(a1)
    forged = "v.1:k.project:rh." + K.H(K.readable(short).encode("ascii"))
    report.refused(lambda: K.verify(short, forged), "key_map_mismatch", "overflow refused when readable fits")
    report.equal(len(K.key(dict(base["a2"], k="application"))[2]), 85, "application overflow length")


def check_effects(report, fx, base):
    report.section("owner_effects")
    registry = registry_of(fx)
    recipe = fx["owner_recipes"][0]
    owner = K.owner_effect(registry, recipe["schema_id"], recipe["edition"], recipe["recipe_id"], b"owner-bytes")
    report.ok(owner[4] == K.H(b"owner-bytes"), "owner route digests owner bytes")
    for index, label in ((1, "schema id"), (2, "edition"), (3, "recipe id")):
        changed = list(owner)
        changed[index] = changed[index] + "-other"
        report.ok(K.J(changed) != K.J(owner), "owner " + label + " changes the commitment")
        report.refused(lambda changed=changed: K.owner_tuple(registry, changed), "unregistered_owner_recipe",
                       "unregistered owner " + label + " refused")
    report.ok(K.owner_effect(registry, recipe["schema_id"], recipe["edition"], recipe["recipe_id"], b"owner-bytes2")
              != owner, "owner bytes change the commitment")
    accepted = owner_identity_variants(fx, recipe)
    for field, row in accepted["variants"].items():
        identity = (row["schema_id"], row["edition"], row["recipe_id"])
        first = K.owner_effect(accepted["registry"], recipe["schema_id"], recipe["edition"], recipe["recipe_id"],
                               b"owner-bytes")
        second = K.owner_effect(accepted["registry"], *identity, b"owner-bytes")
        report.equal(tuple(second[1:4]), identity, "accepted owner " + field + " reaches the encoder output")
        report.ok(K.J(first) != K.J(second), "accepted owner " + field + " alone changes the commitment")
        report.ok(effect_key(base, first) != effect_key(base, second),
                  "accepted owner " + field + " alone changes the derived key")
    report.refused(lambda: K.owner_effect(registry, "pm.unknown.v1", "1", "r1", b"x"), "unregistered_owner_recipe",
                   "nonregistered owner route refused")
    report.refused(lambda: K.fields_effect(registry, recipe["domain"], recipe["operation"], []),
                   "registered_recipe_required", "fields route refused where an owner recipe is registered")
    base_pairs = [["name", ["s", "x"]], ["count", ["i", "3"]], ["flag", ["b", "true"]], ["gone", ["null"]],
                  ["items", ["list", [["s", "a"], ["s", "b"]]]], ["tags", K.typed_set([["s", "q"], ["s", "p"]])],
                  ["nested", ["map", K.sorted_pairs([["z", ["s", "1"]], ["y", ["null"]]])]]]
    fields = K.fields_effect(registry, "scm", "inspect", base_pairs)
    report.equal(fields, K.fields_effect(registry, "scm", "inspect", list(reversed(base_pairs))),
                 "field input order is immaterial")
    report.equal(K.typed_set([["s", "q"], ["s", "p"]]), K.typed_set([["s", "p"], ["s", "q"]]),
                 "set input order is immaterial")
    variants = {
        "owner domain": K.fields_effect(registry, "scm2", "inspect", base_pairs),
        "operation": K.fields_effect(registry, "scm", "inspect2", base_pairs),
        "field name": K.fields_effect(registry, "scm", "inspect", [["name2", ["s", "x"]]] + base_pairs[1:]),
        "type tag": K.fields_effect(registry, "scm", "inspect", [["name", ["i", "0"]]] + base_pairs[1:]),
        "value": K.fields_effect(registry, "scm", "inspect", [["name", ["s", "y"]]] + base_pairs[1:]),
        "omitted versus explicit null": K.fields_effect(registry, "scm", "inspect",
                                                         [pair for pair in base_pairs if pair[0] != "gone"]),
        "empty versus null": K.fields_effect(registry, "scm", "inspect",
                                             [pair if pair[0] != "gone" else ["gone", ["s", ""]] for pair in base_pairs]),
        "nesting": K.fields_effect(registry, "scm", "inspect",
                                   [pair if pair[0] != "nested" else ["nested", ["list", [pair[1]]]] for pair in base_pairs]),
        "list order": K.fields_effect(registry, "scm", "inspect",
                                      [pair if pair[0] != "items" else ["items", ["list", [["s", "b"], ["s", "a"]]]]
                                       for pair in base_pairs]),
        "set membership": K.fields_effect(registry, "scm", "inspect",
                                          [pair if pair[0] != "tags" else ["tags", K.typed_set([["s", "p"]])]
                                           for pair in base_pairs]),
    }
    for label, changed in variants.items():
        report.ok(K.J(changed) != K.J(fields), "fields " + label + " changes the commitment")
        report.ok(effect_key(base, changed) != effect_key(base, fields), "fields " + label + " changes the derived key")
    for label, first, second in (("typed", ["s", "0"], ["i", "0"]), ("native", K.native("0"), K.native(0))):
        as_string = K.fields_effect(registry, "scm", "inspect", [["name", first]] + base_pairs[1:])
        as_integer = K.fields_effect(registry, "scm", "inspect", [["name", second]] + base_pairs[1:])
        report.ok(K.J(as_string) != K.J(as_integer), "fields " + label + " string 0 versus integer 0 changes the commitment")
        report.ok(effect_key(base, as_string) != effect_key(base, as_integer),
                  "fields " + label + " string 0 versus integer 0 changes the derived key")
    equivalent_owner = K.owner_effect(registry, recipe["schema_id"], recipe["edition"], recipe["recipe_id"],
                                      K.stored_bytes({"name": "x"}))
    equivalent_fields = K.fields_effect(registry, "scm", "inspect", [["name", ["s", "x"]]])
    report.ok(K.J(equivalent_owner) != K.J(equivalent_fields), "owner and fields routes stay distinct")
    report.refused(lambda: K.fields_effect(registry, "scm", "inspect", [["a", ["s", "1"]], ["a", ["s", "2"]]]),
                   "duplicate_field_name", "duplicate field name refused")
    report.refused(lambda: K.native(1.5), "lossy_conversion", "float refused as lossy")
    report.refused(lambda: K.native(b"x"), "lossy_conversion", "bytes refused as lossy")
    report.refused(lambda: K.typed(["f", "1.0"]), "unsupported_type", "unsupported type refused")
    report.refused(lambda: K.typed(["i", "01"]), "typed_integer", "non-canonical integer refused")
    report.refused(lambda: K.typed(["i", "-0"]), "typed_integer", "negative zero refused")
    report.refused(lambda: K.typed_set([["s", "a"], ["s", "a"]]), "duplicate_set_member", "duplicate set member")
    report.refused(lambda: K.typed(["set", [["s", "b"], ["s", "a"]]]), "unsorted_set", "unsorted set refused")
    report.equal(K.native({"b": 1, "a": [True, None]}),
                 ["map", [["a", ["list", [["b", "true"], ["null"]]]], ["b", ["i", "1"]]]], "native typing")
    report.section("protected")
    leaf = K.protected_leaf(registry, "discover_paths", ["query_text"], "fields.v1", ["s", "exact query"])
    report.equal(leaf[4], K.protected_digest("discover_paths", ["query_text"], "fields.v1", ["s", "exact query"]),
                 "protected leaf digest")
    report.ok(K.protected_digest("discover_paths2", ["query_text"], "fields.v1", ["s", "exact query"]) != leaf[4],
              "protected domain changes the digest")
    report.ok(K.protected_digest("discover_paths", ["query"], "fields.v1", ["s", "exact query"]) != leaf[4],
              "protected path changes the digest")
    report.ok(K.protected_digest("discover_paths", ["query_text"], "owner.v1", ["s", "exact query"]) != leaf[4],
              "protected codec changes the digest")
    report.refused(lambda: K.protected_leaf(registry, "discover_paths", ["query_text"], "owner.v1", ["s", "q"]),
                   "protected_codec", "unregistered codec for a slot refused")
    report.refused(lambda: K.protected_leaf(registry, "discover_paths", ["hidden"], "fields.v1", ["s", "q"]),
                   "unregistered_protected_slot", "unregistered protected slot refused")
    good = K.attestation(leaf, "fields.v1", "3", "source-a", "req-1")
    report.equal(K.verify_attestation(good), leaf, "valid attestation verifies")
    for field, value in (("integrity", "0" * 64), ("source", "source-b"), ("owner_revision", "4"),
                         ("leaf", leaf[:4] + ["0" * 64]), ("request_id", "req-2")):
        bad = dict(good, **{field: value})
        report.refused(lambda bad=bad: K.verify_attestation(bad), "attestation_invalid",
                       "attestation fails when " + field + " changes")
    twin = K.attestation(leaf, "fields.v1", "3", "source-a", "req-1")
    twin["integrity"] = "f" * 64
    report.refused(lambda: compare_leaves(good, twin), "attestation_invalid",
                   "invalid attestation fails before comparison even with a matching digest")
    report.section("discovery")
    disc = discovery_cases(registry, base)
    report.ok(disc["req-1"][0] != disc["req-2"][0], "receipt digests differ across request IDs")
    report.ok(disc["req-1"][1] == disc["req-2"][1], "equal query effects give equal keys across request IDs")
    report.ok(disc["req-2"][1] != disc["whitespace"][1], "changed whitespace changes the key")
    report.ok(disc["req-2"][1] != disc["hidden"][1], "changed hidden path changes the key")
    report.ok(len(disc["long"][1][2]) == len(disc["req-2"][1][2]), "a long protected subject keeps the key length")
    report.ok(all(row[2] for row in disc.values()), "no raw protected material at rest")


def owner_identity_variants(fx, recipe):
    variants = {}
    for field in ("schema_id", "edition", "recipe_id"):
        variants[field] = dict(recipe, **{field: recipe[field] + ".alt" if field != "edition" else str(int(recipe[field]) + 1),
                                          "operation": recipe["operation"] + "." + field})
    rows = list(fx["owner_recipes"]) + list(variants.values())
    return {"registry": K.Registry(rows, fx["protected_slots"]), "variants": variants}


def effect_key(base, effect):
    subject = K.effect_subject("scm.effect", "scm", "verify", ["repo", "r"], "repo", "wt", K.roots("11", [base["p"]]),
                               ["effect", effect])
    return K.key(K.bind(dict(base["e1"], to="scm", f="effect"), subject))[2]


def compare_leaves(first, second):
    return K.verify_attestation(first) == K.verify_attestation(second)


def discovery_cases(registry, base):
    p, e1 = base["p"], base["e1"]
    op = "discover_paths"

    def run(rid, query, hidden="/hidden/item"):
        record = dict(e1, to=op, f=op)
        context = K.fields_effect(registry, "discovery", "current_context",
                                  [["path", K.protected_leaf(registry, op, ["current_context", "path"], "fields.v1",
                                                             ["s", hidden])]])
        detail = [op, "client", "agent_tool", K.protected_leaf(registry, op, ["query_text"], "fields.v1", ["s", query]),
                  "verification", ["i", "5"], ["i", "50"], context,
                  K.fields_effect(registry, "discovery", "policy_context", []), "redacted"]
        subject = K.effect_subject(op, op, "verify", ["discovery", None, None, "file"], "repo", "wt",
                                   K.roots("11", [p]), detail)
        receipt = K.H(K.J([rid, query]))
        saved = K.stored_bytes([rid, receipt, record, subject])
        clean = query.encode("utf-8") not in saved and hidden.encode("utf-8") not in saved
        _, stored_receipt, stored_record, stored_subject = json.loads(saved)
        rebuilt = K.bind(stored_record, stored_subject)
        return stored_receipt, K.key(rebuilt), clean and rebuilt == K.bind(record, subject)

    return {"req-1": run("req-1", "exact query"), "req-2": run("req-2", "exact query"),
            "whitespace": run("req-2", "exact query "), "hidden": run("req-2", "exact query", "/hidden/other"),
            "long": run("req-3", "q" * 10000)}


WEB_GRANT_REGISTRATION = "AS-EC-29"
WEB_FOLLOW_REGISTRATION = "AS-EC-28"
ISSUANCE_MEMBERS = ("applicability", "attestations", "chat", "declaration", "epoch", "key", "lifetime", "map", "ref", "registration",
                    "scope_ref", "subject", "surface")
LIVE_MEMBERS = ("chat", "declaration", "epoch", "issuance", "lifetime", "live", "surface")


@shared_validator("web_issuance")
def web_issuance(session):
    if not (isinstance(session, dict) and isinstance(session.get("store"), dict) and isinstance(session.get("approvals"), dict)
            and isinstance(session.get("live"), dict)):
        raise K.Refused("session_invalid")
    live = session["live"]
    if sorted(live) != list(LIVE_MEMBERS) or type(live["live"]) is not bool or not nonempty_text(live["issuance"]):
        raise K.Refused("live_invalid")
    record = session["store"].get(live["issuance"])
    if record is None:
        raise K.Refused("issuance_missing")
    if not isinstance(record, (bytes, bytearray)) or K.H(bytes(record)) != live["issuance"]:
        raise K.Refused("issuance_mismatch")
    binding = decode_record(record, "issuance")
    if not (isinstance(binding, dict) and sorted(binding) == list(ISSUANCE_MEMBERS) and binding["registration"] == WEB_GRANT_REGISTRATION
            and isinstance(binding["map"], dict) and isinstance(binding["subject"], list) and len(binding["subject"]) == 9
            and isinstance(binding["declaration"], dict)):
        raise K.Refused("issuance_invalid")
    if K.stored_bytes(binding) != bytes(record):
        raise K.Refused("issuance_noncanonical")
    return binding, live


class Web:
    def __init__(self, fx, registry, base, root):
        web = fx["web"]
        self.domains = web["domains"]
        self.args = web["args"]
        self.scope_defaults = web["scope_defaults"]
        self.read_actions = set(web["host_scoped_read_actions"])
        self.non_read_actions = set(web["classified_non_read_actions"])
        self.wrappers = {tool: schema for tool, schema in web["batch_wrapper_arguments"].items() if tool != "source"}
        self.batch_only = {name for schema in self.wrappers.values() for name in schema["properties"]}
        self.batch_counts = {tool: tuple(limits) for tool, limits in web["batch_url_counts"].items() if tool != "source"}
        self.follow_on = {tool: tuple(tools) for tool, tools in web["follow_on_tools"].items() if tool != "source"}
        self.registry = registry
        self.record = base["e1"]
        self.root_frame = K.roots("11", [base["p"]])
        contracts = load_json(root, WEB_CONTRACTS)
        schema = {"$schema": contracts["$schema"], "$ref": "#/$defs/WebActionInput", "$defs": contracts["$defs"]}
        self.validator = Draft202012Validator(schema, registry=resources.with_shared(root=root))
        self.attested = {}

    def evidence_of(self, inv, registration):
        m, s, _ = inv
        row = current_rules(registration).rows[registration]
        record = {code: value for code, value in m.items() if code != "sh"} if isinstance(m, dict) else m
        applicability = (producer_applicability(row, record, s) if isinstance(record, dict) and isinstance(s, list) and s
                         and s[0] in ("effect.v1", "rule.v1") and len(s) in (7, 9) else {"members": {}, "subject": []})
        return {"applicability": applicability, "attestations": copy.deepcopy(self.attested.get(K.H(K.J(s)) if isinstance(s, list) else "", []))}

    def invocation(self, tool, run, hosts, value, actor="A", override=None, wrong=False, actions=None, extra=()):
        base = tool.removeprefix("batch_")
        op = override or WEB_OPERATION[base]

        def member(host):
            axis = base + ":" + self.domains[host] if base in DOMAIN_KEYED else base
            exact = (K.protected_leaf(self.registry, base, ["query"], "fields.v1", ["s", value])
                     if host is None else host + value)
            return ["web", "incorrect" if wrong else axis, host, exact]

        members = [member(host) for host in hosts]
        batch = base != tool
        axis, target = (tool, ["web-batch", members]) if batch else (members[0][1], members[0])
        args = copy.deepcopy(self.args[base])
        if actions is not None:
            args.append(["actions", K.native(actions)])
        args.extend(copy.deepcopy(list(extra)))
        if batch:
            args = copy.deepcopy(self.args["batch"]) + args
        detail = [op, K.fields_effect(self.registry, "web", op, args)]
        subject = K.effect_subject(op, axis, "study", target, "repo", "wt", self.root_frame, detail)
        record = dict(self.record, to=tool, f=op, r=run, a=actor)
        leaves = protected_leaves(subject)
        if leaves:
            self.attested[K.H(K.J(subject))] = [K.attestation(leaf, leaf[3], "1", base + ".admission", "req-" + run) for leaf in leaves]
        return K.bind(record, subject), subject, K.H(K.J(target))

    @staticmethod
    def target_members(target, batch):
        if batch:
            if not (isinstance(target, list) and len(target) == 2 and target[0] == "web-batch" and isinstance(target[1], list)):
                return None
            members = target[1]
        else:
            members = [target]
        if not all(isinstance(member, list) and len(member) == 4 and member[0] == "web" for member in members):
            return None
        return members

    def valid(self, inv):
        m, s, ref = inv
        tool = m.get("to")
        if not (isinstance(tool, str) and isinstance(s, list) and len(s) == 9 and s[0] == "effect.v1" and isinstance(s[8], list)
                and len(s[8]) == 2 and isinstance(s[8][1], list) and len(s[8][1]) == 4 and s[8][1][0] == "fields" and s[8][1][1] == "web"):
            return False
        target = s[4]
        base = tool.removeprefix("batch_")
        if base not in WEB_OPERATION or (base != tool and tool not in self.batch_counts):
            return False
        op = "read" if base == "webfetch" else base.removeprefix("web")
        if not (m.get("f") == s[1] == s[8][0] == s[8][1][2] == op and m.get("sh") == K.H(K.J(s)) and ref == K.H(K.J(target))):
            return False
        members = self.target_members(target, base != tool)
        if members is None or s[2] != (tool if base != tool else target[1]):
            return False
        if base != tool:
            low, high = self.batch_counts[tool]
            if not low <= len(members) <= high:
                return False
        for _, axis, host, url in members:
            if (host is None) != (op == "search"):
                return False
            if host is None:
                if not self.search_leaf(base, url) or axis != base:
                    return False
                continue
            if not isinstance(host, str) or host not in self.domains or not isinstance(url, str):
                return False
            suffix = "" if op == "read" else ":" + self.domains[host]
            if axis != base + suffix or not self.on_host(url, host):
                return False
        return True

    def search_leaf(self, base, exact):
        return (isinstance(exact, list) and len(exact) == 5 and exact[0] == "protected.v1" and exact[1] == base
                and exact[2] == ["query"] and (base, ("query",)) in self.registry.slots)

    def wrapper_failure(self, inv):
        m, s, _ = inv
        tool = m["to"]
        pairs = s[8][1][3]
        if not tool.startswith("batch_"):
            return None
        schema = self.wrappers.get(tool)
        if schema is None:
            return "wrapper_invalid"
        supplied = {name: K.to_native(value) for name, value in pairs if name in self.batch_only}
        return "wrapper_invalid" if list(Draft202012Validator(schema).iter_errors(supplied)) else None

    def member_failure(self, inv):
        if self.wrapper_failure(inv):
            return True
        return any(list(self.validator.iter_errors(effect)) for _, effect in self.member_effects(inv))

    def grant_failure(self, inv):
        if not self.valid(inv):
            return "grant_invalid"
        if self.member_failure(inv):
            return "grant_member_invalid"
        effects = self.member_effects(inv)
        if inv[0]["to"].startswith("batch_") and any(self.classify(host, effect) != "host_scoped_read" for host, effect in effects):
            return "grant_not_host_scoped_read"
        return None

    def admission(self, inv):
        if not self.valid(inv):
            return "admission_invalid"
        if self.member_failure(inv):
            return "member_invalid"
        return None

    SEARCH_QUERY = "protected-query-leaf"

    def member_effects(self, inv):
        m, s, _ = inv
        base = m["to"].removeprefix("batch_")
        target = s[4]
        members = target[1] if target[0] == "web-batch" else [target]
        wrapper = self.batch_only if base != m["to"] else set()
        arguments = {name: K.to_native(value) for name, value in s[8][1][3] if name not in wrapper}
        out = []
        for _, _, host, exact in members:
            effect = {"web_operation": s[1], "tool_id": base, **arguments}
            if host is not None:
                effect["root_url" if base in ("webcrawl", "webmap") else "url"] = exact
            elif self.search_leaf(base, exact):
                effect["query"] = self.SEARCH_QUERY
            out.append((host, effect))
        return out

    def declaration(self, source, sites, allowed, tiers=("always_allowed",), arguments=None):
        if not set(allowed) <= set(self.follow_on[source]):
            raise ValueError("follow-on tools outside the issuing tool's classes: " + source)
        tools = {tool.removeprefix("batch_") for tool in allowed} | {source.removeprefix("batch_")}
        declared = {tool: copy.deepcopy(self.args[tool]) for tool in sorted(tools)}
        if any(tool.startswith("batch_") for tool in list(allowed) + [source]):
            declared["batch"] = copy.deepcopy(self.args["batch"])
        declared.update(copy.deepcopy(arguments or {}))
        base = source.removeprefix("batch_")
        if base in self.SCOPED:
            for follow in self.SCOPED:
                if follow != base and follow in declared and follow not in (arguments or {}):
                    declared[follow] = self.carried_scope(base, declared[base])
        return {"tool": source, "allowed": list(allowed), "origins": list(sites),
                "domains": sorted({self.domains[h] for h in sites if h}), "tiers": list(tiers),
                "arguments": {tool: K.sorted_pairs(pairs) for tool, pairs in declared.items()}}

    def own_arguments(self, tool, subject):
        own = [[name, copy.deepcopy(value)] for name, value in subject[8][1][3] if name != "actions"]
        if not tool.startswith("batch_"):
            return own, []
        return [pair for pair in own if pair[0] not in self.batch_only], [pair for pair in own if pair[0] in self.batch_only]

    def declaration_for(self, grant, allowed, tiers=("always_allowed",), arguments=None):
        tool = grant[0]["to"]
        member, batch = self.own_arguments(tool, grant[1])
        bound = {tool.removeprefix("batch_"): member, **({"batch": batch} if tool.startswith("batch_") else {})}
        return self.declaration(tool, self.grant_origins(grant[1]), allowed, tiers, dict(arguments or {}, **bound))

    def grant_origins(self, subject):
        target = subject[4]
        hosts = []
        for _, _, host, _ in (target[1] if target[0] == "web-batch" else [target]):
            if host not in hosts:
                hosts.append(host)
        return hosts

    DECLARATION_MEMBERS = ("allowed", "arguments", "domains", "origins", "tiers", "tool")

    @staticmethod
    def declaration_shape_failure(declaration):
        if not isinstance(declaration, dict) or sorted(declaration) != list(Web.DECLARATION_MEMBERS):
            return "declaration_invalid"
        lists = [declaration[name] for name in ("allowed", "domains", "origins", "tiers")]
        if not nonempty_text(declaration["tool"]) or not all(isinstance(items, list) for items in lists):
            return "declaration_invalid"
        if not all(nonempty_text(item) for item in declaration["allowed"] + declaration["domains"] + declaration["tiers"]):
            return "declaration_invalid"
        if not all(item is None or nonempty_text(item) for item in declaration["origins"]):
            return "declaration_invalid"
        arguments = declaration["arguments"]
        if not isinstance(arguments, dict) or not all(nonempty_text(name) for name in arguments):
            return "declaration_invalid"
        try:
            for pairs in arguments.values():
                K.canonical_pairs(pairs)
        except K.Refused as error:
            return error.code
        return None

    @shared_validator("web_declaration")
    def declaration_mismatch(self, grant, subject, declaration):
        tool = grant["to"]
        shape = self.declaration_shape_failure(declaration)
        if shape:
            return shape
        if declaration["tool"] != tool:
            return "declaration_grant_mismatch"
        if not set(declaration["allowed"]) <= set(self.follow_on.get(tool, ())):
            return "follow_on_class_not_permitted"
        origins = self.grant_origins(subject)
        if declaration["origins"] != origins or declaration["domains"] != sorted({self.domains[h] for h in origins if h}):
            return "declaration_grant_mismatch"
        member, batch = self.own_arguments(tool, subject)
        if declaration["arguments"].get(tool.removeprefix("batch_")) != K.sorted_pairs(member):
            return "declaration_grant_mismatch"
        if tool.startswith("batch_") and declaration["arguments"].get("batch") != K.sorted_pairs(batch):
            return "declaration_grant_mismatch"
        if declaration["tiers"] != self.grant_tiers((grant, subject, None)):
            return "declaration_tier_mismatch"
        own = {name: K.to_native(value) for name, value in member}
        for follow, pairs in declaration["arguments"].items():
            declared = {name: K.to_native(value) for name, value in pairs}
            if follow == "webfetch" and set(declared.get("formats", [])) & self.SESSION_FORMATS and "session_granted" not in declaration["tiers"]:
                return "declaration_tier_mismatch"
            if tool in self.SCOPED and follow in self.SCOPED and not self.scope_arguments_hold(own, tool, declared, follow):
                return "declaration_widens_grant"
        return None

    SESSION_FORMATS = {"pdf", "screenshot"}
    SCOPED = ("webcrawl", "webmap")
    PATH_ARGUMENTS = ("include_paths", "exclude_paths")
    LIMIT_ARGUMENTS = ("max_depth", "max_pages")

    def grant_tiers(self, inv):
        effects = self.member_effects(inv)
        needs = any(set(effect.get("formats", [])) & self.SESSION_FORMATS for _, effect in effects if effect["tool_id"] == "webfetch")
        needs = needs or any(action.get("action_type") not in self.read_actions for _, effect in effects for action in effect.get("actions", []))
        return ["always_allowed", "session_granted"] if needs else ["always_allowed"]

    def scope_arguments_hold(self, granted, grant_tool, follow, follow_tool):
        for name in self.PATH_ARGUMENTS:
            if follow.get(name, []) != granted.get(name, []):
                return False
        for name in self.LIMIT_ARGUMENTS:
            limit = granted.get(name, self.scope_defaults[grant_tool][name])
            value = follow.get(name, self.scope_defaults[follow_tool][name])
            if type(limit) is not int or type(value) is not int or value > limit:
                return False
        same_origin = granted.get("same_origin_only", self.scope_defaults[grant_tool]["same_origin_only"])
        return same_origin is not True or follow.get("same_origin_only", self.scope_defaults[follow_tool]["same_origin_only"]) is True

    def carried_scope(self, tool, pairs):
        granted = {name: K.to_native(value) for name, value in pairs}
        effective = [[name, K.native(granted[name])] for name in self.PATH_ARGUMENTS if name in granted]
        return effective + [[name, K.native(granted.get(name, self.scope_defaults[tool][name]))]
                            for name in self.LIMIT_ARGUMENTS + ("same_origin_only",)]

    def issue(self, grant, declaration, chat="chat-1", epoch=1, lifetime="life-1", surface="assistant_chat"):
        failure = self.grant_failure(grant)
        if failure:
            raise K.Refused(failure, grant[0]["to"])
        mismatch = self.declaration_mismatch(grant[0], grant[1], declaration)
        if mismatch:
            raise K.Refused(mismatch, declaration.get("tool"))
        return self.session_of(grant, declaration, chat, epoch, lifetime, surface)

    def session_of(self, grant, declaration, chat, epoch, lifetime, surface="assistant_chat"):
        evidence = self.evidence_of(grant, WEB_GRANT_REGISTRATION)
        binding = {"map": grant[0], "key": K.key(grant[0])[2], "subject": grant[1], "ref": grant[2],
                   "declaration": declaration, "scope_ref": K.H(K.stored_bytes(declaration)),
                   "chat": chat, "epoch": epoch, "lifetime": lifetime, "surface": surface,
                   "registration": WEB_GRANT_REGISTRATION, "applicability": evidence["applicability"],
                   "attestations": evidence["attestations"]}
        record = K.stored_bytes(binding)
        digest = K.H(record)
        approvals = {binding["key"]: binding["scope_ref"]}
        live = {"issuance": digest, "chat": chat, "epoch": epoch, "lifetime": lifetime, "surface": surface, "live": True,
                "declaration": copy.deepcopy(declaration)}
        return {"store": {digest: record}, "approvals": approvals, "live": live}

    def coverage(self, session, current, inv, wire=None, evidence=None):
        try:
            return self.covered(session, current, inv, wire, evidence)
        except K.Refused as error:
            return error.code

    def covered(self, session, current, inv, wire, evidence):
        binding, live = web_issuance(session)
        grant, declaration = binding["map"], binding["declaration"]
        if (K.key(grant)[2] != binding["key"] or K.bind({k: v for k, v in grant.items() if k != "sh"}, binding["subject"]) != grant
                or binding["ref"] != K.H(K.J(binding["subject"][4]))):
            return "grant_unverified"
        if binding["scope_ref"] != K.H(K.stored_bytes(declaration)):
            return "scope_ref_mismatch"
        if session["approvals"].get(binding["key"]) != binding["scope_ref"]:
            return "declaration_unapproved"
        if live["declaration"] != declaration:
            return "declaration_drift"
        grant_row = current_rules(WEB_GRANT_REGISTRATION).rows[WEB_GRANT_REGISTRATION]
        admitted_identity(grant_row, grant, binding["subject"], binding["applicability"], binding["attestations"])
        mismatch = self.declaration_mismatch(grant, binding["subject"], declaration)
        if mismatch:
            return mismatch
        if not same_values((live["chat"], live["epoch"], live.get("lifetime"), live.get("surface")),
                           (binding["chat"], binding["epoch"], binding["lifetime"], binding.get("surface"))):
            return "issuance_session_mismatch"
        if live["live"] is not True:
            return "session_ended"
        if not (isinstance(current, dict) and all(name in current for name in ("chat", "epoch", "run"))
                and (current["chat"] is None or isinstance(current["chat"], str))):
            return "current_context_invalid"
        if not same_values((current["chat"],), (live["chat"],)):
            return "chat_mismatch"
        if not same_values((current["epoch"],), (live["epoch"],)):
            return "restart"
        if not nonempty_text(current.get("lifetime")) or current.get("lifetime") != live.get("lifetime"):
            return "lifetime_mismatch"
        m, s, ref = inv
        if wire is None or K.key(m)[2] != wire:
            return "fresh_key_mismatch"
        if ref != K.H(K.J(s[4])):
            return "admission_invalid"
        follow_row = current_rules(WEB_FOLLOW_REGISTRATION).rows[WEB_FOLLOW_REGISTRATION]
        evidence = self.evidence_of(inv, WEB_FOLLOW_REGISTRATION) if evidence is None else evidence
        admitted_identity(follow_row, m, s, evidence["applicability"], evidence["attestations"])
        if m.get("r") != current["run"]:
            return "run_mismatch"
        if m["r"] != grant["r"] and not self.projection_eligible(binding, live, current, grant, m):
            return "run_projection_ineligible"
        if not all(value is None or Web.owner_epoch(value) for value in (binding["epoch"], live["epoch"], current["epoch"])):
            return "epoch_invalid"
        drop = ("to", "f", "sh") + (("r",) if m["r"] != grant["r"] else ())
        if {k: v for k, v in grant.items() if k not in drop} != {k: v for k, v in m.items() if k not in drop}:
            return "context_mismatch"
        if binding["subject"][3:4] + binding["subject"][5:8] != s[3:4] + s[5:8]:
            return "context_mismatch"
        tool = m["to"]
        if tool not in declaration["allowed"]:
            return "tool_not_declared"
        target = s[4]
        members = target[1] if target[0] == "web-batch" else [target]
        for _, _, host, _ in members:
            if host not in declaration["origins"] or (host is not None and self.domains[host] not in declaration["domains"]):
                return "origin_not_declared"
        base = tool.removeprefix("batch_")
        pairs = {name: value for name, value in s[8][1][3] if name != "actions"}
        formats = K.to_native(pairs["formats"]) if "formats" in pairs else []
        if base == "webfetch" and set(formats) & {"pdf", "screenshot"} and "session_granted" not in declaration["tiers"]:
            return "tier_required"
        expected = declaration["arguments"].get(base, []) + (declaration["arguments"].get("batch", []) if tool != base else [])
        if K.sorted_pairs([list(pair) for pair in pairs.items()]) != K.sorted_pairs(copy.deepcopy(expected)):
            return "limits_drift"
        source = grant["to"]
        effects = self.member_effects(inv)
        if source in self.SCOPED and not self.scope_holds(binding["subject"], effects, source):
            return "crawl_scope_mismatch"
        if (source.startswith("batch_") or source == "webcrawl") and base in ("webfetch", "webextract"):
            if not all(self.classify(h, effect) == "host_scoped_read" for h, effect in effects):
                return "not_host_scoped_read"
        for host, effect in effects:
            failure = self.action_failure(host, effect, declaration["tiers"])
            if failure:
                return failure
        return "covered"

    def action_failure(self, host, effect, tiers):
        if not effect.get("actions"):
            return None
        if self.classify(host, effect) == "host_scoped_read":
            return None
        _, steps = self.walk(effect)
        for kind, url in steps:
            if kind not in self.read_actions and kind not in self.non_read_actions:
                return "action_unclassified"
            if url is None or not self.on_host(url, host):
                return "action_off_host"
        if len(steps) != len(effect["actions"]):
            return "action_unclassified"
        if "session_granted" not in tiers:
            return "action_tier_required"
        return None

    @staticmethod
    def projection_eligible(binding, live, current, grant, fresh):
        return run_projection_eligible((binding["chat"], live["chat"], current["chat"]),
                                       (binding.get("surface"), live.get("surface"), current.get("surface")),
                                       (binding["epoch"], live["epoch"], current["epoch"]),
                                       (binding["lifetime"], live.get("lifetime"), current.get("lifetime")), grant, fresh)

    @staticmethod
    def owner_epoch(value):
        return type(value) is int and value >= 0

    def audit(self, session, current, inv, wire):
        binding, _ = web_issuance(session)
        return {"grant_key": binding["key"], "grant_join": session["live"]["issuance"], "follow_key": wire,
                "follow_join": inv[2], "result": self.coverage(session, current, inv, wire)}


    def classify(self, host, effect):
        if host is None or list(self.validator.iter_errors(effect)):
            return "unclassified"
        if effect["web_operation"] not in ("read", "extract") or effect["tool_id"] not in ("webfetch", "webextract"):
            return "non_read"
        start, steps = self.walk(effect)
        if "url" not in effect or start is None:
            return "unclassified"
        if not self.on_host(start, host):
            return "non_read"
        for kind, url in steps:
            if kind not in self.read_actions:
                return "non_read" if kind in self.non_read_actions else "unclassified"
            if url is None:
                return "unclassified"
            if not self.on_host(url, host):
                return "non_read"
        return "host_scoped_read"

    SINGLE_DOT = (".", "%2e")
    DOUBLE_DOT = ("..", ".%2e", "%2e.", "%2e%2e")

    @classmethod
    def remove_dots(cls, path):
        segments = path.split("/")[1:] if path.startswith("/") else path.split("/")
        out = []
        for position, segment in enumerate(segments):
            last = position == len(segments) - 1
            if segment.lower() in cls.DOUBLE_DOT:
                if out:
                    out.pop()
                if last:
                    out.append("")
            elif segment.lower() in cls.SINGLE_DOT:
                if last:
                    out.append("")
            else:
                out.append(segment)
        return "/" + "/".join(out)

    @classmethod
    def resolve_url(cls, url, base=None):
        if not isinstance(url, str) or not url or any(ord(char) <= 32 or ord(char) == 127 for char in url):
            return None
        url = url.replace("\\", "/")
        try:
            written = urlsplit(url)
            if not written.scheme and base is None:
                return None
            parts = written if written.scheme else cls.merge_reference(urlsplit(base), written)
            parts.port
        except ValueError:
            return None
        if parts.scheme not in ("http", "https") or not parts.hostname or "@" in parts.netloc:
            return None
        return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path or "/", parts.query, ""))

    @staticmethod
    def merge_reference(base, written):
        if written.netloc:
            return SplitResult(base.scheme, written.netloc, written.path, written.query, "")
        if not written.path:
            return SplitResult(base.scheme, base.netloc, base.path, written.query or base.query, "")
        if written.path.startswith("/"):
            return SplitResult(base.scheme, base.netloc, written.path, written.query, "")
        directory = base.path[:base.path.rfind("/") + 1] if base.path else "/"
        return SplitResult(base.scheme, base.netloc, directory + written.path, written.query, "")

    @classmethod
    def on_host(cls, url, host):
        resolved = cls.resolve_url(url)
        if resolved is None or not isinstance(host, str):
            return False
        parts = urlsplit(resolved)
        return parts.scheme + "://" + parts.netloc == host.lower()

    FORM_LIMIT = 64

    @staticmethod
    def collapse(path):
        return re.sub("/{2,}", "/", path)

    @classmethod
    def path_forms(cls, path):
        seen, forms, pending = [], [], [path]
        while pending:
            form = pending.pop()
            if form in seen:
                continue
            if len(seen) >= cls.FORM_LIMIT:
                return None
            seen.append(form)
            resolved = cls.remove_dots(form)
            if resolved not in forms:
                forms.append(resolved)
            pending.extend([cls.collapse(form), resolved, unquote(form).replace("\\", "/")])
        return forms

    @classmethod
    def walk(cls, effect):
        start = cls.resolve_url(effect.get("url", effect.get("root_url")))
        if start is None:
            return None, []
        history, position, steps = [start], 0, []
        for action in effect.get("actions", []):
            kind = action.get("action_type")
            if kind == "navigate":
                url = cls.resolve_url(action.get("url"), history[position])
                if url is not None:
                    history, position = history[:position + 1] + [url], position + 1
            elif kind == "back":
                url = history[position - 1] if position else None
                position = max(position - 1, 0)
            else:
                url = history[position]
            steps.append((kind, url))
            if url is None:
                break
        return start, steps

    @staticmethod
    def path_matches(path, pattern):
        expression = "".join(".*" if part == "**" else "[^/]*" if part == "*" else "[^/]" if part == "?" else re.escape(part)
                             for part in re.split(r"(\*\*|\*|\?)", pattern))
        return re.fullmatch(expression, path) is not None

    @classmethod
    def destinations(cls, effect):
        start, steps = cls.walk(effect)
        if start is None or any(url is None for _, url in steps):
            return None
        return [start] + [url for kind, url in steps if kind in ("navigate", "back")]

    def path_in_scope(self, path, positive, negative):
        forms = self.path_forms(path)
        return forms is not None and all((not positive or any(self.path_matches(form, pattern) for pattern in positive))
                                         and not any(self.path_matches(form, pattern) for pattern in negative) for form in forms)

    def scope_holds(self, grant_subject, effects, source):
        original = {name: K.to_native(value) for name, value in grant_subject[8][1][3]}
        include = original.get("include_paths", [])
        positive = [pattern for pattern in include if not pattern.startswith("!")]
        negative = [pattern[1:] for pattern in include if pattern.startswith("!")] + original.get("exclude_paths", [])
        for host, effect in effects:
            if effect["tool_id"] in self.SCOPED and not self.scope_arguments_hold(original, source, effect, effect["tool_id"]):
                return False
            visited = self.destinations(effect)
            if host is None or visited is None:
                return False
            for url in visited:
                if not self.on_host(url, host) or not self.path_in_scope(urlsplit(url).path, positive, negative):
                    return False
        return True

    def tiers(self, inv):
        out = []
        for _, effect in self.member_effects(inv):
            for action in effect.get("actions", []):
                out.append("always_allowed" if action["action_type"] in self.read_actions else "session_granted"
                           if action["action_type"] in self.non_read_actions else "unclassified")
        return out


def report_outcome(call):
    try:
        return call()
    except K.Refused as error:
        return error.code
    except Exception as error:
        return "raised " + type(error).__name__


def same_values(first, second):
    return len(first) == len(second) and all(type(a) is type(b) and a == b for a, b in zip(first, second))


def nonempty_text(value):
    return isinstance(value, str) and bool(value)


def run_projection_eligible(chats, surfaces, epochs, lifetimes, grant, fresh):
    return (all(nonempty_text(chat) for chat in chats) and len(set(chats)) == 1
            and all(surface == "assistant_chat" for surface in surfaces)
            and all(Web.owner_epoch(epoch) for epoch in epochs)
            and all(nonempty_text(lifetime) for lifetime in lifetimes)
            and nonempty_text(grant.get("t")) and grant.get("t") == fresh.get("t")
            and nonempty_text(grant.get("r")) and nonempty_text(fresh.get("r")))


def reject_cascade(rejected_key, pending):
    return [entry for entry in pending if entry["key"] == rejected_key]


def check_web(report, fx, base, root):
    report.section("web")
    registry = registry_of(fx)
    web = Web(fx, registry, base, root)
    site, org, other, away = fx["web"]["hosts"]
    reads = ("webfetch", "webextract", "batch_webfetch", "batch_webextract")
    a1, s1 = base["a1"], base["s1"]
    upload = fx["web"]["open_high_batchweb"]["non_read_actions"]
    read_only = fx["web"]["open_high_batchweb"]["read_actions"]
    unclassified = fx["web"]["open_high_batchweb"]["unclassified_actions"]
    off_host = fx["web"]["open_high_batchweb"]["off_host_actions"]
    plans = [("websearch", [None], ("websearch",)), ("webcrawl", [site], ("webcrawl", "webmap", "webextract", "webfetch")),
             ("batch_webfetch", [site, org], reads), ("batch_webextract", [site, org], reads)]
    for source, sites, allowed in plans:
        g = web.invocation(source, "R1", sites, "first" if sites == [None] else "/start")
        declaration = web.declaration(source, sites, allowed)
        session = web.issue(g, declaration)
        report.ok(web.valid(g), source + " grant is valid")
        if source.startswith("batch_"):
            report.equal([t[2] for t in g[1][4][1]], declaration["origins"], source + " member order")
        for run in ("R1", "R9"):
            current = {"chat": "chat-1", "epoch": 1, "run": run, "lifetime": "life-1", "surface": "assistant_chat"}

            def covers(i, ref, session=session, current=current):
                return ref == session_ref(session) and web.coverage(session, current, i, K.key(i[0])[2]) == "covered"

            for follow in allowed:
                for hosts in ([sites] if follow.startswith("batch_") else [[h] for h in sites]):
                    args = (follow, run, hosts, "second" if hosts == [None] else "/next")
                    override = "map" if WEB_OPERATION[follow.removeprefix("batch_")] != "map" else "write"
                    extra = map_extra(session, follow)
                    good, bad = web.invocation(*args, extra=extra), web.invocation(*args, override=override, extra=extra)
                    label = f"{source}/{follow}/{run}/{','.join(map(str, hosts))}"
                    report.ok(good[0]["to"] == bad[0]["to"] and good[1][2:8] == bad[1][2:8]
                              and K.key(good[0])[2] != K.key(bad[0])[2], label + " class-only change")
                    report.ok(K.key(g[0])[2] != K.key(good[0])[2] and covers(good, g[2]), label + " plain control covered")
                    report.ok(not covers(bad, g[2]) and not web.valid(bad), label + " class-only refused")
                    report.ok(not covers(web.invocation(*args, wrong=True, extra=extra), g[2]), label + " wrong axis refused")
                    report.ok(not covers(web.invocation(*args, actor="B"), g[2]), label + " changed actor refused")
                    report.ok(not covers(good, "substituted-ref") and not covers((*good[:2], "bad"), g[2]),
                              label + " substituted ref refused")
                    check_web_session_changes(report, web, session, current, good, label)
            if site in sites:
                report.ok(not covers(web.invocation("webextract", run, [other], "/next"), g[2]),
                          f"{source}/{run} sibling outside the pattern refused")
            if org in sites:
                report.ok(not any(covers(web.invocation(k, run, [away], "/next"), g[2]) for k in reads[:2]),
                          f"{source}/{run} unlisted domain refused")
                report.ok(not covers(web.invocation("webfetch", run, [org], "/next", override="write"), g[2]),
                          f"{source}/{run} non-read class refused")
                report.ok(not any(covers(web.invocation(k, run, [org, away], "/next"), g[2]) for k in reads[2:]),
                          f"{source}/{run} mixed batch refused")
                report.ok(not covers(web.invocation("webcrawl", run, [org], "/next"), g[2]),
                          f"{source}/{run} crawl refused")
                report.ok(not covers((dict(a1, r=run), s1, K.H(K.J(s1[4]))), g[2]),
                          f"{source}/{run} unrelated operation refused")
            if source != "websearch":
                check_web_declaration_changes(report, web, g, declaration, session, current, sites, away, source, run)
            if source.startswith("batch_"):
                check_batch_counts(report, web, session, current, sites, f"{source}/{run}")
            if source.startswith("batch_"):
                for host in sites:
                    label = f"OPEN-HIGH-BATCHWEB {source}/{run}/{host}"
                    plain = web.invocation("webextract", run, [host], "/next")
                    readish = web.invocation("webextract", run, [host], "/next",
                                             actions=[dict(a, url=host + a["url"]) if "url" in a else a for a in read_only])
                    negative = web.invocation("webextract", run, [host], "/next", actions=upload)
                    effect = web.member_effects(negative)[0][1]
                    report.ok(not list(web.validator.iter_errors(effect)), label + " non-read effect is schema-valid")
                    report.ok(negative[0]["f"] == negative[1][1] == "extract" and web.valid(negative),
                              label + " canonical extract class with a rebuilt key")
                    report.ok(K.key(negative[0])[2] != K.key(plain[0])[2], label + " actions change the key")
                    report.equal(web.classify(host, effect), "non_read", label + " owner classification")
                    report.ok(not covers(negative, g[2]), label + " batch coverage refused")
                    report.ok(covers(plain, g[2]), label + " plain-read control covered")
                    report.ok(covers(readish, g[2]), label + " affirmatively classified read actions covered")
                    report.equal(web.tiers(negative), ["session_granted"], label + " action tier stays independent")
                    report.equal(web.tiers(readish), ["always_allowed"] * len(read_only), label + " read tier")
                    for name, actions in (("unclassified", unclassified), ("off-host", off_host)):
                        probe = web.invocation("webextract", run, [host], "/next", actions=actions)
                        report.ok(web.valid(probe) and not covers(probe, g[2]), label + " " + name + " action refused")
            if source == "webcrawl":
                for follow in ("webfetch", "webextract"):
                    probe = web.invocation(follow, run, [site], "/next", actions=upload if follow == "webextract" else None)
                    if follow == "webextract":
                        report.ok(not covers(probe, g[2]), f"webcrawl/{run} extract member with a non-read action refused")
                    else:
                        report.ok(covers(probe, g[2]), f"webcrawl/{run} crawl-to-fetch read covered")
    for run in ("R1", "R9"):
        current = {"chat": "chat-1", "epoch": 1, "run": run, "lifetime": "life-1", "surface": "assistant_chat"}
        check_web_follow_on_scope(report, web, fx, current)
        check_final_web(report, web, fx, current)
    return web


def forged_target(inv, target, axis):
    m, s, _ = inv
    subject = K.effect_subject(s[1], axis, s[3], target, s[5], s[6], s[7], s[8])
    return K.bind({k: v for k, v in m.items() if k != "sh"}, subject), subject, K.H(K.J(target))


def check_final_web(report, web, fx, current):
    site, org, _, away = fx["web"]["hosts"]
    run = current["run"]
    upload = fx["web"]["open_high_batchweb"]["non_read_actions"]
    unclassified = fx["web"]["open_high_batchweb"]["unclassified_actions"]
    snapshot = {"action_type": "snapshot"}

    def covers(session, inv):
        return web.coverage(session, current, inv, K.key(inv[0])[2])

    plain_fetch = web.invocation("webfetch", "R1", [site], "/start")
    hostless = forged_target(plain_fetch, ["web", "webfetch", None, site + "/start"], "webfetch")
    report.equal(web.valid(hostless), False, f"FR2-N1/{run} a hostless webfetch member is not a valid admission")
    report.equal(web.grant_failure(hostless), "grant_invalid", f"FR2-N1/{run} a hostless webfetch grant refused")
    report.equal(web.admission(hostless), "admission_invalid", f"FR2-N1/{run} a hostless webfetch follow-on refused")
    for tool, sites in (("webextract", [site]), ("batch_webextract", [site, org])):
        good = web.invocation(tool, "R1", sites, "/start")
        members = [["web", member[1], None, member[3]] for member in good[1][4][1]] if tool.startswith("batch_") else None
        target = ["web-batch", members] if members else ["web", good[1][4][1], None, good[1][4][3]]
        forged = forged_target(good, target, good[1][2])
        report.equal(report_outcome(lambda: web.valid(forged)), False, f"FR2-N1/{run} a hostless {tool} member is refused, not raised")
        report.equal(web.grant_failure(forged), "grant_invalid", f"FR2-N1/{run} a hostless {tool} grant refused")
    search = web.invocation("websearch", "R1", [None], "first")
    search_session = web.issue(search, web.declaration_for(search, ("websearch",)))
    follow_search = web.invocation("websearch", run, [None], "second")
    report.equal(covers(search_session, follow_search), "covered", f"FR2-N1/{run} positive control: a websearch follow-on covered")
    bad_search = web.invocation("websearch", "R1", [None], "first", extra=[["bad_arg", ["s", "nope"]]])
    report.equal(web.grant_failure(bad_search), "grant_member_invalid", f"FR2-N1/{run} a websearch grant with an illegal argument refused")
    report.refused(lambda: web.issue(bad_search, web.declaration_for(bad_search, ("websearch",))), "grant_member_invalid",
                   f"FR2-N1/{run} a websearch grant with an illegal argument refused at issuance")
    stored = web.session_of(bad_search, web.declaration_for(bad_search, ("websearch",)), "chat-1", 1, "life-1")
    report.equal(covers(stored, follow_search), "grant_member_invalid",
                 f"FR2-N1/{run} a stored websearch grant with an illegal argument refused when resolved")
    report.equal(covers(search_session, web.invocation("websearch", run, [None], "second", actions=upload)), "member_invalid",
                 f"FR2-N1/{run} a websearch follow-on carrying browser actions refused")
    fetch_session = web.issue(plain_fetch, web.declaration_for(plain_fetch, ("webfetch",)))
    report.equal(covers(fetch_session, web.invocation("webfetch", run, [site], "/next")), "covered",
                 f"FR2-N1/{run} positive control: a plain webfetch follow-on under a webfetch grant covered")
    report.equal(covers(fetch_session, web.invocation("webfetch", run, [site], "/next", actions=upload)), "member_invalid",
                 f"FR2-N1/{run} a webfetch follow-on carrying an upload action refused under a webfetch grant")
    extract = web.invocation("webextract", "R1", [site], "/start")
    extract_session = web.issue(extract, web.declaration_for(extract, ("webextract",)))
    for name, actions, expected in (("no actions", None, "covered"), ("a read snapshot", [snapshot], "covered"),
                                    ("the suite's upload", upload, "action_tier_required"),
                                    ("an off-host navigate", [{"action_type": "navigate", "url": away + "/evil"}, snapshot], "action_off_host"),
                                    ("an unclassified scroll", unclassified, "action_unclassified")):
        probe = web.invocation("webextract", run, [site], "/next", actions=actions)
        report.equal(covers(extract_session, probe), expected,
                     f"FR2-N1/{run} a webextract follow-on with {name} under a plain webextract grant"
                     + (" (positive control)" if expected == "covered" else ""))
    tiers = ("always_allowed", "session_granted")
    acting = web.invocation("webextract", "R1", [site], "/start", actions=upload)
    report.refused(lambda: web.issue(acting, web.declaration_for(acting, ("webextract",))), "declaration_tier_mismatch",
                   f"FR2-N1/{run} a webextract grant with an upload declared without the session tier refused")
    acting_session = web.issue(acting, web.declaration_for(acting, ("webextract",), tiers=tiers))
    report.equal(covers(acting_session, web.invocation("webextract", run, [site], "/next", actions=upload)), "covered",
                 f"FR2-N1/{run} positive control: an upload follow-on covered under the grant's own session tier")
    report.equal(covers(acting_session, web.invocation("webextract", run, [site], "/next",
                                                       actions=[{"action_type": "navigate", "url": away + "/evil"}, snapshot])),
                 "action_off_host", f"FR2-N1/{run} an off-host navigate refused even under the session tier")
    restrictions = [["include_paths", ["list", [["s", "/manual/**"]]]], ["exclude_paths", ["list", [["s", "/manual/private/**"]]]]]
    for source in ("webcrawl", "webmap"):
        label = f"FR2-{'N1' if source == 'webcrawl' else 'A3'} {source}/{run}"
        g = web.invocation(source, "R1", [site], "/manual/start", extra=restrictions)
        issued = web.declaration_for(g, web.follow_on[source])
        session = web.issue(g, issued)
        for follow in (("webcrawl", "webmap") if source == "webcrawl" else ("webmap",)):
            extra = restrictions if follow == source else issued["arguments"][follow]
            same = web.invocation(follow, run, [site], "/manual/next", extra=extra)
            report.equal(covers(session, same), "covered", f"{label} positive control: a plain {follow} follow-on covered")
            if follow != source:
                bare = web.invocation(follow, run, [site], "/manual/next")
                report.equal(covers(session, bare), "limits_drift",
                             f"Neon-1 {label} a {follow} follow-on without the grant's paths and limits refused")
            acted = web.invocation(follow, run, [site], "/manual/next", actions=upload, extra=extra)
            report.equal(covers(session, acted), "member_invalid", f"{label} a {follow} follow-on carrying an upload action refused")
    g = web.invocation("webmap", "R1", [site], "/manual/page", extra=restrictions)
    map_session = web.issue(g, web.declaration_for(g, ("webmap",)))
    for name, path, expected in (("the approved page", "/manual/page", "covered"), ("a path outside the include", "/elsewhere", "crawl_scope_mismatch"),
                                 ("a path in the exclusion", "/manual/private/a", "crawl_scope_mismatch"),
                                 ("dot segments into the exclusion", "/manual/sub/../private/a", "crawl_scope_mismatch"),
                                 ("an encoded slash before dot segments", "/manual/sub/%2f../private/a", "crawl_scope_mismatch"),
                                 ("a repeated slash before dot segments", "/manual//../elsewhere", "crawl_scope_mismatch"),
                                 ("dot segments that leave the exclusion", "/manual/private/../other", "covered")):
        probe = web.invocation("webmap", run, [site], path, extra=restrictions)
        report.equal(covers(map_session, probe), expected, f"FR2-A3 webmap/{run} a map request on {name} ({path}) under a scoped map grant"
                     + (" (positive control)" if expected == "covered" else ""))
    widened = web.invocation("webmap", run, [site], "/manual/page", extra=[["include_paths", ["list", [["s", "/**"]]]]])
    report.equal(covers(map_session, widened), "limits_drift", f"FR2-A3 webmap/{run} a map request widening the approved include refused")
    crawl = web.invocation("webcrawl", "R1", [site], "/manual/start", extra=restrictions)
    allowed = web.follow_on["webcrawl"]
    carried = web.declaration_for(crawl, allowed)["arguments"]["webmap"]
    report.equal(carried, K.sorted_pairs(restrictions + [["max_depth", ["i", "2"]], ["max_pages", ["i", "25"]], ["same_origin_only", ["b", "true"]]]),
                 f"Neon-1 webcrawl/{run} the declaration carries the grant's paths and effective limits into webmap")
    limits = [pair for pair in carried if pair[0] not in Web.PATH_ARGUMENTS]
    for name, arguments in (("a wider include", [["include_paths", ["list", [["s", "/**"]]]]] + limits),
                            ("a dropped exclusion", [["include_paths", ["list", [["s", "/manual/**"]]]], ["exclude_paths", ["list", []]]] + limits),
                            ("an exclusion dropped by omission", [["include_paths", ["list", [["s", "/manual/**"]]]]] + limits),
                            ("both paths dropped by omission", limits),
                            ("the webmap default limits beside the grant's paths", restrictions),
                            ("a wider depth", restrictions + [pair if pair[0] != "max_depth" else ["max_depth", ["i", "99"]] for pair in limits]),
                            ("a wider page limit", restrictions + [pair if pair[0] != "max_pages" else ["max_pages", ["i", "99999"]] for pair in limits]),
                            ("cross-origin follow", restrictions + [pair if pair[0] != "same_origin_only" else ["same_origin_only", ["b", "false"]]
                                                                    for pair in limits])):
        wide = web.declaration_for(crawl, allowed, arguments={"webmap": arguments})
        report.refused(lambda wide=wide: web.issue(crawl, wide), "declaration_widens_grant",
                       f"FR2-N8 webcrawl/{run} a declaration giving webmap {name} refused at issuance")
        stored = web.session_of(crawl, wide, "chat-1", 1, "life-1")
        probe = web.invocation("webmap", run, [site], "/manual/page", extra=arguments)
        report.equal(covers(stored, probe), "declaration_widens_grant",
                     f"FR2-N8 webcrawl/{run} a stored declaration giving webmap {name} refused when resolved")
    kept_session = web.issue(crawl, web.declaration_for(crawl, allowed))
    report.equal(covers(kept_session, web.invocation("webmap", run, [site], "/manual/page", extra=carried)), "covered",
                 f"FR2-N8 webcrawl/{run} positive control: a webmap declared with the grant's own paths and limits covered")
    narrower = restrictions + [["max_depth", ["i", "1"]], ["max_pages", ["i", "10"]], ["same_origin_only", ["b", "true"]]]
    narrow_session = web.issue(crawl, web.declaration_for(crawl, allowed, arguments={"webmap": narrower}))
    report.equal(covers(narrow_session, web.invocation("webmap", run, [site], "/manual/page", extra=narrower)), "covered",
                 f"Neon-1 webcrawl/{run} positive control: a webmap declared with narrower limits covered")
    for source in ("batch_webfetch", "batch_webextract"):
        label = f"FR2-A-M2 {source}/{run}"
        reads = ("webfetch", "webextract", "batch_webfetch", "batch_webextract")
        for value, expected in ((["i", "10"], None), (["i", "11"], "grant_member_invalid"), (["i", "0"], "grant_member_invalid"),
                                (["s", "10"], "grant_member_invalid")):
            g = web.invocation(source, "R1", [site, org], "/start")
            g = web_variant(g, pairs=[[name, value if name == "concurrency" else item] for name, item in g[1][8][1][3]])
            report.equal(web.grant_failure(g), expected, f"{label} concurrency {K.to_native(value)!r} on the granting wrapper"
                         + (" (positive control)" if expected is None else ""))
            report.equal(web.admission(g), None if expected is None else "member_invalid",
                         f"{label} concurrency {K.to_native(value)!r} on the wrapper at admission")
        tracked = web.invocation(source, "R1", [site, org], "/start", extra=[["change_tracking", ["b", "true"]]])
        expected = None if source == "batch_webfetch" else "grant_member_invalid"
        report.equal(web.grant_failure(tracked), expected, f"{label} explicit change_tracking on the granting wrapper"
                     + (" (positive control: the supported option)" if expected is None else " refused: the wrapper has no such option"))
        if expected is None:
            declaration = web.declaration_for(tracked, reads)
            report.ok(["change_tracking", ["b", "true"]] in declaration["arguments"]["batch"],
                      f"{label} the declaration keeps the explicit change_tracking as a wrapper argument")
            session = web.issue(tracked, declaration)
            again = web.invocation(source, run, [site, org], "/next", extra=[["change_tracking", ["b", "true"]]])
            report.equal(covers(session, again), "covered", f"{label} positive control: a batch follow-on with the same change_tracking covered")
            dropped = web.invocation(source, run, [site, org], "/next")
            report.equal(covers(session, dropped), "limits_drift", f"{label} a batch follow-on without the explicit change_tracking refused")
            report.ok(all("change_tracking" not in effect for _, effect in web.member_effects(tracked)),
                      f"{label} the single-member payloads stay closed without the wrapper option")


def check_web_follow_on_scope(report, web, fx, current):
    site, org, other, away = fx["web"]["hosts"]
    run = current["run"]
    reads = ("webfetch", "webextract", "batch_webfetch", "batch_webextract")
    for source in ("batch_webfetch", "batch_webextract"):
        label = f"{source}/{run}"
        g = web.invocation(source, "R1", [site, org], "/start")
        widened = list(reads) + ["webcrawl", "webmap"]
        try:
            web.declaration(source, [site, org], widened)
            refused = False
        except ValueError:
            refused = True
        report.ok(refused, label + " declaration listing crawl and map is refused at construction")
        stored = web.declaration(source, [site, org], reads)
        stored["allowed"] = widened
        stored["arguments"] = dict(stored["arguments"], webcrawl=K.sorted_pairs(copy.deepcopy(web.args["webcrawl"])),
                                   webmap=K.sorted_pairs(copy.deepcopy(web.args["webmap"])))
        report.refused(lambda: web.issue(g, stored), "follow_on_class_not_permitted",
                       label + " widened batch declaration refused at issuance")
        session = web.session_of(g, stored, "chat-1", 1, "life-1")
        for follow in ("webcrawl", "webmap"):
            probe = web.invocation(follow, run, [site], "/next")
            report.ok(web.valid(probe), f"{label} schema-valid {follow} call")
            report.equal(web.coverage(session, current, probe, K.key(probe[0])[2]), "follow_on_class_not_permitted",
                         f"{label} {follow} outside the batch follow-on classes refused")
        crawl_declaration = web.declaration("webcrawl", [site, org], ["webcrawl", "webmap", "webextract", "webfetch"])
        report.refused(lambda: web.issue(g, crawl_declaration), "declaration_grant_mismatch",
                       label + " F3-1 crawl declaration under a batch grant refused at issuance")
        stored_crawl = web.session_of(g, crawl_declaration, "chat-1", 1, "life-1")
        for follow in ("webcrawl", "webmap"):
            probe = web.invocation(follow, run, [site], "/next")
            report.ok(web.valid(probe), f"{label} F3-1 schema-valid {follow} call")
            report.equal(web.coverage(stored_crawl, current, probe, K.key(probe[0])[2]), "declaration_grant_mismatch",
                         f"{label} F3-1 {follow} under a stored crawl declaration for a batch grant refused")
        for name, sites, change in (("one of two origins", [site], {}), ("an added origin", [site, org, away], {}),
                                    ("reordered origins", [org, site], {}),
                                    ("changed batch limits", [site, org], {"batch": [["max_urls", ["i", "999"]]]})):
            other = web.declaration(source, sites, reads, arguments=change)
            report.refused(lambda other=other: web.issue(g, other), "declaration_grant_mismatch",
                           f"{label} F3-1 declaration with {name} refused at issuance")
            plain = web.invocation("webextract", run, [site], "/next")
            report.equal(web.coverage(web.session_of(g, other, "chat-1", 1, "life-1"), current, plain, K.key(plain[0])[2]),
                         "declaration_grant_mismatch", f"{label} F3-1 stored declaration with {name} refused at read")
        for name, forged in (("class-only grant", web.invocation(source, "R1", [site, org], "/start", override="write")),
                             ("wrong-axis grant", web.invocation(source, "R1", [site, org], "/start", wrong=True))):
            report.refused(lambda forged=forged: web.issue(forged, web.declaration(source, [site, org], reads)), "grant_invalid",
                           f"{label} F3-1 {name} refused at issuance")
        clean = web.issue(g, web.declaration(source, [site, org], reads))
        for host in (site, org):
            plain = web.invocation("webextract", run, [host], "/next")
            report.equal(web.coverage(clean, current, plain, K.key(plain[0])[2]), "covered", f"{label} {host} plain extract control")
            fetch = web.invocation("webfetch", run, [host], "/next")
            report.equal(web.coverage(clean, current, fetch, K.key(fetch[0])[2]), "covered",
                         f"{label} {host} F3-1 positive control: the grant's own batch declaration covers a fetch")
            for name, actions, expected in (
                    ("back with no recorded destination", [{"action_type": "back"}, {"action_type": "snapshot"}], "not_host_scoped_read"),
                    ("back to the member page after a same-host navigate",
                     [{"action_type": "navigate", "url": host + "/next/page"}, {"action_type": "back"}, {"action_type": "snapshot"}], "covered"),
                    ("second back past the member page",
                     [{"action_type": "navigate", "url": host + "/next/page"}, {"action_type": "back"}, {"action_type": "back"}], "not_host_scoped_read")):
                probe = web.invocation("webextract", run, [host], "/next", actions=actions)
                report.ok(web.valid(probe), f"{label} {host} {name}: schema-valid")
                report.equal(web.coverage(clean, current, probe, K.key(probe[0])[2]), expected, f"{label} {host} {name}")
    restrictions = [["include_paths", ["list", [["s", "/manual/**"], ["s", "!/manual/draft/*"]]]],
                    ["exclude_paths", ["list", [["s", "/manual/private/**"]]]]]
    crawl = web.invocation("webcrawl", "R1", [site], "/manual/start", extra=restrictions)
    allowed = ("webcrawl", "webmap", "webextract", "webfetch")
    declaration = web.declaration("webcrawl", [site], allowed, arguments={"webcrawl": web.args["webcrawl"] + restrictions})
    session = web.issue(crawl, declaration)
    for follow in ("webfetch", "webextract", "webmap"):
        for path, expected in (("/manual/page", "covered"), ("/manual/deep/page", "covered"), ("/elsewhere", "crawl_scope_mismatch"),
                               ("/manual/draft/page", "crawl_scope_mismatch"), ("/manual/private/a/b", "crawl_scope_mismatch")):
            probe = web.invocation(follow, run, [site], path, extra=map_extra(session, follow))
            report.equal(web.coverage(session, current, probe, K.key(probe[0])[2]), expected,
                         f"webcrawl/{run} {follow} at {path} under the original crawl include and exclude paths")
    check_crawl_destinations(report, web, site, current)
    check_resolved_destinations(report, web, fx, current)
    check_web_projection(report, web, site, org, current)
    check_grant_members(report, web, fx, current)
    check_bound_arguments(report, web, fx, current)
    report.ok(web.path_matches("/docs/a", "/docs/*") and not web.path_matches("/docs/a/b", "/docs/*")
              and web.path_matches("/api/a/b", "/api/**"), "crawl path globs: * stays in one segment, ** spans segments")


def check_crawl_destinations(report, web, site, current):
    run = current["run"]
    restrictions = [["include_paths", ["list", [["s", "/manual/**"]]]], ["exclude_paths", ["list", [["s", "/manual/private/**"]]]]]
    crawl = web.invocation("webcrawl", "R1", [site], "/manual/start", extra=restrictions)
    allowed = ("webcrawl", "webmap", "webextract", "webfetch")
    session = web.issue(crawl, web.declaration("webcrawl", [site], allowed, arguments={"webcrawl": web.args["webcrawl"] + restrictions}))
    snapshot = {"action_type": "snapshot"}
    cases = (("F3-2 navigate to /elsewhere then snapshot", [{"action_type": "navigate", "url": site + "/elsewhere"}, snapshot],
              "crawl_scope_mismatch"),
             ("F3-2 navigate to /manual/private/a then snapshot",
              [{"action_type": "navigate", "url": site + "/manual/private/a"}, snapshot], "crawl_scope_mismatch"),
             ("F3-2 positive control: navigate to /manual/other then snapshot",
              [{"action_type": "navigate", "url": site + "/manual/other"}, snapshot], "covered"),
             ("F3-2 back to an excluded page in history",
              [{"action_type": "navigate", "url": site + "/manual/private/a"}, {"action_type": "navigate", "url": site + "/manual/b"},
               {"action_type": "back"}, snapshot], "crawl_scope_mismatch"),
             ("F3-2 positive control: back to the in-scope start page",
              [{"action_type": "navigate", "url": site + "/manual/b"}, {"action_type": "back"}, snapshot], "covered"),
             ("F3-2 back with no recorded destination", [{"action_type": "back"}, snapshot], "crawl_scope_mismatch"),
             ("F3-2 navigate with no destination", [{"action_type": "navigate"}, snapshot], "crawl_scope_mismatch"))
    for name, actions, expected in cases:
        probe = web.invocation("webextract", run, [site], "/manual/page", actions=actions)
        report.ok(web.valid(probe), f"webcrawl/{run} {name}: schema-valid extract")
        report.equal(web.coverage(session, current, probe, K.key(probe[0])[2]), expected, f"webcrawl/{run} {name}")
    for path in ("/elsewhere", "/manual/private/a"):
        direct = web.invocation("webextract", run, [site], path)
        report.equal(web.coverage(session, current, direct, K.key(direct[0])[2]), "crawl_scope_mismatch",
                     f"webcrawl/{run} F3-2 direct target {path} refused")
    plain = web.invocation("webextract", run, [site], "/manual/page")
    report.equal(web.coverage(session, current, plain, K.key(plain[0])[2]), "covered", f"webcrawl/{run} F3-2 plain in-scope extract")


def check_resolved_destinations(report, web, fx, current):
    site = fx["web"]["hosts"][0]
    run = current["run"]
    restrictions = [["include_paths", ["list", [["s", "/manual/**"]]]], ["exclude_paths", ["list", [["s", "/manual/private/**"]]]]]
    crawl = web.invocation("webcrawl", "R1", [site], "/manual/start", extra=restrictions)
    allowed = ("webcrawl", "webmap", "webextract", "webfetch")
    session = web.issue(crawl, web.declaration_for(crawl, allowed))
    refused, covered = "crawl_scope_mismatch", "covered"
    absolute = (("the recheck's dot segments out of the include", "/manual/../elsewhere", refused),
                ("the recheck's dot segments into the exclusion", "/manual/sub/../private/a", refused),
                ("encoded dot segments", "/manual/%2e%2e/elsewhere", refused),
                ("upper-case encoded dot segments", "/manual/%2E%2E/elsewhere", refused),
                ("half-encoded dot segments", "/manual/sub/.%2e/private/a", refused),
                ("a single dot segment into the exclusion", "/manual/./private/a", refused),
                ("an encoded single dot segment", "/manual/%2e/private/a", refused),
                ("repeated slashes into the exclusion", "/manual//private/a", refused),
                ("an encoded slash", "/manual/sub%2f..%2fprivate/a", refused),
                ("an encoded letter of the excluded path", "/manual/%70rivate/a", refused),
                ("double-encoded dot segments", "/manual/%252e%252e/elsewhere", refused),
                ("a backslash dot segment", "/manual/sub\\..\\private/a", refused),
                ("FR2-N2 an encoded slash before dot segments into the exclusion", "/manual/sub/%2f../private/a", refused),
                ("FR2-N2 an encoded slash before dot segments out of the include", "/manual/%2f../elsewhere", refused),
                ("FR2-N2 a repeated slash before dot segments into the exclusion", "/manual/sub//../private/a", refused),
                ("FR2-N2 a repeated slash before dot segments out of the include", "/manual//../elsewhere", refused),
                ("FR2-N2 encoded backslashes around dot segments into the exclusion", "/manual/sub/%5c..%5cprivate/a", refused),
                ("FR2-N2 an encoded backslash before dot segments out of the include", "/manual/%5c../elsewhere", refused),
                ("FR2-N2 an encoded slash in a repeated-slash path into the exclusion", "/manual/sub/%2f%2f../private/a", refused),
                ("positive control: dot segments that stay in scope", "/manual/sub/../other", covered),
                ("positive control: a single dot segment in scope", "/manual/./other", covered),
                ("positive control: repeated slashes in scope", "/manual//other", covered),
                ("positive control: an encoded unreserved letter in scope", "/manual/%6Fther", covered),
                ("positive control: dot segments that leave the exclusion", "/manual/private/../other", covered),
                ("positive control: encoded dot segments that leave the exclusion", "/manual/private/%2e%2e/other", covered),
                ("positive control: half-encoded dot segments that leave the exclusion", "/manual/private/.%2E/other", covered),
                ("positive control: an encoded single dot segment that stays in scope", "/manual/%2e/other", covered))
    written = (("a relative dot segment from the member page", "../elsewhere", refused),
               ("a scheme-relative URL on another host", "//other.example.com/manual/x", refused),
               ("a URL with userinfo before another host", site + "@example.net/manual/x", refused),
               ("a URL with no host", "https://", refused),
               ("a URL with a space", site + "/manual/a b", refused),
               ("an empty URL", "", refused),
               ("positive control: a relative in-scope URL", "other", covered))
    snapshot = {"action_type": "snapshot"}
    for name, path, expected in absolute:
        for follow in ("webextract", "webfetch", "webmap"):
            direct = web.invocation(follow, run, [site], path, extra=map_extra(session, follow))
            report.equal(web.coverage(session, current, direct, K.key(direct[0])[2]), expected,
                         f"webcrawl/{run} R-2 {follow} initial page with {name} ({path})")
        probe = web.invocation("webextract", run, [site], "/manual/page", actions=[{"action_type": "navigate", "url": site + path}, snapshot])
        report.equal(web.coverage(session, current, probe, K.key(probe[0])[2]), expected,
                     f"webcrawl/{run} R-2 navigate with {name} ({path}) then snapshot")
    rooted = web.invocation("webcrawl", "R1", [site], "/start", extra=[["exclude_paths", ["list", [["s", "/"]]]]])
    rooted_session = web.issue(rooted, web.declaration_for(rooted, allowed))
    fenced = web.invocation("webcrawl", "R1", [site], "/start", extra=[["exclude_paths", ["list", [["s", "/private/**"]]]]])
    fenced_session = web.issue(fenced, web.declaration_for(fenced, allowed))
    for grant, name, path, expected in (
            (rooted_session, "FR2-N2 an initial page with no path, which is the excluded site root", "", refused),
            (rooted_session, "FR2-N2 an initial page at the excluded site root", "/", refused),
            (rooted_session, "FR2-N2 positive control: an initial page beside the excluded site root", "/other", covered),
            (rooted_session, "FR2-N2 positive control: an initial page written with a backslash after the host, "
                             "whose path is beside the excluded site root", "\\other", covered),
            (fenced_session, "FR2-N2 an initial page written with backslashes after the host, whose path is in the excluded /private/**",
             "\\private\\a", refused),
            (fenced_session, "FR2-N2 positive control: an initial page written with backslashes after the host, "
                             "whose path is outside the excluded /private/**", "\\public\\a", covered)):
        for follow in ("webextract", "webfetch", "webmap"):
            direct = web.invocation(follow, run, [site], path, extra=map_extra(grant, follow))
            report.equal(web.coverage(grant, current, direct, K.key(direct[0])[2]), expected,
                         f"webcrawl/{run} R-2 {follow} {name} ({site + path})")
    for name, url, expected in written:
        probe = web.invocation("webextract", run, [site], "/manual/page", actions=[{"action_type": "navigate", "url": url}, snapshot])
        report.equal(web.coverage(session, current, probe, K.key(probe[0])[2]), expected, f"webcrawl/{run} R-2 navigate to {name}")
    back = web.invocation("webextract", run, [site], "/manual/page",
                          actions=[{"action_type": "navigate", "url": site + "/manual/sub/../private/a"},
                                   {"action_type": "navigate", "url": site + "/manual/b"}, {"action_type": "back"}, snapshot])
    report.equal(web.coverage(session, current, back, K.key(back[0])[2]), refused,
                 f"webcrawl/{run} R-2 back to a dot-segment destination that resolved into the exclusion")
    kept = web.invocation("webextract", run, [site], "/manual/page",
                          actions=[{"action_type": "navigate", "url": site + "/manual/sub/../b"}, {"action_type": "back"}, snapshot])
    report.equal(web.coverage(session, current, kept, K.key(kept[0])[2]), covered,
                 f"webcrawl/{run} R-2 positive control: in-scope back after a resolved navigate")
    effect = {"url": site + "/manual/x/../page", "actions": [{"action_type": "navigate", "url": site + "/manual/sub/../private/a"},
                                                              {"action_type": "back"}]}
    visited = web.destinations(effect)
    report.equal(visited, [site + "/manual/x/../page", site + "/manual/sub/../private/a", site + "/manual/x/../page"],
                 f"webcrawl/{run} R-2 history keeps the destinations the owner visits as written")
    report.equal([web.path_forms(urlsplit(url).path) for url in visited], [["/manual/page"], ["/manual/private/a"], ["/manual/page"]],
                 f"webcrawl/{run} R-2 each written destination resolves to the path the owner visits")
    batch = web.invocation("batch_webextract", "R1", [site], "/start")
    reads = web.issue(batch, web.declaration_for(batch, ("webfetch", "webextract", "batch_webfetch", "batch_webextract")))
    for name, url, expected in (("dot segments on the same host", site + "/next/../other", covered),
                                ("a scheme-relative URL on another host", "//example.net/x", "not_host_scoped_read"),
                                ("userinfo before another host", site + "@example.net/x", "not_host_scoped_read"),
                                ("a URL with no host", "https://", "not_host_scoped_read")):
        probe = web.invocation("webextract", run, [site], "/next", actions=[{"action_type": "navigate", "url": url}, snapshot])
        report.equal(web.coverage(reads, current, probe, K.key(probe[0])[2]), expected,
                     f"batch_webextract/{run} R-2 read classification resolves a navigate with {name}")


def check_grant_members(report, web, fx, current):
    site, org, _, away = fx["web"]["hosts"]
    run = current["run"]
    reads = ("webfetch", "webextract", "batch_webfetch", "batch_webextract")
    upload = fx["web"]["open_high_batchweb"]["non_read_actions"]
    variants = (("the suite's non-read upload on every member", {"actions": upload}),
                ("an unclassified scroll on every member", {"actions": [{"action_type": "scroll"}]}),
                ("a navigate off both member hosts", {"actions": [{"action_type": "navigate", "url": away + "/x"}]}),
                ("a navigate off the second member's host only", {"actions": [{"action_type": "navigate", "url": site + "/x"}]}),
                ("a navigate off the first member's host only", {"actions": [{"action_type": "navigate", "url": org + "/x"}]}),
                ("a back with no recorded destination", {"actions": [{"action_type": "back"}]}),
                ("a navigate to a URL with no host", {"actions": [{"action_type": "navigate", "url": "https://"}]}),
                ("the recheck's scalar format", {"extra": [["format", ["s", "markdown"]]]}))
    for source in ("batch_webfetch", "batch_webextract"):
        label = f"R-1 {source}/{run}"
        plain = web.invocation("webextract", run, [site], "/next")
        wire = K.key(plain[0])[2]
        g = web.invocation(source, "R1", [site, org], "/start")
        report.equal(web.grant_failure(g), None, label + " positive control: the read grant passes owner admission and read classification")
        report.equal(web.coverage(web.issue(g, web.declaration_for(g, reads)), current, plain, wire), "covered",
                     label + " positive control: a plain extract under the issued read grant covered")
        for name, change in variants:
            forged = web.invocation(source, "R1", [site, org], "/start", **change)
            expected = "grant_member_invalid" if "extra" in change or source == "batch_webfetch" else "grant_not_host_scoped_read"
            declaration = web.declaration_for(forged, reads)
            report.ok(web.valid(forged), f"{label} {name}: the wrapper and axes are valid")
            report.refused(lambda forged=forged, declaration=declaration: web.issue(forged, declaration), expected,
                           f"{label} {name}: refused at issuance")
            stored = web.session_of(forged, declaration, "chat-1", 1, "life-1")
            report.equal(web.coverage(stored, current, plain, wire), expected, f"{label} {name}: refused when the stored original is resolved")
        if source == "batch_webextract":
            for name, url, classes in (("off the second member's host only", site + "/x", ["host_scoped_read", "non_read"]),
                                       ("off the first member's host only", org + "/x", ["non_read", "host_scoped_read"])):
                forged = web.invocation(source, "R1", [site, org], "/start", actions=[{"action_type": "navigate", "url": url}])
                report.equal([web.classify(host, effect) for host, effect in web.member_effects(forged)], classes,
                             f"{label} a navigate {name} is classified member by member")


def check_bound_arguments(report, web, fx, current):
    site, org = fx["web"]["hosts"][:2]
    run = current["run"]
    reads = ("webfetch", "webextract", "batch_webfetch", "batch_webextract")
    for source, field, value, other in (("batch_webfetch", "formats", ["list", [["s", "markdown"]]], ["list", [["s", "html"]]]),
                                        ("batch_webextract", "actions_total_timeout_ms", ["i", "20000"], ["i", "25000"])):
        own = source.removeprefix("batch_")
        label = f"R-8 {source}/{run}"
        g = web.invocation(source, "R1", [site, org], "/start", extra=[[field, value]])
        declaration = web.declaration_for(g, reads)
        report.ok([field, value] in declaration["arguments"][own], f"{label} the declaration binds the grant's explicit {field}")
        session = web.issue(g, declaration)
        same = web.invocation(own, run, [site], "/next", extra=[[field, value]])
        wire = K.key(same[0])[2]
        report.equal(web.coverage(session, current, same, wire), "covered",
                     f"{label} positive control: a single follow-on with the grant's own {field} covered")
        pair = web.invocation(source, run, [site, org], "/next", extra=[[field, value]])
        report.equal(web.coverage(session, current, pair, K.key(pair[0])[2]), "covered",
                     f"{label} positive control: a batch follow-on with the grant's own {field} covered")
        for name, extra in (("a different " + field, [[field, other]]), ("no explicit " + field, [])):
            probe = web.invocation(own, run, [site], "/next", extra=extra)
            report.equal(web.coverage(session, current, probe, K.key(probe[0])[2]), "limits_drift", f"{label} a follow-on with {name} refused")
        member, batch = declaration["arguments"][own], declaration["arguments"]["batch"]
        changes = (("the explicit " + field + " dropped", own, [pair for pair in member if pair[0] != field]),
                   ("the " + field + " changed", own, [[name, other if name == field else value] for name, value in member]),
                   ("an argument the grant lacks added", own, member + [["timeout_ms", ["i", "30000"]]]),
                   ("the batch concurrency changed", "batch", [[name, ["i", "9"] if name == "concurrency" else value] for name, value in batch]),
                   ("a batch argument dropped", "batch", [pair for pair in batch if pair[0] != "continue_on_error"]))
        for name, tool, pairs in changes:
            changed = dict(declaration, arguments=dict(declaration["arguments"], **{tool: K.sorted_pairs(copy.deepcopy(pairs))}))
            report.refused(lambda changed=changed: web.issue(g, changed), "declaration_grant_mismatch",
                           f"{label} a declaration with {name} refused at issuance")
            report.equal(web.coverage(web.session_of(g, changed, "chat-1", 1, "life-1"), current, same, wire), "declaration_grant_mismatch",
                         f"{label} a stored declaration with {name} refused when resolved")


def check_web_projection(report, web, site, org, current):
    run = current["run"]
    reads = ("webfetch", "webextract", "batch_webfetch", "batch_webextract")

    def threadless(inv):
        return K.bind({k: v for k, v in inv[0].items() if k not in ("t", "sh")}, inv[1]), inv[1], inv[2]

    for source in ("batch_webfetch", "batch_webextract"):
        label = f"{source}/{run}"
        g = threadless(web.invocation(source, "R1", [site, org], "/start"))
        report.ok(web.valid(g) and "t" not in g[0], label + " F3-3 threadless grant is admission-valid")
        declaration = web.declaration(source, [site, org], reads)
        session = web.issue(g, declaration, chat=None)
        call = threadless(web.invocation("webextract", run, [site], "/next"))
        outside = {"chat": None, "epoch": 1, "run": run, "lifetime": "life-1", "surface": "assistant_chat"}
        expected = "covered" if run == "R1" else "run_projection_ineligible"
        report.equal(web.coverage(session, outside, call, K.key(call[0])[2]), expected,
                     label + (" F3-3 positive control: same-run access outside chat covered" if run == "R1"
                              else " F3-3 another run without a chat or thread refused"))
        chatless = web.issue(g, declaration, chat="")
        report.equal(web.coverage(chatless, dict(outside, chat=""), call, K.key(call[0])[2]), expected,
                     label + " F3-3 empty chat " + ("same run covered" if run == "R1" else "another run refused"))
        inchat = web.issue(web.invocation(source, "R1", [site, org], "/start"), declaration)
        good = web.invocation("webextract", run, [site], "/next")
        report.equal(web.coverage(inchat, current, good, K.key(good[0])[2]), "covered",
                     label + " F3-3 positive control: live Assistant Chat call covered")
        report.equal(web.coverage(inchat, dict(current, lifetime="life-2"), good, K.key(good[0])[2]), "lifetime_mismatch",
                     label + " F3-3 current admission lifetime changed to life-2 refused")
        report.equal(web.coverage(inchat, {k: v for k, v in current.items() if k != "lifetime"}, good, K.key(good[0])[2]),
                     "lifetime_mismatch", label + " F3-3 current admission without a lifetime refused")
        other_surface = web.issue(web.invocation(source, "R1", [site, org], "/start"), declaration, surface="automation")
        report.equal(web.coverage(other_surface, dict(current, surface="automation"), good, K.key(good[0])[2]),
                     "covered" if run == "R1" else "run_projection_ineligible",
                     label + " F3-3 non-chat surface " + ("same run covered" if run == "R1" else "another run refused"))
        grant = web.invocation(source, "R1", [site, org], "/start")
        cross = "covered" if run == "R1" else "run_projection_ineligible"
        typed = "epoch_invalid" if run == "R1" else "run_projection_ineligible"
        absent = (("the recheck's absent epoch on the issuance and the admission", {"epoch": None}, cross),
                  ("an epoch given as text", {"epoch": "1"}, typed),
                  ("an epoch given as a boolean", {"epoch": True}, typed),
                  ("a negative epoch", {"epoch": -1}, typed),
                  ("FR2-H2 an epoch given as a float", {"epoch": 1.0}, typed),
                  ("an absent chat only", {"chat": None}, cross),
                  ("an empty chat only", {"chat": ""}, cross),
                  ("another surface only", {"surface": "automation"}, cross),
                  ("an absent lifetime only", {"lifetime": None}, "lifetime_mismatch"),
                  ("positive control: every piece present", {}, "covered"))
        for name, change, expected in absent:
            issued = web.issue(grant, declaration, **change)
            report.equal(web.coverage(issued, dict(current, **change), good, K.key(good[0])[2]), expected,
                         f"{label} R-3 {name}: " + ("same run" if run == "R1" else "another run"))
        threadless_call = threadless(good)
        report.equal(web.coverage(web.issue(threadless(grant), declaration), current, threadless_call, K.key(threadless_call[0])[2]),
                     cross, f"{label} R-3 an absent thread only: " + ("same run" if run == "R1" else "another run"))
        issued = web.issue(grant, declaration)
        for side, value in (("current", True), ("current", 1.0), ("live", True), ("live", 1.0)):
            probe = issued if side == "current" else dict(issued, live=dict(issued["live"], epoch=value))
            expected = "restart" if side == "current" else "issuance_session_mismatch"
            report.equal(web.coverage(probe, dict(current, epoch=value) if side == "current" else current, good, K.key(good[0])[2]),
                         expected, f"{label} FR2-H2 only the {side} epoch given as {type(value).__name__} {value!r} beside integer 1 refused")
        zero = web.issue(grant, declaration, epoch=0)
        report.equal(web.coverage(zero, dict(current, epoch=0), good, K.key(good[0])[2]), "covered",
                     f"{label} FR2-N3 positive control: integer epoch 0 on every side covered")
        report.equal(web.coverage(zero, dict(current, epoch=False), good, K.key(good[0])[2]), "restart",
                     f"{label} FR2-N3 only the current epoch given as boolean False beside integer 0 refused")
        for name, change in (("lifetime", {"lifetime": ""}),):
            emptied = web.issue(grant, declaration, **change)
            report.equal(web.coverage(emptied, dict(current, **change), good, K.key(good[0])[2]), "lifetime_mismatch",
                         f"{label} FR2-N3 an empty {name} on the issuance, the live entry and the admission refused")


def check_batch_counts(report, web, session, current, sites, label):
    for tool, (low, high) in web.batch_counts.items():
        for count in (low - 1, low, high, high + 1):
            hosts = [sites[n % len(sites)] for n in range(count)]
            inv = web.invocation(tool, current["run"], hosts, "/next")
            members = inv[1][4][1]
            report.equal([member[2] for member in members], hosts, f"{label} {tool} x{count} keeps URL order and multiplicity")
            expected = "covered" if low <= count <= high else "admission_invalid"
            report.equal(web.valid(inv), expected == "covered", f"{label} {tool} x{count} wrapper admission")
            report.equal(web.coverage(session, current, inv, K.key(inv[0])[2]), expected, f"{label} {tool} x{count} coverage")


def session_ref(session):
    return json.loads(session["store"][session["live"]["issuance"]])["ref"]


def check_web_session_changes(report, web, session, current, good, label):
    wire = K.key(good[0])[2]
    report.equal(web.coverage(session, current, good, wire), "covered", label + " independent admission covered")
    report.equal(web.coverage(session, current, good, None), "fresh_key_mismatch", label + " missing full wire refused")
    report.equal(web.coverage(session, current, good, K.key(dict(good[0], t="T-other"))[2]), "fresh_key_mismatch",
                 label + " other full wire refused")
    report.equal(web.coverage(session, dict(current, chat="chat-2"), good, wire), "chat_mismatch",
                 label + " other live chat refused")
    report.equal(web.coverage(session, dict(current, epoch=2), good, wire), "restart", label + " restart refused")
    moved = dict(session, live=dict(session["live"], chat="chat-2", epoch=2))
    report.equal(web.coverage(moved, dict(current, chat="chat-2", epoch=2), good, wire), "issuance_session_mismatch",
                 label + " live chat and epoch moved after issuance refused")
    relived = dict(session, live=dict(session["live"], lifetime="life-2"))
    report.equal(web.coverage(relived, current, good, wire), "issuance_session_mismatch",
                 label + " live session lifetime replaced after issuance refused")
    ended = dict(session, live=dict(session["live"], live=False))
    report.equal(web.coverage(ended, current, good, wire), "session_ended", label + " ended session refused")
    audit = web.audit(session, current, good, wire)
    report.ok(audit["grant_key"] == K.key(json.loads(session["store"][session["live"]["issuance"]])["map"])[2]
              and audit["follow_key"] == wire and audit["follow_join"] == good[2] and audit["result"] == "covered",
              label + " audit records both full keys, both joins and the result")
    if good[0].get("r") != "R1":
        report.ok(audit["follow_key"] != K.key(K.drop_run(good[0]))[2], label + " audit keeps the full follow-on key")


def check_web_declaration_changes(report, web, g, declaration, session, current, sites, away, source, run):
    label = f"{source}/{run}"
    host = sites[0]
    follow = "webextract" if "webextract" in declaration["allowed"] else declaration["allowed"][0]
    extract = web.invocation(follow, run, [host], "/next")
    wire = K.key(extract[0])[2]
    report.equal(web.coverage(session, current, extract, wire), "covered", label + " declaration control covered")
    stray = web.invocation(follow, run, [away], "/next")
    stray_wire = K.key(stray[0])[2]
    widened = copy.deepcopy(declaration)
    widened["origins"].append(away)
    widened["domains"] = sorted(set(widened["domains"]) | {web.domains[away]})
    live_only = dict(session, live=dict(session["live"], declaration=widened))
    report.equal(web.coverage(live_only, current, stray, stray_wire), "declaration_drift",
                 label + " unlisted origin and domain added to the live lists only refused")
    report.equal(web.coverage(session, current, stray, stray_wire), "origin_not_declared",
                 label + " unlisted origin refused under the issued declaration")
    binding = json.loads(session["store"][session["live"]["issuance"]])
    replaced = dict(binding, declaration=widened, scope_ref=K.H(K.stored_bytes(widened)))
    swapped = dict(session, store={session["live"]["issuance"]: K.stored_bytes(replaced)})
    report.equal(web.coverage(swapped, current, stray, stray_wire), "issuance_mismatch",
                 label + " replaced issuance record refused")
    reissued_record = K.stored_bytes(replaced)
    reissued = {"store": {K.H(reissued_record): reissued_record}, "approvals": session["approvals"],
                "live": dict(session["live"], issuance=K.H(reissued_record), declaration=widened)}
    report.equal(web.coverage(reissued, current, stray, stray_wire), "declaration_unapproved",
                 label + " rebuilt issuance without the person-approved declaration refused")
    for field, value in (("tiers", ["always_allowed", "session_granted"]),
                         ("arguments", dict(declaration["arguments"], extra=[["max_pages", ["i", "99"]]]))):
        changed = dict(session, live=dict(session["live"], declaration=dict(declaration, **{field: value})))
        report.equal(web.coverage(changed, current, extract, wire), "declaration_drift",
                     label + " live " + field + " change refused")
    own = source.removeprefix("batch_")
    if "webfetch" in declaration["allowed"]:
        pdf_formats = [["formats", ["list", [["s", "pdf"]]]]]
        pdf = web.invocation("webfetch", run, [host], "/next", extra=pdf_formats)
        report.equal(web.coverage(session, current, pdf, K.key(pdf[0])[2]), "tier_required",
                     label + " rebuilt webfetch requesting PDF without the session tier refused")
        if own != "webfetch":
            escalated = web.declaration_for(g, declaration["allowed"], tiers=("always_allowed", "session_granted"),
                                            arguments={"webfetch": web.args["webfetch"] + pdf_formats})
            report.refused(lambda: web.issue(g, escalated), "declaration_tier_mismatch",
                           label + " FR2-N8 a session tier and PDF follow-ons the grant never requested refused at issuance")
            report.equal(web.coverage(web.session_of(g, escalated, "chat-1", 1, "life-1"), current, pdf, K.key(pdf[0])[2]),
                         "declaration_tier_mismatch", label + " FR2-N8 a stored escalated declaration refused when resolved")
            pdf_only = web.declaration_for(g, declaration["allowed"], arguments={"webfetch": web.args["webfetch"] + pdf_formats})
            report.refused(lambda: web.issue(g, pdf_only), "declaration_tier_mismatch",
                           label + " FR2-N8 PDF follow-ons declared without the session tier refused at issuance")
        else:
            pdf_grant = web.invocation(source, "R1", sites, "/start", extra=pdf_formats)
            tiered = web.declaration_for(pdf_grant, declaration["allowed"], tiers=("always_allowed", "session_granted"),
                                         arguments={"webfetch": web.args["webfetch"] + pdf_formats})
            tiered_session = web.issue(pdf_grant, tiered)
            report.equal(web.coverage(tiered_session, current, pdf, K.key(pdf[0])[2]), "covered",
                         label + " PDF webfetch covered under the PDF grant's own session tier")
            shot = web.invocation("webfetch", run, [host], "/next", extra=[["formats", ["list", [["s", "screenshot"]]]]])
            report.equal(web.coverage(tiered_session, current, shot, K.key(shot[0])[2]), "limits_drift",
                         label + " screenshot format outside the declared PDF format refused")
            untiered = web.declaration_for(pdf_grant, declaration["allowed"], arguments={"webfetch": web.args["webfetch"] + pdf_formats})
            report.refused(lambda: web.issue(pdf_grant, untiered), "declaration_tier_mismatch",
                           label + " FR2-N8 a PDF grant declared without its session tier refused at issuance")
    if "webextract" in declaration["allowed"]:
        timed = web.invocation("webextract", run, [host], "/next", extra=[["actions_total_timeout_ms", ["i", "25000"]]])
        report.ok(all(web.classify(h, effect) == "host_scoped_read" for h, effect in web.member_effects(timed)),
                  label + " changed extract timeout is an owner-valid read")
        report.equal(web.coverage(session, current, timed, K.key(timed[0])[2]), "limits_drift",
                     label + " changed extract timeout refused")
        limit = [["actions_total_timeout_ms", ["i", "20000"]]]
        limit_grant = web.invocation(source, "R1", sites, "/start", extra=limit) if own == "webextract" else g
        declared = web.declaration_for(limit_grant, declaration["allowed"], arguments={"webextract": limit})
        declared_session = web.issue(limit_grant, declared)
        same = web.invocation("webextract", run, [host], "/next", extra=[["actions_total_timeout_ms", ["i", "20000"]]])
        report.equal(web.coverage(declared_session, current, same, K.key(same[0])[2]), "covered",
                     label + " declared extract timeout covered")
        report.equal(web.coverage(declared_session, current, timed, K.key(timed[0])[2]), "limits_drift",
                     label + " extract timeout above the declared limit refused")
    pending = [{"key": K.key(g[0])[2], "name": "original ask"},
               {"key": K.key(dict(g[0], r="R9"))[2], "name": "another run of the same ask"},
               {"key": wire, "name": "covered follow-on"}]
    report.equal([entry["name"] for entry in reject_cascade(K.key(g[0])[2], pending)], ["original ask"],
                 label + " reject cascade stays within the original full key")


class Policy:
    SPECIFICITY = ("lane", "seam", "package", "project", "computer", "everywhere")
    LOOSENESS = {"deny": 0, "ask": 1, "allow": 2}

    def __init__(self, rules, persona=None, defaults=None, versioning=None):
        self.rules = rules
        self.persona = persona
        self.defaults = defaults or {}
        self.versioning = versioning or {}

    @staticmethod
    def root_frame(roots, versioning=None):
        if not isinstance(roots, dict) or set(roots) - {"versioning"} != {"set_revision", "tuples"} or not isinstance(roots["tuples"], list):
            raise K.Refused("root_frame_shape")
        set_only = False
        if "versioning" in roots:
            fact = (versioning or {}).get(roots["versioning"])
            if (not isinstance(fact, dict) or set(fact) != {"scheme", "set_revision"}
                    or fact["scheme"] not in ("set_only", "per_grant") or fact["set_revision"] != roots["set_revision"]):
                raise K.Refused("root_versioning_unverified", str(roots["versioning"]))
            set_only = fact["scheme"] == "set_only"
        return K.roots(roots["set_revision"], copy.deepcopy(roots["tuples"]), set_only=set_only)

    @staticmethod
    def root_frame_formed(roots):
        if not isinstance(roots, dict) or set(roots) - {"versioning"} != {"set_revision", "tuples"} or not isinstance(roots["tuples"], list):
            return False
        for set_only in ((True, False) if "versioning" in roots else (False,)):
            try:
                K.roots(roots["set_revision"], copy.deepcopy(roots["tuples"]), set_only=set_only)
                return True
            except K.Refused:
                continue
        return False

    QUALIFIERS = ("host", "environment")
    COMPUTER_IDENTITY = ("computer_kind", "computer_id")
    ANCESTORS = ("package", "seam", "lane")

    LEVEL_OWNERS = {"computer": COMPUTER_IDENTITY, "project": ("project",), "package": ("project", "package"),
                    "seam": ("project", "seam"), "lane": ("project", "lane")}

    FIELD_DOMAINS = {"computer_kind": K.COMPUTER_KINDS}
    OWNER_SCOPE_FIELDS = ("project", "package", "seam", "lane", "computer_kind", "computer_id", "host", "environment", "roots")

    @classmethod
    def evidence_state(cls, context, field, expected):
        if field not in context:
            return "missing"
        if context[field] is None:
            return "absent"
        if not nonempty_text(context[field]) or context[field] not in cls.FIELD_DOMAINS.get(field, (context[field],)):
            return "invalid"
        return "same" if context[field] == expected else "differs"

    @classmethod
    def owner_fields(cls, scope):
        level = scope.get("level")
        if level not in cls.LEVEL_OWNERS:
            return None
        fields = list(cls.LEVEL_OWNERS[level])
        if level in cls.ANCESTORS:
            fields += [ancestor for ancestor in cls.ANCESTORS if ancestor in scope and ancestor not in fields]
        fields += [qualifier for qualifier in cls.QUALIFIERS if qualifier in scope]
        return fields

    @classmethod
    @shared_validator("scope_rule")
    def scope_coverage(cls, scope, context, versioning=None):
        if not isinstance(scope, dict) or not isinstance(context, dict):
            return "unverified"
        if scope.get("level") == "everywhere":
            return "unverified" if any(field in scope for field in cls.OWNER_SCOPE_FIELDS) else "covered"
        fields = cls.owner_fields(scope)
        if fields is None or not all(nonempty_text(scope.get(field)) and scope[field] in cls.FIELD_DOMAINS.get(field, (scope[field],))
                                     for field in fields):
            return "unverified"
        if "roots" in scope and not cls.root_frame_formed(scope["roots"]):
            return "unverified"
        states = {cls.evidence_state(context, field, scope[field]) for field in fields}
        if states & {"differs", "absent"}:
            return "excluded"
        unknown = bool(states & {"missing", "invalid"})
        if "roots" in scope:
            if "roots" not in context:
                return "evidence_missing"
            if context["roots"] is None:
                return "excluded"
            try:
                bound = cls.root_frame(scope["roots"], versioning)
                current = cls.root_frame(context["roots"], versioning)
            except K.Refused:
                return "unverified"
            if current != bound:
                return "excluded"
        return "evidence_missing" if unknown else "covered"

    @classmethod
    def covers_scope(cls, scope, context, versioning=None):
        coverage = cls.scope_coverage(scope, context, versioning)
        if coverage == "unverified":
            raise K.Refused("root_versioning_unverified")
        if coverage == "evidence_missing":
            raise K.Refused("scope_evidence_missing")
        return coverage == "covered"

    @classmethod
    def conservative_action(cls, rule):
        return rule.get("action") if rule.get("action") in cls.LOOSENESS else "deny"

    @staticmethod
    def unmappable(rule):
        return rule.get("mappable", True) is not True

    @classmethod
    def unbounded(cls, rule):
        return cls.unmappable(rule) and rule.get("bounded", True) is not True

    @classmethod
    def possible_match(cls, rule, invocation):
        return cls.unbounded(rule) or cls.selector_matches(rule, invocation)

    @classmethod
    def unbounded_deny(cls, rule):
        return cls.unbounded(rule) and cls.conservative_action(rule) == "deny"

    @staticmethod
    def selector_matches(rule, invocation):
        namespace = rule["namespace"]
        if namespace[0] != invocation["namespace"]:
            return False
        if len(namespace) == 3 and invocation.get("server") != namespace[2]:
            return False
        return fnmatch.fnmatchcase(invocation["name"], rule["selector"])

    @classmethod
    def rule_matches(cls, rule, invocation):
        if cls.unmappable(rule):
            return cls.possible_match(rule, invocation)
        return cls.selector_matches(rule, invocation) and cls.pattern_matches(rule.get("pattern"), invocation.get("argument", ""))

    @staticmethod
    def pattern_matches(pattern, argument):
        if pattern is None:
            return True
        if fnmatch.fnmatchcase(argument, pattern):
            return True
        return pattern.endswith(" *") and argument == pattern[:-2]

    def effective_action(self, rule):
        current = self.conservative_action(rule)
        accepted = rule.get("accepted")
        if current != rule.get("action"):
            return current, True
        if accepted and accepted.get("revision") != rule.get("revision"):
            held = self.conservative_action(accepted)
            if self.LOOSENESS[current] > self.LOOSENESS[held]:
                return held, True
        return current, False

    def scoped_rules(self, context, invocation):
        scoped, unverified = [], []
        for rule in self.rules:
            if not rule.get("live", True):
                continue
            coverage = self.scope_coverage(rule.get("scope"), context, self.versioning)
            if coverage == "covered":
                scoped.append(rule)
            elif coverage in ("unverified", "evidence_missing") and self.possible_match(rule, invocation):
                unverified.append(rule)
        return scoped, unverified

    def decide(self, context, invocation):
        scoped, unverified = self.scoped_rules(context, invocation)
        result = self.decide_scoped(scoped, context, invocation)
        if unverified:
            denials = [rule for rule in unverified if self.effective_action(rule)[0] == "deny"]
            ceiling = "deny" if denials else "ask"
            if self.LOOSENESS[result["decision"]] > self.LOOSENESS[ceiling]:
                return {"decision": ceiling, "rule": (denials or unverified)[-1].get("id"), "layer": "unverified_roots",
                        "visible": True}
        return result

    def decide_scoped(self, scoped, context, invocation):
        for rule in scoped:
            if self.unbounded_deny(rule):
                return {"decision": "deny", "rule": rule.get("id"), "layer": "unbounded", "visible": True}
        for rule in scoped:
            if self.unmappable(rule) and self.effective_action(rule)[0] == "deny" and self.possible_match(rule, invocation):
                return {"decision": "deny", "rule": rule.get("id"), "layer": "unmappable", "visible": True}
        if self.persona:
            hit = [rule for rule in self.persona["rules"] if self.selector_matches(rule, invocation)
                   and self.pattern_matches(rule.get("pattern"), invocation.get("argument", ""))]
            if hit:
                fresh_ask = [rule for rule in scoped if self.unmappable(rule) and self.possible_match(rule, invocation)]
                if hit[-1]["action"] == "allow" and fresh_ask:
                    return {"decision": "ask", "rule": fresh_ask[-1].get("id"), "layer": "unmappable", "visible": True}
                return {"decision": hit[-1]["action"], "rule": hit[-1].get("id"), "layer": "persona", "visible": False}
        possible = [rule for rule in scoped if self.unmappable(rule) and self.effective_action(rule)[0] != "deny"
                    and self.possible_match(rule, invocation)]

        def fresh_ask_unless_stricter(result):
            if result["decision"] != "deny" and possible:
                return {"decision": "ask", "rule": possible[-1].get("id"), "layer": "unmappable", "visible": True}
            return result

        for level in self.SPECIFICITY:
            group = [rule for rule in scoped if rule["scope"]["level"] == level and not self.unmappable(rule)
                     and self.rule_matches(rule, invocation)]
            if group:
                rule = group[-1]
                action, held = self.effective_action(rule)
                return fresh_ask_unless_stricter({"decision": action, "rule": rule.get("id"), "layer": level, "visible": held})
        return fresh_ask_unless_stricter({"decision": self.defaults.get(invocation["name"], "ask"), "rule": None,
                                          "layer": "default", "visible": False})


def legacy_original(source, tool, arg=""):
    doc = tomllib.loads(source)
    table = doc.get("tools", doc)
    rule = [a for k, a in table.items() if fnmatch.fnmatchcase(tool, k)][-1]
    if isinstance(rule, str):
        return rule
    return [a for k, a in rule.items() if fnmatch.fnmatchcase(arg, k) or (k.endswith(" *") and arg == k[:-2])][-1]


def legacy_edition_parse(source, owner):
    doc = tomllib.loads(source)
    table = doc.get("tools", doc)
    rules = []
    for selector, entry in table.items():
        if isinstance(entry, str):
            rules.append({"id": None, "selector": selector, "pattern": None, "action": entry})
        else:
            for pattern, action in entry.items():
                rules.append({"id": None, "selector": selector, "pattern": pattern, "action": action})
    for index, rule in enumerate(rules):
        rule.update(namespace=["tools"], scope={"level": "project", "project": owner}, order=index)
    return rules


def match_set(rules, context, invocation, versioning=None):
    return [rule["order"] for rule in rules if rule.get("live", True) and Policy.covers_scope(rule.get("scope"), context, versioning)
            and Policy.rule_matches(rule, invocation)]


def load_owner_rules(cache, owner, edition, revision, source, parser):
    identity = (owner, edition, revision, K.H(source.encode("utf-8")))
    if identity not in cache:
        cache[identity] = parser(source, owner)
    return copy.deepcopy(cache[identity])


def check_legacy_edits(report, legacy):
    cases = {case["name"]: case for case in legacy["cases"]}
    for edit in legacy["edits"]:
        cache = {}
        tool, argument, before_decision, after_decision = edit["probe"]
        invocation = {"namespace": "tools", "name": tool, "argument": argument}
        context = {"project": edit["owner"]}
        for stage, decision in (("before", before_decision), ("after", after_decision)):
            source = cases[edit[stage]["case"]]["source"]
            rules = load_owner_rules(cache, edit["owner"], edit["edition"], edit[stage]["revision"], source,
                                     legacy_edition_parse)
            report.equal(Policy(rules).decide(context, invocation)["decision"], decision,
                         f"legacy edit {edit['name']} {stage} decides from the current source")
            report.equal(rules, legacy_edition_parse(source, edit["owner"]),
                         f"legacy edit {edit['name']} {stage} equals an uncached parse")
        report.equal(len(cache), 2, f"legacy edit {edit['name']} invalidates the old parse")


def structured_edition_parse(source, owner):
    records = decode_record(source, owner)
    if not isinstance(records, list):
        raise K.Refused("owner_source_shape", owner)
    return [dict(record, order=index) for index, record in enumerate(records)]


def check_structured_reload(report, owner):
    for case in owner["scope_cases"]:
        frozen = [dict(rule, order=index) for index, rule in enumerate(case["rules"])]
        source = K.stored_bytes(case["rules"]).decode("utf-8")
        cold = structured_edition_parse(source, case["name"])
        report.equal(cold, frozen, case["name"] + " cold structured load keeps records, IDs, scope and order")
        for probe in case["probes"]:
            report.equal(match_set(cold, probe["context"], probe["invocation"]),
                         match_set(frozen, probe["context"], probe["invocation"]),
                         case["name"] + " " + probe["name"] + " match set before and after reload")
            got = Policy(cold, persona=case.get("persona"), defaults=owner["defaults"]).decide(probe["context"],
                                                                                              probe["invocation"])
            report.equal({k: got[k] for k in probe["expected"]}, probe["expected"],
                         case["name"] + " " + probe["name"] + " decides from the cold structured load")


def rule_key(rule, project):
    kind = K.selector_kind(rule["selector"])
    record = {"k": "project", "s": project, "to": rule["selector"], "f": "rule." + kind}
    subject = K.rule_subject("rule." + kind, K.rule_axis(rule["namespace"], kind, rule["selector"]),
                             rule.get("pattern"), rule["action"], None, None)
    return K.key(K.bind(record, subject))[2]


def family_rule(row, e3):
    selector, entry = next(iter(row[1].items()))
    pattern, action = (None, entry) if isinstance(entry, str) else next(iter(entry.items()))
    kind = K.selector_kind(selector)
    record = dict(e3, to=selector, f="rule." + kind)
    return record, K.rule_subject("rule." + kind, K.rule_axis(["tools", "server", row[0]], kind, selector),
                                  pattern, action, None, None)


def check_policy(report, fx, base):
    report.section("selection")
    vectors = fx["vectors"]
    e3 = vectors["records"]["e3"]
    stored = ["github", {"github_*": "allow"}]
    ef = K.bind(*family_rule(stored, e3))
    row = vectors["expected"]["EF"]
    report.equal([ef["sh"], *K.key(ef)], [row["sh"], row["raw_length"], row["wire_length"], row["wire"]], "EF")
    loaded = json.loads(K.stored_bytes(stored))
    report.equal(K.bind(*family_rule(loaded, e3)), ef, "EF reloads from the owner source")
    report.ok(K.bind(*family_rule(["github", {"github_*": {"*": "allow"}}], e3)) != ef,
              "explicit wildcard differs from action-only")
    for tool in ("github_issues", "github_pull_requests"):
        report.ok(fnmatch.fnmatchcase(tool, ef["to"]) and loaded[1][ef["to"]] == "allow", "EF matches " + tool)
    server_rule = {"selector": "github_*", "pattern": None, "action": "allow", "namespace": ["tools", "server", "github"],
                   "scope": {"level": "project", "project": "P"}}
    policy = Policy([server_rule])
    ctx = {"project": "P"}
    report.equal(policy.decide(ctx, {"namespace": "tools", "server": "github", "name": "github_issues"})["decision"],
                 "allow", "server table matches its own tool")
    report.equal(policy.decide(ctx, {"namespace": "tools", "server": "gitlab", "name": "github_issues"})["decision"],
                 "ask", "server namespace mismatch falls through")
    report.equal(policy.decide(ctx, {"namespace": "permission_keys", "name": "github_issues"})["decision"],
                 "ask", "permission-key namespace mismatch falls through")
    narrow = dict(server_rule, selector="github_delete", action="deny")
    report.equal(Policy([server_rule, narrow]).decide(
        ctx, {"namespace": "tools", "server": "github", "name": "github_delete"})["decision"], "deny",
        "narrower later deny wins by last match")
    report.section("legacy_reload")
    fields = ("selector", "pattern", "action", "order", "id", "scope")
    for case in fx["legacy"]["cases"]:
        source = case["source"]
        frozen = [dict(r, namespace=["tools"]) for r in case["owner_records"]]
        cold = legacy_edition_parse(source, "P")
        report.equal([{f: r[f] for f in fields} for r in cold], [{f: r[f] for f in fields} for r in frozen],
                     case["name"] + " cold load keeps the frozen owner records, order, scope and IDs")
        report.equal([rule_key(r, "P") for r in cold], [rule_key(r, "P") for r in frozen],
                     case["name"] + " cold load keeps keys")
        engine = Policy(cold)
        for probe, matches in zip(case["probes"], case["probe_matches"]):
            tool, argument, expected = probe
            invocation = {"namespace": "tools", "name": tool, "argument": argument}
            report.equal(match_set(cold, {"project": "P"}, invocation), [frozen[i]["order"] for i in matches],
                         f"{case['name']} {tool} {argument!r} cold match set equals the frozen match set")
            report.equal(match_set(frozen, {"project": "P"}, invocation), matches,
                         f"{case['name']} {tool} {argument!r} frozen match set")
            original = legacy_original(source, tool, argument)
            edition = engine.decide({"project": "P"}, invocation)
            report.equal([original, edition["decision"]], [expected, expected],
                         f"{case['name']} {tool} {argument!r}")
    check_legacy_edits(report, fx["legacy"])
    check_structured_reload(report, fx["owner_vectors"])
    report.section("guards")
    guards = fx["guards"]
    for case in guards["cases"]:
        parsed = parse_guards(case["source"], guards["defaults"], case.get("home"))
        report.equal(parsed, case["expected"], "guards " + case["name"])
    broad = Policy([{"selector": "web*:*", "pattern": None, "action": "deny", "namespace": ["permission_keys"],
                     "scope": {"level": "project", "project": "P"}}])
    report.equal(broad.decide({"project": "P"}, {"namespace": "permission_keys", "name": "webextract:example.com"})
                 ["decision"], "deny", "broad web*:* deny catches webextract:example.com")
    report.section("owner_vectors")
    owner = fx["owner_vectors"]
    for case in owner["scope_cases"]:
        policy = Policy(case["rules"], persona=case.get("persona"), defaults=owner["defaults"])
        for probe in case["probes"]:
            got = policy.decide(probe["context"], probe["invocation"])
            report.equal({k: got[k] for k in probe["expected"]}, probe["expected"], case["name"] + " " + probe["name"])
    check_set_only_roots(report, owner)
    check_root_proof_owners(report, owner)
    check_final_policy(report, owner)
    check_persona_cache(report, owner["persona"])
    check_revoke(report, fx, ef)
    check_levels(report, fx)


def check_set_only_roots(report, owner):
    case = next(case for case in owner["scope_cases"] if case["name"] == "Computer rule at a Host, Environment and roots")
    rule = copy.deepcopy(case["rules"][0])
    probe = next(probe for probe in case["probes"] if probe["name"] == "same Host, Environment and roots")
    proof = {"owner-set-only": {"scheme": "set_only", "set_revision": "11"},
             "owner-per-grant": {"scheme": "per_grant", "set_revision": "11"},
             "owner-other-revision": {"scheme": "set_only", "set_revision": "12"}}

    def set_only(roots, versioning="owner-set-only", revisions=None):
        out = copy.deepcopy(roots)
        for item in out["tuples"]:
            item[6] = revisions
        if versioning is not None:
            out["versioning"] = versioning
        return out

    bound, current = rule["scope"]["roots"], probe["context"]["roots"]
    for action, default, expected in (("deny", "allow", "deny"), ("allow", "ask", "allow")):
        label = f"F3-9 set-only {action} rule under a {default} default"
        scoped = dict(rule, action=action, scope=dict(rule["scope"], roots=set_only(bound)))
        context = dict(probe["context"], roots=set_only(current))
        invocation = probe["invocation"]
        defaults = {invocation["name"]: default}
        got = Policy([scoped], defaults=defaults, versioning=proof).decide(context, invocation)
        report.equal([got["decision"], got["rule"], got["layer"]], [expected, rule["id"], "computer"],
                     label + " matches under proved set-only versioning")
        cold = structured_edition_parse(K.stored_bytes([scoped]).decode("utf-8"), "computer")
        restarted = Policy(cold, defaults=defaults, versioning=copy.deepcopy(proof)).decide(dict(context, restarted=True), invocation)
        report.equal([restarted["decision"], restarted["rule"], restarted["layer"]], [expected, rule["id"], "computer"],
                     label + " still matches after restart")
        reordered = dict(context, roots=dict(context["roots"], tuples=list(reversed(context["roots"]["tuples"]))))
        report.equal(Policy([scoped], defaults=defaults, versioning=proof).decide(reordered, invocation)["decision"], expected,
                     label + " ignores tuple order")
        closed = "deny" if action == "deny" else "ask"
        for name, rule_roots, context_roots, versioning in (
                ("nulls with no versioning proof", set_only(bound, None), set_only(current, None), proof),
                ("an unknown versioning authority", set_only(bound, "owner-unknown"), set_only(current, "owner-unknown"), proof),
                ("a proof table without the authority", set_only(bound), set_only(current), {}),
                ("per-grant versioning with null revisions", set_only(bound, "owner-per-grant"), set_only(current, "owner-per-grant"),
                 proof),
                ("set-only proof for another set revision", set_only(bound, "owner-other-revision"),
                 set_only(current, "owner-other-revision"), proof),
                ("set-only proof with per-grant revisions kept", set_only(bound, revisions="7"), set_only(current, revisions="7"), proof),
                ("a current frame without its proof", set_only(bound), set_only(current, None), proof),
                ("a bound frame without its proof", set_only(bound, None), set_only(current), proof)):
            unverified = [dict(scoped, scope=dict(scoped["scope"], roots=rule_roots))]
            loose = Policy(unverified, defaults={invocation["name"]: "allow"}, versioning=versioning)
            decision = loose.decide(dict(context, roots=context_roots), invocation)
            report.equal([decision["decision"], decision["layer"]], [closed, "unverified_roots"],
                         f"{label}: {name} fails closed under an allow default")
            strict = Policy(unverified, defaults=defaults, versioning=versioning).decide(dict(context, roots=context_roots), invocation)
            report.equal(strict["decision"], closed, f"{label}: {name} never loosens the decision")
        for name, changed in (("changed set revision", dict(set_only(current, "owner-other-revision"), set_revision="12")),
                              ("missing second root", dict(set_only(current), tuples=set_only(current)["tuples"][:1]))):
            decision = Policy([scoped], defaults=defaults, versioning=proof).decide(dict(context, roots=changed), invocation)
            report.equal([decision["decision"], decision["rule"]], [default, None], f"{label}: {name} does not match")
    per_grant = Policy([dict(rule, action="deny")], defaults={"bash": "allow"}).decide(probe["context"], probe["invocation"])
    report.equal(per_grant["decision"], "deny", "F3-9 positive control: per-grant revisions still match without a versioning proof")


def check_root_proof_owners(report, owner):
    pair = next(case for case in owner["scope_cases"] if case["name"] == "unbounded deny")
    computer = next(case for case in owner["scope_cases"] if case["name"] == "Computer rule at a Host, Environment and roots")
    probe = next(probe for probe in computer["probes"] if probe["name"] == "same Host, Environment and roots")
    proof = {"owner-set-only": {"scheme": "set_only", "set_revision": "11"},
             "owner-per-grant": {"scheme": "per_grant", "set_revision": "11"},
             "owner-other-revision": {"scheme": "set_only", "set_revision": "12"}}

    def set_only(roots, versioning="owner-set-only"):
        out = copy.deepcopy(roots)
        for item in out["tuples"]:
            item[6] = None
        if versioning is not None:
            out["versioning"] = versioning
        return out

    bound, current = computer["rules"][0]["scope"]["roots"], probe["context"]["roots"]
    failures = (("the recheck's proof table removed", set_only(bound), set_only(current), {}),
                ("an unknown versioning authority", set_only(bound, "owner-unknown"), set_only(current, "owner-unknown"), proof),
                ("per-grant versioning with null revisions", set_only(bound, "owner-per-grant"), set_only(current, "owner-per-grant"), proof),
                ("set-only proof for another set revision", set_only(bound, "owner-other-revision"), set_only(current, "owner-other-revision"),
                 proof),
                ("a current frame without its proof", set_only(bound), set_only(current, None), proof),
                ("a bound frame without its proof", set_only(bound, None), set_only(current), proof))
    unbounded, allow = pair["rules"]
    for tool in ("github_issues", "edit"):
        invocation = {"namespace": "tools", "name": tool}
        rules = [dict(unbounded, scope=dict(unbounded["scope"], roots=set_only(bound))), allow]
        context = {"project": "P", "roots": set_only(current)}
        proved = Policy(rules, versioning=proof).decide(context, invocation)
        report.equal([proved["decision"], proved["rule"]], ["deny", "unbounded"],
                     f"R-7 positive control: the shipped unbounded deny with a proved set-only frame denies {tool}")
        for name, rule_roots, context_roots, versioning in failures:
            changed = [dict(unbounded, scope=dict(unbounded["scope"], roots=rule_roots)), allow]
            got = Policy(changed, versioning=versioning).decide(dict(context, roots=context_roots), invocation)
            report.equal([got["decision"], got["rule"], got["visible"]], ["deny", "unbounded", True],
                         f"R-7 the shipped unbounded deny with {name} still denies {tool}")
        outside = Policy(rules, versioning={}).decide(dict(context, project="Q"), invocation)
        report.equal([outside["decision"], outside["rule"]], ["ask", None],
                     f"R-7 positive control: the unverified unbounded deny stays inside its owner Project for {tool}")
    rule = dict(computer["rules"][0], action="deny", scope=dict(computer["rules"][0]["scope"], roots=set_only(bound)))
    invocation = probe["invocation"]
    defaults = {invocation["name"]: "allow"}
    context = dict(probe["context"], roots=set_only(current))
    same = Policy([rule], defaults=defaults, versioning={}).decide(context, invocation)
    report.equal([same["decision"], same["layer"]], ["deny", "unverified_roots"],
                 "R-7 positive control: an unverified deny for the same Computer owner denies")
    other_kind = next(kind for kind in K.COMPUTER_KINDS if kind != context["computer_kind"])
    for field, value in (("computer_kind", other_kind), ("computer_id", "Y"), ("host", "H2"), ("environment", "E2")):
        got = Policy([rule], defaults=defaults, versioning={}).decide(dict(context, **{field: value}), invocation)
        report.equal([got["decision"], got["rule"]], ["allow", None],
                     f"R-7 an unverified deny for another Computer owner does not apply when only {field} differs")
    for value in ("execution_environment", "invalid", 1, True):
        got = Policy([rule], defaults=defaults, versioning={}).decide(dict(context, computer_kind=value), invocation)
        report.equal(got["decision"], "deny", f"H14 a Computer kind {value!r} outside the owner's kinds is unverified evidence, so the deny holds")
    lane = {"id": "lane-deny", "selector": "bash", "pattern": None, "action": "deny", "namespace": ["tools"],
            "scope": {"level": "lane", "project": "P", "package": "PK", "seam": "SM", "lane": "L", "roots": set_only(bound)}}
    owned = {"project": "P", "package": "PK", "seam": "SM", "lane": "L", "roots": set_only(current)}
    report.equal(Policy([lane], defaults=defaults, versioning={}).decide(owned, invocation)["decision"], "deny",
                 "R-7 positive control: an unverified deny for the same lane owner denies")
    for field in ("project", "package", "seam", "lane"):
        got = Policy([lane], defaults=defaults, versioning={}).decide(dict(owned, **{field: field.upper() + "-other"}), invocation)
        report.equal([got["decision"], got["rule"]], ["allow", None],
                     f"R-7 an unverified deny for another lane owner does not apply when only {field} differs")
    allowed = dict(computer["rules"][0], scope=dict(computer["rules"][0]["scope"], roots=set_only(bound)))
    frozen = [dict(allowed, order=0)]
    cold = structured_edition_parse(K.stored_bytes([allowed]).decode("utf-8"), "computer")
    report.equal([match_set(cold, context, invocation, proof), match_set(frozen, context, invocation, proof)], [[0], [0]],
                 "R-7 the cold match set takes the same proof as the decision and equals the frozen match set")
    report.equal(Policy(cold, versioning=proof).decide(context, invocation)["rule"], allowed["id"],
                 "R-7 the cold load decides from the same proved frame")
    report.refused(lambda: match_set(cold, context, invocation, {}), "root_versioning_unverified",
                   "R-7 the cold match set without the proof refuses rather than guessing")
    report.equal(match_set(cold, dict(context, computer_id="Y"), invocation, {}), [],
                 "R-7 the cold match set excludes a demonstrably different Computer owner before root verification")


def check_final_policy(report, owner):
    pair = next(case for case in owner["scope_cases"] if case["name"] == "unbounded deny")
    computer = next(case for case in owner["scope_cases"] if case["name"] == "Computer rule at a Host, Environment and roots")
    probe = next(probe for probe in computer["probes"] if probe["name"] == "same Host, Environment and roots")
    proof = {"owner-set-only": {"scheme": "set_only", "set_revision": "11"}}

    def set_only(roots, versioning="owner-set-only"):
        out = copy.deepcopy(roots)
        for item in out["tuples"]:
            item[6] = None
        if versioning is not None:
            out["versioning"] = versioning
        return out

    bound, current = computer["rules"][0]["scope"]["roots"], probe["context"]["roots"]
    unbounded, allow = pair["rules"]
    rules = [dict(unbounded, scope=dict(unbounded["scope"], roots=set_only(bound))), allow]
    cold = structured_edition_parse(K.stored_bytes([dict(rule, order=n) for n, rule in enumerate(rules)]).decode("utf-8"), "project")
    for tool, adjacent in (("github_issues", ["allow", "ok-allow"]), ("edit", ["ask", None])):
        invocation = {"namespace": "tools", "name": tool}
        for name, context, expected in (
                ("positive control: matching proved roots", {"project": "P", "roots": set_only(current)}, ["deny", "unbounded"]),
                ("the current roots field missing", {"project": "P"}, ["deny", "unbounded"]),
                ("the current roots given as text", {"project": "P", "roots": "roots"}, ["deny", "unbounded"]),
                ("the current roots given as a list", {"project": "P", "roots": []}, ["deny", "unbounded"]),
                ("positive control: roots proved absent", {"project": "P", "roots": None}, adjacent),
                ("positive control: another Project with roots missing", {"project": "Q"}, ["ask", None])):
            for path, rule_set in (("live", rules), ("cold reload", cold)):
                got = Policy(rule_set, versioning=proof).decide(context, invocation)
                report.equal([got["decision"], got["rule"]], expected, f"FR2-A4 {path} unbounded deny for {tool} with {name}")
        report.refused(lambda invocation=invocation: match_set(cold, {"project": "P"}, invocation, proof), "scope_evidence_missing",
                       f"FR2-A4 the cold match set for {tool} with the current roots missing refuses rather than excluding")
    invocation = probe["invocation"]
    held = {"id": "held", "selector": invocation["name"], "pattern": None, "action": "allow", "namespace": ["tools"], "revision": 2,
            "accepted": {"revision": 1, "action": "deny"}, "scope": {"level": "project", "project": "P", "roots": set_only(bound)}}
    context = {"project": "P", "roots": set_only(current)}
    defaults = {invocation["name"]: "allow"}
    proved = Policy([held], defaults=defaults, versioning=proof).decide(context, invocation)
    report.equal([proved["decision"], proved["rule"], proved["visible"]], ["deny", "held", True],
                 "FR2-N7 positive control: an unaccepted loosening is held at its accepted deny with proved roots")
    for name, versioning, current_context in (("no versioning proof", {}, context), ("the current roots missing", proof, {"project": "P"})):
        got = Policy([held], defaults=defaults, versioning=versioning).decide(current_context, invocation)
        report.equal([got["decision"], got["layer"]], ["deny", "unverified_roots"],
                     f"FR2-N7 an unaccepted loosening held at deny stays deny with {name}")
    accepted = dict(held, revision=1)
    got = Policy([accepted], defaults=defaults, versioning={}).decide(context, invocation)
    report.equal([got["decision"], got["layer"]], ["ask", "unverified_roots"],
                 "FR2-N7 positive control: an accepted allow with unverified roots falls to a fresh ask")
    edit = {"namespace": "tools", "name": "edit"}
    specific = {"id": "edit-allow", "selector": "edit", "pattern": None, "action": "allow", "namespace": ["tools"],
                "scope": {"level": "project", "project": "P"}}
    report.equal(Policy([specific]).decide({"project": "P"}, edit)["decision"], "allow",
                 "FR2-N7 positive control: the specific allow alone allows edit")
    for action, expected in (("allow", "ask"), ("ask", "ask"), ("uncertain", "deny"), ("deny", "deny")):
        unparsed = {"id": "unparsed", "selector": "??unparseable??", "pattern": None, "action": action, "namespace": ["tools"],
                    "scope": {"level": "project", "project": "P"}, "mappable": False, "bounded": False}
        for order, rule_set in (("before", [unparsed, specific]), ("after", [specific, unparsed])):
            got = Policy(rule_set).decide({"project": "P"}, edit)
            report.equal(got["decision"], expected,
                         f"FR2-N7 an unbounded unmappable {action} rule {order} a matching allow gives {expected}")
            cold_set = structured_edition_parse(K.stored_bytes([dict(rule, order=n) for n, rule in enumerate(rule_set)]).decode("utf-8"), "project")
            report.equal(Policy(cold_set).decide({"project": "P"}, edit)["decision"], expected,
                         f"FR2-N7 cold reload: an unbounded unmappable {action} rule {order} a matching allow gives {expected}")
    for name, scope in (("a Project rule without its Project", {"level": "project"}), ("a Project rule with a null Project", {"level": "project", "project": None}),
                        ("a Project rule with an empty Project", {"level": "project", "project": ""}),
                        ("a lane rule without its Project", {"level": "lane", "package": "PK", "seam": "SM", "lane": "L"}),
                        ("a Computer rule without its id", {"level": "computer", "computer_kind": "execution_host"})):
        loose = {"id": "loose", "selector": "edit", "pattern": None, "action": "allow", "namespace": ["tools"], "scope": scope}
        for context_name, context_value in (("an application context", {}), ("a Project context", {"project": "P"})):
            got = Policy([loose], defaults={"edit": "allow"}).decide(context_value, edit)
            report.equal([got["decision"], got["layer"]], ["ask", "unverified_roots"],
                         f"FR2-N7 {name} never allows edit in {context_name}")
    owned = Policy([specific], defaults={"edit": "ask"})
    for name, context_value, expected in (("the Project missing", {}, "ask"), ("the Project proved absent", {"project": None}, "ask"),
                                          ("the Project given as a number", {"project": 7}, "ask"), ("positive control: the same Project", {"project": "P"}, "allow")):
        report.equal(owned.decide(context_value, edit)["decision"], expected, f"FR2-A4 a Project allow with {name} in the context gives {expected}")
    deny = dict(specific, id="edit-deny", action="deny")
    guarded = Policy([deny], defaults={"edit": "allow"})
    for name, context_value, expected in (("the Project missing", {}, "deny"), ("the Project given as a number", {"project": 7}, "deny"),
                                          ("positive control: the Project proved absent", {"project": None}, "allow"),
                                          ("positive control: another Project", {"project": "Q"}, "allow"),
                                          ("positive control: the same Project", {"project": "P"}, "deny")):
        report.equal(guarded.decide(context_value, edit)["decision"], expected, f"FR2-A4 a Project deny with {name} in the context gives {expected}")


def parse_guards(source, defaults, home):
    doc = tomllib.loads(source).get("guards", {})
    out = copy.deepcopy(defaults)
    for name, value in doc.items():
        if name not in out:
            raise K.Refused("unknown_guard", name)
        if isinstance(value, str):
            out[name]["action"] = value
        else:
            for option, setting in value.items():
                out[name][option] = setting
    for name, settings in out.items():
        if "allowlist" in settings and home:
            settings["allowlist"] = [home + entry[1:] if entry.startswith("~") else entry for entry in settings["allowlist"]]
    return out


def check_persona_cache(report, persona):
    cache = {}
    project_rule = {"selector": "edit", "pattern": None, "action": "allow", "namespace": ["tools"],
                    "scope": {"level": "project", "project": "P"}}

    def load(source):
        identity = (source["owner"], source["edition"], source["revision"], K.H(K.stored_bytes(source["profiles"])))
        if identity not in cache:
            cache[identity] = source["profiles"].get(source["selected"])
        return cache[identity]

    invocation = {"namespace": "tools", "name": "edit"}
    selected = load(persona["before"])
    report.equal(Policy([project_rule], persona=selected).decide({"project": "P"}, invocation)["decision"], "ask",
                 "accepted Persona edit ask survives")
    removed = load(persona["after_removal"])
    report.equal(Policy([project_rule], persona=removed).decide({"project": "P"}, invocation)["decision"], "allow",
                 "removing the Persona profile invalidates the cached match")
    report.equal(len(cache), 2, "each source identity has its own parse")


def check_revoke(report, fx, ef):
    report.section("revoke")
    owner = fx["owner_vectors"]
    for case in owner["revoke_cases"]:
        store = revoke_store(owner["revoke_store"])
        idem = {}
        outcome = None
        for step in case["steps"]:
            outcome = revoke(store, idem, step)
        report.equal(outcome, case["expected"], "revoke " + case["name"])
        report.equal(sorted(r["scope"].get("project", r["scope"]["level"]) + "/" + r["id"] for r in store["rules"] if r["live"]),
                     sorted(case["live_after"]), "revoke " + case["name"] + " live rules")


def owner_scope_id(scope):
    return K.H(K.stored_bytes(scope))


def revoke_store(source):
    store = copy.deepcopy(source)
    store["revision"] = {owner_scope_id(entry["scope"]): entry["revision"] for entry in store.pop("revisions")}
    return store


def collection(store, scope):
    return [rule for rule in store["rules"] if rule["scope"] == scope]


def source_hash(store, scope):
    return K.H(K.stored_bytes(collection(store, scope)))


def apply_owner_change(store, change):
    rules = [rule for rule in collection(store, change["scope"]) if rule["id"] == change["id"]]
    if len(rules) != 1:
        raise K.Refused("owner_change_target", change["id"])
    rules[0].update(change["set"])
    if not change.get("out_of_band"):
        store["revision"][owner_scope_id(change["scope"])] += 1


def select_revocation(store, step):
    scope = step["scope"]
    if step["expected_revision"] != store["revision"].get(owner_scope_id(scope)):
        return {"refused": "stale_selection"}
    live = [rule for rule in collection(store, scope) if rule["live"]]
    if step.get("id") is not None:
        chosen = [rule for rule in live if rule["id"] == step["id"]]
        if len(chosen) != 1 or (step.get("selector") is not None and chosen[0]["key"] != step["selector"]):
            return {"refused": "selector_id_mismatch"}
    else:
        chosen = [rule for rule in live if rule["key"] == step.get("selector")]
        if not chosen:
            return {"refused": "no_match"}
        if len(chosen) > 1:
            return {"refused": "ambiguous", "ids": sorted(rule["id"] for rule in chosen)}
    return {"scope": scope, "id": chosen[0]["id"], "key": chosen[0]["key"], "revision": step["expected_revision"],
            "source_hash": source_hash(store, scope)}


def commit_revocation(store, request):
    scope = request["scope"]
    if store["revision"].get(owner_scope_id(scope)) != request["revision"]:
        return {"refused": "stale_selection"}
    if source_hash(store, scope) != request["source_hash"]:
        return {"refused": "source_integrity"}
    chosen = [rule for rule in collection(store, scope) if rule["id"] == request["id"]]
    if len(chosen) != 1 or not chosen[0]["live"] or chosen[0]["key"] != request["key"]:
        return {"refused": "selection_lost"}
    chosen[0]["live"] = False
    store["revision"][owner_scope_id(scope)] += 1
    return {"revoked": request["id"]}


def revoke(store, idem, step):
    token = step.get("idempotency")
    if token in idem:
        record = idem[token]
        if record["scope"] != step.get("scope"):
            return {"refused": "retry_selection_mismatch"}
        original, selection = record["request"], record["selection"]

        def consistent(field, chosen):
            value = step.get(field)
            return value is None or value == original[field] or ("refused" not in selection and value == selection[chosen])

        if not (consistent("id", "id") and consistent("selector", "key")):
            return {"refused": "retry_request_mismatch"}
        return record["result"]
    if step.get("mutate"):
        apply_owner_change(store, step["mutate"])
        return {"mutated": step["mutate"]["id"]}
    request = select_revocation(store, step)
    if "refused" in request:
        result = request
    else:
        for change in step.get("before_commit", []):
            apply_owner_change(store, change)
        result = commit_revocation(store, request)
    if token:
        idem[token] = {"scope": step["scope"], "request": {"id": step.get("id"), "selector": step.get("selector")},
                       "selection": request, "result": result}
    return result


def check_levels(report, fx):
    report.section("durable_levels")
    levels = fx["durable_levels"]
    for case in levels["valid"]:
        record = durable_record(case["level"], case["scope"], case["selector"])
        kind = K.selector_kind(case["selector"])
        subject = K.rule_subject("rule." + kind, K.rule_axis(["tools"], kind, case["selector"]), case.get("pattern"),
                                 "allow", None, None)
        report.equal(K.key(K.bind(record, subject))[2].split(":sh.")[0], case["expected_prefix"],
                     "durable level " + case["name"])
    for case in levels["refused"]:
        report.refused(lambda case=case: durable_record(case["level"], case["scope"], case["selector"],
                                                        case.get("pattern")), case["code"], "durable " + case["name"])


def durable_record(level, scope, selector, pattern=None):
    kind = K.selector_kind(selector)
    if level == "always_project":
        if not scope.get("project"):
            raise K.Refused("project_level_without_project")
        record = {"k": "project", "s": scope["project"]}
        for code, name in (("l", "lane"), ("pk", "package"), ("sm", "seam")):
            if scope.get(name):
                record[code] = scope[name]
    elif level == "always_computer":
        if scope.get("computer_kind") not in K.COMPUTER_KINDS or not scope.get("computer_id"):
            raise K.Refused("computer_level_without_computer")
        record = {"k": "application", "ck": scope["computer_kind"], "c": scope["computer_id"]}
        for code, name in (("h", "host"), ("e", "environment")):
            if scope.get(name):
                record[code] = scope[name]
    elif level in ("always_everywhere", "legacy_global"):
        if pattern is not None and ("/" in pattern or pattern.startswith("~")):
            raise K.Refused("everywhere_path_pattern")
        if any(scope.get(name) for name in ("project", "computer_id", "lane", "package", "seam", "host", "environment")):
            raise K.Refused("everywhere_scope_qualifier")
        record = {"k": "application"}
    else:
        raise K.Refused("unknown_level", level)
    for transient in ("thread", "run", "actor", "node", "role", "mode", "account", "runtime"):
        if scope.get(transient):
            raise K.Refused("transient_member_on_rule", transient)
    record.update(to=selector, f="rule." + kind)
    return record


def check_sessions(report, fx, base, root):
    report.section("session_reuse")
    a1, s1 = base["a1"], base["s1"]
    p, e1 = base["p"], base["e1"]
    cases = fx["sessions"]["cases"]
    for case in cases:
        outcome = session_outcome(case, e1, s1, p, fx["vectors"]["expected"])
        report.equal(outcome, case["expected"], "session " + case["name"])
    check_final_sessions(report, cases, e1, s1, p, fx["vectors"]["expected"])
    report.section("joins")
    check_joins(report, fx["sessions"]["joins"], base)
    report.refused(lambda: K.verify(K.drop_run(base["a4"]), K.key(base["a4"])[2]), "key_map_mismatch",
                   "no minting from a partial projection")
    report.section("requested_account")
    a2, a4 = base["a2"], base["a4"]
    for label, record, change in (("rb", a4, {"rb": "optional"}), ("ap add", a4, {"ap": "policy-1"}),
                                  ("ra", a4, {"ra": "account-24"}), ("eb", a4, {"eb": "binding-6"}),
                                  ("ac", a4, {"ac": "account-24"}), ("ap", dict(a4, ap="policy-1"), {"ap": "policy-2"})):
        changed = dict(record, **change)
        report.ok(K.key(record)[2] != K.key(changed)[2], "requested account " + label + " changes the key")
        report.ok(K.key(K.drop_run(record))[2] != K.key(K.drop_run(changed))[2],
                  "requested account " + label + " changes the projection")
    report.ok(K.key(a4)[2] != K.key({k: v for k, v in a4.items() if k != "ra"})[2], "ra presence changes the key")
    report.ok(K.key(a2)[2] != K.key(dict(a2, ra="V", ac="U"))[2], "requested-only change with fixed effective account")
    bindings = {code: a4.get(code) for code in ("rb", "ap", "ra", "eb", "ac", "ri", "ei")}
    report.ok(execution_drift(a4, bindings) is None, "unchanged execution bindings pass")
    for code in ("rb", "ra", "eb", "ac", "ri", "ei", "ap"):
        drifted = dict(bindings, **{code: "drifted"})
        report.equal(execution_drift(a4, drifted), "execution_drift:" + code, "execution drift on " + code)
    report.section("admission")
    for case in fx["admission"]["cases"]:
        spec = scoped_spec(fx["admission"]["producers"][case["producer"]], case.get("scope") == "project")
        try:
            admit(spec, case["supplied"], set(case.get("proved_absent", [])))
            outcome = "admitted"
        except K.Refused as error:
            outcome = error.code
        report.equal(outcome, case["expected"], "admission " + case["name"])
    report.section("historical")
    historical = fx["historical"]
    original = json.loads((root / historical["original_schema"]).read_text())
    report.equal(K.H((root / historical["original_schema"]).read_bytes()), historical["original_sha256"],
                 "original reader bytes are pinned")
    property_schema = dict(original["properties"]["approval_scope_key"], **{"$defs": original.get("$defs", {})})
    report.ok(Draft202012Validator(property_schema).is_valid(historical["value"]),
              "original reader keeps the historical value")
    key_validator = Draft202012Validator({"$ref": resources.KEY_REF}, registry=resources.with_shared(root=root))
    report.ok(not key_validator.is_valid(historical["value"]), "a new write refuses the historical value")
    check_frozen_graphs(report, fx, root)


def check_final_sessions(report, cases, e1, s1, p, vectors):
    next_run = next(case for case in cases if case.get("fresh_members") == {"r": "R9"} and len(case) == 3)
    same_run = next(case for case in cases if case["name"] == "same run")
    variants = (("positive control: the reviewer's next-run case", {}, "reuse"),
                ("both epochs null", {"grant": {"epoch": None}, "fresh": {"epoch": None}}, "epoch_invalid"),
                ("only the fresh epoch true", {"fresh": {"epoch": True}}, "restart"),
                ("only the fresh epoch 1.0", {"fresh": {"epoch": 1.0}}, "restart"),
                ("only the grant epoch true", {"grant": {"epoch": True}}, "restart"),
                ("both epochs true", {"grant": {"epoch": True}, "fresh": {"epoch": True}}, "epoch_invalid"),
                ("both epochs text", {"grant": {"epoch": "1"}, "fresh": {"epoch": "1"}}, "epoch_invalid"),
                ("both epochs negative", {"grant": {"epoch": -1}, "fresh": {"epoch": -1}}, "epoch_invalid"),
                ("both lifetimes null", {"grant_lifetime": None, "fresh_lifetime": None}, "lifetime_invalid"),
                ("both lifetimes empty", {"grant_lifetime": "", "fresh_lifetime": ""}, "lifetime_invalid"),
                ("the thread removed from both maps", {"grant_members": {"t": None}, "fresh_members": {"r": "R9", "t": None}},
                 "mandatory_member_missing"),
                ("the thread emptied on both maps", {"grant_members": {"t": ""}, "fresh_members": {"r": "R9", "t": ""}}, "empty_member"),
                ("grant evidence relabelled to another epoch", {"custody": ["grant_evidence_other_epoch"]}, "chat_unauthenticated"),
                ("grant evidence epoch rewritten without its digest", {"custody": ["grant_evidence_epoch_rewritten"]}, "custody_mismatch"))
    for name, change, expected in variants:
        case = dict(next_run, **change)
        report.equal(report_outcome(lambda case=case: session_outcome(case, e1, s1, p, vectors)), expected, "FR2-A2/N3 session next run: " + name)
    for name, change, expected in (("positive control: the same-run case", {}, "reuse"),
                                   ("a typed chat map without its mandatory thread on either side", {"grant_members": {"t": None}, "fresh_members": {"t": None}},
                                    "mandatory_member_missing"),
                                   ("both epochs null", {"grant": {"epoch": None}, "fresh": {"epoch": None}}, "epoch_invalid"),
                                   ("only the fresh epoch true", {"fresh": {"epoch": True}}, "restart")):
        case = dict(same_run, **change)
        report.equal(report_outcome(lambda case=case: session_outcome(case, e1, s1, p, vectors)), expected, "FR2-A2/N3 session same run: " + name)


def key_pointers(node, path=""):
    if isinstance(node, dict):
        properties = node.get("properties")
        if isinstance(properties, dict) and "approval_scope_key" in properties:
            yield path + "/properties/approval_scope_key"
        for name, child in node.items():
            yield from key_pointers(child, path + "/" + name.replace("~", "~0").replace("/", "~1"))
    elif isinstance(node, list):
        for index, child in enumerate(node):
            yield from key_pointers(child, path + "/" + str(index))


def frozen_outcome(call):
    try:
        call()
    except resources.SharedResourceRefused:
        return "refused"
    return "installed"


def current_graph_registry(root, path):
    document = json.loads((root / path).read_bytes())
    pairs = [(document["$id"], Resource.from_contents(document, default_specification=resources.DRAFT202012)), ("https://puppetmaster.local/" + path, Resource.from_contents(document, default_specification=resources.DRAFT202012))]
    return resources.with_shared(Registry().with_resources(pairs), root=root)


def check_frozen_graphs(report, fx, root):
    report.section("frozen_graphs")
    spec = fx["frozen_graphs"]
    value = fx["historical"]["value"]
    bank = resources.frozen_bank(root)
    report.equal(sorted(bank["graphs"]), sorted(spec["graphs"]), "the bank holds exactly the four pre-change graphs")
    for name, expected in spec["graphs"].items():
        graph = resources.frozen_graph(name, root)
        report.equal(graph.manifest, expected["resource_manifest_sha256"], name + " resource manifest")
        report.equal(sorted(graph.documents), sorted(expected["members"]), name + " members")
        report.equal(list(graph.editions), expected["write_time_editions"], name + " write-time editions")
        report.equal(list(graph.successors), expected.get("successor_editions", []), name + " registered successor editions")
        report.equal(list(graph.profiles), expected["profiles"], name + " profiles")
        for path, data in graph.data.items():
            report.equal([len(data), K.H(data)], expected["members"][path], name + " " + path + " exact bytes")
        changed = expected["changed_member"]
        report.ok(graph.data[changed] != (root / changed).read_bytes(), name + " keeps bytes the current file no longer holds")
        frozen_doc = graph.documents[changed]
        current_doc = json.loads((root / changed).read_bytes())
        pointers = sorted(set(key_pointers(frozen_doc)))
        report.equal(len(pointers), expected["key_properties"], name + " key properties")
        report.equal(pointers, sorted(set(key_pointers(current_doc))), name + " key properties keep their places")
        frozen_registry = resources.frozen_registry(graph)
        current_registry = current_graph_registry(root, changed)
        base_uri = "https://puppetmaster.local/" + changed + "#"
        for pointer in pointers:
            old = Draft202012Validator({"$ref": base_uri + pointer}, registry=frozen_registry)
            new = Draft202012Validator({"$ref": base_uri + pointer}, registry=current_registry)
            report.ok(old.is_valid(value), name + pointer + " pre-change grammar keeps the historical value")
            report.ok(not new.is_valid(value), name + pointer + " current grammar refuses it for new writes")
        report.equal(frozen_outcome(lambda: resources.frozen_graph(name, root, supplied={changed: graph.data[changed] + b"\n"})),
                     "refused", name + " swapped same-URI resource")
        tampered = copy.deepcopy(bank)
        held = next(sha for sha, entry in tampered["resources"].items() if entry["path"] == changed)
        tampered["resources"][held]["text"] += "\n"
        report.equal(frozen_outcome(lambda: resources.frozen_graph(name, root, bank=tampered)), "refused",
                     name + " banked bytes that differ from their pin")
        tampered = copy.deepcopy(bank)
        tampered["graphs"][name]["resource_manifest_sha256"] = "0" * 64
        report.equal(frozen_outcome(lambda: resources.frozen_graph(name, root, bank=tampered)), "refused",
                     name + " a manifest that is not its bytes")
        tampered = copy.deepcopy(bank)
        for member in tampered["graphs"][name]["members"]:
            member["retrieval_names"] = [n for n in member["retrieval_names"] if not n.startswith("https://")]
        report.equal(frozen_outcome(lambda: resources.frozen_graph(name, root, bank=tampered)), "refused",
                     name + " a member without its retrieval alias")
        tampered = copy.deepcopy(bank)
        tampered["graphs"][name]["members"].append(copy.deepcopy(tampered["graphs"][name]["members"][0]))
        report.equal(frozen_outcome(lambda: resources.frozen_graph(name, root, bank=tampered)), "refused",
                     name + " a second same-URI member")
    report.equal(frozen_outcome(lambda: resources.frozen_bank(root, b'{"schema_id": "pm.other.v1"}')), "refused",
                 "a bank under another identity")
    check_executor_retained(report, spec, value, root)
    check_snapshot_retained(report, spec, value, root)


def relabel_capture(E, capture, value, edition=None):
    capture = copy.deepcopy(capture)
    overrides = {}
    for group in ("records", "dependencies"):
        for held in capture[group].values():
            if isinstance(held.get("body"), dict) and "approval_scope_key" in held["body"]:
                old = held["sha256"]
                entry = E.custody_entry(old)
                held["body"]["approval_scope_key"] = value
                with E.stored_rules(old):
                    held["sha256"] = E.digest(held["body"])
                overrides[held["sha256"]] = dict(entry, source_sha256=held["sha256"],
                                                 **({"write_time_edition": edition} if edition else {}))
    return capture, overrides


def reedition(E, capture, edition):
    return {held["sha256"]: dict(E.custody_entry(held["sha256"]), write_time_edition=edition)
            for group in ("records", "dependencies") for held in capture[group].values()
            if isinstance(held.get("body"), dict) and "approval_scope_key" in held["body"]}


def executor_read(E, contract, payload, capture, overrides):
    try:
        with E.custody_view(overrides):
            E.validate_dependencies(contract, payload, capture)
    except E.TableRefusal as refusal:
        return "refused:" + refusal.phase
    except resources.SharedResourceRefused:
        return "refused:frozen"
    return "accepted"


def check_executor_retained(report, spec, value, root):
    import pm_executor_event_semantics as E
    reads = spec["executor"]
    fixture = json.loads((root / "Plans/executor_event_semantic_fixtures.json").read_bytes())["families"][reads["family"]]
    contract = next(c for c in json.loads((root / "Plans/executor_event_contracts.json").read_bytes())["families"]
                    if c["event_type"] == reads["family"])
    payload, capture = fixture["baseline"]["payload"], fixture["baseline"]["capture"]
    report.equal(executor_read(E, contract, payload, capture, {}), "accepted", "Executor control read")
    legacy, overrides = relabel_capture(E, capture, value)
    report.equal(sorted(E.custody_entry(sha).get("write_time_edition") for sha in
                        [held["sha256"] for group in ("records", "dependencies") for held in capture[group].values()
                         if isinstance(held.get("body"), dict) and "approval_scope_key" in held["body"]]),
                 reads["frozen_editions"], "Executor bodies carrying the key were written under pre-change editions")
    report.equal(executor_read(E, contract, payload, legacy, overrides), "accepted",
                 "Executor retained read of the historical value under its write-time edition")
    newer, newer_overrides = relabel_capture(E, capture, value, reads["new_edition"])
    report.equal(executor_read(E, contract, payload, newer, newer_overrides), "refused:dependency_schema",
                 "Executor read of the historical value under a post-change edition")
    report.equal(executor_read(E, contract, payload, legacy, {}), "refused:dependency_schema",
                 "Executor current read of a newly supplied body with the historical value")
    for edition, expected, label in ((reads["unknown_edition"], "refused:dependency_schema", "an unregistered"),
                                     (reads["new_edition"], "accepted", "the registered successor"),
                                     (reads["frozen_editions"][0], "accepted", "a predecessor")):
        report.equal(executor_read(E, contract, payload, capture, reedition(E, capture, edition)), expected,
                     "Executor read of the original key-bearing bodies relabelled to " + label + " write-time edition")
    real = resources.frozen_graph
    try:
        def swapped(name, root=resources.ROOT, supplied=None, bank=None):
            graph = real(name, root, supplied, bank)
            path = next(iter(graph.data))
            return real(name, root, {path: graph.data[path] + b"\n"})
        resources.frozen_graph = swapped
        report.equal(executor_read(E, contract, payload, legacy, overrides), "refused:frozen",
                     "Executor retained read refuses a swapped same-URI context resource")
    finally:
        resources.frozen_graph = real
    context = json.loads((root / reads["pnc_receipt"]).read_bytes())["artifact_receipts"]["execution_unit_context"]
    context = dict(context, approval_scope_key=value)
    graph = resources.frozen_graph(resources.CONTEXT_GRAPH, root)
    for label, selected, expected in (("pre-change", graph, "accepted"), ("current", None, "refused")):
        try:
            E.schema_validate("Plans/execution_unit_context.schema.json", context, whole_schema_refs=False,
                              phase="dependency_schema", profile=E.OTHER_OWNER_RFC3339, graph=selected)
            outcome = "accepted"
        except E.TableRefusal:
            outcome = "refused"
        report.equal(outcome, expected, "PNC execution context with the historical value under the " + label + " grammar")


def check_snapshot_retained(report, spec, value, root):
    graph = resources.frozen_graph(resources.SNAPSHOT_GRAPH, root)
    pointer = resources.SNAPSHOT_POINTER + "/properties/approval_scope_key"
    old = resources.snapshot_validator(graph.manifest, root, pointer=pointer)
    new = resources.snapshot_validator(resources.current_snapshot_manifest(root), root, pointer=pointer)
    report.ok(old.is_valid(value), "permission snapshot written before the change keeps the historical value")
    report.ok(not new.is_valid(value), "permission snapshot written now refuses the historical value")
    for good in ("scope-1", None):
        report.ok(old.is_valid(good) and new.is_valid(good), f"permission snapshot keeps {good!r} in both editions")
    report.equal(frozen_outcome(lambda: resources.snapshot_validator("0" * 64, root)), "refused",
                 "permission snapshot under an unknown write edition")
    swapped = resources.build_frozen_graph(resources.SNAPSHOT_GRAPH, root)
    report.equal(frozen_outcome(lambda: resources.build_frozen_graph(
        resources.SNAPSHOT_GRAPH, root, supplied={resources.SNAPSHOT_PATH: swapped.data[resources.SNAPSHOT_PATH] + b"\n"})),
        "refused", "permission snapshot graph with a swapped same-URI resource")
    report.equal(resources.current_snapshot_manifest(root) != graph.manifest, True, "the two snapshot editions differ")


def join_record(kind, source, copied_key):
    return {"kind": kind, "source": K.H(K.stored_bytes(source)), "key": copied_key}


def resolve_join(sources, record):
    source = sources.get(record["source"])
    if source is None:
        raise K.Refused("join_source_missing", record["kind"])
    if record["key"] != K.key(source)[2]:
        raise K.Refused("join_key_mismatch", record["kind"])
    K.verify(source, record["key"])
    return source


def check_joins(report, joins, base):
    tiers = {tier: base[name] for tier, name in joins["tiers"].items()}
    report.ok(len(K.key(tiers["readable"])[2]) <= 256 and K.key(tiers["overflow"])[0] > 256, "join tiers are distinct")
    sources = {K.H(K.stored_bytes(record)): record for record in tiers.values()}
    for tier, source in tiers.items():
        other = [record for name, record in tiers.items() if name != tier][0]
        wire = K.key(source)[2]
        for kind in joins["kinds"]:
            label = f"{kind} join in the {tier} tier"
            copied = join_record(kind, source, wire)
            report.equal(resolve_join(sources, copied), source, label + " resolves its source by the copied full key")
            report.refused(lambda: resolve_join(sources, join_record(kind, source, K.key(K.drop_run(source))[2])),
                           "join_key_mismatch", label + " refuses a projected key")
            report.refused(lambda: resolve_join(sources, join_record(kind, source, K.key(other)[2])),
                           "join_key_mismatch", label + " refuses the other tier's key")
            replaced = dict(copied, source=K.H(K.stored_bytes(other)))
            report.refused(lambda: resolve_join(sources, replaced), "join_key_mismatch",
                           label + " refuses a replaced source record")
            report.refused(lambda: resolve_join({}, copied), "join_source_missing", label + " refuses a missing source")


def execution_drift(admitted, bindings):
    for code in ("rb", "ap", "ra", "eb", "ac", "ri", "ei"):
        if admitted.get(code) != bindings.get(code):
            return "execution_drift:" + code
    return None


def scoped_spec(spec, project):
    required = list(spec["required"]) + (["s"] if spec.get("s_iff_project") and project else [])
    return {"required": required, "conditional": list(spec["conditional"])}


def admit(spec, supplied, proved_absent):
    for code in supplied:
        if code not in spec["required"] and code not in spec["conditional"]:
            raise K.Refused("member_not_applicable", code)
    for code in spec["required"]:
        if code not in supplied:
            raise K.Refused("mandatory_member_missing", code)
    for code in spec["conditional"]:
        if code not in supplied and code not in proved_absent:
            raise K.Refused("applicability_unknown", code)
        if code in supplied and code in proved_absent:
            raise K.Refused("contradictory_applicability", code)
    return supplied


def session_outcome(case, e1, s1, p, vectors, tamper=None):
    grant_subject = copy.deepcopy(s1)
    fresh_subject = copy.deepcopy(s1)
    for edit in case.get("subject_edits", []):
        kind, value = edit["kind"], edit["value"]
        if kind == "fresh_target":
            fresh_subject[4] = value
        elif kind == "extra_root":
            grant_subject[7] = K.roots("11", [p, value["grant"]])
            fresh_tuples = [p, value["fresh"]]
            fresh_subject[7] = K.roots("11", list(reversed(fresh_tuples)) if value.get("reverse") else fresh_tuples)
        else:
            raise K.Refused("unknown_subject_edit", kind)

    def members(extra):
        out = dict(e1, **extra)
        return {code: value for code, value in out.items() if value is not None}

    grant_map = K.bind(members(case.get("grant_members", {})), grant_subject)
    fresh_map = K.bind(members(case.get("fresh_members", {})), fresh_subject)
    grant = {"level": "session", "chat": "chat-1", "surface": "assistant_chat", "evidence": "g", "key": K.key(grant_map)[2],
             "target_ref": "target-1", "lease": "lease-1", "lineage": "lineage-1", "epoch": 1, "live": True}
    fresh = {"chat": "chat-1", "surface": "assistant_chat", "evidence": "f", "key": K.key(fresh_map)[2],
             "target_ref": "target-1", "lease": "lease-1", "lineage": "lineage-1", "epoch": 1}
    grant.update(case.get("grant", {}))
    fresh.update(case.get("fresh", {}))
    chat_row = current_rules(SESSION_REGISTRATION).rows[SESSION_REGISTRATION]
    store = {"g": {"owner": "PS-113", "registration": SESSION_REGISTRATION, "map": grant_map, "subject": grant_subject,
                   "applicability": producer_applicability(chat_row, grant_map, grant_subject), "chat": grant["chat"],
                   "surface": grant["surface"], "epoch": grant["epoch"], "lifetime": case.get("grant_lifetime", "life-1")},
             "f": {"owner": "PS-113", "registration": SESSION_REGISTRATION, "map": fresh_map, "subject": fresh_subject,
                   "applicability": producer_applicability(chat_row, fresh_map, fresh_subject), "chat": fresh["chat"],
                   "surface": fresh["surface"], "epoch": fresh["epoch"], "lifetime": case.get("fresh_lifetime", "life-1")}}
    for row in store.values():
        row["digest"] = evidence_digest(row)
    fresh_key = case.get("fresh_key", {})
    if fresh_key.get("missing"):
        del fresh["key"]
    elif "vector" in fresh_key:
        fresh["key"] = vectors[fresh_key["vector"]]["wire"]
    for action in case.get("custody", []):
        if action == "delete_grant_evidence":
            del store["g"]
        elif action == "delete_fresh_evidence":
            del store["f"]
        elif action == "corrupt_grant_digest":
            store["g"]["digest"] = "0" * 64
        elif action == "wrong_owner":
            store["g"]["owner"] = "Storage"
        elif action == "swap_grant_map":
            store["g"]["map"] = K.bind(members(dict(case.get("grant_members", {}), t="T2")), grant_subject)
            store["g"]["digest"] = evidence_digest(store["g"])
        elif action == "swap_fresh_map":
            store["f"]["map"] = K.bind(members(dict(case.get("fresh_members", {}), t="T2")), fresh_subject)
            store["f"]["digest"] = evidence_digest(store["f"])
        elif action in ("fresh_evidence_other_chat", "grant_evidence_other_chat"):
            row = store["f" if action.startswith("fresh") else "g"]
            row["chat"] = row["chat"] + "-other"
            row["digest"] = evidence_digest(row)
        elif action == "grant_evidence_other_surface":
            store["g"]["surface"] = "executor"
            store["g"]["digest"] = evidence_digest(store["g"])
        elif action == "fresh_evidence_other_lifetime":
            store["f"]["lifetime"] = "life-2"
            store["f"]["digest"] = evidence_digest(store["f"])
        elif action == "grant_evidence_other_epoch":
            store["g"]["epoch"] = 2
            store["g"]["digest"] = evidence_digest(store["g"])
        elif action == "grant_evidence_epoch_rewritten":
            store["g"]["epoch"] = 2
        else:
            raise K.Refused("unknown_custody_action", action)
    if tamper is not None:
        tamper(store, grant, fresh)
    try:
        return reuse(store, grant, fresh)
    except K.Refused as error:
        return error.code


SESSION_REGISTRATION = "AS-EC-09"
SESSION_ROW_MEMBERS = ("applicability", "chat", "digest", "epoch", "lifetime", "map", "owner", "registration", "subject", "surface")
GRANT_MEMBERS = ("chat", "epoch", "evidence", "key", "lease", "level", "lineage", "live", "surface", "target_ref")
FRESH_MEMBERS = ("chat", "epoch", "evidence", "key", "lease", "lineage", "surface", "target_ref")


def producer_applicability(row, record, subject):
    spec = scoped_spec(current_rules(row["id"]).specs[row["admission"]], record.get("k") == "project")
    positions = EFFECT_SLOTS if subject[0] == "effect.v1" else RULE_SLOTS
    return {"members": {code: proof_group(code) for code in spec["conditional"] if code not in record},
            "subject": sorted(slot for slot, index in positions if subject[index] is None)}


def evidence_digest(row):
    return K.H(K.stored_bytes([row["registration"], row["map"], row["subject"], row["applicability"], row["chat"], row["surface"],
                               row["epoch"], row["lifetime"]]))


@shared_validator("session_evidence")
def resolve_evidence(store, name):
    row = store.get(name) if isinstance(store, dict) and isinstance(name, str) else None
    if row is None:
        raise K.Refused("custody_missing", str(name))
    if not (isinstance(row, dict) and sorted(row) == list(SESSION_ROW_MEMBERS)):
        raise K.Refused("custody_invalid", name)
    if row["owner"] != "PS-113":
        raise K.Refused("wrong_owner", str(row["owner"]))
    try:
        digest = evidence_digest(row)
    except (UnicodeEncodeError, TypeError, ValueError):
        raise K.Refused("custody_invalid", name) from None
    if row["digest"] != digest:
        raise K.Refused("custody_mismatch", name)
    registration = current_rules(name).rows.get(row["registration"]) if isinstance(row["registration"], str) else None
    if registration is None or not registration_active(current_rules(name).inventory, registration["id"]):
        raise K.Refused("registration_mismatch", name)
    admitted_identity(registration, row["map"], row["subject"], row["applicability"], [])
    if not (row["chat"] is None or nonempty_text(row["chat"])) or not nonempty_text(row["surface"]):
        raise K.Refused("custody_invalid", name)
    if not nonempty_text(row["lifetime"]):
        raise K.Refused("lifetime_invalid", name)
    return row


@shared_validator("session_request")
def session_request(grant, fresh):
    if not (isinstance(grant, dict) and isinstance(fresh, dict)):
        raise K.Refused("session_request_invalid")
    if not fresh.get("key"):
        raise K.Refused("fresh_key_missing")
    if sorted(grant) != list(GRANT_MEMBERS) or sorted(fresh) != list(FRESH_MEMBERS):
        raise K.Refused("session_request_invalid")
    if grant["level"] == "once":
        raise K.Refused("once_not_reusable")
    if grant["level"] != "session":
        raise K.Refused("level_invalid", repr(grant["level"]))
    if type(grant["live"]) is not bool:
        raise K.Refused("session_request_invalid", "live")
    for side in (grant, fresh):
        if not (side["chat"] is None or nonempty_text(side["chat"])) or not all(
                nonempty_text(side[field]) for field in ("surface", "evidence", "key", "target_ref", "lease", "lineage")):
            raise K.Refused("session_request_invalid")
    return grant, fresh


def reuse(store, grant, fresh):
    session_request(grant, fresh)
    original_row = resolve_evidence(store, grant["evidence"])
    original = K.verify(original_row["map"], grant["key"])
    current_row = resolve_evidence(store, fresh["evidence"])
    current = K.verify(current_row["map"], fresh["key"])
    if not same_values((original_row["chat"], original_row["surface"], original_row["epoch"]), (grant["chat"], grant["surface"], grant["epoch"])) or \
            not same_values((current_row["chat"], current_row["surface"], current_row["epoch"]), (fresh["chat"], fresh["surface"], fresh["epoch"])):
        raise K.Refused("chat_unauthenticated")
    if grant["live"] is not True:
        raise K.Refused("session_ended")
    if not same_values((grant["epoch"],), (fresh["epoch"],)):
        raise K.Refused("restart")
    if not (Web.owner_epoch(original_row["epoch"]) and Web.owner_epoch(current_row["epoch"])):
        raise K.Refused("epoch_invalid")
    eligible = "r" in original and "r" in current and run_projection_eligible(
        (grant["chat"], fresh["chat"]), (grant["surface"], fresh["surface"]), (original_row["epoch"], current_row["epoch"]),
        (original_row["lifetime"], current_row["lifetime"]), original, current)
    if eligible:
        reduced_original, reduced_current = K.drop_run(original), K.drop_run(current)
        same = reduced_original == reduced_current and K.key(reduced_original) == K.key(reduced_current)
    else:
        same = original == current and grant["key"] == fresh["key"]
    if not same:
        raise K.Refused("key_mismatch")
    if not same_values((grant["chat"],), (fresh["chat"],)):
        raise K.Refused("session_outside_chat")
    if not same_values((original_row["lifetime"],), (current_row["lifetime"],)):
        raise K.Refused("session_outside_lifetime")
    if not same_values((grant["target_ref"],), (fresh["target_ref"],)):
        raise K.Refused("target_mismatch")
    if not same_values((grant["lease"],), (fresh["lease"],)):
        raise K.Refused("lease_drift")
    if not same_values((grant["lineage"],), (fresh["lineage"],)):
        raise K.Refused("retry_drift")
    return "reuse"


def walk_refs(node, pointer=""):
    if isinstance(node, dict):
        if node.get("$ref") == resources.KEY_REF and len(node) == 1:
            yield pointer, "K"
            return
        branches = node.get("anyOf")
        if (isinstance(branches, list) and len(branches) == 2 and branches[0] == {"$ref": resources.KEY_REF}
                and branches[1] == {"type": "null"}):
            yield pointer, "N"
            return
        for name, value in node.items():
            yield from walk_refs(value, pointer + "/" + name.replace("~", "~0").replace("/", "~1"))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from walk_refs(value, pointer + "/" + str(index))


def presence(document, pointer):
    parts = [part.replace("~1", "/").replace("~0", "~") for part in pointer.split("/")[1:]]
    if len(parts) < 2 or parts[-2] != "properties":
        return "nested"
    parent = document
    for part in parts[:-2]:
        parent = parent[int(part)] if isinstance(parent, list) else parent[part]
    return "required" if parts[-1] in parent.get("required", []) else "optional"


def check_consumers(report, fx, root):
    report.section("consumers")
    spec = fx["consumers"]
    registry = resources.with_shared(root=root)
    totals = {}
    for path, expected in spec["files"].items():
        document = load_json(root, path)
        counts = {}
        for pointer, form in walk_refs(document):
            kind = presence(document, pointer) + "_" + form
            counts[kind] = counts.get(kind, 0) + 1
            totals[kind] = totals.get(kind, 0) + 1
            node = document
            for part in [p.replace("~1", "/").replace("~0", "~") for p in pointer.split("/")[1:]]:
                node = node[int(part)] if isinstance(node, list) else node[part]
            validator = Draft202012Validator(node, registry=registry)
            for value in spec["accepted"]:
                report.ok(validator.is_valid(value), f"{path}{pointer} accepts {value[:20]!r}")
            for value in spec["refused"]:
                report.ok(not validator.is_valid(value), f"{path}{pointer} refuses {str(value)[:20]!r}")
            report.equal(validator.is_valid(None), form == "N", f"{path}{pointer} null per presence")
        report.equal(counts, expected, path + " consumer counts")
    report.equal(totals, spec["totals"], "consumer totals")
    shared = resources.shared_document(root)
    report.equal(resources.key_definition(root), spec["definition"], "shared definition")
    for path in spec["live_pins"]:
        text = (root / path).read_text()
        report.ok(resources.shared_sha256(root) in text, path + " pins the current shared bytes")
    try:
        resources.shared_document(root, json.dumps(dict(shared, **{"$id": "pm.other.v1"})).encode())
        report.ok(False, "wrong shared identity refused")
    except resources.SharedResourceRefused:
        report.ok(True, "wrong shared identity refused")
    hollow = copy.deepcopy(shared)
    del hollow["$defs"]["approval_scope_key"]
    try:
        resources.key_definition(root, hollow)
        report.ok(False, "missing shared definition refused")
    except resources.SharedResourceRefused:
        report.ok(True, "missing shared definition refused")
    bare = Draft202012Validator({"$ref": resources.KEY_REF})
    try:
        bare.is_valid("a")
        report.ok(False, "unbound alias refused without the installed resource")
    except Exception:
        report.ok(True, "unbound alias refused without the installed resource")
    check_owner_installs(report, root)
    check_goal_reader_install(report, fx, root)
    check_plugin_install(report, fx, root)


def goal_lookup(registry, uri):
    try:
        return registry.resolver().lookup(uri).contents
    except Exception:
        return None


def check_goal_reader_install(report, fx, root):
    report.section("goal_reader_install")
    import pm_goal_go_created as G
    spec = fx["goal_reader_install"]
    keys = fx["consumers"]
    manifest_path = root / "Plans/goal_created_reader_contracts/schema-dependencies.json"
    manifest = json.loads(manifest_path.read_bytes())
    report.equal([manifest["format_tag"], manifest["contract_version"]], list(G.DEPENDENCY_EDITION),
                 "reader selects the manifest edition")
    report.equal(len(manifest["resources"]), spec["resource_rows"], "manifest resource rows")
    report.equal(len(manifest["embedded_resources"]), spec["embedded_rows"], "manifest embedded rows")

    def source(path):
        target = root / path
        return target.read_bytes() if target.is_file() else b""

    installed, refusals = G.installed_registry(manifest, source)
    report.equal(sorted(refusals), sorted(spec["refused_stale_pins"]), "only the recorded stale pins are refused")
    report.equal(G.checks().dependency_refusals, refusals, "the reader's own registry is the installed manifest")
    for row in manifest["resources"]:
        data = source(row["source"])
        name = "goal.created/reader/install/dependency/" + row["logical_resource"]
        pinned = len(data) == row["byte_length"] and K.H(data) == row["bytes_sha256"]
        report.equal(name in refusals, not pinned, row["logical_resource"] + " installs exactly when its pin holds")
        if not pinned:
            continue
        document = json.loads(data)
        for uri in [row["resource_id"]] + ([row["retrieval_uri"]] if "retrieval_uri" in row else []):
            found = goal_lookup(installed, uri)
            report.ok(found is not None and G.plain_schema(found) == G.plain_schema(document),
                      row["logical_resource"] + " resolves at " + uri)
    for row in spec["changed_rows"]:
        report.ok("goal.created/reader/install/dependency/" + row not in refusals, row + " (changed by this batch) installed")
    old = G.registry()
    for uri in spec["key_lookups"] + spec["snapshot_lookups"]:
        report.equal(goal_lookup(old, uri) is None, True, "old reader graph lacks " + uri)
    for uri in spec["key_lookups"]:
        report.equal(G.plain_schema(goal_lookup(installed, uri)), keys["definition"], "installed registry resolves the key at " + uri)
    snapshot = Draft202012Validator({"$ref": spec["snapshot_lookups"][0]}, registry=installed)
    for value in keys["accepted"]:
        report.ok(snapshot.is_valid(value), f"installed snapshot key accepts {value[:20]!r}")
    for value in keys["refused"]:
        report.ok(not snapshot.is_valid(value), f"installed snapshot key refuses {str(value)[:20]!r}")
    report.ok(snapshot.is_valid(None), "installed snapshot key keeps its null branch")
    for uri in old:
        report.ok(G.plain_schema(goal_lookup(installed, uri) or {}) == G.plain_schema(goal_lookup(old, uri) or {}),
                  "old reader graph kept at " + uri)
    bindings = json.loads((root / "Plans/goal_created_reader_contracts/resource-bindings.json").read_bytes())["resources"]
    report.equal(sorted(row["logical_resource"] for row in bindings), sorted(G.RESOURCE_FILES), "seven fixed leaves")
    report.equal(len(bindings), 7, "leaf count")
    retrieval = json.loads((root / "Plans/goal_created_reader_contracts/schema-retrieval-bindings.json").read_bytes())["bindings"]
    report.equal([row["logical_resource"] for row in retrieval], [spec["active_v3"]], "single active-v3 mapping")
    v3 = json.loads((root / G.RESOURCE_FILES[spec["active_v3"]].relative_to(G.ROOT)).read_bytes())
    report.ok(G.plain_schema(goal_lookup(installed, retrieval[0]["retrieval_uri"]) or {}) == G.plain_schema(v3),
              "active-v3 retrieval resolves to the v3 payload schema")
    approval = next(row for row in manifest["resources"] if row["resource_id"] == spec["approval_resource_id"])
    shared_bytes = source(approval["source"])
    widened = json.loads(shared_bytes)
    widened["$defs"]["approval_scope_key"]["maxLength"] = 300
    widened_bytes = json.dumps(widened, indent=2).encode()
    other = dict(json.loads(shared_bytes), **{"$id": "pm.other.v1"})
    other_bytes = json.dumps(other, indent=2).encode()
    runtime = next(row for row in manifest["resources"] if row["logical_resource"] == spec["runtime_row"])
    changed_runtime = json.loads(source(runtime["source"]))
    changed_runtime["$defs"]["fixture_added"] = {"type": "null"}
    changed_runtime_bytes = json.dumps(changed_runtime, indent=2).encode()

    def repinned(rows, logical, data, **fields):
        out = copy.deepcopy(rows)
        for row in out:
            if row["logical_resource"] == logical:
                row.update(byte_length=len(data), bytes_sha256=K.H(data), **fields)
        return out

    def bytes_for(overrides):
        return lambda path: overrides.get(path, source(path))

    edition = dict(manifest, contract_version="2.0.0")
    duplicate = dict(manifest, resources=manifest["resources"] + [copy.deepcopy(approval)])
    moved_alias = copy.deepcopy(manifest)
    for row in moved_alias["resources"]:
        if row["resource_id"] == spec["approval_resource_id"]:
            row["retrieval_uri"] = "https://puppetmaster.local/Plans/approval_scope_contracts.other.schema.json"
    cut = dict(manifest, resources=[row for row in manifest["resources"] if row is not approval])
    embedded = copy.deepcopy(manifest)
    embedded["embedded_resources"][0]["complete_document_sha256"] = "0" * 64
    swapped = dict(manifest, resources=repinned(manifest["resources"], approval["logical_resource"], other_bytes))
    widened_pinned = dict(manifest, resources=repinned(manifest["resources"], approval["logical_resource"], widened_bytes))
    conflict = dict(manifest, resources=repinned(manifest["resources"], spec["runtime_row"], changed_runtime_bytes))
    cases = (
        ("other edition", edition, source, ["goal.created/reader/install/dependencies/edition"], False),
        ("changed bytes under the old pin", manifest, bytes_for({approval["source"]: widened_bytes}),
         ["goal.created/reader/install/dependency/" + approval["logical_resource"], spec["required_lookup_refusal"]], False),
        ("swapped same-URI resource", swapped, bytes_for({approval["source"]: other_bytes}),
         ["goal.created/reader/install/dependency/" + approval["logical_resource"], spec["required_lookup_refusal"]], False),
        ("second same-identity row", duplicate, source,
         ["goal.created/reader/install/dependency/" + approval["logical_resource"]], True),
        ("guessed alias", moved_alias, source, [spec["required_lookup_refusal"]], "logical"),
        ("row omitted", cut, source, [spec["required_lookup_refusal"]], False),
        ("approval bytes unavailable", manifest, bytes_for({approval["source"]: b""}),
         ["goal.created/reader/install/dependency/" + approval["logical_resource"], spec["required_lookup_refusal"]], False),
        ("embedded digest", embedded, source,
         ["goal.created/reader/install/embedded/" + manifest["embedded_resources"][0]["retrieval_uri"]], True),
        ("conflicting copy of an old graph resource", conflict, bytes_for({runtime["source"]: changed_runtime_bytes}),
         ["goal.created/reader/install/conflict/" + runtime["resource_id"]], True),
    )
    for label, document, reader, extra, resolves in cases:
        registry, refused = G.installed_registry(document, reader)
        report.equal(sorted(set(refused) - set(spec["refused_stale_pins"])), sorted(extra), "manifest " + label + " refusals")
        alias_found = goal_lookup(registry, spec["key_lookups"][1]) is not None
        logical_found = goal_lookup(registry, spec["key_lookups"][0]) is not None
        if resolves == "logical":
            report.equal([logical_found, alias_found], [True, False], "manifest " + label + " binds only the declared alias")
        else:
            report.equal(alias_found and logical_found, resolves, "manifest " + label + " key lookup")
    world = G.reader_world()
    report.equal(G.read(world), set(), "reader read positive under the default installed graph")
    report.equal(G.read(world, G.Checks(manifest, source)), set(), "reader read positive under the stored manifest and bytes")
    for label, document, reader, extra, resolves in cases:
        refused = G.read(world, G.Checks(document, reader))
        report.equal(refused, set(G.installed_registry(document, reader)[1]),
                     "reader read with " + label + " returns exactly the installation refusals before normal processing")
        report.ok(bool(refused), "reader read with " + label + " is refused")
    registry, refused = G.installed_registry(widened_pinned, bytes_for({approval["source"]: widened_bytes}))
    widened_key = Draft202012Validator({"$ref": spec["snapshot_lookups"][0]}, registry=registry)
    report.ok(widened_key.is_valid("a" * 300), "a repinned widened resource is the one the snapshot key reads")
    report.ok(not snapshot.is_valid("a" * 300), "the installed current resource refuses the widened key")


def plugin_registry(verify, root):
    try:
        return verify.offline_schema_registry(root)
    except ValueError as error:
        return "refused:" + type(error).__name__


def plugin_outcome(verify, registry, schema, case, value):
    if isinstance(registry, str):
        return registry
    try:
        _, selected = verify.select_definition(schema, dict(case, instance=value), value, require_valid=True, registry=registry)
    except ValueError:
        return "rejected"
    return "rejected" if list(verify.validator_for(schema, selected, registry).iter_errors(value)) else "accepted"


def plugin_tree(root, target, shared=None):
    plans = target / "Plans"
    plans.mkdir(parents=True)
    graph = root / "Plans/application_workflow_source_graph.json"
    names = {path.name for path in (root / "Plans").glob("*.schema.json")}
    names |= {Path(row["path"]).name for row in json.loads(graph.read_bytes())["resources"]}
    names.add(graph.name)
    for name in sorted(names):
        (plans / name).write_bytes((root / "Plans" / name).read_bytes())
    if shared is not None:
        (target / resources.SHARED_PATH).write_bytes(shared)
    return target


def check_plugin_install(report, fx, root):
    report.section("plugin_install")
    import importlib.util
    import tempfile
    import pm_projects_refresh_contracts as P
    loader = importlib.util.spec_from_file_location("pm_new_contracts_verify_install", root / "scripts/pm-new-contracts-verify.py")
    verify = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(verify)
    spec = fx["plugin_install"]
    schema = json.loads((root / spec["schema"]).read_bytes())
    case = next(item for item in json.loads((root / spec["fixtures"]).read_bytes())["positive"] if item["name"] == spec["case"])
    original = case["instance"]
    long_key = copy.deepcopy(original)
    holder = long_key
    for part in spec["key_path"][:-1]:
        holder = holder[part]
    holder[spec["key_path"][-1]] = "a" * spec["widened_max_length"]
    authentic = plugin_registry(verify, root)
    report.equal(plugin_outcome(verify, authentic, schema, case, original), "accepted", "plugin positive request accepted under the installed graph")
    report.equal(plugin_outcome(verify, authentic, schema, case, long_key), "rejected", "plugin request with an over-long approval key rejected under the installed graph")
    for name in resources.RETRIEVAL_NAMES:
        report.equal(goal_lookup(P.Corpus(root).registry, name), resources.shared_document(root),
                     "Projects corpus binds " + name + " to the authenticated shared resource")
    shared = json.loads(resources.shared_bytes(root))
    widened = copy.deepcopy(shared)
    widened["$defs"]["approval_scope_key"]["maxLength"] = spec["widened_max_length"]
    other = dict(copy.deepcopy(shared), **{"$id": "pm.other.v1"})
    with tempfile.TemporaryDirectory() as scratch:
        clean = plugin_tree(root, Path(scratch) / "clean")
        clean_registry = plugin_registry(verify, clean)
        report.equal(plugin_outcome(verify, clean_registry, schema, case, original), "accepted", "plugin positive request accepted under an unchanged copied tree")
        report.equal(plugin_outcome(verify, clean_registry, schema, case, long_key), "rejected", "over-long approval key rejected under an unchanged copied tree")
        for label, document, expected in (("widened same-identity", widened, "refused:SharedResourceRefused"),
                                          ("other-identity", other, "refused:SharedResourceRefused")):
            tree = plugin_tree(root, Path(scratch) / label, json.dumps(document, indent=2).encode())
            registry = plugin_registry(verify, tree)
            for value_label, value in (("positive", original), ("over-long key", long_key)):
                report.equal(plugin_outcome(verify, registry, schema, case, value), expected,
                             "plugin " + value_label + " request under a " + label + " shared resource")
            try:
                P.Corpus(tree)
                corpus = "built"
            except resources.SharedResourceRefused:
                corpus = "refused"
            report.equal(corpus, "refused", "Projects corpus refuses a " + label + " shared resource")


def install_outcome(call):
    try:
        call()
    except Exception as error:
        return "refused:" + type(error).__name__
    return "installed"


def executor_install(refs, context, context_path, bundle):
    original = resources.shared_bytes

    def installed(root=resources.ROOT):
        if resources.SHARED_PATH not in bundle:
            raise FileNotFoundError(resources.SHARED_PATH)
        if bundle[resources.SHARED_PATH] is None:
            raise ValueError("shared approval scope resource is null")
        return bundle[resources.SHARED_PATH]

    resources.shared_bytes = installed
    try:
        return refs.preflight_shared(copy.deepcopy(context), context_path)
    finally:
        resources.shared_bytes = original


def check_owner_installs(report, root):
    report.section("owner_installs")
    data = (root / resources.SHARED_PATH).read_bytes()
    report.equal([len(data), K.H(data)], [resources.SHARED_BYTE_LENGTH, resources.SHARED_SHA256],
                 "the installer pin is the current shared bytes")
    shared = json.loads(data)
    widened = copy.deepcopy(shared)
    widened["$defs"]["approval_scope_key"]["maxLength"] = 300
    edition = dict(shared, **{"$id": "pm.approval_scope_contracts.v2"})
    unused = copy.deepcopy(shared)
    unused["$defs"]["unused_branch"] = {"anyOf": [{"type": "null"}, {"$ref": "#/$defs/absent_resource"}]}
    copy_name, unknown_name = "Plans/approval_scope_contracts.copy.schema.json", "Plans/unregistered.schema.json"
    bundles = {
        "positive": {resources.SHARED_PATH: data},
        "malformed": {resources.SHARED_PATH: b"{not json"},
        "omission": {},
        "null": {resources.SHARED_PATH: None},
        "wrong bytes": {resources.SHARED_PATH: json.dumps(widened, indent=2).encode()},
        "wrong edition": {resources.SHARED_PATH: json.dumps(edition, indent=2).encode()},
        "unused dangling reference": {resources.SHARED_PATH: json.dumps(unused, indent=2).encode()},
        "second same-identity resource": {resources.SHARED_PATH: data, copy_name: data},
        "unknown resource": {resources.SHARED_PATH: data, unknown_name: b'{"$id":"pm.unregistered.v1"}'},
    }
    for name, bundle in bundles.items():
        report.equal(install_outcome(lambda bundle=bundle: resources.admit_bundle(bundle)).split(":")[0],
                     "installed" if name == "positive" else "refused", "loader install " + name)
    for name, document in (("wrong bytes", widened), ("wrong edition", edition), ("unused dangling reference", unused)):
        report.equal(install_outcome(lambda document=document: resources.with_shared(root=root, document=document)).split(":")[0],
                     "refused", "registry install " + name)
    import pm_w3f_event_oracles as W
    base = {"family": W.FAMILIES[0], "path": "install",
            "resources": dict({f: W.payload_schema(f) for f in W.FAMILIES}, **{resources.SHARED_PATH: W.current_shared()})}
    w3f = {"positive": lambda c: None,
           "malformed": lambda c: c["resources"].__setitem__(resources.SHARED_PATH, "not a schema"),
           "omission": lambda c: c["resources"].pop(resources.SHARED_PATH),
           "null": lambda c: c["resources"].__setitem__(resources.SHARED_PATH, None),
           "wrong bytes": lambda c: c["resources"].__setitem__(resources.SHARED_PATH, copy.deepcopy(widened)),
           "wrong edition": lambda c: c["resources"].__setitem__(resources.SHARED_PATH, copy.deepcopy(edition)),
           "unused dangling reference": lambda c: c["resources"].__setitem__(resources.SHARED_PATH, copy.deepcopy(unused)),
           "second same-identity resource": lambda c: c["resources"].__setitem__(copy_name, copy.deepcopy(shared)),
           "unknown resource": lambda c: c["resources"].__setitem__(unknown_name, {"$id": "pm.unregistered.v1",
                                                                                   "type": "object"})}
    for name, change in w3f.items():
        case = copy.deepcopy(base)
        change(case)
        first, _, errors = W.evaluate(case)
        report.equal([first is None, errors], [name == "positive", []], "W3F install " + name)
    import pm_executor_schema_refs as R
    context_path = "Plans/execution_unit_context.schema.json"
    context = load_json(root, context_path)
    report.equal(install_outcome(lambda: R.preflight_shared(copy.deepcopy(context), context_path)), "installed",
                 "Executor context install positive")
    dangling = copy.deepcopy(context)
    dangling.setdefault("$defs", {})["unused_branch"] = {"anyOf": [{"type": "null"}, {"$ref": "#/$defs/absent_resource"}]}
    report.equal(install_outcome(lambda: R.preflight_shared(dangling, context_path)).split(":")[0], "refused",
                 "Executor context install unused definition with a missing local target")
    report.equal(install_outcome(lambda: R.install_dependency_schema(copy.deepcopy(context), context_path)), "installed",
                 "Executor dependency install positive under the offline dependency walk")
    for label, ref, expected in (("an unbound repository-local HTTPS", "https://puppetmaster.local/Plans/absent_dependency.schema.json", "refused"),
                                 ("an unbound relative", "absent_dependency.schema.json#/$defs/x", "refused"),
                                 ("a missing pointer in a bound", "https://puppetmaster.local/Plans/event_record.schema.json#/$defs/absent_definition", "refused"),
                                 ("a bound target whose own reference dangles in a", "https://puppetmaster.local/schemas/application-workflows/1.0.0/contracts.schema.json#/$defs/Goal_storage_body_application_v1", "refused"),
                                 ("a bound repository-local HTTPS", "https://puppetmaster.local/Plans/event_record.schema.json", "installed")):
        external = copy.deepcopy(context)
        external.setdefault("$defs", {})["unused_external"] = {"$ref": ref}
        report.equal(install_outcome(lambda external=external: R.install_dependency_schema(external, context_path)).split(":")[0],
                     expected, "Executor dependency install unused definition with " + label + " reference")
        lane_failures = R.check_lane_schemas([], load=lambda path, external=external: external if path == context_path else R.load_plan_schema(path))
        report.equal([path for path, _ in lane_failures], [] if expected == "installed" else [context_path],
                     "Executor lane installation with " + label + " reference in an unused context definition")
    report.equal(R.check_lane_schemas([]), [], "Executor lane installation positive on the stored context")
    for name, bundle in bundles.items():
        if set(bundle) - {resources.SHARED_PATH}:
            continue
        report.equal(install_outcome(lambda bundle=bundle: executor_install(R, context, context_path, bundle)).split(":")[0],
                     "installed" if name == "positive" else "refused", "Executor context install " + name)
    report.equal(install_outcome(lambda: R._shared_registry("0" * 64)).split(":")[0], "refused",
                 "Executor shared registry wrong bytes")
    report.equal(R.check_lane_schemas([]), [], "Executor lane list walks the context dependency")


UNIT_TEXTS = {}


def unit_text(root, path, unit):
    identity = file_identity(root, path) + (unit,)
    if identity not in UNIT_TEXTS:
        UNIT_TEXTS[identity] = parsed_unit_text(root, path, unit)
    return UNIT_TEXTS[identity]


def parsed_unit_text(root, path, unit):
    text = (root / path).read_text(encoding="utf-8")
    for block in re.findall(r"```yaml\n(.*?)\n```", text, flags=re.S):
        if re.search(r"^plan_unit_id: " + re.escape(unit) + r"$", block, flags=re.M):
            return yaml.safe_load(block)["canonical_text"]
    raise K.Refused("unit_missing", unit)


def table_rows(text, columns):
    lines = text.splitlines()
    header = "| " + " | ".join(columns) + " |"
    if header not in lines:
        raise K.Refused("registration_table_missing", columns[1])
    start = lines.index(header) + 2
    rows = []
    for line in lines[start:]:
        if not line.startswith("| "):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
        if len(cells) != len(columns):
            raise K.Refused("registration_row_shape", line[:60])
        rows.append(cells)
    return rows


def companion_failures(inventory, ps_rows, sp_rows, required=REQUIRED_CONTEXTS, registry=None):
    failures = []
    expected = {row["id"]: row for row in inventory["registrations"]}
    contexts = {row["context"] for row in inventory["registrations"]}
    for context in required:
        if context not in contexts:
            failures.append(("context_missing", context))
    ps = {}
    for cells in ps_rows:
        if cells[0] in ps:
            failures.append(("duplicate_registration", cells[0]))
        ps[cells[0]] = dict(zip(PS_FIELDS, cells))
    sp = {}
    for cells in sp_rows:
        if cells[0] in sp:
            failures.append(("duplicate_storage_binding", cells[0]))
        sp[cells[0]] = dict(zip(SP_FIELDS, cells))
    for name, row in expected.items():
        if name not in ps:
            failures.append(("companion_missing", name))
        else:
            for field in PS_FIELDS:
                if ps[name][field] != str(row[field]):
                    failures.append(("companion_misbound", name, field))
            if ps[name]["activation"] != ACTIVATION:
                failures.append(("producer_enabled_early", name))
        if name not in sp:
            failures.append(("storage_binding_missing", name))
        else:
            for field in SP_FIELDS:
                if sp[name][field] != str(row[field]):
                    failures.append(("storage_misbound", name, field))
            for partition in row.get("partitions") or []:
                if partition["store"] not in sp[name]["storage_partition"]:
                    failures.append(("partition_unregistered", name, partition["scope"]))
                if partition["snapshot"] not in sp[name]["physical_binding"]:
                    failures.append(("partition_binding_unregistered", name, partition["scope"]))
        if not row.get("partitions"):
            failures.append(("partition_missing", name))
        for field in PS_FIELDS + SP_FIELDS:
            if not str(row.get(field, "")).strip():
                failures.append(("registration_field_empty", name, field))
        if registry is not None and row.get("status") == "enabled" and any(
                partition["snapshot"] == OPERATION_SNAPSHOT for partition in row.get("partitions") or []):
            state = operation_family_state(registry)
            if state != "registered":
                failures.append(("storage_family_" + state, name))
        pending = registry_pending(registry, row.get("physical_registry"))
        if (row.get("status") == "pending_physical_registration") != pending:
            failures.append(("physical_registration_status_mismatch", name))
        if row.get("status") not in ("enabled", "pending_physical_registration"):
            failures.append(("registration_status_unknown", name))
    for name in ps.keys() - expected.keys():
        failures.append(("unclassified_registration", name))
    for name in sp.keys() - expected.keys():
        failures.append(("unclassified_storage_binding", name))
    routed = {}
    for producer in inventory["producers"]:
        names = producer["registrations"]
        if not names or any(r not in expected for r in names):
            failures.append(("unclassified_producer", producer["producer"]))
            continue
        if [expected[r]["context"] for r in names] != producer.get("contexts"):
            failures.append(("producer_route_mismatch", producer["producer"]))
        if sorted(r for r in names if expected[r]["status"] != "enabled") != sorted(producer.get("pending", [])):
            failures.append(("producer_enabled_on_pending_registration", producer["producer"]))
        for r in names:
            routed.setdefault(r, []).append(producer["producer"])
    for name in expected:
        if len(routed.get(name, [])) != 1:
            failures.append(("registration_route_count", name, len(routed.get(name, []))))
    for consumer in inventory["consumers"]:
        for name, _ in source_clauses(consumer["source"]):
            if name == NODE_SNAPSHOT_JOIN:
                if consumer_partitions(consumer) != ["project"] or not snapshot_join_sources(inventory):
                    failures.append(("consumer_partition_unregistered", consumer["consumer"]))
                continue
            source = expected.get(name)
            if source is None:
                failures.append(("unclassified_consumer_source", consumer["consumer"]))
            elif source["status"] != "enabled":
                failures.append(("consumer_source_not_enabled", consumer["consumer"]))
            elif not set(consumer_partitions(consumer)) <= {p["scope"] for p in source["partitions"]}:
                failures.append(("consumer_partition_unregistered", consumer["consumer"]))
    failures.extend(activation_failures(inventory))
    return failures


def copy_rows(text):
    return [{"consumer": consumer, "owners": re.findall(r"`([^`]+)`", owners), "source": source, "partition": partition}
            for consumer, owners, source, partition in table_rows(text, COPY_COLUMNS)]


def json_pointer(document, pointer):
    target = document
    for part in [p for p in pointer.split("/") if p]:
        part = part.replace("~1", "/").replace("~0", "~")
        if isinstance(target, list) and part.isdigit() and int(part) < len(target):
            target = target[int(part)]
        elif isinstance(target, dict) and part in target:
            target = target[part]
        else:
            raise K.Refused("owner_location_missing", pointer)
    return target


def owner_location(root, location):
    path, _, fragment = location.partition("#")
    if not (root / path).is_file():
        raise K.Refused("owner_location_missing", location)
    document = load_json(root, path)
    if fragment.startswith("family:"):
        found = [i for i, family in enumerate(document.get("families", [])) if family.get("family_id") == fragment[7:]]
        if len(found) != 1:
            raise K.Refused("owner_location_missing", location)
        fragment = "/families/" + str(found[0])
    return path, fragment, json_pointer(document, fragment)


def shared_key_locations(root):
    paths = sorted(p for p in (root / "Plans").rglob("*.schema.json")) + [root / STORAGE_REGISTRY]
    found = set()

    def walk(value, path, location):
        if isinstance(value, dict):
            if resources.is_shared_ref(value.get("$ref")):
                found.add((path, location))
            for key, child in value.items():
                walk(child, path, location + "/" + key.replace("~", "~0").replace("/", "~1"))
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, path, location + "/" + str(index))

    for path in paths:
        try:
            document = json.loads(path.read_bytes())
        except ValueError:
            continue
        walk(document, path.relative_to(root).as_posix(), "")
    return found


def consumer_failures(inventory, copies, root, locations=None):
    failures = []
    rows = {row["id"]: row for row in inventory["registrations"]}
    listed = [(c["consumer"], c["source"], c["partition"]) for c in inventory["consumers"]]
    canon = [(c["consumer"], c["source"], c["partition"]) for c in copies]
    by_name = {c["consumer"]: c for c in copies}
    for consumer, source, partition in listed:
        if consumer not in by_name:
            failures.append(("consumer_not_in_owner_table", consumer))
        elif (consumer, source, partition) not in canon:
            failures.append(("consumer_source_mismatch", consumer))
    eligible = snapshot_join_sources(inventory)
    for consumer, source, partition in canon:
        if (consumer, source, partition) not in listed:
            failures.append(("consumer_row_missing", consumer))
        for name, _ in source_clauses(source):
            if name == NODE_SNAPSHOT_JOIN:
                if partition != "project" or not eligible:
                    failures.append(("consumer_source_not_enabled", consumer))
                continue
            row = rows.get(name)
            if row is None or row["status"] != "enabled" or not set(partition.split(", ")) <= {p["scope"] for p in row["partitions"]}:
                failures.append(("consumer_source_not_enabled", consumer))
        for location in by_name[consumer]["owners"]:
            try:
                location_source(by_name[consumer], location)
            except K.Refused:
                failures.append(("consumer_source_clause_unbound", consumer, location))
    if len(set(canon)) != len(canon) or len(by_name) != len(copies):
        failures.append(("consumer_row_duplicated",))
    owned = []
    for copy in copies:
        if not copy["owners"]:
            failures.append(("consumer_owner_missing", copy["consumer"]))
        for location in copy["owners"]:
            try:
                path, pointer, target = owner_location(root, location)
            except K.Refused:
                failures.append(("consumer_owner_missing", copy["consumer"], location))
                continue
            if not any(resources.is_shared_ref(ref) for ref in resources.all_refs(target)):
                failures.append(("consumer_owner_unbound", copy["consumer"], location))
            owned.append((path, pointer, copy["consumer"]))
    for path, location in sorted(shared_key_locations(root) if locations is None else locations):
        holders = {consumer for owner_path, pointer, consumer in owned
                   if owner_path == path and (location == pointer or location.startswith(pointer + "/"))}
        if len(holders) != 1:
            failures.append(("consumer_location_unlisted" if not holders else "consumer_location_ambiguous", path + "#" + location))
    return failures


def operation_family_state(registry):
    families = [family for family in registry["families"] if family.get("value_schema_id") == "pm.storage_value." + OPERATION_SNAPSHOT]
    if len(families) != 1:
        return "unregistered"
    if families[0].get("status") != "materialized":
        return "unmaterialized"
    if not any("native adoption unavailable" in producer for producer in families[0].get("producer", [])):
        return "adoption_overclaimed"
    return "registered"


def registry_pending(registry, disposition):
    if registry is None or disposition is None:
        return False
    rows = [row for row in registry["contract_family_dispositions"]
            if isinstance(row, dict) and row.get("disposition_id") == disposition]
    return len(rows) == 1 and rows[0].get("physical_family_status") == "physical_family_registration_pending"


def activation_failures(inventory):
    failures = []
    log = [tuple(event) for event in inventory.get("activation_log", [])]
    if len(set(log)) != len(log):
        failures.append(("activation_event_duplicated",))
    for row in inventory["registrations"]:
        name = row["id"]
        positions = {step: log.index((step, name)) for step in ("companion", "storage_binding", "producer")
                     if (step, name) in log}
        if "companion" not in positions:
            failures.append(("activation_companion_missing", name))
        if "storage_binding" not in positions:
            failures.append(("activation_storage_binding_missing", name))
        elif positions.get("companion", 1 << 30) > positions["storage_binding"]:
            failures.append(("storage_binding_before_companion", name))
        if row.get("status") == "enabled":
            if "producer" not in positions:
                failures.append(("activation_producer_missing", name))
            elif not positions.get("companion", 1 << 30) < positions.get("storage_binding", 1 << 30) < positions["producer"]:
                failures.append(("producer_enabled_early", name))
        elif "producer" in positions:
            failures.append(("producer_enabled_on_pending_registration", name))
    return failures


DICTIONARY_COLUMNS = ("Codes in wire order", "Meaning and required source")
EFFECT_SLOTS = (("repo_id", 5), ("worktree_id", 6), ("root_frame", 7))
RULE_SLOTS = (("normalized_pattern", 3), ("target_restriction", 5), ("root_frame", 6))


def member_dictionary(text):
    return {codes.strip("`"): codes.strip("`").split() for codes, _ in table_rows(text, DICTIONARY_COLUMNS)}


def admit_record(specs, row, record, inapplicable, dictionary):
    supplied = list(record) + ["sh"]
    for code, proof in (inapplicable or {}).items():
        if code not in dictionary.get(proof, ()):
            raise K.Refused("inapplicable_proof", code)
    return admit(scoped_spec(specs[row["admission"]], record.get("k") == "project"), supplied, set(inapplicable or {}))


def member_owner_failures(root, owners, row, record):
    failures = []
    for code, location in sorted(owners.get(row["admission"], {}).items()):
        if code not in record:
            continue
        path, _, pointer = location.partition("#")
        if not Draft202012Validator(json_pointer(load_json(root, path), pointer)).is_valid(record[code]):
            failures.append(("member_owner_invalid", row["id"], code))
    return failures


def protected_leaves(value):
    if isinstance(value, list):
        if value and value[0] == "protected.v1":
            return [value]
        return [leaf for child in value for leaf in protected_leaves(child)]
    return []


def holds_placeholder(value):
    if isinstance(value, list):
        return any(holds_placeholder(child) for child in value)
    return value == "fixture"


def empty_fields_effect(value):
    if isinstance(value, list):
        if len(value) == 4 and value[0] == "fields" and value[3] == []:
            return True
        return any(empty_fields_effect(child) for child in value)
    return False


def subject_owner_failures(row, record, subject, slots):
    name = row["id"]
    failures = []
    if holds_placeholder(subject):
        failures.append(("placeholder_subject", name))
    if subject[0] == "effect.v1":
        if not isinstance(subject[8], list) or not subject[8] or (
                row["context"] not in WEB_CONTEXTS and empty_fields_effect(subject[8])):
            failures.append(("effect_detail_empty", name))
        if "protected leaves" in row["owner_recipe"]:
            domain = record.get("to") or record.get("f")
            required = {tuple(slot["path"]) for slot in slots if slot["domain"] == domain}
            found = {tuple(leaf[2]) for leaf in protected_leaves(subject) if leaf[1] == domain}
            if not required or found != required:
                failures.append(("protected_leaf_missing", name))
    return failures


def subject_failures(row, vector, slots):
    subject, name = vector["subject"], row["id"]
    failures = subject_owner_failures(row, vector["record"], subject, slots)
    positions = EFFECT_SLOTS if subject[0] == "effect.v1" else RULE_SLOTS
    nulls = sorted(slot for slot, index in positions if subject[index] is None)
    if nulls != sorted(vector.get("subject_inapplicable", [])):
        failures.insert(1 if failures and failures[0][0] == "placeholder_subject" else 0, ("subject_inapplicability_unproven", name))
    return failures


OWNER_RULES = {}
WEB_CONTEXTS = ("route.web_invocation", "route.web_session_declaration")
RECIPE_CLASSES = (
    ("tool's section 2.3 family", "tool"), ("typed chat tool request", "tool"),
    ("pre-dispatch admission identity of the attempted effect", "tool"), ("command family", "process"),
    ("files family for a single file", "file"), ("files family for a directory", "directory"),
    ("files family outside the admitted roots", "external_directory"), ("SCM family", "scm"), ("actions family", "actions"),
    ("docker family", "docker"), ("k8s family", "k8s"), ("web family", "web"), ("grant G and declaration C", "web"),
    ("discovery projection", "discovery"), ("a2a target", "a2a"), ("durable pattern", "rule"))
TOOL_TARGETS = ("process", "file", "directory", "web", "web-batch", "discovery")
OWNER_EFFECT_DOMAINS = {"AS-EC-02": "approval", "AS-EC-10": "executor.unit", "AS-EC-11": "host", "AS-EC-12": "concern",
                        "AS-EC-13": "goal", "AS-EC-21": "owner", "AS-EC-22": "remote", "AS-EC-24": "denial",
                        "AS-EC-25": "cross_project", "AS-EC-26": "cross_project", "AS-EC-30": "plugin", "AS-EC-31": "skill",
                        "AS-EC-32": "provider"}
DOMAIN_TARGET_LENGTH = {"process": 2, "file": 3, "directory": 3, "discovery": 4, "scm": 6, "actions": 5, "docker": 6, "k8s": 5,
                        "a2a": 3}
EVIDENCE_MEMBERS = ("applicability", "attestations", "edition", "map", "partition", "registration", "subject")
ATTESTATION_MEMBERS = ("integrity", "leaf", "owner_revision", "recipe", "request_id", "source")


def recipe_class(row):
    found = [kind for phrase, kind in RECIPE_CLASSES if phrase in row["owner_recipe"]]
    return found[0] if found else "owner"


def recipe_targets(row, kind):
    if kind == "tool":
        return TOOL_TARGETS
    if kind == "external_directory":
        return ("directory",)
    if kind == "owner":
        return (OWNER_EFFECT_DOMAINS.get(row["id"]),)
    return (kind,)


def fields_effect_of(value):
    if isinstance(value, list) and len(value) == 4 and value[0] == "fields" and isinstance(value[3], list):
        return value
    return None


def effect_pairs(effect):
    return {pair[0]: pair[1] for pair in effect[3] if isinstance(pair, list) and len(pair) == 2 and isinstance(pair[0], str)}


def fields_effects(value):
    if not isinstance(value, list):
        return []
    found = [value] if fields_effect_of(value) is not None else []
    return found + [effect for child in value for effect in fields_effects(child)]


def owner_tuple_of(value):
    return isinstance(value, list) and len(value) == 5 and value[0] == "owner" and all(nonempty_text(part) for part in value[1:])


def root_reference(value):
    return value is None or nonempty_text(value)


def verb_effect(domain, detail):
    if not (isinstance(detail, list) and len(detail) == 2 and nonempty_text(detail[0])):
        return False
    effect = fields_effect_of(detail[1])
    return owner_tuple_of(detail[1]) or (effect is not None and effect[1] == domain and effect[2] == detail[0])


def effect_projection_failure(row, full, subject):
    _, family, axis, purpose, target, _, _, _, detail = subject
    if not (isinstance(target, list) and target and isinstance(target[0], str)):
        return "projection_mismatch"
    kind, domain, tool = recipe_class(row), target[0], full.get("to")
    if domain not in recipe_targets(row, kind) or (kind == "tool" and not nonempty_text(tool)):
        return "owner_domain_mismatch"
    if family != full["f"]:
        return "projection_mismatch"
    if domain in ("web", "web-batch"):
        return None
    if domain in DOMAIN_TARGET_LENGTH and len(target) != DOMAIN_TARGET_LENGTH[domain]:
        return "projection_mismatch"
    if domain == "process":
        held = (axis == tool and nonempty_text(target[1]) and isinstance(detail, list) and len(detail) == 9 and detail[0] == "cmd"
                and all(nonempty_text(detail[index]) for index in (1, 2, 6, 7, 8))
                and all(isinstance(detail[index], list) and all(nonempty_text(part) for part in detail[index]) for index in (4, 5))
                and isinstance(detail[3], str) and K.HEX64.fullmatch(detail[3]) is not None)
    elif domain == "file":
        held = (root_reference(target[1]) and nonempty_text(target[2]) and axis == tool and family == "file." + str(tool) and isinstance(detail, list)
                and detail[:1] == [tool] and (detail == ["read"] or verb_effect("files", detail)))
    elif domain == "directory":
        effect = fields_effect_of(detail[1]) if isinstance(detail, list) and len(detail) == 2 else None
        held = (root_reference(target[1]) and nonempty_text(target[2]) and effect is not None and effect[1] == "files" and nonempty_text(detail[0])
                and (axis == tool and family == "directory." + str(tool) and detail[0] == tool and effect[2] == tool
                     if tool is not None else axis == family and kind == "external_directory"))
    elif domain == "discovery":
        held = (axis == tool == family == "discover_paths" and all(part is None or (isinstance(part, list) and part) for part in target[1:3])
                and nonempty_text(target[3]) and isinstance(detail, list) and len(detail) == 10
                and detail[0] == "discover_paths" and all(nonempty_text(detail[index]) for index in (1, 2, 4, 9))
                and isinstance(detail[3], list) and detail[3][:3] == ["protected.v1", "discover_paths", ["query_text"]]
                and all(isinstance(detail[index], list) and detail[index][:1] == ["i"] for index in (5, 6))
                and (fields_effect_of(detail[7]) or [None])[1:3] == ["discovery", "current_context"]
                and (fields_effect_of(detail[8]) or [None])[1:3] == ["discovery", "policy_context"])
    elif domain in ("scm", "actions", "docker", "k8s"):
        held = (axis == domain and verb_effect(domain, detail) and purpose == detail[0] and family == domain + "." + detail[0]
                and all(nonempty_text(part) for part in target[1:]))
    elif domain == "a2a":
        held = (axis == family and verb_effect("a2a", detail) and purpose == detail[0] and family == "a2a." + detail[0]
                and nonempty_text(target[1]) and isinstance(target[2], str) and K.HEX64.fullmatch(target[2]) is not None)
    else:
        effect = fields_effect_of(detail[1]) if isinstance(detail, list) and len(detail) == 2 else None
        pairs = effect_pairs(effect) if effect is not None else {}
        held = (effect is not None and len(target) == 2 and nonempty_text(target[1]) and axis == family and detail[0] == family
                and effect[1:3] == [domain, family] and pairs.get("target") == ["s", target[1]])
        if held and domain == "executor.unit":
            held = pairs.get("role") == ["s", full.get("ro")]
        if held and domain == "plugin":
            tool_pair = pairs.get("tool")
            held = isinstance(tool_pair, list) and len(tool_pair) == 2 and tool_pair[0] == "s" and nonempty_text(tool_pair[1])
        if held and domain == "host":
            held = nonempty_text(full.get("h")) and target[1].startswith("host:" + full["h"] + "/")
    return None if held else "projection_mismatch"


def rule_projection_failure(full, subject):
    _, family, axis, pattern, action, restriction, _ = subject
    if not (isinstance(axis, list) and len(axis) == 4 and axis[0] == "rule-axis.v1" and nonempty_text(axis[3])):
        return "projection_mismatch"
    if not (pattern is None or isinstance(pattern, str)) or not (restriction is None or (
            isinstance(restriction, list) and restriction and isinstance(restriction[0], str))):
        return "projection_mismatch"
    if (family != full["f"] or family != "rule." + str(axis[2]) or axis[3] != full.get("to")
            or K.selector_kind(axis[3]) != axis[2] or action not in K.RULE_ACTIONS):
        return "projection_mismatch"
    return None


def root_failure(kind, full, subject):
    frame = subject[7] if subject[0] == "effect.v1" else subject[6]
    target = subject[4] if subject[0] == "effect.v1" else None
    tuples = []
    if frame is not None:
        if not (isinstance(frame, list) and len(frame) == 3 and frame[0] == "roots.v1" and isinstance(frame[2], list)):
            return "root_frame_shape"
        tuples = frame[2]
        if tuples and not (nonempty_text(full.get("h")) and nonempty_text(full.get("e"))):
            return "execution_location_unbound"
        try:
            canonical = K.roots(frame[1], copy.deepcopy(tuples), host=full.get("h") if tuples else None, environment=full.get("e"))
        except K.Refused as error:
            return error.code
        if canonical != frame:
            return "root_frame_noncanonical"
    if isinstance(target, list) and len(target) == 3 and target[0] in ("file", "directory"):
        if target[1] is None:
            return None if kind == "external_directory" else "target_root_unbound"
        if not nonempty_text(target[1]) or target[1] not in {item[2] for item in tuples}:
            return "target_root_unbound"
    return None


def leaf_at_position(leaf, subject):
    if subject[0] != "effect.v1":
        return False
    path = leaf[2]
    detail = subject[8]
    if leaf[1] == "discover_paths":
        if path == ["query_text"]:
            return isinstance(detail, list) and len(detail) == 10 and detail[3] is leaf
        context = fields_effect_of(detail[7]) if isinstance(detail, list) and len(detail) == 10 else None
        return (path[:1] == ["current_context"] and len(path) == 2 and context is not None
                and any(pair[1] is leaf and pair[0] == path[1] for pair in context[3] if isinstance(pair, list) and len(pair) == 2))
    if path in (["query"], ["task"]):
        target = subject[4]
        members = target[1] if isinstance(target, list) and target[:1] == ["web-batch"] else [target]
        return any(isinstance(member, list) and len(member) == 4 and member[3] is leaf for member in members)
    return any(pair[1] is leaf and [pair[0]] == path for effect in fields_effects(detail) for pair in effect[3]
               if isinstance(pair, list) and len(pair) == 2)


class OwnerRules:
    WEB_INVOCATION = "route.web_invocation"
    WEB_GRANT = "route.web_session_declaration"

    def __init__(self, fx, root):
        p, _, _, records, *_ = base_inputs(fx)
        inventory = fx["evidence_companions"]
        self.root = root
        self.inventory = inventory
        self.rows = {row["id"]: row for row in inventory["registrations"]}
        self.specs = fx["admission"]["producers"]
        self.dictionary = member_dictionary(unit_text(root, PERMISSIONS, inventory["permissions_unit"]))
        self.owners = inventory["member_owners"]
        self.slots = fx["protected_slots"]
        self.codecs = {(slot["domain"], tuple(slot["path"])): slot["codec"] for slot in self.slots}
        self.web = Web(fx, registry_of(fx), {"e1": records["e1"], "p": p}, root)
        self.validators = {}

    def member_valid(self, location, value):
        if location not in self.validators:
            path, _, pointer = location.partition("#")
            self.validators[location] = RecordValidator(json_pointer(load_json(self.root, path), pointer))
        return self.validators[location].is_valid(value)

    def applicability_failure(self, row, record, applicability):
        if not (isinstance(applicability, dict) and sorted(applicability) == ["members", "subject"]
                and isinstance(applicability["members"], dict) and isinstance(applicability["subject"], list)
                and all(isinstance(proof, str) for proof in applicability["members"].values())
                and all(isinstance(slot, str) for slot in applicability["subject"])):
            return "applicability_unproven"
        spec = scoped_spec(self.specs[row["admission"]], record.get("k") == "project")
        proofs = applicability["members"]
        try:
            admit_record(self.specs, row, record, proofs, self.dictionary)
        except K.Refused as error:
            return error.code
        if any(code not in spec["conditional"] for code in proofs):
            return "contradictory_applicability"
        return None

    def attestation_failure(self, subject, attestations):
        leaves = protected_leaves(subject)
        if not (isinstance(attestations, list) and all(isinstance(item, dict) and sorted(item) == list(ATTESTATION_MEMBERS)
                                                         for item in attestations)):
            return "attestation_shape"
        for leaf in leaves:
            if self.codecs.get((leaf[1], tuple(leaf[2]))) != leaf[3] or not leaf_at_position(leaf, subject):
                return "protected_leaf_slot"
        for leaf in leaves:
            matches = [item for item in attestations if item["leaf"] == leaf]
            if len(matches) != 1:
                return "attestation_missing"
            item = matches[0]
            if item["recipe"] != leaf[3]:
                return "attestation_recipe"
            if not (isinstance(item["owner_revision"], str) and K.DECIMAL.fullmatch(item["owner_revision"])
                    and nonempty_text(item["source"]) and nonempty_text(item["request_id"])):
                return "attestation_shape"
            try:
                K.verify_attestation(item)
            except (K.Refused, TypeError) as error:
                return getattr(error, "code", "attestation_invalid")
        if len(attestations) != len(leaves):
            return "attestation_unbound"
        if len({(item["owner_revision"], item["source"], item["request_id"]) for item in attestations}) > 1:
            return "attestation_unbound"
        return None

    def identity_failure(self, row, full, subject, applicability, attestations, partition):
        if not isinstance(full, dict):
            return "record_type"
        try:
            K.validate_record(full)
        except K.Refused as error:
            return error.code
        tag = "rule.v1" if row["admission"] == "durable_rule" else "effect.v1"
        if not isinstance(subject, list) or not subject or subject[0] != tag:
            return "subject_root_tag"
        if len(subject) != (9 if tag == "effect.v1" else 7):
            return "subject_shape"
        try:
            K.tree(subject)
        except K.Refused as error:
            return error.code
        record = {code: value for code, value in full.items() if code != "sh"}
        if full["sh"] != K.H(K.J(subject)):
            return "subject_mismatch"
        if partition is not None and not partition_matches(partition, full):
            return "partition_mismatch"
        failure = self.applicability_failure(row, record, applicability)
        if failure:
            return failure
        for code, location in sorted(self.owners.get(row["admission"], {}).items()):
            if code in full and not self.member_valid(location, full[code]):
                return "member_owner_invalid"
        failures = subject_owner_failures(row, full, subject, self.slots)
        if failures:
            return failures[0][0]
        positions = EFFECT_SLOTS if tag == "effect.v1" else RULE_SLOTS
        if sorted(slot for slot, index in positions if subject[index] is None) != sorted(applicability["subject"]):
            return "subject_inapplicability_unproven"
        for effect in fields_effects(subject):
            try:
                K.canonical_pairs(effect[3])
            except K.Refused as error:
                return error.code
        if tag == "effect.v1" and not (isinstance(subject[3], str) and all(value is None or nonempty_text(value) for value in subject[5:7])):
            return "projection_mismatch"
        kind = recipe_class(row)
        if tag == "rule.v1":
            failure = rule_projection_failure(full, subject)
        elif row["context"] == self.WEB_INVOCATION:
            failure = self.web.admission((full, subject, K.H(K.J(subject[4]))))
        elif row["context"] == self.WEB_GRANT:
            failure = self.web.grant_failure((full, subject, K.H(K.J(subject[4]))))
        else:
            failure = effect_projection_failure(row, full, subject)
            if failure is None and subject[4][0] in ("web", "web-batch"):
                failure = self.web.admission((full, subject, K.H(K.J(subject[4]))))
        if failure:
            return failure
        failure = root_failure(kind, full, subject)
        if failure:
            return failure
        return self.attestation_failure(subject, attestations)

    def identity(self, row, full, subject, applicability, attestations, partition=None):
        failure = self.identity_failure(row, full, subject, applicability, attestations, partition)
        if failure:
            raise K.Refused(failure, row["id"])
        return full


def current_rules(name):
    rules = OWNER_RULES.get("current")
    if rules is None:
        raise K.Refused("owner_rules_unavailable", name)
    return rules


@shared_validator("admitted_identity")
def admitted_identity(row, full, subject, applicability, attestations, partition=None):
    return current_rules(row["id"]).identity(row, full, subject, applicability, attestations, partition)


def vector_applicability(vector):
    return {"members": dict(vector.get("inapplicable") or {}), "subject": list(vector.get("subject_inapplicable", []))}


def proof_group(code):
    return next(group for group, codes in current_rules("restated").dictionary.items() if code in codes)


def restated(vector, record=None, subject=None):
    record = vector["record"] if record is None else record
    proofs = {code: proof for code, proof in (vector.get("inapplicable") or {}).items() if code not in record}
    proofs.update({code: proof_group(code) for code in vector["record"] if code not in record})
    out = dict(vector, record=record, inapplicable=proofs)
    if subject is not None:
        positions = EFFECT_SLOTS if subject[0] == "effect.v1" else RULE_SLOTS
        out["subject"] = subject
        out["subject_inapplicable"] = sorted(slot for slot, index in positions if subject[index] is None)
    return out


def evidence_bytes(inventory, name, scope, full, vector):
    return K.stored_bytes({"edition": inventory["edition"], "registration": name, "partition": scope, "map": full,
                           "subject": vector["subject"], "attestations": vector.get("attestations", []),
                           "applicability": vector_applicability(vector)})


@shared_validator("evidence_record")
def evidence_record(inventory, row, partition, data, digest):
    name = row["id"]
    if not isinstance(data, (bytes, bytearray)) or K.H(bytes(data)) != digest:
        raise K.Refused("evidence_integrity", name)
    evidence = decode_record(data, name)
    if not isinstance(evidence, dict) or sorted(evidence) != list(EVIDENCE_MEMBERS):
        raise K.Refused("evidence_shape", name)
    try:
        canonical = K.stored_bytes(evidence)
    except (UnicodeEncodeError, TypeError, ValueError):
        raise K.Refused("record_undecodable", name) from None
    if canonical != bytes(data):
        raise K.Refused("evidence_noncanonical", name)
    if evidence["edition"] != inventory["edition"]:
        raise K.Refused("evidence_edition", name)
    if evidence["registration"] != name or evidence["partition"] != partition["scope"]:
        raise K.Refused("registration_mismatch", name)
    full = admitted_identity(row, evidence["map"], evidence["subject"], evidence["applicability"], evidence["attestations"],
                             partition)
    return evidence, full


def install_owner_rules(fx, root):
    OWNER_RULES["current"] = OwnerRules(fx, root)


def tier_partition(row, tier):
    scope = tier.split(".")[0] if "." in tier else row["partitions"][0]["scope"]
    chosen = [p for p in row["partitions"] if p["scope"] == scope]
    if len(chosen) != 1:
        raise K.Refused("partition_unregistered", f"{row['id']}:{tier}")
    return chosen[0]


def partition_matches(partition, record):
    if any(record.get(code) in (None, "") for code in partition.get("requires", ())):
        return False
    if any(code in record for code in partition.get("excludes", ())):
        return False
    scope = partition["scope"]
    if scope in ("project", "operation"):
        return record.get("k") == "project" and "s" in record
    if scope == "application":
        return record.get("k") == "application" and "s" not in record
    if scope == "computer":
        return record.get("k") == "application" and "ck" in record and "c" in record and "s" not in record
    return record.get("k") == "application" and not any(code in record for code in ("s", "ck", "c"))


def build_joins(inventory, vectors):
    joins = {"store": {}, "snapshots": {}, "owners": {}, "log": []}
    for row in inventory["registrations"]:
        for tier, vector in vectors[row["id"]].items():
            partition = tier_partition(row, tier)
            full = K.bind(vector["record"], vector["subject"])
            evidence = evidence_bytes(inventory, row["id"], partition["scope"], full, vector)
            digest = K.H(evidence)
            joins["store"][digest] = evidence
            joins["log"].append(["evidence", row["id"], tier])
            snapshot = {"record": partition["snapshot"], "registration": row["id"], "partition": partition["scope"],
                        "evidence_ref": digest}
            joins["snapshots"][(row["id"], tier)] = snapshot
            joins["log"].append(["snapshot", row["id"], tier])
            joins["owners"][(row["id"], tier)] = {"registration": row["id"], "snapshot_ref": K.H(K.stored_bytes(snapshot)),
                                                  "key": K.key(full)[2]}
            joins["log"].append(["owner", row["id"], tier])
    return joins


OWNER_JOIN_MEMBERS = ("key", "registration", "snapshot_ref")
STORAGE_BINDING_MEMBERS = ("evidence_ref", "partition", "record", "registration")


@shared_validator("companion_join")
def resolve_companion(inventory, joins, row, tier):
    name = row["id"]
    if row["status"] != "enabled":
        raise K.Refused("registration_pending", name)
    if not registration_active(inventory, name):
        raise K.Refused("registration_inactive", name)
    owner = joins["owners"].get((name, tier))
    if owner is None:
        raise K.Refused("owner_record_missing", name)
    if not (isinstance(owner, dict) and sorted(owner) == list(OWNER_JOIN_MEMBERS) and all(nonempty_text(owner[field]) for field in owner)):
        raise K.Refused("owner_record_invalid", name)
    snapshot = joins["snapshots"].get((name, tier))
    if snapshot is None:
        raise K.Refused("storage_binding_missing", name)
    if not (isinstance(snapshot, dict) and sorted(snapshot) == list(STORAGE_BINDING_MEMBERS)
            and all(nonempty_text(snapshot[field]) for field in snapshot)):
        raise K.Refused("storage_binding_invalid", name)
    if K.H(K.stored_bytes(snapshot)) != owner["snapshot_ref"]:
        raise K.Refused("storage_binding_mismatch", name)
    partition = tier_partition(row, tier)
    if snapshot["registration"] != name or owner["registration"] != name:
        raise K.Refused("registration_mismatch", name)
    if snapshot["record"] != partition["snapshot"] or snapshot["partition"] != partition["scope"]:
        raise K.Refused("partition_mismatch", name)
    data = joins["store"].get(snapshot["evidence_ref"])
    if data is None:
        raise K.Refused("evidence_missing", name)
    _, full = evidence_record(inventory, row, partition, data, snapshot["evidence_ref"])
    K.verify(full, owner["key"])
    if not all(isinstance(entry, list) and len(entry) == 3 for entry in joins["log"]):
        raise K.Refused("commit_order", name)
    log = [entry for entry in joins["log"] if entry[1:] == [name, tier]]
    if sorted(map(tuple, log)) != sorted((step, name, tier) for step in ("evidence", "snapshot", "owner")):
        raise K.Refused("commit_order", name)
    steps = [joins["log"].index([step, name, tier]) for step in ("evidence", "snapshot", "owner")]
    if steps != sorted(steps):
        raise K.Refused("commit_order", name)
    return full, owner["key"]


NODE_SNAPSHOT_JOIN = "the node-bound snapshot join"


def snapshot_join_sources(inventory):
    return [row["id"] for row in inventory["registrations"] if row["status"] == "enabled" and any(
        p["scope"] == "project" and p["snapshot"] == "permission_snapshot_record.v1" and "n" in p.get("requires", ())
        for p in row["partitions"])]


def source_clauses(source):
    clauses = []
    for clause in source.split("; "):
        name, _, covered = clause.partition(" for ")
        clauses.append((name, re.split(r", | and ", covered) if covered else None))
    return clauses


def location_source(consumer, location=None):
    clauses = source_clauses(consumer["source"])
    if location is None:
        if len(clauses) != 1 or clauses[0][1] is not None:
            raise K.Refused("consumer_location_required", consumer["consumer"])
        return clauses[0][0]
    matched = [name for name, covered in clauses
               if covered is None or any(location.endswith("family:" + item) or location.endswith("/" + item) for item in covered)]
    if len(matched) != 1:
        raise K.Refused("consumer_location_unbound", consumer["consumer"])
    return matched[0]


def consumer_partitions(consumer):
    return consumer["partition"].split(", ")


def partition_tier(row, partition, tier="readable"):
    return tier if partition == row["partitions"][0]["scope"] else partition + "." + tier


def resolve_copy(inventory, joins, consumer, copied_key, tier="readable", partition=None, location=None, snapshot=None, registry=None,
                custody=None):
    rows = {row["id"]: row for row in inventory["registrations"]}
    source = location_source(consumer, location)
    partition = consumer_partitions(consumer)[0] if partition is None else partition
    if partition not in consumer_partitions(consumer):
        raise K.Refused("consumer_partition_unregistered", consumer["consumer"])
    if source == NODE_SNAPSHOT_JOIN:
        return resolve_snapshot_copy(inventory, joins, consumer, copied_key, tier, partition, snapshot, registry, custody)
    row = rows.get(source)
    if row is None:
        raise K.Refused("unclassified_consumer_source", consumer["consumer"])
    _, key = resolve_companion(inventory, joins, row, partition_tier(row, partition, tier))
    if copied_key != key:
        raise K.Refused("copy_mismatch", consumer["consumer"])
    return key


SNAPSHOT_IDENTITY = (("project_id", "s"), ("node_id", "n"), ("run_id", "r"))
SNAPSHOT_INTEGRITY_FIELDS = ("integrity_sha256", "integrity_ref")


def snapshot_integrity(snapshot):
    return K.H(K.stored_bytes({name: value for name, value in snapshot.items() if name not in SNAPSHOT_INTEGRITY_FIELDS}))


SNAPSHOT_LINEAGE = ("project_id", "run_id", "node_id", "attempt_id", "snapshot_id")
SNAPSHOT_DIMENSIONS = ((None, "requested_account_binding", "rb"), (None, "effective_account_binding", "eb"),
                       ("actor_surface_context", "execution_role", "ro"), ("actor_surface_context", "surface_id", "sf"),
                       ("actor_surface_context", "project_id", "s"), ("actor_surface_context", "thread_id", "t"),
                       ("actor_surface_context", "run_id", "r"), ("runtime_identity_context", "provider_family_id", "pf"),
                       ("runtime_identity_context", "requested_runtime_identity", "ri"),
                       ("runtime_identity_context", "effective_runtime_identity", "ei"), ("runtime_identity_context", "host_ref", "hr"),
                       ("runtime_identity_context", "transport_host_ref", "th"), ("runtime_identity_context", "upstream_provider_ref", "up"),
                       ("runtime_identity_context", "repo_id", 5), ("runtime_identity_context", "worktree_id", 6))
SNAPSHOT_PLATFORMS = (("requested_platform", "rp"), ("effective_platform", "ep"))
SNAPSHOT_UNPROJECTED = ((None, "approval_target_ref"), ("actor_surface_context", "surface_route"))


def snapshot_store_key(snapshot):
    return "permission_snapshot_record.v1:" + str(snapshot.get("project_id")) + ":" + str(snapshot.get("snapshot_id"))


def integrity_receipt(snapshot):
    return {"snapshot_key": snapshot_store_key(snapshot), "integrity_sha256": snapshot.get("integrity_sha256"),
            "source_event_ref": snapshot.get("source_event_ref")}


def attempt_event(project_id, run_id, node_id, attempt_id, snapshot_id):
    return {"project_id": project_id, "run_id": run_id, "node_id": node_id, "attempt_id": attempt_id, "snapshot_id": snapshot_id}


def write_snapshot(custody, snapshot):
    key = snapshot_store_key(snapshot)
    data = K.stored_bytes(snapshot)
    if custody["snapshots"].get(key, data) != data:
        raise K.Refused("snapshot_immutable", key)
    custody["snapshots"][key] = data
    custody["integrity"][snapshot["integrity_ref"]] = integrity_receipt(snapshot)
    return key


def snapshot_custody(snapshot, event):
    custody = {"snapshots": {}, "integrity": {}, "events": {snapshot["source_event_ref"]: copy.deepcopy(event)}}
    write_snapshot(custody, snapshot)
    return custody


def snapshot_custody_failure(custody, snapshot):
    if not isinstance(custody, dict):
        return "snapshot_custody_missing"
    stored = custody.get("snapshots", {}).get(snapshot_store_key(snapshot))
    if stored is None:
        return "snapshot_unresolved"
    if stored != K.stored_bytes(snapshot):
        return "snapshot_copy_mismatch"
    if custody.get("integrity", {}).get(snapshot["integrity_ref"]) != integrity_receipt(snapshot):
        return "snapshot_integrity_unbound"
    event = custody.get("events", {}).get(snapshot["source_event_ref"])
    if not isinstance(event, dict) or not same_values(tuple(event.get(field) for field in SNAPSHOT_LINEAGE),
                                                      tuple(snapshot.get(field) for field in SNAPSHOT_LINEAGE)):
        return "snapshot_lineage_mismatch"
    return None


def snapshot_dimension(subject, full, member):
    if isinstance(member, int):
        return subject[member] if isinstance(subject, list) and len(subject) > member else None
    return full.get(member)


def snapshot_context_failure(snapshot, full, subject):
    for container, field, member in SNAPSHOT_DIMENSIONS:
        holder = snapshot if container is None else snapshot.get(container)
        if not isinstance(holder, dict) or not same_values((holder.get(field),), (snapshot_dimension(subject, full, member),)):
            return "snapshot_context_mismatch"
    runtime = snapshot.get("runtime_identity_context")
    for field, member in SNAPSHOT_PLATFORMS:
        if member in full and not same_values((runtime.get(field),), (full[member],)):
            return "snapshot_context_mismatch"
    for container, field in SNAPSHOT_UNPROJECTED:
        holder = snapshot if container is None else snapshot.get(container)
        if holder.get(field) is not None:
            return "snapshot_context_unverified"
    return None


@shared_validator("snapshot_record")
def resolve_snapshot_copy(inventory, joins, consumer, copied_key, tier, partition, snapshot, registry, custody=None):
    if not isinstance(snapshot, dict):
        raise K.Refused("snapshot_join_missing", consumer["consumer"])
    if registry is None or owner_errors(registry, *SNAPSHOT_SCHEMAS["permission_snapshot_record.v1"], snapshot):
        raise K.Refused("snapshot_invalid", consumer["consumer"])
    if snapshot["integrity_sha256"] != snapshot_integrity(snapshot):
        raise K.Refused("snapshot_integrity_mismatch", consumer["consumer"])
    reference = (snapshot.get("permission_decision_context") or {}).get("decision_context_ref") or ""
    digest = reference[len(EVIDENCE_REF):] if reference.startswith(EVIDENCE_REF) else ""
    data = joins["store"].get(digest)
    if not isinstance(data, (bytes, bytearray)) or K.H(bytes(data)) != digest:
        raise K.Refused("snapshot_join_unresolved", consumer["consumer"])
    rows = {row["id"]: row for row in inventory["registrations"]}
    sources = snapshot_join_sources(inventory)
    bound = [place for place, binding in joins["snapshots"].items() if isinstance(binding, dict) and binding.get("evidence_ref") == digest]
    if partition != "project" or (bound and not any(name in sources for name, _ in bound)):
        raise K.Refused("copy_source_ineligible", consumer["consumer"])
    chosen = [(name, label) for name, label in bound if name in sources and label == partition_tier(rows[name], "project", tier)]
    if len(chosen) != 1:
        raise K.Refused("snapshot_join_unresolved", consumer["consumer"])
    row = rows[chosen[0][0]]
    full, key = resolve_companion(inventory, joins, row, chosen[0][1])
    document = decode_record(data, consumer["consumer"])
    if any(snapshot.get(field) != full.get(code) for field, code in SNAPSHOT_IDENTITY):
        raise K.Refused("snapshot_identity_mismatch", consumer["consumer"])
    if snapshot.get("approval_scope_key") != key or copied_key != key:
        raise K.Refused("copy_mismatch", consumer["consumer"])
    failure = snapshot_context_failure(snapshot, full, document["subject"]) or snapshot_custody_failure(custody, snapshot)
    if failure:
        raise K.Refused(failure, consumer["consumer"])
    return key


SNAPSHOT_SCHEMAS = {
    "permission_snapshot_record.v1": ("https://puppetmaster.local/Plans/shared_runtime_contracts.schema.json",
                                      "/$defs/permission_snapshot_record"),
    "permission_snapshot_record.application.v1": ("https://puppetmaster.local/Plans/application_workflow_contracts.schema.json",
                                                  "/$defs/PermissionSnapshotRecordStorageApplicationV1"),
}
SNAPSHOT_NODE = {"node_id": "n"}
CHAT_PROJECT_SCHEMA = "https://puppetmaster.local/Plans/event_payloads/s2/chat_tool_approval_project.schema.json"
EXECUTOR_SCHEMA = "https://puppetmaster.local/Plans/execution_unit_context.schema.json"
EVIDENCE_REF = "sp337:"


NESTED_SCHEMA_INDEX = {}


def nested_schema_index(root):
    if root not in NESTED_SCHEMA_INDEX:
        index = {}
        for candidate in sorted((root / "Plans").rglob("*.schema.json")):
            if "_shards" in candidate.parts or ".plan_index" in candidate.parts:
                continue
            document = json.loads(candidate.read_bytes())
            if isinstance(document, dict) and isinstance(document.get("$id"), str):
                index.setdefault(document["$id"].rstrip("#"), candidate)
        NESTED_SCHEMA_INDEX[root] = index
    return NESTED_SCHEMA_INDEX[root]


def plan_schema_registry(root):
    index = {}
    for candidate in sorted((root / "Plans").glob("*.schema.json")) + sorted((root / "Plans/event_payloads").rglob("*.schema.json")):
        document = json.loads(candidate.read_bytes())
        if isinstance(document, dict) and isinstance(document.get("$id"), str):
            index[document["$id"].rstrip("#")] = candidate

    def retrieve(uri):
        prefix = "https://puppetmaster.local/Plans/"
        path = root / "Plans" / uri[len(prefix):] if uri.startswith(prefix) else index.get(uri) or nested_schema_index(root).get(uri)
        if path is None or not path.is_file():
            raise NoSuchResource(ref=uri)
        return Resource.from_contents(json.loads(path.read_bytes()), default_specification=resources.DRAFT202012)

    return resources.with_shared(Registry(retrieve=retrieve), root=root)


def owner_errors(registry, uri, pointer, value):
    return sorted(error.message for error in cached_validator(registry, {"$ref": uri + "#" + pointer}).iter_errors(value))


def snapshot_node_codes(registry, snapshot):
    if snapshot not in SNAPSHOT_SCHEMAS:
        return []
    uri, pointer = SNAPSHOT_SCHEMAS[snapshot]
    target = registry.resolver().lookup(uri + "#" + pointer).contents
    return sorted(code for field, code in SNAPSHOT_NODE.items() if field in target.get("required", []))


def snapshot_node_failures(registry, inventory, vectors):
    failures, unbound = [], set()
    for row in inventory["registrations"]:
        for partition in row["partitions"]:
            needed = snapshot_node_codes(registry, partition["snapshot"])
            tiers = [vector for tier, vector in vectors[row["id"]].items() if tier_partition(row, tier) is partition]
            if not set(needed) <= set(partition.get("requires", ())) or any(
                    code not in vector["record"] for vector in tiers for code in needed):
                unbound.add(row["id"])
    if sorted(unbound) != sorted(inventory.get("snapshot_node_open", [])):
        failures.append(("snapshot_node_unbound", sorted(unbound)))
    return failures


def hexed(*parts):
    return ":".join(part.encode("utf-8").hex() for part in parts)


def evidence_object(inventory, row, partition, vector):
    full = K.bind(vector["record"], vector["subject"])
    data = evidence_bytes(inventory, row["id"], partition, full, vector)
    return full, data, K.H(data)


SELECTED_STORE = {"storage_instance_id": "SI1", "server_id": "S1"}


def scope_partition(kind, project=None):
    if kind == "application":
        return "app"
    return "project~" + base64.urlsafe_b64encode(project.encode("utf-8")).decode("ascii").rstrip("=")


def workflow_scope(kind, project=None):
    if kind == "application":
        return {"schema_id": "pm.workflow_scope.v2", "schema_version": "2.0.0", "scope_kind": "application",
                "scope_partition": "app", "project_id": None, "project_home_server_id": None, "named_plan_id": None,
                "server_id": "S1"}
    return {"schema_id": "pm.workflow_scope.v2", "schema_version": "2.0.0", "scope_kind": "project",
            "scope_partition": scope_partition("project", project), "project_id": project, "project_home_server_id": "S1",
            "named_plan_id": None, "server_id": "S1"}


def scope_failure(wrapper, stores, kind):
    selected = stores.get("selected", SELECTED_STORE)
    outer, inner = wrapper.get("scope"), (wrapper.get("record") or {}).get("scope")
    if not isinstance(outer, dict) or outer != inner:
        return "scope_mismatch"
    project = wrapper.get("project_id") if kind == "project" else None
    if (outer.get("scope_kind") != kind or outer.get("project_id") != project
            or (kind == "project" and not (isinstance(project, str) and project))):
        return "scope_mismatch"
    if outer.get("scope_partition") != scope_partition(kind, project):
        return "partition_mismatch"
    if (outer.get("server_id") != selected["server_id"] or wrapper.get("storage_instance_id") != selected["storage_instance_id"]
            or wrapper.get("server_id", selected["server_id"]) != selected["server_id"]):
        return "server_mismatch"
    return None


def recovered_joins(name, tier, partition, snapshot, data, digest, key):
    snapshot_record = {"record": snapshot, "registration": name, "partition": partition, "evidence_ref": digest}
    return {"store": {digest: data}, "snapshots": {(name, tier): snapshot_record},
            "owners": {(name, tier): {"registration": name, "snapshot_ref": K.H(K.stored_bytes(snapshot_record)), "key": key}},
            "log": [["evidence", name, tier], ["snapshot", name, tier], ["owner", name, tier]]}


def chat_ask_record(full, digest):
    record = {"schema_id": "pm.approval.chat_tool.project.v1", "schema_version": "1.0.0",
              "scope": workflow_scope("project", full["s"]), "thread_id": full["t"], "run_id": full["r"],
              "request_id": "Q1", "tool_id": full["to"], "target_ref": "/work/repo/docs/as-ec-09.md",
              "target_sha256": K.H(b"/work/repo/docs/as-ec-09.md"), "permission_snapshot_ref": "permission-snapshot-Q1",
              "scope_stop_epoch": 0, "task_stop_epoch": 0, "request_source_ref": EVIDENCE_REF + digest,
              "resolution_ref": None, "decision": "pending"}
    return {"schema_id": "pm.storage_value.chat_tool_approval.project.v1", "schema_version": "1.0.0",
            "storage_instance_id": "SI1", "project_id": full["s"], "scope": workflow_scope("project", full["s"]),
            "record": record}


REQUEST_SCHEMA = "https://puppetmaster.local/schemas/automation_authority_contracts/1.0.0/automation_authority_contracts.schema.json"
REQUEST_JOURNAL = "ea_s2_approval_chat_tool_requested.v1:"


def owner_evidence_ref(owner, source_ref, sha256):
    return {"schema_id": "pm.owner_evidence_ref.v1", "schema_version": "1.0.0", "owner_ref": owner, "source_ref": source_ref,
            "source_sha256": sha256, "revision": 1, "generation": 1}


def chat_snapshot_object(wrapper):
    record = wrapper["record"]
    return K.stored_bytes({"permission_snapshot_ref": record["permission_snapshot_ref"], "scope": record["scope"],
                           "thread_id": record["thread_id"], "run_id": record["run_id"]})


ROOT_REF_FIELDS = ("execution_host_id", "execution_environment_id", "root_ref", "root_sha256", "grant_ref", "kind")
REQUEST_RECORD_JOIN = ("schema_id", "schema_version", "scope", "thread_id", "run_id", "request_id", "tool_id", "target_ref", "target_sha256",
                       "permission_snapshot_ref", "scope_stop_epoch", "task_stop_epoch", "request_source_ref", "resolution_ref", "decision")
REQUEST_CONTEXT_JOIN = ("execution_host_id", "execution_environment_id", "roots")


def s2_original_owner():
    import pm_s2_dl300_events
    return pm_s2_dl300_events


def subject_root_tuples(subject):
    frame = subject[7] if isinstance(subject, list) and len(subject) == 9 else None
    return frame[2] if isinstance(frame, list) and len(frame) == 3 and frame[0] == "roots.v1" and isinstance(frame[2], list) else []


def admitted_request_context(full, subject):
    return {"execution_host_id": full.get("h"), "execution_environment_id": full.get("e"),
            "roots": [dict(zip(ROOT_REF_FIELDS, item[:6])) for item in subject_root_tuples(subject)]}


def execution_location_failure(full, subject, location):
    if not (isinstance(location, (list, tuple)) and len(location) == 2 and all(nonempty_text(part) for part in location)):
        return "execution_location_unverified"
    if not same_values((full.get("h"), full.get("e")), tuple(location)):
        return "execution_location_mismatch"
    frame = subject[7] if isinstance(subject, list) and len(subject) == 9 else None
    if frame is not None:
        try:
            K.roots(frame[1], copy.deepcopy(subject_root_tuples(subject)), host=location[0], environment=location[1])
        except (K.Refused, TypeError, IndexError):
            return "execution_location_mismatch"
    return None


def chat_request_original(wrapper, snapshot, full, subject, location):
    record = wrapper["record"]
    context = {"scope": copy.deepcopy(record["scope"]), "storage_instance_id": wrapper["storage_instance_id"],
               "thread_id": record["thread_id"], "execution_host_id": location[0], "execution_environment_id": location[1],
               "roots": admitted_request_context(full, subject)["roots"],
               "command_instance_id": "cmd-" + record["request_id"], "idempotency_key": "request-" + record["request_id"],
               "actor_ref": "agent:" + full["a"],
               "permission_evidence": owner_evidence_ref("owner.permissions", record["permission_snapshot_ref"], K.H(snapshot)),
               "writer_evidence": owner_evidence_ref("owner.approval_host", "writer:approval-host", K.H(b"writer:approval-host")),
               "scope_stop_epoch": record["scope_stop_epoch"], "task_stop_epoch": record["task_stop_epoch"], "expected_generation": 1,
               "return_context_ref": "return:" + record["thread_id"]}
    return {"schema_id": "pm.chat_tool_approval_request.v1", "schema_version": "1.0.0", "context": context,
            "approval_id": record["request_id"], "run_id": record["run_id"], "tool_id": record["tool_id"],
            "normalized_target_ref": record["target_ref"], "target_sha256": record["target_sha256"],
            "request_evidence": owner_evidence_ref("owner.approval_host", record["request_source_ref"],
                                                   record["request_source_ref"][len(EVIDENCE_REF):]),
            "expires_at_utc": "2026-11-14T10:30:00Z"}


def chat_ask_key(wrapper):
    record = wrapper["record"]
    return "chat_tool_approval.project.v1:" + hexed(wrapper["storage_instance_id"], wrapper["project_id"], record["thread_id"],
                                                     record["request_id"])


def chat_request_world(wrapper, payload, external=False, state="settled"):
    owner = s2_original_owner()
    family = owner.REQUESTED
    template = owner.build_world(family, "project")
    record = wrapper["record"]
    instance, partition = wrapper["storage_instance_id"], record["scope"]["scope_partition"]
    operation = "op:" + family + "/" + record["request_id"]
    server = record["scope"]["server_id"]
    identity = {"project_id": wrapper["project_id"], "thread_id": record["thread_id"], "run_id": record["run_id"],
                "actor_ref": payload["context"]["actor_ref"]}
    receipt_ref = "approval-receipt:" + record["request_id"] + ":open"
    source = dict(template["source"], **identity, component_subject=payload["approval_id"], owner_operation_id=operation,
                  source_record_ref=chat_ask_key(wrapper), source_receipt_ref=receipt_ref, server_id=server, result=copy.deepcopy(payload),
                  facts={"record": copy.deepcopy(record), "storage_instance_id": instance, "human_decision_required": True})
    event = dict(copy.deepcopy(template["publication"]["prepared_event"]), **identity,
                 event_id=owner.event_id_of(instance, operation, family),
                 idempotency_key=owner.idempotency_key_of("project", server, operation), payload=copy.deepcopy(payload), payload_ref=None)
    key = owner.physical_key(family, instance, partition, operation)
    storage = {"storage_instance_id": instance, "journal_key": key, "issued": copy.deepcopy(template["storage"]["issued"]),
               "packs": {}, "receipts": {}, "commitments": {}}
    prepared = copy.deepcopy(event)
    if external:
        body = owner.storage_value_bytes(payload, profile=owner.EVENT_VALUE)
        digest = owner.blake3(body).hexdigest()
        storage["packs"][digest] = {"bytes": body, "media_type": owner.MEDIA, "pack_synced": True, "index_synced": True}
        prepared["payload"] = None
        prepared["payload_ref"] = {"ref": "payload:v1:" + digest, "blake3_id": digest, "byte_size": len(body), "media_type": owner.MEDIA}
        event["payload_ref"] = "payload:v1:" + digest
    receipt = dict(template["publication"]["first_append_receipt"], event_id=event["event_id"])
    with owner.exact_integer_digits():
        commitment = dict(template["publication"]["full_value_commitment"], sha256=owner.full_value_commitment(event))
    if state != "prepared":
        storage["receipts"][event["event_id"]] = copy.deepcopy(receipt)
        storage["commitments"][event["event_id"]] = copy.deepcopy(commitment)
    publication = dict(template["publication"], storage_instance_id=instance, scope_partition=partition, physical_key=key,
                       owner_operation_id=operation, source_record_ref=source["source_record_ref"], source_receipt_ref=receipt_ref,
                       state=state, prepared_event=prepared, first_append_receipt=None if state == "prepared" else receipt,
                       full_value_commitment=None if state == "prepared" else commitment)
    return dict(template, source=source, storage=storage, publication=publication)


RUNTIME_LOCATION = ("H", "E")


def commit_request_original(stores, wrapper, full, subject, external=False, state="settled", context=None, location=RUNTIME_LOCATION):
    snapshot = chat_snapshot_object(wrapper)
    stores["content"][K.H(snapshot)] = snapshot
    payload = chat_request_original(wrapper, snapshot, full, subject, location)
    payload["context"].update(copy.deepcopy(context or {}))
    world = chat_request_world(wrapper, payload, external, state)
    physical = world["publication"]["physical_key"]
    stores["project"][physical] = K.stored_bytes(world["publication"])
    stores.setdefault("custody", {})[physical] = copy.deepcopy({name: world[name] for name in ("admission", "source", "storage")})
    return physical


def commit_chat_ask(stores, wrapper, full, subject, external=False, state="settled", location=RUNTIME_LOCATION):
    failure = execution_location_failure(full, subject, location)
    if failure:
        raise K.Refused(failure, "chat_tool_approval_project")
    key = store_chat_ask(stores, wrapper)
    commit_request_original(stores, wrapper, full, subject, external, state, location=location)
    return key


def subject_target_ref(subject):
    target = subject[4]
    return target[-1] if isinstance(target, list) and target and target[0] == "file" else None


def request_original_failure(registry, stores, wrapper, key, full, subject):
    owner = s2_original_owner()
    record = wrapper["record"]
    journals = [(name, decode_stored(value, name)) for name, value in stores["project"].items() if name.startswith(REQUEST_JOURNAL)]
    matched = [(name, journal) for name, journal in journals if isinstance(journal, dict) and journal.get("source_record_ref") == key]
    if len(matched) != 1:
        return "request_original_missing" if not matched else "request_original_ambiguous"
    name, journal = matched[0]
    operation = "op:" + owner.REQUESTED + "/" + record["request_id"]
    physical = owner.physical_key(owner.REQUESTED, wrapper["storage_instance_id"], record["scope"]["scope_partition"], operation)
    custody = stores.get("custody", {}).get(physical)
    if name != physical or journal.get("physical_key") != physical or custody is None:
        return "request_original_unbound"
    world = dict(copy.deepcopy(custody), family=owner.REQUESTED, scope="project", variant="base", publication=copy.deepcopy(journal))
    if owner.verify_publication(world) is not None:
        return "request_original_invalid"
    if journal["state"] != "settled":
        return "request_original_unsettled"
    facts = world["source"]["facts"]
    if (facts.get("storage_instance_id") != wrapper["storage_instance_id"] or set(facts["record"]) != set(record)
            or any(type(facts["record"].get(field)) is not type(record.get(field)) or facts["record"].get(field) != record.get(field)
                   for field in REQUEST_RECORD_JOIN)):
        return "request_original_mismatch"
    payload = owner.logical_of(world)["payload"]
    context = payload["context"]
    location = (context.get("execution_host_id"), context.get("execution_environment_id"))
    failure = execution_location_failure(full, subject, location)
    if failure:
        return "request_context_mismatch"
    expected = admitted_request_context(full, subject)
    if any(context.get(field) != expected[field] for field in REQUEST_CONTEXT_JOIN) or context.get("actor_ref") != "agent:" + full.get("a", ""):
        return "request_context_mismatch"
    request = payload["request_evidence"]
    if (request["owner_ref"], request["source_ref"], request["source_sha256"]) != (
            "owner.approval_host", record["request_source_ref"], record["request_source_ref"][len(EVIDENCE_REF):]):
        return "request_original_mismatch"
    evidence = context["permission_evidence"]
    snapshot = stores["content"].get(evidence["source_sha256"])
    if evidence["owner_ref"] != "owner.permissions" or snapshot is None or K.H(snapshot) != evidence["source_sha256"]:
        return "snapshot_unresolved"
    if decode_record(snapshot, "permission_evidence") != {"permission_snapshot_ref": record["permission_snapshot_ref"], "scope": record["scope"],
                                "thread_id": record["thread_id"], "run_id": record["run_id"]}:
        return "snapshot_mismatch"
    if record["target_ref"] != subject_target_ref(subject) or record["target_sha256"] != K.H(record["target_ref"].encode("utf-8")):
        return "target_mismatch"
    return None


@shared_validator("chat_ask_writer")
def store_chat_ask(stores, wrapper):
    failure = scope_failure(wrapper, stores, "project")
    if failure:
        raise K.Refused(failure, "chat_tool_approval_project")
    key, data = chat_ask_key(wrapper), K.stored_bytes(wrapper)
    immutable_slot(stores["project"], key, data)
    stores["project"][key] = data
    return key


@shared_validator("chat_ask_stored")
def chat_ask_stored(registry, inventory, stores, row, tier, key):
    if not nonempty_text(key):
        raise K.Refused("key_invalid", row["id"])
    if key not in stores["project"]:
        raise K.Refused("owner_record_missing", row["id"])
    wrapper = decode_stored(stores["project"][key], row["id"])
    if owner_errors(registry, CHAT_PROJECT_SCHEMA, "/$defs/ChatToolApprovalStorageProjectV1", wrapper):
        raise K.Refused("owner_record_invalid", row["id"])
    if chat_ask_key(wrapper) != key:
        raise K.Refused("key_mismatch", row["id"])
    record = wrapper["record"]
    failure = scope_failure(wrapper, stores, "project")
    if failure:
        raise K.Refused(failure, row["id"])
    if not record["request_source_ref"].startswith(EVIDENCE_REF):
        raise K.Refused("evidence_ref_unbound", row["id"])
    digest = record["request_source_ref"][len(EVIDENCE_REF):]
    data = stores["content"].get(digest)
    if data is None:
        raise K.Refused("evidence_missing", row["id"])
    partition = tier_partition(row, tier)
    evidence, full = evidence_record(inventory, row, partition, data, digest)
    joined = {"s": wrapper["project_id"], "t": record["thread_id"], "r": record["run_id"], "to": record["tool_id"]}
    if any(full.get(code) != value for code, value in joined.items()):
        raise K.Refused("owner_join_mismatch", row["id"])
    failure = request_original_failure(registry, stores, wrapper, key, full, evidence["subject"])
    if failure:
        raise K.Refused(failure, row["id"])
    return full, data, digest


def recover_chat_ask(registry, inventory, stores, row, tier, key):
    full, data, digest = chat_ask_stored(registry, inventory, stores, row, tier, key)
    partition = tier_partition(row, tier)
    joins = recovered_joins(row["id"], tier, partition["scope"], partition["snapshot"], data, digest, K.key(full)[2])
    return resolve_companion(inventory, joins, row, tier)


def executor_context(root, full, key, snapshot_id):
    fixtures = stable_document(root, "Plans/executor_event_semantic_fixtures.json")
    body = copy.deepcopy(fixtures["families"]["node.started"]["baseline"]["capture"]["dependencies"]
                         ["execution_unit_context_ref-001"]["body"])
    for link in ("project_id", "thread_id", "requested_account_id", "effective_account_id"):
        body.pop(link, None)
    body.update(run_id=full["r"], node_id=full["n"], execution_role=full["ro"], requested_account_binding=full["rb"],
                operational_identity={"identity_id": full["a"], "identity_kind": full["ak"]},
                approval_scope_key=key, permission_snapshot_id=snapshot_id)
    return body


def application_snapshot(full, digest, snapshot_id, thread_id):
    evidence = {"schema_id": "pm.approval_scope_evidence.v1", "schema_version": "1", "owner_ref": "AS-EC-10",
                "source_ref": EVIDENCE_REF + digest, "source_sha256": digest, "revision": 0, "generation": 0}
    record = {"schema_id": "pm.permissions.snapshot.application.v1", "schema_version": "1.0.0",
              "scope": workflow_scope("application"), "snapshot_id": snapshot_id, "thread_id": thread_id,
              "run_id": full["r"], "execution_host_id": "H1", "execution_environment_id": "E1", "root_refs": [],
              "parent_ceiling_ref": None, "resolved_rules_ref": "rules-" + snapshot_id, "source_revisions": [evidence],
              "scope_stop_epoch": 0, "created_at_utc": "2026-11-04T12:00:00Z", "content_sha256": digest}
    return {"schema_id": "pm.storage_value.permission_snapshot_record.application.v1", "schema_version": "1.0.0",
            "storage_instance_id": "SI1", "server_id": "S1", "scope": workflow_scope("application"), "record": record}


def unit_key(execution_unit_id):
    return "execution_unit:" + execution_unit_id


UNIT_ADMISSION_JOIN = ("execution_unit_id", "run_id", "node_id", "attempt_id")


def unit_admission(root, full):
    capture = stable_document(root, "Plans/executor_event_semantic_fixtures.json")["families"]["node.started"]["baseline"]["capture"]
    receipt = dict(capture["envelope"]["payload"], run_id=full["r"], node_id=full["n"])
    unit = capture["dependencies"][receipt["execution_unit_context_ref"]]["body"]["execution_unit_id"]
    return {"execution_unit_id": unit, **{field: receipt[field] for field in ("run_id", "node_id", "attempt_id")}}


def application_snapshot_key(snapshot):
    record = snapshot["record"]
    return "permission_snapshot_record.application.v1:" + hexed(snapshot["storage_instance_id"], snapshot["server_id"], record["thread_id"],
                                                                record["snapshot_id"])


UNIT_APPLICABILITY = (("l", "lane_id"), ("pk", "package_id"), ("sm", "seam_id"), ("t", "thread_id"), ("ra", "requested_account_id"),
                      ("ap", "requested_account_policy"), ("ac", "effective_account_id"))


def unit_applicability_failure(full, subject, context, snapshot):
    for code, field in UNIT_APPLICABILITY:
        present = context.get(field) is not None
        if present != (code in full) or (present and not same_values((full[code],), (context[field],))):
            return "applicability_mismatch"
    if context.get("requested_account_binding") == "none" and any(
            context.get(field) is not None for field in ("requested_account_id", "requested_account_policy")):
        return "applicability_mismatch"
    if subject[6] != context.get("worktree_id"):
        return "applicability_mismatch"
    unit = "unit:" + context["execution_unit_id"]
    fields = dict(subject[8][1][3]) if isinstance(subject[8], list) and subject[8][1][0] == "fields" else {}
    if subject[4] != ["executor.unit", unit] or fields.get("target") != ["s", unit]:
        return "unit_mismatch"
    record = snapshot["record"]
    for code, field in (("h", "execution_host_id"), ("e", "execution_environment_id")):
        if record.get(field) != full.get(code):
            return "location_mismatch"
    if record.get("root_refs") != [item[2] for item in subject_root_tuples(subject)]:
        return "root_mismatch"
    return None


@shared_validator("executor_unit_writer")
def store_executor_unit(stores, context, snapshot):
    key = unit_key(context["execution_unit_id"])
    writes = [(key, K.stored_bytes(context))]
    if snapshot is not None:
        writes.append((application_snapshot_key(snapshot), K.stored_bytes(snapshot)))
    for name, data in writes:
        immutable_slot(stores["application"], name, data)
    for name, data in writes:
        stores["application"][name] = data
    return key


@shared_validator("executor_unit_record")
def executor_unit_record(registry, inventory, stores, row, tier, admission):
    unit = admission.get("execution_unit_id") if isinstance(admission, dict) else None
    key = unit_key(unit) if isinstance(unit, str) and unit else None
    if key not in stores["application"]:
        raise K.Refused("unit_missing", row["id"])
    context = decode_stored(stores["application"][key], row["id"])
    if owner_errors(registry, EXECUTOR_SCHEMA, "", context):
        raise K.Refused("owner_record_invalid", row["id"])
    if unit_key(context["execution_unit_id"]) != key:
        raise K.Refused("key_mismatch", row["id"])
    if any(not isinstance(admission.get(field), str) or not admission[field] or context.get(field) != admission[field]
           for field in UNIT_ADMISSION_JOIN):
        raise K.Refused("admission_mismatch", row["id"])
    if context.get("project_id") is not None:
        raise K.Refused("project_linked_unit", row["id"])
    prefix = "permission_snapshot_record.application.v1:" + hexed("SI1", "S1") + ":"
    suffix = ":" + hexed(context.get("permission_snapshot_id") or "")
    found = [name for name in stores["application"] if name.startswith(prefix) and name.endswith(suffix)]
    if len(found) != 1:
        raise K.Refused("scope_unselected", row["id"])
    snapshot = decode_stored(stores["application"][found[0]], row["id"])
    if owner_errors(registry, *SNAPSHOT_SCHEMAS["permission_snapshot_record.application.v1"], snapshot):
        raise K.Refused("snapshot_invalid", row["id"])
    if application_snapshot_key(snapshot) != found[0]:
        raise K.Refused("snapshot_key_mismatch", row["id"])
    failure = scope_failure(snapshot, stores, "application")
    if failure:
        raise K.Refused(failure, row["id"])
    if snapshot["record"]["run_id"] != context["run_id"]:
        raise K.Refused("owner_join_mismatch", row["id"])
    entries = [entry for entry in snapshot["record"]["source_revisions"]
               if entry["schema_id"] == inventory["edition"] and entry["owner_ref"] == row["id"]]
    if len(entries) != 1 or entries[0]["source_ref"] != EVIDENCE_REF + entries[0]["source_sha256"]:
        raise K.Refused("evidence_ref_unbound", row["id"])
    digest = entries[0]["source_sha256"]
    data = stores["content"].get(digest)
    if data is None:
        raise K.Refused("evidence_missing", row["id"])
    if not isinstance(data, (bytes, bytearray)) or K.H(bytes(data)) != digest or snapshot["record"]["content_sha256"] != digest:
        raise K.Refused("snapshot_content_mismatch", row["id"])
    evidence, full = evidence_record(inventory, row, tier_partition(row, tier), data, digest)
    joined = {"r": context["run_id"], "n": context["node_id"], "ro": context["execution_role"],
              "rb": context["requested_account_binding"], "ak": context["operational_identity"]["identity_kind"],
              "a": context["operational_identity"]["identity_id"]}
    if any(full.get(code) != value for code, value in joined.items()):
        raise K.Refused("owner_join_mismatch", row["id"])
    failure = unit_applicability_failure(full, evidence["subject"], context, snapshot)
    if failure:
        raise K.Refused(failure, row["id"])
    return context, data, digest


def recover_executor_unit(registry, inventory, stores, row, tier, admission):
    context, data, digest = executor_unit_record(registry, inventory, stores, row, tier, admission)
    partition = tier_partition(row, tier)
    joins = recovered_joins(row["id"], tier, partition["scope"], partition["snapshot"], data, digest, context["approval_scope_key"])
    return resolve_companion(inventory, joins, row, tier)


def route_outcome(call):
    try:
        call()
    except K.Refused as error:
        return error.code
    return "resolved"


OPERATION_FAMILY = "permission_snapshot_record_project_operation"
SNAPSHOT_FAMILY = "permission_snapshot_record"
OPERATION_SNAPSHOT = "permission_snapshot_record.project_operation.v1"


def family_value_schema(root, family_id):
    families = [f for f in stable_document(root, STORAGE_REGISTRY)["families"] if f["family_id"] == family_id]
    if len(families) != 1:
        raise K.Refused("storage_family_missing", family_id)
    family = copy.deepcopy(families[0])
    if family["value_schema_ref"] != STORAGE_REGISTRY + "#/families/" + family_id + "/value_schema":
        raise K.Refused("storage_family_unbound", family_id)
    return family


def operation_errors(registry, family, value):
    return sorted(error.message for error in cached_validator(registry, family["value_schema"]).iter_errors(value))


def registration_active(inventory, name):
    rows = [row for row in inventory["registrations"] if row["id"] == name]
    log = inventory["activation_log"]
    if not all(isinstance(entry, list) and len(entry) == 2 and all(isinstance(part, str) for part in entry) for entry in log):
        return False
    events = [event for event, owner in log if owner == name]
    return len(rows) == 1 and rows[0]["status"] == "enabled" and events == ["companion", "storage_binding", "producer"]


def operation_snapshot(row, full, digest, owner_operation_id, inventory, declared=None, snapshot_id=None):
    declared = inventory["operation_owners"][row["id"]] if declared is None else declared
    evidence = {"schema_id": inventory["edition"], "schema_version": "1", "owner_ref": row["id"],
                "source_ref": EVIDENCE_REF + digest, "source_sha256": digest, "revision": 0, "generation": 0}
    record = {"schema_id": "pm.permissions.snapshot.project_operation.v1", "schema_version": "1.0.0",
              "scope": workflow_scope("project", full["s"]), "snapshot_id": snapshot_id or "PSO-" + row["id"], "registration": row["id"],
              "owner_namespace": declared["namespace"], "owner_kind": declared["kind"], "owner_operation_id": owner_operation_id, "thread_id": full.get("t"), "run_id": full.get("r"),
              "source_revisions": [evidence], "scope_stop_epoch": 0, "content_sha256": digest}
    return {"schema_id": "pm.storage_value.permission_snapshot_record.project_operation.v1", "schema_version": "1.0.0",
            "storage_instance_id": "SI1", "project_id": full["s"], "scope": workflow_scope("project", full["s"]), "record": record}


def operation_key(wrapper):
    record = wrapper["record"]
    return "permission_snapshot_record.project_operation.v1:" + hexed(
        wrapper["storage_instance_id"], wrapper["project_id"], record["owner_namespace"], record["owner_kind"],
        record["owner_operation_id"], record["snapshot_id"])


VALUE_LIMITS = {}


def family_value_limit(family_id):
    if family_id not in VALUE_LIMITS:
        VALUE_LIMITS[family_id] = load_json(ROOT, STORAGE_REGISTRY)["storage_profile"]["family_profiles"][family_id]["max_value_bytes"]
    return VALUE_LIMITS[family_id]


def value_size_failure(value, family_id):
    try:
        size = len(numbers.storage_value_bytes(value, profile=numbers.APP_PHYSICAL))
    except Exception:
        return "value_unencodable"
    return "value_too_large" if size > family_value_limit(family_id) else None


def immutable_slot(store, key, data):
    if store.get(key, data) != data:
        raise K.Refused("record_immutable", key)


@shared_validator("operation_writer")
def store_operation(stores, wrapper, inventory):
    if not registration_active(inventory, wrapper["record"]["registration"]):
        raise K.Refused("registration_inactive", wrapper["record"]["registration"])
    failure = scope_failure(wrapper, stores, "project") or value_size_failure(wrapper, OPERATION_FAMILY)
    if failure:
        raise K.Refused(failure, wrapper["record"]["registration"])
    key, data = operation_key(wrapper), K.stored_bytes(wrapper)
    immutable_slot(stores["project"], key, data)
    stores["project"][key] = data
    return key


@shared_validator("operation_record")
def operation_read(registry, family, inventory, stores, row, tier, project_id, owner_operation_id, snapshot_id=None, declared=None):
    if not registration_active(inventory, row["id"]):
        raise K.Refused("registration_inactive", row["id"])
    declared = inventory["operation_owners"][row["id"]] if declared is None else declared
    if not nonempty_text(project_id):
        raise K.Refused("project_id_invalid", row["id"])
    if owner_operation_id is None and snapshot_id is None:
        raise K.Refused("snapshot_selector_required", row["id"])
    if owner_operation_id is not None and not nonempty_text(owner_operation_id):
        raise K.Refused("owner_id_invalid", row["id"])
    if snapshot_id is not None and not nonempty_text(snapshot_id):
        raise K.Refused("snapshot_id_invalid", row["id"])
    prefix = "permission_snapshot_record.project_operation.v1:" + hexed("SI1", project_id, declared["namespace"], declared["kind"])
    if owner_operation_id is not None and snapshot_id is not None:
        exact = prefix + ":" + hexed(owner_operation_id, snapshot_id)
        found = [exact] if exact in stores["project"] else []
    else:
        found = [name for name in stores["project"] if name.startswith(prefix + ":") and
                 (owner_operation_id is None or name.split(":")[5] == hexed(owner_operation_id)) and
                 (snapshot_id is None or name.split(":")[6] == hexed(snapshot_id))]
    if len(found) > 1:
        raise K.Refused("snapshot_ambiguous", row["id"])
    if not found:
        raise K.Refused("snapshot_missing", row["id"])
    wrapper = decode_stored(stores["project"][found[0]], row["id"])
    if operation_errors(registry, family, wrapper):
        raise K.Refused("snapshot_invalid", row["id"])
    size = value_size_failure(wrapper, OPERATION_FAMILY)
    if size:
        raise K.Refused(size, row["id"])
    if operation_key(wrapper) != found[0]:
        raise K.Refused("key_mismatch", row["id"])
    record = wrapper["record"]
    if (record["registration"] != row["id"] or record["scope"]["project_id"] != wrapper["project_id"]
            or (record["owner_namespace"], record["owner_kind"]) != (declared["namespace"], declared["kind"])):
        raise K.Refused("registration_mismatch", row["id"])
    failure = scope_failure(wrapper, stores, "project")
    if failure:
        raise K.Refused(failure, row["id"])
    entries = [entry for entry in record["source_revisions"]
               if entry["schema_id"] == inventory["edition"] and entry["owner_ref"] == row["id"]]
    if len(entries) != 1 or entries[0]["source_ref"] != EVIDENCE_REF + entries[0]["source_sha256"]:
        raise K.Refused("evidence_ref_unbound", row["id"])
    digest = entries[0]["source_sha256"]
    data = stores["content"].get(digest)
    if data is None:
        raise K.Refused("evidence_missing", row["id"])
    if not isinstance(data, (bytes, bytearray)) or K.H(bytes(data)) != digest or record["content_sha256"] != digest:
        raise K.Refused("snapshot_content_mismatch", row["id"])
    evidence, full = evidence_record(inventory, row, tier_partition(row, tier), data, digest)
    if full.get("s") != wrapper["project_id"] or full.get("t") != record["thread_id"] or full.get("r") != record["run_id"]:
        raise K.Refused("owner_join_mismatch", row["id"])
    partition = tier_partition(row, tier)
    joins = recovered_joins(row["id"], tier, partition["scope"], partition["snapshot"], data, digest, K.key(full)[2])
    full, key = resolve_companion(inventory, joins, row, tier)
    return full, key, evidence["subject"], wrapper


def recover_operation(registry, family, inventory, stores, row, tier, project_id, owner_operation_id, snapshot_id=None, declared=None):
    full, key, _, _ = operation_read(registry, family, inventory, stores, row, tier, project_id, owner_operation_id, snapshot_id, declared)
    return full, key


PLUGIN_TARGET = re.compile(r"plugin:([^/]+)/permission:(.+)")


def admission_fields(subject):
    detail = subject[8] if isinstance(subject, list) and len(subject) == 9 else None
    effect = detail[1] if isinstance(detail, list) and len(detail) == 2 else None
    if not (isinstance(effect, list) and len(effect) == 4 and effect[0] == "fields" and isinstance(effect[3], list)):
        return {}
    return {pair[0]: pair[1][1] for pair in effect[3] if isinstance(pair, list) and len(pair) == 2 and isinstance(pair[1], list) and len(pair[1]) == 2}


def admitted_plugin(row, subject):
    fields = admission_fields(subject)
    target = PLUGIN_TARGET.fullmatch(fields.get("target")) if isinstance(fields.get("target"), str) else None
    if target is None or not nonempty_text(fields.get("tool")):
        raise K.Refused("owner_record_invalid", row["id"])
    return {"plugin_id": target.group(1), "plugin_actor": "ref:plugin:" + target.group(1), "tool_name": fields["tool"]}


INVOCATION_MEMBERS = ("invocation_id", "plugin_id", "tool_name")


@shared_validator("plugin_invocation")
def plugin_invocation(row, invocation, subject=None):
    if (not isinstance(invocation, dict) or sorted(invocation) != list(INVOCATION_MEMBERS)
            or not all(nonempty_text(invocation[name]) for name in INVOCATION_MEMBERS)):
        raise K.Refused("invocation_invalid", row["id"])
    if subject is not None:
        admitted = admitted_plugin(row, subject)
        if (admitted["plugin_id"], admitted["tool_name"]) != (invocation["plugin_id"], invocation["tool_name"]):
            raise K.Refused("invocation_mismatch", row["id"])
    return invocation


def recover_plugin_ask(registry, family, inventory, stores, row, tier, project_id, invocation):
    plugin_invocation(row, invocation)
    full, key, subject, _ = operation_read(registry, family, inventory, stores, row, tier, project_id, invocation["invocation_id"])
    plugin_invocation(row, invocation, subject)
    return full, key


SNAPSHOT_REF = "pmref:" + "permission_snapshot_record.project_operation.v1" + ":"


def tuple_commitment(storage_instance_id, project_id, owner_namespace, owner_kind, owner_operation_id, snapshot_id):
    return K.H(K.J([OPERATION_SNAPSHOT, storage_instance_id, project_id, owner_namespace, owner_kind, owner_operation_id, snapshot_id]))


def snapshot_ref(wrapper):
    record = wrapper["record"]
    return SNAPSHOT_REF + tuple_commitment(wrapper["storage_instance_id"], wrapper["project_id"], record["owner_namespace"],
                                           record["owner_kind"], record["owner_operation_id"], record["snapshot_id"])


def committed_ids(stores, row, project_id, declared, commitment):
    prefix = "permission_snapshot_record.project_operation.v1:" + hexed("SI1", project_id, declared["namespace"], declared["kind"]) + ":"
    found = []
    for name in stores["project"]:
        if not name.startswith(prefix):
            continue
        parts = name[len(prefix):].split(":")
        if len(parts) != 2 or not all(re.fullmatch(r"(?:[0-9a-f]{2})+", part) for part in parts):
            continue
        owner_operation_id, snapshot_id = (bytes.fromhex(part).decode("utf-8") for part in parts)
        if tuple_commitment("SI1", project_id, declared["namespace"], declared["kind"], owner_operation_id, snapshot_id) == commitment:
            found.append((owner_operation_id, snapshot_id))
    if len(found) > 1:
        raise K.Refused("snapshot_ambiguous", row["id"])
    if not found:
        raise K.Refused("snapshot_missing", row["id"])
    return found[0]


def location_base(registry, path):
    served = "https://puppetmaster.local/" + path
    try:
        declared = registry.get_or_retrieve(served).value.contents.get("$id")
    except Exception:
        declared = None
    return declared.rstrip("#") if isinstance(declared, str) else served


def location_validator(registry, location):
    path, _, pointer = location.partition("#")
    return cached_validator(registry, {"$ref": location_base(registry, path) + "#" + pointer})


SCHEMA_DATA_KEYWORDS = ("const", "enum", "examples", "default")


def ref_failures(registry, uri):
    failures, seen = [], set()
    stack = [(registry.resolver(), uri)]
    while stack:
        resolver, ref = stack.pop()
        try:
            resolved = resolver.lookup(ref)
        except Exception:
            failures.append(ref)
            continue
        if id(resolved.contents) in seen:
            continue
        seen.add(id(resolved.contents))
        nodes = [(resolved.resolver, resolved.contents, True)]
        while nodes:
            scope, node, top = nodes.pop()
            if isinstance(node, list):
                nodes.extend((scope, item, False) for item in node)
                continue
            if not isinstance(node, dict):
                continue
            if not top and isinstance(node.get("$id"), str):
                scope = scope.in_subresource(resources.DRAFT202012.create_resource(node))
            if isinstance(node.get("$ref"), str):
                stack.append((scope, node["$ref"]))
            nodes.extend((scope, value, False) for name, value in node.items() if name not in SCHEMA_DATA_KEYWORDS and name != "$ref")
    return sorted(failures)


def registered_joins(declared):
    return ([declared["join"]] if declared.get("join") else []) + list(declared.get("conditional_joins", []))


REALMS = {}


def realm_documents(root, entry):
    served, paths = {}, {}
    for document in entry["whole_documents"]:
        data = (root / document["path"]).read_bytes()
        if K.H(data) == document["sha256"]:
            served[document["retrieval_uri"]] = json.loads(data, object_pairs_hook=unique_object)
            paths[document["path"]] = document["retrieval_uri"]
    for document in entry.get("embedded_resources", []):
        data = (root / document["path"]).read_bytes()
        if K.H(data) == document["complete_document_sha256"]:
            served[document["retrieval_uri"]] = json_pointer(json.loads(data, object_pairs_hook=unique_object), document["json_pointer"][1:])
    return served, paths


def realm_registry(root, realm):
    name = (root, realm["manifest"], realm["name"])
    if name not in REALMS:
        served, paths = realm_documents(root, load_json(root, realm["manifest"])["realms"][realm["name"]])

        def retrieve(uri):
            if uri not in served:
                raise NoSuchResource(ref=uri)
            return Resource.from_contents(served[uri], default_specification=resources.DRAFT202012)

        REALMS[name] = (Registry(retrieve=retrieve), paths)
    return REALMS[name]


def join_target(registry, join, part):
    path, _, pointer = join[part].partition("#")
    if "realm" not in join:
        return registry, location_base(registry, path) + "#" + pointer
    realm, paths = realm_registry(ROOT, join["realm"])
    return (realm, paths[path] + "#" + pointer) if path in paths else None


def join_validator(registry, join, part):
    target = join_target(registry, join, part)
    return None if target is None else cached_validator(target[0], {"$ref": target[1]})


def project_partition(project_id):
    return "project~" + base64.urlsafe_b64encode(project_id.encode("utf-8")).decode("ascii").rstrip("=")


def join_expectations(join, record, context, full, subject, admitted, matched):
    expected = []
    for pointer, member in sorted(join.get("binds", {}).items()):
        expected.append((pointer, context[member] if member in context else full.get(member)))
    for pointer, position in sorted(join.get("subject_binds", {}).items()):
        expected.append((pointer, json_pointer(subject, position)))
    for pointer, group in sorted(join.get("target", {}).get("binds", {}).items()):
        expected.append((pointer, matched.group(group)))
    for pointer, member in sorted(join.get("admission_binds", {}).items()):
        expected.append((pointer, admitted[member]))
    return [(pointer, value) for pointer, value in expected if not same_values((json_pointer(record, pointer),), (value,))]


@shared_validator("owner_join_record")
def owner_join_binding(registry, stores, row, join, record, admit):
    name = row["id"]
    validator, location = join_validator(registry, join, "record"), join_validator(registry, join, "location")
    if validator is None or location is None:
        raise K.Refused("owner_realm_unserved", name)
    if not isinstance(record, dict) or not validator.is_valid(record):
        raise K.Refused("owner_record_invalid", name)
    for pointer, allowed in sorted(join.get("states", {}).items()):
        if json_pointer(record, pointer) not in allowed:
            raise K.Refused("owner_record_state", name)
    for pointer, other in sorted(join.get("record_binds", {}).items()):
        if not same_values((json_pointer(record, pointer),), (json_pointer(record, other),)):
            raise K.Refused("owner_record_inconsistent", name)
    value = json_pointer(record, join["field"])
    if not location.is_valid(value):
        raise K.Refused("owner_join_invalid", name)
    full, key, subject, wrapper = admit(value)
    project_id = wrapper["project_id"]
    context = {"project_id": project_id, "storage_instance_id": wrapper["storage_instance_id"], "key": key,
               "project_scope": "project:" + project_id, "project_partition": project_partition(project_id)}
    target = admission_fields(subject).get("target")
    matched = None
    if "target" in join:
        matched = re.fullmatch(join["target"]["pattern"], target) if isinstance(target, str) else None
        if matched is None or ("action" in join and matched.groupdict().get("action") != join["action"]):
            raise K.Refused("owner_join_mismatch", name)
    admitted = admitted_plugin(row, subject) if join.get("admission_binds") else {}
    if join_expectations(join, record, context, full, subject, admitted, matched):
        raise K.Refused("owner_join_mismatch", name)
    if "receipt" in join:
        receipt = stores.get("receipts", {}).get(json_pointer(record, join["receipt"]))
        if receipt is None:
            raise K.Refused("override_receipt_missing", name)
        members = join["receipt_binds"]
        if not isinstance(receipt, dict) or sorted(receipt) != sorted(members) or not all(nonempty_text(item) for item in receipt.values()):
            raise K.Refused("override_receipt_invalid", name)
        if any(receipt[member] != json_pointer(record, pointer) for member, pointer in members.items()):
            raise K.Refused("override_receipt_mismatch", name)
    return full, key


def recover_by_join(registry, family, inventory, stores, row, tier, project_id, join, record):
    declared = inventory["operation_owners"].get(row["id"], {})
    if join not in registered_joins(declared) or "record" not in join:
        raise K.Refused("owner_join_unregistered", row["id"])

    def admit(value):
        if join["carries"] != "snapshot_ref":
            return operation_read(registry, family, inventory, stores, row, tier, project_id, value)
        commitment = value[len(SNAPSHOT_REF):] if value.startswith(SNAPSHOT_REF) else ""
        if not re.fullmatch(r"[0-9a-f]{64}", commitment):
            raise K.Refused("owner_join_invalid", row["id"])
        if not registration_active(inventory, row["id"]):
            raise K.Refused("registration_inactive", row["id"])
        owner_operation_id, snapshot_id = committed_ids(stores, row, project_id, declared, commitment)
        return operation_read(registry, family, inventory, stores, row, tier, project_id, owner_operation_id, snapshot_id)

    return owner_join_binding(registry, stores, row, join, record, admit)


def operation_family_failures(root, family, application, profiles=None):
    failures = []
    registry = load_json(root, STORAGE_REGISTRY)
    registry["families"] = [family if f["family_id"] == family["family_id"] else f for f in registry["families"]]
    if profiles is not None:
        registry["storage_profile"]["family_profiles"] = profiles
    if not Draft202012Validator(load_json(root, "Plans/storage_value_registry.schema.json")).is_valid(registry):
        failures.append(("family_schema_invalid",))
    profiles = registry["storage_profile"]["family_profiles"]
    profile = profiles.get(family["family_id"])
    if profile is None:
        failures.append(("family_profile_missing",))
    else:
        for field in ("redb_file", "storage_group", "encoding_target", "max_value_bytes"):
            if profile.get(field) != profiles[SNAPSHOT_FAMILY][field]:
                failures.append(("family_profile_differs", field))
    for field in ("storage_kind", "status", "encoding", "retention_policy_ref", "recovery_disposition", "migration_disposition",
                  "restore_disposition"):
        if family[field] != application[field]:
            failures.append(("family_disposition_differs", field))
    policies = load_json(root, STORAGE_REGISTRY)["retention_policies"]
    if family["retention_policy_ref"] not in json.dumps(policies):
        failures.append(("retention_policy_missing",))
    record = family["value_schema"]["properties"]["record"]["properties"]
    wrapper = family["value_schema"]["properties"]
    for placeholder in re.findall(r"\{hex\((\w+)\)\}", family["key_shape"]):
        if placeholder not in wrapper and placeholder not in record:
            failures.append(("key_field_missing", placeholder))
    if set(family["required_fields"]) != set(family["value_schema"]["required"]):
        failures.append(("required_fields_differ",))
    return failures


def check_operation_family(report, root, inventory, registry, family):
    application = [f for f in load_json(root, STORAGE_REGISTRY)["families"]
                   if f["family_id"] == "permission_snapshot_record_application"][0]
    report.equal(operation_family_failures(root, family, application), [],
                 "the node-free Project snapshot family validates as a profiled Storage family with the application family's restore class")
    unfenced = copy.deepcopy(family)
    unfenced["restore_disposition"]["mutation_fence_on_unresolved"] = False
    report.ok(("family_disposition_differs", "restore_disposition") in operation_family_failures(root, unfenced, application),
              "a node-free Project snapshot family without the restore mutation fence fails")
    unschema = copy.deepcopy(family)
    unschema["encoding"] = "unregistered_encoding"
    report.ok(("family_schema_invalid",) in operation_family_failures(root, unschema, application),
              "a node-free Project snapshot family outside the registry schema fails")
    profiles = load_json(root, STORAGE_REGISTRY)["storage_profile"]["family_profiles"]
    unprofiled = {name: value for name, value in profiles.items() if name != family["family_id"]}
    report.ok(("family_profile_missing",) in operation_family_failures(root, family, application, unprofiled),
              "a node-free Project snapshot family without a storage profile fails")
    regrouped = copy.deepcopy(profiles)
    regrouped[family["family_id"]]["storage_group"] = "runs_and_goals"
    report.ok(("family_profile_differs", "storage_group") in operation_family_failures(root, family, application, regrouped),
              "a node-free Project snapshot family outside the Project snapshot storage group fails")
    unkeyed = copy.deepcopy(family)
    unkeyed["key_shape"] = unkeyed["key_shape"].replace("{hex(owner_namespace)}", "{hex(owner_scope)}")
    report.ok(("key_field_missing", "owner_scope") in operation_family_failures(root, unkeyed, application),
              "a key naming a field the record lacks fails")
    report.ok(all(name in family["key_shape"] for name in ("{hex(owner_namespace)}", "{hex(owner_kind)}", "{hex(owner_operation_id)}")),
              "the node-free Project snapshot key binds owner namespace, kind and id")
    pairs = [(owner["namespace"], owner["kind"]) for owner in inventory["operation_owners"].values()]
    report.equal(len(set(pairs)), len(pairs), "each node-free registration declares its own owner namespace and kind")


def check_operation_collisions(report, inventory, registry, family, vectors, rows):
    first, second = rows["AS-EC-15"], rows["AS-EC-16"]
    stores = {"project": {}, "application": {}, "content": {}}
    expected = {}
    for row in (first, second):
        full, data, digest = evidence_object(inventory, row, "operation", vectors[row["id"]]["operation.readable"])
        wrapper = operation_snapshot(row, dict(full), digest, "op-1", inventory)
        stores["project"][operation_key(wrapper)] = K.stored_bytes(wrapper)
        stores["content"][digest] = data
        expected[row["id"]] = (full, K.key(full)[2])
    report.equal(len(stores["project"]), 2, "two owners reusing local id op-1 write two distinct node-free snapshots")
    for row in (first, second):
        report.equal(recover_operation(registry, family, inventory, stores, row, "operation.readable", "P", "op-1"), expected[row["id"]],
                     f"{row['id']} recovers its own snapshot beside another owner's op-1")
    alone = {"project": {k: v for k, v in stores["project"].items() if json.loads(v)["record"]["registration"] == "AS-EC-16"},
             "application": {}, "content": stores["content"]}
    report.equal(route_outcome(lambda: recover_operation(registry, family, inventory, alone, first, "operation.readable", "P", "op-1")),
                 "snapshot_missing", "AS-EC-15 never reads another owner's snapshot under the same local id")
    other_kind = dict(inventory["operation_owners"]["AS-EC-15"], kind="admission_decision")
    full, data, digest = evidence_object(inventory, first, "operation", vectors["AS-EC-15"]["operation.readable"])
    variant = operation_snapshot(first, full, digest, "op-1", inventory, declared=other_kind)
    report.ok(operation_key(variant) not in stores["project"], "one namespace with another id kind keys a distinct snapshot")
    kinds = {"project": {operation_key(variant): K.stored_bytes(variant)}, "application": {}, "content": {digest: data}}
    report.equal(route_outcome(lambda: recover_operation(registry, family, inventory, kinds, first, "operation.readable", "P", "op-1")),
                 "snapshot_missing", "AS-EC-15 never reads a snapshot of another id kind under the same local id")


OWNER_SELECTOR = {"storage_instance_id": "SI1", "family_id": "execution_unit_context", "physical_key": "execution_unit:unit-001",
                  "schema_id": "pm.storage_value.execution_unit_context.v1", "schema_version": "1.0.0", "physical_value_sha256": "a" * 64}


def dispatch_invocation(owner_value, project, role="process"):
    return {"scope": {"storage_instance_id": "SI1", "project_id": project, "goal_id": "G1", "goal_run_id": "GR1", "workgraph_id": "WG1",
                      "workgraph_revision": 1, "worknode_id": "WN1"},
            "attempt_id": "A1", "attempt_number": 1, "invocation_id": "invocation-1", "dispatch_operation_id": owner_value,
            "dispatch_transaction_id": "transaction-1", "role": role, "effect_owner_ref": "owner:executor", "effect_owner_epoch": 0,
            "execution_unit": copy.deepcopy(OWNER_SELECTOR), "original_attempt_birth": copy.deepcopy(OWNER_SELECTOR)}


def owner_id(name):
    return K.H(("owner-" + name).encode("utf-8"))


CONCERN_ID = "C1"
PREFLIGHT_RECEIPT = {"receipt_id": "receipt:preflight-17", "dirty_state": "clean", "safe_point_required": True, "status": "valid",
                     "baseline_commit_oid": "1" * 40, "safe_point_id": "safe-point-1", "dirty_state_policy": "require_clean", "conflict_policy": "block",
                     "merge_policy": "no_merge", "github_policy": "local_only", "rollback_available": True,
                     "restore_command_or_action": "cmd.runtime.restore_safe_point_then_retry", "evidence_refs": [], "branch_head_state": "clean",
                     "owner_lane": "parent", "lease_state": "unleased", "changed_files": [], "conflict_refs": [], "rollback_ref": None}


def concern_operation(join, owner_value, project):
    stem = join["record"].rsplit("/", 1)[1].split(".", 1)[0]
    record = copy.deepcopy(load_json(ROOT, "Plans/card5_event_contracts/" + stem + ".fixtures.json")["bases"]["operation"])
    record.update(storage_instance_id="SI1", project_id=project, scope_partition=project_partition(project), operation_digest=owner_value)
    record["payload"].update(project_id=project, concern_id=CONCERN_ID)
    record["original_command"]["payload"] = copy.deepcopy(record["payload"])
    for side in ("before", "after"):
        record[side].update(project_id=project, concern_id=CONCERN_ID)
    return record


def preflight_record(owner_value, project, scm=("scm", "repo", "wt", "wt-context", "main", "c0ffee")):
    handoff = load_json(ROOT, "Plans/goal_handoff_contract_fixtures.json")["w096_handoff_receipts"][0]["value"]
    receipt = dict(copy.deepcopy(PREFLIGHT_RECEIPT), repo_ref=scm[1], worktree_ref=scm[2], branch_ref=scm[4], head_commit_oid=scm[5],
                   handoff=copy.deepcopy(handoff["handoff"]))
    receipt["source_control_context"] = dict(copy.deepcopy(handoff["source_control_context"]), repo_id=scm[1], worktree_id=scm[2], branch_ref=scm[4],
                                             head_commit_oid=scm[5], baseline_commit_oid=receipt["baseline_commit_oid"],
                                             safe_point_id=receipt["safe_point_id"])
    identity = {"source_scope": {"scope_kind": "accepted_request", "storage_instance_id": "SI1", "project_id": project, "source_request_id": "request-1",
                                 "original_request_source_ref": "source-1"},
                "original_operation_id": owner_value, "original_transaction_id": "transaction-1", "original_receipt_id": receipt["receipt_id"],
                "original_output_revision": 1, "original_owner": {"owner_ref": "owner:executor", "owner_epoch": 0, "server_id": "S1", "server_claim_epoch": 0},
                "issued_at_utc": "2026-11-04T12:00:00Z"}
    return {"identity": identity, "input_kind": "source_control_preflight_receipt", "receipt": receipt}


def join_vector(vector, join):
    if "action" not in join:
        return vector
    target = "concern:" + CONCERN_ID + "/action:" + join["action"]
    subject = copy.deepcopy(vector["subject"])
    subject[4][1] = target
    subject[8][1][3] = [["target", ["s", target]]]
    return restated(vector, subject=subject)


def override_receipt(join, record):
    return {member: json_pointer(record, pointer) for member, pointer in join["receipt_binds"].items()}


def owner_join_record(join, owner_value, full, key, project):
    if join["record"].startswith("Plans/card5_event_contracts/concern_"):
        return concern_operation(join, owner_value, project)
    kind = join["record"].rsplit("/", 1)[1]
    if kind == "PreflightRecord":
        return preflight_record(owner_value, project)
    if kind == "approval_provenance":
        return {"effective_account_id": full.get("ac"), "requested_account": None, "requested_account_id": full.get("ra"),
                "lane_identity": full.get("l"), "attempt_id": None, "approver_identity": None, "execution_role": full.get("ro"),
                "permission_posture": owner_value, "actor_identity": full.get("a"), "approval_scope_key": key}
    if kind == "DispatchInvocation":
        return dispatch_invocation(owner_value, project)
    if kind == "FileSafeInvocationBinding":
        return {"schema_id": "pm.storage_value.executor_filesafe_invocation_binding.v2", "schema_version": "2.0.0", "storage_instance_id": "SI1",
                "invocation": dispatch_invocation("filesafe-dispatch-1", project, role="filesafe"), "original_dispatch_admission": copy.deepcopy(OWNER_SELECTOR),
                "original_dispatch_origin": copy.deepcopy(OWNER_SELECTOR), "original_command_id": "cmd.runtime.restore_safe_point_then_retry",
                "original_command_source": copy.deepcopy(OWNER_SELECTOR),
                "original_canonical_payload": {"project_id": project, "run_id": full.get("r"), "node_id": "N1", "blocked_sequence": 0, "attempt_id": "A1",
                                               "safe_point_id": "safe-point-1", "repo_id": "repo", "worktree_id": "wt", "baseline_target": "safe_point"},
                "restore_transaction_id": "restore-1", "original_filesafe_operation_id": "filesafe-1", "original_admission_transaction_id": owner_value,
                "original_filesafe_owner_ref": "owner:filesafe", "original_filesafe_owner_epoch": 0, "execution_host_ref": "host:H",
                "source_location_ref": "location:1", "profile": "local_safe_point_exact_replace_v1", "admitted_at_utc": "2026-11-04T12:00:00Z",
                "redaction_profile": "redacted_refs_only"}
    if kind == "plugin_permission_override_operation":
        return {"schema_id": "pm.storage_value.plugin_permission_override_operation.v1", "schema_version": "1.0.0", "event_type": "plugin.permission.override",
                "scope_key": "project:" + project, "actor_ref": "ref:plugin:p1",
                "payload": {"schema_version": "1.0.0", "operation_id": owner_value, "storage_instance_id": "SI1", "subject_ref": "ref:subject:1", "revision": 1,
                            "ts": "2026-11-04T12:00:00Z", "redaction_profile": "refs_only", "plugin_id": "p1", "plugin_receipt_ref": "ref:plugin-receipt:1",
                            "invocation_ref": "ref:invocation:1", "override_receipt_ref": "ref:override-receipt:1", "decision": "allow"},
                "state": "appended", "effect_receipt_ref": "ref:effect:1", "event_id": "event-1", "idempotency_key": "plugin.permission.override:" + "b" * 64,
                "server_id": "S1", "replay_policy": "dedupe_by_idempotency_key"}
    raise K.Refused("owner_record_kind_unknown", kind)


def join_field_name(join):
    return join["location"].rsplit("/", 1)[1]


STATE_CANDIDATES = ("prepared", "pending", "withdrawn", "failed", "rejected", "aborted")
VALUE_CANDIDATES = ("other-value", "ref:other", "pmref:other:value", "project:other", "f" * 40, "0" * 64, "refs/heads/other")


def crossing_values(current):
    if isinstance(current, dict):
        return [dict(current, **{name: value}) for name, item in sorted(current.items()) if isinstance(item, str)
                for value in VALUE_CANDIDATES if value != item]
    return [value for value in VALUE_CANDIDATES if value != current]


def set_pointer(document, pointer, value):
    parent, _, leaf = pointer.rpartition("/")
    container = json_pointer(document, parent)
    if isinstance(container, list):
        container[int(leaf)] = value
    else:
        container[leaf.replace("~1", "/").replace("~0", "~")] = value


def consistent_change(join, record, pointer, value):
    changed = copy.deepcopy(record)
    set_pointer(changed, pointer, value)
    for first, second in join.get("record_binds", {}).items():
        for source, twin in ((first, second), (second, first)):
            if pointer == source or pointer.startswith(source + "/"):
                set_pointer(changed, twin + pointer[len(source):], copy.deepcopy(value))
    return changed


def bound_pointers(join):
    pointers = [("bind", pointer) for pointer in join.get("binds", {})]
    pointers += [("subject", pointer) for pointer in join.get("subject_binds", {})]
    pointers += [("target", pointer) for pointer in join.get("target", {}).get("binds", {})]
    pointers += [("admission", pointer) for pointer in join.get("admission_binds", {})]
    return sorted(pointers)


def crossed_record(registry, join, record, pointer, current, full):
    if join.get("binds", {}).get(pointer) == "key":
        candidates = (K.key(dict(full, a="B"))[2],)
    elif isinstance(current, str) or current is None:
        candidates = VALUE_CANDIDATES
    else:
        candidates = (current + 1,)
    validator = join_validator(registry, join, "record")
    variants = [consistent_change(join, record, pointer, value) for value in candidates if value != current]
    valid = [variant for variant in variants if validator.is_valid(variant)]
    return (valid[0], "owner_join_mismatch") if valid else (variants[0], "owner_record_invalid")


def with_receipt(stores, join, record):
    if "receipt" not in join:
        return stores
    return dict(stores, receipts={json_pointer(record, join["receipt"]): override_receipt(join, record)})


def join_applies(join, subject):
    if "action" not in join:
        return True
    target = admission_fields(subject).get("target")
    matched = re.fullmatch(join["target"]["pattern"], target) if isinstance(target, str) else None
    return matched is not None and matched.group("action") == join["action"]


def check_operation_joins(report, inventory, registry, family, vectors, rows):
    for name, declared in sorted(inventory["operation_owners"].items()):
        for join in registered_joins(declared):
            row = rows[name]
            full, data, digest = evidence_object(inventory, row, "operation", join_vector(vectors[name]["operation.readable"], join))
            key = K.key(full)[2]
            owner = owner_id(name)
            wrapper = operation_snapshot(row, full, digest, owner, inventory)
            value = snapshot_ref(wrapper) if join["carries"] == "snapshot_ref" else owner
            label = f"{name} {join_field_name(join)}" + (" (" + join["when"] + ")" if "when" in join else "")
            presented = owner_join_record(join, value, full, key, full["s"])
            stores = with_receipt({"project": {operation_key(wrapper): K.stored_bytes(wrapper)}, "application": {}, "content": {digest: data}},
                                  join, presented)

            def joined(item, use_stores=stores, use_join=join):
                return route_outcome(lambda: recover_by_join(registry, family, inventory, use_stores, row, "operation.readable", full["s"], use_join, item))

            report.equal(recover_by_join(registry, family, inventory, stores, row, "operation.readable", full["s"], join, presented),
                         (full, key), f"{label} owner record's own field joins its node-free snapshot")
            report.ok(join_validator(registry, join, "record").is_valid(presented), f"FR2-A9 {label} the complete owner record validates its owner schema")
            missing = copy.deepcopy(presented)
            parent = json_pointer(missing, join["field"].rsplit("/", 1)[0])
            parent.pop(join["field"].rsplit("/", 1)[1])
            report.equal(joined(missing), "owner_record_invalid", f"FR2-A9 {label} a complete owner record without its join field refuses")
            report.equal(joined(value), "owner_record_invalid", f"FR2-A9 {label} the bare field offered without its owner record refuses")
            unrecorded = {item: part for item, part in join.items() if item not in ("record", "field")}
            report.equal(joined(value, use_join=unrecorded), "owner_join_unregistered",
                         f"FR2-A9 {label} the same join without its owner record is not a registered join")
            for kind, pointer in bound_pointers(join):
                changed, code = crossed_record(registry, join, presented, pointer, json_pointer(presented, pointer), full)
                report.equal(joined(changed, with_receipt(stores, join, changed)), code,
                             f"FR2-A9 {label} an owner record whose {pointer} ({kind} binding) differs from the admission refuses")
            for first, second in sorted(join.get("record_binds", {}).items()):
                current = json_pointer(presented, first)
                crossings = []
                for candidate in crossing_values(current):
                    changed = copy.deepcopy(presented)
                    set_pointer(changed, first, candidate)
                    crossings.append((join_validator(registry, join, "record").is_valid(changed), changed))
                changed, code = next(((item, "owner_record_inconsistent") for valid, item in crossings if valid),
                                     (crossings[0][1], "owner_record_invalid"))
                report.equal(joined(changed, with_receipt(stores, join, changed)), code,
                             f"FR2-A9 {label} an owner record whose {first} disagrees with its own {second} refuses")
            for pointer, allowed in sorted(join.get("states", {}).items()):
                for state in STATE_CANDIDATES:
                    changed = copy.deepcopy(presented)
                    set_pointer(changed, pointer, state)
                    if join_validator(registry, join, "record").is_valid(changed):
                        report.equal(joined(changed, with_receipt(stores, join, changed)), "owner_record_state",
                                     f"FR2-A9 {label} an owner record in state {state} outside {allowed} refuses")
            if join["carries"] == "snapshot_ref":
                sibling = operation_snapshot(row, full, digest, owner + "-sibling", inventory)
                beside = dict(stores, project=dict(stores["project"]))
                store_operation(beside, sibling, inventory)
                report.equal(recover_by_join(registry, family, inventory, beside, row, "operation.readable", full["s"], join, presented),
                             (full, key), f"{name} owner record's snapshot ref names its exact snapshot beside another "
                                          "operation's snapshot with the same snapshot id")
                bare = SNAPSHOT_REF + hexed(wrapper["record"]["snapshot_id"])
                report.equal(joined(owner_join_record(join, bare, full, key, full["s"]), beside),
                             "owner_join_invalid", f"{name} a snapshot ref without its operation id refuses")
            wrong = (SNAPSHOT_REF + tuple_commitment("SI1", full["s"], declared["namespace"], declared["kind"], owner, "PSO-other")
                     if join["carries"] == "snapshot_ref" else owner_id("other"))
            other_record = owner_join_record(join, wrong, full, key, full["s"])
            report.equal(joined(other_record, with_receipt(stores, join, other_record)), "snapshot_missing",
                         f"{name} owner record naming another snapshot refuses")
            report.ok(join_field_name(join) in row["physical_binding"], f"{label} physical binding names the owner record's own join")
    report.equal(sorted(name for name, owner in inventory["operation_owners"].items() if registered_joins(owner)),
                 ["AS-EC-12", "AS-EC-13", "AS-EC-14", "AS-EC-17", "AS-EC-30"], "the five owner-record joins are kept")
    report.equal(sorted(name for name, owner in inventory["operation_owners"].items() if owner.get("join")),
                 ["AS-EC-12", "AS-EC-13", "AS-EC-14", "AS-EC-17"], "FR2-A9 four registrations join an ordinary owner record")
    check_goal_request_role(report, inventory, registry, family, vectors, rows)
    check_command_joins(report, inventory, registry, family, vectors, rows)
    check_plugin_joins(report, inventory, registry, family, vectors, rows)
    check_owner_id_range(report, inventory, registry, family, vectors, rows)
    check_operation_commitments(report, inventory, registry, family, vectors, rows)


def check_operation_commitments(report, inventory, registry, family, vectors, rows):
    for name, row in sorted(rows.items()):
        if not registration_active(inventory, name) or not any(p["snapshot"] == OPERATION_SNAPSHOT for p in row["partitions"]):
            continue
        for tier in ("operation.readable", "operation.overflow"):
            full, data, digest = evidence_object(inventory, row, "operation", vectors[name][tier])
            owner = owner_id(name)
            for case, change, code in (
                    ("positive control: the stored operation snapshot resolves", lambda r: None, "resolved"),
                    ("an operation snapshot with the selected source_ref replaced, its digest kept, refuses",
                     lambda r: r["source_revisions"][0].update(source_ref="sp337:" + "1" * 64), "evidence_ref_unbound"),
                    ("an operation snapshot with the content commitment zeroed refuses", lambda r: r.update(content_sha256="0" * 64),
                     "snapshot_content_mismatch")):
                wrapper = operation_snapshot(row, full, digest, owner, inventory)
                change(wrapper["record"])
                stores = {"project": {}, "application": {}, "content": {digest: data}}
                store_operation(stores, wrapper, inventory)
                report.equal(route_outcome(lambda stores=stores: recover_operation(registry, family, inventory, stores, row, tier, full["s"], owner)),
                             code, f"FR2-A6/N5 {name} {tier} {case}")


def stored_operation(inventory, row, full, digest, data, owner):
    wrapper = operation_snapshot(row, full, digest, owner, inventory)
    return wrapper, {"project": {operation_key(wrapper): K.stored_bytes(wrapper)}, "application": {}, "content": {digest: data}, "receipts": {}}


def check_goal_request_role(report, inventory, registry, family, vectors, rows):
    name, row = "AS-EC-13", rows["AS-EC-13"]
    join = inventory["operation_owners"][name]["join"]
    for tier in ("operation.readable", "operation.overflow"):
        label = f"FR2-A10 {name} {tier}"
        vector = vectors[name][tier]
        report.ok("ro" in vector["record"] and "ro" not in vector["inapplicable"], label + " the request key binds the original role")
        full, data, digest = evidence_object(inventory, row, "operation", vector)
        key = K.key(full)[2]
        wrapper, stores = stored_operation(inventory, row, full, digest, data, owner_id(name))
        provenance = owner_join_record(join, snapshot_ref(wrapper), full, key, full["s"])

        def joined(record, use_stores=stores):
            return route_outcome(lambda: recover_by_join(registry, family, inventory, use_stores, row, tier, full["s"], join, record))

        report.equal(joined(provenance), "resolved", label + " positive control: the complete controller provenance resolves")
        report.ok(K.key(dict(full, ro="reviewer"))[2] != key, label + " a different original role gives a different request key")
        for change, code in ((("execution_role", "reviewer"), "owner_join_mismatch"), (("execution_role", ""), "owner_record_invalid"),
                             (("execution_role", None), "owner_record_invalid"), (("actor_identity", "B"), "owner_join_mismatch"),
                             (("effective_account_id", "account:1"), "owner_join_mismatch"), (("lane_identity", "lane-1"), "owner_join_mismatch"),
                             (("requested_account_id", "requested-1"), "owner_join_mismatch")):
            changed = dict(provenance, **dict([change]))
            report.equal(joined(changed), code, f"{label} provenance with only {change[0]} as {change[1]!r} refuses")
        report.equal(joined({k: v for k, v in provenance.items() if k != "execution_role"}), "owner_record_invalid",
                     label + " provenance without its execution_role refuses")
        roleless = restated(vector, record={k: v for k, v in vector["record"].items() if k != "ro"})
        rfull, rdata, rdigest = evidence_object(inventory, row, "operation", roleless)
        rwrapper, rstores = stored_operation(inventory, row, rfull, rdigest, rdata, owner_id(name))
        report.equal(joined(owner_join_record(join, snapshot_ref(rwrapper), dict(rfull, ro="controller"), K.key(rfull)[2], rfull["s"]), rstores),
                     "owner_join_mismatch", label + " the redesign's role-less request key refuses beside a controller provenance")
        accounted = restated(vector, record=dict(vector["record"], ac="account:1"))
        afull, adata, adigest = evidence_object(inventory, row, "operation", accounted)
        awrapper, astores = stored_operation(inventory, row, afull, adigest, adata, owner_id(name))
        report.equal(joined(owner_join_record(join, snapshot_ref(awrapper), afull, K.key(afull)[2], afull["s"]), astores), "resolved",
                     label + " positive control: a request with a real effective account binds it")
        report.equal(joined(dict(owner_join_record(join, snapshot_ref(awrapper), afull, K.key(afull)[2], afull["s"]), effective_account_id=None), astores),
                     "owner_join_mismatch", label + " a null effective account beside a key that binds one refuses")


def check_command_joins(report, inventory, registry, family, vectors, rows):
    name, row = "AS-EC-14", rows["AS-EC-14"]
    ordinary = inventory["operation_owners"][name]["join"]
    restore = inventory["operation_owners"][name]["conditional_joins"][0]
    for tier in ("operation.readable", "operation.overflow"):
        label = f"FR2-A9 {name} {tier}"
        vector = vectors[name][tier]
        full, data, digest = evidence_object(inventory, row, "operation", vector)
        key = K.key(full)[2]
        _, stores = stored_operation(inventory, row, full, digest, data, owner_id(name))
        report.equal(vector["subject"][4], ["process", "/bin/bash"], label + " the ordinary command is the shipped bash.exec on /bin/bash")

        def joined(join, record):
            return route_outcome(lambda: recover_by_join(registry, family, inventory, stores, row, tier, full["s"], join, record))

        dispatch = owner_join_record(ordinary, owner_id(name), full, key, full["s"])
        report.equal(joined(ordinary, dispatch), "resolved", label + " positive control: the ordinary command joins through its DispatchInvocation")
        binding = owner_join_record(restore, owner_id(name), full, key, full["s"])
        report.equal(joined(restore, binding), "resolved", label + " positive control: a restore invocation joins through its FileSafe binding")
        report.equal(joined(restore, dict(binding, original_command_id="bash.exec")), "owner_record_invalid",
                     label + " the ordinary command presented as a restore binding refuses")
        payload = {k: v for k, v in binding["original_canonical_payload"].items() if k not in ("node_id", "attempt_id")}
        report.equal(joined(restore, dict(binding, original_canonical_payload=payload)), "owner_record_invalid",
                     label + " a restore binding without the original node and attempt refuses")
        report.equal(joined(restore, dispatch), "owner_record_invalid", label + " a DispatchInvocation offered through the restore join refuses")
        report.equal(joined(ordinary, binding), "owner_record_invalid", label + " a restore binding offered through the ordinary join refuses")
        report.equal(joined(ordinary, dict(dispatch, role="worker")), "owner_record_invalid", label + " a dispatch outside the closed role list refuses")
        old = {"location": restore["location"], "carries": "owner_operation_id"}
        report.equal(joined(old, owner_id(name)), "owner_join_unregistered",
                     label + " the redesign's property-only restore join is no longer a registered ordinary join")


def check_plugin_joins(report, inventory, registry, family, vectors, rows):
    name, row = "AS-EC-30", rows["AS-EC-30"]
    declared = inventory["operation_owners"][name]
    override = declared["conditional_joins"][0]
    hook_location = declared["companion_refs"][0]["record"]
    for tier in ("operation.readable", "operation.overflow"):
        label = f"FR2-A9 {name} {tier}"
        full, data, digest = evidence_object(inventory, row, "operation", vectors[name][tier])
        key = K.key(full)[2]
        invocation = {"plugin_id": "p1", "tool_name": "fetch_page", "invocation_id": "invocation-7f3a"}
        _, stores = stored_operation(inventory, row, full, digest, data, invocation["invocation_id"])

        def read(use_stores=stores, evidence=invocation):
            return route_outcome(lambda: recover_plugin_ask(registry, family, inventory, use_stores, row, tier, full["s"], evidence))

        def joined(record, use_stores=stores, join=override):
            return route_outcome(lambda: recover_by_join(registry, family, inventory, use_stores, row, tier, full["s"], join, record))

        report.equal(declared.get("join"), None, label + " the ordinary ask has no owner-record join, like AS-EC-31")
        report.equal(admission_fields(vectors[name][tier]["subject"]), {"target": "plugin:p1/permission:network", "tool": "fetch_page"},
                     label + " the admission binds the plugin and the evaluated tool")
        report.equal(read(), "resolved", label + " positive control: an ordinary ask with no permission.ask hook resolves by its evaluated invocation id")
        for field, value, code in (("plugin_id", "p2", "invocation_mismatch"), ("tool_name", "delete_page", "invocation_mismatch"),
                                   ("invocation_id", "", "invocation_invalid"), ("invocation_id", 7, "invocation_invalid"),
                                   ("invocation_id", None, "invocation_invalid"), ("plugin_id", "", "invocation_invalid"),
                                   ("plugin_id", 7, "invocation_invalid"), ("tool_name", None, "invocation_invalid")):
            report.equal(read(evidence=dict(invocation, **{field: value})), code,
                         f"{label} evidence whose {field} is {value!r} beside the matching admission refuses")
        for field in ("plugin_id", "tool_name", "invocation_id"):
            report.equal(read(evidence={k: v for k, v in invocation.items() if k != field}), "invocation_invalid",
                         f"{label} evidence without {field} refuses")
        for owner in ("", 7):
            report.equal(route_outcome(lambda: recover_operation(registry, family, inventory, stores, row, tier, full["s"], owner)), "owner_id_invalid",
                         f"{label} the operation reader refuses an owner id of {owner!r}")
        hook = {"schema_id": "pm.storage_value.plugin_hook_invoked_operation.v1", "schema_version": "1.0.0", "event_type": "plugin.hook.invoked",
                "scope_key": "project:" + full["s"], "actor_ref": "ref:plugin:p1",
                "payload": {"schema_version": "1.0.0", "operation_id": "hook-1", "storage_instance_id": "SI1", "subject_ref": "ref:subject:1", "revision": 1,
                            "ts": "2026-11-04T12:00:00Z", "redaction_profile": "refs_only", "plugin_id": "p1", "plugin_receipt_ref": "ref:plugin-receipt:1",
                            "hook_name": "permission.ask", "invocation_ref": "ref:invocation:1", "duration_ms": 3},
                "state": "appended", "effect_receipt_ref": "ref:effect:1", "event_id": "event-2", "idempotency_key": "plugin.hook.invoked:" + "c" * 64,
                "server_id": "S1", "replay_policy": "dedupe_by_idempotency_key"}
        report.ok(location_validator(registry, hook_location).is_valid(hook), label + " the optional permission.ask hook record is a valid owner record")
        with_hook = dict(stores, project=dict(stores["project"], **{"plugin_hook_invoked_operation:hook-1": K.stored_bytes(hook)}))
        report.equal(read(with_hook), "resolved", label + " a hook that returned Continue with no override resolves the same ask")
        aged = dict(with_hook, project={k: v for k, v in with_hook["project"].items() if not k.startswith("plugin_hook_invoked_operation:")})
        report.equal(read(aged), "resolved", label + " the hook record aged out under its 90-day policy leaves the evidence readable")
        record = owner_join_record(override, invocation["invocation_id"], full, key, full["s"])

        def receipted(item, receipt=None):
            ref = item["payload"].get("override_receipt_ref")
            given = override_receipt(override, item) if receipt is None and ref else receipt
            return joined(item, dict(stores, receipts={ref: given} if ref else {}))

        for decision in ("allow", "deny"):
            decided = dict(record, payload=dict(record["payload"], decision=decision))
            report.equal(receipted(decided), "resolved", f"{label} an override that decides {decision} joins with its receipt")
        report.equal(joined(record, dict(stores, receipts={})), "override_receipt_missing", label + " an override without its receipt refuses")
        report.equal(receipted(dict(record, payload={k: v for k, v in record["payload"].items() if k != "override_receipt_ref"})),
                     "owner_record_invalid", label + " an override record without an override receipt ref refuses")
        for change, text in ((dict(payload=dict(record["payload"], storage_instance_id="SI2")), "from another storage instance"),
                             (dict(payload=dict(record["payload"], plugin_id="p2")), "whose invocation id matches but whose plugin differs from the admission"),
                             (dict(actor_ref="ref:plugin:p2"), "acted by another plugin"),
                             (dict(scope_key="project:Q"), "scoped to another Project")):
            report.equal(receipted(dict(record, **change)), "owner_join_mismatch", f"{label} an override record {text} refuses")
        for state in ("prepared", "withdrawn"):
            report.equal(receipted(dict(record, state=state)), "owner_record_state", f"{label} an override record in state {state} refuses")
        typed = override_receipt(override, record)
        for change, text, code in ((dict(decision="deny"), "deciding the other way", "override_receipt_mismatch"),
                                   (dict(operation_id="other-override"), "for another override operation", "override_receipt_mismatch"),
                                   (dict(scope_key="project:Q"), "for another Project", "override_receipt_mismatch"),
                                   (dict(decision=""), "with an empty decision", "override_receipt_invalid"),
                                   (dict(extra="x"), "with an unregistered member", "override_receipt_invalid")):
            report.equal(receipted(record, dict(typed, **change)), code, f"{label} an override receipt {text} refuses")
        report.equal(receipted(record, {k: v for k, v in typed.items() if k != "decision"}), "override_receipt_invalid",
                     label + " an override receipt without its decision refuses")
        report.equal(receipted(record, "receipt"), "override_receipt_invalid", label + " an untyped override receipt refuses")
        permission = {"location": "Plans/plugin_package_contracts.schema.json#/$defs/PermissionRequest/properties/permission_id", "carries": "owner_operation_id"}
        report.equal(joined("network", join=permission), "owner_join_unregistered", label + " a manifest permission_id offered as the join refuses")
        report.equal(read(evidence=dict(invocation, invocation_id="network")), "snapshot_missing",
                     label + " a manifest permission_id in place of the invocation id finds nothing")
        report.equal(joined(invocation["invocation_id"]), "owner_record_invalid", label + " the override join without an override record refuses")


def check_owner_id_range(report, inventory, registry, family, vectors, rows):
    for name in ("AS-EC-14", "AS-EC-17"):
        row = rows[name]
        join = inventory["operation_owners"][name]["join"]
        for tier in ("operation.readable", "operation.overflow"):
            full, data, digest = evidence_object(inventory, row, "operation", vectors[name][tier])
            key = K.key(full)[2]
            for length in (256, 257, 1024):
                owner = ("x" * length)
                label = f"FR2-A-M1 {name} {tier} an owner operation id of {length} characters"
                wrapper, stores = stored_operation(inventory, row, full, digest, data, owner)
                report.equal(operation_errors(registry, family, wrapper), [], label + ": the typed snapshot record validates")
                record = owner_join_record(join, owner, full, key, full["s"])
                report.ok(join_validator(registry, join, "record").is_valid(record), label + ": the complete owner record validates")
                report.equal(route_outcome(lambda: recover_by_join(registry, family, inventory, stores, row, tier, full["s"], join, record)), "resolved",
                             label + ": resolves through the owner record and keeps the exact id")
                report.equal(wrapper["record"]["owner_operation_id"], owner, label + ": the stored id is not shortened")
    row = rows["AS-EC-30"]
    override = inventory["operation_owners"]["AS-EC-30"]["conditional_joins"][0]
    full, data, digest = evidence_object(inventory, row, "operation", vectors["AS-EC-30"]["operation.readable"])
    wrapper, stores = stored_operation(inventory, row, full, digest, data, "i" * 257)
    evidence = {"plugin_id": "p1", "tool_name": "fetch_page", "invocation_id": "i" * 257}
    report.equal(route_outcome(lambda: recover_plugin_ask(registry, family, inventory, stores, row, "operation.readable", full["s"], evidence)), "resolved",
                 "FR2-A-M1 AS-EC-30 an evaluated invocation id of 257 characters resolves an ordinary ask")
    record = owner_join_record(override, "i" * 257, full, K.key(full)[2], full["s"])
    report.equal(route_outcome(lambda: recover_by_join(registry, family, inventory, stores, row, "operation.readable", full["s"], override, record)),
                 "owner_record_invalid", "FR2-A-M1 AS-EC-30 the override record keeps its own 256-character operation id domain")


def check_concern_join_range(report, root, inventory, registry, family, vectors, rows):
    name = "AS-EC-12"
    row, declared = rows[name], inventory["operation_owners"][name]
    join = declared["join"]
    digest_id = load_json(root, "Plans/card5_event_contracts/concern_resolved.fixtures.json")["bases"]["operation"]["operation_digest"]
    full, data, digest = evidence_object(inventory, row, "operation", vectors[name]["operation.readable"])
    key = K.key(full)[2]
    record = owner_join_record(join, digest_id, full, key, full["s"])

    def joined(stores, item=record, use_join=join):
        return route_outcome(lambda: recover_by_join(registry, family, inventory, stores, row, "operation.readable", full["s"], use_join, item))

    report.ok(join_validator(registry, join, "location").is_valid(digest_id), f"{name} F3-10 the concern operation digest is the keying owner id")
    together = {"project": {}, "application": {}, "content": {digest: data}}
    for length in (64, 96, 256):
        wrapper = operation_snapshot(row, full, digest, digest_id, inventory, snapshot_id="S" * length)
        label = f"{name} F3-10 the 64-character concern operation digest beside a snapshot id of {length} characters"
        report.equal(operation_errors(registry, family, wrapper), [], label + ": the typed record validates")
        stores = {"project": {}, "application": {}, "content": {digest: data}}
        store_operation(stores, wrapper, inventory)
        store_operation(together, wrapper, inventory)
        report.equal(joined(stores), "resolved", label + ": resolves through the concern action operation record")
        report.equal(operation_key(wrapper), "permission_snapshot_record.project_operation.v1:" + hexed(
            "SI1", full["s"], "concern", "concern_action", digest_id, "S" * length), label + ": the Storage key keeps every full id")
    report.equal(joined(together), "snapshot_ambiguous", f"{name} F3-10 one concern operation with two snapshots refuses rather than choosing")
    single = {"project": {}, "application": {}, "content": {digest: data}}
    first = operation_snapshot(row, full, digest, digest_id, inventory, snapshot_id="S" * 96)
    store_operation(single, first, inventory)
    for label, owner in (("an uppercase digest", digest_id.upper()), ("a 63-character digest", digest_id[:63]),
                         ("a 65-character digest", digest_id + "0"), ("a free-text owner id", "o" * 64)):
        report.equal(joined(single, dict(record, operation_digest=owner)), "owner_record_invalid", f"{name} F3-10 {label} refuses")
    swapped = copy.deepcopy(first)
    swapped["record"]["snapshot_id"] = "S" * 95
    forged = {"project": {operation_key(first): K.stored_bytes(swapped)}, "application": {}, "content": {digest: data}}
    report.equal(joined(forged), "key_mismatch", f"{name} F3-10 a record whose tuple differs from its key refuses")
    other = copy.deepcopy(first)
    other["record"].update(owner_namespace="files", owner_kind="admission_operation")
    moved = {"project": {operation_key(other): K.stored_bytes(other)}, "application": {}, "content": {digest: data}}
    report.equal(joined(moved), "snapshot_missing", f"{name} F3-10 the same digest under another owner's namespace and kind refuses")
    assign = next(item for item in declared["conditional_joins"] if item["action"] == "assign")
    report.equal(joined(single, owner_join_record(assign, digest_id, full, key, full["s"]), assign), "owner_join_mismatch",
                 f"{name} a concern assign operation record beside a resolve admission refuses")
    report.equal(joined(single, owner_join_record(assign, digest_id, full, key, full["s"])), "owner_record_invalid",
                 f"{name} a concern assign operation record offered through the resolve join refuses")
    afull, adata, adigest = evidence_object(inventory, row, "operation", join_vector(vectors[name]["operation.readable"], assign))
    assigned = {"project": {}, "application": {}, "content": {adigest: adata}}
    store_operation(assigned, operation_snapshot(row, afull, adigest, digest_id, inventory), inventory)
    report.equal(joined(assigned, owner_join_record(assign, digest_id, afull, K.key(afull)[2], afull["s"]), assign), "resolved",
                 f"{name} positive control: a concern assign operation record beside an assign admission resolves")
    report.equal(joined(assigned, record), "owner_join_mismatch", f"{name} a concern resolve operation record beside an assign admission refuses")
    check_snapshot_ref_range(report, root, inventory, registry, family, vectors, rows)


def check_snapshot_ref_range(report, root, inventory, registry, family, vectors, rows):
    name = "AS-EC-13"
    row, join = rows[name], inventory["operation_owners"][name]["join"]
    full, data, digest = evidence_object(inventory, row, "operation", vectors[name]["operation.readable"])
    key = K.key(full)[2]
    validator = join_validator(registry, join, "location")
    stores = {"project": {}, "application": {}, "content": {digest: data}}

    def joined(value, use_stores=stores):
        return route_outcome(lambda: recover_by_join(registry, family, inventory, use_stores, row, "operation.readable", full["s"], join,
                                                     owner_join_record(join, value, full, key, full["s"])))

    written = []
    for owner, length in ((owner_id(name), 64), (owner_id(name), 96), (owner_id(name), 256), ("o" * 256, 256)):
        wrapper = operation_snapshot(row, full, digest, owner, inventory, snapshot_id="S" * length)
        label = f"{name} F3-10 owner id of {len(owner)} and snapshot id of {length} characters"
        report.equal(operation_errors(registry, family, wrapper), [], label + ": the typed record validates")
        store_operation(stores, wrapper, inventory)
        written.append(wrapper)
        report.ok(validator.is_valid(snapshot_ref(wrapper)), label + f": the {len(snapshot_ref(wrapper))}-character ref is a valid permission_posture")
    for wrapper in written:
        label = f"{name} F3-10 owner id of {len(wrapper['record']['owner_operation_id'])} and snapshot id of {len(wrapper['record']['snapshot_id'])} characters"
        report.equal(joined(snapshot_ref(wrapper)), "resolved", label + ": resolves exactly one full tuple beside the other long ids")
    first = written[1]
    swapped = copy.deepcopy(first)
    swapped["record"]["snapshot_id"] = "S" * 95
    forged = {"project": {operation_key(first): K.stored_bytes(swapped)}, "application": {}, "content": {digest: data}}
    report.equal(joined(snapshot_ref(first), forged), "key_mismatch", f"{name} F3-10 a record whose tuple differs from its key refuses")
    other = copy.deepcopy(first)
    other["record"].update(owner_namespace="files", owner_kind="admission_operation")
    report.equal(joined(snapshot_ref(other)), "snapshot_missing", f"{name} F3-10 a commitment over another owner's namespace and kind refuses")
    report.equal(joined(SNAPSHOT_REF + "0" * 64), "snapshot_missing", f"{name} F3-10 an unknown commitment refuses")
    report.equal(joined(SNAPSHOT_REF + "A" * 64), "owner_join_invalid", f"{name} F3-10 a malformed commitment refuses")


ORIGINAL_SNAPSHOT_CLAUSE = ("Original permission_snapshot_record.v1:{project_id}:{snapshot_id} and all original-permission-snapshot/"
                            "cancellation/Goal source resources remain byte/hash exact.")
FROZEN_RESOURCES = "Plans/approval_scope_frozen_resources.json"


def frozen_snapshot_definition(root):
    frozen = load_json(root, FROZEN_RESOURCES)["resources"]
    texts = [(digest, item["text"]) for digest, item in frozen.items() if item["path"] == "Plans/shared_runtime_contracts.schema.json"]
    if len(texts) != 1 or K.H(texts[0][1].encode("utf-8")) != texts[0][0]:
        raise K.Refused("frozen_resource_unverified", "Plans/shared_runtime_contracts.schema.json")
    return json.loads(texts[0][1])["$defs"]["permission_snapshot_record"]


def snapshot_definition_drift(original, current):
    drift = sorted(name for name in set(original["properties"]) | set(current["properties"])
                   if original["properties"].get(name) != current["properties"].get(name))
    return drift + sorted("/" + name for name in set(original) | set(current) if name != "properties" and original.get(name) != current.get(name))


def project_snapshot(full, digest, wire, node_id="N1", attempt_id="A1", subject=None):
    snapshot = {"schema_id": "pm.storage_value.permission_snapshot_record.v1", "schema_version": "1.0.0", "project_id": full["s"],
                "snapshot_id": "PS-noded", "attempt_id": attempt_id, "node_id": node_id, "run_id": full.get("r"), "blocked_sequence": None,
                "captured_at_utc": "2026-11-04T12:00:00Z", "approval_scope_key": wire, "approval_target_ref": None,
                "requested_account_binding": None, "effective_account_binding": None, "account_switch_event_ref": None,
                "permission_decision_context": {"decision_context_ref": EVIDENCE_REF + digest, "mode_override": None,
                                                "preflight_snapshot_ref": None, "policy_source_ref": None},
                "actor_surface_context": {"actor_kind": "system", "execution_role": None, "surface_id": None, "surface_route": None,
                                          "project_id": None, "thread_id": None, "run_id": None},
                "runtime_identity_context": {"requested_platform": full.get("rp", "local"), "effective_platform": full.get("ep", "local"),
                                             "provider_family_id": None, "requested_runtime_identity": None, "effective_runtime_identity": None,
                                             "host_ref": None, "transport_host_ref": None, "upstream_provider_ref": None, "repo_id": None,
                                             "worktree_id": None},
                "resolved_permissions": {"filesystem.read": {"requested_permission_state": "allow", "effective_permission_state": "allow",
                                                             "downgrade_reason": None, "resolution": "allow", "source": "preset",
                                                             "effective_value": True}},
                "source_event_ref": "event:permission-snapshot-noded", "redaction_profile": "default",
                "integrity_sha256": digest, "integrity_ref": "integrity:permission-snapshot-noded"}
    slots = dict(EFFECT_SLOTS)
    for container, field, member in SNAPSHOT_DIMENSIONS:
        if field in slots:
            value = subject[slots[field]] if subject is not None else None
        else:
            value = full.get(member)
        (snapshot if container is None else snapshot[container])[field] = value
    for field, value in (("node_id", node_id), ("attempt_id", attempt_id)):
        if value is None:
            snapshot.pop(field)
    return resealed(snapshot)


def resealed(snapshot, **changes):
    changed = dict(snapshot, **changes)
    changed["integrity_sha256"] = snapshot_integrity(changed)
    return changed


def check_snapshot_custody(report, root, inventory, registry, family, vectors, rows):
    original = frozen_snapshot_definition(root)
    uri, pointer = SNAPSHOT_SCHEMAS["permission_snapshot_record.v1"]
    current = registry.resolver().lookup(uri + "#" + pointer).contents
    report.equal(snapshot_definition_drift(original, current), ["approval_scope_key"],
                 "permission_snapshot_record.v1 keeps its pre-change record shape apart from the shared approval_scope_key")
    report.ok({"node_id", "attempt_id"} <= set(current["required"]) and
              all(current["properties"][field] == {"$ref": "#/$defs/non_empty_string"} for field in ("node_id", "attempt_id")),
              "permission_snapshot_record.v1 still requires a non-empty node and attempt")
    row = rows["AS-EC-15"]
    vector = vectors["AS-EC-15"]["readable"]
    full, data, digest = evidence_object(inventory, row, "project", vector)
    report.ok(bool(full.get("n")), "AS-EC-15 node-bound admission carries a real node")
    report.ok(partition_matches(tier_partition(row, "readable"), full) and
              not partition_matches(tier_partition(row, "readable"), dict(full, n="")),
              "the node-bound Project partition refuses an admission with an empty node")
    report.equal(owner_errors(registry, uri, pointer, project_snapshot(full, digest, vector["wire"], node_id=full["n"])), [],
                 "a node-bound admission's permission_snapshot_record.v1 with its real node and attempt is valid")
    for label, node_id, attempt_id in (("an empty node", "", "A1"), ("no node", None, "A1"),
                                       ("an empty attempt", full["n"], ""), ("no attempt", full["n"], None)):
        report.ok(bool(owner_errors(registry, uri, pointer, project_snapshot(full, digest, vector["wire"], node_id, attempt_id))),
                  f"permission_snapshot_record.v1 with {label} fails")
    report.ok(ORIGINAL_SNAPSHOT_CLAUSE in " ".join(unit_text(root, STORAGE, "SP-353").split()),
              "SP-353 keeps the original permission_snapshot_record.v1 bytes and hashes exact")
    ofull, odata, odigest = evidence_object(inventory, row, "operation", vectors["AS-EC-15"]["operation.readable"])
    wrapper = operation_snapshot(row, ofull, odigest, "op-1", inventory)
    unscoped = copy.deepcopy(wrapper)
    unscoped["scope"] = workflow_scope("application")
    unscoped["record"]["scope"] = workflow_scope("application")
    report.ok(bool(operation_errors(registry, family, unscoped)), "a node-free Project snapshot with application scope fails")
    application = application_snapshot(ofull, odigest, "PSA-scope", "T-scope")
    report.equal(owner_errors(registry, *SNAPSHOT_SCHEMAS["permission_snapshot_record.application.v1"], application), [],
                 "the application snapshot keeps its own application scope")
    projected = copy.deepcopy(application)
    projected["scope"] = workflow_scope("project", ofull["s"])
    projected["record"]["scope"] = workflow_scope("project", ofull["s"])
    report.ok(bool(owner_errors(registry, *SNAPSHOT_SCHEMAS["permission_snapshot_record.application.v1"], projected)),
              "an application snapshot given Project scope fails")


def operation_triples(family):
    return sorted((alternative["properties"]["registration"]["const"], alternative["properties"]["owner_namespace"]["const"],
                   alternative["properties"]["owner_kind"]["const"])
                  for alternative in family["value_schema"]["properties"]["record"].get("oneOf", []))


def registered_triples(inventory):
    return sorted((name, owner["namespace"], owner["kind"]) for name, owner in inventory["operation_owners"].items())


def check_operation_typing(report, inventory, registry, family, vectors, rows):
    report.equal(sorted(inventory["operation_owners"]), ["AS-EC-%02d" % number for number in range(12, 34)],
                 "the 22 node-free registrations each declare their owner")
    report.equal(operation_triples(family), registered_triples(inventory),
                 "the node-free Project snapshot record admits exactly the 22 registered owner triples")
    untyped = copy.deepcopy(family)
    untyped["value_schema"]["properties"]["record"].pop("oneOf", None)
    report.ok(operation_triples(untyped) != registered_triples(inventory),
              "a node-free Project snapshot record without its owner triples is a generic map and fails")
    widened = copy.deepcopy(family)
    widened["value_schema"]["properties"]["record"].setdefault("oneOf", []).append(
        {"properties": {"registration": {"const": "AS-EC-35"}, "owner_namespace": {"const": "computer"},
                        "owner_kind": {"const": "permission_rule"}}})
    report.ok(operation_triples(widened) != registered_triples(inventory),
              "a node-free Project snapshot record admitting an unregistered owner fails")
    row = rows["AS-EC-15"]
    full, data, digest = evidence_object(inventory, row, "operation", vectors["AS-EC-15"]["operation.readable"])
    wrapper = operation_snapshot(row, full, digest, "op-1", inventory)
    report.equal(operation_errors(registry, family, wrapper), [], "AS-EC-15 own owner triple is admitted")
    own = inventory["operation_owners"]["AS-EC-15"]

    def other_value(field):
        return sorted({owner[field] for owner in inventory["operation_owners"].values()} - {own[field]})[0]
    for label, change in (
            ("the pending Computer registration", lambda record: record.update(registration="AS-EC-35")),
            ("another registration's namespace", lambda record: record.update(owner_namespace=other_value("namespace"))),
            ("another registration's id kind", lambda record: record.update(owner_kind=other_value("kind"))),
            ("an owner no registration declares", lambda record: record.update(owner_namespace="generic", owner_kind="any"))):
        changed = copy.deepcopy(wrapper)
        change(changed["record"])
        report.ok(bool(operation_errors(registry, family, changed)), f"a node-free Project snapshot naming {label} fails")


def rendered_key(family, wrapper):
    fields = dict(wrapper, **wrapper["record"])
    return re.sub(r"\{hex\((\w+)\)\}", lambda match: hexed(fields[match.group(1)]), family["key_shape"])


def check_operation_exact_keys(report, root, inventory, registry, family, vectors, rows):
    first, second = rows["AS-EC-15"], rows["AS-EC-16"]
    stores = {"project": {}, "application": {}, "content": {}}
    written = {}
    for row, owner in ((first, "op-1"), (second, "op-1"), (first, "op-2")):
        full, data, digest = evidence_object(inventory, row, "operation", vectors[row["id"]]["operation.readable"])
        wrapper = operation_snapshot(row, full, digest, owner, inventory, snapshot_id="PSO-shared")
        report.equal(rendered_key(family, wrapper), operation_key(wrapper),
                     f"{row['id']} {owner} snapshot key is the registered key shape")
        written[(row["id"], owner)] = (store_operation(stores, wrapper, inventory), (full, K.key(full)[2]))
        stores["content"][digest] = data
    project = json.loads(stores["project"][written[("AS-EC-15", "op-1")][0]])["project_id"]
    report.equal(len({key for key, _ in written.values()}), 3,
                 "one snapshot id under two owners and two operation ids writes three distinct snapshots")
    for (name, owner), (key, result) in written.items():
        report.equal(recover_operation(registry, family, inventory, stores, rows[name], "operation.readable", project, owner, "PSO-shared"),
                     result, f"{name} {owner} recovers its own snapshot by its exact key")
        report.equal(json.loads(stores["project"][key])["record"]["owner_operation_id"], owner,
                     f"{name} {owner} exact key holds that operation's snapshot")
    report.equal(route_outcome(lambda: recover_operation(registry, family, inventory, stores, first, "operation.readable", project,
                                                         None, "PSO-shared")), "snapshot_ambiguous",
                 "AS-EC-15 lookup by the shared snapshot id alone refuses as ambiguous")
    removed = {"project": {k: v for k, v in stores["project"].items() if k != written[("AS-EC-15", "op-1")][0]},
               "application": {}, "content": stores["content"]}
    report.equal(route_outcome(lambda: recover_operation(registry, family, inventory, removed, first, "operation.readable", project,
                                                         "op-1", "PSO-shared")), "snapshot_missing",
                 "AS-EC-15 op-1 never falls back to op-2's snapshot with the same snapshot id")
    report.equal(recover_operation(registry, family, inventory, removed, first, "operation.readable", project, "op-2", "PSO-shared"),
                 written[("AS-EC-15", "op-2")][1], "AS-EC-15 op-2 still recovers after op-1 is gone")
    swapped = {"project": dict(stores["project"]), "application": {}, "content": stores["content"]}
    swapped["project"][written[("AS-EC-15", "op-1")][0]] = stores["project"][written[("AS-EC-15", "op-2")][0]]
    report.equal(route_outcome(lambda: recover_operation(registry, family, inventory, swapped, first, "operation.readable", project,
                                                         "op-1", "PSO-shared")), "key_mismatch",
                 "a snapshot stored under another operation's key refuses")
    persisted = json.dumps({name: {key: value.hex() for key, value in store.items()} for name, store in stores.items()}, sort_keys=True)
    reopened = {name: {key: bytes.fromhex(value) for key, value in store.items()} for name, store in json.loads(persisted).items()}
    fresh_registry = plan_schema_registry(root)
    fresh_family = family_value_schema(root, OPERATION_FAMILY)
    for (name, owner), (key, result) in written.items():
        report.equal(operation_key(json.loads(reopened["project"][key])), key, f"{name} {owner} key recomputes after restart")
        report.equal(recover_operation(fresh_registry, fresh_family, inventory, reopened, rows[name], "operation.readable", project, owner,
                                       "PSO-shared"), result, f"{name} {owner} recovers the same snapshot after restart")


def reordered_activation(inventory, name, order):
    log = [event for event in inventory["activation_log"] if event[1] != name]
    return log + [[step, name] for step in order]


def check_operation_activation(report, inventory, registry, family, vectors, rows):
    row = rows["AS-EC-15"]
    full, data, digest = evidence_object(inventory, row, "operation", vectors["AS-EC-15"]["operation.readable"])
    wrapper = operation_snapshot(row, full, digest, "op-1", inventory)
    report.ok(registration_active(inventory, "AS-EC-15"), "AS-EC-15 is enabled after companion, Storage binding and producer")
    report.ok(not registration_active(inventory, "AS-EC-35"), "the pending Computer registration is not active")
    stored = {"project": {}, "application": {}, "content": {digest: data}}
    key = store_operation(stored, wrapper, inventory)

    def variant(change):
        changed = copy.deepcopy(inventory)
        change(changed)
        return changed
    variants = (
        ("pending physical registration", variant(lambda inv: [r for r in inv["registrations"] if r["id"] == "AS-EC-15"][0].update(
            status="pending_physical_registration"))),
        ("no Storage binding", variant(lambda inv: inv.update(activation_log=reordered_activation(inv, "AS-EC-15",
                                                                                                  ["companion", "producer"])))),
        ("producer before Storage binding", variant(lambda inv: inv.update(activation_log=reordered_activation(
            inv, "AS-EC-15", ["companion", "producer", "storage_binding"])))),
        ("Storage binding before companion", variant(lambda inv: inv.update(activation_log=reordered_activation(
            inv, "AS-EC-15", ["storage_binding", "companion", "producer"])))),
    )
    for label, changed in variants:
        empty = {"project": {}, "application": {}, "content": {digest: data}}
        report.equal(route_outcome(lambda: store_operation(empty, wrapper, changed)), "registration_inactive",
                     f"AS-EC-15 with {label} refuses to write a node-free snapshot")
        report.equal(empty["project"], {}, f"AS-EC-15 with {label} writes nothing")
        report.equal(route_outcome(lambda: recover_operation(registry, family, changed, stored, row, "operation.readable", full["s"],
                                                             "op-1", wrapper["record"]["snapshot_id"])), "registration_inactive",
                     f"AS-EC-15 with {label} refuses to recover a node-free snapshot")
    report.ok(key in stored["project"], "AS-EC-15 enabled registration writes its node-free snapshot")


def check_project_operation_routes(report, fx, root, registry):
    inventory = fx["evidence_companions"]
    vectors = fx["companion_vectors"]
    family = family_value_schema(root, OPERATION_FAMILY)
    record_schema = family["value_schema"]["properties"]["record"]
    report.ok("node_id" not in record_schema["properties"] and record_schema["additionalProperties"] is False,
              "the node-free Project snapshot record has no node field and admits none")
    operation_rows = [row for row in inventory["registrations"] if any(p["scope"] == "operation" and
                                                                      p["snapshot"] == OPERATION_SNAPSHOT for p in row["partitions"])]
    report.equal(sorted(row["id"] for row in operation_rows), ["AS-EC-%02d" % number for number in range(12, 34)],
                 "every node-free new-operation Project row registers the node-free snapshot path")
    rows = {row["id"]: row for row in inventory["registrations"]}
    check_operation_family(report, root, inventory, registry, family)
    check_operation_collisions(report, inventory, registry, family, vectors, rows)
    check_operation_joins(report, inventory, registry, family, vectors, rows)
    check_concern_join_range(report, root, inventory, registry, family, vectors, rows)
    check_snapshot_custody(report, root, inventory, registry, family, vectors, rows)
    check_operation_typing(report, inventory, registry, family, vectors, rows)
    check_operation_exact_keys(report, root, inventory, registry, family, vectors, rows)
    check_operation_activation(report, inventory, registry, family, vectors, rows)
    for row in operation_rows:
        name = row["id"]
        report.equal([p.get("requires") for p in row["partitions"] if p["snapshot"] == "permission_snapshot_record.v1"], [["n"]],
                     f"{name} node-bound Project partition requires n")
        for tier in ("operation.readable", "operation.overflow"):
            vector = vectors[name][tier]
            full, data, digest = evidence_object(inventory, row, "operation", vector)
            owner = owner_id(name)
            wrapper = operation_snapshot(row, full, digest, owner, inventory)
            report.equal(operation_errors(registry, family, wrapper), [],
                         f"{name} {tier} node-free snapshot is a valid {OPERATION_SNAPSHOT} record")
            stores = {"project": {operation_key(wrapper): K.stored_bytes(wrapper)}, "application": {}, "content": {digest: data}}
            report.ok("n" not in full, f"{name} {tier} admission carries no node")
            report.equal(recover_operation(registry, family, inventory, stores, row, tier, full["s"], owner),
                         (full, K.key(full)[2]), f"{name} {tier} node-free admission stores and recovers through its snapshot")
            project_tier = tier.replace("operation.", "" if row["partitions"][0]["scope"] == "project" else "project.")
            joins = recovered_joins(name, project_tier, "project", "permission_snapshot_record.v1",
                                    *evidence_object(inventory, row, "project", vector)[1:], K.key(full)[2])
            report.refused(lambda: resolve_companion(inventory, joins, row, project_tier), "partition_mismatch",
                           f"{name} {tier} node-free admission through the node-bound snapshot partition refuses")
            noded = dict(vector, record=dict(vector["record"], n="N1"))
            nfull, ndata, ndigest = evidence_object(inventory, row, "operation", noded)
            report.refused(lambda: resolve_companion(inventory, recovered_joins(name, tier, "operation", OPERATION_SNAPSHOT,
                                                                                ndata, ndigest, K.key(nfull)[2]), row, tier),
                           "partition_mismatch", f"{name} {tier} an admission carrying a node refuses the node-free partition")

            def changed(change):
                altered = copy.deepcopy(wrapper)
                change(altered)
                return {"project": {operation_key(altered): K.stored_bytes(altered)}, "application": {}, "content": {digest: data}}
            other = "AS-EC-12" if name != "AS-EC-12" else "AS-EC-13"
            typed_other = copy.deepcopy(wrapper)
            typed_other["record"].update(registration=other, owner_namespace=inventory["operation_owners"][other]["namespace"],
                                         owner_kind=inventory["operation_owners"][other]["kind"])
            cases = (
                ("another registration outside its typed owner triple", changed(lambda w: w["record"].update(registration=other)),
                 owner, "snapshot_invalid"),
                ("another registration's typed record under this owner's key",
                 {"project": {operation_key(wrapper): K.stored_bytes(typed_other)}, "application": {}, "content": {digest: data}},
                 owner, "key_mismatch"),
                ("a record scoped to another Project", changed(lambda w: w["record"].update(scope=workflow_scope("project", "P-other"))),
                 owner, "registration_mismatch"),
                ("an added node field", changed(lambda w: w["record"].update(node_id="N1")), owner, "snapshot_invalid"),
                ("no evidence entry", changed(lambda w: w["record"].update(source_revisions=[])), owner, "snapshot_invalid"),
                ("an absent evidence object", changed(lambda w: w["record"]["source_revisions"][0].update(
                    source_sha256="0" * 64, source_ref=EVIDENCE_REF + "0" * 64)), owner, "evidence_missing"),
                ("another run", changed(lambda w: w["record"].update(run_id="R9")), owner, "owner_join_mismatch"),
                ("another owner id", stores, owner_id("other"), "snapshot_missing"),
                ("another owner namespace", changed(lambda w: w["record"].update(owner_namespace="other.owner")), owner, "snapshot_missing"),
            )
            for label, moved, owner_value, code in cases:
                report.equal(route_outcome(lambda: recover_operation(registry, family, inventory, moved, row, tier, full["s"], owner_value)),
                             code, f"{name} {tier} {label} refuses")


def check_owner_realms(report, root, inventory, registry, vectors, rows):
    report.ok("unresolved_owner_refs" not in inventory, "H8 no owner reference is answered by an empty stand-in schema")
    for name, declared in sorted(inventory["operation_owners"].items()):
        for join in registered_joins(declared):
            label = f"H8 {name} {join_field_name(join)}" + (" (" + join["when"] + ")" if "when" in join else "")
            for part in ("record", "location"):
                target = join_target(registry, join, part)
                report.ok(target is not None, f"{label} the owner {part} is served by its owner realm")
                report.equal(ref_failures(*target) if target else ["unserved"], [], f"{label} every reference reachable from the owner {part} resolves")
    report.equal(sorted(name for name, declared in inventory["operation_owners"].items() for join in registered_joins(declared) if "realm" in join),
                 ["AS-EC-14", "AS-EC-14", "AS-EC-17"], "H8 the DispatchInvocation, FileSafe binding and preflight joins read their owner realms")
    report.equal(ref_failures(registry, "https://puppetmaster.local/Plans/not_written.schema.json#/$defs/Missing"),
                 ["https://puppetmaster.local/Plans/not_written.schema.json#/$defs/Missing"], "H8 a reference to an unwritten schema is reported")
    realms = sorted({json.dumps(join["realm"], sort_keys=True) for declared in inventory["operation_owners"].values()
                     for join in registered_joins(declared) if "realm" in join})
    for realm in realms:
        unserved = "https://puppetmaster.local/Plans/not_in_realm.schema.json"
        report.equal(ref_failures(realm_registry(root, json.loads(realm))[0], unserved), [unserved],
                     "H8 owner realm " + json.loads(realm)["name"] + " reports a whole document it does not serve rather than answering it")
    manifest = "Plans/workflow_activation_schema_resources.json"
    entry = load_json(root, manifest)["realms"]["current_operational_source"]
    custody = "Plans/workflow_activation_contracts/schemas/source-control-receipt-custody.v1.schema.json"
    report.ok(custody in realm_documents(root, entry)[1], "H8 the preflight owner schema is served at its pinned SHA")
    drifted = dict(entry, whole_documents=[dict(item, sha256="0" * 64) if item["path"] == custody else item for item in entry["whole_documents"]])
    report.ok(custody not in realm_documents(root, drifted)[1], "H8 an owner schema whose bytes differ from the pinned SHA is not served")
    family = family_value_schema(root, OPERATION_FAMILY)
    row = rows["AS-EC-17"]
    moved = copy.deepcopy(inventory)
    join = moved["operation_owners"]["AS-EC-17"]["join"]
    join["realm"] = {"manifest": "Plans/executor_cancellation_schema_resources.json", "name": "filesafe_injective_owner"}
    full, data, digest = evidence_object(moved, row, "operation", vectors["AS-EC-17"]["operation.readable"])
    wrapper, stores = stored_operation(moved, row, full, digest, data, owner_id("AS-EC-17"))
    record = owner_join_record(join, owner_id("AS-EC-17"), full, K.key(full)[2], full["s"])
    report.equal(route_outcome(lambda: recover_by_join(registry, family, moved, stores, row, "operation.readable", full["s"], join, record)),
                 "owner_realm_unserved", "H8 a preflight join pointed at a realm that does not serve its owner schema refuses")
    for part in ("record", "location"):
        unserved = copy.deepcopy(inventory)
        join = unserved["operation_owners"]["AS-EC-17"]["join"]
        join[part] = "Plans/not_in_realm.schema.json#/$defs/Missing"
        full, data, digest = evidence_object(unserved, row, "operation", vectors["AS-EC-17"]["operation.readable"])
        wrapper, stores = stored_operation(unserved, row, full, digest, data, owner_id("AS-EC-17"))
        record = owner_join_record(inventory["operation_owners"]["AS-EC-17"]["join"], owner_id("AS-EC-17"), full, K.key(full)[2], full["s"])
        report.equal(route_outcome(lambda: recover_by_join(registry, family, unserved, stores, row, "operation.readable", full["s"], join, record)),
                     "owner_realm_unserved", f"H8 a preflight join whose owner {part} alone its realm does not serve refuses")
    for name, declared in sorted(inventory["operation_owners"].items()):
        joins = [join for join in registered_joins(declared) if "target" in join]
        for join in joins:
            for admitted in joins:
                vector = join_vector(vectors[name]["operation.readable"], admitted)
                full, data, digest = evidence_object(inventory, rows[name], "operation", vector)
                _, stores = stored_operation(inventory, rows[name], full, digest, data, owner_id(name))
                record = owner_join_record(join, owner_id(name), full, K.key(full)[2], full["s"])
                outcome = route_outcome(lambda: recover_by_join(registry, family, inventory, stores, rows[name], "operation.readable", full["s"],
                                                                join, record))
                label = f"H9 {name} the {join_field_name(join)} join" + (" (" + join["when"] + ")" if "when" in join else "")
                if admitted is join:
                    report.equal(outcome, "resolved", label + " resolves the admission its target pattern selects")
                else:
                    report.equal(outcome, "owner_join_mismatch", label + " refuses an admission whose target its pattern does not match")


def check_project_scope_binding(report, fx, root, registry):
    inventory = fx["evidence_companions"]
    rows = {row["id"]: row for row in inventory["registrations"]}
    vectors = fx["companion_vectors"]
    family = family_value_schema(root, OPERATION_FAMILY)
    report.equal(scope_partition("project", "P"), "project~UA", "F3-4 Project P partitions as project~UA (CV:57890, SP:484)")
    report.equal(scope_partition("project", "Ünï/P+"), "project~" + base64.urlsafe_b64encode("Ünï/P+".encode("utf-8")).decode().rstrip("="),
                 "F3-4 a non-ASCII Project partitions by UTF-8 base64url without padding")
    report.equal(workflow_scope("project", "P")["scope_partition"], "project~UA", "F3-4 the Project workflow scope carries the canonical partition")
    report.equal(scope_partition("application"), "app", "F3-4 application scope partitions as app")

    def scoped(wrapper, outer=None, both=None, **fields):
        out = copy.deepcopy(wrapper)
        if outer is not None:
            out["scope"] = outer
        if both is not None:
            out["scope"], out["record"]["scope"] = copy.deepcopy(both), copy.deepcopy(both)
        out.update(fields)
        return out

    other = workflow_scope("project", "P-other")
    raw = dict(workflow_scope("project", "P"), scope_partition="project~P")
    server = dict(workflow_scope("project", "P"), server_id="S2")
    for name in ("AS-EC-15",):
        row = rows[name]
        for tier in ("operation.readable", "operation.overflow"):
            vector = vectors[name][tier]
            full, data, digest = evidence_object(inventory, row, "operation", vector)
            owner = owner_id(name)
            wrapper = operation_snapshot(row, full, digest, owner, inventory)
            good = {"project": {}, "application": {}, "content": {digest: data}}
            store_operation(good, wrapper, inventory)
            report.equal(recover_operation(registry, family, inventory, good, row, tier, "P", owner), (full, K.key(full)[2]),
                         f"{name} {tier} F3-4 positive control: canonical scopes store and recover")
            for label, changed, code in (
                    ("outer wrapper scope moved to another Project only", scoped(wrapper, outer=other), "scope_mismatch"),
                    ("both scopes on another Project under P's key", scoped(wrapper, both=other), "scope_mismatch"),
                    ("both scopes with the raw project~P partition", scoped(wrapper, both=raw), "partition_mismatch"),
                    ("both scopes on another Server", scoped(wrapper, both=server), "server_mismatch")):
                report.refused(lambda changed=changed: store_operation({"project": {}, "application": {}, "content": {}}, changed, inventory),
                               code, f"{name} {tier} F3-4 {label} refused at write")
                forced = {"project": {operation_key(changed): K.stored_bytes(changed)}, "application": {}, "content": {digest: data}}
                outcome = route_outcome(lambda: recover_operation(registry, family, inventory, forced, row, tier, "P", owner))
                expected = "registration_mismatch" if label.startswith("both scopes on another Project") else code
                report.equal(outcome, expected, f"{name} {tier} F3-4 {label} refused at recovery")
            elsewhere = dict(good, selected={"storage_instance_id": "SI1", "server_id": "S2"})
            report.equal(route_outcome(lambda: recover_operation(registry, family, inventory, elsewhere, row, tier, "P", owner)),
                         "server_mismatch", f"{name} {tier} F3-4 a record read from a store of another Server refused")
    chat = rows["AS-EC-09"]
    for tier in ("operation.readable", "operation.overflow"):
        full, data, digest = evidence_object(inventory, chat, "operation", vectors["AS-EC-09"][tier])
        wrapper = chat_ask_record(full, digest)
        for label, changed, code in (
                ("outer wrapper scope moved to another Project only", scoped(wrapper, outer=other), "scope_mismatch"),
                ("both scopes with the raw project~P partition", scoped(wrapper, both=raw), "partition_mismatch"),
                ("both scopes on another Server", scoped(wrapper, both=server), "server_mismatch")):
            report.refused(lambda changed=changed: store_chat_ask({"project": {}, "application": {}, "content": {}}, changed),
                           code, f"AS-EC-09 {tier} F3-4 {label} refused at write")
            key = "chat_tool_approval.project.v1:" + hexed("SI1", "P", changed["record"]["thread_id"], changed["record"]["request_id"])
            forced = {"project": {key: K.stored_bytes(changed)}, "application": {}, "content": {digest: data}}
            report.equal(route_outcome(lambda: recover_chat_ask(registry, inventory, forced, chat, tier, key)), code,
                         f"AS-EC-09 {tier} F3-4 {label} refused at recovery")


def stored_request_world(stores, physical):
    owner = s2_original_owner()
    return dict(copy.deepcopy(stores["custody"][physical]), family=owner.REQUESTED, scope="project", variant="base",
                publication=json.loads(stores["project"][physical]))


def placed_chat_ask(report, stores, changed, label):
    key = chat_ask_key(changed)
    if key not in stores["project"]:
        return store_chat_ask(stores, changed)
    report.refused(lambda: store_chat_ask(copy.deepcopy(stores), changed), "record_immutable",
                   f"H15 {label}: the writer refuses a different record under the occupied request key")
    stores["project"][key] = K.stored_bytes(changed)
    return key


def check_chat_request_binding(report, registry, inventory, chat, tier, stores, wrapper, key, full, subject, root):
    owner = s2_original_owner()
    label = f"AS-EC-09 {tier} F3-5"
    physical = [n for n in stores["project"] if n.startswith(REQUEST_JOURNAL)][0]
    world = stored_request_world(stores, physical)
    payload = owner.logical_of(world)["payload"]
    report.equal(owner_errors(registry, REQUEST_SCHEMA, "/$defs/ChatToolApprovalRequest", payload), [],
                 label + " the request original is a valid pm.chat_tool_approval_request.v1 payload")
    report.equal(recover_chat_ask(registry, inventory, copy.deepcopy(stores), chat, tier, key), (full, K.key(full)[2]),
                 label + " positive control: the unchanged original still resolves")
    target = "/work/repo/docs/other.md"
    for name, change, code in (
            ("changed request ID only", lambda r: r.update(request_id="Q2"), "request_original_missing"),
            ("changed permission snapshot ref only", lambda r: r.update(permission_snapshot_ref="permission-snapshot-Q9"),
             "request_original_mismatch"),
            ("changed target ref with its recomputed hash", lambda r: r.update(target_ref=target, target_sha256=K.H(target.encode("utf-8"))),
             "request_original_mismatch"),
            ("changed task Stop epoch only", lambda r: r.update(task_stop_epoch=3), "request_original_mismatch")):
        changed = copy.deepcopy(wrapper)
        change(changed["record"])
        moved = copy.deepcopy(stores)
        moved_key = placed_chat_ask(report, moved, changed, f"{label} {name}")
        report.equal(route_outcome(lambda: recover_chat_ask(registry, inventory, moved, chat, tier, moved_key)), code,
                     f"{label} {name}, placed under its request key, refuses")
    consistent = copy.deepcopy(wrapper)
    consistent["record"].update(target_ref=target, target_sha256=K.H(target.encode("utf-8")))
    rewritten = copy.deepcopy(stores)
    report.refused(lambda: commit_chat_ask(copy.deepcopy(rewritten), consistent, full, subject), "record_immutable",
                   f"H15 {label} committing another target under the occupied request key refuses at the writer")
    rewritten["project"].pop(key)
    rewritten_key = commit_chat_ask(rewritten, consistent, full, subject)
    report.equal(route_outcome(lambda: recover_chat_ask(registry, inventory, rewritten, chat, tier, rewritten_key)), "target_mismatch",
                 label + " a target that differs from the admitted subject refuses even with a matching original")
    snapshot_sha = payload["context"]["permission_evidence"]["source_sha256"]
    missing = copy.deepcopy(stores)
    missing["content"].pop(snapshot_sha)
    report.equal(route_outcome(lambda: recover_chat_ask(registry, inventory, missing, chat, tier, key)), "snapshot_unresolved",
                 label + " a permission snapshot ref whose evidence object is absent refuses")
    altered = copy.deepcopy(stores)
    altered["content"][snapshot_sha] = altered["content"][snapshot_sha] + b" "
    report.equal(route_outcome(lambda: recover_chat_ask(registry, inventory, altered, chat, tier, key)), "snapshot_unresolved",
                 label + " permission snapshot bytes that do not hash to the evidence ref refuse")
    unjournaled = copy.deepcopy(stores)
    for name in [n for n in unjournaled["project"] if n.startswith(REQUEST_JOURNAL)]:
        unjournaled["project"].pop(name)
    report.equal(route_outcome(lambda: recover_chat_ask(registry, inventory, unjournaled, chat, tier, key)), "request_original_missing",
                 label + " a record with no request original refuses")
    report.ok("Q1" not in K.key(full)[2] and "request_id" not in json.dumps(full), label + " the request ID stays out of the key")
    check_settled_request_original(report, registry, inventory, chat, tier, stores, wrapper, key, full, subject, root)


def check_settled_request_original(report, registry, inventory, chat, tier, stores, wrapper, key, full, subject, root):
    owner = s2_original_owner()
    label = f"AS-EC-09 {tier} R-4"
    family = next(row for row in load_json(root, "Plans/storage_value_registry.json")["families"]
                  if row["family_id"] == "ea_s2_approval_chat_tool_requested_publication")
    closed = Draft202012Validator(family["value_schema"], registry=owner.REGISTRY)

    def base():
        fresh = {"project": {}, "application": {}, "content": {k: v for k, v in stores["content"].items()}}
        store_chat_ask(fresh, wrapper)
        return fresh

    def outcome(probe):
        return route_outcome(lambda: recover_chat_ask(registry, inventory, probe, chat, tier, key))

    for representation in ("inline", "external"):
        probe = base()
        physical = commit_request_original(probe, wrapper, full, subject, external=representation == "external")
        world = stored_request_world(probe, physical)
        journal = world["publication"]
        report.equal(sorted(error.message for error in closed.iter_errors(journal)), [],
                     f"{label} positive control: the {representation} settled journal validates its closed Storage schema")
        report.equal(owner.verify_publication(world), None,
                     f"{label} positive control: the {representation} settled original passes the SP-2301 verifier with its custody")
        report.equal(owner.logical_of(world)["payload"]["approval_id"], wrapper["record"]["request_id"],
                     f"{label} positive control: the {representation} original resolves its logical event")
        report.equal(recover_chat_ask(registry, inventory, probe, chat, tier, key), (full, K.key(full)[2]),
                     f"{label} positive control: the {representation} settled original resolves the ask")
        for name, edit in (("a top-level payload added", lambda value: value.update(payload=owner.logical_of(world)["payload"])),
                           ("source_receipt_ref removed", lambda value: value.pop("source_receipt_ref")),
                           ("prepared_event removed", lambda value: value.pop("prepared_event")),
                           ("first_append_receipt removed", lambda value: value.pop("first_append_receipt")),
                           ("full_value_commitment removed", lambda value: value.pop("full_value_commitment"))):
            broken = copy.deepcopy(probe)
            value = json.loads(broken["project"][physical])
            edit(value)
            broken["project"][physical] = K.stored_bytes(value)
            report.ok(bool(list(closed.iter_errors(value))), f"{label} the recheck's {representation} journal with {name} breaks the closed schema")
            report.equal(outcome(broken), "request_original_invalid", f"{label} a {representation} journal with {name} refuses")
        for state in ("prepared", "appended"):
            unsettled = base()
            commit_request_original(unsettled, wrapper, full, subject, external=representation == "external", state=state)
            report.equal(outcome(unsettled), "request_original_unsettled", f"{label} the recheck's {representation} journal in state {state} refuses")
        custody = (("its custody record absent", lambda c: c.clear(), "request_original_unbound"),
                   ("its Storage receipt absent", lambda c: c["storage"]["receipts"].clear(), "request_original_invalid"),
                   ("its full-value commitment absent", lambda c: c["storage"]["commitments"].clear(), "request_original_invalid"),
                   ("another source record", lambda c: c["source"].update(source_record_ref=c["source"]["source_record_ref"] + "0"),
                    "request_original_invalid"),
                   ("writer admission withdrawn", lambda c: c["admission"].update(writer_enabled=False), "request_original_invalid"))
        if representation == "external":
            custody += (("its external body pack absent", lambda c: c["storage"]["packs"].clear(), "request_original_invalid"),
                        ("its external body bytes changed",
                         lambda c: [pack.update(bytes=pack["bytes"] + b"\x00") for pack in c["storage"]["packs"].values()],
                         "request_original_invalid"))
        for name, edit, code in custody:
            broken = copy.deepcopy(probe)
            if name == "its custody record absent":
                broken["custody"].pop(physical)
            else:
                edit(broken["custody"][physical])
            report.equal(outcome(broken), code, f"{label} a {representation} original with {name} refuses")
        for name, edit in (("the receipt sequence changed", lambda value: value["first_append_receipt"].update(sequence_id=42)),
                           ("the commitment digest zeroed", lambda value: value["full_value_commitment"].update(sha256="0" * 64))):
            broken = copy.deepcopy(probe)
            value = json.loads(broken["project"][physical])
            edit(value)
            broken["project"][physical] = K.stored_bytes(value)
            report.equal(outcome(broken), "request_original_invalid", f"{label} a {representation} journal with {name} refuses")
    target = "/work/repo/docs/other.md"
    for field, change, code in (
            ("run_id", {"run_id": "R2"}, "request_original_mismatch"),
            ("tool_id", {"tool_id": "edit"}, "request_original_mismatch"),
            ("target_ref, its hash kept", {"target_ref": target}, "request_original_mismatch"),
            ("target_ref with its recomputed hash", {"target_ref": target, "target_sha256": K.H(target.encode("utf-8"))}, "request_original_mismatch"),
            ("target_sha256", {"target_sha256": "0" * 64}, "request_original_mismatch"),
            ("permission_snapshot_ref", {"permission_snapshot_ref": "permission-snapshot-Q9"}, "request_original_mismatch"),
            ("scope_stop_epoch", {"scope_stop_epoch": 7}, "request_original_mismatch"),
            ("task_stop_epoch", {"task_stop_epoch": 9}, "request_original_mismatch"),
            ("request_source_ref", {"request_source_ref": EVIDENCE_REF + "1" * 64}, "request_original_mismatch"),
            ("thread_id", {"thread_id": "T9"}, "request_original_missing"),
            ("request_id", {"request_id": "Q2"}, "request_original_missing")):
        other = copy.deepcopy(wrapper)
        other["record"].update(change)
        probe = base()
        commit_request_original(probe, other, full, subject)
        report.equal(outcome(probe), code, f"{label} a verified settled original whose record differs only in {field} refuses")
    other = copy.deepcopy(wrapper)
    other["storage_instance_id"] = "SI2"
    probe = base()
    commit_request_original(probe, other, full, subject)
    report.equal(outcome(probe), "request_original_missing", f"{label} a verified settled original in another Storage instance refuses")
    for field, value in (("request_source_ref", EVIDENCE_REF + "1" * 64), ("target_ref", target)):
        probe = base()
        physical = commit_request_original(probe, wrapper, full, subject)
        probe["custody"][physical]["source"]["facts"]["record"][field] = value
        report.equal(outcome(probe), "request_original_invalid",
                     f"{label} an original whose source record alone differs from its event in {field} fails the SP-2301 verifier")
    roots = admitted_request_context(full, subject)["roots"]
    report.equal(len(roots), len(subject[7][2]), label + " the request context carries every admitted root")
    for field, context, code in (
            ("execution_host_id", {"execution_host_id": "H2"}, "request_context_mismatch"),
            ("execution_environment_id", {"execution_environment_id": "E2"}, "request_context_mismatch"),
            ("roots, the recheck's zero roots", {"roots": []}, "request_context_mismatch"),
            ("one root digest", {"roots": [dict(roots[0], root_sha256="0" * 64)]}, "request_context_mismatch"),
            ("one root grant", {"roots": [dict(roots[0], grant_ref="g-other")]}, "request_context_mismatch"),
            ("an added root", {"roots": roots + [dict(roots[0], root_ref="q")]}, "request_context_mismatch"),
            ("actor_ref", {"actor_ref": "agent:B"}, "request_context_mismatch")):
        probe = base()
        commit_request_original(probe, wrapper, full, subject, context=context)
        report.equal(outcome(probe), code, f"{label} a verified settled original whose context differs only in {field} refuses")
    for representation in ("inline", "external"):
        shipped = owner.build_world(owner.REQUESTED, "project", external=representation == "external")
        report.equal(owner.verify_publication(shipped), None, f"{label} the recheck's build_world {representation} original verifies")
        record = shipped["source"]["facts"]["record"]
        project = shipped["source"]["project_id"]
        foreign = {"schema_id": "pm.storage_value.chat_tool_approval.project.v1", "schema_version": "1.0.0",
                   "storage_instance_id": shipped["publication"]["storage_instance_id"], "project_id": project,
                   "scope": copy.deepcopy(record["scope"]), "record": copy.deepcopy(record)}
        probe = {"project": {shipped["publication"]["physical_key"]: K.stored_bytes(shipped["publication"])},
                 "custody": {shipped["publication"]["physical_key"]: {name: shipped[name] for name in ("admission", "source", "storage")}},
                 "content": {}}
        report.equal(request_original_failure(registry, probe, foreign, shipped["source"]["source_record_ref"], full, subject),
                     "request_context_mismatch",
                     f"{label} the recheck's build_world {representation} original is read without KeyError and refused at the owner context")


ROUND_TWO_UNIT_WIRES = {
    "application.readable": ("v.1:k.application:r.R1:ak.assistant__agent:a.A:n.N1:ro.node__worker:rb.none:f.unit.dispatch:"
                             "sh.293b22b04f9087db88284c4e3380907dcf29b3db5c22efe679dda56c74a5faf8"),
    "application.overflow": "v.1:k.application:rh.49f01eab3a01d7c1af090786e1cb3662d3d7b9bc9d44bea74eb29ae7570d0791"}


def round_two_unit_vector(vector):
    shipped = copy.deepcopy(vector)
    for codes, proof in ((("l", "pk", "sm"), "l pk sm n ro"), (("h", "e"), "sv ck c h e")):
        for code in codes:
            shipped["record"].pop(code)
            shipped["inapplicable"][code] = proof
    shipped["subject"][4] = ["executor.unit", "unit:U1"]
    shipped["subject"][6] = None
    shipped["subject"][8] = ["unit.dispatch", ["fields", "executor.unit", "unit.dispatch",
                                               [["role", ["s", "node_worker"]], ["target", ["s", "unit:U1"]]]]]
    shipped["subject_inapplicable"] = ["repo_id", "worktree_id", "root_frame"]
    return shipped


def check_unit_applicability(report, fx, root, registry, unit, tier, vector):
    inventory = fx["evidence_companions"]
    label = f"AS-EC-10 {tier} F3-6"
    capture = load_json(root, "Plans/executor_event_semantic_fixtures.json")["families"]["node.started"]["baseline"]["capture"][
        "dependencies"]["execution_unit_context_ref-001"]["body"]
    full, data, digest = evidence_object(inventory, unit, "application", vector)
    key = K.key(full)[2]
    context = executor_context(root, full, key, "PSA1")
    snapshot = application_snapshot(full, digest, "PSA1", "T-admitting")
    report.equal([full.get("l"), full.get("pk"), full.get("sm"), vector["subject"][6], vector["subject"][4][1]],
                 [capture["lane_id"], capture["package_id"], capture["seam_id"], capture["worktree_id"], "unit:" + capture["execution_unit_id"]],
                 label + " the key binds the capture's lane, package, seam, worktree and unit")
    report.equal([full.get("h"), full.get("e")], [snapshot["record"]["execution_host_id"], snapshot["record"]["execution_environment_id"]],
                 label + " the key binds the selecting snapshot's execution Host and Environment")

    admission = unit_admission(root, full)
    report.equal([admission[field] for field in UNIT_ADMISSION_JOIN], [context[field] for field in UNIT_ADMISSION_JOIN],
                 label + " the node.started admission names the capture's unit, run, node and attempt")

    def outcome(changed_context, changed_snapshot=snapshot, use_data=data, use_digest=digest, use_admission=None):
        stores = {"project": {}, "application": {}, "content": {use_digest: use_data}}
        store_executor_unit(stores, changed_context, changed_snapshot)
        return route_outcome(lambda: recover_executor_unit(registry, inventory, stores, unit, tier, use_admission or admission))

    report.equal(outcome(context), "resolved", label + " positive control: the capture's own unit resolves")
    for name, changed, code in (
            ("changed lane only", dict(context, lane_id="lane-002"), "applicability_mismatch"),
            ("changed package only", dict(context, package_id="package-002"), "applicability_mismatch"),
            ("changed seam only", dict(context, seam_id="seam-002"), "applicability_mismatch"),
            ("changed worktree only", dict(context, worktree_id="worktree-002"), "applicability_mismatch"),
            ("changed execution unit ID only", dict(context, execution_unit_id="unit-002"), "unit_mismatch"),
            ("a lane the key does not carry", dict(context, lane_id=None), "applicability_mismatch")):
        report.equal(outcome(changed, use_admission=dict(admission, execution_unit_id=changed["execution_unit_id"])), code,
                     f"{label} {name} refuses")
    shipped = round_two_unit_vector(vector)
    sfull, sdata, sdigest = evidence_object(inventory, unit, "application", shipped)
    report.equal(K.key(sfull)[2], ROUND_TWO_UNIT_WIRES[tier], label + " the round-two shipped vector is rebuilt byte for byte (its shipped key wire)")
    scontext = executor_context(root, sfull, K.key(sfull)[2], "PSA1")
    ssnapshot = application_snapshot(sfull, sdigest, "PSA1", "T-admitting")
    for name, changed in (("its own node.started capture", scontext), ("the lane changed only", dict(scontext, lane_id="lane-002")),
                          ("the worktree changed only", dict(scontext, worktree_id="worktree-002")),
                          ("the execution unit ID changed only", dict(scontext, execution_unit_id="unit-002"))):
        report.equal(outcome(changed, ssnapshot, sdata, sdigest, dict(admission, execution_unit_id=changed["execution_unit_id"])),
                     "applicability_mismatch", f"{label} the round-two shipped vector with {name} refuses")
    moved = dict(snapshot, record=dict(snapshot["record"], execution_host_id="H2"))
    report.equal(outcome(context, moved), "location_mismatch", label + " a selecting snapshot on another Host refuses")
    final = f"AS-EC-10 {tier} FR2-A6/N5"
    for name, changed, code in (
            ("positive control: thread_id null", dict(context, thread_id=None), "resolved"),
            ("thread_id T-other", dict(context, thread_id="T-other"), "applicability_mismatch"),
            ("thread_id T-admitting, the snapshot's own thread", dict(context, thread_id="T-admitting"), "applicability_mismatch"),
            ("thread_id given as a number", dict(context, thread_id=7), "owner_record_invalid"),
            ("requested_account_policy policy-2", dict(context, requested_account_policy="policy-2"), "applicability_mismatch"),
            ("requested_account_id requested-2", dict(context, requested_account_id="requested-2"), "applicability_mismatch"),
            ("effective_account_id user-2", dict(context, effective_account_id="user-2"), "applicability_mismatch"),
            ("positive control: effective_account_id null", dict(context, effective_account_id=None), "resolved")):
        report.equal(outcome(changed), code, f"{final} the threadless, account-free key with a unit carrying {name}")
    for name, record, changed in (
            ("positive control: the thread on both sides", dict(vector["record"], t="T-admitting"), dict(context, thread_id="T-admitting")),
            ("the thread on the key only", dict(vector["record"], t="T-admitting"), context),
            ("another thread on the unit", dict(vector["record"], t="T-admitting"), dict(context, thread_id="T-other")),
            ("positive control: the effective account on both sides", dict(vector["record"], ac="user-2"), dict(context, effective_account_id="user-2")),
            ("another effective account on the unit", dict(vector["record"], ac="user-2"), dict(context, effective_account_id="user-3")),
            ("the effective account on the key only", dict(vector["record"], ac="user-2"), dict(context, effective_account_id=None))):
        tfull, tdata, tdigest = evidence_object(inventory, unit, "application", restated(vector, record=record))
        tcontext = dict(changed, approval_scope_key=K.key(tfull)[2])
        tsnapshot = application_snapshot(tfull, tdigest, "PSA1", "T-admitting")
        expected = "resolved" if name.startswith("positive control") else "applicability_mismatch"
        report.equal(outcome(tcontext, tsnapshot, tdata, tdigest), expected, f"{final} a key carrying {name.split(': ')[-1]}" if expected == "resolved"
                     else f"{final} {name} refuses")
    for name, change, code in (
            ("the selected source_ref replaced, its digest kept", lambda r: r["source_revisions"][0].update(source_ref="sp337:" + "1" * 64), "evidence_ref_unbound"),
            ("the content commitment zeroed", lambda r: r.update(content_sha256="0" * 64), "snapshot_content_mismatch"),
            ("an admitted root listed under an inapplicable root frame", lambda r: r.update(root_refs=["root-1"]), "root_mismatch")):
        forged = copy.deepcopy(snapshot)
        change(forged["record"])
        report.equal(outcome(context, forged), code, f"{final} a selecting snapshot with {name} refuses")
    check_unit_key_binding(report, root, registry, inventory, unit, tier, context, snapshot, data, digest, admission, full)
    absent = copy.deepcopy(vector)
    for code in ("l", "pk", "sm"):
        absent["record"].pop(code)
        absent["inapplicable"][code] = "l pk sm n ro"
    absent["subject"][6] = None
    absent["subject_inapplicable"] = sorted(set(absent["subject_inapplicable"]) | {"worktree_id"})
    report.equal(admit_record(fx["admission"]["producers"], unit, absent["record"], absent["inapplicable"],
                              member_dictionary(unit_text(root, PERMISSIONS, inventory["permissions_unit"]))),
                 list(absent["record"]) + ["sh"], label + " an honestly absent lane, package, seam and worktree admits")
    afull, adata, adigest = evidence_object(inventory, unit, "application", absent)
    bare = {name: value for name, value in executor_context(root, afull, K.key(afull)[2], "PSA1").items()
            if name not in ("lane_id", "package_id", "seam_id", "worktree_id")}
    report.equal(owner_errors(registry, EXECUTOR_SCHEMA, "", bare), [], label + " a unit context without lane, package, seam or worktree is valid")
    absent_snapshot = application_snapshot(afull, adigest, "PSA1", "T-admitting")
    report.equal(outcome(bare, absent_snapshot, adata, adigest), "resolved", label + " an honestly absent capture resolves")
    report.equal(outcome(dict(bare, lane_id="lane-001"), absent_snapshot, adata, adigest), "applicability_mismatch",
                 label + " a capture with a lane the honestly absent key lacks refuses")
    report.equal(outcome(context, absent_snapshot, adata, adigest), "applicability_mismatch",
                 label + " the full capture against the honestly absent key refuses")


def check_unit_key_binding(report, root, registry, inventory, unit, tier, context, snapshot, data, digest, admission, full):
    label = f"AS-EC-10 {tier} R-5"

    def outcome(stored_context=context, stored_snapshot=snapshot, use_admission=admission, extra=None):
        stores = {"project": {}, "application": {}, "content": {digest: data}}
        store_executor_unit(stores, stored_context, stored_snapshot)
        for name, value in (extra or {}).items():
            stores["application"][name] = K.stored_bytes(value)
        return route_outcome(lambda: recover_executor_unit(registry, inventory, stores, unit, tier, use_admission))

    stores = {"project": {}, "application": {}, "content": {digest: data}}
    report.equal(store_executor_unit(stores, context, snapshot), "execution_unit:" + context["execution_unit_id"],
                 label + " the writer stores the unit at its registered execution_unit:<execution_unit_id> key")
    report.equal([name for name in stores["application"] if name.startswith("execution_unit")], ["execution_unit:unit-001"],
                 label + " the writer adds no second unit key shape")
    report.equal(outcome(), "resolved", label + " positive control: the unit at its registered key resolves against its node.started admission")
    round_three = "execution_unit_context:" + hexed(context["run_id"], context["node_id"], context["attempt_id"])
    probe = {"project": {}, "application": {round_three: K.stored_bytes(context), application_snapshot_key(snapshot): K.stored_bytes(snapshot)},
             "content": {digest: data}}
    report.equal(route_outcome(lambda: recover_executor_unit(registry, inventory, probe, unit, tier, admission)), "unit_missing",
                 label + " a unit stored only under the round-3 execution_unit_context key is not found by its registered key")
    report.equal(outcome(stored_context=dict(context, execution_unit_id="unit-002"), extra={"execution_unit:unit-001": dict(context, execution_unit_id="unit-002")}),
                 "key_mismatch", label + " a unit body naming another unit at this unit's key refuses")
    for field, value in (("execution_unit_id", "unit-002"), ("run_id", "R2"), ("node_id", "N2"), ("attempt_id", "attempt_id-002")):
        report.equal(outcome(use_admission=dict(admission, **{field: value})), "unit_missing" if field == "execution_unit_id" else "admission_mismatch",
                     f"{label} an admission that differs only in {field} refuses")
        report.equal(outcome(use_admission={name: item for name, item in admission.items() if name != field}),
                     "unit_missing" if field == "execution_unit_id" else "admission_mismatch",
                     f"{label} an admission without {field} refuses")
    for field, value in (("run_id", "R2"), ("node_id", "N2"), ("attempt_id", "attempt_id-002")):
        report.equal(outcome(stored_context=dict(context, **{field: value})), "admission_mismatch",
                     f"{label} the recheck's unit written through the writer with only {field} changed refuses")
    for field, value in (("snapshot_id", "PSA2"), ("thread_id", "T-other")):
        forged = dict(snapshot, record=dict(snapshot["record"], **{field: value}))
        stores = {"project": {}, "application": {}, "content": {digest: data}}
        store_executor_unit(stores, context, None)
        stores["application"][application_snapshot_key(snapshot)] = K.stored_bytes(forged)
        report.equal(route_outcome(lambda: recover_executor_unit(registry, inventory, stores, unit, tier, admission)), "snapshot_key_mismatch",
                     f"{label} the recheck's snapshot body with only {field} changed under the PSA1 key refuses")
    for field, value in (("storage_instance_id", "SI2"), ("server_id", "S2")):
        forged = dict(snapshot, **{field: value})
        stores = {"project": {}, "application": {}, "content": {digest: data}}
        store_executor_unit(stores, context, None)
        stores["application"][application_snapshot_key(snapshot)] = K.stored_bytes(forged)
        report.equal(route_outcome(lambda: recover_executor_unit(registry, inventory, stores, unit, tier, admission)), "snapshot_key_mismatch",
                     f"{label} a snapshot body with only its {field} changed under the PSA1 key refuses")
    report.equal(outcome(stored_context=dict(context, permission_snapshot_id="PSA9")), "scope_unselected",
                 label + " a unit naming another snapshot than the one stored refuses")


def check_owner_record_routes(report, fx, root):
    inventory = fx["evidence_companions"]
    rows = {row["id"]: row for row in inventory["registrations"]}
    vectors = fx["companion_vectors"]
    registry = plan_schema_registry(root)
    check_owner_realms(report, root, inventory, registry, vectors, rows)
    report.equal(snapshot_node_failures(registry, inventory, vectors), [],
                 "every node-requiring snapshot partition binds n, outside the listed open rows")
    report.equal(inventory["snapshot_node_open"], [], "no node-requiring snapshot partition is left open")
    check_project_operation_routes(report, fx, root, registry)
    check_project_scope_binding(report, fx, root, registry)
    report.equal(snapshot_node_codes(registry, "permission_snapshot_record.v1"), ["n"],
                 "the Project permission snapshot record requires a node")
    unbound = copy.deepcopy(inventory)
    for row in unbound["registrations"]:
        if row["id"] == "AS-EC-09":
            row["partitions"][0].pop("requires")
    report.ok(bool(snapshot_node_failures(registry, unbound, vectors)), "AS-EC-09 snapshot partition without its node requirement fails")
    chat, unit = rows["AS-EC-09"], rows["AS-EC-10"]
    for tier in ("operation.readable", "operation.overflow"):
        vector = vectors["AS-EC-09"][tier]
        stores = {"project": {}, "application": {}, "content": {}}
        full, data, digest = evidence_object(inventory, chat, "operation", vector)
        stores["content"][digest] = data
        wrapper = chat_ask_record(full, digest)
        report.equal(owner_errors(registry, CHAT_PROJECT_SCHEMA, "/$defs/ChatToolApprovalStorageProjectV1", wrapper), [],
                     f"AS-EC-09 {tier} node-free ask is a valid chat_tool_approval_project record")
        report.ok("n" not in full and "node_id" not in json.dumps(wrapper), f"AS-EC-09 {tier} ask carries no node")
        uri, pointer = SNAPSHOT_SCHEMAS["permission_snapshot_record.v1"]
        required = registry.resolver().lookup(uri + "#" + pointer).contents["required"]
        report.ok({"node_id", "attempt_id"} <= set(required),
                  f"AS-EC-09 {tier} the Project permission snapshot record cannot hold the node-free ask")
        key = commit_chat_ask(stores, wrapper, full, vector["subject"])
        report.equal(recover_chat_ask(registry, inventory, stores, chat, tier, key), (full, K.key(full)[2]),
                     f"AS-EC-09 {tier} node-free ask stores and recovers through request_source_ref")
        check_chat_request_binding(report, registry, inventory, chat, tier, stores, wrapper, key, full, vector["subject"], root)
        project_tier = tier.split(".")[1]
        joins = recovered_joins("AS-EC-09", project_tier, "project", "permission_snapshot_record.v1",
                                *evidence_object(inventory, chat, "project", vector)[1:], K.key(full)[2])
        report.refused(lambda: resolve_companion(inventory, joins, chat, project_tier), "partition_mismatch",
                       f"AS-EC-09 {tier} node-free ask through the node-bound snapshot partition refuses")
        noded = dict(vector, record=dict(vector["record"], n="N1"))
        nfull, ndata, ndigest = evidence_object(inventory, chat, "operation", noded)
        report.refused(lambda: resolve_companion(inventory, recovered_joins("AS-EC-09", tier, "operation",
                                                 chat["partitions"][1]["snapshot"], ndata, ndigest, K.key(nfull)[2]),
                                                 chat, tier), "partition_mismatch",
                       f"AS-EC-09 {tier} an ask carrying a node refuses the operation partition")
        for label, change, code in (
                ("request_source_ref to an absent object", lambda w: w["record"].update(request_source_ref=EVIDENCE_REF + "0" * 64), "evidence_missing"),
                ("FR2-N4 another thread kept under the original physical key", lambda w: w["record"].update(thread_id="T9"), "key_mismatch"),
                ("a record missing its request source", lambda w: w["record"].pop("request_source_ref"), "owner_record_invalid"),
                ("an added node field on the closed record", lambda w: w["record"].update(node_id="N1"), "owner_record_invalid")):
            changed = copy.deepcopy(wrapper)
            change(changed)
            moved = {"project": {}, "application": {}, "content": dict(stores["content"])}
            moved["project"][key] = K.stored_bytes(changed)
            report.equal(route_outcome(lambda: recover_chat_ask(registry, inventory, moved, chat, tier, key)), code,
                         f"AS-EC-09 {tier} {label} refuses")
        rethreaded = copy.deepcopy(wrapper)
        rethreaded["record"]["thread_id"] = "T9"
        own = {"project": {chat_ask_key(rethreaded): K.stored_bytes(rethreaded)}, "application": {}, "content": dict(stores["content"])}
        report.equal(route_outcome(lambda: recover_chat_ask(registry, inventory, own, chat, tier, chat_ask_key(rethreaded))),
                     "owner_join_mismatch", f"AS-EC-09 {tier} another thread at its own physical key refuses")
        report.equal(route_outcome(lambda: recover_chat_ask(registry, inventory, {"project": {}, "application": {}, "content": {}}, chat, tier, key)),
                     "owner_record_missing", f"AS-EC-09 {tier} FR2-N4 an empty physical key refuses with a controlled code")
        check_final_chat_location(report, registry, inventory, chat, tier, vector)
    check_final_owner_readers(report, fx, root, registry)
    for tier in ("application.readable", "application.overflow"):
        vector = vectors["AS-EC-10"][tier]
        full, data, digest = evidence_object(inventory, unit, "application", vector)
        key = K.key(full)[2]
        context = executor_context(root, full, key, "PSA1")
        report.equal(owner_errors(registry, EXECUTOR_SCHEMA, "", context), [],
                     f"AS-EC-10 {tier} unit without Project or thread link is a valid execution_unit_context")
        report.equal(admit_record(fx["admission"]["producers"], unit, vector["record"], vector.get("inapplicable"),
                                  member_dictionary(unit_text(root, PERMISSIONS, inventory["permissions_unit"]))),
                     list(vector["record"]) + ["sh"], f"AS-EC-10 {tier} application unit admits without s")
        snapshot = application_snapshot(full, digest, "PSA1", "T-admitting")
        report.equal(owner_errors(registry, *SNAPSHOT_SCHEMAS["permission_snapshot_record.application.v1"], snapshot), [],
                     f"AS-EC-10 {tier} selecting snapshot is a valid permission_snapshot_record.application.v1")
        stores = {"project": {}, "application": {}, "content": {digest: data}}
        store_executor_unit(stores, context, snapshot)
        admission = unit_admission(root, full)
        report.equal(recover_executor_unit(registry, inventory, stores, unit, tier, admission), (full, key),
                     f"AS-EC-10 {tier} application unit stores and recovers through its selecting snapshot")
        report.ok(partition_matches(tier_partition(unit, tier), full) and
                  not partition_matches(unit["partitions"][0], full), f"AS-EC-10 {tier} matches only the application partition")
        cases = (
            ("an unlinked unit with no selecting snapshot", dict(context, permission_snapshot_id=None), None, "scope_unselected"),
            ("an unlinked unit beside a snapshot it does not name", dict(context, permission_snapshot_id=None), snapshot, "scope_unselected"),
            ("a Project-linked unit", dict(context, project_id="P"), snapshot, "project_linked_unit"),
            ("a snapshot of another run", context, dict(snapshot, record=dict(snapshot["record"], run_id="R9")), "owner_join_mismatch"),
            ("a snapshot naming no evidence", context, dict(snapshot, record=dict(snapshot["record"], source_revisions=[])), "evidence_ref_unbound"),
            ("a Project-scoped snapshot", context, dict(snapshot, scope=workflow_scope("project", "P"),
                                                       record=dict(snapshot["record"], scope=workflow_scope("project", "P"))), "snapshot_invalid"),
            ("a unit of another role", dict(context, execution_role="reviewer"), snapshot, "owner_join_mismatch"),
            ("a unit whose key differs", dict(context, approval_scope_key=vectors["AS-EC-10"]["readable"]["wire"]), snapshot, "key_map_mismatch"),
        )
        for label, changed_context, changed_snapshot, code in cases:
            moved = {"project": {}, "application": {}, "content": {digest: data}}
            store_executor_unit(moved, changed_context, changed_snapshot)
            report.equal(route_outcome(lambda: recover_executor_unit(registry, inventory, moved, unit, tier, admission)), code,
                         f"AS-EC-10 {tier} {label} refuses")
        check_unit_applicability(report, fx, root, registry, unit, tier, vector)
        with_s = dict(vector["record"], s="P")
        report.refused(lambda: admit_record(fx["admission"]["producers"], unit, with_s, vector.get("inapplicable"),
                                            member_dictionary(unit_text(root, PERMISSIONS, inventory["permissions_unit"]))),
                       "member_not_applicable", f"AS-EC-10 {tier} application unit carrying s refuses")
    project_record = dict(vectors["AS-EC-10"]["readable"]["record"])
    project_record.pop("s")
    report.refused(lambda: admit_record(fx["admission"]["producers"], unit, project_record, vectors["AS-EC-10"]["readable"].get("inapplicable"),
                                        member_dictionary(unit_text(root, PERMISSIONS, inventory["permissions_unit"]))),
                   "mandatory_member_missing", "AS-EC-10 Project unit without s refuses")


def stripped_leaves(value):
    if isinstance(value, list) and len(value) == 5 and value[0] == "protected.v1":
        return ["s", "plain"]
    if isinstance(value, list):
        return [stripped_leaves(item) for item in value]
    return value


def snapshot_copy_consumers(root, inventory):
    copies = {row["consumer"]: row for row in copy_rows(unit_text(root, PERMISSIONS, inventory["permissions_unit"]))}
    out = []
    for consumer in inventory["consumers"]:
        for clause, covered in source_clauses(consumer["source"]):
            if clause == NODE_SNAPSHOT_JOIN:
                out.append((consumer, None if covered is None else next(item for item in copies[consumer["consumer"]]["owners"]
                                                                       if item.endswith("family:" + covered[0]) or item.endswith("/" + covered[0]))))
    return out


MATRIX_TYPES = (("wrong type 1", 1), ("wrong type true", True), ("wrong type 1.0", 1.0))
MATRIX_UNOWNED = "matrix-unowned"
MATRIX_ROWS = []


def stored_form(value):
    return bytes(value) if isinstance(value, (bytes, bytearray)) else K.stored_bytes(value)


def with_duplicate(value, path, name, extra):
    def encode(node, here):
        if isinstance(node, dict):
            items = []
            for member in sorted(node):
                if here == path and member == name:
                    items.append(json.dumps(member, ensure_ascii=False) + ":" + encode(extra, None))
                items.append(json.dumps(member, ensure_ascii=False) + ":" + encode(node[member], None if here is None else here + (member,)))
            return "{" + ",".join(items) + "}"
        if isinstance(node, list):
            return "[" + ",".join(encode(item, None if here is None else here + (index,)) for index, item in enumerate(node)) + "]"
        return json.dumps(node, ensure_ascii=False)
    return encode(value, ()).encode("utf-8")


def at_path(document, path, value=None, remove=False):
    changed = copy.deepcopy(document)
    parent = changed
    for part in path[:-1]:
        parent = parent[part]
    if remove:
        del parent[path[-1]]
    else:
        parent[path[-1]] = copy.deepcopy(value)
    return changed


def read_path(document, path):
    for part in path:
        document = document[part]
    return document


def leaf_paths(document, depth=2, prefix=()):
    for name, value in sorted(document.items()):
        if isinstance(value, dict) and value and depth > 1:
            yield from leaf_paths(value, depth - 1, prefix + (name,))
        else:
            yield prefix + (name,)


def required_paths(valid, document, depth=2):
    return [path for path in leaf_paths(document, depth) if not valid(at_path(document, path, remove=True))]


def type_cases(valid, document, path):
    current = read_path(document, path)
    for kind, bad in MATRIX_TYPES:
        if type(current) is type(bad) and current == bad:
            continue
        changed = at_path(document, path, bad)
        if not valid(changed):
            yield kind, changed


def path_name(path):
    return "/".join(str(part) for part in path)


def donor_value(document, donor, path):
    try:
        value = read_path(donor, path)
    except (KeyError, IndexError, TypeError):
        return None
    return None if same_values((value,), (read_path(document, path),)) else value


def tamper_text(tamper):
    return json.dumps(sorted(tamper), separators=(",", ":"))


def join_reader(join):
    return "operation read by owner join" + (" when " + join["when"] if "when" in join else "")


def reader_outcomes(registry, inventory, root, row, tier, vector, measure=None, tamper=None):
    measure = route_outcome if measure is None else measure
    tamper = tamper or {}
    inventory = tamper["inventory"](copy.deepcopy(inventory)) if "inventory" in tamper else inventory
    family = family_value_schema(root, OPERATION_FAMILY)
    partition = tier_partition(row, tier)
    full, data, digest = evidence_object(inventory, row, partition["scope"], vector)
    key = K.key(full)[2]
    if "evidence" in tamper:
        data = tamper["evidence"](data)
        digest = K.H(data)
    if "content" in tamper:
        data = tamper["content"](data)
    joins = recovered_joins(row["id"], tier, partition["scope"], partition["snapshot"], data, digest, key)
    if "joins" in tamper:
        tamper["joins"](joins)
    out = {"general recovery": measure(lambda: resolve_companion(inventory, joins, row, tier))}
    if partition["snapshot"] == OPERATION_SNAPSHOT:
        wrapper = operation_snapshot(row, full, digest, owner_id(row["id"]), inventory)
        name = operation_key(wrapper)
        stores = {"project": {name: stored_form(tamper["wrapper"](copy.deepcopy(wrapper)) if "wrapper" in tamper else wrapper)},
                  "application": {}, "content": {digest: data}}
        if "stores" in tamper:
            tamper["stores"](stores, wrapper)
        out["operation read by owner id"] = measure(lambda: recover_operation(registry, family, inventory, stores, row, tier, full["s"],
                                                                              owner_id(row["id"])))
        out["operation read by exact snapshot"] = measure(lambda: recover_operation(registry, family, inventory, stores, row, tier, full["s"],
                                                                                    owner_id(row["id"]), wrapper["record"]["snapshot_id"]))
        declared = inventory["operation_owners"][row["id"]]
        for join in registered_joins(declared):
            if not join_applies(join, vector["subject"]):
                continue
            value = snapshot_ref(wrapper) if join["carries"] == "snapshot_ref" else owner_id(row["id"])
            presented = owner_join_record(join, value, full, key, full["s"])
            joined = with_receipt(stores, join, presented)
            if "join" in tamper:
                presented = tamper["join"](join, presented, full)
            if "receipt" in tamper and "receipt" in join:
                joined = tamper["receipt"](copy.deepcopy(joined), join, presented)
            out[join_reader(join)] = measure(lambda join=join, presented=presented, joined=joined: recover_by_join(
                registry, family, inventory, joined, row, tier, full["s"], join, presented))
        if row["id"] == "AS-EC-30":
            fields = admission_fields(vector["subject"])
            target = PLUGIN_TARGET.fullmatch(fields.get("target", ""))
            evidence = {"plugin_id": target.group(1) if target else None, "tool_name": fields.get("tool"), "invocation_id": owner_id(row["id"])}
            if "invocation" in tamper:
                evidence = tamper["invocation"](evidence)
            out["plugin ask read by evaluated invocation"] = measure(lambda: recover_plugin_ask(registry, family, inventory, stores, row, tier,
                                                                                              full["s"], evidence))
    elif partition["snapshot"] == "permission_snapshot_record.application.v1" and row["admission"] == "executor_unit":
        context = executor_context(root, full, key, "PSA1")
        for code, field in UNIT_APPLICABILITY:
            if code not in full and context.get(field) is not None:
                context[field] = None
        if vector["subject"][6] is None:
            context["worktree_id"] = None
        snapshot = application_snapshot(full, digest, "PSA1", "T-admitting")
        stores = {"project": {}, "application": {}, "content": {digest: data}}
        store_executor_unit(stores, context, snapshot)
        if "context" in tamper:
            stores["application"][unit_key(context["execution_unit_id"])] = stored_form(tamper["context"](copy.deepcopy(context)))
        if "application_snapshot" in tamper:
            stores["application"][application_snapshot_key(snapshot)] = stored_form(tamper["application_snapshot"](copy.deepcopy(snapshot)))
        if "unit_stores" in tamper:
            tamper["unit_stores"](stores, context, snapshot)
        admission = unit_admission(root, full)
        if "admission" in tamper:
            admission = tamper["admission"](admission)
        out["Executor unit read"] = measure(lambda: recover_executor_unit(registry, inventory, stores, row, tier, admission))
    elif partition["snapshot"] == "permission_snapshot_record.v1" and row["id"] in snapshot_join_sources(inventory) and full.get("n"):
        original = project_snapshot(full, digest, key, node_id=full["n"], subject=vector["subject"])
        snapshot = tamper["snapshot"](copy.deepcopy(original)) if "snapshot" in tamper else original
        event = attempt_event(full["s"], full.get("r"), full["n"], "A1", original["snapshot_id"])
        try:
            custody = snapshot_custody(snapshot, event)
        except (KeyError, TypeError, K.Refused):
            custody = snapshot_custody(original, event)
            custody["snapshots"][snapshot_store_key(original)] = K.stored_bytes(snapshot)
        if "custody" in tamper:
            tamper["custody"](custody, snapshot)
        for consumer, location in snapshot_copy_consumers(root, inventory):
            out["copy " + consumer["consumer"]] = measure(lambda consumer=consumer, location=location: resolve_copy(
                inventory, joins, consumer, key, tier=tier.split(".", 1)[-1], location=location, snapshot=snapshot, registry=registry,
                custody=custody))
    return out


READER_VALIDATORS = (
    ("general recovery", ("companion_join", "evidence_record", "admitted_identity")),
    ("operation read by owner id", ("operation_record", "companion_join", "evidence_record", "admitted_identity")),
    ("operation read by exact snapshot", ("operation_record", "companion_join", "evidence_record", "admitted_identity")),
    ("operation read by owner join", ("owner_join_record", "operation_record", "companion_join", "evidence_record", "admitted_identity")),
    ("plugin ask read by evaluated invocation", ("plugin_invocation", "operation_record", "companion_join", "evidence_record", "admitted_identity")),
    ("Executor unit read", ("executor_unit_record", "companion_join", "evidence_record", "admitted_identity")),
    ("copy ", ("snapshot_record", "companion_join", "evidence_record", "admitted_identity")),
    ("chat ask read", ("chat_ask_stored", "companion_join", "evidence_record", "admitted_identity")),
    ("session declaration recovery", ("web_declaration", "companion_join", "evidence_record", "admitted_identity")),
    ("Web coverage", ("web_issuance", "web_declaration", "admitted_identity")),
    ("session_outcome", ("session_request", "session_evidence", "admitted_identity")),
    ("reuse", ("session_request", "session_evidence", "admitted_identity")),
    ("live policy decision", ("scope_rule",)),
    ("cold policy match", ("scope_rule",)),
)


def required_validators(reader):
    matched = [names for prefix, names in READER_VALIDATORS if reader == prefix or (reader.startswith(prefix) and prefix.endswith(" "))
               or (prefix == "operation read by owner join" and reader.startswith(prefix))]
    return set(matched[0]) if len(matched) == 1 else None


MISSING_MEMBER_CODES = {"mandatory_member_missing", "applicability_unknown", "core_member_missing", "scope_project_mismatch", "scope_kind",
                        "computer_pair", "partition_mismatch"}
MEMBER_DOMAINS = {"k": (K.SCOPE_KINDS, "scope_kind"), "ck": (K.COMPUTER_KINDS, "computer_kind")}
EVIDENCE_TYPE_CODES = {"edition": "evidence_edition", "registration": "registration_mismatch", "partition": "registration_mismatch",
                       "map": "record_type", "subject": "subject_root_tag", "attestations": "attestation_shape",
                       "applicability": "applicability_unproven"}
OWNER_JOIN_CODES = {"key": "owner_record_invalid", "registration": "owner_record_invalid", "snapshot_ref": "owner_record_invalid",
                    "evidence_ref": "storage_binding_invalid", "partition": "storage_binding_invalid", "record": "storage_binding_invalid"}
MATRIX_NOT_APPLICABLE = {
    "registration activation": {"stale": "an activation event carries no edition of its own; evidence of an older edition is the evidence "
                                          "edition row"},
    "admitted identity member": {"stale": "a map member carries no edition of its own; staleness is the evidence edition and activation rows"},
    "admitted identity subject": {"stale": "the subject carries no edition of its own; staleness is the evidence edition and activation rows"},
    "admitted identity component": {"stale": "a component carries no edition of its own; staleness is the evidence edition and activation rows"},
    "admitted identity applicability": {"crossed": "the record proves applicability for its own evidence map and subject only; a proof that names "
                                                   "a member of another admission is its wrong-owner row"},
    "admitted identity attestation": {"stale": "an attestation records the owner revision that produced it and no owner rule names a current "
                                               "revision to compare at recovery; staleness is the evidence edition row"},
    "owner join record": {"duplicate": "the owner record and its override receipt are presented decoded by their owner readers; duplicate "
                                       "members in stored bytes are the operation wrapper and evidence rows"},
    "plugin invocation": {"duplicate": "the evaluated invocation is passed in memory by the Plugin host; its stored side is the operation wrapper"},
    "Executor unit admission": {"duplicate": "the admission is the node.started receipt projection read in memory; its stored side is the unit "
                                             "context"},
    "Web scope argument": {"stale": "declaration arguments carry no edition; the grant evidence edition row covers staleness",
                           "wrong owner": "an argument is compared with the grant's own value; an argument the owner does not define is the "
                                          "declaration shape row"},
    "policy rule precedence": {kind: "precedence compares complete rules the owner edition parser produced at load (PS:8303); each rule's scope "
                                     "is the policy scope rows, and the owner gives the rule core no shape a reader could check"
                               for kind in ("missing", "wrong type 1", "wrong type true", "wrong type 1.0", "wrong owner", "stale",
                                            "duplicate")},
    "session grant and request": {"duplicate": "grant and request are in-memory members, not decoded records; evidence uniqueness is the custody row"},
    "policy scope": {"duplicate": "rule scopes are parsed by the owner edition parser; a duplicated root tuple is the duplicate row"},
}


SUBJECT_CODES = {"tree_scalar", "subject_shape", "typed_shape", "non_text_leaf", "subject_type", "subject_root_tag"}
ATTESTATION_CODES = {"attestation_shape", "attestation_invalid"}
ATTESTATION_TYPE_CODES = {"leaf": {"attestation_missing"}, "recipe": {"attestation_recipe"}}
STORED_EVIDENCE_CODES = {"absent": {"evidence_missing", "snapshot_join_unresolved"},
                         "stored": {"evidence_integrity", "snapshot_join_unresolved", "snapshot_content_mismatch"}, "decoded": {"evidence_shape"},
                         "encoding": {"evidence_noncanonical"}}
JOIN_HOLDER_CODES = {"owners": {"missing": {"owner_record_missing"}, "type": {"owner_record_invalid"}},
                     "snapshots": {"missing": {"storage_binding_missing", "snapshot_join_unresolved"},
                                   "type": {"storage_binding_invalid", "snapshot_join_unresolved"}}}
STORED_OPERATION_CODES = {"absent": {"snapshot_missing"}, "stored": {"record_undecodable"}, "decoded": {"snapshot_invalid"},
                          "encoding": {"record_noncanonical"}}
STORED_SNAPSHOT_CODES = {"absent": {"snapshot_unresolved"}, "stored": {"snapshot_copy_mismatch"}, "decoded": {"snapshot_copy_mismatch"},
                         "encoding": {"snapshot_copy_mismatch"}}
UNIT_LINKS = ("project_id", "thread_id", "requested_account_id", "effective_account_id")
APPLICATION_SNAPSHOT_CODES = {"snapshot_invalid", "scope_unselected", "snapshot_key_mismatch"}
STORED_UNIT_CODES = {"absent": {"unit_missing"}, "stored": {"record_undecodable"}, "decoded": {"owner_record_invalid"},
                     "encoding": {"record_noncanonical"}}
STORED_APPLICATION_CODES = {"absent": {"scope_unselected"}, "stored": {"record_undecodable"}, "decoded": {"snapshot_invalid"},
                            "encoding": {"record_noncanonical"}}
STORED_CHAT_CODES = {"absent": {"owner_record_missing"}, "stored": {"record_undecodable"}, "decoded": {"owner_record_invalid"},
                     "encoding": {"record_noncanonical"}}
STORED_JOURNAL_CODES = {"absent": {"request_original_missing"}, "stored": {"record_undecodable"}, "decoded": {"request_original_missing"},
                        "encoding": {"record_noncanonical"}}
STORED_DECLARATION_CODES = {"absent": {"fresh_approval_required"}, "stored": {"fresh_approval_required"},
                            "decoded": {"fresh_approval_required"}, "encoding": {"record_noncanonical"}}
CUSTODY_ROW_CODES = {"owner": {"wrong_owner"}, "digest": {"custody_mismatch"}, "registration": {"registration_mismatch"},
                     "lifetime": {"lifetime_invalid"}, "applicability": {"applicability_unproven"}, "map": {"record_type"},
                     "subject": {"subject_root_tag"}, "epoch": {"chat_unauthenticated"}}
VERB_DETAIL = (("operation", "text"), ("owner_effect", "effect"))
OWNER_TARGET = (("domain", "tag"), ("normalized_target_identity", "text"))
COMPONENT_LAYOUTS = {
    "process": {"target": (("domain", "tag"), ("canonical_executable", "text")),
                "detail": (("form_tag", "tag"), ("form", "text"), ("interpreter", "text"), ("dispatch_digest", "digest"), ("segments", "texts"),
                           ("separators", "texts"), ("cwd", "text"), ("env_digest", "text"), ("namespace", "text"))},
    "file": {"target": (("domain", "tag"), ("root_ref", "root"), ("canonical_absolute_path", "text")),
             "detail": VERB_DETAIL, "read detail": (("operation", "tag"),)},
    "directory": {"target": (("domain", "tag"), ("root_ref", "root"), ("path", "text")), "detail": VERB_DETAIL},
    "scm": {"target": (("domain", "tag"), ("repo", "text"), ("worktree", "text"), ("worktree_context", "text"), ("branch", "text"),
                       ("commit", "text")), "detail": VERB_DETAIL},
    "actions": {"target": (("domain", "tag"), ("repo_remote", "text"), ("workflow_id", "text"), ("external_run_id", "text"),
                           ("environment", "text")), "detail": VERB_DETAIL},
    "docker": {"target": (("domain", "tag"), ("runtime", "text"), ("registry_host", "text"), ("namespace", "text"), ("repository", "text"),
                          ("image_ref", "text")), "detail": VERB_DETAIL},
    "k8s": {"target": (("domain", "tag"), ("kube_context", "text"), ("namespace", "text"), ("workload_ref", "text"), ("resource_ref", "text")),
            "detail": VERB_DETAIL},
    "discovery": {"target": (("domain", "tag"), ("requested_remote_identity", "remote"), ("effective_remote_identity", "remote"),
                             ("target_kind", "text")),
                  "detail": (("operation", "tag"), ("consumer_id", "text"), ("surface_type", "text"), ("query_leaf", "fixed"), ("intent", "text"),
                             ("limit", "fixed"), ("budget_ms", "fixed"), ("current_context", "effect"), ("policy_context", "effect"),
                             ("redaction_profile", "text"))},
    "a2a": {"target": (("domain", "tag"), ("normalized_target_identity", "text"), ("target_hash", "digest")), "detail": VERB_DETAIL},
    "web": {"target": (("domain", "tag"), ("derived_permission_key", "text"), ("normalized_origin", "text"), ("exact_target", "text")),
            "detail": VERB_DETAIL},
}
RULE_AXIS = (("axis_tag", "tag"), ("namespace", "fixed"), ("selector_kind", "tag"), ("selector", "text"))
APPLICABILITY_CODES = {"applicability_unproven", "applicability_unknown", "inapplicable_proof", "contradictory_applicability",
                       "subject_inapplicability_unproven"}
VERB_FAMILIES = ("scm", "actions", "docker", "k8s", "a2a")
COMPONENT_VARIANTS = (("wrong type null", None), ("wrong type list", [MATRIX_UNOWNED]), ("empty text", ""))
COMPONENT_ADMITS = {"remote": {"wrong type null", "wrong type list"}, "texts": {"wrong type list"}}
COMPONENT_CODES = {"projection_mismatch", "owner_domain_mismatch", "target_root_unbound", "key_map_mismatch", "subject_type",
                   "effect_detail_empty", "protected_leaf_missing", "owner_join_mismatch", "admission_invalid", "grant_invalid", "typed_shape",
                   "tree_scalar", "non_text_leaf", "subject_shape"}
SUBJECT_FIELD_CODES = {"typed_shape", "tree_scalar", "non_text_leaf", "subject_shape", "subject_type", "projection_mismatch", "effect_detail_empty"}
SUBJECT_ROUTE_CODES = {OwnerRules.WEB_INVOCATION: "admission_invalid", OwnerRules.WEB_GRANT: "grant_invalid"}
OUTSIDE_DOMAINS = ("a2a", "process")


def subject_shapes(subject):
    shapes = []
    for index, value in enumerate(subject[1:], 1):
        if not isinstance(value, str):
            shapes.append((index, "wrong type text", "matrix-text"))
        if not isinstance(value, list):
            shapes.append((index, "wrong type list", ["matrix-text"]))
        if value is not None:
            shapes.append((index, "wrong type null", None))
        if isinstance(value, list) and value:
            shapes.append((index, "wrong shape empty", []))
            shapes.append((index, "wrong shape tag", [None] + copy.deepcopy(value[1:])))
        if isinstance(value, str) and (subject[0], index) != ("effect.v1", 3):
            shapes.append((index, "wrong shape empty", ""))
    return shapes


def subject_shape_code(subject, index, bad, route):
    nullable = {position for _, position in (EFFECT_SLOTS if subject[0] == "effect.v1" else RULE_SLOTS)}
    if index in nullable and (subject[index] is None) != (bad is None):
        return "subject_inapplicability_unproven"
    if subject[0] == "rule.v1" or index in (3, 5, 6):
        return "projection_mismatch"
    if index == 7:
        return "root_frame_shape"
    if index == 8 and not (isinstance(bad, list) and bad):
        return "effect_detail_empty"
    return route
MATRIX_SKIPS = {}
MATRIX_SKIP_RULES = {
    "optional": "the owner does not require this member (its owner schema or owner admission accepts the record without it), so its "
                "absence is a legal neighbour rather than a missing member",
    "absent": "the legal record omits this optional member, so there is no member to duplicate",
    "admitted": "the owner schema admits this value at this member, so it is a legal neighbour rather than a wrong type",
    "position": "an array position rather than an object member: no duplicate member can occur there, and the record's member rows carry "
                "uniqueness",
    "in memory": "the owner reader is handed this value in memory and never decodes it from stored bytes, so no duplicate member can occur",
    "argument": "a lookup argument is one value rather than a record, so it has no members to duplicate",
    "either selector": "the owner reads by owner id or by exact snapshot, so a read by owner id omits the snapshot_id legally",
    "same type": "the legal value already has this JSON type, so this value is a value change rather than a wrong type",
    "same tag": "the value encodes to the legal value's own typed tag and narrows nothing, so it is a legal neighbour",
    "owner default": "omitting it is legal because the owner default equals the grant's value; the matrix checks that the declaration issues",
    "list item": "an item of a list member: removing or repeating it changes the list's value, which the member's crossed rows cover, so it "
                 "is never a missing or duplicate member",
}
ISSUANCE_TYPE_CODES = {"applicability": {"applicability_unproven"}, "attestations": {"attestation_shape"},
                       "chat": {"issuance_session_mismatch"}, "epoch": {"issuance_session_mismatch"}, "lifetime": {"issuance_session_mismatch"},
                       "surface": {"issuance_session_mismatch"}, "key": {"grant_unverified"}, "ref": {"grant_unverified"},
                       "scope_ref": {"scope_ref_mismatch"}}
CURRENT_CODES = {"lifetime": {"lifetime_mismatch"}}
CURRENT_TYPE_CODES = {"epoch": {"restart"}, "run": {"run_mismatch"}, "lifetime": {"lifetime_mismatch"}}
STORED_ISSUANCE_CODES = {"absent": {"issuance_missing"}, "stored": {"issuance_mismatch"}, "decoded": {"issuance_invalid"},
                         "encoding": {"issuance_noncanonical"}}
MATRIX_RELATION_KINDS = ("wrong owner", "stale", "crossed")
MATRIX_RELATIONS = {
    "admitted identity member": {
        "wrong owner": "a wrong owner exists only for a member whose value comes from a closed owner domain or owner enum (k, ck, ak, rb and ro, "
                       "Permissions_System.md:8264-8275); every other member carries an identifier owned by the registration row",
        "crossed": "a crossing exists only for a member the owner projects from the subject or the admission (f, to, ro, h and sh); every "
                   "other member reaches another record only through the key, which the companion join key row crosses"},
    "admitted identity applicability": {
        "wrong owner": "only the record's member set, a member proof's member and a subject slot name an owner: the owner applicability "
                       "record (PS-113 section 1.2), the admission's conditional members and the subject frame",
        "stale": "only a member proof can be superseded: its proof group comes from the current owner dictionary"},
    "admitted identity component": {
        "wrong owner": "only a tag component names an owner: the target's domain, a fixed detail tag, and the web permission key of a web "
                       "subject a tool request carries (PS-113 section 2.3)",
        "crossed": "only the exact target of a web subject a tool request carries binds to another record, its normalized origin, and a durable "
                   "rule's selector and selector kind bind to its to and f members; every other "
                   "component reaches another record only through sh and the root set, which the identity member sh row and the subject slot 4 "
                   "root row cross"},
    "admitted identity subject": {
        "wrong owner": "only the root tag (slot 0), the root frame tag and a durable rule's action (rule slot 4, allow, ask or deny, "
                       "PS-113 section 2.3 durable pattern) name an owner; the other slots and detail fields hold values owned by the subject itself",
        "crossed": "only the target root (slot 4) and the root tuples (slot 7) bind to another record, the admitted root set; every other "
                   "slot and field reaches another record only through sh, which the identity member sh row crosses"},
    "admitted identity attestation": {
        "wrong owner": "only the recipe names an owner (Permissions_System.md:8361); the other members are covered by the integrity digest",
        "crossed": "only the request id, the protected leaf and its recipe bind to the subject (the recipe through the codec registered for the "
                   "leaf's slot); the other members are covered by the integrity digest, which the integrity rows break"},
    "evidence record": {
        "wrong owner": "registration and partition name the owner; the other members are owned by the registration they carry",
        "stale": "only the edition carries freshness",
        "crossed": "the map with its subject and proofs, and the stored evidence bytes, bind to another record; the other members are "
                   "reached through those"},
    "companion join": {
        "wrong owner": "owners.registration, snapshots.record and snapshots.partition name the owner; the other members are refs and "
                       "order owned by that registration",
        "stale": "only owners.snapshot_ref can point at a superseded storage binding",
        "crossed": "only owners.key binds to the evidence and snapshots.evidence_ref to the stored evidence bytes (a copy reader refuses "
                   "bytes that do not hash to its decision context reference before it reads the join); the other members are committed "
                   "through snapshot_ref, which the stale row breaks"},
    "operation record": {
        "wrong owner": "schema_id, record/registration, record/owner_namespace, the stored record's family cap and, at the writer, the "
                       "scope kind name an owner; the other members are values owned by the registration they carry",
        "stale": "only the source revision's schema_id carries the evidence edition",
        "crossed": "record/thread_id, record/run_id and the stored evidence bind to the evidence map, and at the writer the wrapper scope "
                   "binds to the record scope and the Storage instance and server to the selected Storage; the other members bind through "
                   "the operation key and content digest, which the stored record rows break"},
    "operation lookup": {
        "wrong owner": "only owner_operation_id names an owner",
        "stale": "only snapshot_id can name a superseded snapshot",
        "crossed": "only project_id reaches another project's records"},
    "owner join record": {
        "stale": "only a join whose owner record carries a lifecycle state (the states member of the operation owner declaration) can be "
                 "stale; the other joins carry no state",
        "wrong owner": "a receipt is selected by the owner record's own pointer and names no owner beyond the members its binds compare"},
    "plugin invocation": {
        "wrong owner": "only invocation_id names the owner record",
        "stale": "only invocation_id can name a superseded invocation",
        "crossed": "plugin_id and tool_name bind to the evaluated subject; invocation_id selects the record itself"},
    "node snapshot record": {
        "wrong owner": "schema_id names the owner record, and approval_target_ref and actor_surface_context/surface_route have no owner "
                       "projection and are refused as unverified; the other members are values of the snapshot itself",
        "stale": "only the integrity digest and the source event lineage can be superseded",
        "crossed": "only the members SP-2301 compares with the reading context bind to another record: identity, dimensions, platforms "
                   "when the map carries them, and the approval scope key"},
    "Executor unit context": {
        "wrong owner": "only project_id distinguishes a project-linked unit, which this reader does not own",
        "stale": "only permission_snapshot_id can name a superseded snapshot",
        "crossed": "run_id, node_id, attempt_id, execution_role, operational_identity/identity_id, thread_id and requested_account_id bind "
                   "to the admission, the evidence map or the binding (CV:680: binding none names no concrete account); the other members "
                   "are owned by the unit context itself"},
    "Executor application snapshot": {
        "wrong owner": "only the source revision's owner_ref names an owner",
        "stale": "only content_sha256 can commit superseded evidence",
        "crossed": "record/run_id binds to the unit context, the wrapper scope to the record scope, and record/content_sha256 to the "
                   "evidence bytes; the other members are owned by the snapshot itself"},
    "Executor unit admission": {
        "wrong owner": "only execution_unit_id names the owner record",
        "stale": "only attempt_id can name a superseded attempt",
        "crossed": "run_id and node_id bind to the unit context"},
    "chat ask record": {
        "wrong owner": "the key, record/request_source_ref, the request journal's store key, physical key and evidence owners, and at "
                       "the writer the scope kind name an owner",
        "stale": "only the request journal's state can be superseded",
        "crossed": "record/thread_id, record/run_id and record/tool_id bind to the evidence map; record/target_sha256 to record/target_ref; "
                   "the wrapper scope to the record scope; the request journal's source facts and permission evidence to the record; and "
                   "at the writer the Storage instance and server to the selected Storage"},
    "session grant and request": {
        "wrong owner": "only custody row.owner, custody row.registration and grant.level name an owner",
        "stale": "only grant.live and fresh.epoch can be superseded",
        "crossed": "fresh.target_ref, fresh.lease, fresh.lineage and custody row.chat bind to another record"},
    "Web live session": {
        "wrong owner": "only issuance.registration names an owner",
        "stale": "only the current epoch can be superseded",
        "crossed": "issuance.subject, live.declaration and session.approvals bind to another record"},
    "Web declaration": {
        "wrong owner": "only tool and the names of the arguments entries name an owner: the issuing tool and the tool each entry belongs to",
        "stale": "only approval.edition can be superseded",
        "crossed": "allowed, origins, domains, tiers, arguments and approval.grant_key bind to the grant"},
    "policy scope": {
        "wrong owner": "only the scope's level, computer_kind, an owner field on an everywhere rule, the versioning fact's scheme and the "
                       "member sets of the root frame and the versioning fact name an owner",
        "stale": "only the roots' versioning and its fact's set revision can be superseded",
        "crossed": "only the context's owner fields bind to another scope: each names the field of the same name in the rule's scope"},
}


def applies_to(*prefixes):
    return lambda name: any(name == prefix or name.startswith(prefix) for prefix in prefixes)


ALL_READERS = applies_to("")
JOINED_READERS = applies_to("general recovery", "copy ")
OPERATION_READERS = applies_to("operation read", "plugin ask")
OWNER_ID_READERS = applies_to("operation read by owner id", "plugin ask")
OWNER_JOIN_READERS = applies_to("operation read by owner join")
PLUGIN_READERS = applies_to("plugin ask")
EXECUTOR_READERS = applies_to("Executor unit read")
COPY_READERS = applies_to("copy ")
SNAPSHOT_RECORD_KINDS = ("permission_snapshot_record.v1", "permission_snapshot_record.application.v1", OPERATION_SNAPSHOT)
MATRIX_FALLBACKS = []


def both_scopes(change):
    def apply(wrapper):
        for holder in (wrapper, wrapper["record"]):
            change(holder["scope"])
        return wrapper
    return apply


def unscoped(wrapper):
    wrapper.pop("scope")
    wrapper["record"].pop("scope")
    return wrapper


def unprojected(wrapper):
    wrapper.pop("project_id")
    return both_scopes(lambda scope: scope.update(project_id=None))(wrapper)


WRITER_SCOPE_CASES = (
    ("record/scope", "missing", unscoped, "scope_mismatch", "both scope copies absent"),
    ("scope/named_plan_id", "crossed", lambda w: dict(w, scope=dict(w["scope"], named_plan_id="plan-other")), "scope_mismatch",
     "the wrapper scope differs from the record scope"),
    ("scope/scope_kind", "wrong owner", both_scopes(lambda scope: scope.update(scope_kind="application")), "scope_mismatch",
     "both scope copies name the application scope"),
    ("project_id", "missing", unprojected, "scope_mismatch", "absent from the wrapper and null in both scope copies"),
    ("storage_instance_id", "crossed", lambda w: dict(w, storage_instance_id="SI2"), "server_mismatch", "another Storage instance"),
    ("scope/server_id", "crossed", lambda w: dict(w, server_id="S2"), "server_mismatch", "a top-level server_id naming another server"),
)
NEIGHBOUR_FALLBACK = (("Executor unit read", {"location_mismatch"}), ("operation read by owner join", {"owner_record_invalid"}))


def fallback_allowed(reader, outcome):
    return any(reader.startswith(prefix) and outcome in codes for prefix, codes in NEIGHBOUR_FALLBACK)


def matrix_measure(call):
    try:
        return route_outcome(call)
    except (KeyError, TypeError, AttributeError, ValueError, IndexError, RecursionError) as error:
        return "unhandled " + type(error).__name__


def reencoded(data):
    return json.dumps(json.loads(data), indent=1, sort_keys=True, ensure_ascii=False).encode("utf-8")


def wrong_types(current):
    return [(kind, bad) for kind, bad in MATRIX_TYPES if type(bad) is not type(current)]


def evidence_change(change):
    def apply(data):
        evidence = json.loads(data)
        change(evidence)
        return K.stored_bytes(evidence)
    return apply


def subject_digest(subject):
    try:
        return K.H(K.J(subject))
    except (K.Refused, TypeError, ValueError):
        return K.H(json.dumps(subject, sort_keys=True).encode("utf-8"))


def subject_change(subject):
    def change(evidence):
        evidence["subject"] = subject
        evidence["map"]["sh"] = subject_digest(subject)
    return evidence_change(change)


class CompanionMatrix:
    def __init__(self, report, fx, root, registry):
        self.report, self.root, self.registry = report, root, registry
        self.inventory = fx["evidence_companions"]
        self.rows = {row["id"]: row for row in self.inventory["registrations"]}
        self.vectors = fx["companion_vectors"]
        self.family = family_value_schema(root, OPERATION_FAMILY)
        self.cache = {}
        self.size = {"failing": 0, "neighbour": 0}

    def run(self, row, tier, vector=None, tamper=None):
        return reader_outcomes(self.registry, self.inventory, self.root, row, tier, self.vectors[row["id"]][tier] if vector is None else vector,
                               measure=matrix_measure, tamper=tamper)

    def base(self, row, tier):
        identity = (row["id"], tier)
        if identity not in self.cache:
            self.cache[identity] = self.run(row, tier)
        return self.cache[identity]

    def targets(self):
        out = []
        for row in self.inventory["registrations"]:
            if not registration_active(self.inventory, row["id"]):
                continue
            seen = set()
            for tier in self.vectors[row["id"]]:
                snapshot = tier_partition(row, tier)["snapshot"]
                if snapshot not in seen:
                    seen.add(snapshot)
                    out.append((row, tier))
        return out

    def signatures(self):
        chosen = {}
        for row, tier in self.targets():
            chosen.setdefault(frozenset(self.base(row, tier)), (row, tier))
        return sorted(chosen.values(), key=lambda item: (item[0]["id"], item[1]))

    def record(self, record, obligation, kind, row, tier, applicable, expected, outcomes, neighbour=None, legal_outcome="resolved", detail=None):
        row_id = "|".join((record, row["id"], tier, obligation, kind) + ((detail,) if detail else ()))
        chosen = {name: outcome for name, outcome in outcomes.items() if applicable(name)}
        self.report.ok(bool(chosen), "matrix " + row_id + " reaches an applicable reader")
        for reader, outcome in sorted(chosen.items()):
            MATRIX_ROWS.append([row_id, reader, outcome])
            self.size["failing"] += 1
            self.report.ok(outcome in expected, "matrix " + row_id + " at " + reader, expected=sorted(expected), actual=outcome)
        legal = self.base(row, tier) if neighbour is None else neighbour
        for reader in sorted(chosen):
            self.size["neighbour"] += 1
            self.report.equal(legal.get(reader), legal_outcome, "matrix " + row_id + " legal neighbour at " + reader)

    def legal(self, row, tier, vector):
        try:
            return self.run(row, tier, vector)["general recovery"] == "resolved"
        except K.Refused:
            return False

    def skip(self, record, obligation, kind, rule):
        self.report.ok(rule in MATRIX_SKIP_RULES, "matrix " + record + " " + obligation + " " + kind + " names a declared rule", rule=rule)
        MATRIX_SKIPS.setdefault((record, obligation), {})[kind] = rule

    def member_cases(self, record, document, paths, valid, emit, stored=True):
        for path in paths:
            name = path_name(path)
            if valid(at_path(document, path, remove=True)):
                self.skip(record, name, "missing", "optional")
            else:
                emit(name, "missing", lambda d, path=path: at_path(d, path, remove=True))
            for kind, bad in MATRIX_TYPES:
                if valid(at_path(document, path, bad)):
                    self.skip(record, name, kind, "admitted")
                else:
                    emit(name, kind, lambda d, path=path, bad=bad: at_path(d, path, bad))
            if not stored:
                self.skip(record, name, "duplicate", "in memory")
            elif isinstance(path[-1], int):
                self.skip(record, name, "duplicate", "position")
            else:
                emit(name, "duplicate", lambda d, path=path: with_duplicate(d, path[:-1], path[-1], MATRIX_UNOWNED))

    def stored_cases(self, emit):
        emit("missing", "absent", None, "absent from its store")
        for kind, bad in MATRIX_TYPES:
            emit(kind, "stored", bad, "stored as a bare " + type(bad).__name__ + " instead of bytes")
            emit(kind, "decoded", json.dumps(bad).encode("utf-8"), "stored bytes decode to a bare " + type(bad).__name__)
        emit("wrong type text", "stored", "{}", "stored as JSON text instead of bytes")
        emit("duplicate", "encoding", None, "a second byte encoding of the same record")

    def case(self, record, obligation, kind, row, tier, applicable, expected, vector=None, tamper=None, neighbour=None, detail=None):
        outcomes = self.run(row, tier, vector, tamper)
        legal = None
        if neighbour is not None and self.legal(row, tier, neighbour[0]):
            legal = dict(self.run(row, tier, *neighbour))
            for reader, outcome in sorted(legal.items()):
                if outcome != "resolved" and applicable(reader):
                    MATRIX_FALLBACKS.append(["|".join((record, row["id"], tier, obligation, kind)), reader, outcome])
                    legal[reader] = self.base(row, tier).get(reader)
        self.record(record, obligation, kind, row, tier, applicable, set(expected), outcomes, legal, detail=detail)

    def identity_members(self):
        for row, tier in self.targets():
            vector = self.vectors[row["id"]][tier]
            rules = current_rules(row["id"])
            spec = scoped_spec(rules.specs[row["admission"]], vector["record"].get("k") == "project")
            owners = rules.owners.get(row["admission"], {})
            for code in sorted(vector["record"]):
                record = vector["record"]
                without = {name: value for name, value in record.items() if name != code}
                proved = restated(vector, record=without) if code in spec["conditional"] else None
                legal = None
                if proved is not None and self.legal(row, tier, proved):
                    legal = (proved, None)
                self.case("admitted identity member", code, "missing", row, tier, ALL_READERS, MISSING_MEMBER_CODES,
                          tamper={"evidence": evidence_change(lambda e, code=code: e["map"].pop(code))}, neighbour=legal)
                for kind, bad in MATRIX_TYPES:
                    self.case("admitted identity member", code, kind, row, tier, ALL_READERS, {"non_scalar_member"},
                              tamper={"evidence": evidence_change(lambda e, code=code, bad=bad: e["map"].update({code: bad}))})
                domain = MEMBER_DOMAINS.get(code)
                if domain is not None:
                    other = [value for value in domain[0] if value != record[code]]
                    legal = None
                    if code == "ck" and other:
                        legal = (dict(vector, record=dict(record, ck=other[0])), None)
                    self.case("admitted identity member", code, "wrong owner", row, tier, ALL_READERS, {domain[1]},
                              tamper={"evidence": evidence_change(lambda e, code=code: e["map"].update({code: MATRIX_UNOWNED}))}, neighbour=legal)
                elif code in owners and not rules.member_valid(owners[code], MATRIX_UNOWNED):
                    path, _, pointer = owners[code].partition("#")
                    choices = [value for value in json_pointer(load_json(self.root, path), pointer).get("enum", []) if value != record[code]]
                    legal = (dict(vector, record=dict(record, **{code: choices[0]})), None) if choices else None
                    self.case("admitted identity member", code, "wrong owner", row, tier, ALL_READERS, {"member_owner_invalid"},
                              tamper={"evidence": evidence_change(lambda e, code=code: e["map"].update({code: MATRIX_UNOWNED}))}, neighbour=legal)
                self.case("admitted identity member", code, "duplicate", row, tier, ALL_READERS, {"duplicate_member"},
                          tamper={"evidence": lambda data, code=code: with_duplicate(json.loads(data), ("map",), code, MATRIX_UNOWNED)})
            self.case("admitted identity member", "sh", "missing", row, tier, ALL_READERS, MISSING_MEMBER_CODES | {"subject_mismatch"},
                      tamper={"evidence": evidence_change(lambda e: e["map"].pop("sh"))})
            for kind, bad in MATRIX_TYPES:
                self.case("admitted identity member", "sh", kind, row, tier, ALL_READERS, {"non_scalar_member"},
                          tamper={"evidence": evidence_change(lambda e, bad=bad: e["map"].update(sh=bad))})
            self.case("admitted identity member", "sh", "duplicate", row, tier, ALL_READERS, {"duplicate_member"},
                      tamper={"evidence": lambda data: with_duplicate(json.loads(data), ("map",), "sh", MATRIX_UNOWNED)})

    def identity_subjects(self):
        record = "admitted identity subject"
        for row, tier in self.targets():
            vector = self.vectors[row["id"]][tier]
            subject = vector["subject"]
            frame_index = 7 if subject[0] == "effect.v1" else 6
            tuples = subject_root_tuples(subject)
            for index in range(len(subject)):
                slot = "slot " + str(index)
                moved = copy.deepcopy(subject)
                del moved[index]
                self.case(record, slot, "missing", row, tier, ALL_READERS, SUBJECT_CODES, tamper={"evidence": subject_change(moved)})
                for kind, bad in MATRIX_TYPES:
                    moved = copy.deepcopy(subject)
                    moved[index] = bad
                    self.case(record, slot, kind, row, tier, ALL_READERS, SUBJECT_CODES, tamper={"evidence": subject_change(moved)})
                if index != 7:
                    self.skip(record, slot, "duplicate", "position")
            self.case(record, "slot 0", "missing", row, tier, ALL_READERS, {"subject_root_tag"}, tamper={"evidence": subject_change([])},
                      detail="a subject with no slot")
            if subject[0] == "rule.v1":
                moved = copy.deepcopy(subject)
                moved[4] = MATRIX_UNOWNED
                self.case(record, "slot 4", "wrong owner", row, tier, ALL_READERS, {"projection_mismatch"}, tamper={"evidence": subject_change(moved)},
                          detail="a durable rule action outside allow, ask and deny")
            other = "rule.v1" if subject[0] == "effect.v1" else "effect.v1"
            self.case(record, "slot 0", "wrong owner", row, tier, ALL_READERS, {"subject_root_tag"},
                      tamper={"evidence": subject_change([other] + copy.deepcopy(subject[1:]))}, detail="root tag of the other subject kind")
            for index, effect in enumerate(fields_effects(subject)):
                for position, pair in enumerate(effect[3]):
                    if not (isinstance(pair, list) and len(pair) == 2):
                        continue
                    field = "detail field " + str(pair[0])

                    def changed(change, index=index, position=position):
                        moved = copy.deepcopy(subject)
                        change(fields_effects(moved)[index][3], position)
                        return subject_change(moved)
                    dropped = copy.deepcopy(subject)
                    fields_effects(dropped)[index][3].pop(position)
                    if self.legal(row, tier, dict(vector, subject=dropped)):
                        self.skip(record, field, "missing", "optional")
                    else:
                        self.case(record, field, "missing", row, tier, ALL_READERS, SUBJECT_FIELD_CODES,
                                  tamper={"evidence": changed(lambda pairs, position: pairs.pop(position))})
                    for kind, bad in MATRIX_TYPES:
                        self.case(record, field, kind, row, tier, ALL_READERS, SUBJECT_FIELD_CODES,
                                  tamper={"evidence": changed(lambda pairs, position, bad=bad: pairs[position].__setitem__(1, bad))})
                    self.case(record, field, "duplicate", row, tier, ALL_READERS, {"duplicate_field_name"},
                              tamper={"evidence": changed(lambda pairs, position, name=pair[0]: pairs.insert(position, [name, ["s", MATRIX_UNOWNED]]))})
            if tuples:
                moved = copy.deepcopy(subject)
                moved[7][2].append(copy.deepcopy(tuples[0]))
                self.case(record, "slot 7", "duplicate", row, tier, ALL_READERS, {"duplicate_root_tuple"},
                          tamper={"evidence": subject_change(moved)}, detail="root tuple")
            target = subject[4] if subject[0] == "effect.v1" else None
            if isinstance(target, list) and len(target) == 3 and target[0] in ("file", "directory") and target[1] is not None:
                moved = copy.deepcopy(subject)
                moved[4][1] = "root-not-in-set"
                self.case(record, "slot 4", "crossed", row, tier, ALL_READERS, {"target_root_unbound"},
                          tamper={"evidence": subject_change(moved)}, detail="target root outside the root set")
            route = SUBJECT_ROUTE_CODES.get(row["context"], "projection_mismatch")
            for index, kind, bad in subject_shapes(subject):
                moved = copy.deepcopy(subject)
                moved[index] = bad
                self.case(record, "slot " + str(index), kind, row, tier, ALL_READERS, {subject_shape_code(subject, index, bad, route)},
                          tamper={"evidence": subject_change(moved)}, detail="a value of another subject shape")
            if subject[0] == "effect.v1":
                outside = next(domain for domain in OUTSIDE_DOMAINS if domain not in recipe_targets(row, recipe_class(row)))
                moved = copy.deepcopy(subject)
                moved[4][0] = outside
                self.case(record, "slot 4", "wrong owner", row, tier, ALL_READERS, {"owner_domain_mismatch" if route == "projection_mismatch" else route},
                          tamper={"evidence": subject_change(moved)}, detail="a target domain outside the row's recipe")
            if tuples:
                frame = subject[frame_index]
                for kind, bad in (("wrong shape extra", frame + ["matrix-text"]), ("wrong shape short", frame[:2]),
                                  ("tuples text", frame[:2] + ["matrix-text"]), ("tuples null", frame[:2] + [None])):
                    moved = copy.deepcopy(subject)
                    moved[frame_index] = copy.deepcopy(bad)
                    self.case(record, "slot " + str(frame_index), kind, row, tier, ALL_READERS, {"root_frame_shape"},
                              tamper={"evidence": subject_change(moved)}, detail="a root frame of another shape")
                second = copy.deepcopy(tuples[0])
                second[4] = str(second[4]) + "-matrix-second"
                ordered = sorted([copy.deepcopy(tuples[0]), second], key=K.J)
                legal = copy.deepcopy(subject)
                legal[frame_index][2] = copy.deepcopy(ordered)
                moved = copy.deepcopy(subject)
                moved[frame_index][2] = list(reversed(copy.deepcopy(ordered)))
                self.case(record, "slot " + str(frame_index), "unordered", row, tier, ALL_READERS, {"root_frame_noncanonical"},
                          vector=dict(vector, subject=moved), neighbour=(dict(vector, subject=legal), None),
                          detail="two grants at one root out of canonical order")
            if subject[0] == "rule.v1":
                leaf = next(leaf for name in sorted(self.vectors) for item in self.vectors[name].values() for leaf in protected_leaves(item["subject"]))
                for index, slot, good, bad, kind, code, detail in (
                        (3, "normalized_pattern", "git *", ["git *"], "wrong type", "projection_mismatch", " of another shape"),
                        (5, "target_restriction", ["file", None, "/x"], "file", "wrong type", "projection_mismatch", " of another shape"),
                        (5, "target_restriction", ["file", None, "/x"], ["file", None, copy.deepcopy(leaf)], "wrong owner", "protected_leaf_slot",
                         " holding a registered protected leaf at a position its registration does not name")):
                    applicable = [name for name in vector["subject_inapplicable"] if name != slot]
                    legal, moved = copy.deepcopy(subject), copy.deepcopy(subject)
                    legal[index], moved[index] = good, bad
                    self.case(record, "slot " + str(index), kind, row, tier, ALL_READERS, {code},
                              vector=dict(vector, subject=moved, subject_inapplicable=applicable),
                              neighbour=(dict(vector, subject=legal, subject_inapplicable=applicable), None),
                              detail="an applicable " + slot + detail)

    def evidence_records(self):
        for row, tier in self.signatures():
            vector = self.vectors[row["id"]][tier]
            evidence = json.loads(evidence_object(self.inventory, row, tier_partition(row, tier)["scope"], vector)[1])
            for member in EVIDENCE_MEMBERS:
                self.case("evidence record", member, "missing", row, tier, ALL_READERS, {"evidence_shape"},
                          tamper={"evidence": evidence_change(lambda e, member=member: e.pop(member))})
                for kind, bad in MATRIX_TYPES:
                    self.case("evidence record", member, kind, row, tier, ALL_READERS, {EVIDENCE_TYPE_CODES[member]},
                              tamper={"evidence": evidence_change(lambda e, member=member, bad=bad: e.update({member: bad}))})
                self.case("evidence record", member, "duplicate", row, tier, ALL_READERS, {"duplicate_member"},
                          tamper={"evidence": lambda data, member=member: with_duplicate(json.loads(data), (), member, MATRIX_UNOWNED)})
            other = next(name for name in sorted(self.rows) if name != row["id"] and registration_active(self.inventory, name))
            self.case("evidence record", "registration", "wrong owner", row, tier, ALL_READERS, {"registration_mismatch"},
                      tamper={"evidence": evidence_change(lambda e, other=other: e.update(registration=other))})
            scope = "application" if evidence["partition"] != "application" else "project"
            self.case("evidence record", "partition", "wrong owner", row, tier, ALL_READERS, {"registration_mismatch"},
                      tamper={"evidence": evidence_change(lambda e, scope=scope: e.update(partition=scope))})
            self.case("evidence record", "edition", "stale", row, tier, ALL_READERS, {"evidence_edition"},
                      tamper={"evidence": evidence_change(lambda e: e.update(edition=e["edition"] + ".superseded"))})
            donors = [name for name in self.vectors[row["id"]] if name != tier and
                      tier_partition(row, name)["scope"] == tier_partition(row, tier)["scope"]]
            if donors:
                donor = self.vectors[row["id"]][donors[0]]
                dfull = K.bind(donor["record"], donor["subject"])

                def crossed(e, donor=donor, dfull=dfull):
                    e.update(map=dfull, subject=donor["subject"], attestations=donor.get("attestations", []),
                             applicability=vector_applicability(donor))
                self.case("evidence record", "map", "crossed", row, tier, lambda name: not OPERATION_READERS(name),
                          {"key_map_mismatch", "owner_join_mismatch"}, tamper={"evidence": evidence_change(crossed)},
                          detail="with its subject and proofs from another tier")
                if any(OPERATION_READERS(name) for name in self.base(row, tier)):
                    ddata = evidence_object(self.inventory, row, tier_partition(row, donors[0])["scope"], donor)[1]

                    def swapped(stores, wrapper, ddata=ddata):
                        stores["content"][wrapper["record"]["content_sha256"]] = ddata
                    self.case("evidence record", "stored evidence", "crossed", row, tier, OPERATION_READERS,
                              {"snapshot_content_mismatch"}, tamper={"stores": swapped}, detail="another tier's evidence under the wrapper's commitment")

            def stored(kind, mode, value, detail, row=row, tier=tier):
                tamper = {"absent": {"content": lambda data: None}, "stored": {"content": lambda data: value},
                          "decoded": {"evidence": lambda data: value}, "encoding": {"evidence": reencoded}}[mode]
                self.case("evidence record", "stored evidence", kind, row, tier, ALL_READERS, STORED_EVIDENCE_CODES[mode], tamper=tamper,
                          detail=detail)
            self.stored_cases(stored)

    def companion_joins(self):
        for row, tier in self.signatures():
            if not any(JOINED_READERS(name) for name in self.base(row, tier)):
                continue
            for part, members in (("owners", OWNER_JOIN_MEMBERS), ("snapshots", STORAGE_BINDING_MEMBERS)):
                for member in members:
                    code = OWNER_JOIN_CODES[member] if part == "owners" or member != "registration" else "storage_binding_invalid"

                    def resealed_binding(joins, part=part, member=member, value=None, remove=False):
                        holder = joins[part][(row["id"], tier)]
                        if remove:
                            holder.pop(member)
                        else:
                            holder[member] = value
                        if part == "snapshots":
                            joins["owners"][(row["id"], tier)]["snapshot_ref"] = K.H(stored_form(holder))
                    codes = {code} | ({"snapshot_join_unresolved"} if (part, member) == ("snapshots", "evidence_ref") else set())
                    self.case("companion join", part + "." + member, "missing", row, tier, JOINED_READERS, codes,
                              tamper={"joins": lambda joins, f=resealed_binding: f(joins, remove=True)})
                    for kind, bad in MATRIX_TYPES:
                        self.case("companion join", part + "." + member, kind, row, tier, JOINED_READERS, codes,
                                  tamper={"joins": lambda joins, f=resealed_binding, bad=bad: f(joins, value=bad)})
                    self.skip("companion join", part + "." + member, "duplicate", "in memory")
                holder_codes = JOIN_HOLDER_CODES[part]
                self.case("companion join", part, "missing", row, tier, JOINED_READERS, holder_codes["missing"],
                          tamper={"joins": lambda joins, part=part: joins[part].pop((row["id"], tier))})
                for kind, bad in MATRIX_TYPES:
                    self.case("companion join", part, kind, row, tier, JOINED_READERS, holder_codes["type"],
                              tamper={"joins": lambda joins, part=part, bad=bad: joins[part].__setitem__((row["id"], tier), bad)})
                self.skip("companion join", part, "duplicate", "in memory")

            def drop_log(joins):
                joins["log"][:] = [entry for entry in joins["log"] if entry[1:] != [row["id"], tier]]
            self.case("companion join", "log", "missing", row, tier, JOINED_READERS, {"commit_order"}, tamper={"joins": drop_log})
            for kind, bad in MATRIX_TYPES:
                self.case("companion join", "log", kind, row, tier, JOINED_READERS, {"commit_order"},
                          tamper={"joins": lambda joins, bad=bad: joins["log"].__setitem__(0, bad)}, detail="entry")
            other = next(name for name in sorted(self.rows) if name != row["id"])
            self.case("companion join", "owners.registration", "wrong owner", row, tier, JOINED_READERS, {"registration_mismatch"},
                      tamper={"joins": lambda joins, other=other: joins["owners"][(row["id"], tier)].update(registration=other)})

            def other_snapshot_record(joins):
                holder = joins["snapshots"][(row["id"], tier)]
                holder["record"] = next(name for name in SNAPSHOT_RECORD_KINDS if name != holder["record"])
                joins["owners"][(row["id"], tier)]["snapshot_ref"] = K.H(stored_form(holder))
            self.case("companion join", "snapshots.record", "wrong owner", row, tier, JOINED_READERS, {"partition_mismatch"},
                      tamper={"joins": other_snapshot_record})
            def superseded(joins):
                holder = joins["snapshots"][(row["id"], tier)]
                joins["owners"][(row["id"], tier)]["snapshot_ref"] = K.H(stored_form(dict(holder, evidence_ref="0" * 64)))
            self.case("companion join", "owners.snapshot_ref", "stale", row, tier, JOINED_READERS, {"storage_binding_mismatch"},
                      tamper={"joins": superseded})
            self.case("companion join", "log", "duplicate", row, tier, JOINED_READERS, {"commit_order"},
                      tamper={"joins": lambda joins: joins["log"].append(list(joins["log"][0]))})
            donor = next(other for other in self.vectors[row["id"]] if other != tier)
            dvector = self.vectors[row["id"]][donor]
            dkey = K.key(K.bind(dvector["record"], dvector["subject"]))[2]
            self.case("companion join", "owners.key", "crossed", row, tier, JOINED_READERS, {"key_map_mismatch"},
                      tamper={"joins": lambda joins, dkey=dkey: joins["owners"][(row["id"], tier)].update(key=dkey)})
            for readers, codes in ((applies_to("general recovery"), {"evidence_integrity"}), (COPY_READERS, {"snapshot_join_unresolved"})):
                if not any(readers(name) for name in self.base(row, tier)):
                    continue
                self.case("companion join", "snapshots.evidence_ref", "crossed", row, tier, readers, codes,
                          tamper={"content": evidence_change(lambda e: e.update(edition=e["edition"] + ".other"))},
                          detail="stored evidence bytes that do not hash to the reference")

            def other_partition(joins):
                holder = joins["snapshots"][(row["id"], tier)]
                holder["partition"] = next(name for name in ("project", "application", "operation") if name != holder["partition"])
                joins["owners"][(row["id"], tier)]["snapshot_ref"] = K.H(stored_form(holder))
            self.case("companion join", "snapshots.partition", "wrong owner", row, tier, JOINED_READERS, {"partition_mismatch"},
                      tamper={"joins": other_partition})

    def activation(self):
        for row, tier in self.signatures():
            name = row["id"]
            other = next(item for item in sorted(self.rows) if item != name)

            def case(obligation, kind, change, detail=None, row=row, tier=tier):
                def apply(inventory):
                    change(inventory["activation_log"])
                    return inventory
                self.case("registration activation", obligation, kind, row, tier, ALL_READERS, {"registration_inactive"},
                          tamper={"inventory": apply}, detail=detail)

            def drop_all(log, name=name):
                log[:] = [entry for entry in log if entry[1:] != [name]]
            for event, partner in (("companion", "storage_binding"), ("storage_binding", "producer"), ("producer", "storage_binding")):
                obligation = event + " event"

                def at(log, event=event, name=name):
                    return log.index([event, name])

                def swap(log, event=event, partner=partner, name=name):
                    first, second = log.index([event, name]), log.index([partner, name])
                    log[first], log[second] = log[second], log[first]
                case(obligation, "missing", lambda log, at=at: log.pop(at(log)))
                for kind, bad in MATRIX_TYPES:
                    case(obligation, kind, lambda log, at=at, bad=bad: log.__setitem__(at(log), bad))
                case(obligation, "duplicate", lambda log, at=at, event=event, name=name: log.insert(at(log), [event, name]))
                case(obligation, "wrong owner", lambda log, at=at, event=event, other=other: log.__setitem__(at(log), [event, other]))
                case(obligation, "crossed", swap, detail="order against the " + partner + " event")
            case("companion event", "missing", drop_all, detail="every event of the registration")

    def operation_wrappers(self):
        def valid(wrapper):
            return not operation_errors(self.registry, self.family, wrapper)
        for row, tier in self.signatures():
            if not any(OPERATION_READERS(name) for name in self.base(row, tier)):
                continue
            vector = self.vectors[row["id"]][tier]
            full, _, digest = evidence_object(self.inventory, row, "operation", vector)
            wrapper = operation_snapshot(row, full, digest, owner_id(row["id"]), self.inventory)
            paths = list(leaf_paths(wrapper)) + [("record", "source_revisions", 0, name) for name in sorted(wrapper["record"]["source_revisions"][0])]

            def emit(obligation, kind, mutate, row=row, tier=tier):
                self.case("operation record", obligation, kind, row, tier, OPERATION_READERS,
                          {"duplicate_member"} if kind == "duplicate" else {"snapshot_invalid"}, tamper={"wrapper": mutate})
            self.member_cases("operation record", wrapper, paths, valid, emit)
            other = next(name for name in sorted(self.inventory["operation_owners"]) if name != row["id"])
            for path, value, code in ((("schema_id",), MATRIX_UNOWNED, "snapshot_invalid"),
                                      (("record", "registration"), other, "registration_mismatch"),
                                      (("record", "owner_namespace"), "matrix.other", "key_mismatch")):
                changed = at_path(wrapper, path, value)
                self.case("operation record", path_name(path), "wrong owner", row, tier, OPERATION_READERS, {code, "snapshot_invalid"},
                          tamper={"wrapper": lambda w, changed=changed: changed})
            stale = copy.deepcopy(wrapper)
            stale["record"]["source_revisions"][0]["schema_id"] = self.inventory["edition"] + ".superseded"
            self.case("operation record", "record/source_revisions/0/schema_id", "stale", row, tier, OPERATION_READERS, {"evidence_ref_unbound"},
                      tamper={"wrapper": lambda w, stale=stale: stale})

            def second(stores, original):
                twin = copy.deepcopy(original)
                twin["record"]["snapshot_id"] = "PSO-twin"
                stores["project"][operation_key(twin)] = K.stored_bytes(twin)
            self.case("operation record", "stored operation record", "duplicate", row, tier, OWNER_ID_READERS, {"snapshot_ambiguous"},
                      tamper={"stores": second}, detail="a second record for the same owner id")

            def stored(kind, mode, value, detail, row=row, tier=tier):
                def change(stores, original):
                    name = operation_key(original)
                    if mode == "absent":
                        stores["project"].pop(name)
                    else:
                        stores["project"][name] = reencoded(stores["project"][name]) if mode == "encoding" else value
                self.case("operation record", "stored operation record", kind, row, tier, OPERATION_READERS, STORED_OPERATION_CODES[mode],
                          tamper={"stores": change}, detail=detail)
            self.stored_cases(stored)
            for path in (("record", "thread_id"), ("record", "run_id")):
                current = read_path(wrapper, path)
                changed = at_path(wrapper, path, "matrix-other" if current is None else current + "-other")
                self.case("operation record", path_name(path), "crossed", row, tier, OPERATION_READERS, {"owner_join_mismatch"},
                          tamper={"wrapper": lambda w, changed=changed: changed})

    def owner_joins(self):
        for name, declared in sorted(self.inventory["operation_owners"].items()):
            row = self.rows[name]
            if not registration_active(self.inventory, name):
                continue
            for join in registered_joins(declared):
                vector = join_vector(self.vectors[name]["operation.readable"], join)
                tier = "operation.readable"
                reader = "operation read by owner join" + (" when " + join["when"] if "when" in join else "")
                only = (lambda reader: lambda name: name == reader)(reader)
                obligation = join_field_name(join) + (" (" + join["when"] + ")" if "when" in join else "") + (
                    " action " + join["action"] if "action" in join else "")
                legal = self.run(row, tier, vector)
                validator = join_validator(self.registry, join, "record")
                field = tuple(part.replace("~1", "/").replace("~0", "~") for part in join["field"].strip("/").split("/"))

                def run(change, expected, kind, item, legal=legal, vector=vector, row=row, tier=tier, only=only, obligation=obligation, join=join):
                    outcomes = self.run(row, tier, vector, {"join": lambda used, record, full: change(used, record, full) if used == join else record})
                    self.record("owner join record", obligation, kind, row, tier, only, set(expected), outcomes, legal, detail=item)
                run(lambda join, record, full, field=field: at_path(record, field, remove=True), {"owner_record_invalid"}, "missing", "field")
                run(lambda join, record, full: json_pointer(record, join["field"]), {"owner_record_invalid", "owner_join_invalid"}, "missing",
                    "complete owner record")
                foreign = next(((other, item) for other, other_declared in sorted(self.inventory["operation_owners"].items())
                                for item in registered_joins(other_declared) if item.get("record") != join.get("record")), None)
                if foreign is not None:
                    fvector = join_vector(self.vectors[foreign[0]]["operation.readable"], foreign[1])
                    ffull = K.bind(fvector["record"], fvector["subject"])
                    frecord = owner_join_record(foreign[1], owner_id(foreign[0]), ffull, K.key(ffull)[2], ffull["s"])
                    run(lambda join, record, full, frecord=frecord: copy.deepcopy(frecord), {"owner_record_invalid", "owner_join_mismatch"},
                        "wrong owner", "record of " + foreign[0] + " " + join_field_name(foreign[1]))
                for kind, bad in MATRIX_TYPES:
                    run(lambda join, record, full, field=field, bad=bad: at_path(record, field, bad), {"owner_record_invalid"}, kind, "field")
                if "target" in join:
                    moved = copy.deepcopy(vector["subject"])
                    moved[4][1] = MATRIX_UNOWNED
                    for pair in fields_effects(moved)[0][3]:
                        if pair[0] == "target":
                            pair[1] = ["s", MATRIX_UNOWNED]
                    outcomes = self.run(row, tier, vector, {"evidence": subject_change(moved)})
                    self.record("owner join record", obligation, "wrong owner", row, tier, only, {"owner_join_mismatch"}, outcomes, legal,
                                detail="an admitted target outside the join's target pattern")
                for part, pointer in bound_pointers(join):
                    def crossed(join, record, full, pointer=pointer):
                        return crossed_record(self.registry, join, record, pointer, json_pointer(record, pointer), full)[0]
                    run(crossed, {"owner_join_mismatch", "owner_record_invalid"}, "crossed", part + " " + pointer)
                for first, second in sorted(join.get("record_binds", {}).items()):
                    def unbound(join, record, full, first=first):
                        current = json_pointer(record, first)
                        variants = []
                        for value in crossing_values(current):
                            changed = copy.deepcopy(record)
                            set_pointer(changed, first, value)
                            variants.append(changed)
                        return next((item for item in variants if validator.is_valid(item)), variants[0])
                    run(unbound, {"owner_record_inconsistent", "owner_record_invalid"}, "crossed", "record bind " + first)
                if "states" in join:
                    pointer, allowed = next(iter(join["states"].items()))
                    for state in STATE_CANDIDATES:
                        if state in allowed:
                            continue
                        def staled(join, record, full, pointer=pointer, state=state):
                            changed = copy.deepcopy(record)
                            set_pointer(changed, pointer, state)
                            return changed
                        probe = staled(join, owner_join_record(join, owner_id(name), K.bind(vector["record"], vector["subject"]),
                                                               K.key(K.bind(vector["record"], vector["subject"]))[2], vector["record"]["s"]), None)
                        if validator.is_valid(probe):
                            run(staled, {"owner_record_state"}, "stale", "state " + state)
                if "receipt" in join:
                    pointer = join["receipt"]

                    def no_receipt(stores, join, record):
                        stores["receipts"] = {}
                        return stores
                    outcomes = self.run(row, tier, vector, {"receipt": no_receipt})
                    self.record("owner join record", obligation + " receipt", "missing", row, tier, only, {"override_receipt_missing"}, outcomes, legal,
                                detail="no receipt for the override")
                    for kind, bad in MATRIX_TYPES + (("wrong type list", sorted(join["receipt_binds"])),):
                        def whole_receipt(stores, join, record, bad=bad):
                            stores["receipts"][json_pointer(record, join["receipt"])] = copy.deepcopy(bad)
                            return stores
                        outcomes = self.run(row, tier, vector, {"receipt": whole_receipt})
                        self.record("owner join record", obligation + " receipt", kind, row, tier, only, {"override_receipt_invalid"}, outcomes,
                                    legal, detail="the whole receipt")
                    for member in sorted(join["receipt_binds"]):
                        def untyped_receipt(stores, join, record, member=member):
                            stores["receipts"][json_pointer(record, join["receipt"])].pop(member)
                            return stores
                        outcomes = self.run(row, tier, vector, {"receipt": untyped_receipt})
                        self.record("owner join record", obligation + " receipt", "missing", row, tier, only, {"override_receipt_invalid"}, outcomes,
                                    legal, detail=member)
                        for kind, bad in MATRIX_TYPES:
                            def typed_receipt(stores, join, record, member=member, bad=bad):
                                receipt = stores["receipts"][json_pointer(record, join["receipt"])]
                                receipt[member] = bad
                                return stores
                            outcomes = self.run(row, tier, vector, {"receipt": typed_receipt})
                            self.record("owner join record", obligation + " receipt", kind, row, tier, only,
                                        {"override_receipt_invalid"}, outcomes, legal, detail=member)

                        def crossed_receipt(stores, join, record, member=member):
                            receipt = stores["receipts"][json_pointer(record, join["receipt"])]
                            receipt[member] = receipt[member] + "-other" if isinstance(receipt[member], str) else MATRIX_UNOWNED
                            return stores
                        outcomes = self.run(row, tier, vector, {"receipt": crossed_receipt})
                        self.record("owner join record", obligation + " receipt", "crossed", row, tier, only,
                                    {"override_receipt_mismatch", "override_receipt_invalid"}, outcomes, legal, detail=member)

    def plugin_invocations(self):
        for row, tier in self.targets():
            if not any(PLUGIN_READERS(name) for name in self.base(row, tier)):
                continue
            for member in INVOCATION_MEMBERS:
                self.case("plugin invocation", member, "missing", row, tier, PLUGIN_READERS, {"invocation_invalid"},
                          tamper={"invocation": lambda e, member=member: {k: v for k, v in e.items() if k != member}})
                for kind, bad in MATRIX_TYPES:
                    self.case("plugin invocation", member, kind, row, tier, PLUGIN_READERS, {"invocation_invalid"},
                              tamper={"invocation": lambda e, member=member, bad=bad: dict(e, **{member: bad})})
            self.case("plugin invocation", "invocation", "missing", row, tier, PLUGIN_READERS, {"invocation_invalid"},
                      tamper={"invocation": lambda e: None})
            for kind, bad in MATRIX_TYPES + (("wrong type list", list(INVOCATION_MEMBERS)),):
                self.case("plugin invocation", "invocation", kind, row, tier, PLUGIN_READERS, {"invocation_invalid"},
                          tamper={"invocation": lambda e, bad=bad: bad})
            self.skip("plugin invocation", "invocation", "duplicate", "in memory")
            for member in ("plugin_id", "tool_name"):
                self.case("plugin invocation", member, "crossed", row, tier, PLUGIN_READERS, {"invocation_mismatch"},
                          tamper={"invocation": lambda e, member=member: dict(e, **{member: e[member] + "-other"})})
            other = next(name for name in sorted(self.inventory["operation_owners"]) if name != row["id"])
            self.case("plugin invocation", "invocation_id", "wrong owner", row, tier, PLUGIN_READERS, {"snapshot_missing"},
                      tamper={"invocation": lambda e, other=other: dict(e, invocation_id=owner_id(other))})
            self.case("plugin invocation", "invocation_id", "stale", row, tier, PLUGIN_READERS, {"snapshot_missing"},
                      tamper={"invocation": lambda e: dict(e, invocation_id=e["invocation_id"] + "-superseded")})
            binds = applies_to("operation read by owner join when a plugin overrides")
            if any(binds(name) for name in self.base(row, tier)):
                subject = copy.deepcopy(self.vectors[row["id"]][tier]["subject"])
                subject[4][1] = MATRIX_UNOWNED
                for pair in fields_effects(subject)[0][3]:
                    if pair[0] == "target":
                        pair[1] = ["s", MATRIX_UNOWNED]
                self.case("plugin invocation", "plugin_id", "wrong owner", row, tier, binds, {"owner_record_invalid"},
                          tamper={"evidence": subject_change(subject)}, detail="an admitted target that names no plugin and permission")

    def node_snapshots(self):
        uri, pointer = SNAPSHOT_SCHEMAS["permission_snapshot_record.v1"]

        def valid(snapshot):
            return not owner_errors(self.registry, uri, pointer, snapshot)
        for row, tier in self.signatures():
            if not any(COPY_READERS(name) for name in self.base(row, tier)):
                continue
            vector = self.vectors[row["id"]][tier]
            full, _, digest = evidence_object(self.inventory, row, "project", vector)
            snapshot = project_snapshot(full, digest, K.key(full)[2], node_id=full["n"], subject=vector["subject"])
            def emit(obligation, kind, mutate, row=row, tier=tier):
                if kind != "duplicate":
                    self.case("node snapshot record", obligation, kind, row, tier, COPY_READERS, {"snapshot_invalid"}, tamper={"snapshot": mutate})
                    return

                def custody_copy(custody, current):
                    custody["snapshots"][snapshot_store_key(current)] = mutate(current)
                self.case("node snapshot record", obligation, kind, row, tier, COPY_READERS, {"snapshot_copy_mismatch"},
                          tamper={"custody": custody_copy}, detail="in the stored custody copy")
            self.member_cases("node snapshot record", snapshot, list(leaf_paths(snapshot)), valid, emit)

            def stored(kind, mode, value, detail, row=row, tier=tier):
                def change(custody, current):
                    name = snapshot_store_key(current)
                    if mode == "absent":
                        custody["snapshots"].pop(name)
                    else:
                        custody["snapshots"][name] = reencoded(custody["snapshots"][name]) if mode == "encoding" else value
                self.case("node snapshot record", "stored snapshot copy", kind, row, tier, COPY_READERS, STORED_SNAPSHOT_CODES[mode],
                          tamper={"custody": change}, detail=detail)
            self.stored_cases(stored)
            self.case("node snapshot record", "schema_id", "wrong owner", row, tier, COPY_READERS, {"snapshot_invalid"},
                      tamper={"snapshot": lambda s: dict(s, schema_id=MATRIX_UNOWNED)})
            self.case("node snapshot record", "integrity_sha256", "stale", row, tier, COPY_READERS, {"snapshot_integrity_mismatch"},
                      tamper={"snapshot": lambda s: dict(s, captured_at_utc="2026-11-05T12:00:00Z")})

            def other_attempt(custody, current):
                custody["events"][current["source_event_ref"]]["attempt_id"] = "A2"
            self.case("node snapshot record", "source_event_ref", "stale", row, tier, COPY_READERS, {"snapshot_lineage_mismatch"},
                      tamper={"custody": other_attempt}, detail="event of another attempt")

            def second_copy(custody, current):
                custody["snapshots"][snapshot_store_key(current)] = K.stored_bytes(resealed(current, captured_at_utc="2026-11-05T12:00:00Z"))
            self.case("node snapshot record", "stored snapshot copy", "duplicate", row, tier, COPY_READERS, {"snapshot_copy_mismatch"},
                      tamper={"custody": second_copy}, detail="a second copy under the same key")
            crossings = [((field,), "snapshot_identity_mismatch") for field, _ in SNAPSHOT_IDENTITY]
            crossings += [(((container,) if container else ()) + (field,), "snapshot_context_mismatch") for container, field, _ in SNAPSHOT_DIMENSIONS]
            crossings += [(("runtime_identity_context", field), "snapshot_context_mismatch") for field, member in SNAPSHOT_PLATFORMS if member in full]
            crossings += [(("approval_scope_key",), "copy_mismatch")]
            donor = next(self.vectors[row["id"]][other] for other in self.vectors[row["id"]] if other != tier)
            donor_key = K.key(K.bind(donor["record"], donor["subject"]))[2]
            for path, code in crossings:
                current = read_path(snapshot, path)
                candidates = [value for value in (donor_key, "matrix-other", "local", "remote", "required", "none", "not_applicable")
                              if not same_values((value,), (current,))]
                changed = next((at_path(snapshot, path, value) for value in candidates if valid(at_path(snapshot, path, value))), None)
                if changed is None:
                    continue
                self.case("node snapshot record", path_name(path), "crossed", row, tier, COPY_READERS,
                          {code, "snapshot_lineage_mismatch"} if path[0] in SNAPSHOT_LINEAGE else {code},
                          tamper={"snapshot": lambda s, changed=changed: resealed(changed)})
            for container, field in SNAPSHOT_UNPROJECTED:
                path = ((container,) if container else ()) + (field,)
                self.case("node snapshot record", path_name(path), "wrong owner", row, tier, COPY_READERS, {"snapshot_context_unverified"},
                          tamper={"snapshot": lambda s, path=path: resealed(at_path(s, path, "matrix-unprojected"))})
            platforms = copy.deepcopy(vector)
            platforms["record"].update({member: "local" for _, member in SNAPSHOT_PLATFORMS})
            platforms["inapplicable"] = producer_applicability(row, platforms["record"], platforms["subject"])["members"]
            self.report.ok(self.legal(row, tier, platforms), "matrix node snapshot record " + row["id"] + " " + tier
                           + " evidence that records both platforms is admitted")
            for field, _ in SNAPSHOT_PLATFORMS:
                self.case("node snapshot record", "runtime_identity_context/" + field, "crossed", row, tier, COPY_READERS,
                          {"snapshot_context_mismatch"}, vector=platforms,
                          tamper={"snapshot": lambda s, field=field: resealed(at_path(s, ("runtime_identity_context", field), "remote"))},
                          neighbour=(platforms, None), detail="evidence that records both platforms")

    def executor_units(self):
        def valid_context(context):
            return not owner_errors(self.registry, EXECUTOR_SCHEMA, "", context)
        uri, pointer = SNAPSHOT_SCHEMAS["permission_snapshot_record.application.v1"]

        def valid_snapshot(snapshot):
            return not owner_errors(self.registry, uri, pointer, snapshot)
        for row, tier in self.targets():
            if not any(EXECUTOR_READERS(name) for name in self.base(row, tier)):
                continue
            vector = self.vectors[row["id"]][tier]
            full, _, digest = evidence_object(self.inventory, row, tier_partition(row, tier)["scope"], vector)
            context = executor_context(self.root, full, K.key(full)[2], "PSA1")
            snapshot = application_snapshot(full, digest, "PSA1", "T-admitting")
            def unit_emit(record, tamper_key, codes, row=row, tier=tier):
                def emit(obligation, kind, mutate):
                    self.case(record, obligation, kind, row, tier, EXECUTOR_READERS, {"duplicate_member"} if kind == "duplicate" else codes,
                              tamper={tamper_key: mutate})
                return emit

            def unit_stored(record, obligation, key_of, codes, row=row, tier=tier):
                def stored(kind, mode, value, detail):
                    def change(stores, context, snapshot):
                        name = key_of(context, snapshot)
                        if mode == "absent":
                            stores["application"].pop(name)
                        else:
                            stores["application"][name] = reencoded(stores["application"][name]) if mode == "encoding" else value
                    self.case(record, obligation, kind, row, tier, EXECUTOR_READERS, codes[mode], tamper={"unit_stores": change}, detail=detail)
                return stored
            self.member_cases("Executor unit context", context, list(leaf_paths(context)), valid_context,
                              unit_emit("Executor unit context", "context", {"owner_record_invalid"}))
            for name in UNIT_LINKS:
                if name in context:
                    continue
                self.skip("Executor unit context", name, "missing", "optional")
                self.skip("Executor unit context", name, "duplicate", "absent")
                for kind, bad in MATRIX_TYPES:
                    self.case("Executor unit context", name, kind, row, tier, EXECUTOR_READERS, {"owner_record_invalid"},
                              tamper={"context": lambda c, name=name, bad=bad: dict(c, **{name: bad})})
            snapshot_paths = list(leaf_paths(snapshot)) + [("record", "source_revisions", 0, name)
                                                           for name in sorted(snapshot["record"]["source_revisions"][0])]
            self.member_cases("Executor application snapshot", snapshot, snapshot_paths, valid_snapshot,
                              unit_emit("Executor application snapshot", "application_snapshot", APPLICATION_SNAPSHOT_CODES))
            self.stored_cases(unit_stored("Executor unit context", "stored unit context", lambda c, s: unit_key(c["execution_unit_id"]),
                                          STORED_UNIT_CODES))
            self.stored_cases(unit_stored("Executor application snapshot", "stored application snapshot",
                                          lambda c, s: application_snapshot_key(s), STORED_APPLICATION_CODES))
            for field in ("run_id", "node_id", "attempt_id"):
                self.case("Executor unit admission", field, "missing", row, tier, EXECUTOR_READERS, {"admission_mismatch"},
                          tamper={"admission": lambda a, field=field: {k: v for k, v in a.items() if k != field}})
                for kind, bad in MATRIX_TYPES:
                    self.case("Executor unit admission", field, kind, row, tier, EXECUTOR_READERS, {"admission_mismatch"},
                              tamper={"admission": lambda a, field=field, bad=bad: dict(a, **{field: bad})})
            for field in ("run_id", "node_id", "attempt_id"):
                self.case("Executor unit context", field, "crossed", row, tier, EXECUTOR_READERS, {"admission_mismatch"},
                          tamper={"context": lambda c, field=field: dict(c, **{field: c[field] + "-other"})})
            for path, code in ((("execution_role",), "owner_join_mismatch"), (("operational_identity", "identity_id"), "owner_join_mismatch"),
                               (("thread_id",), "applicability_mismatch")):
                current = context.get(path[0]) if len(path) == 1 else read_path(context, path)
                options = [value for value in ("node_worker", "controller", "reviewer", "matrix-other", "T-other") if value != current]
                changed = next((at_path(context, path, value) for value in options if valid_context(at_path(context, path, value))), None)
                if changed is not None:
                    self.case("Executor unit context", path_name(path), "crossed", row, tier, EXECUTOR_READERS, {code},
                              tamper={"context": lambda c, changed=changed: changed})
            self.case("Executor unit context", "project_id", "wrong owner", row, tier, EXECUTOR_READERS, {"project_linked_unit", "owner_record_invalid"},
                      tamper={"context": lambda c: dict(c, project_id="P")})
            self.case("Executor unit context", "permission_snapshot_id", "stale", row, tier, EXECUTOR_READERS, {"scope_unselected"},
                      tamper={"context": lambda c: dict(c, permission_snapshot_id="PSA0")})
            accounts = {}
            for binding in ("none", "preferred"):
                accounts[binding] = copy.deepcopy(vector)
                accounts[binding]["record"].update(rb=binding, ra="acct-matrix")
                accounts[binding]["inapplicable"] = producer_applicability(row, accounts[binding]["record"], accounts[binding]["subject"])["members"]
            self.report.ok(self.legal(row, tier, accounts["none"]) and self.legal(row, tier, accounts["preferred"]),
                           "matrix Executor unit context " + row["id"] + " " + tier + " evidence with an account ID is admitted beside either binding")
            self.case("Executor unit context", "requested_account_id", "crossed", row, tier, EXECUTOR_READERS, {"applicability_mismatch"},
                      vector=accounts["none"], tamper={"context": lambda c: dict(c, requested_account_id="acct-matrix")},
                      neighbour=(accounts["preferred"], {"context": lambda c: dict(c, requested_account_id="acct-matrix",
                                                                                      requested_account_binding="preferred")}),
                      detail="an account ID beside binding none, which names no concrete account (CV:680)")
            self.case("Executor application snapshot", "scope/server_id", "crossed", row, tier, EXECUTOR_READERS, {"scope_mismatch"},
                      tamper={"application_snapshot": lambda s: dict(s, scope=dict(s["scope"], server_id=s["scope"]["server_id"] + "-other"))},
                      detail="the wrapper scope differs from the record scope")
            self.case("Executor application snapshot", "record/content_sha256", "crossed", row, tier, EXECUTOR_READERS,
                      {"snapshot_content_mismatch"}, tamper={"content": lambda data: bytes(data) + b" "},
                      detail="evidence bytes changed after the digest")
            self.case("Executor application snapshot", "record/source_revisions/0/owner_ref", "wrong owner", row, tier, EXECUTOR_READERS,
                      {"evidence_ref_unbound"}, tamper={"application_snapshot": lambda s: at_path(s, ("record", "source_revisions", 0, "owner_ref"),
                                                                                                    "AS-EC-01")})
            for field in ("run_id", "node_id"):
                self.case("Executor unit admission", field, "crossed", row, tier, EXECUTOR_READERS, {"admission_mismatch"},
                          tamper={"admission": lambda a, field=field: dict(a, **{field: a[field] + "-other"})})
            self.case("Executor unit admission", "attempt_id", "stale", row, tier, EXECUTOR_READERS, {"admission_mismatch"},
                      tamper={"admission": lambda a: dict(a, attempt_id=a["attempt_id"] + "-superseded")})
            self.case("Executor unit admission", "execution_unit_id", "wrong owner", row, tier, EXECUTOR_READERS, {"unit_missing"},
                      tamper={"admission": lambda a: dict(a, execution_unit_id="unit-other")})
            self.case("Executor application snapshot", "record/content_sha256", "stale", row, tier, EXECUTOR_READERS, {"snapshot_content_mismatch"},
                      tamper={"application_snapshot": lambda s: at_path(s, ("record", "content_sha256"), "0" * 64)})
            self.case("Executor application snapshot", "record/run_id", "crossed", row, tier, EXECUTOR_READERS, {"owner_join_mismatch"},
                      tamper={"application_snapshot": lambda s: at_path(s, ("record", "run_id"), s["record"]["run_id"] + "-other")})
            for kind, bad in MATRIX_TYPES:
                self.case("Executor unit admission", "execution_unit_id", kind, row, tier, EXECUTOR_READERS, {"unit_missing"},
                          tamper={"admission": lambda a, bad=bad: dict(a, execution_unit_id=bad)})
            self.case("Executor unit admission", "execution_unit_id", "missing", row, tier, EXECUTOR_READERS, {"unit_missing"},
                      tamper={"admission": lambda a: {k: v for k, v in a.items() if k != "execution_unit_id"}})

    def chat_asks(self):
        row = self.rows[SESSION_REGISTRATION]
        uri = CHAT_PROJECT_SCHEMA

        def valid(wrapper):
            return not owner_errors(self.registry, uri, "/$defs/ChatToolApprovalStorageProjectV1", wrapper)
        for tier in ("operation.readable",):
            vector = self.vectors[row["id"]][tier]
            full, data, digest = evidence_object(self.inventory, row, "operation", vector)
            wrapper = chat_ask_record(full, digest)
            base_stores = {"project": {}, "application": {}, "content": {digest: data}}
            key = commit_chat_ask(base_stores, wrapper, full, vector["subject"])

            def outcomes(change=None, use_key=key, change_stores=None):
                stores = copy.deepcopy(base_stores)
                if change is not None:
                    stores["project"][key] = stored_form(change(copy.deepcopy(wrapper)))
                if change_stores is not None:
                    change_stores(stores)
                return {"chat ask read": matrix_measure(lambda: recover_chat_ask(self.registry, self.inventory, stores, row, tier, use_key))}
            legal = outcomes()
            only = applies_to("chat ask read")

            def case(obligation, kind, expected, detail=None, **arguments):
                self.record("chat ask record", obligation, kind, row, tier, only, set(expected), outcomes(**arguments), legal, detail=detail)
            self.member_cases("chat ask record", wrapper, list(leaf_paths(wrapper)), valid,
                              lambda obligation, kind, mutate: case(obligation, kind, {"duplicate_member"} if kind == "duplicate"
                                                                    else {"owner_record_invalid"}, change=mutate))

            def stored(kind, mode, value, detail):
                def change(stores):
                    if mode == "absent":
                        stores["project"].pop(key)
                    else:
                        stores["project"][key] = reencoded(stores["project"][key]) if mode == "encoding" else value
                case("stored chat ask", kind, STORED_CHAT_CODES[mode], detail=detail, change_stores=change)
            self.stored_cases(stored)

            def journal(kind, mode, value, detail):
                def change(stores):
                    names = [name for name in stores["project"] if name.startswith(REQUEST_JOURNAL)]
                    for name in names:
                        if mode == "absent":
                            stores["project"].pop(name)
                        else:
                            stores["project"][name] = reencoded(stores["project"][name]) if mode == "encoding" else value
                case("request journal", kind, STORED_JOURNAL_CODES[mode], detail=detail, change_stores=change)
            self.stored_cases(journal)
            self.skip("chat ask record", "key", "duplicate", "argument")
            for path, code in ((("record", "thread_id"), "key_mismatch"), (("record", "run_id"), "owner_join_mismatch"),
                               (("record", "tool_id"), "owner_join_mismatch")):
                case(path_name(path), "crossed", {code, "key_mismatch", "owner_join_mismatch"},
                     change=lambda w, path=path: at_path(w, path, read_path(w, path) + "-other"))
            case("record/request_source_ref", "wrong owner", {"evidence_ref_unbound"},
                 change=lambda w: at_path(w, ("record", "request_source_ref"), "other:" + digest))
            case("key", "missing", {"key_invalid"}, use_key=None)
            for kind, bad in MATRIX_TYPES:
                case("key", kind, {"key_invalid"}, use_key=bad)
            case("key", "wrong owner", {"key_invalid"}, use_key=[])

            def unsettled(stores):
                for name in list(stores["project"]):
                    if name.startswith(REQUEST_JOURNAL):
                        journal = json.loads(stores["project"][name])
                        journal["state"] = "pending"
                        stores["project"][name] = K.stored_bytes(journal)
            case("request journal", "stale", {"request_original_invalid", "request_original_unsettled"}, change_stores=unsettled, detail="pending, not settled")

            def journal_name(stores):
                return next(name for name in stores["project"] if name.startswith(REQUEST_JOURNAL))

            def moved(stores):
                name = journal_name(stores)
                stores["project"][name + "0"] = stores["project"].pop(name)
            case("request journal", "wrong owner", {"request_original_unbound"}, change_stores=moved, detail="stored under another journal key")

            def rekeyed(stores):
                name = journal_name(stores)
                journal = json.loads(stores["project"][name])
                journal["physical_key"] = name + "0"
                stores["project"][name] = K.stored_bytes(journal)
            case("request journal", "wrong owner", {"request_original_unbound"}, change_stores=rekeyed, detail="naming another physical key")

            def extra_fact(stores):
                for world in stores["custody"].values():
                    world["source"]["facts"]["record"]["matrix_extra"] = MATRIX_UNOWNED
            case("request journal", "crossed", {"request_original_mismatch"}, change_stores=extra_fact,
                 detail="source facts record with a member the chat ask record lacks")

            def committed(changed=wrapper, edit_payload=None):
                def change(stores):
                    stores["project"].clear()
                    stores["project"][key] = K.stored_bytes(changed)
                    snapshot = chat_snapshot_object(changed)
                    stores["content"][K.H(snapshot)] = snapshot
                    payload = chat_request_original(changed, snapshot, full, vector["subject"], RUNTIME_LOCATION)
                    if edit_payload is not None:
                        edit_payload(payload, stores)
                    world = chat_request_world(changed, payload)
                    physical = world["publication"]["physical_key"]
                    stores["project"][physical] = K.stored_bytes(world["publication"])
                    stores["custody"] = {physical: copy.deepcopy({name: world[name] for name in ("admission", "source", "storage")})}
                return change
            case("request journal", "wrong owner", {"request_original_mismatch"},
                 change_stores=committed(edit_payload=lambda payload, stores: payload["request_evidence"].update(owner_ref="owner.permissions")),
                 detail="request evidence owned by owner.permissions")
            case("request journal", "wrong owner", {"snapshot_unresolved"},
                 change_stores=committed(edit_payload=lambda payload, stores: payload["context"]["permission_evidence"].update(
                     owner_ref="owner.approval_host")), detail="permission evidence owned by owner.approval_host")

            def other_snapshot(payload, stores):
                record = wrapper["record"]
                other = K.stored_bytes({"permission_snapshot_ref": record["permission_snapshot_ref"] + "-other", "scope": record["scope"],
                                        "thread_id": record["thread_id"], "run_id": record["run_id"]})
                stores["content"][K.H(other)] = other
                payload["context"]["permission_evidence"].update(source_sha256=K.H(other))
            case("request journal", "crossed", {"snapshot_mismatch"}, change_stores=committed(edit_payload=other_snapshot),
                 detail="permission evidence naming another permission snapshot object")
            other_target = copy.deepcopy(wrapper)
            other_target["record"]["target_sha256"] = K.H(b"another target")
            case("record/target_sha256", "crossed", {"target_mismatch"}, change_stores=committed(other_target),
                 detail="the digest of another target, committed consistently")
            crossed_scope = copy.deepcopy(wrapper)
            crossed_scope["scope"]["named_plan_id"] = "plan-other"
            case("scope/named_plan_id", "crossed", {"scope_mismatch"}, change_stores=committed(crossed_scope),
                 detail="the wrapper scope differs from the record scope")

    def sessions(self, fx):
        p, _, _, records, s1, _, _ = base_inputs(fx)
        e1 = records["e1"]
        vectors = fx["vectors"]["expected"]
        row = self.rows[SESSION_REGISTRATION]
        tier = "session"
        captured = {}
        session_outcome({}, e1, s1, p, vectors, tamper=lambda store, grant, fresh: captured.update(grant=copy.deepcopy(grant),
                                                                                                    fresh=copy.deepcopy(fresh),
                                                                                                    store=copy.deepcopy(store)))

        def outcomes(change=None):
            held = {}

            def apply(store, grant, fresh):
                if change is not None:
                    change(store, grant, fresh)
                held["parts"] = copy.deepcopy((store, grant, fresh))
            try:
                out = {"session_outcome": session_outcome({}, e1, s1, p, vectors, tamper=apply)}
            except (KeyError, TypeError, AttributeError, ValueError, IndexError) as error:
                out = {"session_outcome": "unhandled " + type(error).__name__}
            out["reuse"] = matrix_measure(lambda: reuse(*held["parts"]))
            return {name: "resolved" if outcome == "reuse" else outcome for name, outcome in out.items()}
        legal = outcomes()
        both = applies_to("session_outcome", "reuse")

        def case(obligation, kind, expected, change, detail=None):
            self.record("session grant and request", obligation, kind, row, tier, both, set(expected), outcomes(change), legal, detail=detail)
        for side, members in (("grant", GRANT_MEMBERS), ("fresh", FRESH_MEMBERS)):
            for member in members:
                expected = {"fresh_key_missing"} if (side, member) == ("fresh", "key") else {"session_request_invalid"}

                def drop(store, grant, fresh, side=side, member=member):
                    (grant if side == "grant" else fresh).pop(member)
                case(side + "." + member, "missing", expected, drop)
                for kind, bad in MATRIX_TYPES:
                    if type(bad) is type(captured[side].get(member)):
                        self.skip("session grant and request", side + "." + member, kind, "same type")
                        continue
                    typed = {"level": {"level_invalid"}, "epoch": {"chat_unauthenticated"}}.get(member, {"session_request_invalid"})

                    def retype(store, grant, fresh, side=side, member=member, bad=bad):
                        (grant if side == "grant" else fresh)[member] = bad
                    case(side + "." + member, kind, typed, retype)
        case("custody row", "missing", {"custody_missing"}, lambda store, grant, fresh: store.pop("g"))
        for kind, bad in MATRIX_TYPES:
            case("custody row", kind, {"custody_invalid"}, lambda store, grant, fresh, bad=bad: store.update(g=bad))
        for member in SESSION_ROW_MEMBERS:
            def drop_row(store, grant, fresh, member=member):
                store["g"].pop(member)
            case("custody row." + member, "missing", {"custody_invalid"}, drop_row)
            for kind, bad in MATRIX_TYPES:
                if type(bad) is type(captured["store"]["g"][member]):
                    self.skip("session grant and request", "custody row." + member, kind, "same type")
                    continue

                def retype_row(store, grant, fresh, member=member, bad=bad):
                    store["g"][member] = bad
                    if member != "digest":
                        store["g"]["digest"] = evidence_digest(store["g"])
                case("custody row." + member, kind, CUSTODY_ROW_CODES.get(member, {"custody_invalid"}), retype_row, detail="digest resealed")
        case("custody row.owner", "wrong owner", {"wrong_owner"}, lambda store, grant, fresh: store["g"].update(owner="Storage"))
        inactive = next(item["id"] for item in current_rules(row["id"]).inventory["registrations"]
                        if not registration_active(current_rules(row["id"]).inventory, item["id"]))

        def inactive_registration(store, grant, fresh):
            store["g"]["registration"] = inactive
            store["g"]["digest"] = evidence_digest(store["g"])
        case("custody row.registration", "wrong owner", {"registration_mismatch"}, inactive_registration,
             detail="a registration the current inventory has not activated")

        def stale_epoch(store, grant, fresh):
            fresh["epoch"] = 2
            store["f"]["epoch"] = 2
            store["f"]["digest"] = evidence_digest(store["f"])
        case("fresh.epoch", "stale", {"restart"}, stale_epoch, detail="a later epoch")
        case("grant.live", "stale", {"session_ended"}, lambda store, grant, fresh: grant.update(live=False), detail="ended")
        for member, code in (("target_ref", "target_mismatch"), ("lease", "lease_drift"), ("lineage", "retry_drift")):
            case("fresh." + member, "crossed", {code}, lambda store, grant, fresh, member=member: fresh.update({member: fresh[member] + "-other"}))

        def other_chat(store, grant, fresh):
            store["f"]["chat"] = "chat-other"
            store["f"]["digest"] = evidence_digest(store["f"])
        case("custody row.chat", "crossed", {"chat_unauthenticated"}, other_chat)
        case("grant.level", "wrong owner", {"once_not_reusable"}, lambda store, grant, fresh: grant.update(level="once"), detail="once")

        def whole(side, bad):
            store, grant, fresh = copy.deepcopy((captured["store"], captured["grant"], captured["fresh"]))
            sides = {"grant": grant, "fresh": fresh, side: bad}
            return {"reuse": matrix_measure(lambda: reuse(store, sides["grant"], sides["fresh"]))}
        for side in ("grant", "fresh"):
            for kind, bad in (("missing", None),) + MATRIX_TYPES:
                self.record("session grant and request", side, kind, row, tier, applies_to("reuse"), {"session_request_invalid"},
                            whole(side, bad), legal, detail="the whole " + side + " object, handed to the reader that receives it")

    def web_sessions(self, fx):
        web = OWNER_RULES["current"].web
        site, org = fx["web"]["hosts"][:2]
        grant = web.invocation("batch_webextract", "R1", [site, org], "/start")
        declaration = web.declaration_for(grant, web.follow_on["batch_webextract"])
        follow = web.invocation("webextract", "R1", [site], "/next")
        current = {"chat": "chat-1", "epoch": 1, "run": "R1", "lifetime": "life-1", "surface": "assistant_chat"}
        row = self.rows[WEB_GRANT_REGISTRATION]
        tier = "session"

        def outcomes(change=None, replace=None, issued=None):
            session = web.issue(grant, declaration) if issued is None else web.session_of(grant, issued, "chat-1", 1, "life-1")
            now = copy.deepcopy(current)
            if change is not None:
                change(session, now)
            if replace is not None:
                session = replace(session)
            try:
                result = web.coverage(session, now, follow, K.key(follow[0])[2])
            except (KeyError, TypeError, AttributeError, ValueError, IndexError) as error:
                result = "unhandled " + type(error).__name__
            return {"Web coverage": "resolved" if result == "covered" else result}
        legal = outcomes()
        only = applies_to("Web coverage")

        def case(obligation, kind, expected, change=None, detail=None, record="Web live session", **arguments):
            self.record(record, obligation, kind, row, tier, only, set(expected), outcomes(change, **arguments), legal, detail=detail)

        def restored(session, data):
            session["store"] = {K.H(data): data}
            session["live"]["issuance"] = K.H(data)

        def reissued(session, change):
            data = change(json.loads(session["store"][session["live"]["issuance"]]))
            restored(session, data if isinstance(data, bytes) else K.stored_bytes(data))
        issued = web.issue(grant, declaration)
        binding = json.loads(issued["store"][issued["live"]["issuance"]])
        live_codes = {"live": "live_invalid", "issuance": "live_invalid", "declaration": "declaration_drift"}
        for member in LIVE_MEMBERS:
            case("live." + member, "missing", {"live_invalid"}, lambda s, c, member=member: s["live"].pop(member))
            for kind, bad in MATRIX_TYPES:
                if type(bad) is type(issued["live"].get(member)):
                    self.skip("Web live session", "live." + member, kind, "same type")
                    continue
                case("live." + member, kind, {live_codes.get(member, "issuance_session_mismatch")},
                     lambda s, c, member=member, bad=bad: s["live"].update({member: bad}))
            self.skip("Web live session", "live." + member, "duplicate", "in memory")
        for member in ISSUANCE_MEMBERS:
            case("issuance." + member, "missing", {"issuance_invalid"},
                 lambda s, c, member=member: reissued(s, lambda b: {k: v for k, v in b.items() if k != member}))
            for kind, bad in MATRIX_TYPES:
                if type(bad) is type(binding[member]):
                    self.skip("Web live session", "issuance." + member, kind, "same type")
                    continue
                case("issuance." + member, kind, ISSUANCE_TYPE_CODES.get(member, {"issuance_invalid"}),
                     lambda s, c, member=member, bad=bad: reissued(s, lambda b: dict(b, **{member: bad})))
            case("issuance." + member, "duplicate", {"duplicate_member"},
                 lambda s, c, member=member: reissued(s, lambda b: with_duplicate(b, (), member, MATRIX_UNOWNED)))
        case("issuance.registration", "wrong owner", {"issuance_invalid"},
             lambda s, c: reissued(s, lambda b: dict(b, registration=WEB_FOLLOW_REGISTRATION)), detail="the follow-on registration")
        case("issuance.subject", "crossed", {"issuance_invalid"}, lambda s, c: reissued(s, lambda b: dict(b, subject=b["subject"][:7])),
             detail="seven slots, the shape of a rule subject")

        def stored(kind, mode, value, detail):
            def change(s, c):
                name = s["live"]["issuance"]
                if mode == "absent":
                    s["store"].pop(name)
                elif mode == "stored":
                    s["store"][name] = value
                else:
                    restored(s, reencoded(s["store"][name]) if mode == "encoding" else value)
            case("stored issuance record", kind, STORED_ISSUANCE_CODES[mode], change, detail=detail)
        self.stored_cases(stored)
        for member in ("chat", "epoch", "run", "lifetime"):
            case("current." + member, "missing", CURRENT_CODES.get(member, {"current_context_invalid"}), lambda s, c, member=member: c.pop(member))
            for kind, bad in MATRIX_TYPES:
                if type(bad) is type(current[member]):
                    self.skip("Web live session", "current." + member, kind, "same type")
                    continue
                case("current." + member, kind, CURRENT_TYPE_CODES.get(member, {"current_context_invalid"}),
                     lambda s, c, member=member, bad=bad: c.update({member: bad}))
            self.skip("Web live session", "current." + member, "duplicate", "in memory")
        case("current.epoch", "stale", {"restart"}, lambda s, c: c.update(epoch=2), detail="a later epoch")
        case("live.declaration", "crossed", {"declaration_drift"},
             lambda s, c: s["live"].update(declaration=dict(s["live"]["declaration"], tiers=["always_allowed", "session_granted"])),
             detail="tiers widened after issuance")
        case("session.approvals", "crossed", {"declaration_unapproved"}, lambda s, c: s["approvals"].update({k: "0" * 64 for k in s["approvals"]}),
             detail="approval of another declaration")
        case("session", "missing", {"session_invalid"}, replace=lambda s: None)
        for kind, bad in MATRIX_TYPES:
            case("session", kind, {"session_invalid"}, replace=lambda s, bad=bad: bad)
        self.skip("Web live session", "session", "duplicate", "in memory")
        for part in ("store", "approvals", "live"):
            case("session." + part, "missing", {"session_invalid"}, lambda s, c, part=part: s.pop(part))
            for kind, bad in MATRIX_TYPES:
                case("session." + part, kind, {"session_invalid"}, lambda s, c, part=part, bad=bad: s.update({part: bad}))
            self.skip("Web live session", "session." + part, "duplicate", "in memory")
        others = [tool for tool in sorted(web.follow_on) if tool not in web.follow_on["batch_webextract"]]
        for member in Web.DECLARATION_MEMBERS:
            case(member, "missing", {"declaration_invalid"}, record="Web declaration",
                 issued={k: v for k, v in declaration.items() if k != member})
            for kind, bad in MATRIX_TYPES:
                case(member, kind, {"declaration_invalid"}, record="Web declaration", issued=dict(declaration, **{member: bad}))
            case(member, "duplicate", {"duplicate_member"}, record="Web declaration",
                 change=lambda s, c, member=member: reissued(s, lambda b: with_duplicate(b, ("declaration",), member, MATRIX_UNOWNED)),
                 detail="inside the stored issuance record")
        crossings = (("tool", "wrong owner", {"declaration_grant_mismatch"}, dict(declaration, tool="webmap"), "another tool"),
                     ("allowed", "crossed", {"follow_on_class_not_permitted"}, dict(declaration, allowed=declaration["allowed"] + others[:1]),
                      "a follow-on tool outside the issuing tool's classes"),
                     ("origins", "crossed", {"declaration_grant_mismatch"}, dict(declaration, origins=list(reversed(declaration["origins"]))),
                      "another grant's origin order"),
                     ("domains", "crossed", {"declaration_grant_mismatch"}, dict(declaration, domains=declaration["domains"] + ["other.example"]),
                      "a domain the grant does not name"),
                     ("tiers", "crossed", {"declaration_tier_mismatch"}, dict(declaration, tiers=["always_allowed", "session_granted"]),
                      "tiers the grant does not need"),
                     ("arguments", "crossed", {"declaration_grant_mismatch"},
                      dict(declaration, arguments=dict(declaration["arguments"], webextract=K.sorted_pairs(
                          declaration["arguments"]["webextract"] + [["matrix_extra", ["s", MATRIX_UNOWNED]]]))),
                      "an argument the grant does not carry"))
        for member, kind, expected, changed, detail in crossings:
            case(member, kind, expected, record="Web declaration", issued=changed, detail=detail)
        for member in ("allowed", "domains", "origins", "tiers"):
            for kind, bad in MATRIX_TYPES:
                case(member + " item", kind, {"declaration_invalid"}, record="Web declaration",
                     issued=dict(declaration, **{member: [bad] + declaration[member][1:]}))
            for kind in ("missing", "duplicate"):
                self.skip("Web declaration", member + " item", kind, "list item")
        case("arguments", "wrong owner", {"declaration_invalid"}, record="Web declaration",
             issued=dict(declaration, arguments=dict(declaration["arguments"], **{"": []})), detail="an argument entry that names no tool")
        ordered = next(name for name in sorted(declaration["arguments"]) if len(declaration["arguments"][name]) > 1)
        case("arguments", "duplicate", {"unsorted_fields"}, record="Web declaration",
             issued=dict(declaration, arguments=dict(declaration["arguments"], **{ordered: list(reversed(declaration["arguments"][ordered]))})),
             detail="the same pairs of one entry in another order")

    def declarations(self, fx):
        web = OWNER_RULES["current"].web
        row = self.rows[WEB_GRANT_REGISTRATION]
        tier = "operation.readable"
        vector = self.vectors[row["id"]][tier]
        partition = tier_partition(row, tier)
        full, data, digest = evidence_object(self.inventory, row, partition["scope"], vector)
        joins = recovered_joins(row["id"], tier, partition["scope"], partition["snapshot"], data, digest, K.key(full)[2])
        inv = (full, vector["subject"], K.H(K.J(vector["subject"][4])))
        issued = web.declaration_for(inv, web.follow_on[full["to"]])

        def outcomes(change=None, approval=None, store=None):
            durable = {"declarations": {}, "approvals": {}}
            stored = issued if change is None else change(copy.deepcopy(issued))
            raw = stored if isinstance(stored, bytes) else K.stored_bytes(stored)
            scope_ref = K.H(raw)
            durable["declarations"][scope_ref] = raw
            if store is not None:
                store(durable["declarations"], scope_ref)
            entry = {"grant_key": K.key(full)[2], "grant_ref": digest, "edition": self.inventory["edition"], "scope_ref": scope_ref}
            if approval is not None:
                approval(entry)
            durable["approvals"][approval_id(K.key(full)[2], digest, self.inventory["edition"], scope_ref)] = entry
            return {"session declaration recovery": matrix_measure(lambda: recover_session_declaration(self.inventory, web, joins, row, tier, durable,
                                                                                                      scope_ref))}
        legal = outcomes()
        only = applies_to("session declaration recovery")

        def case(obligation, kind, expected, detail=None, **arguments):
            self.record("Web declaration", obligation, kind, row, tier, only, set(expected), outcomes(**arguments), legal, detail=detail)
        for member in Web.DECLARATION_MEMBERS:
            case(member, "missing", {"fresh_approval_required"}, change=lambda d, member=member: {k: v for k, v in d.items() if k != member})
            for kind, bad in MATRIX_TYPES:
                case(member, kind, {"fresh_approval_required"}, change=lambda d, member=member, bad=bad: dict(d, **{member: bad}))
            case(member, "duplicate", {"duplicate_member"}, change=lambda d, member=member: with_duplicate(d, (), member, MATRIX_UNOWNED))
        case("tool", "wrong owner", {"fresh_approval_required"}, change=lambda d: dict(d, tool="webmap"), detail="another tool")
        case("approval.edition", "stale", {"fresh_approval_required"}, approval=lambda a: a.update(edition=a["edition"] + ".superseded"),
             detail="a superseded edition")
        case("approval.grant_key", "crossed", {"fresh_approval_required"}, approval=lambda a: a.update(grant_key=a["grant_key"] + "x"),
             detail="another grant's key")
        for member in ("grant_key", "grant_ref", "edition", "scope_ref"):
            case("approval." + member, "missing", {"fresh_approval_required"}, approval=lambda a, member=member: a.pop(member))
            for kind, bad in MATRIX_TYPES:
                case("approval." + member, kind, {"fresh_approval_required"}, approval=lambda a, member=member, bad=bad: a.update({member: bad}))
            self.skip("Web declaration", "approval." + member, "duplicate", "in memory")

        def stored(kind, mode, value, detail):
            if mode == "decoded":
                case("stored declaration", kind, STORED_DECLARATION_CODES[mode], change=lambda d: value, detail=detail)
            elif mode == "encoding":
                case("stored declaration", kind, STORED_DECLARATION_CODES[mode], change=lambda d: reencoded(K.stored_bytes(d)), detail=detail)
            else:
                case("stored declaration", kind, STORED_DECLARATION_CODES[mode], detail=detail,
                     store=lambda declarations, scope_ref: declarations.pop(scope_ref) if mode == "absent" else declarations.update({scope_ref: value}))
        self.stored_cases(stored)

    def policies(self):
        invocation = {"namespace": "tools", "name": "edit"}
        row = {"id": "policy"}
        both = applies_to("live policy decision", "cold policy match")
        unverified = {"deny:unverified_roots", "root_versioning_unverified", "scope_evidence_missing"}
        values = {"project": "P", "package": "PK", "seam": "SM", "lane": "L", "computer_kind": "server", "computer_id": "X",
                  "host": "H", "environment": "E", "roots": {"set_revision": "11", "tuples": []}}
        shapes = [(level, level, fields + ("roots",)) for level, fields in Policy.LEVEL_OWNERS.items()] + [
            ("lane under its seam", "lane", ("project", "lane", "seam")),
            ("project at a host and environment", "project", ("project", "host", "environment")),
            ("everywhere", "everywhere", ())]
        for tier, level, fields in shapes:
            scope = dict({field: copy.deepcopy(values[field]) for field in fields}, level=level)
            rule = {"id": "d", "order": 0, "action": "deny", "namespace": ["tools"], "selector": "edit", "scope": scope}
            context = {field: copy.deepcopy(values[field]) for field in fields}

            def outcomes(scope_change=None, context_change=None, versioning=None, rule_change=None, context_value=None,
                         rule=rule, context=context, level=level):
                rules = [copy.deepcopy(rule)]
                now = copy.deepcopy(context) if context_value is None else context_value
                if rule_change is not None:
                    rule_change(rules[0])
                if scope_change is not None:
                    scope_change(rules[0]["scope"])
                if context_change is not None:
                    context_change(now)
                try:
                    decided = Policy(rules, defaults={"edit": "allow"}, versioning=versioning).decide(now, invocation)
                    live = ("resolved" if decided["decision"] == "deny" and decided["layer"] == level else
                            decided["decision"] + ":" + decided["layer"])
                except (KeyError, TypeError, AttributeError, ValueError, IndexError) as error:
                    live = "unhandled " + type(error).__name__
                try:
                    matched = match_set(rules, now, invocation, versioning)
                    cold = "resolved" if matched == [0] else json.dumps(matched)
                except K.Refused as error:
                    cold = error.code
                except (KeyError, TypeError, AttributeError, ValueError, IndexError) as error:
                    cold = "unhandled " + type(error).__name__
                return {"live policy decision": live, "cold policy match": cold}
            legal = outcomes()

            def case(obligation, kind, expected, detail=None, tier=tier, legal=legal, outcomes=outcomes, **arguments):
                self.record("policy scope", obligation, kind, row, tier, both, set(expected), outcomes(**arguments), legal, detail=detail)
            case("scope", "missing", unverified, rule_change=lambda r: r.pop("scope"))
            for kind, bad in MATRIX_TYPES:
                case("scope", kind, unverified, rule_change=lambda r, bad=bad: r.update(scope=bad))
                case("context", kind, unverified, context_value=bad)
            if fields:
                case("context", "missing", unverified, context_value={}, detail="a context that carries no field")
            case("scope.level", "missing", unverified, scope_change=lambda s: s.pop("level"))
            for kind, bad in MATRIX_TYPES:
                case("scope.level", kind, unverified, scope_change=lambda s, bad=bad: s.update(level=bad))
            case("scope.level", "wrong owner", unverified, scope_change=lambda s: s.update(level=MATRIX_UNOWNED),
                 detail="a level the owner does not define")
            for field in fields:
                member = "scope." + field + (" as ancestor" if field in Policy.ANCESTORS and field not in Policy.LEVEL_OWNERS[level] else "")
                if field in Policy.LEVEL_OWNERS[level]:
                    case(member, "missing", unverified, scope_change=lambda s, field=field: s.pop(field))
                elif field != "roots":
                    self.skip("policy scope", member, "missing", "optional")
                for kind, bad in MATRIX_TYPES:
                    case(member, kind, unverified, scope_change=lambda s, field=field, bad=bad: s.update({field: bad}))
                case("context." + field, "missing", unverified, context_change=lambda c, field=field: c.pop(field))
                for kind, bad in MATRIX_TYPES:
                    case("context." + field, kind, unverified, context_change=lambda c, field=field, bad=bad: c.update({field: bad}))
                if field != "roots":
                    other = next((value for value in Policy.FIELD_DOMAINS.get(field, ()) if value != values[field]), "other " + values[field])
                    case("context." + field, "crossed", {"allow:default", "[]"}, context_change=lambda c, field=field, other=other: c.update({field: other}))
            if "computer_kind" in fields:
                case("scope.computer_kind", "wrong owner", unverified, scope_change=lambda s: s.update(computer_kind="invalid"))
                case("context.computer_kind", "wrong owner", unverified, context_change=lambda c: c.update(computer_kind="invalid"))
            if level == "everywhere":
                for field in Policy.OWNER_SCOPE_FIELDS:
                    case("scope." + field, "wrong owner", unverified,
                         scope_change=lambda s, field=field: s.update({field: copy.deepcopy(values[field])}), detail="on an everywhere rule")
            if tier == "computer":
                self.policy_roots(case, outcomes, row, tier, both, unverified)

    def policy_roots(self, case, outcomes, row, tier, both, unverified):
        case("scope.roots", "missing", unverified, scope_change=lambda s: s.update(roots=None), context_change=lambda c: c.update(roots=None),
             detail="absent from both rule and context")
        case("scope.roots", "stale", unverified, scope_change=lambda s: s["roots"].update(versioning="v-old"), detail="superseded versioning")
        for side in ("scope", "context"):
            def frame(change, side=side):
                return {side + "_change": lambda holder: change(holder["roots"])}
            for member in ("set_revision", "tuples"):
                case(side + ".roots." + member, "missing", unverified, **frame(lambda roots, member=member: roots.pop(member)))
                for kind, bad in MATRIX_TYPES:
                    case(side + ".roots." + member, kind, unverified, **frame(lambda roots, member=member, bad=bad: roots.update({member: bad})))
            case(side + ".roots", "wrong owner", unverified, detail="a member the owner root frame does not define",
                 **frame(lambda roots: roots.update({MATRIX_UNOWNED: "x"})))
        fact = {"scheme": "per_grant", "set_revision": "11"}

        def named(scope):
            scope["roots"]["versioning"] = "v1"
        versioned = outcomes(named, versioning={"v1": fact})

        def fact_case(obligation, kind, versioning, detail=None):
            self.record("policy scope", obligation, kind, row, tier, both, unverified, outcomes(named, versioning=versioning), versioned,
                        detail=detail)
        fact_case("versioning fact", "missing", {})
        for kind, bad in MATRIX_TYPES:
            fact_case("versioning fact", kind, {"v1": bad})
        fact_case("versioning fact", "wrong owner", {"v1": dict(fact, **{MATRIX_UNOWNED: "x"})},
                  detail="a member the owner versioning fact does not define")
        for member in ("scheme", "set_revision"):
            fact_case("versioning fact." + member, "missing", {"v1": {k: v for k, v in fact.items() if k != member}})
            for kind, bad in MATRIX_TYPES:
                fact_case("versioning fact." + member, kind, {"v1": dict(fact, **{member: bad})})
        fact_case("versioning fact.scheme", "wrong owner", {"v1": dict(fact, scheme=MATRIX_UNOWNED)}, detail="a scheme the owner does not define")
        fact_case("versioning fact.set_revision", "stale", {"v1": dict(fact, set_revision="10")}, detail="the fact names a superseded set revision")

    def identity_projections(self):
        donors = {}
        for _, tiers in sorted(self.vectors.items()):
            for _, vector in sorted(tiers.items()):
                for code in ("f", "to", "ro", "h"):
                    value = vector["record"].get(code)
                    if isinstance(value, str) and value not in donors.setdefault(code, []):
                        donors[code].append(value)
        for row, tier in self.targets():
            vector = self.vectors[row["id"]][tier]
            subject = vector["subject"]
            target = subject[4] if subject[0] == "effect.v1" else None
            domain = target[0] if isinstance(target, list) and target else None
            bound = ["f"]
            if recipe_class(row) == "tool" and domain in ("process", "file", "directory"):
                bound.append("to")
            if domain == "executor.unit":
                bound.append("ro")
            if domain == "host":
                bound.append("h")
            expected = {OwnerRules.WEB_INVOCATION: {"admission_invalid"}, OwnerRules.WEB_GRANT: {"grant_invalid"}}.get(row["context"],
                                                                                                                {"projection_mismatch"})
            for code in bound:
                current = vector["record"].get(code)
                value = next((item for item in donors.get(code, []) if item != current), None)
                if current is None or value is None:
                    continue
                self.case("admitted identity member", code, "crossed", row, tier, ALL_READERS, expected,
                          tamper={"evidence": evidence_change(lambda e, code=code, value=value: e["map"].update({code: value}))})
            other = next(item["subject"] for _, tiers in sorted(self.vectors.items()) for item in tiers.values() if item["subject"] != subject)
            self.case("admitted identity member", "sh", "crossed", row, tier, ALL_READERS, {"subject_mismatch"},
                      tamper={"evidence": evidence_change(lambda e, other=other: e["map"].update(sh=subject_digest(other)))})

    def identity_components(self):
        record = "admitted identity component"
        for row, tier in self.targets():
            vector = self.vectors[row["id"]][tier]
            subject = vector["subject"]
            if subject[0] == "rule.v1":
                self.rule_components(record, row, tier, vector)
                continue
            target = subject[4] if subject[0] == "effect.v1" else None
            if not (isinstance(target, list) and target):
                continue
            domain = target[0]
            layout = COMPONENT_LAYOUTS.get(domain)
            if layout is None and domain in OWNER_EFFECT_DOMAINS.values():
                layout = {"target": OWNER_TARGET, "detail": (("operation_class", "text"), ("owner_effect", "effect"))}
            if layout is None:
                continue
            detail = subject[8]
            sides = [(4, "target", layout["target"])]
            if isinstance(detail, list):
                sides.append((8, "detail", layout["read detail"] if len(detail) == 1 and "read detail" in layout else layout["detail"]))
            label = "external directory" if recipe_class(row) == "external_directory" else domain
            for slot, side, classes in sides:
                self.report.equal(len(subject[slot]), len(classes), "matrix " + record + " " + row["id"] + " " + tier + " " + domain + " " + side
                                  + " has the owner layout's length")
                for position, (name, kind_class) in enumerate(classes):
                    obligation = label + " " + side + " " + name

                    def changed(change, slot=slot, position=position):
                        moved = copy.deepcopy(subject)
                        change(moved[slot], position)
                        return moved
                    variants = [("missing", changed(lambda items, at: items.pop(at)))]
                    variants += [(kind, changed(lambda items, at, bad=bad: items.__setitem__(at, bad))) for kind, bad in MATRIX_TYPES]
                    variants.append(("duplicate", changed(lambda items, at: items.insert(at, copy.deepcopy(items[at])))))
                    for kind, bad in COMPONENT_VARIANTS:
                        moved = changed(lambda items, at, bad=bad: items.__setitem__(at, copy.deepcopy(bad)))
                        admitted = kind in COMPONENT_ADMITS.get(kind_class, set()) or (
                            kind == "wrong type null" and kind_class == "root" and recipe_class(row) == "external_directory")
                        if admitted:
                            self.skip(record, obligation, kind, "admitted")
                            self.report.ok(self.legal(row, tier, dict(vector, subject=moved)),
                                           "matrix " + record + " " + row["id"] + " " + tier + " " + obligation + " " + kind
                                           + " is admitted by the owner layout and resolves")
                        else:
                            variants.append((kind, moved))
                    if kind_class == "tag":
                        variants.append(("wrong owner", changed(lambda items, at: items.__setitem__(at, MATRIX_UNOWNED))))
                    if kind_class == "digest":
                        variants.append(("malformed digest", changed(lambda items, at: items.__setitem__(at, MATRIX_UNOWNED))))
                    for kind, moved in variants:
                        self.case(record, obligation, kind, row, tier, ALL_READERS, COMPONENT_CODES, tamper={"evidence": subject_change(moved)})
                    if side == "detail" and position == 0 and domain in VERB_FAMILIES:
                        for kind, verb in (("empty text", ""), ("wrong type null", None)):
                            moved = copy.deepcopy(subject)
                            moved[8][0] = verb
                            moved[3] = verb
                            moved[1] = domain + "." + str(verb)
                            if domain == "a2a":
                                moved[2] = moved[1]
                            restated = dict(vector, subject=moved, record=dict(vector["record"], f=moved[1]))
                            self.case(record, obligation, kind, row, tier, ALL_READERS, COMPONENT_CODES | {"subject_inapplicability_unproven"},
                                      vector=restated, detail="purpose, family and f restated to match")

    def rule_components(self, record, row, tier, vector):
        subject = vector["subject"]
        axis = subject[2]
        self.report.equal(len(axis), len(RULE_AXIS), "matrix " + record + " " + row["id"] + " " + tier + " rule axis has the owner layout's length")
        for position, (name, kind_class) in enumerate(RULE_AXIS):
            obligation = "rule axis " + name

            def changed(change, position=position):
                moved = copy.deepcopy(subject)
                change(moved[2], position)
                return moved
            variants = [("missing", changed(lambda items, at: items.pop(at)))]
            variants += [(kind, changed(lambda items, at, bad=bad: items.__setitem__(at, bad))) for kind, bad in MATRIX_TYPES]
            variants.append(("duplicate", changed(lambda items, at: items.insert(at, copy.deepcopy(items[at])))))
            variants += [(kind, changed(lambda items, at, bad=bad: items.__setitem__(at, copy.deepcopy(bad)))) for kind, bad in COMPONENT_VARIANTS]
            if kind_class == "tag":
                variants.append(("wrong owner", changed(lambda items, at: items.__setitem__(at, MATRIX_UNOWNED))))
            for kind, moved in variants:
                self.case(record, obligation, kind, row, tier, ALL_READERS, COMPONENT_CODES, tamper={"evidence": subject_change(moved)})
        kind = axis[2]
        other = "family" if kind == "exact" else "exact"
        selector = axis[3]

        def restated(change, family):
            moved = copy.deepcopy(subject)
            change(moved)
            moved[1] = family
            return dict(vector, subject=moved, record=dict(vector["record"], f=family))
        self.case(record, "rule axis selector_kind", "crossed", row, tier, ALL_READERS, {"projection_mismatch"},
                  vector=restated(lambda s: None, "rule." + other), detail="family and f name the other selector kind")
        self.case(record, "rule axis selector_kind", "crossed", row, tier, ALL_READERS, {"projection_mismatch"},
                  vector=restated(lambda s: s[2].__setitem__(2, other), "rule." + other), detail="axis, family and f name the other selector kind")
        sibling = selector[:-1] + "x*" if selector.endswith("*") else selector + "x"
        self.case(record, "rule axis selector", "crossed", row, tier, ALL_READERS, {"projection_mismatch"},
                  vector=restated(lambda s: s[2].__setitem__(3, sibling), subject[1]), detail="another selector of the same kind than to")

    def identity_applicability(self):
        record = "admitted identity applicability"
        for row, tier in self.targets():
            vector = self.vectors[row["id"]][tier]
            evidence = json.loads(evidence_object(self.inventory, row, tier_partition(row, tier)["scope"], vector)[1])
            applicability = evidence["applicability"]

            def case(obligation, kind, expected, change, row=row, tier=tier, detail=None):
                self.case(record, obligation, kind, row, tier, ALL_READERS, expected, tamper={"evidence": evidence_change(change)}, detail=detail)

            def duplicate(path, member, row=row, tier=tier):
                return lambda data: with_duplicate(json.loads(data), ("applicability",) + path, member, MATRIX_UNOWNED)
            for member in ("members", "subject"):
                case(member, "missing", {"applicability_unproven"}, lambda e, member=member: e["applicability"].pop(member))
                for kind, bad in MATRIX_TYPES:
                    case(member, kind, {"applicability_unproven"}, lambda e, member=member, bad=bad: e["applicability"].update({member: bad}))
                self.case(record, member, "duplicate", row, tier, ALL_READERS, {"duplicate_member"}, tamper={"evidence": duplicate((), member)})
            case("members", "wrong owner", {"applicability_unproven"}, lambda e: e["applicability"].update({MATRIX_UNOWNED: {}}),
                 detail="a member the owner applicability record does not define")
            spec = scoped_spec(current_rules(row["id"]).specs[row["admission"]], vector["record"].get("k") == "project")
            proven = sorted(applicability["members"])
            if proven:
                code = proven[0]
                case("member proof", "missing", APPLICABILITY_CODES, lambda e, code=code: e["applicability"]["members"].pop(code))
                for kind, bad in MATRIX_TYPES:
                    case("member proof", kind, {"applicability_unproven"},
                         lambda e, code=code, bad=bad: e["applicability"]["members"].update({code: bad}))
                self.case(record, "member proof", "duplicate", row, tier, ALL_READERS, {"duplicate_member"},
                          tamper={"evidence": duplicate(("members",), code)})
                case("member proof", "stale", APPLICABILITY_CODES, lambda e, code=code: e["applicability"]["members"].update({code: code}),
                     detail="a proof group that is not the member's current proof group")
            required = next((code for code in sorted(vector["record"]) if code not in spec["conditional"]), None)
            if required is not None:
                case("member proof", "wrong owner", APPLICABILITY_CODES,
                     lambda e, required=required: e["applicability"]["members"].update({required: proof_group(required) or required}),
                     detail="a proof for a member the admission requires rather than conditions")
            slots = applicability["subject"]
            if slots:
                case("subject slot", "missing", APPLICABILITY_CODES, lambda e: e["applicability"]["subject"].pop(0))
                for kind, bad in MATRIX_TYPES:
                    case("subject slot", kind, {"applicability_unproven"}, lambda e, bad=bad: e["applicability"]["subject"].__setitem__(0, bad))
                case("subject slot", "duplicate", APPLICABILITY_CODES, lambda e: e["applicability"]["subject"].append(e["applicability"]["subject"][0]))
            case("subject slot", "wrong owner", APPLICABILITY_CODES, lambda e: e["applicability"]["subject"].append(MATRIX_UNOWNED),
                 detail="a slot the subject frame does not define")

    def tool_web_subjects(self):
        record = "admitted identity component"
        donor = next((row, tier) for row, tier in self.targets() if row["context"] == OwnerRules.WEB_INVOCATION)
        web = self.vectors[donor[0]["id"]][donor[1]]
        for row, tier in self.targets():
            if recipe_class(row) != "tool" or row["context"] in (OwnerRules.WEB_INVOCATION, OwnerRules.WEB_GRANT):
                continue
            vector = self.vectors[row["id"]][tier]
            full = dict(vector["record"], f=web["record"]["f"], to=web["record"]["to"])

            def carried(change=None, row=row, vector=vector, full=full):
                subject = copy.deepcopy(web["subject"])
                if change is not None:
                    change(subject)
                return dict(vector, subject=subject, record=full,
                            subject_inapplicable=producer_applicability(row, full, subject)["subject"])
            self.report.ok(self.legal(row, tier, carried()),
                           "matrix " + record + " " + row["id"] + " " + tier + " a tool request carrying a valid web subject resolves")
            self.case(record, "web target exact_target", "crossed", row, tier, ALL_READERS, {"admission_invalid"},
                      vector=carried(lambda s: s[4].__setitem__(3, "https://elsewhere.example.org/a")), detail="outside its normalized origin")
            self.case(record, "web target derived_permission_key", "wrong owner", row, tier, ALL_READERS, {"admission_invalid"},
                      vector=carried(lambda s: s[4].__setitem__(1, "read")), detail="a tool outside the web family")

    def identity_roots(self):
        for row, tier in self.targets():
            vector = self.vectors[row["id"]][tier]
            subject = vector["subject"]
            index = 7 if subject[0] == "effect.v1" else 6
            frame = subject[index]
            if isinstance(frame, list) and len(frame) == 3:
                moved = copy.deepcopy(subject)
                moved[index][0] = "different"
                self.case("admitted identity subject", "slot " + str(index), "wrong owner", row, tier, ALL_READERS, {"root_frame_shape"},
                          tamper={"evidence": subject_change(moved)}, detail="frame tag")
                tuples = frame[2] if isinstance(frame[2], list) else []
                if tuples:
                    moved = copy.deepcopy(subject)
                    moved[index][2][0][0] = str(moved[index][2][0][0]) + "-other"
                    self.case("admitted identity subject", "slot " + str(index), "crossed", row, tier, ALL_READERS, {"root_context_mismatch"},
                              tamper={"evidence": subject_change(moved)}, detail="root tuple Host")
            target = subject[4] if subject[0] == "effect.v1" else None
            if frame is not None and isinstance(target, list) and len(target) == 3 and target[0] in ("file", "directory") and target[1] is not None:
                moved = copy.deepcopy(subject)
                moved[index] = None
                self.case("admitted identity subject", "slot " + str(index), "missing", row, tier, ALL_READERS,
                          {"subject_inapplicability_unproven"}, tamper={"evidence": subject_change(moved)}, detail="frame absent without proof")

                def proved(e, moved=moved):
                    e["subject"] = moved
                    e["map"]["sh"] = subject_digest(moved)
                    e["applicability"]["subject"] = sorted(set(e["applicability"]["subject"]) | {"root_frame"})
                self.case("admitted identity subject", "slot " + str(index), "missing", row, tier, ALL_READERS,
                          {"target_root_unbound"}, tamper={"evidence": evidence_change(proved)}, detail="frame proved absent beside a target root")

    def identity_attestations(self):
        for row, tier in self.targets():
            vector = self.vectors[row["id"]][tier]
            attestations = vector.get("attestations") or []
            if not attestations:
                continue

            def case(obligation, kind, expected, change, row=row, tier=tier, detail=None):
                self.case("admitted identity attestation", obligation, kind, row, tier, ALL_READERS, expected,
                          tamper={"evidence": evidence_change(change)}, detail=detail)

            def recipe(e):
                item = e["attestations"][0]
                e["attestations"][0] = K.attestation(item["leaf"], "unknown", item["owner_revision"], item["source"], item["request_id"])
            case("attestation per leaf", "missing", {"attestation_missing"}, lambda e: e.update(attestations=e["attestations"][1:]))
            case("attestation per leaf", "duplicate", {"attestation_missing"}, lambda e: e["attestations"].append(copy.deepcopy(e["attestations"][0])))
            case("recipe", "wrong owner", {"attestation_recipe"}, recipe)
            for kind, bad in MATRIX_TYPES:
                case("attestation per leaf", kind, ATTESTATION_CODES, lambda e, bad=bad: e["attestations"].__setitem__(0, bad))
            for member in sorted(attestations[0]):
                case(member, "missing", ATTESTATION_CODES, lambda e, member=member: e["attestations"][0].pop(member))
                for kind, bad in MATRIX_TYPES:
                    case(member, kind, ATTESTATION_TYPE_CODES.get(member, ATTESTATION_CODES),
                         lambda e, member=member, bad=bad: e["attestations"][0].update({member: bad}))
                self.case("admitted identity attestation", member, "duplicate", row, tier, ALL_READERS, {"duplicate_member"},
                          tamper={"evidence": lambda data, member=member: with_duplicate(json.loads(data), ("attestations", 0), member,
                                                                                         MATRIX_UNOWNED)})
            def revision(e):
                item = e["attestations"][0]
                e["attestations"][0] = K.attestation(item["leaf"], item["recipe"], "r" + item["owner_revision"], item["source"], item["request_id"])
            case("owner_revision", "malformed decimal", {"attestation_shape"}, revision, detail="resealed")

            def foreign(e):
                item = e["attestations"][0]
                e["attestations"].append(K.attestation(item["leaf"][:4] + ["0" * 64], item["recipe"], item["owner_revision"], item["source"],
                                                       item["request_id"]))
            case("leaf", "crossed", {"attestation_unbound"}, foreign, detail="an extra attestation for a leaf the subject does not carry")

            def recoded(e):
                leaf = e["attestations"][0]["leaf"]
                other = next(codec for codec in ("owner.v1", "fields.v1") if codec != leaf[3])
                moved = leaf[:3] + [other] + leaf[4:]
                text = json.dumps(e["subject"]).replace(json.dumps(leaf), json.dumps(moved))
                e["subject"] = json.loads(text)
                e["map"]["sh"] = subject_digest(e["subject"])
                item = e["attestations"][0]
                e["attestations"][0] = K.attestation(moved, other, item["owner_revision"], item["source"], item["request_id"])
            case("recipe", "crossed", {"protected_leaf_slot"}, recoded, detail="the leaf and its attestation name a codec its slot does not register")
            if len(attestations) > 1:
                def other_request(e):
                    item = e["attestations"][0]
                    e["attestations"][0] = K.attestation(item["leaf"], item["recipe"], item["owner_revision"], item["source"],
                                                         item["request_id"] + "-other")
                case("request_id", "crossed", {"attestation_unbound"}, other_request)
            detail = vector["subject"][8] if vector["subject"][0] == "effect.v1" else None
            if isinstance(detail, list) and len(detail) == 10 and detail[0] == "discover_paths":
                context = fields_effect_of(detail[7])
                names = [pair[0] for pair in context[3]]
                for position, name in enumerate(names):
                    renamed = name + "x"
                    if renamed in names or (position + 1 < len(names) and names[position + 1].encode() < renamed.encode()):
                        continue
                    if not any(isinstance(pair[1], list) and pair[1][:1] == ["protected.v1"] for pair in context[3][position:position + 1]):
                        continue
                    moved = copy.deepcopy(vector["subject"])
                    fields_effect_of(moved[8][7])[3][position][0] = renamed
                    self.case("admitted identity attestation", "leaf", "crossed", row, tier, ALL_READERS, {"protected_leaf_slot"},
                              tamper={"evidence": subject_change(moved)}, detail="a context leaf under another field name")
                moved = copy.deepcopy(vector["subject"])
                moved[8][3], moved[8][9] = moved[8][9], moved[8][3]
                self.case("admitted identity attestation", "leaf", "crossed", row, tier, ALL_READERS,
                          {"protected_leaf_slot", "projection_mismatch"}, tamper={"evidence": subject_change(moved)}, detail="query leaf slot")

    def operation_lookups(self):
        for row, tier in self.signatures():
            if not any(OPERATION_READERS(name) for name in self.base(row, tier)):
                continue
            vector = self.vectors[row["id"]][tier]
            full, data, digest = evidence_object(self.inventory, row, "operation", vector)
            wrapper = operation_snapshot(row, full, digest, owner_id(row["id"]), self.inventory)
            stores = {"project": {operation_key(wrapper): K.stored_bytes(wrapper)}, "application": {}, "content": {digest: data}}
            snapshot = wrapper["record"]["snapshot_id"]
            owner = owner_id(row["id"])
            other = next(name for name in sorted(self.inventory["operation_owners"]) if name != row["id"])
            by_owner, exact = "operation read by owner id", "operation read by exact snapshot"

            def lookup(reader, project, owner_operation_id, snapshot_id, use=stores, row=row, tier=tier):
                return {reader: matrix_measure(lambda: recover_operation(self.registry, self.family, self.inventory, use, row, tier, project,
                                                                        owner_operation_id, snapshot_id))}
            legal = dict(lookup(by_owner, full["s"], owner, None), **lookup(exact, full["s"], owner, snapshot))

            def case(obligation, kind, expected, outcomes, row=row, tier=tier, legal=legal, detail=None):
                self.record("operation lookup", obligation, kind, row, tier, lambda name: name in outcomes, set(expected), outcomes, legal,
                            detail=detail)
            case("owner_operation_id", "missing", {"snapshot_selector_required"}, lookup(by_owner, full["s"], None, None),
                 detail="and no snapshot_id selector")
            self.skip("operation lookup", "snapshot_id", "missing", "either selector")
            for name in ("project_id", "owner_operation_id"):
                self.skip("operation lookup", name, "duplicate", "argument")
            case("project_id", "missing", {"project_id_invalid"}, lookup(by_owner, None, owner, None))
            for kind, bad in MATRIX_TYPES:
                case("project_id", kind, {"project_id_invalid"}, lookup(by_owner, bad, owner, None))
                case("owner_operation_id", kind, {"owner_id_invalid"}, lookup(by_owner, full["s"], bad, None))
                case("snapshot_id", kind, {"snapshot_id_invalid"}, lookup(exact, full["s"], owner, bad))
            case("project_id", "crossed", {"snapshot_missing"}, lookup(by_owner, full["s"] + "-other", owner, None))
            moved = copy.deepcopy(wrapper)
            moved["project_id"] = full["s"] + "-other"
            for holder in (moved, moved["record"]):
                holder["scope"] = workflow_scope("project", moved["project_id"])
            elsewhere = {"project": {operation_key(moved): K.stored_bytes(moved)}, "application": {}, "content": {digest: data}}
            case("project_id", "crossed", {"owner_join_mismatch"}, lookup(by_owner, moved["project_id"], owner, None, elsewhere),
                 detail="a record stored under that project whose evidence names another project")
            case("owner_operation_id", "wrong owner", {"snapshot_missing"}, lookup(by_owner, full["s"], owner_id(other), None))
            case("snapshot_id", "stale", {"snapshot_missing"}, lookup(exact, full["s"], owner, snapshot + "-superseded"))
            twin = copy.deepcopy(wrapper)
            twin["record"]["owner_operation_id"] = owner + "-twin"
            doubled = dict(stores, project=dict(stores["project"], **{operation_key(twin): K.stored_bytes(twin)}))
            case("snapshot_id", "duplicate", {"snapshot_ambiguous"}, lookup(exact, full["s"], None, snapshot, doubled))

    def writers(self):
        for row, tier in self.signatures():
            if not any(OPERATION_READERS(name) for name in self.base(row, tier)):
                continue
            vector = self.vectors[row["id"]][tier]
            full, data, digest = evidence_object(self.inventory, row, "operation", vector)
            wrapper = operation_snapshot(row, full, digest, owner_id(row["id"]), self.inventory)
            donor = next(self.vectors[row["id"]][label] for label in self.vectors[row["id"]]
                         if label != tier and tier_partition(row, label)["scope"] == "operation")
            dfull, _, ddigest = evidence_object(self.inventory, row, "operation", donor)
            changed = operation_snapshot(row, dfull, ddigest, owner_id(row["id"]), self.inventory)
            only = applies_to("operation writer")

            def write(*wrappers):
                stores = {"project": {}, "application": {}, "content": {}}
                for item in wrappers[:-1]:
                    store_operation(stores, item, self.inventory)
                return {"operation writer": matrix_measure(lambda: store_operation(stores, wrappers[-1], self.inventory))}
            self.record("operation record", "stored operation record", "duplicate", row, tier, only, {"record_immutable"},
                        write(wrapper, changed), write(wrapper, wrapper), detail="a different record in an occupied immutable slot")
            for obligation, kind, change, code, detail in WRITER_SCOPE_CASES:
                self.record("operation record", obligation, kind, row, tier, only, {code}, write(change(copy.deepcopy(wrapper))), write(wrapper),
                            detail=detail + ", at the writer")
            huge = operation_snapshot(row, full, digest, "x" * 16000, self.inventory)
            fits = operation_snapshot(row, full, digest, "x" * 1024, self.inventory)
            self.record("operation record", "stored operation record", "wrong owner", row, tier, only, {"value_too_large"},
                        write(huge), write(fits), detail="encoded value above the Storage family cap")
            self.case("operation record", "stored operation record", "wrong owner", row, tier, OPERATION_READERS,
                      {"value_too_large"}, tamper={"wrapper": lambda w: at_path(w, ("record", "owner_operation_id"), "x" * 16000)},
                      detail="encoded value above the Storage family cap")
        row = self.rows[SESSION_REGISTRATION]
        tier = "operation.readable"
        vector = self.vectors[row["id"]][tier]
        full, data, digest = evidence_object(self.inventory, row, "operation", vector)
        wrapper = chat_ask_record(full, digest)
        changed = copy.deepcopy(wrapper)
        changed["record"]["run_id"] = str(changed["record"]["run_id"]) + "-other"

        def chat_write(*wrappers):
            stores = {"project": {}, "application": {}, "content": {digest: data}}
            for item in wrappers[:-1]:
                store_chat_ask(stores, item)
            return {"chat writer": matrix_measure(lambda: store_chat_ask(stores, wrappers[-1]))}
        self.record("chat ask record", "stored chat ask", "duplicate", row, tier, applies_to("chat writer"), {"record_immutable"},
                    chat_write(wrapper, changed), chat_write(wrapper, wrapper), detail="a different record in an occupied immutable slot")
        for obligation, kind, change, code, detail in WRITER_SCOPE_CASES:
            self.record("chat ask record", obligation, kind, row, tier, applies_to("chat writer"), {code},
                        chat_write(change(copy.deepcopy(wrapper))), chat_write(wrapper), detail=detail + ", at the writer")
        for row, tier in self.targets():
            if not any(EXECUTOR_READERS(name) for name in self.base(row, tier)):
                continue
            vector = self.vectors[row["id"]][tier]
            full, data, digest = evidence_object(self.inventory, row, tier_partition(row, tier)["scope"], vector)
            context = executor_context(self.root, full, K.key(full)[2], "PSA1")
            snapshot = application_snapshot(full, digest, "PSA1", "T-admitting")
            other = dict(context, operational_identity=dict(context["operational_identity"], identity_id="B"))

            def unit_write(second, context=context, snapshot=snapshot, digest=digest, data=data):
                stores = {"project": {}, "application": {}, "content": {digest: data}}
                store_executor_unit(stores, context, snapshot)
                return {"Executor writer": matrix_measure(lambda: store_executor_unit(stores, second, snapshot))}
            self.record("Executor unit context", "stored unit context", "duplicate", row, tier, applies_to("Executor writer"),
                        {"record_immutable"}, unit_write(other), unit_write(context), detail="a different record in an occupied immutable slot")

    def web_scope_arguments(self, fx):
        web = OWNER_RULES["current"].web
        site = fx["web"]["hosts"][0]
        restrictions = [["include_paths", ["list", [["s", "/manual/**"]]]], ["exclude_paths", ["list", [["s", "/manual/private/**"]]]]]
        crawl = web.invocation("webcrawl", "R1", [site], "/manual/start", extra=restrictions)
        allowed = web.follow_on["webcrawl"]
        issued = web.declaration_for(crawl, allowed)
        carried = issued["arguments"]["webmap"]
        current = {"chat": "chat-1", "epoch": 1, "run": "R1", "lifetime": "life-1", "surface": "assistant_chat"}
        probe = web.invocation("webmap", "R1", [site], "/manual/page", extra=carried)
        row = self.rows[WEB_GRANT_REGISTRATION]
        tier = "webcrawl grant to webmap"
        both = applies_to("Web issuance", "Web coverage")

        def outcomes(arguments):
            declaration = copy.deepcopy(issued)
            declaration["arguments"]["webmap"] = arguments
            stored = web.session_of(crawl, declaration, "chat-1", 1, "life-1")
            try:
                covered = web.coverage(stored, current, probe, K.key(probe[0])[2])
            except (KeyError, TypeError, AttributeError, ValueError, IndexError) as error:
                covered = "unhandled " + type(error).__name__
            return {"Web issuance": matrix_measure(lambda: web.issue(crawl, declaration)),
                    "Web coverage": "resolved" if covered == "covered" else covered}
        legal = outcomes(carried)
        widened = {"include_paths": ["list", [["s", "/**"]]], "exclude_paths": ["list", []], "max_depth": ["i", "99"],
                   "max_pages": ["i", "99999"], "same_origin_only": ["b", "false"]}

        def ordered(pairs):
            return sorted(pairs, key=lambda pair: str(pair[0]))
        defaults = web.scope_defaults["webmap"]
        granted = {name: K.to_native(value) for name, value in carried}

        def omission_widens(name):
            if name in Web.PATH_ARGUMENTS:
                return True
            if name in Web.LIMIT_ARGUMENTS:
                return defaults[name] > granted[name]
            return granted[name] is True and defaults[name] is not True
        for name, value in carried:
            rest = [pair for pair in carried if pair[0] != name]
            if omission_widens(name):
                self.record("Web scope argument", name, "missing", row, tier, both, {"declaration_widens_grant"}, outcomes(rest), legal)
            else:
                self.skip("Web scope argument", name, "missing", "owner default")
                self.report.equal(outcomes(rest)["Web issuance"], "resolved", "matrix Web scope argument " + name
                                  + " omitted where the webmap owner default equals the grant's value issues")
            self.record("Web scope argument", name, "crossed", row, tier, both, {"declaration_widens_grant"},
                        outcomes(ordered(rest + [[name, widened[name]]])), legal)
            self.record("Web scope argument", name, "duplicate", row, tier, both, {"duplicate_field_name"},
                        outcomes(ordered(rest + [[name, widened[name]], [name, value]])), legal)
            for kind, bad in MATRIX_TYPES:
                typed = bad if isinstance(bad, float) else K.native(bad)
                if not isinstance(typed, float) and typed[0] == value[0]:
                    self.skip("Web scope argument", name, kind, "same tag")
                    continue
                self.record("Web scope argument", name, kind, row, tier, both, {"declaration_widens_grant", "declaration_invalid", "typed_shape"},
                            outcomes(ordered(rest + [[name, typed]])), legal)

    def policy_precedence(self):
        invocation = {"namespace": "tools", "name": "edit"}
        row = {"id": "policy"}
        only = applies_to("live policy decision")
        context = {"project": "P", "lane": "L"}
        scopes = {"project": {"level": "project", "project": "P"}, "lane": {"level": "lane", "project": "P", "lane": "L"}}

        def decide(rules):
            decided = Policy(copy.deepcopy(rules), defaults={"edit": "allow"}).decide(context, invocation)
            return {"live policy decision": decided["decision"] + ":" + decided["layer"]}
        for deny_level, loose_level in (("project", "project"), ("project", "lane"), ("lane", "lane"), ("lane", "project")):
            deny = {"id": "deny", "action": "deny", "namespace": ["tools"], "selector": "edit", "scope": scopes[deny_level]}
            for action in ("allow", "ask"):
                loose = {"id": "loose", "action": action, "namespace": ["tools"], "selector": "edit", "mappable": False,
                         "scope": scopes[loose_level]}
                for order, rules in (("after", [deny, loose]), ("before", [loose, deny])):
                    self.record("policy rule precedence", "precedence", "crossed", row, deny_level + "/" + loose_level, only, {"deny:" + deny_level},
                                decide(rules), decide([loose]), legal_outcome="ask:unmappable",
                                detail=f"unmappable {action} at {loose_level} {order} a definite {deny_level} deny")


def matrix_outcome_text(outcome):
    return outcome if isinstance(outcome, str) else json.dumps(outcome)


MATRIX_KINDS = ("missing", "wrong type 1", "wrong type true", "wrong type 1.0", "wrong owner", "stale", "duplicate", "crossed")
MATRIX_SURFACES = ("identity_members", "identity_projections", "identity_subjects", "identity_components", "identity_applicability", "tool_web_subjects", "identity_roots", "identity_attestations", "evidence_records",
                   "companion_joins", "activation", "operation_wrappers", "operation_lookups", "writers", "owner_joins", "plugin_invocations",
                   "node_snapshots", "executor_units", "chat_asks", "policies", "policy_precedence")
MATRIX_FIXTURE_SURFACES = ("sessions", "web_sessions", "declarations", "web_scope_arguments")


def check_obligation_matrix(report, fx, root):
    MATRIX_ROWS.clear()
    MATRIX_FALLBACKS.clear()
    MATRIX_SKIPS.clear()
    matrix = CompanionMatrix(report, fx, root, plan_schema_registry(root))
    for name in MATRIX_SURFACES:
        getattr(matrix, name)()
    for name in MATRIX_FIXTURE_SURFACES:
        getattr(matrix, name)(fx)
    obligations = {}
    for row_id, _, _ in MATRIX_ROWS:
        parts = row_id.split("|")
        obligations.setdefault(parts[0], {}).setdefault(parts[3], set()).add(parts[4])
    for record, obligation in MATRIX_SKIPS:
        obligations.setdefault(record, {}).setdefault(obligation, set())
    for record, members in sorted(obligations.items()):
        seen = set().union(*members.values())
        excused = set(MATRIX_NOT_APPLICABLE.get(record, {}))
        relations = set(MATRIX_RELATIONS.get(record, {}))
        report.equal(sorted(excused & seen), [], "matrix " + record + " names no reason against a case kind it generates")
        report.equal(sorted(relations - set(MATRIX_RELATION_KINDS)), [], "matrix " + record + " scopes only relation kinds to some members")
        report.equal(sorted(relations - seen), [], "matrix " + record + " generates every relation kind it scopes to some members")
        report.equal(sorted(set(MATRIX_KINDS) - seen - excused - relations), [],
                     "matrix " + record + " covers every case kind or names why one does not apply")
        for obligation, kinds in sorted(members.items()):
            skipped = set(MATRIX_SKIPS.get((record, obligation), {}))
            report.equal(sorted(skipped & kinds), [], "matrix " + record + " " + obligation + " excuses no kind it generates")
            report.equal(sorted(set(MATRIX_KINDS) - kinds - skipped - excused - relations), [],
                         "matrix " + record + " " + obligation + " covers every case kind or names the rule that excuses it")
    report.ok(matrix.size["failing"] == len(MATRIX_ROWS) and matrix.size["neighbour"] == len(MATRIX_ROWS),
              "matrix every failing row has a legal neighbour row", size=matrix.size)
    for row_id, reader, outcome in MATRIX_FALLBACKS:
        report.ok(row_id.startswith("admitted identity member|") and fallback_allowed(reader, outcome),
                  "matrix " + row_id + " proved-absent neighbour falls back to the shipped vector at " + reader
                  + " only because that reader's owner record requires the member", outcome=outcome)
    matrix.size["fallbacks"] = len(MATRIX_FALLBACKS)
    return matrix.size


def require_result(result, expected):
    if result != expected:
        raise K.Refused("unexpected_result", json.dumps(result))
    return result


def special_routes(fx, root, registry, measure):
    inventory = fx["evidence_companions"]
    rows = {row["id"]: row for row in inventory["registrations"]}
    vectors = fx["companion_vectors"]
    out = {}
    chat = rows[SESSION_REGISTRATION]
    vector = vectors[chat["id"]]["operation.readable"]
    full, data, digest = evidence_object(inventory, chat, "operation", vector)
    stores = {"project": {}, "application": {}, "content": {digest: data}}
    key = commit_chat_ask(stores, chat_ask_record(full, digest), full, vector["subject"])
    out["chat ask read"] = measure(lambda: recover_chat_ask(registry, inventory, stores, chat, "operation.readable", key))
    web = OWNER_RULES["current"].web
    grant_row = rows[WEB_GRANT_REGISTRATION]
    tier = "operation.readable"
    gvector = vectors[grant_row["id"]][tier]
    partition = tier_partition(grant_row, tier)
    gfull, gdata, gdigest = evidence_object(inventory, grant_row, partition["scope"], gvector)
    joins = recovered_joins(grant_row["id"], tier, partition["scope"], partition["snapshot"], gdata, gdigest, K.key(gfull)[2])
    inv = (gfull, gvector["subject"], K.H(K.J(gvector["subject"][4])))
    durable = {"declarations": {}, "approvals": {}}
    scope_ref = record_session_approval(durable, K.key(gfull)[2], gdigest, web.declaration_for(inv, web.follow_on[gfull["to"]]),
                                        inventory["edition"])
    out["session declaration recovery"] = measure(lambda: recover_session_declaration(inventory, web, joins, grant_row, tier, durable, scope_ref))
    site, org = fx["web"]["hosts"][:2]
    grant = web.invocation("batch_webextract", "R1", [site, org], "/start")
    session = web.issue(grant, web.declaration_for(grant, web.follow_on["batch_webextract"]))
    follow = web.invocation("webextract", "R1", [site], "/next")
    current = {"chat": "chat-1", "epoch": 1, "run": "R1", "lifetime": "life-1", "surface": "assistant_chat"}
    out["Web coverage"] = measure(lambda: require_result(web.coverage(session, current, follow, K.key(follow[0])[2]), "covered"))
    p, _, _, records, s1, _, _ = base_inputs(fx)
    held = {}
    expected = fx["vectors"]["expected"]
    out["session_outcome"] = measure(lambda: require_result(session_outcome(
        {}, records["e1"], s1, p, expected, tamper=lambda store, grant, fresh: held.update(parts=copy.deepcopy((store, grant, fresh)))), "reuse"))
    out["reuse"] = measure(lambda: reuse(*held["parts"]))
    rule = {"id": "d", "order": 0, "action": "deny", "namespace": ["tools"], "selector": "edit", "scope": {"level": "project", "project": "P"}}
    invocation = {"namespace": "tools", "name": "edit"}
    out["live policy decision"] = measure(lambda: require_result(Policy([rule]).decide({"project": "P"}, invocation)["decision"], "deny"))
    out["cold policy match"] = measure(lambda: require_result(match_set([rule], {"project": "P"}, invocation), [0]))
    return out


def reader_routes(fx, root, registry):
    inventory = fx["evidence_companions"]
    routes = []
    for row in inventory["registrations"]:
        if not registration_active(inventory, row["id"]):
            continue
        for tier, vector in fx["companion_vectors"][row["id"]].items():
            outcomes = reader_outcomes(registry, inventory, root, row, tier, vector, measure=reached)
            for reader, result in sorted(outcomes.items()):
                routes.append((row["id"] + " " + tier, reader, result))
            if tier_partition(row, tier)["snapshot"] != OPERATION_SNAPSHOT:
                continue
            for join in registered_joins(inventory["operation_owners"][row["id"]]):
                if join_reader(join) not in outcomes:
                    selected = reader_outcomes(registry, inventory, root, row, tier, join_vector(vector, join), measure=reached)
                    routes.append((row["id"] + " " + tier + " target action " + join["action"], join_reader(join), selected[join_reader(join)]))
    routes += [("special", reader, result) for reader, result in sorted(special_routes(fx, root, registry, reached).items())]
    return routes


def route_failures(routes):
    failures = []
    for place, reader, (outcome, names) in routes:
        required = required_validators(reader)
        if required is None or outcome != "resolved" or not required <= set(names):
            failures.append([place, reader, outcome, sorted(set(required or ()) - set(names))])
    return failures


def check_reader_routes(report, fx, root):
    registry = plan_schema_registry(root)
    routes = reader_routes(fx, root, registry)
    for place, reader, (outcome, names) in routes:
        required = required_validators(reader)
        report.ok(required is not None and outcome == "resolved" and required <= set(names),
                  f"route {place} {reader} resolves through its shared validators", required=sorted(required or ()), outcome=outcome, reached=names)
    families = {prefix for prefix, _ in READER_VALIDATORS}
    reached_families = {prefix for prefix, _ in READER_VALIDATORS for _, reader, _ in routes
                        if reader == prefix or reader.startswith(prefix)}
    report.equal(sorted(families - reached_families), [], "route every reader family is exercised")
    inventory = fx["evidence_companions"]
    joins = {join_reader(join) for name, declared in inventory["operation_owners"].items()
             if registration_active(inventory, name) for join in registered_joins(declared)}
    report.equal(sorted(joins - {reader for _, reader, _ in routes}), [], "route every registered owner join is exercised")
    names = {name for _, _, (_, reached_names) in routes for name in reached_names}
    report.equal(sorted(set(SHARED_VALIDATOR_HOMES) - names), [], "route every shared reader validator is reached by some reader")
    report.equal(sorted(SHARED_VALIDATOR_NAMES - set(SHARED_VALIDATOR_HOMES) - WRITER_VALIDATORS), [],
                 "route every shared validator is either a reader validator with a home or a writer")
    for name, (holder, attribute) in sorted(SHARED_VALIDATOR_HOMES.items()):
        original = vars(holder)[attribute]
        replacement = classmethod(original.__func__.__wrapped__) if isinstance(original, classmethod) else original.__wrapped__
        setattr(holder, attribute, replacement)
        try:
            bypassed = route_failures(reader_routes(fx, root, registry))
        finally:
            setattr(holder, attribute, original)
        report.ok(bool(bypassed), f"route a reader that bypasses {name} fails the route check", bypassed=len(bypassed))
    row = next(item for item in fx["evidence_companions"]["registrations"] if registration_active(fx["evidence_companions"], item["id"]))
    saved = OWNER_RULES.pop("current")
    try:
        report.refused(lambda: admitted_identity(row, {}, [], {}, []), "owner_rules_unavailable",
                       "route the shared identity validator refuses when no current owner edition is installed")
    finally:
        OWNER_RULES["current"] = saved
    for bad in (None, 1, []):
        report.refused(lambda bad=bad: admitted_identity(row, bad, [], {}, []), "record_type",
                       f"route the shared identity validator refuses a {type(bad).__name__} member map")
    for bad in (None, 1, [], {}):
        report.refused(lambda bad=bad: decode_record(bad, "route"), "record_undecodable",
                       f"route stored-record decoding refuses a {type(bad).__name__} value")
    return len(routes)


MODULE = sys.modules[__name__]
WRITER_VALIDATORS = {"operation_writer", "chat_ask_writer", "executor_unit_writer"}
SHARED_VALIDATOR_HOMES = {
    "admitted_identity": (MODULE, "admitted_identity"), "evidence_record": (MODULE, "evidence_record"),
    "companion_join": (MODULE, "resolve_companion"), "session_evidence": (MODULE, "resolve_evidence"),
    "session_request": (MODULE, "session_request"), "web_issuance": (MODULE, "web_issuance"), "web_declaration": (Web, "declaration_mismatch"),
    "owner_join_record": (MODULE, "owner_join_binding"), "operation_record": (MODULE, "operation_read"),
    "plugin_invocation": (MODULE, "plugin_invocation"), "chat_ask_stored": (MODULE, "chat_ask_stored"),
    "executor_unit_record": (MODULE, "executor_unit_record"), "snapshot_record": (MODULE, "resolve_snapshot_copy"),
    "scope_rule": (Policy, "scope_coverage"),
}


def check_final_owner_readers(report, fx, root, registry):
    inventory = fx["evidence_companions"]
    rows = {row["id"]: row for row in inventory["registrations"]}
    vectors = fx["companion_vectors"]
    web = OWNER_RULES["current"].web
    site, org = fx["web"]["hosts"][:2]
    upload = fx["web"]["open_high_batchweb"]["non_read_actions"]
    unclassified = fx["web"]["open_high_batchweb"]["unclassified_actions"]
    round_two = ["web", "example.com", "https://example.com", "https://example.com/a"]

    def with_subject(subject, **record):
        return lambda vector: restated(vector, record=dict(vector["record"], **record), subject=copy.deepcopy(subject))

    def round_two_subject(vector):
        moved = copy.deepcopy(vector)
        moved["subject"][4] = copy.deepcopy(round_two)
        moved["subject"][8] = ["read", ["fields", "web", "read", [["format", ["s", "markdown"]]]]]
        return moved

    hostless = copy.deepcopy(vectors["AS-EC-28"]["readable"]["subject"])
    hostless[4][2] = None
    grant = web.invocation("batch_webextract", "R1", [site, org], "/start")
    cases = (("AS-EC-28", "positive control: the shipped invocation", lambda v: v, "resolved"),
             ("AS-EC-28", "the round-two subject", round_two_subject, "admission_invalid"),
             ("AS-EC-28", "a hostless webfetch member", lambda v: dict(v, subject=copy.deepcopy(hostless)), "admission_invalid"),
             ("AS-EC-28", "positive control: an extract invocation carrying the suite's upload",
              with_subject(web.invocation("webextract", "R1", [site], "/start", actions=upload)[1], to="webextract", f="extract", h="H", e="E"), "resolved"),
             ("AS-EC-29", "positive control: the shipped granting admission", lambda v: v, "resolved"),
             ("AS-EC-29", "the round-two subject", round_two_subject, "grant_invalid"),
             ("AS-EC-29", "positive control: the reviewer's two-host batch extract grant with plain reads",
              with_subject(grant[1], to="batch_webextract", f="extract", h="H", e="E"), "resolved"),
             ("AS-EC-29", "the reviewer's two-host batch extract grant with the suite's non-read actions",
              with_subject(web.invocation("batch_webextract", "R1", [site, org], "/start", actions=upload)[1], to="batch_webextract", f="extract", h="H",
                           e="E"),
              "grant_not_host_scoped_read"),
             ("AS-EC-29", "the reviewer's two-host batch extract grant with the suite's unclassified actions",
              with_subject(web.invocation("batch_webextract", "R1", [site, org], "/start", actions=unclassified)[1], to="batch_webextract",
                           f="extract", h="H", e="E"), "grant_not_host_scoped_read"),
             ("AS-EC-29", "a batch grant with concurrency 11",
              lambda v: dict(v, subject=web_variant((K.bind(v["record"], v["subject"]), v["subject"], None),
                                                    pairs=[[n, ["i", "11"] if n == "concurrency" else x] for n, x in v["subject"][8][1][3]])[1]),
              "grant_member_invalid"),
             ("AS-EC-27", "positive control: the shipped discovery projection", lambda v: v, "resolved"),
             ("AS-EC-27", "the discovery subject with every protected leaf replaced by plain text and no attestations",
              lambda v: dict(v, subject=stripped_leaves(v["subject"]), attestations=[]), "protected_leaf_missing"),
             ("AS-EC-10", "positive control: the shipped Executor unit", lambda v: v, "resolved"),
             ("AS-EC-10", "the old role executor", lambda v: dict(v, record=dict(v["record"], ro="executor")),
              {"*": "member_owner_invalid", "Executor unit read": "owner_record_invalid"}),
             ("AS-EC-10", "an owner role outside the closed role list", lambda v: dict(v, record=dict(v["record"], ro="7")),
              {"*": "member_owner_invalid", "Executor unit read": "owner_record_invalid"}),
             ("AS-EC-11", "positive control: the shipped host command", lambda v: v, "resolved"),
             ("AS-EC-11", "the old role executor", lambda v: dict(v, record=dict(v["record"], ro="executor")), "member_owner_invalid"))
    for name, label, change, expected in cases:
        row = rows[name]
        for tier, vector in vectors[name].items():
            outcomes = reader_outcomes(registry, inventory, root, row, tier, change(copy.deepcopy(vector)))
            report.ok(len(outcomes) >= (3 if tier.startswith("operation") else 1), f"FR2-A1 {name} {tier} every reader of the variant is exercised",
                      readers=sorted(outcomes))
            wanted = {reader: expected.get(reader, expected["*"]) if isinstance(expected, dict) else expected for reader in outcomes}
            report.equal(outcomes, wanted, f"FR2-A1 {name} {tier} {label} is " + ("refused" if "resolved" not in wanted.values() else "resolved")
                         + " on every reader")


def check_final_chat_location(report, registry, inventory, chat, tier, vector):
    label = f"AS-EC-09 {tier} FR2-A5/N4"
    subject = vector["subject"]
    report.equal([vector["record"].get("h"), vector["record"].get("e")], list(RUNTIME_LOCATION),
                 label + " the shipped ask binds the actual execution Host and Environment")
    report.ok("h" not in vector["inapplicable"] and "e" not in vector["inapplicable"], label + " the shipped ask no longer marks h and e inapplicable")

    def built(record):
        full, data, digest = evidence_object(inventory, chat, "operation", restated(vector, record=record))
        return full, {"project": {}, "application": {}, "content": {digest: data}}, chat_ask_record(full, digest)

    def recovered(stores, key):
        return route_outcome(lambda: recover_chat_ask(registry, inventory, stores, chat, tier, key))

    full, stores, wrapper = built(vector["record"])
    for representation in ("inline", "external"):
        probe = copy.deepcopy(stores)
        key = commit_chat_ask(probe, wrapper, full, subject, external=representation == "external")
        report.equal(recovered(probe, key), "resolved", f"{label} positive control: the {representation} ask at its actual location resolves")
    redesign = {code: value for code, value in vector["record"].items() if code not in ("h", "e")}
    cases = (("Host H2 beside a root on H", dict(vector["record"], h="H2"), "root_context_mismatch"),
             ("Environment E2 beside a root on E", dict(vector["record"], e="E2"), "root_context_mismatch"),
             ("the redesign's record without h and e", redesign, "execution_location_unbound"),
             ("Host omitted only", {k: v for k, v in vector["record"].items() if k != "h"}, "execution_location_unbound"))
    for name, record, shared in cases:
        cfull, cstores, cwrapper = built(record)
        report.refused(lambda: commit_chat_ask(copy.deepcopy(cstores), cwrapper, cfull, subject), "execution_location_mismatch",
                       f"{label} the writer refuses an ask with {name}")
        for representation in ("inline", "external"):
            for where, location in (("the actual runtime location", RUNTIME_LOCATION),
                                    ("the location the map claims", (record.get("h", "H"), record.get("e", "E")))):
                probe = copy.deepcopy(cstores)
                key = store_chat_ask(probe, cwrapper)
                commit_request_original(probe, cwrapper, cfull, subject, external=representation == "external", location=location)
                report.equal(recovered(probe, key), shared,
                             f"{label} a {representation} ask with {name}, its original written at {where} past the writer, refuses")
    for name, location in (("no execution location", None), ("an empty Host", ("", "E")), ("a Host given as a number", (7, "E")),
                           ("a one-part location", ("H",))):
        report.refused(lambda location=location: commit_chat_ask(copy.deepcopy(stores), wrapper, full, subject, location=location),
                       "execution_location_unverified", f"{label} the writer refuses {name}")
    report.refused(lambda: commit_chat_ask(copy.deepcopy(stores), wrapper, full, subject, location=("H2", "E")), "execution_location_mismatch",
                   f"{label} the writer refuses an ask whose actual runtime location is another Host")
    for position, name in ((0, "Host H2"), (1, "Environment E2")):
        moved = copy.deepcopy(subject)
        moved[7][2][0][position] = name.split()[-1]
        report.refused(lambda moved=moved: commit_chat_ask(copy.deepcopy(stores), wrapper, full, moved), "execution_location_mismatch",
                       f"{label} the writer refuses an ask whose root tuple is on {name} beside its map and runtime location")


def check_copy_partition(report, inventory, joins, consumer, source, partition, label, location=None):
    chosen = partition_tier(source, partition)
    key = joins["owners"][(source["id"], chosen)]["key"]
    report.equal(resolve_copy(inventory, joins, consumer, key, partition=partition, location=location), key,
                 label + " resolves to its exact source key")
    full = resolve_companion(inventory, joins, source, chosen)[0]
    report.refused(lambda: resolve_copy(inventory, joins, consumer, K.key(K.drop_run(full))[2] if "r" in full
                                        else key + "x", partition=partition, location=location), "copy_mismatch",
                   label + " refuses a projected copy")
    other = [r for r in inventory["registrations"] if r["id"] != source["id"] and r["status"] == "enabled"][0]
    report.refused(lambda: resolve_copy(inventory, joins, consumer, joins["owners"][(other["id"], "readable")]["key"],
                                        partition=partition, location=location), "copy_mismatch", label + " refuses another source's key")
    pending = dict(consumer, source="AS-EC-35", partition="computer")
    report.refused(lambda: resolve_copy(inventory, joins, pending, key), "registration_pending",
                   label + " repointed to the pending Computer registration refuses")
    for other_partition in [p["scope"] for p in source["partitions"] if p["scope"] not in consumer_partitions(consumer)]:
        report.refused(lambda: resolve_copy(inventory, joins, consumer, key, partition=other_partition, location=location),
                       "consumer_partition_unregistered", label + " refuses an unlisted " + other_partition + " partition")


def check_snapshot_join_copies(report, inventory, joins, consumer, location, row, registry):
    rows = {r["id"]: r for r in inventory["registrations"]}
    eligible = snapshot_join_sources(inventory)
    label = "copy " + consumer["consumer"] + ("" if location is None else " at " + location)
    report.ok(len(eligible) > 1 and "AS-EC-01" in eligible and "AS-EC-15" in eligible,
              label + " F3-8 selects among every registration with a node-bound permission_snapshot_record.v1 partition")

    custodies = {}

    def copied(key, snapshot, tier, custody=None):
        held = custodies.get(snapshot_store_key(snapshot)) if custody is None else custody
        return resolve_copy(inventory, joins, consumer, key, tier=tier, location=location, snapshot=snapshot, registry=registry, custody=held)

    for name in eligible:
        for tier in ("readable", "overflow"):
            chosen = partition_tier(rows[name], "project", tier)
            key = joins["owners"][(name, chosen)]["key"]
            full = resolve_companion(inventory, joins, rows[name], chosen)[0]
            subject = decode_record(joins["store"][joins["snapshots"][(name, chosen)]["evidence_ref"]], name)["subject"]
            snapshot = project_snapshot(full, joins["snapshots"][(name, chosen)]["evidence_ref"], key, node_id=full["n"], subject=subject)
            event = attempt_event(full["s"], full.get("r"), full["n"], "A1", snapshot["snapshot_id"])
            custodies.clear()
            custodies[snapshot_store_key(snapshot)] = snapshot_custody(snapshot, event)
            report.equal(copied(key, snapshot, tier), key, f"{label} F3-8 {name} {tier} actual node-bound snapshot round-trips")
            check_snapshot_custody_binding(report, copied, key, snapshot, event, full, tier, f"{label} FR2-H7 {name} {tier}")
            writer = "AS-EC-01" if name != "AS-EC-01" else "AS-EC-02"
            foreign = joins["owners"][(writer, partition_tier(rows[writer], "project", tier))]["key"]
            report.refused(lambda snapshot=snapshot, foreign=foreign: copied(foreign, resealed(snapshot, approval_scope_key=foreign), tier),
                           "copy_mismatch", f"{label} F3-8 {name} {tier} another writer's key on the same join refuses")
            report.refused(lambda snapshot=snapshot, foreign=foreign: copied(foreign, snapshot, tier),
                           "copy_mismatch", f"{label} F3-8 {name} {tier} a copy that differs from its snapshot refuses")
            report.refused(lambda snapshot=snapshot, foreign=foreign, key=key: copied(key, resealed(snapshot, approval_scope_key=foreign), tier),
                           "copy_mismatch", f"{label} F3-8 {name} {tier} a snapshot carrying another writer's key refuses")
            check_snapshot_identity(report, copied, key, snapshot, full, tier, f"{label} R-6 {name} {tier}")
    ineligible = [r["id"] for r in inventory["registrations"] if r["status"] == "enabled" and r["id"] not in eligible][0]
    tier = partition_tier(rows[ineligible], rows[ineligible]["partitions"][0]["scope"])
    key = joins["owners"][(ineligible, tier)]["key"]
    snapshot = project_snapshot({"s": "P", "r": "R1"}, joins["snapshots"][(ineligible, tier)]["evidence_ref"], key)
    custodies[snapshot_store_key(snapshot)] = snapshot_custody(snapshot, attempt_event("P", "R1", "N1", "A1", snapshot["snapshot_id"]))
    report.refused(lambda: copied(key, snapshot, "readable"), "copy_source_ineligible",
                   f"{label} F3-8 a snapshot joined to {ineligible}, which has no node-bound snapshot partition, refuses")
    report.refused(lambda: resolve_copy(inventory, joins, consumer, key, location=location, registry=registry), "snapshot_join_missing",
                   label + " F3-8 a copy with no authenticated snapshot join refuses")
    unresolved = project_snapshot({"s": "P", "r": "R1"}, "0" * 64, key)
    report.refused(lambda: copied(key, unresolved, "readable"), "snapshot_join_unresolved",
                   label + " F3-8 a snapshot whose decision context names no evidence object refuses")
    for mirror in [item for item in row["owners"] if "dt_approval_" in item]:
        first = joins["owners"][("AS-EC-01", "readable")]["key"]
        report.equal(resolve_copy(inventory, joins, consumer, first, location=mirror), first,
                     f"{label} F3-8 the DT mirror {mirror.rsplit(':', 1)[1]} stays restricted to AS-EC-01")
        other = joins["owners"][("AS-EC-15", "readable")]["key"]
        report.refused(lambda mirror=mirror, other=other: resolve_copy(inventory, joins, consumer, other, location=mirror),
                       "copy_mismatch", f"{label} F3-8 the DT mirror {mirror.rsplit(':', 1)[1]} refuses AS-EC-15's node-bound key")


def check_snapshot_custody_binding(report, copied, key, snapshot, event, full, tier, label):
    report.refused(lambda: copied(key, snapshot, tier, custody={"snapshots": {}, "integrity": {}, "events": {}}), "snapshot_unresolved",
                   label + " a copy whose snapshot is not stored at its registered key refuses")
    report.refused(lambda: copied(key, snapshot, tier, custody=False), "snapshot_custody_missing",
                   label + " a reader given no snapshot custody refuses rather than trusting the presented copy")
    for field, value in (("attempt_id", "A2"), ("source_event_ref", "event:other"), ("integrity_ref", "integrity:other"),
                         ("snapshot_id", "PS-other")):
        candidate = resealed(snapshot, **{field: value})
        expected = "snapshot_unresolved" if field == "snapshot_id" else "snapshot_copy_mismatch"
        report.refused(lambda candidate=candidate: copied(key, candidate, tier, custody=snapshot_custody(snapshot, event)), expected,
                       f"{label} a resealed candidate with only {field} changed differs from the stored immutable snapshot")
        forged = snapshot_custody(candidate, event)
        if field == "integrity_ref":
            forged["integrity"] = {snapshot["integrity_ref"]: integrity_receipt(snapshot)}
            expected = "snapshot_integrity_unbound"
        elif field == "source_event_ref":
            forged["events"] = {snapshot["source_event_ref"]: copy.deepcopy(event)}
            expected = "snapshot_lineage_mismatch"
        else:
            expected = "snapshot_lineage_mismatch"
        report.refused(lambda candidate=candidate, forged=forged: copied(key, candidate, tier, custody=forged), expected,
                       f"{label} a candidate with only {field} changed, stored at its own key, fails its source event and integrity receipt")
    unsealed = dict(snapshot, integrity_ref="integrity:other")
    report.refused(lambda: copied(key, unsealed, tier, custody=snapshot_custody(snapshot, event)), "snapshot_copy_mismatch",
                   label + " the final read's integrity_ref change without recomputing the digest refuses")
    held = snapshot_custody(snapshot, event)
    report.refused(lambda: write_snapshot(held, resealed(snapshot, attempt_id="A2")), "snapshot_immutable",
                   label + " the stored snapshot cannot be replaced at its registered key")
    report.equal(copied(key, snapshot, tier, custody=held), key, label + " positive control: the stored snapshot with its receipt and event resolves")
    for field, value in (("project_id", "P-wrong"), ("run_id", "R-wrong"), ("thread_id", "T-wrong"), ("execution_role", "reviewer")):
        candidate = resealed(snapshot, actor_surface_context=dict(snapshot["actor_surface_context"], **{field: value}))
        report.refused(lambda candidate=candidate: copied(key, candidate, tier, custody=snapshot_custody(candidate, event)),
                       "snapshot_context_mismatch", f"{label} an actor context {field} that contradicts the resolved map refuses")
    for field, value in (("repo_id", "repo-wrong"), ("worktree_id", "wt-wrong")):
        candidate = resealed(snapshot, runtime_identity_context=dict(snapshot["runtime_identity_context"], **{field: value}))
        report.refused(lambda candidate=candidate: copied(key, candidate, tier, custody=snapshot_custody(candidate, event)),
                       "snapshot_context_mismatch", f"{label} a runtime context {field} that contradicts the admitted subject refuses")
    matching = resealed(snapshot, actor_surface_context=dict(snapshot["actor_surface_context"], project_id=full["s"], run_id=full.get("r")))
    report.equal(copied(key, matching, tier, custody=snapshot_custody(matching, event)), key,
                 label + " positive control: an actor context naming the resolved Project and run resolves")


def check_snapshot_identity(report, copied, key, snapshot, full, tier, label):
    report.refused(lambda: resolve_snapshot_copy({}, {}, {"consumer": "unvalidated"}, key, tier, "project", snapshot, None), "snapshot_invalid",
                   label + " a reader without the owner schema refuses rather than skipping validation")
    for field, value in (("project_id", "P2"), ("node_id", "N2"), ("run_id", "R2")):
        report.refused(lambda field=field, value=value: copied(key, dict(snapshot, **{field: value}), tier), "snapshot_integrity_mismatch",
                       f"{label} the recheck's snapshot with only {field} changed fails its integrity hash")
        report.refused(lambda field=field, value=value: copied(key, resealed(snapshot, **{field: value}), tier), "snapshot_identity_mismatch",
                       f"{label} a resealed snapshot with only {field} changed differs from the resolved map")
    if full.get("r") is not None:
        report.refused(lambda: copied(key, resealed(snapshot, run_id=None), tier), "snapshot_identity_mismatch",
                       label + " a resealed snapshot that drops the applicable run differs from the resolved map")
    report.refused(lambda: copied(key, dict(snapshot, integrity_sha256="0" * 64), tier), "snapshot_integrity_mismatch",
                   label + " the recheck's snapshot with only its integrity hash zeroed refuses")
    report.refused(lambda: copied(key, dict(snapshot, attempt_id="A2"), tier), "snapshot_integrity_mismatch",
                   label + " a snapshot with only its attempt changed fails its integrity hash")
    for field, value in (("attempt_id", ""), ("node_id", ""), ("project_id", ""), ("snapshot_id", "")):
        report.refused(lambda field=field, value=value: copied(key, resealed(snapshot, **{field: value}), tier), "snapshot_invalid",
                       f"{label} the recheck's resealed snapshot with an empty {field} fails the v1 schema")
    for field in ("attempt_id", "node_id", "integrity_sha256"):
        report.refused(lambda field=field: copied(key, {name: value for name, value in snapshot.items() if name != field}, tier),
                       "snapshot_invalid", f"{label} a snapshot without {field} fails the v1 schema")


def approval_id(key, grant_ref, edition, scope_ref):
    return K.H(K.J([key, grant_ref, edition, scope_ref]))


def record_session_approval(durable, key, grant_ref, declaration, edition):
    data = K.stored_bytes(declaration)
    scope_ref = K.H(data)
    durable["declarations"][scope_ref] = data
    durable["approvals"][approval_id(key, grant_ref, edition, scope_ref)] = {"grant_key": key, "grant_ref": grant_ref, "edition": edition,
                                                                             "scope_ref": scope_ref}
    return scope_ref


def recover_session_declaration(inventory, web, joins, row, tier, durable, scope_ref):
    full, key = resolve_companion(inventory, joins, row, tier)
    grant_ref = joins["snapshots"][(row["id"], tier)]["evidence_ref"]
    subject = decode_record(joins["store"][grant_ref], row["id"])["subject"]
    if not nonempty_text(scope_ref):
        raise K.Refused("fresh_approval_required", row["id"])
    approval = durable.get("approvals", {}).get(approval_id(key, grant_ref, inventory["edition"], scope_ref))
    data = durable.get("declarations", {}).get(scope_ref)
    if approval is None or not isinstance(data, (bytes, bytearray)) or K.H(bytes(data)) != scope_ref:
        raise K.Refused("fresh_approval_required", row["id"])
    if approval != {"grant_key": key, "grant_ref": grant_ref, "edition": inventory["edition"], "scope_ref": scope_ref}:
        raise K.Refused("fresh_approval_required", row["id"])
    declaration = decode_stored(data, row["id"])
    if web.declaration_mismatch(full, subject, declaration):
        raise K.Refused("fresh_approval_required", row["id"])
    return full, key, declaration


ROUND_TWO_WEB_WIRES = {
    "AS-EC-28": {
        "readable": "v.1:k.project:s.P:r.R1:ak.assistant__agent:a.A:n.N1:to.webfetch:f.read:sh.56064f7acd2f81231225b5883de2f1e73ef954437ab965077930628a40fc642a",
        "operation.readable": "v.1:k.project:s.P:r.R1:ak.assistant__agent:a.A:to.webfetch:f.read:sh.56064f7acd2f81231225b5883de2f1e73ef954437ab965077930628a40fc642a",
        "overflow": "v.1:k.project:rh.2b350fd5578e402923e5cee18719cfd2f2226a64d54e573015d639fba7301bf9",
        "operation.overflow": "v.1:k.project:rh.93abb370a72ab5346c677634a1a75d8e5469f78966e78642bad2d5ef724ccd86"},
    "AS-EC-29": {
        "readable": ("v.1:k.project:s.P:r.R1:ak.assistant__agent:a.A:n.N1:to.batch__webfetch:f.read:"
                     "sh.c31aeac403bb465a471ffa88192a09226896ad75e0833fe5cb74e7357b902c99"),
        "operation.readable": ("v.1:k.project:s.P:r.R1:ak.assistant__agent:a.A:to.batch__webfetch:f.read:"
                               "sh.c31aeac403bb465a471ffa88192a09226896ad75e0833fe5cb74e7357b902c99"),
        "overflow": "v.1:k.project:rh.e39a11d121774294761713421b4c47e6c8faef64f6cf80e270e397a5fcc9a56f",
        "operation.overflow": "v.1:k.project:rh.a4d65fdf86e81b9ed7595b0b8fcdc85f33d945e4d14a9380c235c5ae1bf333ed"}}


def web_variant(inv, path=None, pairs=None):
    full, subject, _ = inv
    moved = copy.deepcopy(subject)
    for member in (moved[4][1] if moved[4][0] == "web-batch" else [moved[4]]):
        if path is not None:
            member[3] = member[2] + path
    if pairs is not None:
        moved[8][1][3] = K.sorted_pairs(copy.deepcopy(pairs))
    return K.bind({key: value for key, value in full.items() if key != "sh"}, moved), moved, K.H(K.J(moved[4]))


def map_extra(session, follow):
    return session["live"]["declaration"]["arguments"][follow] if follow == "webmap" else ()


def follow_on_of(web, inv, tool, path):
    full, subject, _ = inv
    host = (subject[4][1][0] if subject[4][0] == "web-batch" else subject[4])[2]
    op = WEB_OPERATION[tool]
    member = ["web", tool + ":" + web.domains[host] if tool in DOMAIN_KEYED else tool, host, host + path]
    detail = [op, K.fields_effect(web.registry, "web", op, copy.deepcopy(web.args[tool]))]
    moved = K.effect_subject(op, member[1], subject[3], member, subject[5], subject[6], copy.deepcopy(subject[7]), detail)
    return K.bind(dict({k: v for k, v in full.items() if k != "sh"}, to=tool, f=op), moved), moved, K.H(K.J(member))


def check_recovered_declaration(report, web, inventory, row, tier, partition, vector, inv, label, joins):
    current = {"chat": "chat-1", "epoch": 1, "run": inv[0]["r"], "lifetime": "life-1", "surface": "assistant_chat"}
    tool = inv[0]["to"]
    own = tool.removeprefix("batch_")
    allowed = web.follow_on[tool]
    formats = ["formats", ["list", [["s", "markdown"]]]]
    grant_ref = joins["snapshots"][(row["id"], tier)]["evidence_ref"]
    durable = {"declarations": {}, "approvals": {}}
    issued = web.declaration_for(inv, allowed)
    web.issue(inv, issued)
    scope_ref = record_session_approval(durable, K.key(inv[0])[2], grant_ref, issued, inventory["edition"])
    _, _, declaration = recover_session_declaration(inventory, web, joins, row, tier, durable, scope_ref)
    report.equal(declaration, issued, label + " FR2-H8 recovery resolves the original declaration through its approved scope ref")
    shared = copy.deepcopy(durable)
    report.equal(record_session_approval(shared, K.key(dict(inv[0], r="R2"))[2], "1" * 64, issued, inventory["edition"]), scope_ref,
                 label + " M1 a second grant approving the same declaration shares its content by hash")
    report.equal(len(shared["approvals"]), 2, label + " M1 the second grant's approval is stored beside the first, not over it")
    report.equal(recover_session_declaration(inventory, web, joins, row, tier, shared, scope_ref)[2], issued,
                 label + " M1 the first grant still recovers its approval after a second grant approves the same declaration")
    for name, change in (("no approved scope ref", lambda d: None), ("a scope ref with no stored declaration", lambda d: d["declarations"].clear()),
                         ("declaration bytes that do not hash to the scope ref",
                          lambda d: d["declarations"].update({scope_ref: K.stored_bytes(dict(issued, tiers=["always_allowed", "session_granted"]))})),
                         ("an approval join naming another grant", lambda d: next(iter(d["approvals"].values())).update(grant_key=K.key(inv[0])[2] + "x")),
                         ("an approval join naming another grant ref", lambda d: next(iter(d["approvals"].values())).update(grant_ref="0" * 64)),
                         ("an approval join from another evidence edition", lambda d: next(iter(d["approvals"].values())).update(edition="other")),
                         ("an approval stored under another grant's identity",
                          lambda d: d["approvals"].update({approval_id("other", grant_ref, inventory["edition"], scope_ref): d["approvals"].popitem()[1]}))):
        broken = copy.deepcopy(durable)
        change(broken)
        ref = None if name == "no approved scope ref" else scope_ref
        report.refused(lambda broken=broken, ref=ref: recover_session_declaration(inventory, web, joins, row, tier, broken, ref),
                       "fresh_approval_required", f"{label} FR2-H8 {name} requires a fresh approval")
    escalated = dict(issued, tiers=["always_allowed"] if "session_granted" in issued["tiers"] else list(issued["tiers"]) + ["session_granted"])
    report.refused(lambda: web.issue(inv, escalated), "declaration_tier_mismatch", f"{label} FR2-H8 the grant cannot issue a declaration with other tiers")
    forged = copy.deepcopy(durable)
    forged_ref = record_session_approval(forged, K.key(inv[0])[2], grant_ref, escalated, inventory["edition"])
    report.refused(lambda: recover_session_declaration(inventory, web, joins, row, tier, forged, forged_ref), "fresh_approval_required",
                   f"{label} FR2-H8 a joined approval whose declaration the grant could not issue requires a fresh approval")
    if tool.startswith("batch_"):
        narrow = web.declaration_for(inv, ("webfetch", "batch_webfetch"))
        web.issue(inv, narrow)
        narrow_ref = record_session_approval(durable, K.key(inv[0])[2], grant_ref, narrow, inventory["edition"])
        report.ok(narrow_ref != scope_ref, label + " FR2-H8 two approvals over the same grant have different approved scope refs")
        extract = follow_on_of(web, inv, "webextract", "/another")
        for name, ref, expected in (("the fetch-only approval", narrow_ref, "tool_not_declared"), ("the four-read approval", scope_ref, "covered")):
            _, _, recovered = recover_session_declaration(inventory, web, joins, row, tier, durable, ref)
            report.equal(web.coverage(web.issue(inv, recovered), current, extract, K.key(extract[0])[2]), expected,
                         f"{label} FR2-H8 a same-run extract at /another under {name} recovered by its own scope ref")
    report.ok(formats in declaration["arguments"][own], label + " R-8 the recovered declaration keeps the granting formats explicitly")
    session = web.issue(inv, declaration)
    report.equal(web.coverage(session, current, inv, K.key(inv[0])[2]), "covered", label + " R-8 the original call itself is covered")
    moved = web_variant(inv, "/next")
    wire = K.key(moved[0])[2]
    report.equal(web.coverage(session, current, moved, wire), "covered",
                 label + " R-8 the recheck's follow-on at /next with the granting formats is covered")
    pairs = inv[1][8][1][3]
    for name, changed in (("formats changed to html", [[n, ["list", [["s", "html"]]] if n == "formats" else v] for n, v in pairs]),
                          ("formats omitted", [pair for pair in pairs if pair[0] != "formats"])):
        probe = web_variant(inv, "/next", changed)
        report.equal(web.coverage(session, current, probe, K.key(probe[0])[2]), "limits_drift",
                     f"{label} R-8 a follow-on with {name} refused")
    narrowed = web.declaration(tool, web.grant_origins(inv[1]), allowed)
    report.ok(formats not in narrowed["arguments"][own], label + " R-8 the round-3 declaration drops the granting formats")
    report.refused(lambda: web.issue(inv, narrowed), "declaration_grant_mismatch",
                   label + " R-8 a declaration that drops the granting formats refused at issuance")
    report.equal(web.coverage(web.session_of(inv, narrowed, "chat-1", 1, "life-1"), current, moved, wire), "declaration_grant_mismatch",
                 label + " R-8 a stored declaration that drops the granting formats refused when resolved")
    scalar = copy.deepcopy(vector)
    scalar["subject"][8][1][3] = K.sorted_pairs([pair for pair in pairs if pair[0] != "formats"] + [["format", ["s", "markdown"]]])
    scalar_full, scalar_data, scalar_digest = evidence_object(inventory, row, partition["scope"], scalar)
    scalar_joins = recovered_joins(row["id"], tier, partition["scope"], partition["snapshot"], scalar_data, scalar_digest, K.key(scalar_full)[2])
    report.equal(route_outcome(lambda: resolve_companion(inventory, scalar_joins, row, tier)),
                 "grant_member_invalid" if row["context"] == OwnerRules.WEB_GRANT else "member_invalid",
                 label + " R-1 a recovered grant with the recheck's scalar format refused at recovery")


def check_web_companions(report, fx, root):
    inventory = fx["evidence_companions"]
    rows = {row["id"]: row for row in inventory["registrations"]}
    p, b, z, records, *_ = base_inputs(fx)
    web = Web(fx, registry_of(fx), {"e1": records["e1"], "p": p}, root)
    site, org = fx["web"]["hosts"][:2]
    reads = ("webfetch", "webextract", "batch_webfetch", "batch_webextract")
    round_two = {"AS-EC-28": ["web", "example.com", "https://example.com", "https://example.com/a"],
                 "AS-EC-29": ["web", "example.com", "https://example.com", "https://example.com/a"]}
    for name in ("AS-EC-28", "AS-EC-29"):
        row = rows[name]
        for tier, vector in fx["companion_vectors"][name].items():
            label = f"{name} {tier} F3-7"
            partition = tier_partition(row, tier)
            full, data, digest = evidence_object(inventory, row, partition["scope"], vector)
            joins = recovered_joins(name, tier, partition["scope"], partition["snapshot"], data, digest, K.key(full)[2])
            report.equal(resolve_companion(inventory, joins, row, tier), (full, K.key(full)[2]),
                         label + " recovers immutably and passes owner admission together")
            inv = (full, vector["subject"], K.H(K.J(vector["subject"][4])))
            report.ok(web.valid(inv), label + " the recovered map, stored subject and target ref pass Web admission")
            report.ok(all(not list(web.validator.iter_errors(effect)) for _, effect in web.member_effects(inv)),
                      label + " every decomposed member validates as WebActionInput")
            check_recovered_declaration(report, web, inventory, row, tier, partition, vector, inv, label, joins)
            if name == "AS-EC-29":
                report.equal([member[2] for member in vector["subject"][4][1]], [site, org], label + " batch members keep their order")
                session = web.issue(inv, web.declaration_for(inv, reads))
                report.equal(json.loads(session["store"][session["live"]["issuance"]])["declaration"]["tool"], "batch_webfetch",
                             label + " the session declaration is bound at issuance")
                report.refused(lambda inv=inv: web.issue(inv, web.declaration("webcrawl", [site, org], ("webcrawl", "webmap", "webextract",
                                                                                                         "webfetch"))),
                               "declaration_grant_mismatch", label + " a declaration of another tool is refused at issuance")
            shipped = copy.deepcopy(vector)
            shipped["subject"][4] = copy.deepcopy(round_two[name])
            shipped["subject"][8] = ["read", ["fields", "web", "read", [["format", ["s", "markdown"]]]]]
            bad_full, bad_data, bad_digest = evidence_object(inventory, row, partition["scope"], shipped)
            report.equal(K.key(bad_full)[2], ROUND_TWO_WEB_WIRES[name][tier],
                         label + " the round-two shipped vector is rebuilt byte for byte (its shipped key wire)")
            bad_joins = recovered_joins(name, tier, partition["scope"], partition["snapshot"], bad_data, bad_digest, K.key(bad_full)[2])
            report.equal(route_outcome(lambda: resolve_companion(inventory, bad_joins, row, tier)),
                         "grant_invalid" if name == "AS-EC-29" else "admission_invalid",
                         label + " the round-two shipped vector is refused with a controlled code")
            bad_inv = (bad_full, shipped["subject"], K.H(K.J(shipped["subject"][4])))
            report.equal(web.admission(bad_inv), "admission_invalid", label + " round-two vector fails Web admission without raising")
            member = {"web_operation": "read", "tool_id": "webfetch", "url": "https://example.com/a", "format": "markdown"}
            report.ok(bool(list(web.validator.iter_errors(member))), label + " a scalar format member fails WebActionInput")


def check_companions(report, fx, root):
    report.section("evidence_companion_coverage")
    inventory = fx["evidence_companions"]
    report.equal(inventory["edition"], "pm.approval_scope_evidence.v1", "evidence companion edition")
    storage_registry = load_json(root, "Plans/storage_value_registry.json")
    ps_rows = table_rows(unit_text(root, PERMISSIONS, inventory["permissions_unit"]), PS_COLUMNS)
    sp_rows = table_rows(unit_text(root, STORAGE, inventory["storage_unit"]), SP_COLUMNS)
    failures = companion_failures(inventory, ps_rows, sp_rows, registry=storage_registry)
    report.equal(failures, [], "Evidence companion coverage")
    check_copy_consumers(report, inventory, root)
    specs = fx["admission"]["producers"]
    vectors = fx["companion_vectors"]
    joins = build_joins(inventory, vectors)
    dictionary = member_dictionary(unit_text(root, PERMISSIONS, inventory["permissions_unit"]))
    owners = inventory["member_owners"]
    check_vector_refusals(report, fx, root, specs, dictionary, owners)
    check_owner_record_routes(report, fx, root)
    check_web_companions(report, fx, root)
    rows = {row["id"]: row for row in inventory["registrations"]}
    for row in inventory["registrations"]:
        name = row["id"]
        tiers = vectors[name]
        report.equal(sorted({tier_partition(row, tier)["scope"] for tier in tiers}),
                     sorted(p["scope"] for p in row["partitions"]), f"{name} vectors cover every registered partition")
        for tier, vector in tiers.items():
            full = K.bind(vector["record"], vector["subject"])
            raw, length, wire = K.key(full)
            report.equal(wire, vector["wire"], f"{name} {tier} fixture")
            report.ok(raw <= 256 if tier.endswith("readable") else raw > 256 and length == K.OVERFLOW_LENGTH[full["k"]],
                      f"{name} {tier} tier")
            try:
                admit_record(specs, row, vector["record"], vector.get("inapplicable"), dictionary)
                admitted = "admitted"
            except K.Refused as error:
                admitted = error.code
            report.equal(admitted, "admitted", f"{name} {tier} admissible under {row['admission']}")
            report.equal(member_owner_failures(root, owners, row, vector["record"]), [],
                         f"{name} {tier} members valid under their owner definitions")
            report.equal(subject_failures(row, vector, fx["protected_slots"]), [],
                         f"{name} {tier} subject is a real owner effect with proven inapplicable slots")
            report.ok(partition_matches(tier_partition(row, tier), full), f"{name} {tier} record fits its partition")
            if row["status"] == "enabled":
                report.equal(resolve_companion(inventory, joins, row, tier), (full, wire),
                             f"{name} {tier} immutable resolution through evidence, snapshot and owner record")
                check_join_mutations(report, inventory, joins, row, tier, rows)
            else:
                report.refused(lambda row=row, tier=tier: resolve_companion(inventory, joins, row, tier),
                               "registration_pending", f"{name} {tier} pending physical registration refuses minting")
        index = [i for i, cells in enumerate(ps_rows) if cells[0] == name][0]
        sindex = [i for i, cells in enumerate(sp_rows) if cells[0] == name][0]
        mutations = {
            "companion removed": (ps_rows[:index] + ps_rows[index + 1:], sp_rows),
            "companion misbound": (ps_rows[:index] + [ps_rows[index][:5] + ["misbound"] + ps_rows[index][6:]]
                                   + ps_rows[index + 1:], sp_rows),
            "Storage registration removed": (ps_rows, sp_rows[:sindex] + sp_rows[sindex + 1:]),
            "Storage binding misbound": (ps_rows, sp_rows[:sindex] + [sp_rows[sindex][:2] + ["misbound"]
                                                                       + sp_rows[sindex][3:]] + sp_rows[sindex + 1:]),
            "producer enabled early": (ps_rows[:index] + [ps_rows[index][:-1] + ["producer, companion, Storage binding"]]
                                       + ps_rows[index + 1:], sp_rows),
        }
        for label, (ps_mut, sp_mut) in mutations.items():
            report.ok(bool(companion_failures(inventory, ps_mut, sp_mut, registry=storage_registry)),
                      f"{name} {label} fails acceptance")
        early = copy.deepcopy(inventory)
        log = early["activation_log"]
        events = [i for i, event in enumerate(log) if event[1] == name]
        log[events[0]], log[events[-1]] = log[events[-1]], log[events[0]]
        report.ok(bool(companion_failures(early, ps_rows, sp_rows, registry=storage_registry)),
                  f"{name} activation order reversed fails acceptance")
        dropped = copy.deepcopy(inventory)
        dropped["registrations"] = [r for r in dropped["registrations"] if r["id"] != name]
        dropped["producers"] = [dict(p, registrations=[r for r in p["registrations"] if r != name],
                                     contexts=[c for r, c in zip(p["registrations"], p["contexts"]) if r != name])
                                for p in dropped["producers"]]
        report.ok(bool(companion_failures(dropped, [c for c in ps_rows if c[0] != name],
                                          [c for c in sp_rows if c[0] != name], registry=storage_registry)),
                  f"{name} dropping the route fails acceptance")
        disabled = copy.deepcopy(inventory)
        disabled["producers"] = [dict(p, registrations=[r for r in p["registrations"] if r != name],
                                      contexts=[c for r, c in zip(p["registrations"], p["contexts"]) if r != name])
                                 for p in disabled["producers"]]
        report.ok(bool(companion_failures(disabled, ps_rows, sp_rows, registry=storage_registry)),
                  f"{name} disabling its producer fails acceptance")
    for producer in inventory["producers"]:
        for target in ("AS-EC-35", "AS-EC-01"):
            if producer["registrations"][0] == target:
                continue
            moved = copy.deepcopy(inventory)
            entry = [p for p in moved["producers"] if p["producer"] == producer["producer"]][0]
            entry["registrations"] = [target] + entry["registrations"][1:]
            report.ok(bool(companion_failures(moved, ps_rows, sp_rows, registry=storage_registry)),
                      f"{producer['producer']} repointed to {target} fails acceptance")
    copies = {row["consumer"]: row for row in copy_rows(unit_text(root, PERMISSIONS, inventory["permissions_unit"]))}
    snapshot_registry = plan_schema_registry(root)
    for consumer in inventory["consumers"]:
        clauses = source_clauses(consumer["source"])
        for clause, covered in clauses:
            location = None if covered is None else next(item for item in copies[consumer["consumer"]]["owners"]
                                                         if item.endswith("family:" + covered[0]) or item.endswith("/" + covered[0]))
            if clause == NODE_SNAPSHOT_JOIN:
                check_snapshot_join_copies(report, inventory, joins, consumer, location, copies[consumer["consumer"]], snapshot_registry)
                continue
            source = rows.get(clause)
            for partition in consumer_partitions(consumer):
                label = "copy " + consumer["consumer"] + " (" + partition + ")" + ("" if location is None else " at " + location)
                if not report.ok(source is not None and source["status"] == "enabled"
                                 and partition in [p["scope"] for p in source["partitions"]],
                                 label + " traces to an enabled source in a registered partition"):
                    continue
                check_copy_partition(report, inventory, joins, consumer, source, partition, label, location)
        repointed = copy.deepcopy(inventory)
        [c for c in repointed["consumers"] if c["consumer"] == consumer["consumer"]][0].update(source="AS-EC-35",
                                                                                           partition="computer")
        report.ok(bool(companion_failures(repointed, ps_rows, sp_rows, registry=storage_registry)),
                  "copy " + consumer["consumer"] + " repointed to the pending Computer registration fails acceptance")
    unpending = copy.deepcopy(inventory)
    [r for r in unpending["registrations"] if r["id"] == "AS-EC-35"][0]["status"] = "enabled"
    report.ok(bool(companion_failures(unpending, ps_rows, sp_rows, registry=storage_registry)),
              "AS-EC-35 enabled while its physical registration is pending fails acceptance")
    unclassified = copy.deepcopy(inventory)
    unclassified["producers"].append({"producer": "unregistered producer", "registrations": []})
    report.ok(bool(companion_failures(unclassified, ps_rows, sp_rows, registry=storage_registry)),
              "an unclassified producer fails")
    stray = copy.deepcopy(inventory)
    stray["consumers"].append({"consumer": "stray copy", "source": "AS-EC-99", "partition": "project"})
    report.ok(bool(companion_failures(stray, ps_rows, sp_rows, registry=storage_registry)),
              "a copy traced to no enabled source fails")
    application_only = [cells if cells[0] != "AS-EC-24" else
                        [cells[0], "application store of storage_instance_id and server_id",
                         "permission_snapshot_record.application.v1 source_revisions entry to a pm.approval_scope_evidence.v1 "
                         "object in the SP-337 content-addressed store", cells[3], cells[4]] for cells in sp_rows]
    report.ok(("partition_unregistered", "AS-EC-24", "project") in
              companion_failures(inventory, ps_rows, application_only, registry=storage_registry),
              "AS-EC-24 without its SP-353 Project denial partition fails acceptance")
    operation_names = sorted(row["id"] for row in inventory["registrations"] if any(
        partition["snapshot"] == OPERATION_SNAPSHOT for partition in row["partitions"]))
    for label, state, change in (
            ("without the node-free Project snapshot family", "unregistered",
             lambda reg: reg.update(families=[f for f in reg["families"] if f["family_id"] != OPERATION_FAMILY])),
            ("with the node-free Project snapshot family not materialized", "unmaterialized",
             lambda reg: [f for f in reg["families"] if f["family_id"] == OPERATION_FAMILY][0].update(status="planned")),
            ("with the node-free Project snapshot family claiming native adoption", "adoption_overclaimed",
             lambda reg: [f for f in reg["families"] if f["family_id"] == OPERATION_FAMILY][0].update(
                 producer=["Plans/Permissions_System.md#PS-113 sole owner for node-free Project admissions"]))):
        changed = copy.deepcopy(storage_registry)
        change(changed)
        report.equal(sorted(f[1] for f in companion_failures(inventory, ps_rows, sp_rows, registry=changed)
                            if f[0] == "storage_family_" + state), operation_names,
                     "every node-free registration " + label + " fails acceptance")
    no_project = copy.deepcopy(rows["AS-EC-24"])
    no_project["partitions"] = [p for p in no_project["partitions"] if p["scope"] != "project"]
    report.refused(lambda: tier_partition(no_project, "project.readable"), "partition_unregistered",
                   "a Project denial cannot resolve without its registered partition")


def relinked(joins, key, change):
    changed = copy.deepcopy(joins)
    snapshot = changed["snapshots"][key]
    evidence = json.loads(changed["store"][snapshot["evidence_ref"]])
    change(evidence)
    data = K.stored_bytes(evidence)
    snapshot["evidence_ref"] = K.H(data)
    changed["store"][snapshot["evidence_ref"]] = data
    changed["owners"][key]["snapshot_ref"] = K.H(K.stored_bytes(snapshot))
    return changed


def check_vector_refusals(report, fx, root, specs, dictionary, owners):
    inventory = fx["evidence_companions"]
    rows = {row["id"]: row for row in inventory["registrations"]}
    vectors = fx["companion_vectors"]
    unit, host, discovery = rows["AS-EC-10"], rows["AS-EC-11"], rows["AS-EC-27"]
    for row in (unit, host):
        for tier, vector in vectors[row["id"]].items():
            record = dict(vector["record"], ro="executor")
            report.equal(member_owner_failures(root, owners, row, record), [("member_owner_invalid", row["id"], "ro")],
                         f"{row['id']} {tier} role outside the Executor role enum fails")
    report.equal(member_owner_failures(root, owners, unit, dict(vectors["AS-EC-10"]["readable"]["record"], rb="unbound")),
                 [("member_owner_invalid", "AS-EC-10", "rb")], "AS-EC-10 binding outside the Executor binding enum fails")
    placeholder = dict(vectors["AS-EC-27"]["readable"], subject=["effect.v1", "discover_paths", "discover_paths", "fixture",
                                                                ["fixture", "route.discovery"], None, None, None,
                                                                ["discover_paths", ["fields", "fixture", "route.discovery", []]]],
                       subject_inapplicable=["repo_id", "worktree_id", "root_frame"])
    report.ok({"placeholder_subject", "effect_detail_empty", "protected_leaf_missing"} <=
              {f[0] for f in subject_failures(discovery, placeholder, fx["protected_slots"])},
              "a fixture-labelled discovery subject with empty effect fields and no protected query fails")
    real = vectors["AS-EC-27"]["readable"]
    unprotected = copy.deepcopy(real)
    unprotected["subject"][8][3] = ["s", "where is the parser"]
    report.ok(("protected_leaf_missing", "AS-EC-27") in subject_failures(discovery, unprotected, fx["protected_slots"]),
              "a discovery subject with a raw query instead of its protected leaf fails")
    undeclared = dict(vectors["AS-EC-28"]["readable"], subject_inapplicable=[])
    report.ok(("subject_inapplicability_unproven", "AS-EC-28") in subject_failures(rows["AS-EC-28"], undeclared, fx["protected_slots"]),
              "a null subject slot without a declared proof fails")
    overclaimed = dict(vectors["AS-EC-15"]["readable"], subject_inapplicable=["repo_id"])
    report.ok(("subject_inapplicability_unproven", "AS-EC-15") in subject_failures(rows["AS-EC-15"], overclaimed, fx["protected_slots"]),
              "a declared inapplicable slot that holds a value fails")
    vector = vectors["AS-EC-10"]["readable"]
    for label, inapplicable, record, code in (
            ("an absent member with no proof", {c: v for c, v in vector["inapplicable"].items() if c != "t"}, vector["record"], "applicability_unknown"),
            ("a proof citing a dictionary row without the member", dict(vector["inapplicable"], t="k s"), vector["record"], "inapplicable_proof"),
            ("a proof naming no dictionary row", dict(vector["inapplicable"], t="t r"), vector["record"], "inapplicable_proof"),
            ("a member both supplied and proved inapplicable", vector["inapplicable"], dict(vector["record"], t="T"), "contradictory_applicability")):
        report.refused(lambda inapplicable=inapplicable, record=record: admit_record(specs, unit, record, inapplicable, dictionary),
                       code, "AS-EC-10 with " + label + " is refused")
    joins = build_joins(inventory, vectors)
    for tier in vectors["AS-EC-27"]:
        key = ("AS-EC-27", tier)
        report.refused(lambda: resolve_companion(inventory, relinked(joins, key, lambda e: e.update(attestations=[])), discovery, tier),
                       "attestation_missing", f"AS-EC-27 {tier} evidence without its protected-leaf attestations is refused")
        report.refused(lambda: resolve_companion(inventory, relinked(joins, key, lambda e: e["attestations"][0].update(integrity="0" * 64)),
                                                 discovery, tier),
                       "attestation_invalid", f"AS-EC-27 {tier} evidence with a forged attestation is refused")
        report.refused(lambda: resolve_companion(inventory, relinked(joins, key, lambda e: e["attestations"].append(copy.deepcopy(e["attestations"][0]))),
                                                 discovery, tier),
                       "attestation_missing", f"AS-EC-27 {tier} evidence with a duplicated attestation is refused")


def check_copy_consumers(report, inventory, root):
    text = unit_text(root, PERMISSIONS, inventory["permissions_unit"])
    copies = copy_rows(text)
    locations = shared_key_locations(root)
    report.equal(consumer_failures(inventory, copies, root, locations), [],
                 "pure copy consumers match the PS-113 owner table and cover every shared key reference")
    report.ok(len(locations) >= len(copies), "every owner table row has a repository key reference to cover")
    first = inventory["consumers"][0]["consumer"]

    def edited(change):
        changed = copy.deepcopy(inventory)
        change(changed)
        return changed

    def failed(changed_inventory=inventory, changed_copies=copies):
        return consumer_failures(changed_inventory, changed_copies, root, locations)

    for target in ("AS-EC-17", "AS-EC-02"):
        moved = edited(lambda c, target=target: c["consumers"][0].update(source=target))
        report.ok(("consumer_source_mismatch", first) in failed(moved),
                  "inventory copy repointed to the enabled writer " + target + " fails")
    report.ok(len([f for f in failed(edited(lambda c: c.update(consumers=[]))) if f[0] == "consumer_row_missing"]) == len(copies),
              "removing every inventory consumer row fails for each owner row")
    report.ok(("consumer_row_missing", first) in failed(edited(lambda c: c["consumers"].pop(0))),
              "removing one inventory consumer row fails")
    report.ok(("consumer_not_in_owner_table", "stray copy") in
              failed(edited(lambda c: c["consumers"].append({"consumer": "stray copy", "source": "AS-EC-01", "partition": "project"}))),
              "an inventory copy absent from the owner table fails")
    dropped = copies[1:]
    report.ok(any(f[0] == "consumer_location_unlisted" for f in failed(changed_copies=dropped)),
              "an owner table without a row leaves its key references unlisted")
    pending = [dict(copies[0], source="AS-EC-35", partition="computer")] + copies[1:]
    report.ok(("consumer_source_not_enabled", first) in failed(edited(lambda c: c["consumers"][0].update(source="AS-EC-35", partition="computer")), pending),
              "an owner row and inventory copy both repointed to the pending registration fail")
    doubled = copies + [dict(copies[0], consumer="second holder")]
    report.ok(any(f[0] == "consumer_location_ambiguous" for f in failed(changed_copies=doubled)),
              "a key reference held by two owner rows fails")
    for label, location in (("a missing pointer", "Plans/dt_event_contracts.schema.json#/$defs/absent_definition"),
                            ("a location without the key reference", "Plans/dt_event_contracts.schema.json#/$defs/tool_denied/required"),
                            ("a missing Storage family", STORAGE_REGISTRY + "#family:absent_family")):
        bad = [dict(copies[0], owners=copies[0]["owners"] + [location])] + copies[1:]
        report.ok(any(f[0] in ("consumer_owner_missing", "consumer_owner_unbound") and f[1] == first for f in failed(changed_copies=bad)),
                  "an owner row naming " + label + " fails")
    report.ok(("consumer_location_unlisted", "Plans/new_consumer.schema.json#/properties/approval_scope_key") in
              consumer_failures(inventory, copies, root, locations | {("Plans/new_consumer.schema.json", "/properties/approval_scope_key")}),
              "a new schema reference to the shared key with no owner row fails")


def check_join_mutations(report, inventory, joins, row, tier, rows):
    name = row["id"]
    label = f"{name} {tier}"
    key = (name, tier)
    other = [r for r in inventory["registrations"] if r["id"] != name and r["status"] == "enabled"][0]
    other_key = (other["id"], "readable")

    def attempt(change):
        changed = copy.deepcopy(joins)
        change(changed)
        return lambda: resolve_companion(inventory, changed, row, tier)

    report.refused(attempt(lambda j: j["store"].pop(j["snapshots"][key]["evidence_ref"])), "evidence_missing",
                   label + " evidence removed")
    report.refused(attempt(lambda j: j["snapshots"].pop(key)), "storage_binding_missing", label + " storage binding removed")
    report.refused(attempt(lambda j: j["owners"].pop(key)), "owner_record_missing", label + " owner record removed")

    def swap(j):
        j["snapshots"][key] = copy.deepcopy(j["snapshots"][other_key])
        j["owners"][key]["snapshot_ref"] = K.H(K.stored_bytes(j["snapshots"][key]))

    report.refused(attempt(swap), "registration_mismatch", label + " evidence and storage binding swapped with "
                   + other["id"])

    def repoint(j):
        j["snapshots"][key]["evidence_ref"] = j["snapshots"][other_key]["evidence_ref"]

    report.refused(attempt(repoint), "storage_binding_mismatch", label + " storage binding repointed to other evidence")

    def reorder(j):
        first = j["log"].index(["evidence", name, tier])
        last = j["log"].index(["owner", name, tier])
        j["log"][first], j["log"][last] = j["log"][last], j["log"][first]

    report.refused(attempt(reorder), "commit_order", label + " owner record committed before its evidence")

    def wrong_partition(j):
        j["snapshots"][key]["record"] = "permission_snapshot_record.other"
        j["owners"][key]["snapshot_ref"] = K.H(K.stored_bytes(j["snapshots"][key]))

    report.refused(attempt(wrong_partition), "partition_mismatch", label + " storage binding in an unregistered partition")

    def wrong_key(j):
        j["owners"][key]["key"] = j["owners"][other_key]["key"]

    report.refused(attempt(wrong_key), "key_map_mismatch", label + " owner record with another key")


def run(root):
    report = Report()
    fx = load_json(root, FIXTURES)
    report.section("fixture")
    report.equal(fx.get("schema_id"), "pm.approval_scope_contract_fixtures.v1", "fixture identity")
    report.equal(list(K.ORDER), fx["member_order"], "member order")
    try:
        install_owner_rules(fx, root)
        base = check_vectors(report, fx)
        check_serializer(report, fx, base)
        check_effects(report, fx, base)
        check_web(report, fx, base, root)
        check_policy(report, fx, base)
        check_sessions(report, fx, base, root)
        check_consumers(report, fx, root)
        check_companions(report, fx, root)
        report.section("reader_routes")
        check_reader_routes(report, fx, root)
        report.section("obligation_matrix")
        check_obligation_matrix(report, fx, root)
    except Exception as error:
        report.failures.append({"section": report.current, "check": "crashed", "detail": f"{type(error).__name__}: {error}"})
    return {"status": "pass" if not report.failures else "fail", "checks": report.checks,
            "sections": report.sections, "failures": report.failures}


def main():
    parser = argparse.ArgumentParser(description="PS-113 approval_scope_key contract checks")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    result = run(args.root.resolve())
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
