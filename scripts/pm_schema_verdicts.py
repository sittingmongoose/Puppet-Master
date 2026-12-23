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


def has_no_errors(validator: Any, instance: Any) -> bool:
    return not list(validator.iter_errors(instance))


class VerdictOncePerContent:
    def __init__(self, judge: Callable[[Any, Any], Any], *, keep: int):
        self._judge = judge
        self._keep = keep
        self._known: dict[tuple[int, bytes], tuple[Any, Any]] = {}

    def __call__(self, validator: Any, instance: Any) -> Any:
        content = exact_content(instance)
        if content is None:
            return self._judge(validator, instance)
        known = self._known.get((id(validator), content))
        if known is not None:
            return known[1]
        verdict = self._judge(validator, instance)
        while len(self._known) >= self._keep:
            del self._known[next(iter(self._known))]
        self._known[id(validator), content] = (validator, verdict)
        return verdict


class SchemaVerdicts:
    def __init__(self, *, keep: int):
        self.accepts = VerdictOncePerContent(has_no_errors, keep=keep)


class OncePerContent:
    def __init__(self, compute: Callable[[Any], Any], *, keep: int):
        self._compute = compute
        self._keep = keep
        self._known: dict[bytes, Any] = {}

    def __call__(self, value: Any) -> Any:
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
