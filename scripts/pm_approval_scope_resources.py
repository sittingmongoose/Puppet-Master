import copy
import hashlib
import json
import struct
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).resolve().parents[1]
SHARED_PATH = 'Plans/approval_scope_contracts.schema.json'
LOGICAL_ID = 'pm.approval_scope_contracts.v1'
HTTPS_ALIAS = 'https://puppetmaster.local/Plans/approval_scope_contracts.schema.json'
KEY_POINTER = '/$defs/approval_scope_key'
KEY_REF = HTTPS_ALIAS + '#' + KEY_POINTER
RETRIEVAL_NAMES = (LOGICAL_ID, HTTPS_ALIAS)
SHARED_BYTE_LENGTH = 649
SHARED_SHA256 = '130f95b7f3313d13db3a547c675cc417291cc313ea6604f074f3c2e62419ea66'
MANIFEST = {SHARED_PATH: {'logical_id': LOGICAL_ID, 'byte_length': SHARED_BYTE_LENGTH, 'sha256': SHARED_SHA256}}
FROZEN_PATH = 'Plans/approval_scope_frozen_resources.json'
FROZEN_SCHEMA_ID = 'pm.approval_scope.frozen_resources.v1'
DT_GRAPH = 'dt.pre_shared_key'
HITL_GRAPH = 'runtime_artifact.hitl_approval.pre_shared_key'
CONTEXT_GRAPH = 'executor.execution_unit_context.pre_shared_key'
SNAPSHOT_GRAPH = 'shared_runtime.permission_snapshot.pre_shared_key'
SNAPSHOT_PATH = 'Plans/shared_runtime_contracts.schema.json'
SNAPSHOT_POINTER = '/$defs/permission_snapshot_record'


class SharedResourceRefused(ValueError):
    pass


def shared_bytes(root=ROOT):
    return (Path(root) / SHARED_PATH).read_bytes()


def shared_sha256(root=ROOT):
    return hashlib.sha256(shared_bytes(root)).hexdigest()


def admit_bundle(resources, manifest=MANIFEST):
    if not isinstance(resources, dict) or set(resources) != set(manifest):
        raise SharedResourceRefused('installed resources are not the closed manifest set')
    documents = {}
    for name in sorted(resources):
        data, entry = resources[name], manifest[name]
        if not isinstance(data, (bytes, bytearray)):
            raise SharedResourceRefused('installed resource has no bytes: ' + name)
        if len(data) != entry['byte_length'] or hashlib.sha256(bytes(data)).hexdigest() != entry['sha256']:
            raise SharedResourceRefused('installed resource bytes are not the authenticated bytes: ' + name)
        try:
            document = json.loads(data)
        except ValueError as error:
            raise SharedResourceRefused('installed resource is not JSON: ' + name) from error
        if not isinstance(document, dict) or document.get('$id') != entry['logical_id']:
            raise SharedResourceRefused('shared approval scope resource has the wrong identity')
        documents[name] = document
    identities = [document['$id'] for document in documents.values()]
    if len(set(identities)) != len(identities):
        raise SharedResourceRefused('two installed resources share one identity')
    for name, document in documents.items():
        try:
            Draft202012Validator.check_schema(document)
        except SchemaError as error:
            raise SharedResourceRefused('installed resource is not a 2020-12 schema: ' + name) from error
        for ref in all_refs(document):
            resolve_installed_ref(ref, document)
    return documents


def all_refs(node):
    if isinstance(node, dict):
        if '$ref' in node:
            yield node['$ref']
        for value in node.values():
            yield from all_refs(value)
    elif isinstance(node, list):
        for value in node:
            yield from all_refs(value)


def resolve_installed_ref(ref, document):
    if not isinstance(ref, str):
        raise SharedResourceRefused('reference is not a string')
    base, _, fragment = ref.partition('#')
    if base and base not in RETRIEVAL_NAMES:
        raise SharedResourceRefused('reference is outside the installed shared bundle: ' + ref)
    return pointer_target(document, fragment)


def shared_document(root=ROOT, data=None):
    return admit_bundle({SHARED_PATH: shared_bytes(root) if data is None else data})[SHARED_PATH]


def authenticated(document, root=ROOT):
    if document != shared_document(root):
        raise SharedResourceRefused('shared approval scope resource is not the authenticated resource')
    return document


def pointer_target(document, pointer):
    target = document
    for part in [p for p in pointer.split('/') if p]:
        part = part.replace('~1', '/').replace('~0', '~')
        if not isinstance(target, dict) or part not in target:
            raise SharedResourceRefused('shared approval scope pointer is missing: ' + pointer)
        target = target[part]
    if not isinstance(target, (dict, bool)):
        raise SharedResourceRefused('shared approval scope pointer is not a schema: ' + pointer)
    return target


def key_definition(root=ROOT, document=None):
    return copy.deepcopy(pointer_target(shared_document(root) if document is None else document, KEY_POINTER))


def shared_resources(root=ROOT, document=None):
    document = shared_document(root) if document is None else authenticated(document, root)
    resource = Resource.from_contents(document, default_specification=DRAFT202012)
    return [(name, resource) for name in RETRIEVAL_NAMES]


def with_shared(registry=None, root=ROOT, document=None):
    registry = Registry() if registry is None else registry
    return registry.with_resources(shared_resources(root, document)).crawl()


def external_target(ref, root=ROOT, document=None):
    base, _, fragment = ref.partition('#')
    if base not in RETRIEVAL_NAMES:
        raise SharedResourceRefused('reference is outside the installed shared bundle: ' + ref)
    return pointer_target(shared_document(root) if document is None else document, fragment)


def is_shared_ref(ref):
    return isinstance(ref, str) and ref.partition('#')[0] in RETRIEVAL_NAMES


def inline_shared(schema, root=ROOT, document=None):
    document = shared_document(root) if document is None else document

    def visit(node):
        if isinstance(node, dict):
            ref = node.get('$ref')
            if is_shared_ref(ref):
                target = copy.deepcopy(external_target(ref, root, document))
                rest = {k: visit(v) for k, v in node.items() if k != '$ref'}
                if rest:
                    return {'allOf': [target], **rest}
                return target
            return {k: visit(v) for k, v in node.items()}
        if isinstance(node, list):
            return [visit(v) for v in node]
        return node
    return visit(schema)


def shared_refs(schema):
    found = []

    def visit(node):
        if isinstance(node, dict):
            if is_shared_ref(node.get('$ref')):
                found.append(node['$ref'])
            for value in node.values():
                visit(value)
        elif isinstance(node, list):
            for value in node:
                visit(value)
    visit(schema)
    return found


class FrozenGraph(NamedTuple):
    name: str
    documents: dict
    data: dict
    retrieval: dict
    manifest: str
    profiles: tuple
    editions: tuple
    successors: tuple = ()
    recipes: tuple = ()


def resource_manifest(members):
    digest = hashlib.sha256()
    for path, data in members:
        digest.update(struct.pack('>I', len(path)) + path.encode('utf-8') + struct.pack('>Q', len(data)) + data)
    return digest.hexdigest()


def pinned(data, member):
    return (isinstance(data, (bytes, bytearray)) and len(data) == member['byte_length']
            and hashlib.sha256(bytes(data)).hexdigest() == member['sha256'])


def frozen_bank(root=ROOT, data=None):
    try:
        bank = json.loads((Path(root) / FROZEN_PATH).read_bytes() if data is None else data)
    except (OSError, ValueError) as error:
        raise SharedResourceRefused('frozen resource bank is unreadable') from error
    if not isinstance(bank, dict) or bank.get('schema_id') != FROZEN_SCHEMA_ID:
        raise SharedResourceRefused('frozen resource bank has the wrong identity')
    return bank


def frozen_member(member, bank, root, supplied):
    path = member['path']
    if supplied is not None and path in supplied:
        data = supplied[path]
    else:
        target = Path(root) / path
        data = target.read_bytes() if target.is_file() else b''
        if not pinned(data, member):
            held = bank.get('resources', {}).get(member['sha256'])
            data = held['text'].encode('utf-8') if isinstance(held, dict) and held.get('path') == path else b''
    if not pinned(data, member):
        raise SharedResourceRefused('frozen resource bytes are not the pinned bytes: ' + path)
    return bytes(data)


def build_frozen_graph(name, root=ROOT, supplied=None, bank=None):
    bank = frozen_bank(root) if bank is None else bank
    graph = bank.get('graphs', {}).get(name)
    if not isinstance(graph, dict):
        raise SharedResourceRefused('no frozen graph is installed under ' + name)
    members = graph['members']
    paths = [member['path'] for member in members]
    if len(set(paths)) != len(paths):
        raise SharedResourceRefused('a frozen graph names one path twice: ' + name)
    data = {member['path']: frozen_member(member, bank, root, supplied) for member in members}
    if resource_manifest([(path, data[path]) for path in paths]) != graph['resource_manifest_sha256']:
        raise SharedResourceRefused('frozen graph bytes are not its resource manifest: ' + name)
    documents, retrieval = {}, {}
    for member in members:
        document = json.loads(data[member['path']])
        names = member['retrieval_names']
        if (not isinstance(document, dict) or document.get('$id') not in names
                or 'https://puppetmaster.local/' + member['path'] not in names):
            raise SharedResourceRefused('frozen resource identity is not its retrieval names: ' + member['path'])
        for uri in names:
            if uri in retrieval:
                raise SharedResourceRefused('two frozen resources share one retrieval name: ' + uri)
            retrieval[uri] = member['path']
        documents[member['path']] = document
    successors = tuple(graph.get('successor_editions', ()))
    if set(successors) & set(graph['write_time_editions']):
        raise SharedResourceRefused('a frozen graph names one edition as predecessor and successor: ' + name)
    recipes = graph.get('recipe_identities', {})
    if not isinstance(recipes, dict) or any(not isinstance(sha, str) or len(sha) != 64 for sha in recipes.values()):
        raise SharedResourceRefused('a frozen graph names a malformed recipe identity: ' + name)
    return FrozenGraph(name, documents, data, retrieval, graph['resource_manifest_sha256'],
                       tuple(graph['profiles']), tuple(graph['write_time_editions']), successors,
                       tuple(sorted(recipes.items())))


@lru_cache(maxsize=None)
def _cached_graph(name, root, stamp):
    return build_frozen_graph(name, root)


def frozen_graph(name, root=ROOT, supplied=None, bank=None):
    if supplied is not None or bank is not None:
        return build_frozen_graph(name, root, supplied, bank)
    stamp = tuple((Path(root) / path).stat().st_mtime_ns if (Path(root) / path).is_file() else None
                  for path in (FROZEN_PATH, SHARED_PATH, SNAPSHOT_PATH, 'Plans/dt_event_contracts.schema.json',
                               'Plans/execution_unit_context.schema.json', 'Plans/runtime_artifact_hitl_approval.schema.json',
                               'Plans/event_record.schema.json', 'Plans/event_append_receipt_contracts.schema.json'))
    return _cached_graph(name, str(root), stamp)


def frozen_document(graph, path):
    if path not in graph.documents:
        raise SharedResourceRefused('frozen graph ' + graph.name + ' holds no ' + path)
    return copy.deepcopy(graph.documents[path])


def frozen_registry(graph):
    return Registry().with_resources(
        (uri, Resource.from_contents(graph.documents[path], default_specification=DRAFT202012))
        for uri, path in sorted(graph.retrieval.items())).crawl()


def current_snapshot_manifest(root=ROOT):
    return resource_manifest([(SNAPSHOT_PATH, (Path(root) / SNAPSHOT_PATH).read_bytes()), (SHARED_PATH, shared_bytes(root))])


def snapshot_validator(write_manifest, root=ROOT, graph=None, pointer=SNAPSHOT_POINTER):
    graph = frozen_graph(SNAPSHOT_GRAPH, root) if graph is None else graph
    schema = {'$ref': 'https://puppetmaster.local/' + SNAPSHOT_PATH + '#' + pointer}
    if write_manifest == graph.manifest:
        return Draft202012Validator(schema, registry=frozen_registry(graph))
    if write_manifest == current_snapshot_manifest(root):
        document = json.loads((Path(root) / SNAPSHOT_PATH).read_bytes())
        registry = with_shared(Registry().with_resources(
            (uri, Resource.from_contents(document, default_specification=DRAFT202012))
            for uri in (document['$id'], 'https://puppetmaster.local/' + SNAPSHOT_PATH)), root)
        return Draft202012Validator(schema, registry=registry)
    raise SharedResourceRefused('permission snapshot write edition has no installed graph')
