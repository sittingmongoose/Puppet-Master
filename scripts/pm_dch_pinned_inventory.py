from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from types import ModuleType

SCRIPTS = Path(__file__).resolve().parent
LANDING_MODULES = ("pm_event_datetime_inventory.py", "pm_event_datetime_value_probe.py", "pm_ea_admission_mode.py",
                   "pm_ea_postfix_corrections.py", "pm_ea_payload_selectors.py", "pm_tree_reads.py")
INVENTORY = "Plans/event_datetime_inventory.json"
EXCLUSIONS = "scripts/pm_event_datetime_exclusions.json"
REFRESHED_INVENTORY_SHA256 = "95dd990aaedcec4f540eb9a8eb7d58f5fb5f000672eb575e78afc7b87df9a01a"
REFRESHED_INVENTORY_PIN = "bfbe9bc8faa2b8c5f50325742f6d2b7ee593b6d160a0a85ff05801102ecd05f0"


def use_landing_modules(tree: Path) -> None:
    for name in LANDING_MODULES:
        shutil.copy2(SCRIPTS / name, tree / "scripts" / name)


def inventory_module(tree: Path) -> ModuleType:
    scripts = str(tree / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    spec = importlib.util.spec_from_file_location("pm_event_datetime_inventory",
                                                  tree / "scripts" / "pm_event_datetime_inventory.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["pm_event_datetime_inventory"] = module
    spec.loader.exec_module(module)
    return module


def projected_inventory(tree: Path) -> bytes:
    written = json.loads((tree / INVENTORY).read_text())
    return (json.dumps(inventory_module(tree).source_inventory_projection(written, tree), indent=2) + "\n").encode()


def require_refreshed(content: bytes) -> bytes:
    found = hashlib.sha256(content).hexdigest()
    if found != REFRESHED_INVENTORY_SHA256:
        raise AssertionError(f"the refreshed inventory is {found}, not the pinned {REFRESHED_INVENTORY_SHA256}")
    return content


def kept_inventory(tree: Path, keep_in: Path) -> bytes:
    kept = keep_in / f"refreshed-inventory-{REFRESHED_INVENTORY_SHA256}.json"
    if kept.exists():
        content = kept.read_bytes()
        if hashlib.sha256(content).hexdigest() == REFRESHED_INVENTORY_SHA256:
            return content
    content = require_refreshed(projected_inventory(tree))
    with tempfile.NamedTemporaryFile(dir=keep_in, prefix="refreshed-inventory-", delete=False) as written:
        written.write(content)
    os.replace(written.name, kept)
    return content


def install_refreshed_inventory(tree: Path, content: bytes) -> None:
    (tree / INVENTORY).write_bytes(content)
    exclusions = json.loads((tree / EXCLUSIONS).read_text())
    for row in exclusions:
        if row.get("path") == INVENTORY and row.get("origin") == "json":
            row["sha256"] = REFRESHED_INVENTORY_PIN
    (tree / EXCLUSIONS).write_text(json.dumps(exclusions, indent=2) + "\n")
