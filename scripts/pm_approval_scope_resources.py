import copy
import hashlib
import json
from pathlib import Path

from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).resolve().parents[1]
SHARED_PATH = 'Plans/approval_scope_contracts.schema.json'
LOGICAL_ID = 'pm.approval_scope_contracts.v1'
HTTPS_ALIAS = 'https://puppetmaster.local/Plans/approval_scope_contracts.schema.json'
KEY_POINTER = '/$defs/approval_scope_key'
KEY_REF = HTTPS_ALIAS + '#' + KEY_POINTER
RETRIEVAL_NAMES = (LOGICAL_ID, HTTPS_ALIAS)


class SharedResourceRefused(ValueError):
    pass


def shared_bytes(root=ROOT):
    return (Path(root) / SHARED_PATH).read_bytes()


def shared_sha256(root=ROOT):
    return hashlib.sha256(shared_bytes(root)).hexdigest()


def shared_document(root=ROOT, data=None):
    document = json.loads(shared_bytes(root) if data is None else data)
    if not isinstance(document, dict) or document.get('$id') != LOGICAL_ID:
        raise SharedResourceRefused('shared approval scope resource has the wrong identity')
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
    document = shared_document(root) if document is None else document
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
