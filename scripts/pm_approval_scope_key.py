import hashlib
import json
import re

ORDER = tuple("k s sv ck c h e t r ak a x l pk sm n ro rb ap ra eb ac rp ep pf pi ri ei hr th up sf rm m to f sh".split())
POSITION = {code: index for index, code in enumerate(ORDER)}
LITERAL = frozenset(b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-")
HEX64 = re.compile(r"[0-9a-f]{64}")
HEX2 = re.compile(r"[0-9a-f]{2}")
WIRE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,255}")
DECIMAL = re.compile(r"0|[1-9][0-9]*")
INTEGER = re.compile(r"0|-?[1-9][0-9]*")
OVERFLOW_LENGTH = {"project": 81, "application": 85}
SCOPE_KINDS = ("project", "application")
COMPUTER_KINDS = ("server", "execution_host")
ACCESS = ("read", "change")
RULE_ACTIONS = ("allow", "ask", "deny")
CODECS = ("owner.v1", "fields.v1")


class Refused(Exception):
    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


def refuse(code, detail=""):
    raise Refused(code, detail)


def has_surrogate(text):
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in text)


def scalar_text(value, label="member"):
    if not isinstance(value, str):
        refuse("non_scalar_member", label)
    if not value:
        refuse("empty_member", label)
    if has_surrogate(value):
        refuse("lone_surrogate", label)
    return value


def tree(value):
    stack = [value]
    while stack:
        item = stack.pop()
        if item is None:
            continue
        if isinstance(item, str):
            if has_surrogate(item):
                refuse("lone_surrogate")
            continue
        if isinstance(item, list):
            stack.extend(item)
            continue
        refuse("subject_type", type(item).__name__)
    return value


def J(value):
    return json.dumps(tree(value), ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def H(data):
    return hashlib.sha256(data).hexdigest()


def escape(value):
    text = scalar_text(value)
    return "".join(chr(b) if b in LITERAL else "__" if b == 0x5F else "_%02x" % b for b in text.encode("utf-8"))


def unescape(text):
    if not text:
        refuse("empty_member")
    out = bytearray()
    index = 0
    while index < len(text):
        ch = text[index]
        if ch == "_":
            if text[index + 1:index + 2] == "_":
                out.append(0x5F)
                index += 2
                continue
            pair = text[index + 1:index + 3]
            if not HEX2.fullmatch(pair):
                refuse("malformed_escape", text)
            out.append(int(pair, 16))
            index += 3
            continue
        if ord(ch) > 0x7F or ord(ch) not in LITERAL:
            refuse("malformed_escape", text)
        out.append(ord(ch))
        index += 1
    try:
        value = out.decode("utf-8")
    except UnicodeDecodeError:
        refuse("malformed_utf8", text)
    if escape(value) != text:
        refuse("over_escape", text)
    return value


def validate_record(record):
    if not isinstance(record, dict):
        refuse("record_type", type(record).__name__)
    for code in record:
        if code not in POSITION:
            refuse("unregistered_member", str(code))
        scalar_text(record[code], code)
    if record.get("k") not in SCOPE_KINDS:
        refuse("scope_kind", repr(record.get("k")))
    if (record["k"] == "project") != ("s" in record):
        refuse("scope_project_mismatch", record["k"])
    if ("ck" in record) != ("c" in record):
        refuse("computer_pair")
    if "ck" in record and record["ck"] not in COMPUTER_KINDS:
        refuse("computer_kind", record["ck"])
    for code in ("f", "sh"):
        if code not in record:
            refuse("core_member_missing", code)
    if not HEX64.fullmatch(record["sh"]):
        refuse("subject_digest", record["sh"])
    return record


def readable(record):
    validate_record(record)
    return "v.1:" + ":".join(code + "." + escape(record[code]) for code in ORDER if code in record)


def key(record):
    raw = readable(record)
    if len(raw) <= 256:
        wire = raw
    else:
        wire = "v.1:k." + record["k"] + ":rh." + H(raw.encode("ascii"))
        if len(wire) != OVERFLOW_LENGTH[record["k"]]:
            refuse("overflow_length", wire)
    if not WIRE.fullmatch(wire):
        refuse("wire_grammar", wire)
    return len(raw), len(wire), wire


def parse(wire):
    if not isinstance(wire, str) or not WIRE.fullmatch(wire):
        refuse("wire_grammar", repr(wire))
    if not wire.startswith("v.1:"):
        refuse("unknown_version", wire)
    pairs = wire[4:].split(":")
    codes = []
    values = {}
    for pair in pairs:
        code, dot, value = pair.partition(".")
        if not dot:
            refuse("malformed_pair", pair)
        if code == "rh":
            if codes != ["k"] or len(pairs) != 2 or not HEX64.fullmatch(value):
                refuse("reserved_rh", wire)
            if len(wire) != OVERFLOW_LENGTH.get(values["k"], -1):
                refuse("overflow_length", wire)
            return {"overflow": True, "k": values["k"], "rh": value}
        if code not in POSITION:
            refuse("unregistered_member", code)
        if codes and POSITION[code] <= POSITION[codes[-1]]:
            refuse("repeated_member" if code in values else "reordered_member", code)
        codes.append(code)
        values[code] = unescape(value)
    if key(values)[2] != wire:
        refuse("non_canonical_wire", wire)
    return values


def verify(record, wire):
    if key(record)[2] != wire:
        refuse("key_map_mismatch", wire)
    return record


def drop_run(record):
    return {code: value for code, value in record.items() if code != "r"}


def decimal(value, label):
    if isinstance(value, str) and DECIMAL.fullmatch(value):
        return value
    refuse("unverifiable_revision", f"{label}={value!r}")


def access_value(value):
    if value in ACCESS:
        return value
    if isinstance(value, list) and len(value) == 3 and value[0] == "access" and value[1] in ACCESS and value[2] is not None:
        tree(value[2])
        return value
    refuse("root_access", repr(value))


def root_tuple(item, set_only):
    if not isinstance(item, list) or len(item) != 8:
        refuse("root_tuple_shape", repr(item)[:80])
    host, environment, root_ref, digest, grant_ref, kind, grant_revision, access = item
    for label, value in (("execution_host_id", host), ("execution_environment_id", environment),
                         ("root_ref", root_ref), ("kind", kind)):
        scalar_text(value, label)
    if not isinstance(digest, str) or not HEX64.fullmatch(digest):
        refuse("root_digest", repr(digest))
    if grant_ref is not None:
        scalar_text(grant_ref, "grant_ref")
    if set_only:
        if grant_revision is not None:
            refuse("set_only_grant_revision", root_ref)
    elif grant_ref is not None:
        decimal(grant_revision, "grant_revision")
    elif grant_revision is not None:
        refuse("grant_revision_without_grant", root_ref)
    access_value(access)
    return item


def roots(set_revision, tuples, *, set_only=False, host=None, environment=None):
    revision = None if set_revision is None else decimal(set_revision, "set_revision")
    if set_only and revision is None:
        refuse("set_only_without_revision")
    seen = {}
    facts = {}
    for item in tuples:
        root_tuple(item, set_only)
        identity = (item[0], item[1], item[2], item[4])
        if identity in seen:
            refuse("duplicate_root_tuple" if seen[identity] == item else "conflicting_root_tuple", item[2])
        seen[identity] = item
        place = (item[0], item[1], item[2])
        if facts.setdefault(place, (item[3], item[5])) != (item[3], item[5]):
            refuse("conflicting_root_tuple", item[2])
        if host is not None and (item[0], item[1]) != (host, environment):
            refuse("root_context_mismatch", item[2])
    return ["roots.v1", revision, sorted(tuples, key=J)]


def typed(value):
    if not isinstance(value, list) or not value or not isinstance(value[0], str):
        refuse("typed_shape", repr(value)[:80])
    tag = value[0]
    if tag == "null":
        if len(value) != 1:
            refuse("typed_shape", repr(value)[:80])
        return value
    if tag == "protected.v1":
        if not (len(value) == 5 and isinstance(value[1], str) and value[1] and isinstance(value[2], list) and value[2]
                and all(isinstance(part, str) and part for part in value[2]) and value[3] in CODECS
                and isinstance(value[4], str) and HEX64.fullmatch(value[4])):
            refuse("protected_leaf_shape", repr(value)[:80])
        return value
    if len(value) != 2:
        refuse("typed_shape", repr(value)[:80])
    body = value[1]
    if tag == "s":
        if not isinstance(body, str):
            refuse("typed_value", repr(value)[:80])
        tree(body)
    elif tag == "i":
        if not isinstance(body, str) or not INTEGER.fullmatch(body):
            refuse("typed_integer", repr(body))
    elif tag == "b":
        if body not in ("true", "false"):
            refuse("typed_boolean", repr(body))
    elif tag == "list":
        if not isinstance(body, list):
            refuse("typed_shape", repr(value)[:80])
        for item in body:
            typed(item)
    elif tag == "map":
        canonical_pairs(body)
    elif tag == "set":
        if not isinstance(body, list):
            refuse("typed_shape", repr(value)[:80])
        encoded = [J(typed(item)) for item in body]
        if len(set(encoded)) != len(encoded):
            refuse("duplicate_set_member")
        if encoded != sorted(encoded):
            refuse("unsorted_set")
    else:
        refuse("unsupported_type", tag)
    return value


def canonical_pairs(pairs):
    if not isinstance(pairs, list):
        refuse("typed_shape", "pairs")
    names = []
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2:
            refuse("typed_shape", "pair")
        names.append(scalar_text(pair[0], "field_name").encode("utf-8"))
        typed(pair[1])
    if len(set(names)) != len(names):
        refuse("duplicate_field_name")
    if names != sorted(names):
        refuse("unsorted_fields")
    return pairs


def sorted_pairs(pairs):
    if not isinstance(pairs, list):
        refuse("typed_shape", "pairs")
    names = set()
    for pair in pairs:
        if not isinstance(pair, list) or len(pair) != 2:
            refuse("typed_shape", "pair")
        name = scalar_text(pair[0], "field_name")
        if name in names:
            refuse("duplicate_field_name", name)
        names.add(name)
        typed(pair[1])
    return sorted(pairs, key=lambda pair: pair[0].encode("utf-8"))


def typed_set(values):
    for item in values:
        typed(item)
    encoded = [J(item) for item in values]
    if len(set(encoded)) != len(encoded):
        refuse("duplicate_set_member")
    return ["set", sorted(values, key=J)]


def native(value):
    if value is None:
        return ["null"]
    if isinstance(value, bool):
        return ["b", "true" if value else "false"]
    if isinstance(value, int):
        return ["i", str(value)]
    if isinstance(value, str):
        tree(value)
        return ["s", value]
    if isinstance(value, list):
        return ["list", [native(item) for item in value]]
    if isinstance(value, dict):
        return ["map", sorted_pairs([[name, native(item)] for name, item in value.items()])]
    if isinstance(value, (set, frozenset)):
        return typed_set([native(item) for item in value])
    refuse("lossy_conversion", type(value).__name__)


def to_native(value):
    typed(value)
    tag = value[0]
    if tag == "null":
        return None
    if tag == "s":
        return value[1]
    if tag == "i":
        return int(value[1])
    if tag == "b":
        return value[1] == "true"
    if tag == "list":
        return [to_native(item) for item in value[1]]
    if tag == "map":
        return {name: to_native(item) for name, item in value[1]}
    refuse("unsupported_type", tag)


class Registry:
    def __init__(self, recipes=(), slots=()):
        self.recipes = {}
        self.routes = {}
        for row in recipes:
            identity = (row["schema_id"], row["edition"], row["recipe_id"])
            self.recipes[identity] = row
            self.routes[(row["domain"], row["operation"])] = identity
        self.slots = {(row["domain"], tuple(row["path"])): row["codec"] for row in slots}

    def owner_recipe(self, schema_id, edition, recipe_id):
        identity = (schema_id, edition, recipe_id)
        if identity not in self.recipes:
            refuse("unregistered_owner_recipe", "/".join(map(str, identity)))
        return self.recipes[identity]


def owner_effect(registry, schema_id, edition, recipe_id, owner_bytes):
    registry.owner_recipe(schema_id, edition, recipe_id)
    if not isinstance(owner_bytes, (bytes, bytearray)):
        refuse("owner_bytes_type", type(owner_bytes).__name__)
    return ["owner", schema_id, edition, recipe_id, H(bytes(owner_bytes))]


def fields_effect(registry, domain, operation, pairs):
    scalar_text(domain, "owner_domain")
    scalar_text(operation, "operation")
    if (domain, operation) in registry.routes:
        refuse("registered_recipe_required", f"{domain}/{operation}")
    return ["fields", domain, operation, sorted_pairs(pairs)]


def owner_tuple(registry, value):
    if not (isinstance(value, list) and len(value) == 5 and value[0] == "owner"
            and isinstance(value[4], str) and HEX64.fullmatch(value[4])):
        refuse("owner_commitment_shape", repr(value)[:80])
    registry.owner_recipe(value[1], value[2], value[3])
    return value


def protected_digest(domain, path, codec, value):
    return H(J(["PS-113.protected.v1", domain, path, codec, value]))


def protected_leaf(registry, domain, path, codec, value):
    scalar_text(domain, "protected_domain")
    if not isinstance(path, list) or not path:
        refuse("protected_path", repr(path))
    for part in path:
        scalar_text(part, "protected_path")
    expected = registry.slots.get((domain, tuple(path)))
    if expected is None:
        refuse("unregistered_protected_slot", f"{domain}:{'/'.join(path)}")
    if codec != expected or codec not in CODECS:
        refuse("protected_codec", f"{codec}!={expected}")
    if codec == "owner.v1":
        owner_tuple(registry, value)
    else:
        typed(value)
    return ["protected.v1", domain, path, codec, protected_digest(domain, path, codec, value)]


def attestation(leaf, recipe, owner_revision, source, request_id):
    body = ["PS-113.attestation.v1", leaf, recipe, owner_revision, source, request_id]
    return {"leaf": leaf, "recipe": recipe, "owner_revision": owner_revision, "source": source,
            "request_id": request_id, "integrity": H(J(body))}


def verify_attestation(record):
    body = ["PS-113.attestation.v1", record["leaf"], record["recipe"], record["owner_revision"],
            record["source"], record["request_id"]]
    if record.get("integrity") != H(J(body)):
        refuse("attestation_invalid", record.get("source", ""))
    return record["leaf"]


def effect_subject(family, axis, purpose, target, repo_id, worktree_id, root_frame, detail):
    scalar_text(family, "family")
    return tree(["effect.v1", family, axis, purpose, target, repo_id, worktree_id, root_frame, detail])


def rule_axis(namespace, kind, selector):
    if kind not in ("exact", "family"):
        refuse("selector_kind", kind)
    return ["rule-axis.v1", namespace, kind, selector]


def rule_subject(family, axis, pattern, action, restriction, root_frame):
    if family not in ("rule.exact", "rule.family") or axis[2] != family.split(".", 1)[1]:
        refuse("rule_family", family)
    if action not in RULE_ACTIONS:
        refuse("rule_action", repr(action))
    return tree(["rule.v1", family, axis, pattern, action, restriction, root_frame])


def bind(record, subject):
    if "sh" in record:
        refuse("subject_digest_supplied")
    full = dict(record, sh=H(J(subject)))
    validate_record(full)
    return full


def selector_kind(selector):
    return "family" if any(token in selector for token in "*?") else "exact"


def stored_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")
