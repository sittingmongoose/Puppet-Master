from __future__ import annotations

import hashlib
import marshal
from typing import Any, Callable

EXACT_TYPES_ONLY = 0


def exact_content(instance: Any) -> bytes | None:
    try:
        return hashlib.sha256(marshal.dumps(instance, EXACT_TYPES_ONLY)).digest()
    except ValueError:
        return None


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
