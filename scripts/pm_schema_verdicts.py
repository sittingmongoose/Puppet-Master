from __future__ import annotations

import hashlib
import json
import marshal
from functools import lru_cache
from typing import Any, Callable

from jsonschema import Draft202012Validator, FormatChecker

EXACT_TYPES_ONLY = 0


def exact_content(instance: Any) -> bytes | None:
    try:
        return hashlib.sha256(marshal.dumps(instance, EXACT_TYPES_ONLY)).digest()
    except ValueError:
        return None


@lru_cache(maxsize=16)
def _well_formed(validator_class: Any, written_schema: str) -> None:
    validator_class.check_schema(json.loads(written_schema))


def check_schema_once(validator_class: Any, schema: Any) -> None:
    _well_formed(validator_class, json.dumps(schema))


@lru_cache(maxsize=16)
def _content_validator(written_schema: str) -> Any:
    return Draft202012Validator(json.loads(written_schema), format_checker=FormatChecker())


def content_validator(schema: Any) -> Any:
    return _content_validator(json.dumps(schema))


class SchemaVerdicts:
    def __init__(self, *, keep: int):
        self._keep = keep
        self._known: dict[tuple[int, bytes], tuple[Any, bool]] = {}

    def accepts(self, validator: Any, instance: Any) -> bool:
        content = exact_content(instance)
        if content is None:
            return not list(validator.iter_errors(instance))
        known = self._known.get((id(validator), content))
        if known is not None:
            return known[1]
        accepted = not list(validator.iter_errors(instance))
        while len(self._known) >= self._keep:
            del self._known[next(iter(self._known))]
        self._known[id(validator), content] = (validator, accepted)
        return accepted


class OncePerContent:
    def __init__(self, compute: Callable[[Any], str], *, keep: int):
        self._compute = compute
        self._keep = keep
        self._known: dict[bytes, str] = {}

    def __call__(self, value: Any) -> str:
        content = exact_content(value)
        known = None if content is None else self._known.get(content)
        if known is not None:
            return known
        computed = self._compute(value)
        if content is not None:
            while len(self._known) >= self._keep:
                del self._known[next(iter(self._known))]
            self._known[content] = computed
        return computed
