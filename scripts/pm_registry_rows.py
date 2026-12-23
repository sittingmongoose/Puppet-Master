from __future__ import annotations

import json
from functools import lru_cache
from typing import Any, Iterator

from jsonschema import ValidationError
from jsonschema.validators import extend

from pm_contract_formats import keep_dialect
from pm_home_layout_v2_slot_receipt import Home4Validator

SCHEMAS_KEPT = 4


def registry_schema_errors(registry: Any, schema: dict[str, Any]) -> Iterator[ValidationError]:
    return registry_validator(json.dumps(schema)).iter_errors(registry)


@lru_cache(maxsize=SCHEMAS_KEPT)
def registry_validator(encoded_schema: str) -> Any:
    schema = json.loads(encoded_schema)
    families = schema.get("properties", {}).get("families")
    row_schema = families.get("items") if isinstance(families, dict) else None
    valid_rows: set[str] = set()
    every_item = Home4Validator.VALIDATORS["items"]

    def items(validator, item_schema, instance, parent):
        if item_schema is not row_schema or "prefixItems" in parent or not validator.is_type(instance, "array"):
            yield from every_item(validator, item_schema, instance, parent)
            return
        for index, row in enumerate(instance):
            written = json.dumps(row, sort_keys=True)
            if written in valid_rows:
                continue
            errors = list(validator.descend(row, item_schema, path=index))
            if not errors:
                valid_rows.add(written)
            yield from errors

    return type(Home4Validator)(keep_dialect(extend(Home4Validator.cls, {"items": items})))(schema)
