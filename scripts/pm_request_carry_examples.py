#!/usr/bin/env python3
from __future__ import annotations

import copy
from typing import Any

from pm_request_carry_check import LONGEST_PACKET, Record, request_carry_check, sha256_text

FIRST_PARAGRAPH = (
    "Members can change their phone number on their page. A phone is optional, and an empty box removes the number."
)
SECOND_PARAGRAPH = (
    "We call a member without a phone a quiet member. The desk imports members from a file every Monday, and one bad row stops the whole file."
)
THIRD_PARAGRAPH = "Text messages would be nice next year."
PAGE_SECTION = (
    'PU-1. The page /me has one box labelled "Phone" and one button labelled "Save". After a save the page says "Saved". '
    'The form sends the box as "phone_number". The command member find --phone prints the members with that number.'
)
IMPORT_SECTION = 'PU-2. The desk opens /import, chooses a file and presses "Import". The page then says how many members were added.'
PHONE_DECISION = "DEC-1. The phone is kept exactly as it was typed."
PACKAGES_RULE = "DEC-2. The site uses no package from outside."
PAGE_CHANGE = 'Change to PU-1, made on the second day. The word "Saved" goes away after five seconds.'
QUESTION = "Must a member have a phone number to save the page?"
ANSWER = "No."
JOURNEY = (
    "Action: on /import choose a file with one member without a phone and press Import; sign in as that member, on /me type 5550100 into Phone and press Save. "
    "Result: the page says Saved; a broken build leaves the member quiet. Second look: member find --phone 5550100 prints that member in a fresh session. "
    "Still works: the members imported before keep their numbers."
)

SOURCES = {
    "MSG-1": "\n\n".join([FIRST_PARAGRAPH, SECOND_PARAGRAPH, THIRD_PARAGRAPH]),
    "ASKED-1": QUESTION,
    "ANSWER-1": ANSWER,
    "PLAN-members": "\n\n".join([PAGE_SECTION, IMPORT_SECTION, PHONE_DECISION, PACKAGES_RULE, PAGE_CHANGE]),
}


def place_of(source_ref: str, text: str) -> Record:
    start = SOURCES[source_ref].index(text)
    return {"source_ref": source_ref, "start_offset": start, "end_offset": start + len(text), "text_sha256": sha256_text(text)}


def sentence(sentence_id: str, text: str, source_ref: str = "MSG-1", **account: Any) -> Record:
    return {"sentence_id": sentence_id, "place": place_of(source_ref, text), **account}


NEXT_YEAR = "a wish for next year, kept in the plan's list of later wishes"

NO_FEATURE_FOLDER: Record = {"kind": "not_applicable", "decision_ref": "DEC-layout"}
HEAVIER_TESTS = ["HT-1"]
BUILD_RULES: Record = {"feature_folder": NO_FEATURE_FOLDER, "feature_map_entry_ref": "MAP-phone", "heavier_testing_refs": HEAVIER_TESTS}

EXAMPLE_PACK: Record = {
    "sources": SOURCES,
    "sentences": [
        sentence("S1", "Members can change their phone number on their page.", requirement_refs=["REQ-1"]),
        sentence("S2", "A phone is optional, and an empty box removes the number.", requirement_refs=["REQ-1"]),
        sentence("S3", "We call a member without a phone a quiet member.", defines="quiet member"),
        sentence(
            "S4",
            "The desk imports members from a file every Monday, and one bad row stops the whole file.",
            requirement_refs=["REQ-2"],
        ),
        sentence("S5", THIRD_PARAGRAPH, binds_nothing_because=NEXT_YEAR),
        sentence("S6", ANSWER, "ANSWER-1", requirement_refs=["REQ-1"]),
    ],
    "questions": {"ANSWER-1": place_of("ASKED-1", QUESTION)},
    "amendments": {"PU-1": [place_of("PLAN-members", PAGE_CHANGE)]},
    "journeys": {"J-1": ["PU-1", "PU-2"]},
    "plan_units": [
        {
            "plan_unit_id": "PU-1",
            "section": place_of("PLAN-members", PAGE_SECTION),
            "requirement_refs": ["REQ-1"],
            "acceptance_item_refs": ["AI-1", "AI-2"],
            "must_call": [],
            "build_rules": BUILD_RULES,
        },
        {
            "plan_unit_id": "PU-2",
            "section": place_of("PLAN-members", IMPORT_SECTION),
            "requirement_refs": ["REQ-2"],
            "acceptance_item_refs": ["AI-3", "J-1"],
            "must_call": [
                {"name": "readRows", "file": "src/rows.ts", "made_by_plan_unit_id": None},
                {"name": "saveMember", "file": "src/member-store.ts", "made_by_plan_unit_id": "PU-1"},
            ],
            "build_rules": BUILD_RULES,
        },
    ],
    "acceptance_items": {
        "AI-1": "Action: on /me type 5550100 into Phone and press Save. Result: the page says Saved; a broken build keeps the old number. "
        "Second look: member find --phone 5550100 prints the member. Still works: the name stays as it was.",
        "AI-2": "Action: on /me empty Phone and press Save. Result: the page says Saved; a broken build refuses the empty box. "
        "Second look: sign in again, Phone is empty and the member is a quiet member. Still works: the name stays as it was.",
        "AI-3": "Action: on /import choose a file of three members, one without a phone, and press Import. Result: the page says 3 members added; "
        "a broken build adds two. Second look: the member without a phone is a quiet member in a fresh session. "
        "Still works: a file with one bad row adds nobody.",
        "J-1": JOURNEY,
    },
    "decisions": [
        {"decision_ref": "DEC-1", "place": place_of("PLAN-members", PHONE_DECISION), "names": ["PU-1", "REQ-2"]},
        {"decision_ref": "DEC-2", "place": place_of("PLAN-members", PACKAGES_RULE), "names": []},
    ],
    "inputs": [
        {"plan_unit_id": "PU-1", "way_in": "form on /me", "input": "Phone", "empty": "removes the number", "missing": "leaves the number as it is"},
        {"plan_unit_id": "PU-1", "way_in": "command member find", "input": "--phone", "missing": "prints every member", "repeated": "the command stops"},
        {
            "plan_unit_id": "PU-2",
            "way_in": "file on /import",
            "input": "phone column",
            "empty": "adds a quiet member",
            "missing": "the file is refused",
            "repeated": "the file is refused",
        },
    ],
    "exclusions": [{"what_ref": "S5", "because": NEXT_YEAR, "names": []}],
    "has_test_layout": True,
    "project_files": {
        "src/rows.ts": "export function readRows(file: File) { return [] }",
        "src/session.ts": "export function signedInMember() { return null }",
    },
}

PHONE_SHAPE: Record = {
    "agreement_id": "AG-1",
    "kind": "data_shape",
    "value": "saveMember({ name: string, phone: string | null }): Promise<void>",
    "owner_request_id": "WR-1",
    "used_by_request_ids": ["WR-2"],
    "filled": {"by": "writer", "why": "The plan names saveMember and its file and leaves its argument open."},
}

SAVED_ELEMENT: Record = {
    "agreement_id": "AG-2",
    "kind": "name",
    "value": "#saved is the element that says Saved",
    "owner_request_id": "WR-1",
    "used_by_request_ids": [],
    "filled": {"by": "writer", "why": "The plan gives the word and no id for its element."},
}


def example_request(
    request_id: str, plan_unit_id: str, item_refs: list[str], reads: list[str], writes: list[str], own_test: str, after: list[str]
) -> Record:
    return {
        "request_id": request_id,
        "source_plan_unit_ids": [plan_unit_id],
        "source_acceptance_unit_ids": item_refs,
        "objective": f"Build {plan_unit_id}.",
        "implementation_surfaces": writes,
        "read_set": reads,
        "write_set_candidates": [*writes, own_test],
        "acceptance_criteria": [EXAMPLE_PACK["acceptance_items"][ref] for ref in item_refs],
        "validator_candidates": [f"check {ref}" for ref in item_refs],
        "dependency_refs": after,
        "work_type": "frontend",
        "gui_related": True,
        "frontend_related": True,
        "effort_class": "small",
        "reasoning_tier": "standard",
        "context_size": "small",
        "validation_cost": "low",
        "risk_class": "low",
        "authority_risk": "low",
        "user_visible_risk": "medium",
        "capability_lane": "worker",
        "test_binding": {
            "required_capability_refs": ["browser"],
            "required_harnesses": ["tests/driver.mjs"],
            "generated_test_ids": [f"check-{ref}" for ref in item_refs],
            "reused_test_ids": [],
            "completion_commands": [f"npm run check -- {ref}" for ref in item_refs],
            "browser_session_required": True,
            "emulator_required": False,
            "visual_evidence_required": False,
            "expected_artifacts": [],
            "flake_policy": "no_flake_allowed",
            "test_gap_policy": "block_completion",
            "manual_only_acceptance_not_allowed": True,
        },
        "model_routing": {
            "source_plan_unit_ids": [plan_unit_id],
            "requested_lane": "worker",
            "requested_model_profile": "default_model",
            "effective_model_profile": "default_model",
            "fallback_used": False,
            "capability_checks": [],
        },
        "ordering": {
            "build_phase": "features",
            "dependency_type": "hard",
            "depends_on": after,
            "unblocks": [],
            "parallel_group_id": None,
            "scheduler_lane": "parallel",
            "ordering_reason": "The import calls the store that the page creates.",
            "manual_priority": 0,
            "required_before_start": after,
            "required_after_start": [],
            "required_before_completion": [],
            "required_after_completion": [],
        },
        "authority": {
            "authority_level": "executor_owned",
            "mutation_policy": "mutation_after_executor_intake",
            "escalation_required": False,
            "owner_refs": [plan_unit_id],
        },
        "status": "intake_pending",
        "capability_requirements": [],
        "feature_folder": copy.deepcopy(NO_FEATURE_FOLDER),
        "unit_stage_card": {
            "worknode_ref": request_id,
            "plan_snapshot_ref": "PACK-1",
            "feature_ref": "FEAT-phone",
            "feature_map_entry_ref": "MAP-phone",
            "document_rule_ref": "PWIZ-121",
            "driver": {"kind": "proven", "command": "npm run driver", "proof_ref": "PROOF-1"},
            "comment_rule": {"mode": "default", "decision_ref": "PWIZ-121"},
            "document_refs": [],
            "silencing_switch_refs": [],
            "heavier_testing_refs": list(HEAVIER_TESTS),
            "rule_fixture_refs": [],
        },
    }


STATED_PHONE_SEARCH: Record = {
    "way_in": "command member find",
    "input": "--phone",
    "empty": "prints every quiet member",
    "missing": "prints every member",
    "repeated": "the command stops",
    "filled": {"by": "writer", "why": "The plan does not say what a search for an empty number finds."},
}


JOURNEY_ELSEWHERE: Record = {"what_ref": "J-1", "built_by_request_id": "WR-2", "because": "It runs once both parts are built."}


BOTH_DECISIONS: list[Record] = [
    {"decision_ref": "DEC-1", "place": place_of("PLAN-members", PHONE_DECISION)},
    {"decision_ref": "DEC-2", "place": place_of("PLAN-members", PACKAGES_RULE)},
]


def example_requests() -> list[Record]:
    page = example_request(
        "WR-1", "PU-1", ["AI-1", "AI-2"], ["src/session.ts"], ["src/member-page.ts", "src/member-store.ts"], "tests/member-page.test.ts", []
    )
    page["carried"] = {
        "passages": [
            {
                "passage_id": "P1",
                "kind": "user_words",
                "place": place_of("MSG-1", FIRST_PARAGRAPH),
                "sentences": [{"sentence_id": "S1", "built_here": ["AI-1"]}, {"sentence_id": "S2", "built_here": ["AI-2"]}],
            },
            {"passage_id": "P2", "kind": "plan_unit_section", "place": place_of("PLAN-members", PAGE_SECTION)},
            {"passage_id": "P3", "kind": "question", "place": place_of("ASKED-1", QUESTION)},
            {
                "passage_id": "P4",
                "kind": "user_words",
                "place": place_of("ANSWER-1", ANSWER),
                "sentences": [{"sentence_id": "S6", "built_here": ["AI-2"]}],
            },
            {"passage_id": "P5", "kind": "amendment", "place": place_of("PLAN-members", PAGE_CHANGE)},
        ],
        "terms": [{"term": "quiet member", "place": place_of("MSG-1", "We call a member without a phone a quiet member.")}],
        "decisions": copy.deepcopy(BOTH_DECISIONS),
        "input_meanings": [
            {
                "way_in": "form on /me",
                "input": "Phone",
                "empty": "removes the number",
                "missing": "leaves the number as it is",
                "repeated": "the last value counts",
                "filled": {"by": "writer", "why": "The plan does not say what two Phone values in one form mean."},
            },
            copy.deepcopy(STATED_PHONE_SEARCH),
        ],
        "must_call": [],
        "agreements": [copy.deepcopy(PHONE_SHAPE), copy.deepcopy(SAVED_ELEMENT)],
        "own_tests": [{"path": "tests/member-page.test.ts", "filled": {"by": "program", "from": "test_repository_discovery"}}],
        "check_looks_for": [
            {"acceptance_item_ref": "AI-1", "looks_for": ["/me", "phone_number", "Save", "Saved", "#saved", "member find --phone"]},
            {"acceptance_item_ref": "AI-2", "looks_for": ["/me", "Phone", "Save", "Saved"]},
        ],
        "done_when": [
            {
                "condition_id": "DW-1",
                "shows_agreement_id": "AG-1",
                "command": "npm run check -- member-store",
                "expected_result": "saveMember with phone null leaves a quiet member in the store",
                "filled": {"by": "writer", "why": "WR-2 calls saveMember and no item of WR-1 names it."},
            }
        ],
        "not_built_here": [{"what_ref": "S5", "built_by_request_id": None, "because": NEXT_YEAR}, copy.deepcopy(JOURNEY_ELSEWHERE)],
    }
    desk = example_request(
        "WR-2", "PU-2", ["AI-3", "J-1"], ["src/rows.ts", "src/member-store.ts"], ["src/import-page.ts"], "tests/import-page.test.ts", ["WR-1"]
    )
    desk["carried"] = {
        "passages": [
            {
                "passage_id": "P1",
                "kind": "user_words",
                "place": place_of("MSG-1", SECOND_PARAGRAPH),
                "sentences": [
                    {"sentence_id": "S3", "defines": "quiet member"},
                    {"sentence_id": "S4", "built_here": ["AI-3"]},
                ],
            },
            {"passage_id": "P2", "kind": "plan_unit_section", "place": place_of("PLAN-members", IMPORT_SECTION)},
        ],
        "terms": [{"term": "quiet member", "place": place_of("MSG-1", "We call a member without a phone a quiet member.")}],
        "decisions": copy.deepcopy(BOTH_DECISIONS),
        "input_meanings": [
            {
                "way_in": "file on /import",
                "input": "phone column",
                "empty": "adds a quiet member",
                "missing": "the file is refused",
                "repeated": "the file is refused",
                "filled": {"by": "program", "from": "PLAN-members#PU-2"},
            }
        ],
        "must_call": [
            {
                "name": "readRows",
                "file": "src/rows.ts",
                "made_by_request_id": None,
                "handles": "Reads a file into rows. The caller checks each value.",
                "filled": {"by": "writer", "why": "Read from src/rows.ts; the plan names the function only."},
            },
            {
                "name": "saveMember",
                "file": "src/member-store.ts",
                "made_by_request_id": "WR-1",
                "handles": "Stores one member. The caller passes null for no phone.",
                "filled": {"by": "writer", "why": "Follows AG-1; the plan names the function only."},
            },
        ],
        "agreements": [copy.deepcopy(PHONE_SHAPE)],
        "own_tests": [{"path": "tests/import-page.test.ts", "filled": {"by": "program", "from": "test_repository_discovery"}}],
        "check_looks_for": [
            {"acceptance_item_ref": "AI-3", "looks_for": ["/import", "Import", "3 members added"]},
            {"acceptance_item_ref": "J-1", "looks_for": ["/import", "/me", "Saved", "member find --phone 5550100"]},
        ],
        "done_when": [],
        "not_built_here": [{"what_ref": "S5", "built_by_request_id": None, "because": NEXT_YEAR}],
    }
    return [page, desk]


Change = tuple[int, tuple[Any, ...], Any]

NOT_TOLD = "function_to_make_not_named: saveMember in src/member-store.ts for WR-2"
ANSWER_FIRST = "The page says Saved only after the store has answered."

BROKEN_COPIES: list[tuple[str, list[Change], dict[str, list[str]]]] = [
    ("carried_text_changed", [(0, ("passages", 0, "place", "text_sha256"), sha256_text("retold"))], {"WR-1": ["changed_text: MSG-1"]}),
    (
        "plan_unit_section_left_out",
        [(0, ("passages", 1), None)],
        {
            "WR-1": ["text_not_carried: PU-1", "hole_looked_for_not_in_packet: phone_number"],
            "workgraph": ["name_in_no_packet: phone_number"],
        },
    ),
    (
        "section_cut_to_the_obligation",
        [(0, ("passages", 1, "place"), place_of("PLAN-members", 'After a save the page says "Saved".'))],
        {
            "WR-1": ["text_not_carried: PU-1", "hole_looked_for_not_in_packet: phone_number"],
            "workgraph": ["name_in_no_packet: phone_number"],
        },
    ),
    (
        "paragraph_cut_to_the_obligation",
        [(1, ("passages", 0, "place"), EXAMPLE_PACK["sentences"][3]["place"]), (1, ("passages", 0, "sentences", 0), None)],
        {"WR-2": ["passage_cut_short: P1"]},
    ),
    ("sentence_left_out", [(0, ("passages", 0, "sentences", 1), None)], {"WR-1": ["sentence_without_account: S2"], "workgraph": ["sentence_built_nowhere: S2"]}),
    (
        "sentence_waved_away",
        [(1, ("passages", 0, "sentences", 1), {"sentence_id": "S4", "binds_nothing_because": "background"})],
        {"WR-2": ["account_differs_from_plan: S4"], "workgraph": ["sentence_built_nowhere: S4"]},
    ),
    (
        "sentence_ends_in_an_item_of_another_wish",
        [(1, ("passages", 0, "sentences", 1, "built_here"), ["AI-1"])],
        {"WR-2": ["account_names_nothing: S4"]},
    ),
    (
        "item_dropped",
        [(0, ("source_acceptance_unit_ids",), ["AI-1"]), (0, ("acceptance_criteria", 1), None)],
        {"WR-1": ["account_names_nothing: S2", "account_names_nothing: S6", "item_not_named: AI-2"], "workgraph": ["item_held_0_times: AI-2"]},
    ),
    ("folder_named_as_file", [(1, ("write_set_candidates",), ["src", "tests/import-page.test.ts"])], {"WR-2": ["folder_instead_of_file: src"]}),
    (
        "item_held_twice",
        [(1, ("source_acceptance_unit_ids",), ["AI-3", "J-1", "AI-1"]), (1, ("acceptance_criteria", 2), EXAMPLE_PACK["acceptance_items"]["AI-1"])],
        {"WR-2": ["item_without_its_plan_unit: AI-1", "check_looks_for_missing: AI-1"], "workgraph": ["item_held_2_times: AI-1"]},
    ),
    ("term_not_defined", [(1, ("terms",), [])], {"WR-2": ["term_without_definition: quiet member"]}),
    (
        "term_with_the_words_of_another_sentence",
        [(1, ("terms", 0, "place"), place_of("MSG-1", THIRD_PARAGRAPH))],
        {"WR-2": ["term_without_definition: quiet member"]},
    ),
    (
        "acceptance_item_retold",
        [(1, ("acceptance_criteria", 0), "The desk can import members from a file.")],
        {"WR-2": ["item_retold: AI-3", "criterion_of_no_item: The desk can import members from a file."]},
    ),
    ("exclusion_left_out", [(0, ("not_built_here", 0), None)], {"WR-1": ["exclusion_left_out: S5"]}),
    ("later_amendment_left_out", [(0, ("passages", 4), None)], {"WR-1": ["text_not_carried: amendment of PU-1"]}),
    ("answer_without_its_question", [(0, ("passages", 2), None)], {"WR-1": ["text_not_carried: question of ANSWER-1"]}),
    ("journey_across_this_part_not_named", [(0, ("not_built_here", 1), None)], {"WR-1": ["item_not_named: J-1"]}),
    (
        "journey_held_before_its_last_part_is_built",
        [
            (0, ("source_acceptance_unit_ids",), ["AI-1", "AI-2", "J-1"]),
            (0, ("acceptance_criteria", 2), JOURNEY),
            (0, ("check_looks_for", 2), {"acceptance_item_ref": "J-1", "looks_for": ["/import", "Saved"]}),
            (0, ("not_built_here", 1), None),
            (1, ("source_acceptance_unit_ids",), ["AI-3"]),
            (1, ("acceptance_criteria", 1), None),
            (1, ("check_looks_for", 1), None),
            (1, ("not_built_here", 1), {**JOURNEY_ELSEWHERE, "built_by_request_id": "WR-1"}),
        ],
        {"workgraph": ["journey_not_held_by_the_last: J-1 in WR-1"]},
    ),
    (
        "called_file_not_among_those_to_read",
        [(1, ("read_set",), ["src/member-store.ts"])],
        {"WR-2": ["file_to_read_left_out: src/rows.ts"]},
    ),
    ("file_to_read_that_nobody_makes", [(0, ("read_set",), ["src/sessions.ts"])], {"WR-1": ["file_to_read_not_found: src/sessions.ts"]}),
    (
        "writer_picks_a_test_file_the_project_settles",
        [(0, ("own_tests", 0, "filled"), {"by": "writer", "why": "It is closer to the page."})],
        {"WR-1": ["answer_without_hole: tests/member-page.test.ts"]},
    ),
    ("decision_left_out", [(1, ("decisions", 0), None)], {"WR-2": ["decision_not_carried: DEC-1"]}),
    ("rule_for_the_whole_product_left_out", [(1, ("decisions", 1), None)], {"WR-2": ["decision_not_carried: DEC-2"]}),
    (
        "decision_with_the_words_of_another_text",
        [(1, ("decisions", 0, "place"), place_of("PLAN-members", IMPORT_SECTION))],
        {"WR-2": ["decision_not_carried: DEC-1", "decision_of_another_request: DEC-1"]},
    ),
    ("empty_search_unstated", [(0, ("input_meanings", 1, "empty"), "")], {"WR-1": ["hole_input_without_meaning: command member find / --phone"]}),
    (
        "one_input_with_two_meanings",
        [
            (
                0,
                ("input_meanings", 2),
                {
                    "way_in": "form on /me",
                    "input": "Phone",
                    "empty": "removes the number",
                    "missing": "removes the number",
                    "repeated": "the last value counts",
                    "filled": {"by": "writer", "why": "A form without the box has no number."},
                },
            )
        ],
        {"WR-1": ["stated_twice: input_meanings form on /me / Phone"]},
    ),
    (
        "input_nobody_asked_about",
        [
            (
                1,
                ("input_meanings", 1),
                {**STATED_PHONE_SEARCH, "filled": {"by": "writer", "why": "The import could be started from a search."}},
            )
        ],
        {"WR-2": ["answer_without_hole: command member find / --phone"]},
    ),
    (
        "sentence_given_to_a_request_that_does_not_build_it",
        [(0, ("passages", 0, "sentences", 1), {"sentence_id": "S2", "built_by_request_ids": ["WR-2"]})],
        {"WR-1": ["account_names_nothing: S2"], "workgraph": ["sentence_built_nowhere: S2"]},
    ),
    (
        "item_said_to_be_held_elsewhere",
        [
            (0, ("source_acceptance_unit_ids",), ["AI-1"]),
            (0, ("acceptance_criteria", 1), None),
            (0, ("passages", 0, "sentences", 1), {"sentence_id": "S2", "built_here": ["AI-1"]}),
            (0, ("passages", 3, "sentences", 0), {"sentence_id": "S6", "built_here": ["AI-1"]}),
            (0, ("not_built_here", 2), {"what_ref": "AI-2", "built_by_request_id": "WR-2", "because": "It belongs to the import."}),
        ],
        {"WR-1": ["item_not_where_said: AI-2 in WR-2"], "workgraph": ["item_held_0_times: AI-2"]},
    ),
    ("heavier_test_left_out", [(1, ("unit_stage_card", "heavier_testing_refs"), [])], {"WR-2": ["build_rule_not_carried: heavier_testing_refs of PU-2"]}),
    (
        "feature_folder_differs_from_the_plan",
        [(0, ("feature_folder", "decision_ref"), "DEC-other")],
        {"WR-1": ["build_rule_not_carried: feature_folder of PU-1"]},
    ),
    ("card_with_a_second_id", [(0, ("unit_stage_card", "worknode_ref"), "WN-7")], {"WR-1": ["stated_twice: request_id and WN-7"]}),
    ("no_file_for_own_tests", [(0, ("own_tests",), [])], {"WR-1": ["hole_no_file_for_own_tests"]}),
    (
        "own_test_not_among_the_files",
        [(0, ("write_set_candidates",), ["src/member-page.ts", "src/member-store.ts"])],
        {"WR-1": ["own_test_outside_files: tests/member-page.test.ts"]},
    ),
    ("empty_value_unstated", [(1, ("input_meanings", 0, "empty"), "")], {"WR-2": ["hole_input_without_meaning: file on /import / phone column"]}),
    ("empty_value_contradicts_plan", [(1, ("input_meanings", 0, "empty"), "the row is refused")], {"WR-2": ["meaning_differs_from_plan: file on /import / phone column"]}),
    (
        "writer_answers_a_settled_question",
        [(1, ("input_meanings", 0, "filled"), {"by": "writer", "why": "It seemed safer."})],
        {"WR-2": ["answer_without_hole: file on /import / phone column"]},
    ),
    (
        "called_function_misnamed",
        [(1, ("must_call", 0, "name"), "readRow")],
        {"WR-2": ["must_call_not_carried: readRows", "answer_without_hole: readRow", "must_call_not_found: readRow"]},
    ),
    (
        "called_function_not_made_yet",
        [(1, ("ordering", "depends_on"), [])],
        {
            "WR-2": ["file_to_read_not_found: src/member-store.ts", "must_call_not_found: saveMember"],
            "workgraph": ["journey_not_held_by_the_last: J-1 in WR-2"],
        },
    ),
    (
        "called_function_nobody_planned",
        [
            (
                1,
                ("must_call", 2),
                {
                    "name": "File",
                    "file": "src/rows.ts",
                    "made_by_request_id": None,
                    "handles": "The chosen file.",
                    "filled": {"by": "writer", "why": "It looked useful."},
                },
            )
        ],
        {"WR-2": ["answer_without_hole: File"]},
    ),
    ("called_function_undescribed", [(1, ("must_call", 0, "handles"), "")], {"WR-2": ["hole_must_call_without_handling: readRows"]}),
    ("neighbours_disagree", [(1, ("agreements", 0, "value"), "saveMember(name: string, phone: string): Promise<void>")], {"WR-1": ["agreement_differs: AG-1 with WR-2"], "WR-2": ["agreement_differs: AG-1 with WR-1"]}),
    ("neighbours_silent", [(0, ("agreements", 0), None), (1, ("agreements",), []), (0, ("done_when",), [])], {"WR-1": [NOT_TOLD, "hole_sharing_without_agreement: WR-2"], "WR-2": ["hole_sharing_without_agreement: WR-1"]}),
    (
        "function_to_make_never_named",
        [
            (0, ("agreements", 0, "value"), ANSWER_FIRST),
            (1, ("agreements", 0, "value"), ANSWER_FIRST),
            (0, ("done_when", 0, "expected_result"), "a quiet member is in the store"),
        ],
        {"WR-1": [NOT_TOLD]},
    ),
    ("made_for_others_unshown", [(0, ("done_when",), [])], {"WR-1": ["hole_made_for_others_unshown: AG-1"]}),
    (
        "done_condition_for_nothing_agreed",
        [(0, ("done_when", 1), {**example_requests()[0]["carried"]["done_when"][0], "condition_id": "DW-2", "shows_agreement_id": "AG-9"})],
        {"WR-1": ["answer_without_hole: DW-2"]},
    ),
    ("check_that_lists_nothing", [(0, ("check_looks_for", 1), None)], {"WR-1": ["check_looks_for_missing: AI-2"]}),
    (
        "same_file_side_by_side",
        [
            (1, ("ordering", "depends_on"), []),
            (1, ("must_call", 1, "made_by_request_id"), "WR-1"),
            (1, ("write_set_candidates",), ["src/import-page.ts", "src/member-store.ts", "tests/import-page.test.ts"]),
        ],
        {
            "WR-2": ["file_to_read_not_found: src/member-store.ts", "must_call_not_found: saveMember"],
            "workgraph": ["journey_not_held_by_the_last: J-1 in WR-2", "file_changed_side_by_side: src/member-store.ts"],
        },
    ),
    ("check_looks_for_a_secret_name", [(0, ("agreements", 1), None)], {"WR-1": ["hole_looked_for_not_in_packet: #saved"]}),
    (
        "name_agreed_that_no_check_looks_for",
        [(0, ("agreements", 1, "value"), "#hint is the element that says Saved")],
        {"WR-1": ["answer_without_hole: AG-2", "hole_looked_for_not_in_packet: #saved"]},
    ),
    ("packet_too_long", [(1, ("must_call", 0, "handles"), "x" * LONGEST_PACKET)], {"WR-2": [f"packet_too_long: more than {LONGEST_PACKET} characters"]}),
    ("check_looks_for_half_a_label", [(0, ("check_looks_for", 1, "looks_for", 1), "Phon")], {"WR-1": ["hole_looked_for_not_in_packet: Phon"]}),
]


SHARED_ELEMENT: Record = {**SAVED_ELEMENT, "used_by_request_ids": ["WR-2"]}

SOUND_COPIES: list[tuple[str, list[Change]]] = [
    ("shared_name_shown_by_a_check", [(0, ("agreements", 1), SHARED_ELEMENT), (1, ("agreements", 1), SHARED_ELEMENT)]),
]


def phone_contract(**changes: Any) -> tuple[tuple[Any, ...], Any]:
    unit = {
        "plan_unit_id": "PU-3",
        "section": place_of("PLAN-members", PHONE_DECISION),
        "requirement_refs": ["REQ-1", "REQ-2"],
        "acceptance_item_refs": [],
        "must_call": [],
    }
    return ("plan_units", 2), {**unit, **changes}


PlanChange = tuple[tuple[Any, ...], Any]

CONTRACT_IN_PLACE_OF_THE_DECISION: PlanChange = (("decisions", 0), None)
SEARCH_BELONGS_TO_THE_CONTRACT: PlanChange = (("inputs", 1, "plan_unit_id"), "PU-3")

CHANGED_PLANS: list[tuple[str, list[PlanChange], list[Change], dict[str, list[str]]]] = [
    ("plan_unit_is_silent_on_calls", [(("plan_units", 0, "must_call"), None)], [], {"workgraph": ["plan_unit_without_must_call: PU-1"]}),
    (
        "plan_unit_names_no_requirement",
        [(("plan_units", 1, "requirement_refs"), [])],
        [],
        {
            "WR-2": ["decision_of_another_request: DEC-1", "account_names_nothing: S4"],
            "workgraph": ["plan_unit_without_requirement_refs: PU-2"],
        },
    ),
    (
        "two_plan_units_hold_one_item",
        [(("plan_units", 0, "acceptance_item_refs"), ["AI-1", "AI-2", "AI-3"])],
        [],
        {"WR-1": ["item_not_named: AI-3"], "workgraph": ["item_in_2_plan_units: AI-3"]},
    ),
    ("contract_without_items_carried", [CONTRACT_IN_PLACE_OF_THE_DECISION, phone_contract()], [], {}),
    ("decision_that_names_another_unit_only", [(("decisions", 0, "names"), ["REQ-2"])], [], {"WR-1": ["decision_of_another_request: DEC-1"]}),
    ("exclusion_that_names_another_unit", [(("exclusions", 0, "names"), ["REQ-2"])], [(0, ("not_built_here", 0), None)], {}),
    ("exclusion_that_names_this_unit", [(("exclusions", 0, "names"), ["REQ-1"])], [(0, ("not_built_here", 0), None)], {"WR-1": ["exclusion_left_out: S5"]}),
    ("contract_without_items_left_out", [CONTRACT_IN_PLACE_OF_THE_DECISION, phone_contract()], [(1, ("decisions", 0), None)], {"WR-2": ["decision_not_carried: PU-3"]}),
    ("contract_that_no_item_shows", [phone_contract(requirement_refs=["REQ-9"])], [], {"workgraph": ["plan_unit_shown_by_no_item: PU-3"]}),
    (
        "call_a_contract_asks_for_left_out",
        [phone_contract(must_call=[{"name": "readRows", "file": "src/rows.ts", "made_by_plan_unit_id": None}])],
        [],
        {"WR-1": ["must_call_not_carried: readRows"]},
    ),
    (
        "input_of_a_contract_unstated",
        [phone_contract(), SEARCH_BELONGS_TO_THE_CONTRACT],
        [],
        {"WR-2": ["hole_input_without_meaning: command member find / --phone"]},
    ),
    (
        "one_input_with_two_meanings_in_two_requests",
        [phone_contract(), SEARCH_BELONGS_TO_THE_CONTRACT],
        [(1, ("input_meanings", 1), {**STATED_PHONE_SEARCH, "empty": "the command stops"})],
        {"workgraph": ["meaning_differs_between_requests: command member find / --phone"]},
    ),
]

BEFORE_THE_CHECKS: list[Change] = [(0, ("agreements", 1), None), (0, ("check_looks_for",), []), (1, ("check_looks_for",), [])]


def set_at(target: Any, path: tuple[Any, ...], value: Any) -> None:
    for key in path[:-1]:
        target = target[key]
    if value is None:
        del target[path[-1]]
    elif isinstance(target, list) and path[-1] == len(target):
        target.append(value)
    else:
        target[path[-1]] = value


def with_changes(requests: list[Record], changes: list[Change]) -> list[Record]:
    changed = copy.deepcopy(requests)
    for index, path, value in changes:
        set_at(changed[index] if path[0] in changed[index] else changed[index]["carried"], path, value)
    return changed


def changed_plan(changes: list[PlanChange]) -> Record:
    pack = copy.deepcopy(EXAMPLE_PACK)
    for path, value in changes:
        set_at(pack, path, value)
    return pack


def example_failures() -> list[Record]:
    failures: list[Record] = []
    clean = request_carry_check(EXAMPLE_PACK, example_requests())
    if clean:
        failures.append({"error": "valid_example_refused", "findings": clean})
    cases = [(case_id, EXAMPLE_PACK, with_changes(example_requests(), changes), expected) for case_id, changes, expected in BROKEN_COPIES]
    cases += [(case_id, EXAMPLE_PACK, with_changes(example_requests(), changes), {}) for case_id, changes in SOUND_COPIES]
    cases += [
        (case_id, changed_plan(plan_changes), with_changes(example_requests(), changes), expected)
        for case_id, plan_changes, changes, expected in CHANGED_PLANS
    ]
    for case_id, pack, requests, expected in cases:
        found = request_carry_check(pack, requests)
        if found != expected:
            failures.append({"error": "example_findings_differ", "case": case_id, "expected": expected, "found": found})
    unchecked = with_changes(example_requests(), BEFORE_THE_CHECKS)
    for written, expected in (
        (False, {}),
        (True, {"WR-1": ["check_looks_for_missing: AI-1", "check_looks_for_missing: AI-2"], "WR-2": ["check_looks_for_missing: AI-3", "check_looks_for_missing: J-1"]}),
    ):
        found = request_carry_check(EXAMPLE_PACK, unchecked, checks_written=written)
        if found != expected:
            failures.append({"error": "example_findings_differ", "case": f"checks_written_{written}", "expected": expected, "found": found})
    return failures


if __name__ == "__main__":
    import json

    print(json.dumps(example_failures(), indent=2, ensure_ascii=False))
