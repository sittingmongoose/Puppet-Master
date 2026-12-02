#!/usr/bin/env python3
"""QA2 presentation/owner conformance; no native, browser or durability claim."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
PLANS = ROOT / "Plans"


def read(name):
    return json.loads((PLANS / name).read_text())


def restore_stage(value):
    """Presentation oracle over owner-proven booleans, never a recovery engine."""
    if not value["pointed"]:
        return "source"
    if not value["reached"]:
        return "reach"
    unlocked = value["binding_matches"] and (value["accepted_kit"] or value["owner_unlocked"])
    return "unlock" if value["locked"] and not unlocked else "pick"


def check():
    failures = []
    fixtures = read("pm7_qa2_alignment.fixtures.json")
    build = read("pm7_build_contracts.fixtures.json")
    schema = read("pm7_build_contracts.schema.json")
    policy = build["qa2_presentation_policy"]

    def require(ok, message):
        if not ok:
            failures.append(message)

    jsonschema.Draft202012Validator.check_schema(schema)
    descriptor = {"$schema": schema["$schema"], "$defs": schema["$defs"],
                  "$ref": "#/$defs/QA2PresentationPolicy"}
    require(jsonschema.Draft202012Validator(descriptor).is_valid(policy), "QA2 descriptor differs")
    require(not any(row.get("$ref", "").endswith("QA2PresentationPolicy") for row in schema["oneOf"]),
            "Static QA2 descriptor was admitted as a native request")
    for case in fixtures["restore_cases"]:
        require(restore_stage(case["value"]) == case["expected"], "restore progression " + case["name"])
    bindings = read("pm7_control_bindings.json")["bindings"]
    require(len(bindings) == build["counts"]["pm7_bindings"], "Product control census differs")
    require(sum(bool(row.get("concept_sources")) for row in bindings) == 63,
            "QA2 family-source anchors differ")
    require(len({row["id"] for row in read("settings_inventory.json")["settings"]}) == len(read("settings_inventory.json")["settings"]), "QA2 plus reviewed refresh and placement Settings census differs")
    require(len(read("glyph_catalog.json")["status_marks"]) == 22, "QA2 invented a status key")
    # 1300 plus the 32 DL-333 resolution 9b History, Vision bridge and Teacher rows (2026-11-05),
    # less catalog.chat_worktree_bind_existing: DL-335 retires that command because UCC-058 forbids exposing it.
    # Q5c / DL-471 Q-ID6/Q-ID7b (2026-11-09): +2 production-intent rows (1331 -> 1333), the existing-topology
    # shell_view catalog.git_worktree_open_topology and catalog.git_worktree_repair, unavailable until defined.
    # C-FIX79 (DL-2602 answer 7; fix round K5-r1, registry line 1536; round 4, registry line 1345) added three
    # production-intent rows (1335 -> 1338): catalog.prd_builder_revision_resubmit,
    # catalog.chat_open_investigation_target and the Settings generated-media route Verify action
    # (see scripts/pm-touch-closure-verify.py production_wiring_entry_count).
    # 2026-11-30 thin-spec TS-Q6: +1 production-intent row (1338 -> 1339),
    # catalog.backup_history_complete for the minted cmd.backup.history.complete.
    # 2026-12-01 DL-2612 / TS-CON4: +1 production-intent row (1339 -> 1340),
    # catalog.git_worktree_cleanup_assistant for cmd.git.worktree.cleanup_assistant.
    require(len(read("Wiring_Matrix.production.json")["entries"]) == 1340, "QA2/DL-270 plus refresh plus DL-333 less DL-335 plus DL-471 plus DL-475 plus C-FIX79 (DL-2602) plus TS-Q6 plus DL-2612 production wiring union differs")
    actor = read("glyph_catalog.json")["qa2_actor_presentation"]
    require(actor["you"]["silhouette"] == "person_alone" and not actor["you"]["marionette_cross"]
            and not actor["you"]["puppet_strings"] and actor["wand"]["glyph_id"] == "wand",
            "You/wand catalog drifted")

    command = ["node", str(ROOT / "scripts/pm7-qa2-source-probe.cjs")]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=30)
    try:
        source = json.loads(result.stdout)
    except json.JSONDecodeError:
        source = {"status": "fail", "counts": {}, "failures": [result.stderr.strip() or result.stdout.strip()]}
    failures.extend("source helper: " + item for item in source["failures"])
    require(result.returncode == 0, "Isolated source probe exited " + str(result.returncode))
    final_command = ["node", str(ROOT / "scripts/pm7-final-review-source-probe.cjs")]
    final_result = subprocess.run(final_command, cwd=ROOT, capture_output=True, text=True, timeout=30)
    try:
        final_source = json.loads(final_result.stdout)
    except json.JSONDecodeError:
        final_source = {"status": "fail", "counts": {},
                        "failures": [final_result.stderr.strip() or final_result.stdout.strip()]}
    failures.extend("final source helper: " + item for item in final_source["failures"])
    require(final_result.returncode == 0, "Final isolated source probe exited " + str(final_result.returncode))
    return {"check": "pm7-qa2-alignment", "status": "fail" if failures else "pass",
            "claim_boundary": "static_contracts_and_isolated_source_helpers_only_no_native_or_rendering_proof",
            "counts": {"restore_cases": len(fixtures["restore_cases"]),
                       "source": source["counts"], "final_source": final_source["counts"]},
            "source_probe_sha256": hashlib.sha256((ROOT / "scripts/pm7-qa2-source-probe.cjs").read_bytes()).hexdigest(),
            "failures": failures}


if __name__ == "__main__":
    report = check()
    print(json.dumps(report, indent=2))
    sys.exit(bool(report["failures"]))
