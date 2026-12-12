import copy
import hashlib
import json
from pathlib import Path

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
