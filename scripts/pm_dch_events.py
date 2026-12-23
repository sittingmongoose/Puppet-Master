#!/usr/bin/env python3
"""DCH static contract checks. No admission, frozen validator or runtime simulation."""
import ast
import copy
import argparse
import base64
import binascii
import hashlib
import importlib
import json
import math
from pathlib import Path
from pm_event_index import first_editions
import re
import sys
from urllib.parse import unquote, urlparse
import blake3
import msgpack
from jsonschema import Draft202012Validator
from pm_dch_formats import effective_checkpoint_schema, retained_validator, validator as current_validator
# CV-1100 / SP-1100 shared number recipes (gated number scope a16f67c1ef) and,
# through pm_dch_formats, the shared CV-1101 date-time check (gated 58c2816ff3).
from pm_event_numbers import (EVENT_VALUE, FrozenRecipe, OriginalBinding, OriginalCustody, RecipeTuple, Refusal,
                              RetainedDispatcher, current_integer, producer_semantic_digest, qualified_jcs,
                              storage_uint64, storage_value_bytes)
from jsonschema.exceptions import SchemaError
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource, Unresolvable
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).resolve().parents[1]
STORAGE_INSTANCE = '00000000-0000-4000-8000-000000000001'
INLINE_LIMIT = 16 * 1024
UINT64_MAX = (1 << 64) - 1
SELECTED_FAMILY = None
# Reuse Storage's own instance descriptor, including its UUID format.
STORAGE_INSTANCE_DESCRIPTOR = json.loads((ROOT/'Plans/event_record_index_checkpoint.schema.json').read_text())['$defs']['checkpoint']['properties']['storage_instance_id']
class _StorageInstanceValidator:
    __slots__ = ('_validator', '_error')

    def __init__(self):
        self._validator = None
        self._error = None

    @property
    def inventory_error(self):
        return self._error

    def _load(self):
        if self._validator is None and self._error is None:
            try:
                self._validator = current_validator(STORAGE_INSTANCE_DESCRIPTOR)
            except Refusal as error:
                self._error = error.reason
        return self._validator

    def is_valid(self, instance):
        validator = self._load()
        if validator is None:
            raise Refusal(self._error)
        return validator.is_valid(instance)

    def iter_errors(self, instance):
        validator = self._load()
        if validator is None:
            raise Refusal(self._error)
        return validator.iter_errors(instance)


STORAGE_INSTANCE_VALIDATOR = _StorageInstanceValidator()


def _inventory_error():
    """The inventory module's own admission verdict, or None when it admits."""
    import pm_event_datetime_inventory as inventory_module
    try:
        inventory_module.resource_selections()
    except Refusal as error:
        return error.reason
    except Exception as error:
        return type(error).__name__ + ': ' + str(error)
    return None
# Exact EventRecord owner commitment. event_id has a separate integrity check.
SEMANTIC_FIELDS = (
    'event_type', 'scope_kind', 'project_id', 'thread_id', 'run_id', 'node_id',
    'attempt_id', 'actor_ref', 'requested_account_ref', 'effective_account_ref',
    'occurred_at_utc', 'producer_sequence_id', 'correlation_id', 'causation_event_id',
    'parent_event_id', 'idempotency_key', 'payload_schema_id', 'payload',
    'payload_ref', 'redaction_profile', 'migration')

def schema_reference_errors(schema, path):
    """Resolve the entire schema graph, even branches no positive traverses.

    Use JSON Schema resource scopes/anchors, not an instance-driven walk. File
    references are confined to the checkout; ambient network retrieval is refused.
    """
    retrieved_resources = {}
    def retrieve(uri):
        if uri in retrieved_resources:
            return retrieved_resources[uri]
        parsed = urlparse(uri)
        if parsed.scheme != 'file' or parsed.netloc:
            raise NoSuchResource(ref=uri)
        target = Path(unquote(parsed.path)).resolve()
        if not target.is_relative_to(ROOT):
            raise NoSuchResource(ref=uri)
        data = json.loads(target.read_text())
        Draft202012Validator.check_schema(data)
        resource = Resource.from_contents(data, default_specification=DRAFT202012)
        retrieved_resources[uri] = resource
        return resource

    errors = []
    seen = set()
    try:
        Draft202012Validator.check_schema(schema)
        resource = Resource.from_contents(schema, default_specification=DRAFT202012)
        registry = Registry(retrieve=retrieve).with_resource(path.resolve().as_uri(), resource).crawl()
        def visit(current, resolver):
            # Resolved recursive refs share the same parsed object. Each distinct
            # resource is checked once, including every sibling/optional branch.
            marker = id(current.contents)
            if marker in seen:
                return
            seen.add(marker)
            if isinstance(current.contents, dict):
                for keyword in ['$ref', '$dynamicRef']:
                    if keyword not in current.contents:
                        continue
                    ref = current.contents[keyword]
                    try:
                        resolved = resolver.lookup(ref)
                        Draft202012Validator.check_schema(resolved.contents)
                        child = Resource.from_contents(resolved.contents, default_specification=DRAFT202012)
                        visit(child, resolved.resolver)
                    except (Unresolvable, OSError, ValueError, SchemaError) as exc:
                        errors.append(f'{keyword} {ref}: {type(exc).__name__}')
            for child in current.subresources():
                visit(child, resolver.in_subresource(child))
        visit(resource, registry.resolver(path.resolve().as_uri()).in_subresource(resource))
        # A file ref may select a fragment. Its other optional/history branches
        # still belong to a loaded schema document and need complete closure.
        visited_files = set()
        while pending := set(retrieved_resources) - visited_files:
            registry = registry.with_resources(retrieved_resources.items()).crawl()
            for uri in sorted(pending):
                loaded = retrieved_resources[uri]
                visit(loaded, registry.resolver(uri).in_subresource(loaded))
                visited_files.add(uri)
    except (Unresolvable, OSError, ValueError, SchemaError) as exc:
        errors.append(f'schema: {type(exc).__name__}: {exc}')
    return errors

CURRENT_RULE = 'strict-v5'

def uses_current_numbers(rule):
    # The displaced strict-v4 edition keeps its exact CV-1100/SP-1100 behavior.
    return rule in ('strict-v4', CURRENT_RULE)

RETAINED_RECIPES = json.loads((ROOT/'Plans/dch_retained_recipes.json').read_text())['recipes']
# This is the static adapter's independent Storage write-receipt catalogue,
# never an input accepted from an event, caller, pack or checkpoint candidate.
CUSTODY = json.loads((ROOT/'Plans/dch_write_recipe_receipts.json').read_text())
# Every sealed receipt of one exact original (Store + source commitment), in catalogue
# order. More than one is no single selection; the catalogue never collapses them.
RECIPE_RECEIPTS = {}
for _receipt in CUSTODY['receipts']:
    RECIPE_RECEIPTS.setdefault((_receipt['storage_instance_id'], _receipt['source_value_sha256']), []).append(_receipt)
del _receipt
# SP-1101 (sweep part 2B, S4; batch 2 fix 1): the Stores whose complete write custody
# the sealed catalogue models. An original of any other Store is unavailable (RN05).
# Within a custody Store the one sealed receipt Storage wrote for that exact original
# names its write-time recipe and pinned resources and binds its identity, strict-v4
# originals included. No receipt is unavailable (RN07) and more than one is
# unsupported (RN08); neither falls back to strict-v4 or any other recipe.
CUSTODY_STORES = frozenset(CUSTODY['custody_stores'])

# Method B guard tables (sweep part 2A). Every product refusal of this checker
# and of pm_dch_stop.py is one named row of one phase table (scripts/
# pm_dch_table_<phase>.py, generated by scripts/pm-dch-table-generate.py),
# evaluated in the table's declared order. Derivation code below computes
# observations only (encoded bytes, digests, recomputed identities, type names,
# presence, mismatch lists); a refusal is issued only by a row. A boundary is an
# ordered chain of phases; reused boundaries (types, body, scope, joins,
# history) are phases of their callers.
TABLE_PHASES = (
    'sd_complete', 'nw_producer', 'wt_presence', 'wt_original', 'wt_receipt', 'wt_transaction', 'wt_state',
    'wt_bound', 'wt_create_failed', 'wt_merged', 'wt_merge_failed', 'wt_pr_created', 'wt_pr_failed',
    'wt_test_started', 'wt_protocol', 'wt_terminal', 'wt_renamed', 'wt_unbound',
    'rn_recipe', 'rn_receipt', 'rn_original', 'ty_a', 'ty_b', 'rb_route', 'rb_pack_a', 'rb_pack_b',
    'sc_app', 'sc_project_a', 'sc_project_b', 'sc_project_bytes',
    'jn_policy', 'jn_envelope_a', 'jn_envelope_b',
    'rt_inputs', 'rt_policy', 'rt_schema_file', 'rt_original', 'rt_dedupe', 'rt_identity', 'rt_semantic',
    'hr_encode', 'hr_flags', 'hr_source',
    'tj_start', 'tj_passed', 'tj_failed_a', 'tj_failed_b',
    'cp_schema', 'cp_node', 'cp_store', 'cp_generation', 'cp_frontier', 'cp_dataset', 'cp_event', 'cp_family',
    'cp_family_entailed', 'cp_event_family_entailed', 'cp_consumer_entailed', 'cp_projector_entailed', 'cp_publication', 'cp_state',
    'cs_value', 'cs_inline', 'cs_pointer', 'cs_pointer_bounds', 'cs_pointer_size_entailed', 'cs_pack_a', 'cs_pack_b',
    'ar_request', 'ar_state', 'ar_commit', 'rf_closure',
    'st_value', 'st_inline', 'st_ref', 'st_ref_bytes', 'st_pack_a', 'st_pack_b', 'st_pack_c', 'st_pointer_bounds', 'st_pointer_size_entailed',
    'st_request_mode', 'st_request_store', 'st_request_schema', 'st_request_access', 'st_request_writer',
    'st_request_accepted', 'st_outcome_schema', 'st_outcome_decision', 'st_outcome_join', 'st_save',
    'st_read_present', 'st_read', 'st_queue_action', 'st_queue_send', 'st_index_token', 'st_index_store',
    'st_index_key', 'st_index_frontier', 'st_index_dataset', 'st_index_event', 'st_index_family_entailed',
    'st_index_sequence_entailed', 'st_retirement',
    # Criterion-12 CH2: ordinary thread/message/bundle and Stop original sources.
    'og_presence', 'og_original', 'og_receipt', 'og_transaction', 'og_state', 'th_created', 'th_deleted',
    'th_archived', 'th_message_a', 'th_message_b', 'bs_sent_a', 'bs_sent_b', 'bs_blocked', 'so_protocol',
    'st_custody', 'st_custody_binding',
)
_TABLE_ROWS = {}
_TABLE_FIELDS = {}
# Set to a list only by the guard-table suite builder (scripts/pm_dch_guard_suites.py).
RECORDER = None
# Standing-check trials only (scripts/pm_dch_event_regressions.py and
# scripts/pm_dch_round5_regressions.py): (phase, row) pairs swapped to
# always-pass for one trial. No checker path sets it.
CUT_ROWS = frozenset()


class TableRefusal(ValueError):
    """A refusal issued by one named table row (phase, row, code)."""
    def __init__(self, phase, row, code):
        self.phase, self.row, self.code = phase, row, code
        super().__init__(code)


def table_module(phase):
    return importlib.import_module('pm_dch_table_' + phase)


def table_rows(phase):
    """The phase's (row, predicate, context) list in declared table order."""
    rows = _TABLE_ROWS.get(phase)
    if rows is None:
        case = table_module(phase).case(None)
        rows = _TABLE_ROWS[phase] = [(name, guard.predicate, case.context) for name, guard in case.table.guards.items()]
        _TABLE_FIELDS[phase] = table_module(phase).FIELDS
    return rows


def table_refusal(phase, facts):
    """First refusing row of one phase, as (row, code), or None.

    The observation holds exactly the table's FIELDS; any other key set is a
    derivation fault, never a refusal.
    """
    rows = table_rows(phase)
    fields = _TABLE_FIELDS[phase]
    if set(facts) != set(fields):
        raise KeyError('observation fields differ from table FIELDS: ' + phase)
    observed = {k: facts[k] for k in fields}
    refusal = None
    for name, predicate, context in rows:
        if (phase, name) in CUT_ROWS:
            continue
        code = predicate(observed, context)
        if code is not None:
            refusal = (name, code)
            break
    if RECORDER is not None:
        RECORDER.append((phase, copy.deepcopy(observed), refusal))
    return refusal


def require(phase, facts):
    refusal = table_refusal(phase, facts)
    if refusal is not None:
        raise TableRefusal(phase, *refusal)


def table_order_errors():
    """Each factory's check() requires its rows in exactly the table order, and every phase is declared."""
    errors = []
    found = sorted(p.name[len('pm_dch_table_'):-3] for p in (ROOT / 'scripts').glob('pm_dch_table_*.py'))
    if found != sorted(TABLE_PHASES):
        errors.append('declared phases differ from table modules')
    for phase in TABLE_PHASES:
        tree = ast.parse((ROOT / ('scripts/pm_dch_table_' + phase + '.py')).read_text())
        factory = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'case')
        check = next(n for n in factory.body if isinstance(n, ast.FunctionDef) and n.name == 'check')
        required = [c.args[0].value for c in ast.walk(check) if isinstance(c, ast.Call) and ast.unparse(c.func) == 'table.require']
        if required != [name for name, _, _ in table_rows(phase)]:
            errors.append(phase)
    return errors


def type_name(value):
    """Exact builtin type name; an observation, never a coercion."""
    return type(value).__name__


def encoded(value, rule=CURRENT_RULE):
    """(refusal reason or None, encoded bytes or None) under the selected recipe."""
    try:
        return None, body_bytes(value, rule)
    except (ValueError, OverflowError) as exc:
        return type(exc).__name__ + ': ' + str(exc), None


def record_number_rule(provenance=None):
    """Sole recipe selector for numbers, physical bytes and schema/format editions.

    No provenance means a new write/current identity input: the current writer's
    recipe; this ordinary new-write selection reads no receipt. A retained source
    uses the recipe of the one sealed write receipt Storage wrote for the
    independently read Store + exact source commitment (SP-1101), strict-v4
    originals included. An original of a Store outside the sealed custody is
    unavailable (RN05), an original with no receipt is unavailable (RN07), more
    than one receipt is no single selection (RN08, unsupported) and a receipt
    whose recipe or pinned resources have no installed frozen verifier is
    unsupported (RN06); none falls back, and reading never creates a receipt.
    A claimed recipe is only checked against that authority; it never selects it.
    Production must read this mapping from protected original write receipts;
    this catalogue models those observations, not receipt authenticity execution.
    """
    try:
        return _record_number_rule(provenance)
    except TableRefusal:
        return None


def _record_number_rule(provenance):
    if provenance is None:
        return CURRENT_RULE
    is_dict = type(provenance) is dict
    store = provenance.get('storage_instance_id') if is_dict else None
    digest = provenance.get('source_value_sha256') if is_dict else None
    keyed = type(store) is str and type(digest) is str
    descriptor_valid = keyed and STORAGE_INSTANCE_VALIDATOR.is_valid(store)
    in_custody = store in CUSTODY_STORES if keyed else None
    receipts = RECIPE_RECEIPTS.get((store, digest), []) if in_custody else None
    receipt_count = len(receipts) if in_custody else None
    installed = None
    if in_custody:
        # Only the one sealed receipt of this exact original selects; none or several select nothing.
        recipe = receipts[0]['recipe_id'] if receipt_count == 1 else None
        if receipt_count == 1:
            installed = (recipe in RECIPE_TUPLES and receipts[0].get('resource_manifest_sha256')
                         == RECIPE_TUPLES[recipe].resource_manifest_sha256)
    elif keyed and not descriptor_valid:
        # Not a Store at all: TY02 refuses the malformed descriptor in the next
        # phase. The provisional current rule only parameterizes that type walk.
        recipe = CURRENT_RULE
    else:
        recipe = None  # RN02/RN03 (not keyed) or RN05 (valid Store outside custody) refuse
    claim_present = is_dict and 'recipe_id' in provenance
    require('rn_recipe', dict(provenance_type=type_name(provenance), store_type=type_name(store),
                              digest_type=type_name(digest), claim_present=claim_present,
                              claim=provenance['recipe_id'] if claim_present else None, receipt_recipe=recipe,
                              store_descriptor_valid=descriptor_valid,
                              store_in_custody=in_custody, receipt_count=receipt_count, recipe_installed=installed))
    require('rn_receipt', dict(store_in_custody=in_custody, receipt_count=receipt_count))
    return recipe


# SP-1101 composition (sweep part 2B, S4). Each frozen recipe is one immutable
# RecipeTuple whose resource manifest pins the recipe's recorded original schema
# hashes (Plans/dch_retained_recipes.json, schema_sha256 at its source commit) or,
# for strict-v4, the current schema files. The tuple covers the recipe's complete
# DCH payload/checkpoint schema set; the frozen verifier dispatches the exact
# edition. RetainedDispatcher resolves one owner selection, refuses a caller
# override and an unknown tuple, and runs the frozen verifier of the selected
# tuple; native custody, durability and authentication remain NOT_RUN.
DCH_SERVER = 'dch-static-oracle'
DCH_SCHEMA_PATHS = tuple(sorted(next(iter(RETAINED_RECIPES.values()))['schema_sha256']))


def _manifest(hashes):
    return hashlib.sha256(qualified_jcs([[path, hashes[path]] for path in sorted(hashes)])).hexdigest()


def _recipe_tuple(rule, hashes):
    recipe = RETAINED_RECIPES.get(rule, {})
    return RecipeTuple(
        envelope_schema_id='pm.event.v0', envelope_schema_version='2.0.0',
        payload_schema_id='pm.dch_event.* and pm.storage_value.dch_*_checkpoint (34 DCH editions)',
        payload_schema_version='1.0.0', owner_source_id='Plans/dch_retained_recipes.json#/recipes/' + rule
        if rule in RETAINED_RECIPES and rule != 'strict-v4' else 'Plans/dch_event_contracts.json', owner_edition=rule,
        registry_revision='prepared-unadmitted:dch' if rule == 'strict-v4' else recipe.get('source_commit', 'prepared-unadmitted:dch'),
        identity_recipe='DCH event identity and CV-366 idempotency key (CV-630..646)',
        producer_recipe='CV-317 producer projection' + (' (CV-1100 qualified JCS)' if uses_current_numbers(rule) else ''),
        physical_profile=EVENT_VALUE if uses_current_numbers(rule) else 'dch-retained-msgpack:' + rule,
        full_value_profile='SP-236 physical EventRecord value', local_source_profile='none (the DCH payload is the source)',
        payload_profile='SP-337 payload:v1 application/msgpack', resource_manifest_sha256=_manifest(hashes))


RECIPE_TUPLES = {rule: _recipe_tuple(rule, recipe['schema_sha256']) for rule, recipe in RETAINED_RECIPES.items()
                 if all(hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == expected
                        for path, expected in recipe.get('shared_resource_sha256', {}).items())}
RECIPE_TUPLES[CURRENT_RULE] = _recipe_tuple(CURRENT_RULE, {path: hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
                                                           for path in DCH_SCHEMA_PATHS})


def _binding_text(value):
    return value if type(value) is str and value else 'malformed:' + type_name(value)


def original_binding(record, store, digest):
    """SP-1101 binding of one original, projected from the original read once.

    In this static model the owner and the reader identify the original by the
    same independently read Store, commitment and identity fields, so binding
    equality is structural; a malformed field is carried as an explicit marker
    and frozen verification refuses it at its own row.
    """
    is_dict = type(record) is dict
    get = record.get if is_dict else (lambda key: None)
    scope_kind, project_id = get('scope_kind'), get('project_id')
    if not is_dict or 'scope_kind' not in record:
        # A checkpoint value: identified by its partition, family and last event.
        scope_kind = 'application' if get('scope_partition') == 'app' else 'project'
        project_id = None if scope_kind == 'application' else _binding_text(get('scope_partition'))
    elif not ((scope_kind == 'application' and project_id is None) or
              (scope_kind == 'project' and type(project_id) is str and project_id)):
        scope_kind, project_id = 'project', 'malformed:' + type_name(get('scope_kind')) + ':' + type_name(get('project_id'))
    return OriginalBinding(storage_instance_id=_binding_text(store), scope_kind=scope_kind, server_id=DCH_SERVER, project_id=project_id,
                           event_type=_binding_text(get('event_type')),
                           event_id=_binding_text(get('event_id') if 'event_id' in record else get('last_event_id')) if is_dict else 'malformed:record',
                           idempotency_key=_binding_text(get('idempotency_key') if 'idempotency_key' in record else get('publication_id')) if is_dict else 'malformed:record',
                           owner_operation_id=_binding_text(get('correlation_id') if 'correlation_id' in record else get('consumer_id')) if is_dict else 'malformed:record',
                           source_commitment=_binding_text(digest))


class DchOriginalOwner:
    """Static original owner over the sealed write-receipt catalogue, never request data.

    It answers only from the one sealed receipt Storage wrote for this exact
    original (Store + source commitment): the receipt's own sealed binding, the
    installed tuple of its recipe and its own bytes. It never builds a receipt or
    a binding from the record being read. It holds the sealed commitment and
    receipt, not native original bytes.
    """

    def __init__(self, store, digest):
        self.store, self.digest = store, digest

    def authenticated_original(self, original_ref):
        if original_ref != self.store + '/' + self.digest:
            raise Refusal('original_missing')
        receipts = RECIPE_RECEIPTS.get((self.store, self.digest), [])
        if len(receipts) != 1:
            raise Refusal('original_unavailable')
        receipt = receipts[0]
        sealed = receipt.get('binding')
        if type(sealed) is not dict:
            raise Refusal('original_binding')
        binding = OriginalBinding(**sealed)
        receipt_bytes = qualified_jcs(receipt)
        return OriginalCustody(binding=binding, recipe=RECIPE_TUPLES.get(receipt['recipe_id']),
                               record_bytes=self.digest.encode('utf-8'), result_bytes=receipt_bytes,
                               receipt_bytes=receipt_bytes)


def resolve_original(provenance, record, rule, verify):
    """Resolve one retained original through RetainedDispatcher; verify() is its frozen verifier.

    verify() runs the selected recipe's complete original checks and either
    returns True or raises the TableRefusal of its own row. The dispatcher
    compares the receipt's sealed binding with the binding of the original read
    before verify() runs; any dispatcher refusal is row RO01 (rn_original).
    `rule` is the rn_recipe selection from that same receipt.
    """
    store, digest = provenance['storage_instance_id'], provenance['source_value_sha256']
    frozen = FrozenRecipe(lambda custody: verify() is True)
    installed = {RECIPE_TUPLES[name]: frozen for name in RECIPE_TUPLES}
    reason = None
    try:
        RetainedDispatcher(DchOriginalOwner(store, digest), installed).resolve(
            store + '/' + digest, original_binding(record, store, digest), disclose=lambda binding: True)
    except Refusal as refusal:
        reason = refusal.reason
    require('rn_original', dict(dispatch_refusal=reason))


def stored_validator(current, path, rule):
    """Dispatch the exact authenticated edition; never reinterpret a retained selector."""
    if rule == CURRENT_RULE:
        return current
    if rule == 'strict-v4':
        recipe = RETAINED_RECIPES[rule]
        if path in recipe['shared_resource_sha256']:
            # Tuple installation requires the unchanged original bytes.
            return current
        return current_validator(recipe['schemas'][path])
    return retained_validator(RETAINED_RECIPES[rule]['schemas'][path], json.loads((ROOT/path).read_text()))


def historical_read_valid(record, row, witness, envelope, payload_validator):
    """Static retained-original lookup; current live state grants no authority.

    The witness models independently read canonical bytes and current access,
    not an admission or a replacement for native source/custody verification.
    """
    try:
        _historical_read(record, row, witness, envelope, payload_validator)
    except TableRefusal:
        return False
    return True


def _historical_read(record, row, witness, envelope, payload_validator):
    # SP-1101: one selection from the sealed custody (rn_recipe), then the frozen
    # verifier of that exact recipe tuple, composed through RetainedDispatcher.
    rule = _record_number_rule(witness)
    _input_types({'record': record, 'witness': witness}, rule)

    def verify():
        frozen_envelope = stored_validator(envelope, 'Plans/event_record.schema.json', rule)
        path = row.get('payload_schema_ref', 'Plans/dch_event_payloads/'+row['event_type'].replace('.', '_')+'.schema.json')
        frozen_payload = stored_validator(payload_validator, path, rule)
        error, raw = encoded(record, rule)
        require('hr_encode', dict(record_encoding_error=error))
        source_commitment = hashlib.sha256(raw).hexdigest()
        body = _resolve_body(record, witness.get('payload_source'), witness['storage_instance_id'], rule)
        require('hr_flags', dict(envelope_valid=frozen_envelope.is_valid(record), payload_valid=frozen_payload.is_valid(body),
                                 retained=witness['retained'], authorized=witness['authorized'],
                                 hold_access_allowed=witness['hold_access_allowed'], deleted=witness['deleted'],
                                 event_withdrawn=witness['event_withdrawn']))
        require('hr_source', dict(source_commitment=source_commitment, witness_commitment=witness['source_value_sha256'],
                                  replay_policy=record['replay_policy']))
        # Compatibility-reader policy never calls the current append/retry oracle.
        original = {**record, 'replay_policy': 'dedupe_by_idempotency_key'}
        _joins(original, row['event_type'], witness.get('payload_source'), witness['storage_instance_id'], rule)
        return True
    resolve_original(witness, record, rule, verify)


def body_bytes(value, rule=CURRENT_RULE):
    """Physical bytes of a value under its selected write recipe.

    Current writes and current identity inputs (strict-v4) use SP-236 through
    the shared SP-1100 codec (storage_value_bytes, EVENT_VALUE): shortest
    MessagePack, sorted exact UTF-8 map keys, float type, minimal exact float
    width and signed zero preserved (CV-1100/SP-1100). A retained original keeps
    the encoder its recipe recorded (retained_body_bytes); its bytes are never
    restamped.
    """
    if uses_current_numbers(rule):
        return storage_value_bytes(value, profile=EVENT_VALUE)
    return retained_body_bytes(value, rule)


def retained_body_bytes(value, rule):
    """Frozen pre-SP-1100 DCH encoder of the retained recipes (raw-v1, normalized-v2, strict-v3)."""
    def ordered(v):
        # The retained normalized-v2/strict-v3 recipes wrote integral finite
        # floats and either signed zero with the bytes of their integer value;
        # raw-v1 wrote them verbatim. Current writes no longer do (SP-1100).
        if type(v) is float and RETAINED_RECIPES[rule]['normalize_integral_floats']:
            if not math.isfinite(v):
                raise ValueError('non-finite number')
            if not v.is_integer():
                return v
            v = int(v)
        if isinstance(v, dict):
            return {k: ordered(v[k]) for k in sorted(v, key=lambda k: k.encode('utf-8'))}
        if isinstance(v, list):
            return [ordered(x) for x in v]
        return v
    try:
        return msgpack.packb(ordered(value), use_bin_type=True, strict_types=True)
    except OverflowError as exc:
        raise ValueError('integer outside DCH MessagePack domain') from exc


INTEGER_SLOTS = frozenset({'sequence_id', 'producer_sequence_id', 'revision', 'frontier_revision',
                           'last_sequence_id', 'selected_segment_generation', 'manifest_generation',
                           'recovery_epoch', 'expected_thread_revision', 'committed_thread_revision',
                           'expected_revision', 'duration_ms', 'pr_number', 'byte_size'})
# Storage metadata retains the owner's exact uint64 range. Producer integers
# keep their own schema domain; RFC8785 route work is separate.
UINT64_SLOTS = frozenset({'sequence_id', 'last_sequence_id', 'frontier_revision', 'selected_segment_generation',
                          'manifest_generation', 'recovery_epoch', 'byte_size'})
OBJECT_SLOTS = frozenset({'payload', 'body', 'scope', 'source_read_token', 'source_token', 'source_selection', 'migration', 'record', 'witness',
                          'source', 'value', 'retry', 'pointer', 'pack', 'checkpoint_storage', 'event_record',
                          'event_access', 'checkpoint', 'index_row', 'publication', 'before', 'after', 'request',
                          'started', 'outcome', 'live_state', 'generations'})
ARRAY_SLOTS = frozenset({'projection_refs', 'history', 'attachment_refs', 'provenance_refs'})
STRING_SLOTS = frozenset({'operation_id', 'computer_id', 'actor_ref', 'schema_id', 'schema_version',
                          'scope_kind', 'scope_partition', 'server_id', 'event_type'})
TYPE_A = ('nonstring_keys', 'store_descriptors', 'integer_types', 'uint64_ranges')
TYPE_B = ('object_types', 'array_types', 'string_types', 'leaf_types')


def integer_refusal(value, **bounds):
    """CV-1100 current integer slot: the shared current_integer refusal reason, or None."""
    try:
        current_integer(value, **bounds)
    except Refusal as refusal:
        return refusal.reason
    return None


def uint64_refusal(value):
    """SP-1100 Storage uint64 metadata: the shared storage_uint64 refusal reason, or None."""
    try:
        storage_uint64(value)
    except Refusal as refusal:
        return refusal.reason
    return None


def type_facts(value, rule):
    """Paths of every slot whose exact type (or Storage uint64 range) is wrong.

    Each node is attributed to its first failing slot predicate, in the
    original order (key, Storage descriptor, integer, uint64, object, array,
    string); the walk does not descend below a node whose own slot failed. A
    leaf at a passing slot is always str/int/None, so the leaf row reads only
    untyped leaves.
    """
    facts = {k: [] for k in TYPE_A + TYPE_B}

    def at(path):
        return '/' + '/'.join(map(str, path))

    def walk(v, path):
        if type(v) is list:
            for index, item in enumerate(v):
                walk(item, path + (index,))
            return
        if type(v) is not dict:
            if type(v) not in [str, bool, int, type(None)]:
                facts['leaf_types'].append(at(path))
            return
        for key, item in v.items():
            if type(key) is not str:
                facts['nonstring_keys'].append(at(path) + '/' + repr(key))
                continue
            here = path + (key,)
            if key == 'storage_instance_id' and not STORAGE_INSTANCE_VALIDATOR.is_valid(item):
                facts['store_descriptors'].append(at(here))
                continue
            if key in INTEGER_SLOTS and not (key == 'producer_sequence_id' and item is None) and integer_refusal(item):
                facts['integer_types'].append(at(here))
                continue
            if uses_current_numbers(rule) and key in UINT64_SLOTS and uint64_refusal(item):
                facts['uint64_ranges'].append(at(here))
                continue
            if key in OBJECT_SLOTS and type(item) is not dict:
                facts['object_types'].append(at(here))
                continue
            if key in ARRAY_SLOTS and type(item) is not list:
                facts['array_types'].append(at(here))
                continue
            if key in STRING_SLOTS and type(item) is not str:
                facts['string_types'].append(at(here))
                continue
            walk(item, here)
    walk(value, ())
    return facts


def input_types_valid(value, rule=CURRENT_RULE):
    """Exact witness types before truth/equality/arithmetic, including bool/int.

    DCH declares integer slots, no floating point slots. Physical encoding still
    canonicalizes numeric aliases, so a rejected alternate cannot mint a digest.
    Schema validation owns field presence, strings, enums and logical bounds.
    """
    try:
        _input_types(value, rule)
    except TableRefusal:
        return False
    return True


def _input_types(value, rule=CURRENT_RULE):
    if rule == 'raw-v1':
        # Original schema validators own numeric slots; the raw encoder keeps
        # integer-valued floats verbatim. Do not coerce their committed bytes.
        return
    facts = type_facts(value, rule)
    require('ty_a', {k: facts[k] for k in TYPE_A})
    require('ty_b', {k: facts[k] for k in TYPE_B})


def payload_reference(body, rule=CURRENT_RULE):
    raw = body_bytes(body, rule)
    return f'payload:v1:{blake3.blake3(raw).hexdigest()}:{len(raw)}:application/msgpack'


def resolve_body(record, source=None, storage_instance=STORAGE_INSTANCE, rule=CURRENT_RULE):
    """Static SP-337 pack/readback/access fixture; not native durability proof."""
    try:
        return _resolve_body(record, source, storage_instance, rule)
    except TableRefusal:
        return None


def _resolve_body(record, source, storage_instance, rule):
    _input_types({'record': record, 'storage_instance_id': storage_instance,
                  **({'source': source} if source is not None else {})}, rule)
    inline = record['payload_ref'] is None
    error, raw = encoded(record['payload'] if inline else source['body'] if source else {}, rule)
    require('rb_route', dict(route='inline' if inline else 'ref', encoding_error=error,
                             inline_size=len(raw) if inline and raw is not None else None,
                             payload_empty=None if inline else record['payload'] == {},
                             source_truthy=None if inline else bool(source)))
    if inline:
        return record['payload']
    body = source['body']
    require('rb_pack_a', dict(payload_ref=record['payload_ref'],
                              expected_payload_ref=f'payload:v1:{blake3.blake3(raw).hexdigest()}:{len(raw)}:application/msgpack',
                              pack_key=source['key'], expected_pack_key='payload:v1:' + blake3.blake3(raw).hexdigest(),
                              byte_size=source['byte_size'], raw_size=len(raw), media_type=source['media_type'],
                              pack_store=source['storage_instance_id'], store=storage_instance,
                              pack_scope=source['scope'], body_scope=body['scope'],
                              pack_computer_id=source['computer_id'], body_computer_id=body['computer_id']))
    require('rb_pack_b', dict(pack_thread_id=source['thread_id'], body_thread_id=body['thread_id'],
                              **{k: source[k] for k in ['authorized', 'hold_access_allowed', 'bytes_durable',
                                                        'index_durable', 'readback_verified', 'deleted']}))
    return body


def identity(event, payload, storage_instance=STORAGE_INSTANCE):
    parts = [event, '1.0.0', storage_instance, payload['scope'], payload['computer_id'], payload['thread_id'], payload['operation_id']]
    # CV-1100 qualified JCS. The identity parts are strings and the scope
    # object (strings/null); DCH owners declare no type- or sign-sensitive path.
    value = qualified_jcs(parts)
    return 'evt_dch_' + hashlib.sha256(value).hexdigest()


def valid_scope_partition(scope):
    """CV-365 semantic join, independent of schema shape/envelope equality."""
    try:
        _scope_partition(scope)
    except TableRefusal:
        return False
    return True


def _scope_partition(scope):
    if scope['scope_kind'] == 'application':
        require('sc_app', {k: scope[k] for k in ['scope_partition', 'project_id', 'project_home_server_id', 'named_plan_id']})
        return
    project_id = scope['project_id']
    is_str = isinstance(project_id, str)
    require('sc_project_a', dict(scope_kind=scope['scope_kind'], project_id_is_str=is_str,
                                 project_id_empty=not project_id if is_str else None))
    partition = scope['scope_partition']
    prefixed = partition.startswith('project~')
    encoded_part = partition[len('project~'):] if prefixed else None
    alphabet = prefixed and re.fullmatch(r'[A-Za-z0-9_-]+', encoded_part) is not None
    decoded = None
    if alphabet:
        try:
            decoded = base64.b64decode(encoded_part + '=' * (-len(encoded_part) % 4), altchars=b'-_', validate=True)
        except (ValueError, binascii.Error):
            decoded = None
    try:
        exact = project_id.encode('utf-8')
    except UnicodeError:
        exact = None
    text_equal = None
    if decoded is not None and exact is not None:
        try:
            text_equal = decoded.decode('utf-8') == project_id
        except UnicodeError:
            text_equal = False
    require('sc_project_b', dict(prefixed=prefixed, alphabet=alphabet, decodes=decoded is not None,
                                 project_id_encodable=exact is not None, decoded_text_equal=text_equal,
                                 canonical=(base64.urlsafe_b64encode(exact).decode('ascii').rstrip('=') == encoded_part)
                                 if exact is not None and decoded is not None else None))
    require('sc_project_bytes', dict(decoded_bytes_equal=decoded == exact))


def idempotency_key(event, payload, storage_instance=STORAGE_INSTANCE):
    if payload['scope']['scope_kind'] == 'application':
        return ('application@1:' + payload['scope']['server_id'].encode('utf-8').hex()
                + ':' + payload['operation_id'].encode('utf-8').hex())
    return 'dch:' + identity(event, payload, storage_instance)[len('evt_dch_'):]


def joins(record, event, source=None, storage_instance=STORAGE_INSTANCE, rule=CURRENT_RULE):
    try:
        _joins(record, event, source, storage_instance, rule)
    except TableRefusal:
        return False
    return True


def _joins(record, event, source, storage_instance, rule):
    p = _resolve_body(record, source, storage_instance, rule)
    require('jn_policy', dict(replay_policy=record['replay_policy']))
    _scope_partition(p['scope'])
    require('jn_envelope_a', dict(event_type=record['event_type'], expected_event_type=event,
                                  event_id=record['event_id'], expected_event_id=identity(event, p, storage_instance),
                                  idempotency_key=record['idempotency_key'],
                                  expected_idempotency_key=idempotency_key(event, p, storage_instance),
                                  payload_schema_id=record['payload_schema_id'], body_schema_id=p['schema_id'],
                                  scope_kind=record['scope_kind'], body_scope_kind=p['scope']['scope_kind'],
                                  project_id=record['project_id'], body_project_id=p['scope']['project_id']))
    require('jn_envelope_b', dict(thread_id=record['thread_id'], body_thread_id=p['thread_id'],
                                  actor_ref=record['actor_ref'], body_actor_ref=p['actor_ref'],
                                  occurred_at_utc=record['occurred_at_utc'], body_ts=p['ts'],
                                  run_id=record['run_id'], node_id=record['node_id'], attempt_id=record['attempt_id']))


def retry_outcome(original, retry, available=True, original_provenance=None):
    """Static CV-366 oracle; does not exercise a writer, receipt or real dedupe store.

    A refusal by a reused input boundary (recipe, types, body, history) is an
    invalid_input_type outcome; an rt_* row returns its own outcome code.
    """
    try:
        return _retry_outcome(original, retry, available, original_provenance)
    except TableRefusal as refusal:
        return refusal.code if refusal.phase.startswith('rt_') else 'invalid_input_type'


def _retry_outcome(original, retry, available, original_provenance):
    rule = _record_number_rule(original_provenance)
    _input_types({'record': original}, rule)
    _input_types({'retry': retry})
    require('rt_inputs', dict(available_type=type_name(available)))
    require('rt_policy', dict(original_policy=original['replay_policy'], retry_policy=retry['replay_policy']))
    if original_provenance is not None:
        # Stored original and incoming retry are different trust/type domains.
        # The same history reader owns original bytes, schema and current custody.
        row = {'event_type': original['event_type']}
        path = 'Plans/dch_event_payloads/'+original['event_type'].replace('.', '_')+'.schema.json'
        try:
            envelope = current_validator(json.loads((ROOT/'Plans/event_record.schema.json').read_text()))
            payload_validator = current_validator(json.loads((ROOT/path).read_text()))
        except (OSError, ValueError):
            envelope = payload_validator = None
        require('rt_schema_file', dict(schemas_loaded=payload_validator is not None))
        incoming_body = _resolve_body(retry, original_provenance.get('payload_source'), original_provenance['storage_instance_id'],
                                      CURRENT_RULE)
        require('rt_original', dict(retry_envelope_valid=envelope.is_valid(retry),
                                    retry_payload_valid=payload_validator.is_valid(incoming_body)))
        _historical_read(original, row, original_provenance, envelope, payload_validator)
    require('rt_dedupe', dict(available=available))

    def lifetime(r):
        # Exact scope identities are equivalent to their validated reversible
        # partition. Keep malformed cross-scope mutations comparable as well.
        return [r['scope_kind'], r['project_id'], r['event_type'], r['idempotency_key']]
    require('rt_identity', dict(original_lifetime=lifetime(original), retry_lifetime=lifetime(retry),
                                original_event_id=original['event_id'], retry_event_id=retry['event_id']))
    if lifetime(original) != lifetime(retry):
        return 'distinct_operation'
    # An earlier out-of-current-domain semantic value cannot equal a valid
    # current retry. Compare that difference without sending it to today's
    # RFC8785 safe-domain encoder or changing its original stored recipe.
    differences = [k for k in SEMANTIC_FIELDS if original[k] != retry[k]] if not uses_current_numbers(rule) else []
    error = equal = None
    if not differences:
        try:
            equal = semantic_commitment(original) == semantic_commitment(retry)
        except Refusal as refusal:
            # CV-1100 route qualification: a projection with no exact JCS
            # encoding is a structured refusal; no rounding, substitution or crash.
            error = refusal.reason
    require('rt_semantic', dict(retained_differences=differences, commitment_error=error, commitments_equal=equal))
    return 'original_result'


def semantic_commitment(r):
    """CV-317 caller-semantic commitment: the shared producer projection digest (CV-1100)."""
    return producer_semantic_digest(r)


TEST_COMMON = ['operation_id', 'scope', 'computer_id', 'thread_id', 'worktree_id', 'command', 'strategy']


def test_joins(payload, source, event):
    """Original started operation and actual terminal outcome, W.9.2/W.9.3."""
    try:
        _test_joins(payload, source, event)
    except TableRefusal:
        return False
    return True


def _test_joins(payload, source, event):
    _input_types({'payload': payload, 'source': {k:v for k,v in source.items() if k not in ['started', 'started_access']}})
    started, outcome = source['started'], source['outcome']
    schema = json.loads((ROOT/'Plans/dch_event_payloads/chat_thread_worktree_pre_merge_test_started.schema.json').read_text())
    envelope = json.loads((ROOT/'Plans/event_record.schema.json').read_text())
    witness = source['started_access']
    started_row = {'event_type': 'chat.thread_worktree_pre_merge_test_started'}
    _historical_read(started, started_row, witness,
                     current_validator(envelope),
                     current_validator(schema))
    # The retained start has just been read and verified with these exact
    # inputs, so this resolution cannot refuse (it is the same table path).
    p = _resolve_body(started, witness.get('payload_source'), witness['storage_instance_id'], _record_number_rule(witness))
    require('tj_start', dict(payload_started_event_id=payload['started_event_id'], started_event_id=started['event_id'],
                             outcome_started_event_id=outcome['started_event_id'],
                             payload_copy_mismatches=[k for k in TEST_COMMON if payload[k] != p[k]],
                             outcome_copy_mismatches=[k for k in TEST_COMMON if outcome[k] != payload[k]],
                             payload_duration_ms=payload['duration_ms'], outcome_duration_ms=outcome['duration_ms']))
    if event.endswith('_passed'):
        require('tj_passed', dict(kind=outcome['kind'], exit_code_refusal=integer_refusal(outcome['exit_code']),
                                  exit_code=outcome['exit_code']))
        return
    require('tj_failed_a', dict(payload_test_outcome=payload['test_outcome'], kind=outcome['kind'],
                                payload_exit_code=payload['exit_code'], exit_code=outcome['exit_code'],
                                payload_error_ref=payload['error_ref'], outcome_error_ref=outcome['error_ref']))
    require('tj_failed_b', dict(kind=outcome['kind'], exit_code_refusal=integer_refusal(outcome['exit_code']),
                                exit_code=outcome['exit_code'], payload_error_ref=payload['error_ref']))


def checkpoint_joins(value, source, row, key):
    """Independent synthetic source/root/dataset/publication joins under SP-278."""
    try:
        _checkpoint_joins(value, source, row, key)
    except TableRefusal:
        return False
    return True


def _checkpoint_joins(value, source, row, key):
    # A stored checkpoint with write provenance is a retained original (SP-1101):
    # one selection (rn_recipe), then its frozen verifier through RetainedDispatcher.
    provenance = source.get('checkpoint_access')
    rule = _record_number_rule(provenance)
    current_source = {k:v for k,v in source.items() if k not in ['event_record','event_access','payload_source','index_row','checkpoint_storage']}
    index_metadata = {k:v for k,v in source['index_row'].items() if k != 'sequence_id'}
    _input_types(value, rule)
    _input_types({'source': current_source, 'index_row': index_metadata})

    def verify():
        _checkpoint_storage(value, source, row, key)
        schema_path = 'Plans/dch_event_payloads/dch_'+row['event_type'].replace('.', '_')+'_checkpoint.schema.json'
        schema = current_validator(json.loads((ROOT/schema_path).read_text()))
        require('cp_schema', dict(checkpoint_schema_valid=stored_validator(schema, schema_path, rule).is_valid(value)))
        token_field = 'source_read_token' if rule == CURRENT_RULE else 'source_token'
        token = value[token_field]
        store = source['storage_instance_id']
        generation = token['generation_id']
        root = source['checkpoint']
        node = root['generations'].get(generation)
        event = source['event_record']
        envelope = current_validator(json.loads((ROOT/'Plans/event_record.schema.json').read_text()))
        payload_validator = current_validator(json.loads((ROOT/row['payload_schema_ref']).read_text()))
        witness = {**source['event_access'], 'storage_instance_id': store,
                   'source_value_sha256': source['index_row']['source_value_sha256'],
                   'payload_source': source.get('payload_source')}
        _historical_read(event, row, witness, envelope, payload_validator)
        p = _resolve_body(event, source.get('payload_source'), store, _record_number_rule(witness))
        generic_key = 'event_record_index_checkpoint.v1:' + store
        index = source['index_row']
        require('cp_node', dict(node_present=bool(node), index_sequence_type=type_name(index['sequence_id']),
                                event_sequence_type=type_name(event['sequence_id'])))
        expected_ref = generic_key + '#/generations/' + generation
        expected_dataset = 'event_record_index.v2@' + generation
        require('cp_store', dict(value_store=value['storage_instance_id'], token_store=token['storage_instance_id'],
                                 selection_store=token['source_selection']['storage_instance_id'],
                                 root_store=root['storage_instance_id'], store=store))
        require('cp_generation', dict(current_generation=root['current_generation_id'], generation=generation,
                                      node_state=node['state'], token_key=token['checkpoint_key'],
                                      source_key=source['checkpoint_key'], generic_key=generic_key,
                                      token_ref=token['checkpoint_ref'], expected_ref=expected_ref))
        require('cp_frontier', dict(token_anchor=token['generation_anchor_sha256'], node_anchor=node['anchor_sha256'],
                                    token_frontier_revision=token['frontier_revision'],
                                    node_frontier_revision=node['frontier_revision'],
                                    token_frontier_sha256=token['frontier_sha256'], node_frontier_sha256=node['frontier_sha256'],
                                    token_selection=token['source_selection'], node_selection=node['source_selection'],
                                    current_selection=source['current_source_selection']))
        require('cp_dataset', dict(token_dataset=token['index_dataset_name'], node_dataset=node['index_dataset_name'],
                                   source_dataset=source['dataset_name'], expected_dataset=expected_dataset,
                                   index_ref=index['checkpoint_ref'], expected_ref=expected_ref))
        require('cp_event', dict(index_event_id=index['event_id'], last_event_id=value['last_event_id'],
                                 event_id=event['event_id'], index_sequence_id=index['sequence_id'],
                                 last_sequence_id=value['last_sequence_id'], event_sequence_id=event['sequence_id'],
                                 index_partition=index['scope_partition'], value_partition=value['scope_partition'],
                                 body_partition=p['scope']['scope_partition']))
        require('cp_family', dict(index_event_type=index['event_type'], family=row['event_type'], key=key,
                                  expected_key=row['domain_checkpoint_key'].format(
                                      storage_instance_id=store, scope_partition=p['scope']['scope_partition'])))
        require('cp_family_entailed', dict(value_event_type=value['event_type'], family=row['event_type']))
        require('cp_event_family_entailed', dict(event_event_type=event['event_type'], family=row['event_type']))
        require('cp_consumer_entailed', dict(consumer_id=value['consumer_id'], reader=row['reader']))
        require('cp_projector_entailed', dict(projector_id=value['projector_id'], domain_projector=row['domain_projector']))
        publication = source['publication']
        require('cp_publication', dict(projection_refs=value['projection_refs'],
                                       publication_projection_refs=publication['projection_refs'],
                                       publication_id=value['publication_id'],
                                       publication_publication_id=publication['publication_id'],
                                       revision=value['revision'], publication_revision=publication['revision'],
                                       publication_token=publication.get(token_field), token=token,
                                       publication_thread_id=publication['thread_id'], body_thread_id=p['thread_id'],
                                       publication_computer_id=publication['computer_id'], body_computer_id=p['computer_id'],
                                       publication_scope=publication['scope'], body_scope=p['scope']))
        require('cp_state', dict(state=value['state']))
        return True

    if provenance is None:
        verify()
    else:
        resolve_original(provenance, value, rule, verify)


def checkpoint_storage_valid(value, source, row, key):
    """Actual inline value, or SP-337 pointer plus independent pack/index read.

    Logical schema validation applies to the resolved complete checkpoint.
    Every physically inline part, including the pointer, is byte measured.
    """
    try:
        provenance = source.get('checkpoint_access')
        if provenance is None:
            _checkpoint_storage(value, source, row, key)
        else:
            resolve_original(provenance, value, _record_number_rule(provenance),
                             lambda: _checkpoint_storage(value, source, row, key) is None)
    except TableRefusal:
        return False
    return True


def _checkpoint_storage(value, source, row, key):
    rule = _record_number_rule(source.get('checkpoint_access'))
    _input_types(value, rule)
    # Owner-valid logical integers can exceed this physical codec's range.
    # Contain its refusal before any provenance hash uses the encoded bytes.
    error, raw = encoded(value, rule)
    provenance = source.get('checkpoint_access')
    require('cs_value', dict(value_encoding_error=error, provenance_present=provenance is not None,
                             value_sha256=hashlib.sha256(raw).hexdigest() if raw is not None else None,
                             provenance_sha256=provenance['source_value_sha256'] if provenance is not None else None))
    physical = source.get('checkpoint_storage')
    if physical is not None:
        _input_types({'pointer': physical['pointer'], 'pack': {k:v for k,v in physical['pack'].items() if k != 'body'}})
        _input_types(physical['pack']['body'], rule)
    if physical is None:
        require('cs_inline', dict(inline_size=len(raw)))
        return
    packed = physical['pack']
    pointer = physical['pointer']
    digest = blake3.blake3(raw).hexdigest()
    body_error, body_raw = encoded(packed['body'], rule)
    require('cs_pointer', dict(pointer=pointer, expected_pointer={'payload_ref': f'payload:v1:{digest}:{len(raw)}:application/msgpack'},
                               pack_body_encoding_error=body_error,
                               pack_body_equal=body_raw == raw if body_error is None else None))
    # Entailed by the exact pointer above (at most 131 bytes); kept as defence in depth.
    pointer_error, pointer_raw = encoded(pointer)
    require('cs_pointer_bounds', dict(pointer_encoding_error=pointer_error))
    require('cs_pointer_size_entailed', dict(pointer_encoding_error=pointer_error,
                                            pointer_size=len(pointer_raw) if pointer_raw is not None else None))
    require('cs_pack_a', dict(pack_key=packed['key'], expected_pack_key='payload:v1:' + digest,
                              byte_size=packed['byte_size'], raw_size=len(raw), media_type=packed['media_type'],
                              pack_store=packed['storage_instance_id'], store=source['storage_instance_id'],
                              pack_domain_key=packed['domain_key'], key=key,
                              pack_partition=packed['scope_partition'], value_partition=value['scope_partition'],
                              pack_event_type=packed['event_type'], family=row['event_type']))
    require('cs_pack_b', {k: packed[k] for k in ['authorized', 'hold_access_allowed', 'bytes_durable', 'index_durable',
                                                 'readback_verified', 'deleted']})


ARCHIVE_COPIES = ['thread_id', 'computer_id', 'scope', 'operation_id']


def archive_joins(payload, source):
    """Static original request/commit fixture joins; never an authorization receipt."""
    try:
        _archive_joins(payload, source)
    except TableRefusal:
        return False
    return True


def _archive_joins(payload, source):
    _input_types({'payload': payload, 'source': source})
    before, after, request = source['before'], source['after'], source['request']
    require('ar_request', dict(archive_origin=payload['archive_origin'], command_id=payload['command_id'],
                               request_origin=request['origin'], request_command_id=request['command_id'],
                               permission_allowed=request['permission_allowed'], thread_selected=request['thread_selected'],
                               active_run=before['active_run']))
    require('ar_state', dict(before_state=before['state'], previous_state=payload['previous_state'],
                             payload_state=payload['state'], after_state=after['state'],
                             readback_available=after['readback_available'],
                             expected_thread_revision=payload['expected_thread_revision'], before_revision=before['revision'],
                             request_expected_revision=request['expected_revision']))
    # Chain payload committed == after revision == before revision + 1, read pairwise as written.
    require('ar_commit', dict(committed_thread_revision=payload['committed_thread_revision'],
                              after_revision=after['revision'], next_revision=before['revision'] + 1,
                              thread_record_ref=payload['thread_record_ref'], after_record_ref=after['record_ref'],
                              payload_copy_mismatches=[k for k in ARCHIVE_COPIES if payload[k] != request[k]],
                              before_copy_mismatches=[k for k in ARCHIVE_COPIES if before[k] != request[k]],
                              after_copy_mismatches=[k for k in ARCHIVE_COPIES if after[k] != request[k]]))


def reference_closure_refusal(errors):
    """Standing check 9 over already computed closure errors: (row, code) or None."""
    return table_refusal('rf_closure', dict(reference_errors=errors))


def references_valid(schema, path):
    """Standing check 9: the whole schema graph resolves (rf_closure)."""
    return reference_closure_refusal(schema_reference_errors(schema, path)) is None


def schema_admission(value, validator):
    """Method B whole-definition boundary; preserves every owner keyword and format.

    CH1 deliberately uses the W3H route: SD01 cuts the complete definition, never
    claims an atomic keyword cut. The clause inventory supplies separate actual
    instance witnesses and explicit covering arguments for redundant assertions.
    """
    try:
        _schema_admission(value, validator)
    except TableRefusal:
        return False
    return True


def _schema_admission(value, validator):
    require('sd_complete', dict(definition_valid=validator.is_valid(value)))


def current_record_valid(record, row, source=None, storage_instance=STORAGE_INSTANCE):
    """Complete current schema/physical/identity boundary; retained reads stay separate."""
    try:
        _current_record(record, row, source, storage_instance)
    except TableRefusal:
        return False
    return True


def _current_record(record, row, source, storage_instance):
    _input_types({'record': record})
    _schema_admission(record, current_validator(json.loads((ROOT/'Plans/event_record.schema.json').read_text())))
    body = _resolve_body(record, source, storage_instance, CURRENT_RULE)
    _schema_admission(body, current_validator(json.loads((ROOT/row['payload_schema_ref']).read_text())))
    _joins(record, row['event_type'], source, storage_instance, CURRENT_RULE)
    # Schema validity is a logical-domain result, not qualification of the
    # current producer's RFC8785 route. Keep the shared refusal structured.
    producer_refusal = None
    try:
        semantic_commitment(record)
    except Refusal as refusal:
        producer_refusal = refusal.reason
    require('nw_producer', dict(producer_refusal=producer_refusal))
    return body


def worktree_event_outcome(record, row, original_ref, originals, storage_instance=STORAGE_INSTANCE):
    """Exact first-refusal tuple; exceptions propagate and never earn mutation credit."""
    try:
        from pm_dch_worktree import check_original
        from types import SimpleNamespace
        check_original(SimpleNamespace(**globals()), record, row, original_ref, originals, storage_instance)
    except TableRefusal as refusal:
        return refusal.phase, refusal.row, refusal.code
    return None


def worktree_event_valid(record, row, original_ref, originals, storage_instance=STORAGE_INSTANCE):
    """Complete worktree route over an independent original operation store (CH1)."""
    return worktree_event_outcome(record, row, original_ref, originals, storage_instance) is None


def worktree_checkpoint_valid(value, source, row, key, original_ref, originals):
    """Compose original worktree result/receipt custody with SP-278 publication."""
    try:
        from pm_dch_worktree import check_original
        from types import SimpleNamespace
        check_original(SimpleNamespace(**globals()), source['event_record'], row, original_ref, originals,
                       source['storage_instance_id'])
        _checkpoint_joins(value, source, row, key)
    except TableRefusal:
        return False
    return True


def thread_event_outcome(record, row, original_ref, originals, storage_instance=STORAGE_INSTANCE):
    """CH2 exact first-refusal tuple; exceptions propagate and never earn mutation credit."""
    try:
        from pm_dch_thread import check_original
        from types import SimpleNamespace
        check_original(SimpleNamespace(**globals()), record, row, original_ref, originals, storage_instance)
    except TableRefusal as refusal:
        return refusal.phase, refusal.row, refusal.code
    return None


def thread_event_valid(record, row, original_ref, originals, storage_instance=STORAGE_INSTANCE):
    """Complete thread/message/bundle route over an independent original operation store (CH2)."""
    return thread_event_outcome(record, row, original_ref, originals, storage_instance) is None


def thread_checkpoint_valid(value, source, row, key, original_ref, originals):
    """Compose the CH2 original result/receipt custody with SP-278 publication."""
    try:
        from pm_dch_thread import check_original
        from types import SimpleNamespace
        check_original(SimpleNamespace(**globals()), source['event_record'], row, original_ref, originals,
                       source['storage_instance_id'])
        _checkpoint_joins(value, source, row, key)
    except TableRefusal:
        return False
    return True


def semantic_body_mutation(record, event):
    """One schema-valid result fact, preserving all envelope identity copies."""
    schema = json.loads((ROOT/'Plans/dch_event_payloads'/
                         (event.replace('.', '_')+'.schema.json')).read_text())
    validator = current_validator(schema)
    p = record['payload']
    baseline_valid = validator.is_valid(p)
    fields = schema['$defs'][p['scope']['scope_kind']]['properties']
    identity_fields = {'schema_id','schema_version','scope','operation_id','thread_id',
                       'computer_id','actor_ref','ts'}
    for key, old in p.items():
        if key in identity_fields or not isinstance(old, str):
            continue
        definition = fields[key]
        choices = definition.get('enum', [old+':changed'])
        for value in choices:
            if value == old:
                continue
            candidate = copy.deepcopy(p); candidate[key] = value
            # A regression campaign may deliberately invalidate the positive.
            # Preserve that defect for the ordinary positive check; the helper
            # still changes exactly one independently valid result field.
            if (current_validator(definition).is_valid(value)
                    and (not baseline_valid or validator.is_valid(candidate))):
                return candidate
    raise AssertionError('No independent semantic-body fixture for '+event)

def main():
    contracts = first_editions(ROOT/'Plans/dch_event_contracts.json')
    fixtures = json.loads((ROOT/'Plans/dch_event_contract_fixtures.json').read_text())
    checkpoints = json.loads((ROOT/'Plans/dch_checkpoint_fixtures.json').read_text())
    stored = json.loads((ROOT/'Plans/storage_value_registry.json').read_text())['families']
    registry = json.loads((ROOT/'Plans/event_family_registry.json').read_text())
    if SELECTED_FAMILY is not None:
        contracts = [r for r in contracts if r['event_type'] == SELECTED_FAMILY]
        fixtures = [f for f in fixtures if f['event_type'] == SELECTED_FAMILY]
        checkpoints = [c for c in checkpoints if c['event_type'] == SELECTED_FAMILY]
        if len(contracts) != 1:
            raise ValueError('Unknown DCH family: '+SELECTED_FAMILY)
    failures = []
    checks = 0
    per_family = {}
    reference_results = {}
    def reference_errors(schema, path):
        # Per-run only: equal selected/embedded definitions have the same graph.
        # A new main() call always re-reads and rechecks mutated inputs.
        key = (str(path), json.dumps(schema,sort_keys=True))
        if key not in reference_results:
            reference_results[key] = schema_reference_errors(schema,path)
        return reference_results[key]
    def check(ok, label):
        nonlocal checks
        checks += 1
        family = label.split(':', 1)[0]
        stats = per_family.setdefault(family, {'checks': 0, 'failures': 0})
        stats['checks'] += 1
        if not ok:
            failures.append(label)
            stats['failures'] += 1
    def finish():
        print(json.dumps({'status':'pass' if not failures else 'fail','checks':checks,'failures':failures,
                          'per_family':per_family,'native_execution':'NOT_RUN',
                          'coverage':'Static standing checks 1-10; every product refusal is a named row of a phase table (scripts/pm_dch_table_*.py), and check 11 is the shared pm_guard_isolation.py run over those tables (scripts/pm-dch-guard-tables.py): append, transport, retry, registry parity, complete schema-reference closure, populated histories, retained-original lookup and checkpoint relations. Source/access adapters are synthetic. Native process, receipt, CRC, full-source coverage, redb CAS, durability, custody and withdrawal are NOT_RUN.'},indent=2))
        return bool(failures)
    def guarded(label, evaluate):
        if datetime_failed:
            check(False, label + ': requires a date-time validator: ' + inventory_error)
            return
        check(evaluate(), label)
    # Every phase table's factory requires its rows in exactly the table order.
    order_errors = table_order_errors()
    check(not order_errors, 'shared: every table factory requires its rows in table order ' + '; '.join(order_errors))
    inventory_error = _inventory_error()
    datetime_failed = inventory_error is not None
    if datetime_failed:
        check(False, 'shared: date-time inventory ' + inventory_error)
    # Preflight every selected schema before validating a single instance. In
    # particular an empty history must not conceal an unresolved reference.
    for row in contracts:
        check(row['outcome'] == 'register_prepared', row['event_type'] + ': prepared candidate remains prepared')
        if row['outcome'] == 'blocked_on_Jared':
            continue
        event = row['event_type']
        schemas = [(row['payload_schema_ref'].split('#')[0], 'payload')]
        cases = [c for c in checkpoints if c['event_type'] == event]
        check(len(cases) == 1, event + ': one checkpoint fixture')
        for case in cases:
            path = case['schema_ref'].split('#')[0]
            schema = json.loads((ROOT/path).read_text())
            schemas.append((path, 'selected checkpoint'))
            entries = [s for s in stored if s['value_schema_id'] == schema['$id']]
            check(len(entries) == 1, event + ': one registered checkpoint schema')
            for entry in entries:
                check(entry['value_schema_ref'] == case['schema_ref']
                      and entry['schema_version'] == schema['properties']['schema_version']['const']
                      and entry['value_schema'] == schema,
                      event + ': registered checkpoint exactly equals selected schema')
                errors = reference_errors(entry['value_schema'], ROOT/path)
                check(reference_closure_refusal(errors) is None,
                      event + ': registered checkpoint reference closure ' + '; '.join(errors))
        for recipe, original in RETAINED_RECIPES.items():
            for path in ['Plans/event_record.schema.json', row['payload_schema_ref'].split('#')[0], cases[0]['schema_ref'].split('#')[0]]:
                errors = reference_errors(original['schemas'][path], ROOT/path)
                check(reference_closure_refusal(errors) is None,
                      event + ': retained '+recipe+' reference closure '+path+'; '.join(errors))
        schemas.append(('Plans/event_record.schema.json', 'envelope'))
        for path, kind in schemas:
            errors = reference_errors(json.loads((ROOT/path).read_text()), ROOT/path)
            check(reference_closure_refusal(errors) is None,
                  event + ': ' + kind + ' reference closure ' + '; '.join(errors))
    if len(failures) > (1 if datetime_failed else 0):
        return finish()
    def leaf_paths(value, path=()):
        if isinstance(value, dict):
            for k, v in value.items():
                yield from leaf_paths(v, path + (k,))
        elif isinstance(value, list):
            for k, v in enumerate(value):
                yield from leaf_paths(v, path + (k,))
        else:
            yield path, value
    def changed(value, path, replacement):
        result = copy.deepcopy(value)
        target = result
        for k in path[:-1]:
            target = target[k]
        target[path[-1]] = replacement
        return result
    def trailing_lf_checks(value, schema, validator, label):
        schema = effective_checkpoint_schema(schema)
        patterns = []
        def collect(s):
            if isinstance(s, dict):
                if 'pattern' in s:
                    patterns.append(s['pattern'])
                    check(s['pattern'].endswith(r'$(?![\s\S])'), label + ': exact regex guard ' + s['pattern'])
                for v in s.values(): collect(v)
            elif isinstance(s, list):
                for v in s: collect(v)
        collect(schema)
        for path, value_at_path in leaf_paths(value):
            if isinstance(value_at_path, str) and any(re.search(p, value_at_path) for p in patterns):
                check(not validator.is_valid(changed(value, path, value_at_path + '\n')),
                      label + ': trailing LF ' + '.'.join(map(str, path)))
    for row in contracts:
        event = row['event_type']
        check(row['append_policy'] == 'dedupe_by_idempotency_key', event + ': selected current append policy')
        check((note := registration_refusal(event, registry)) is None, event+': absent registry'+(note or ''))
        if row['outcome']=='blocked_on_Jared':
            continue
        schema = json.loads((ROOT/row['payload_schema_ref']).read_text())
        if datetime_failed:
            check(False, event + ': payload validator requires a date-time validator: ' + inventory_error)
            validator = None
        else:
            validator = current_validator(schema)
        cases = [f for f in fixtures if f['event_type']==event]
        check(len(cases)==2, event+': two editions')
        ids = []
        for case in cases:
            p = case['valid']
            edition = event + ':' + case['edition']
            guarded(event+': '+case['edition']+' positive', lambda: validator.is_valid(p) and valid_scope_partition(p['scope']))
            if datetime_failed:
                check(False, edition + ': trailing LF corpus requires a date-time validator: ' + inventory_error)
            else:
                trailing_lf_checks(p, schema, validator, edition)
            if 'exit_code' not in p:
                invalid=copy.deepcopy(p);invalid['exit_code']=0
                guarded(event+': no fabricated exit-code outcome', lambda: not validator.is_valid(invalid))
            ids.append(identity(event, p))
            for field in case['missing_fields']:
                invalid=copy.deepcopy(case.get('missing_field_bases',{}).get(field,p)); del invalid[field]
                guarded(event+': missing '+field, lambda: not validator.is_valid(invalid))
            for name in ['extra_field','wrong_version','scope_mismatch']:
                invalid=copy.deepcopy(p)
                if name=='extra_field': invalid['unexpected']=True
                if name=='wrong_version': invalid['schema_version']='9.0.0'
                if name=='scope_mismatch': invalid['scope']['project_id']='alien' if case['edition']=='application' else None
                guarded(event+': '+name, lambda: not validator.is_valid(invalid))
            invalid=copy.deepcopy(p); invalid['actor_ref']='pmref:fixture:other_actor'
            check(identity(event,p)==identity(event,invalid),event+': stable retry key')
            check(hashlib.sha256(json.dumps(p,sort_keys=True).encode()).digest()!=hashlib.sha256(json.dumps(invalid,sort_keys=True).encode()).digest(), event+': changed semantics digest')
            for oracle in case.get('partition_oracles', []):
                scope=copy.deepcopy(p['scope']); scope.update(project_id=oracle['project_id'], scope_partition=oracle['scope_partition'])
                check(valid_scope_partition(scope)==oracle['expected_valid'],event+': partition '+oracle['name'])
                if oracle['expected_valid']:
                    sample=copy.deepcopy(case['record']); sample['payload']['scope']=scope
                    sample['project_id']=scope['project_id']; sample['event_id']=identity(event,sample['payload'])
                    sample['idempotency_key']=idempotency_key(event,sample['payload'])
                    guarded(event+': partition record '+oracle['name'], lambda: validator.is_valid(sample['payload']) and joins(sample,event))
        check(len(set(ids))==2,event+': separated scope identities')
        for doc, unit_key in [('assistant-chat-design.md','owner_unit'),('Contracts_V0.md','payload_unit'),('storage-plan.md','storage_unit')]:
            text=(ROOT/'Plans'/doc).read_text()
            check('plan_unit_id: '+row[unit_key] in text,event+': owner '+unit_key)
        storage=(ROOT/'Plans/storage-plan.md').read_text().split('### '+row['storage_unit']+' — ',1)[1].split('```yaml',1)[0]
        for token in ['SP-278','SP-286','PENDING_RETENTION_DECISION',row['reader'],row['projector'],'Withdrawal']:
            check(token in storage,event+': adoption '+token)
    if datetime_failed:
        check(False, 'shared: envelope and fixture checks require a date-time validator: ' + inventory_error)
        envelope = None
    else:
        envelope=current_validator(json.loads((ROOT/'Plans/event_record.schema.json').read_text()))
    for case in fixtures:
        record=case['record']; event=case['event_type']
        check(case['storage_instance_id']==STORAGE_INSTANCE,event+': actual Storage fixture instance')
        guarded(event+': envelope and source joins', lambda: current_record_valid(record, row=next(r for r in contracts if r['event_type']==event)) and record['payload']==case['valid'])
        for key in ['event_type','event_id','idempotency_key','payload_schema_id','scope_kind','project_id','thread_id','actor_ref','occurred_at_utc','payload_ref','run_id','node_id','attempt_id']:
            if key=='payload_ref':
                reference=next(o for o in case['transport_oracles'] if o['name']=='authorized_payload_reference')
                invalid=copy.deepcopy(reference['record']);parts=invalid['payload_ref'].split(':');parts[2]='c'*64
                invalid['payload_ref']=':'.join(parts)
                guarded(event+': envelope mismatch '+key, lambda: not joins(invalid,event,reference['source']))
            else:
                invalid=copy.deepcopy(record);invalid[key]='wrong'
                guarded(event+': envelope mismatch '+key, lambda: not joins(invalid,event))
        for key in ['event_id','idempotency_key']:
            invalid=copy.deepcopy(record);invalid[key]+='\n'
            guarded(event+': identifier trailing LF '+key, lambda: not joins(invalid,event))
        for oracle in case['retry_oracles']:
            retry=copy.deepcopy(record)
            retry.update(oracle.get('record_changes', {}))
            for key,value in oracle.get('payload_changes',{}).items():
                retry['payload'][key]=value
            if 'actor_ref' in oracle.get('payload_changes',{}): retry['actor_ref']=retry['payload']['actor_ref']
            check(retry_outcome(record,retry,oracle.get('dedupe_available',True))==oracle['expected'],event+': retry '+oracle['name'])
            if oracle['expected'] in ['conflict','original_result']:
                guarded(event+': retry preserves key '+oracle['name'], lambda: joins(retry,event))
        for policy in ['projector_replay_only', 'append_once', 'dedupe_by_event_id']:
            invalid=copy.deepcopy(record); invalid['replay_policy']=policy
            guarded(event+': forbidden append '+policy, lambda: envelope.is_valid(invalid) and not joins(invalid,event))
            expected='replay_only_not_appendable' if policy=='projector_replay_only' else 'invalid_append_policy'
            for first, second in [(record,invalid),(invalid,record),(invalid,invalid)]:
                check(retry_outcome(first,second)==expected,event+': forbidden retry '+policy)
        # Every owner-included semantic field must affect the result, independently.
        for key in SEMANTIC_FIELDS:
            retry=copy.deepcopy(record)
            old=retry[key]
            if key=='payload':
                if datetime_failed:
                    check(False, event+': semantic commitment payload requires a date-time validator: ' + inventory_error)
                    continue
                retry[key]=semantic_body_mutation(record,event)
            elif key=='migration': retry[key]['migration_id']='changed'
            elif key=='producer_sequence_id': retry[key]=7
            elif key=='scope_kind': retry[key]='application' if old=='project' else 'project'
            elif key=='project_id': retry[key]='other_project'
            else: retry[key]='changed' if old is None else str(old)+':changed'
            if key=='actor_ref': retry['payload']['actor_ref']=retry['actor_ref']
            check(retry_outcome(record,retry)=='conflict',event+': semantic commitment '+key)
        retry=copy.deepcopy(record);retry['event_id']+='changed'
        check(retry_outcome(record,retry)=='conflict',event+': global event-ID integrity')
        for key, value in [('sequence_id',2),('observed_at_utc','2026-11-04T00:00:01Z'),('persisted_at_utc','2026-11-04T00:00:02Z')]:
            retry=copy.deepcopy(record);retry[key]=value
            check(retry_outcome(record,retry)=='original_result',event+': excluded Storage metadata '+key)
        schema=json.loads((ROOT/next(r['payload_schema_ref'] for r in contracts if r['event_type']==event)).read_text())
        validator=None if datetime_failed else current_validator(schema)
        row=next(r for r in contracts if r['event_type']==event)
        for oracle in case['historical_oracles']:
            combined={'record':record,'witness':case['historical_source']}
            for path,value in oracle['changes'].items():
                combined=changed(combined,tuple(path.split('.')),value)
            guarded(event+': historical '+oracle['name'],
                    lambda: historical_read_valid(combined['record'],row,combined['witness'],envelope,validator) == oracle['expected_valid'])
        for transport in case['transport_oracles']:
            candidate=transport['record']; source=transport.get('source')
            def accepted():
                body=resolve_body(candidate,source)
                return (envelope.is_valid(candidate) and joins(candidate,event,source)
                        and body is not None and validator.is_valid(body)) == transport['expected_valid']
            guarded(event+': transport '+transport['name'], accepted)
        # Exact physical boundary independent of the family's maximum logical body.
        for size in [INLINE_LIMIT, INLINE_LIMIT+1]:
            probe={'probe':'x'*(size-10)}
            while len(body_bytes(probe)) != size:
                probe['probe']+='x' if len(body_bytes(probe))<size else ''
                if len(body_bytes(probe))>size: probe['probe']=probe['probe'][:-1]
            candidate=copy.deepcopy(record);candidate['payload']=probe
            guarded(event+': encoded inline boundary '+str(size), lambda: (resolve_body(candidate) is not None)==(size<=INLINE_LIMIT))
        if 'test_source' in case:
            source=case['test_source']
            started_schema=json.loads((ROOT/'Plans/dch_event_payloads/chat_thread_worktree_pre_merge_test_started.schema.json').read_text())
            guarded(event+': original test outcome join',
                    lambda: current_validator(started_schema).is_valid(source['started']['payload'])
                    and envelope.is_valid(source['started']) and test_joins(record['payload'],source,event))
            for oracle in case['test_oracles']:
                combined={'payload':record['payload'],'source':source}
                for path,value in oracle['changes'].items():
                    combined=changed(combined,tuple(path.split('.')),value)
                guarded(event+': test outcome '+oracle['name'],
                        lambda: (validator.is_valid(combined['payload']) and test_joins(combined['payload'],combined['source'],event))
                        == oracle['expected_valid'])
        if case['edition']=='application':
            invalid=copy.deepcopy(record);invalid['idempotency_key']='dch:'+identity(event,invalid['payload'])[len('evt_dch_'):]
            guarded(event+': reject incompatible application dch key', lambda: not joins(invalid,event))
            for key in ['server_id','operation_id']:
                changed_payload=copy.deepcopy(record['payload'])
                if key=='server_id': changed_payload['scope'][key]+=':other'
                else: changed_payload[key]+=':other'
                check(idempotency_key(event,changed_payload)!=record['idempotency_key'],event+': application original '+key)
        else:
            for oracle in case['partition_oracles']:
                if oracle['expected_valid']: continue
                # Keep envelope/identity internally consistent: the scope encoding alone must fail.
                invalid=copy.deepcopy(record);invalid['payload']['scope'].update(project_id=oracle['project_id'],scope_partition=oracle['scope_partition'])
                invalid['project_id']=oracle['project_id'];invalid['event_id']=identity(event,invalid['payload']);invalid['idempotency_key']=idempotency_key(event,invalid['payload'])
                guarded(event+': reject self-consistent wrong partition '+oracle['name'], lambda: not joins(invalid,event))
        if event=='chat.thread_archived':
            guarded(event+': archive original source joins', lambda: archive_joins(record['payload'],case['archive_source']))
            validator=None if datetime_failed else current_validator(json.loads((ROOT/'Plans/dch_event_payloads/chat_thread_archived.schema.json').read_text()))
            for oracle in case['archive_oracles']:
                p=copy.deepcopy(record['payload']); source=copy.deepcopy(case['archive_source'])
                for path,value in oracle['changes'].items():
                    target={'payload':p,'source':source};parts=path.split('.')
                    for part in parts[:-1]: target=target[part]
                    target[parts[-1]]=value
                guarded(event+': archive '+oracle['name'], lambda: (validator.is_valid(p) and archive_joins(p,source))==oracle['expected_valid'])
    for case in checkpoints:
        schema=json.loads((ROOT/case['schema_ref'].split('#')[0]).read_text())
        validator=None if datetime_failed else current_validator(schema)
        row=next(r for r in contracts if r['event_type']==case['event_type'])
        guarded(case['event_type']+': checkpoint positive', lambda: validator.is_valid(case['valid']) and checkpoint_joins(case['valid'],case['source'],row,case['key']))
        entry=next(s for s in stored if s['value_schema_id']==schema['$id'])
        # Both real definitions, and both empty and populated histories, are
        # exercised independently even though preflight also requires equality.
        for kind, definition in [('selected',schema),('registered',entry['value_schema'])]:
            actual=None if datetime_failed else current_validator(definition)
            for name,value in [('current',case['valid']),('populated history',case['with_history']),('maximum history',case['maximum_history'])]:
                label = case['event_type']+': '+kind+' checkpoint '+name
                guarded(label+' positive', lambda: actual.is_valid(value) and checkpoint_joins(value,case['source'],row,case['key']))
                if datetime_failed:
                    check(False, label + ': trailing LF corpus requires a date-time validator: ' + inventory_error)
                else:
                    trailing_lf_checks(value,definition,actual,label)
        for name in case['negative_cases']:
            invalid=copy.deepcopy(case['valid'])
            if name=='persisted_redb_snapshot_id': invalid['source_read_token']['redb_snapshot_id']='forbidden'
            if name=='wrong_consumer': invalid['consumer_id']='sibling'
            if name=='wrong_projector': invalid['projector_id']='sibling'
            if name=='missing_source_read_token': del invalid['source_read_token']
            if name=='four_generations': invalid=copy.deepcopy(case['negative_values'][name])
            guarded(case['event_type']+': '+name, lambda: not validator.is_valid(invalid))
        for oracle in case['join_oracles']:
            combined={'value':case['valid'],'source':case['source'],'key':case['key']}
            for path,value in oracle['changes'].items():
                combined=changed(combined,tuple(path.split('.')),value)
            guarded(case['event_type']+': checkpoint join '+oracle['name'],
                    lambda: (validator.is_valid(combined['value']) and checkpoint_joins(combined['value'],combined['source'],row,combined['key']))
                    == oracle['expected_valid'])
    # Integration preservation: the displaced writer remains an authenticated
    # original edition, never a current-schema probe or a rewrite-on-read.
    prior = json.loads((ROOT/'Plans/dch_prior_v4_checkpoint_fixtures.json').read_text())['checkpoints']
    selected_events = {row['event_type']: row for row in contracts}
    for original in prior:
        event = original['event_type']
        if event not in selected_events:
            continue
        value = copy.deepcopy(original['value'])
        source = copy.deepcopy(original['source'])
        row = selected_events[event]
        provenance = {'storage_instance_id': source['storage_instance_id'],
                      'source_value_sha256': hashlib.sha256(body_bytes(value, 'strict-v4')).hexdigest()}
        source['checkpoint_access'] = provenance
        guarded(event + ': captured prior writer selection unchanged', lambda: record_number_rule(provenance) == 'strict-v4')
        guarded(event + ': strict-v4 original checkpoint readable', lambda: checkpoint_joins(value, source, row, original['key']))
        guarded(event + ': retained checkpoint cannot claim current selector edition',
                lambda: not checkpoint_joins(value, {**source, 'checkpoint_access': {**provenance, 'recipe_id': CURRENT_RULE}}, row, original['key']))
        changed_original = copy.deepcopy(value)
        changed_original['source_token']['frontier_sha256'] = 'f' * 64
        guarded(event + ': retained selector forgery refused', lambda: not checkpoint_joins(changed_original, source, row, original['key']))
        current_schema = json.loads((ROOT/original['schema_ref'].split('#')[0]).read_text())
        guarded(event + ': prior stored shape is not a current write', lambda: not current_validator(current_schema).is_valid(value))
        installed = RECIPE_TUPLES.pop('strict-v4')
        try:
            guarded(event + ': unavailable prior edition has no current fallback', lambda: not checkpoint_joins(value, source, row, original['key']))
        finally:
            RECIPE_TUPLES['strict-v4'] = installed
        current_case = next(c for c in checkpoints if c['event_type'] == event)
        old_publication = copy.deepcopy(current_case['source'])
        old_publication['publication']['source_token'] = old_publication['publication'].pop('source_read_token')
        guarded(event + ': current publication cannot reuse prior selector shape',
                lambda: not checkpoint_joins(current_case['valid'], old_publication, row, current_case['key']))

    # The same independent acceptance cases feed the guard-removal corpus.
    from types import SimpleNamespace
    subject = SimpleNamespace(**globals())
    run_corpora(corpus_builders(subject, envelope), check, datetime_failed, inventory_error)
    return finish()


def run_corpora(builders, check, datetime_failed, inventory_error):
    """Run every case of every corpus; on a stale tree each case that cannot run is named, not dropped."""

    for label, build in builders:
        if not datetime_failed:
            for name, case in build():
                check(case(), name)
            continue
        check(False, label + ' requires a date-time validator: ' + inventory_error)
        try:
            found = build()
        except Exception:
            continue
        for name, case in found:
            try:
                outcome = case()
            except Exception as error:
                check(False, name + ': not run (date-time inventory ' + inventory_error + '): '
                      + type(error).__name__)
                continue
            check(outcome, name)


def corpus_builders(subject, envelope):
    """One (label, builder) per oracle/check corpus; a builder returns (name, case) pairs that run one case."""

    def oracles(module_name):
        def build():
            module = importlib.import_module(module_name)
            return [(oracle.name.split('/')[0] + ': ' + oracle.name,
                     (lambda oracle=oracle: module.evaluate(subject, oracle, envelope) == oracle.expected))
                    for oracle in module.cases(subject)]
        return build

    def numbers():
        from pm_dch_number_corpus import run
        return [('shared: number corpus ' + case_id + ' ' + detail, (lambda ok=ok: ok))
                for case_id, ok, detail in run(subject)]

    def witnesses():
        from pm_dch_guard_witnesses import cases, evaluate
        return [(oracle.name.split('/')[0] + ': ' + oracle.name,
                 (lambda oracle=oracle: evaluate(subject, oracle, envelope) == oracle.expected)) for oracle in cases(subject)]

    def named(module_name, function):
        def build():
            module = importlib.import_module(module_name)
            return [(label, (lambda ok=ok: ok)) for label, ok in getattr(module, function)(subject)]
        return build

    return [('round 5 oracles', oracles('pm_dch_round5_oracles')),
            ('round 6 oracles', oracles('pm_dch_round6_oracles')),
            ('round 7 oracles', oracles('pm_dch_round7_oracles')),
            ('round 8 oracles', oracles('pm_dch_round8_oracles')),
            ('shared: number corpus', numbers),
            ('guard-table witnesses', witnesses),
            ('worktree checks', named('pm_dch_worktree', 'checks')),
            ('worktree publication checks', named('pm_dch_worktree', 'publication_checks')),
            ('criterion-12 closure checks', named('pm_dch_c12_cases', 'checks')),
            ('thread checks', named('pm_dch_thread', 'checks')),
            ('thread publication checks', named('pm_dch_thread', 'publication_checks')),
            ('criterion-12 CH2 checks', named('pm_dch_c12_ch2_cases', 'checks'))]


def registration_refusal(event, registry):
    """None while `event` is unregistered (prepared) or registered as its exact, complete DL-077 admission.

    Admission-aware mode (PNC-019 stream E; scripts/pm_ea_admission_mode.py): any other registration keeps the
    preparation refusal, with the admission-mode code appended to its message.
    """
    if not any(f.get('event_type') == event for f in registry['families']):
        return None
    import pm_ea_admission_mode as admission_mode
    mode = admission_mode.verdict(event, root=ROOT, registry=registry)
    if mode['mode'] == 'admitted':
        return None
    detail = mode.get('detail') if isinstance(mode.get('detail'), dict) else {}
    note = ' (admission mode refused: ' + str(mode['code'])
    if detail.get('git'):
        note += ': ' + ('' if str(mode['code']) == 'git_' + str(detail['git']) else 'git ' + str(detail['git']) + ': ')
        note += str(detail.get('reason') or detail.get('message') or '')
    return note + ')'


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--family', help='Run one complete family, both editions and its checkpoint, serially.')
    SELECTED_FAMILY = parser.parse_args().family
    sys.exit(main())
