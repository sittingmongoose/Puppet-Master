#!/usr/bin/env python3
from __future__ import annotations

import copy
import itertools
from typing import Any

from pm_request_carry_check import (
    LONGEST_PACKET,
    Record,
    may_be_explained,
    must_be_explained,
    names_from_a_card,
    numbered_sentences,
    overlaps,
    packet_text,
    quoted_names,
    request_carry_check,
    sha256_text,
    stands_in,
    stands_in_the_plan,
    text_at,
    titled_amendments,
)

FIRST_PARAGRAPH = (
    "Members can change their phone number on their page. A phone is optional, and an empty box removes the number."
)
SECOND_PARAGRAPH = (
    "We call a member without a phone a quiet member. The desk imports members from a file every Monday, and one bad row stops the whole file."
)
THIRD_PARAGRAPH = "Text messages would be nice next year."
PAGE_TITLE = "PU-1 - The member's own page"
PAGE_SECTION = (
    f"{PAGE_TITLE}\n\n"
    'The page /me has one box labelled "Phone" and one button labelled "Save". After a save the page says "Saved". '
    'The form sends the box as "phone_number". The command member find --phone prints the members with that number.'
)
IMPORT_STEPS = (
    "PU-2 - Members from a file\n\n"
    'The desk opens /import, chooses a file and presses "Import". The page then says how many members were added.'
)
DESK_ONLY = "Only the desk can open /import. Everybody else reads there that the desk can help."
REFUSAL_CHANGED = "Everybody else finds no /import at all."
IMPORT_SECTION = f"{IMPORT_STEPS}\n\n{DESK_ONLY}"
PHONE_DECISION = "DEC-1. The phone is kept exactly as it was typed."
PACKAGES_RULE = "DEC-2. The site uses no package from outside, and its few files lie side by side."
PAGE_CHANGE = 'Amendment to PU-1, made on the second day\n\nThe word "Saved" goes away after five seconds.'
CARD = (
    "Card 4, not asked. Should the page also keep a second phone number? "
    "One: no, the page stays as it is. Two: yes, a second box labelled Other phone. Suggested: one."
)
MONEY_RULE = "PU-4 - When a household owes too much\n\nA household that owes more than 60 pounds orders nothing more."
FRIENDLY_REFUSAL = (
    "The refusal is friendly and says that a coordinator can help. "
    "It is not shown before somebody tries, and it is never shown to staff who do not deal with money."
)
SHOWS_THE_VALUE = "DEC-4. The import page shows the value of each tool."
VALUE_MEANS = "- Value: what it would cost to buy the tool again, as entered by the tool keeper."
NO_VALUE = "A tool for which nobody has entered a value has none, which is not the same as a value of nothing."
QUIET_AT_THE_DESK = "- Quiet member: at the desk, also a member whose number no longer works."
LATER_WISH = "The page also keeps a number that starts with a plus."
TWO_WISHES = "1. The page also keeps a number that starts with a plus.\n2. It shows the number with its spaces."
LIST_IS_COMING = "Each of them writes down three things:"
THREE_THINGS = ("the day of the change", "who changed it", "the name of the file")
SAID_BEHIND_THE_LIST = "The desk also prints its list."
DEFINITION_CHANGED = "From now on a member whose number no longer works is a quiet member too."
NO_PLUS_AFTER_ALL = "No number with a plus after all."
NO_TEXT_MESSAGES = "No text messages at all, the desk calls people."
NO_IMPORT = "No import at all, the desk types each member in."
RULES_OF_THE_DESK = "The desk opens /import on every first Monday."
OWN_TITLE = "Amendment to my first message"
WITH_ITS_SPACES = "The page shows the number with its spaces."
TITLE_WITH_A_UNIT = "Amendment to PU-1"
SECOND_BOX = "Call the second box Other phone."
NEW_VALUE = "- Value: what the same tool costs new today."
VALUE_CHANGED = f"Amendment to the words of this plan\n\n{NEW_VALUE}"
VALUE_CHANGED_AGAIN = "Second amendment to the words of this plan\n\n- Value: what the tool cost when it was bought."
VOLUNTEER = "- Volunteer: somebody who stands at the counter."
VOLUNTEER_ON_THE_PAGE = "Card 5, not asked. Should the page name the volunteer of the day? One: no. Two: yes. Suggested: one."
SECOND_NUMBER_ON_THE_PAGE = 'Card 6, not asked. Should the page have a box labelled "Second number"? One: no. Two: yes. Suggested: one.'
FILES_IN_A_CARD = "Card 7, not asked. Should `src/session.ts` move into `src/member-page.ts`? One: no. Two: yes. Suggested: one."
FOLDER_IN_A_CARD = "Card 9, not asked. Should `src/import/` keep the words of the page too? One: no. Two: yes. Suggested: one."
ONE_WORD_NAMES_IN_A_CARD = (
    'Card 8, not asked. Should a row without a number say "Blank", its button "Read" and its address `/none`? One: no. Two: yes. Suggested: one.'
)
NEXT_YEAR_MEANS = "- Next year: from January on."
JANUARY_MEANS = "- January: the month in which the desk opens again."
OLD_NUMBER = "- Old number: the one before the last save."
OLD_NUMBER_OVER_TWO_LINES = "DEC-7. The import page shows the old\nnumber beside the new one."
ENTRIES_BY_DAY = "DEC-8. The import page keeps its entries for a year."
WORDS_ARE_COMING = "These words have a meaning of their own:"
ENTRY = "- Entry: one line of the chosen file."
PLUS = "- Plus: the sign before the number of a country."
WITHOUT_ITS_PLUS = "DEC-9. The import page shows each number without its plus."
KEY = "- Key: a small piece of metal for the door."
AGE = "- Age: how many years a member has been with the club."
DUTIES = "- Duties: what a helper does at the counter."
WHAT_HELPERS_DO = "- What a helper does at the counter, from the first hour to the last."
QUIET_PAGE = "- Quiet page: a page without pictures, which guests see too."
LIST_OF_THE_DESK = (
    "Amendment to PU-2, made on the fourth day\n\n"
    "- the number of new members\n- the rows without a name\n## On paper\nThe same list stands on paper."
)
PLUS_NUMBER = "A plus number starts with a plus."
NO_PLUS_NUMBER_AT_THE_DESK = "The desk never types one."
QUESTION = "Must a member have a phone number to save the page?"
ANSWER = "No."
LATER_QUESTION = "Should the page send a text message when the phone changes?"
LATER_ANSWER = "Not this year."
JOURNEY = (
    "Action: on /import choose a file with one member without a phone and press Import; sign in as that member, on /me type 5550100 into Phone and press Save. "
    "Result: the page says Saved; a broken build leaves the member quiet. Second look: member find --phone 5550100 prints that member in a fresh session. "
    "Still works: the members imported before keep their numbers."
)

SOURCES = {
    "MSG-1": "\n\n".join([FIRST_PARAGRAPH, SECOND_PARAGRAPH, THIRD_PARAGRAPH]),
    "MSG-2": LATER_WISH,
    "MSG-3": TWO_WISHES,
    "MSG-4": DEFINITION_CHANGED,
    "MSG-5": NO_PLUS_AFTER_ALL,
    "MSG-6": NO_TEXT_MESSAGES,
    "MSG-7": f"{OWN_TITLE}\n\n{WITH_ITS_SPACES}",
    "MSG-8": f"{TITLE_WITH_A_UNIT}\n\n{WITH_ITS_SPACES}",
    "MSG-10": NO_IMPORT,
    "HANDBOOK": RULES_OF_THE_DESK,
    "ASKED-1": QUESTION,
    "ANSWER-1": ANSWER,
    "ASKED-2": LATER_QUESTION,
    "ANSWER-2": LATER_ANSWER,
    "PLAN-members": "\n\n".join([PAGE_SECTION, IMPORT_SECTION, PHONE_DECISION, PACKAGES_RULE, PAGE_CHANGE]),
    "PLAN-money": f"{MONEY_RULE}\n\n{FRIENDLY_REFUSAL}",
    "PLAN-words": f"{SHOWS_THE_VALUE}\n\n{VOLUNTEER}\n{VALUE_MEANS} {NO_VALUE}\n- Offer: a tool kept for the first in line.\n{QUIET_AT_THE_DESK}\n{OLD_NUMBER}",
    "PLAN-later-words": VALUE_CHANGED,
    "PLAN-last-words": VALUE_CHANGED_AGAIN,
    "PLAN-setup": "PU-0 - The basic checks\n\nThe full run passes in a fresh copy, and each planted fault is refused.",
    "PLAN-refusal": f"Amendment to PU-2, made on the third day\n\n{REFUSAL_CHANGED}",
    "PLAN-desk-list": LIST_OF_THE_DESK,
    "PLAN-dates": f"{NEXT_YEAR_MEANS}\n{JANUARY_MEANS}",
    "PLAN-more-words": f"{AGE}\n{DUTIES}\n{QUIET_PAGE}\n{WHAT_HELPERS_DO}",
    "PLAN-day-two": f"{OLD_NUMBER_OVER_TWO_LINES}\n\n{ENTRIES_BY_DAY}\n\n{WITHOUT_ITS_PLUS}\n\n{WORDS_ARE_COMING}\n\n{ENTRY}\n\n{PLUS}\n\n{KEY}",
    "CARDS": CARD,
    "MORE-CARDS": "\n\n".join([VOLUNTEER_ON_THE_PAGE, SECOND_NUMBER_ON_THE_PAGE, FILES_IN_A_CARD, ONE_WORD_NAMES_IN_A_CARD, FOLDER_IN_A_CARD]),
}


def place_of(source_ref: str, text: str, sources: dict[str, str] = SOURCES) -> Record:
    start = sources[source_ref].index(text)
    return {"source_ref": source_ref, "start_offset": start, "end_offset": start + len(text), "text_sha256": sha256_text(text)}


def sentence(sentence_id: str, text: str, source_ref: str = "MSG-1", **account: Any) -> Record:
    return {"sentence_id": sentence_id, "place": place_of(source_ref, text), **account}


TITLE = "the title"


def plan_sentences(prefix: str, text: str, shown_by: dict[int, list[str]], source_ref: str = "PLAN-members") -> list[Record]:
    listed = numbered_sentences(prefix, place_of(source_ref, text), SOURCES)
    ties: dict[int, Record] = {1: {"binds_nothing_because": TITLE}, **{number: {"acceptance_item_refs": refs} for number, refs in shown_by.items()}}
    return [{**entry, **ties.get(number, {})} for number, entry in enumerate(listed, start=1)]


def accounts_of(sentences: list[Record]) -> list[Record]:
    title = [{"sentence_id": entry["sentence_id"], "binds_nothing_because": TITLE} for entry in sentences if "binds_nothing_because" in entry]
    shown = [{"sentence_id": entry["sentence_id"], "built_here": entry["acceptance_item_refs"]} for entry in sentences if "acceptance_item_refs" in entry]
    return title + shown


PAGE_SENTENCES = plan_sentences("PU-1", PAGE_SECTION, {2: ["AI-1"], 3: ["AI-1"], 4: ["AI-1"], 5: ["AI-1"]})
IMPORT_SENTENCES = plan_sentences("PU-2", IMPORT_SECTION, {2: ["AI-3"], 3: ["AI-3"]})
CHANGE_SENTENCES = plan_sentences("PU-1-change", PAGE_CHANGE, {})

NOT_ASKED: Record = {"decision_id": "CARD-4", "card_version": 1, "cited_plan_unit_ids": ["PU-1"], "place": place_of("CARDS", CARD)}

NEXT_YEAR = "a wish for next year, kept in the plan's list of later wishes"

HEAVIER_TESTS = ["HT-1"]
PROVEN_DRIVER: Record = {"kind": "proven", "command": "npm run driver", "proof_ref": "PROOF-1"}
MAKES_THE_DRIVER: Record = {"kind": "driver_unit", "command": "npm run driver", "proof_item_refs": ["AI-0"]}
COMMENT_RULE: Record = {"mode": "default", "decision_ref": "PWIZ-121"}


def place_without_a_layout(*paths: str) -> Record:
    return {"kind": "not_applicable", "decision_ref": "DEC-2", "paths": list(paths)}


RECIPES = {"PU-1": "FILM-1", "PU-2": "FILM-2"}


def build_rules(plan_unit_id: str, *paths: str) -> Record:
    return {
        "feature_ref": "FEAT-phone",
        "feature_folder": place_without_a_layout(*paths),
        "feature_map_entry_ref": "MAP-phone",
        "document_rule_ref": "PWIZ-121",
        "recording_recipe_ref": RECIPES.get(plan_unit_id),
        "driver": PROVEN_DRIVER,
        "comment_rule": COMMENT_RULE,
        "document_refs": [],
        "silencing_switch_refs": [],
        "heavier_testing_refs": HEAVIER_TESTS,
    }


LATER_MESSAGES = ("MSG-2", "MSG-3", "MSG-4", "ANSWER-2", "MSG-5", "MSG-6", "MSG-7", "MSG-10", "HANDBOOK")


def sources_quoted_in(value: Any) -> set[str]:
    if isinstance(value, dict):
        return {value["source_ref"]} if "source_ref" in value else set().union(*map(sources_quoted_in, value.values()))
    return set().union(*map(sources_quoted_in, value)) if isinstance(value, list) else set()


EXAMPLE_PACK: Record = {
    "plan_versions": ["PACK-1"],
    "sources": {name: SOURCES[name] for name in ("MSG-1", "ASKED-1", "ANSWER-1", "PLAN-members", "CARDS")},
    "user_sources": ["MSG-1", "ANSWER-1"],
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
        *PAGE_SENTENCES,
        *IMPORT_SENTENCES,
        *CHANGE_SENTENCES,
    ],
    "questions": {"ANSWER-1": [place_of("ASKED-1", QUESTION)]},
    "amendments": {"PU-1": [place_of("PLAN-members", PAGE_CHANGE)]},
    "journeys": {"J-1": ["PU-1", "PU-2"]},
    "context_records": [NOT_ASKED],
    "plan_units": [
        {
            "plan_unit_id": "PU-1",
            "section": place_of("PLAN-members", PAGE_SECTION),
            "requirement_refs": ["REQ-1"],
            "acceptance_item_refs": ["AI-1", "AI-2"],
            "must_call": [],
            "build_rules": build_rules("PU-1", "src/member-page.ts", "src/member-store.ts"),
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
            "build_rules": build_rules("PU-2", "src/import-page.ts"),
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

SETUP_ITEM = (
    "Action: run npm run setup in a fresh copy, then npm run check. Result: all checks pass; with one planted fault its own check fails and names the file. "
    "Second look: a second npm run setup changes no file. Still works: npm start answers as before."
)
ITEM_TEXTS = {**EXAMPLE_PACK["acceptance_items"], "AI-0": SETUP_ITEM}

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
        "acceptance_criteria": [ITEM_TEXTS[ref] for ref in item_refs],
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
        "feature_folder": place_without_a_layout(*writes),
        "unit_stage_card": {
            "worknode_ref": request_id,
            "plan_snapshot_ref": "PACK-1",
            "feature_ref": "FEAT-phone",
            "feature_map_entry_ref": "MAP-phone",
            "document_rule_ref": "PWIZ-121",
            **({"recording_recipe_ref": RECIPES[plan_unit_id]} if plan_unit_id in RECIPES else {}),
            "driver": copy.deepcopy(PROVEN_DRIVER),
            "comment_rule": copy.deepcopy(COMMENT_RULE),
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


BOTH_DECISIONS_TOGETHER = f"{PHONE_DECISION}\n\n{PACKAGES_RULE}"
BOTH_DECISIONS: list[Record] = [
    {"decision_ref": "DEC-1", "place": place_of("PLAN-members", PHONE_DECISION)},
    {"decision_ref": "DEC-2", "place": place_of("PLAN-members", PACKAGES_RULE)},
]


REFUSAL_SHOWN: Record = {
    "condition_id": "DW-1",
    "shows_sentence_ids": ["PU-2.4", "PU-2.5"],
    "command": "npm run check -- import-refused",
    "expected_result": "a member who opens /import is refused, and the page says that the desk can help",
    "filled": {"by": "writer", "why": "AI-3 is about the desk. No item opens the page as somebody else."},
}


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
            {"passage_id": "P2", "kind": "plan_unit_section", "place": place_of("PLAN-members", PAGE_SECTION), "sentences": accounts_of(PAGE_SENTENCES)},
            {"passage_id": "P3", "kind": "question", "place": place_of("ASKED-1", QUESTION)},
            {
                "passage_id": "P4",
                "kind": "user_words",
                "place": place_of("ANSWER-1", ANSWER),
                "sentences": [{"sentence_id": "S6", "built_here": ["AI-2"]}],
            },
            {"passage_id": "P5", "kind": "amendment", "place": place_of("PLAN-members", PAGE_CHANGE), "sentences": accounts_of(CHANGE_SENTENCES)},
        ],
        "terms": [{"term": "quiet member", "place": place_of("MSG-1", SECOND_PARAGRAPH)}],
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
        "new_files": [],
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
            },
            {
                "condition_id": "DW-2",
                "shows_sentence_ids": ["PU-1-change.2"],
                "command": "npm run check -- saved-goes-away",
                "expected_result": "six seconds after a save the page no longer says Saved",
                "filled": {"by": "writer", "why": "No item looks at the page after five seconds."},
            },
        ],
        "not_built_here": [{"what_ref": "S5", "built_by_request_id": None, "because": NEXT_YEAR}, copy.deepcopy(JOURNEY_ELSEWHERE)],
        "context_records": [copy.deepcopy(NOT_ASKED)],
        "unit_splits": [],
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
            {"passage_id": "P2", "kind": "plan_unit_section", "place": place_of("PLAN-members", IMPORT_SECTION), "sentences": accounts_of(IMPORT_SENTENCES)},
        ],
        "terms": [{"term": "quiet member", "place": place_of("MSG-1", SECOND_PARAGRAPH)}],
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
        "new_files": [],
        "own_tests": [{"path": "tests/import-page.test.ts", "filled": {"by": "program", "from": "test_repository_discovery"}}],
        "check_looks_for": [
            {"acceptance_item_ref": "AI-3", "looks_for": ["/import", "Import", "3 members added"]},
            {"acceptance_item_ref": "J-1", "looks_for": ["/import", "/me", "Saved", "member find --phone 5550100"]},
        ],
        "done_when": [copy.deepcopy(REFUSAL_SHOWN)],
        "not_built_here": [{"what_ref": "S5", "built_by_request_id": None, "because": NEXT_YEAR}],
        "context_records": [],
        "unit_splits": [],
    }
    return [page, desk]


Change = tuple[int, tuple[Any, ...], Any]

CHANGE_SEEN_FROM_THE_DESK: Record = {
    "passage_id": "P3",
    "kind": "amendment",
    "place": place_of("PLAN-members", PAGE_CHANGE),
    "sentences": [{"sentence_id": "PU-1-change.1", "binds_nothing_because": TITLE}, {"sentence_id": "PU-1-change.2", "built_by_request_ids": ["WR-1"]}],
}
UNIT_SEEN_FROM_THE_DESK: Record = {
    "passage_id": "P4",
    "kind": "plan_unit_section",
    "place": place_of("PLAN-members", PAGE_SECTION),
    "sentences": [
        {"sentence_id": "PU-1.1", "binds_nothing_because": TITLE},
        *({"sentence_id": f"PU-1.{number}", "built_by_request_ids": ["WR-1"]} for number in (2, 3, 4, 5)),
    ],
}

ANSWER_BUILT_BY_THE_PAGE: Record = {"sentence_id": "S6", "built_by_request_ids": ["WR-1"]}

PLAN_VERSION = ("unit_stage_card", "plan_snapshot_ref")

NOT_TOLD = "function_to_make_not_named: saveMember in src/member-store.ts for WR-2"
ANSWER_FIRST = "The page says Saved only after the store has answered."
REMARK_REFUSED = "Additional properties are not allowed ('remark' was unexpected)"

PlanChange = tuple[tuple[Any, ...], Any]

BY_THE_PROGRAM: Record = {"by": "program", "from": "PLAN-members"}

NO_ORDER: list[Change] = [(1, ("ordering", "depends_on"), []), (1, ("ordering", "required_before_start"), [])]
SHARED_ELEMENT: Record = {**SAVED_ELEMENT, "used_by_request_ids": ["WR-2"]}
ITEM_HELD_TWICE: list[Change] = [
    (1, ("source_acceptance_unit_ids",), ["AI-3", "J-1", "AI-1"]),
    (1, ("acceptance_criteria", 2), EXAMPLE_PACK["acceptance_items"]["AI-1"]),
]


def order_of_the_desk(kind: str, field: str) -> list[Change]:
    return [*NO_ORDER, (1, ("ordering", "dependency_type"), kind), (1, ("ordering", field), ["WR-1"])]


def shows_the_agreement(name: str, condition_id: str) -> Record:
    return {**example_requests()[0]["carried"]["done_when"][0], "condition_id": condition_id, "shows_agreement_id": name}


def no_surface(position: int, surface: str) -> str:
    return f"request_differs_from_its_form: implementation_surfaces/{position}: {surface!r} is not valid under any of the given schemas"


BROKEN_COPIES: list[tuple[str, list[Change], dict[str, list[str]]]] = [
    (
        "wish_given_to_a_request_that_does_not_carry_it",
        [
            (1, ("passages", 0, "sentences", 1), {"sentence_id": "S4", "built_by_request_ids": ["WR-1"]}),
            (0, ("passages", 0, "sentences", 2), {"sentence_id": "S4", "built_here": ["AI-1"]}),
        ],
        {"WR-1": ["account_without_its_sentence: S4"], "workgraph": ["sentence_built_nowhere: S4"]},
    ),
    (
        "wish_built_here_listed_as_not_built",
        [(0, ("not_built_here", 2), {"what_ref": "S2", "built_by_request_id": None, "because": "It can wait."})],
        {"WR-1": ["wrongly_not_built_here: S2"]},
    ),
    (
        "item_held_here_listed_as_not_built",
        [(0, ("not_built_here", 2), {"what_ref": "AI-2", "built_by_request_id": None, "because": "It can wait."})],
        {"WR-1": ["wrongly_not_built_here: AI-2"]},
    ),
    (
        "exclusion_with_another_reason",
        [(0, ("not_built_here", 0, "because"), "The owner changed their mind.")],
        {"WR-1": ["exclusion_differs_from_plan: S5"]},
    ),
    (
        "journey_said_to_be_held_by_no_request",
        [(0, ("not_built_here", 1), {**JOURNEY_ELSEWHERE, "built_by_request_id": None})],
        {"WR-1": ["item_not_where_said: J-1 in no request"]},
    ),
    (
        "something_nobody_excluded_listed_as_not_built",
        [(0, ("not_built_here", 2), {"what_ref": "S4", "built_by_request_id": None, "because": "It can wait."})],
        {"WR-1": ["wrongly_not_built_here: S4"]},
    ),
    (
        "item_nobody_planned",
        [(1, ("source_acceptance_unit_ids",), ["AI-3", "J-1", "AI-9"])],
        {"WR-2": ["item_without_its_plan_unit: AI-9", "check_looks_for_missing: AI-9"]},
    ),
    (
        "journey_that_no_request_holds",
        [(1, ("source_acceptance_unit_ids",), ["AI-3"]), (1, ("acceptance_criteria", 1), None), (1, ("check_looks_for", 1), None)],
        {"WR-1": ["item_not_where_said: J-1 in WR-2"], "WR-2": ["item_not_named: J-1"], "workgraph": ["item_held_0_times: J-1"]},
    ),
    (
        "check_of_an_item_another_request_holds",
        [(1, ("check_looks_for", 2), {"acceptance_item_ref": "AI-1", "looks_for": ["Saved"]})],
        {"WR-2": ["check_of_an_item_not_held: AI-1"]},
    ),
    ("plan_unit_nobody_planned", [(0, ("source_plan_unit_ids",), ["PU-1", "PU-9"])], {"WR-1": ["plan_unit_unknown: PU-9"]}),
    ("words_of_the_user_labelled_as_plan_text", [(0, ("passages", 0, "kind"), "plan_unit_section")], {"WR-1": ["passage_of_another_kind: P1"]}),
    ("two_passages_under_one_id", [(0, ("passages", 1, "passage_id"), "P1")], {"WR-1": ["stated_twice: passages P1"]}),
    (
        "one_passage_twice_under_two_ids",
        [(0, ("passages", 5), {"passage_id": "P6", "kind": "question", "place": place_of("ASKED-1", QUESTION)})],
        {"WR-1": ["stated_twice: passages ASKED-1:0"]},
    ),
    (
        "routing_for_a_plan_unit_nobody_planned",
        [(0, ("model_routing", "source_plan_unit_ids"), ["PU-1", "PU-9"])],
        {"WR-1": ["plan_unit_unknown: PU-9"]},
    ),
    (
        "document_nobody_planned",
        [(0, ("unit_stage_card", "document_refs"), ["DOC-9"])],
        {"WR-1": ["build_rule_the_plan_does_not_give: DOC-9 in document_refs"]},
    ),
    (
        "heavier_test_nobody_planned",
        [(1, ("unit_stage_card", "heavier_testing_refs"), ["HT-1", "HT-9"])],
        {"WR-2": ["build_rule_the_plan_does_not_give: HT-9 in heavier_testing_refs"]},
    ),
    ("rule_fixture_nobody_bound", [(0, ("unit_stage_card", "rule_fixture_refs"), ["FIX-9"])], {"WR-1": ["test_nobody_bound: FIX-9 in rule_fixture_refs"]}),
    ("reused_test_nobody_bound", [(1, ("unit_stage_card", "reused_oracle_refs"), ["OLD-9"])], {"WR-2": ["test_nobody_bound: OLD-9 in reused_oracle_refs"]}),
    (
        "recording_recipe_nobody_planned",
        [(0, ("unit_stage_card", "recording_recipe_ref"), ["FILM-1", "FILM-9"])],
        {"WR-1": ["build_rule_the_plan_does_not_give: FILM-9 in recording_recipe_ref"]},
    ),
    (
        "recording_recipe_left_out",
        [(0, ("unit_stage_card", "recording_recipe_ref"), None)],
        {"WR-1": ["build_rule_not_carried: recording_recipe_ref of PU-1"]},
    ),
    (
        "silencing_switch_nobody_planned",
        [(0, ("unit_stage_card", "silencing_switch_refs"), ["SWITCH-9"])],
        {"WR-1": ["build_rule_the_plan_does_not_give: SWITCH-9 in silencing_switch_refs"]},
    ),
    (
        "owner_nobody_planned",
        [(0, ("authority", "owner_refs"), ["PU-1", "PU-2"])],
        {"WR-1": ["build_rule_the_plan_does_not_give: PU-2 in owner_refs"]},
    ),
    (
        "document_rule_nobody_planned",
        [(1, ("unit_stage_card", "document_rule_ref"), "PWIZ-9")],
        {"WR-2": ["build_rule_not_carried: document_rule_ref of PU-2"]},
    ),
    ("plan_version_nobody_approved", [(1, PLAN_VERSION, "PACK-0")], {"WR-2": ["plan_version_unknown: PACK-0"]}),
    (
        "one_plan_version_nobody_approved_in_every_request",
        [(index, PLAN_VERSION, "PACK-0") for index in (0, 1)],
        {name: ["plan_version_unknown: PACK-0"] for name in ("WR-1", "WR-2")},
    ),
    ("depends_on_a_request_nobody_wrote", [(1, ("dependency_refs",), ["WR-1", "WR-9"])], {"workgraph": ["waits_for_no_request: WR-9 in WR-2"]}),
    ("decision_under_a_name_the_plan_does_not_have", [(0, ("decisions", 0, "decision_ref"), "DEC-9")], {"WR-1": ["decision_of_another_request: DEC-9"]}),
    (
        "sentence_built_by_an_empty_list",
        [(0, ("passages", 0, "sentences", 0, "built_here"), [])],
        {"WR-1": ["request_leaves_empty: carried/passages/P1/sentences/S1/built_here", "sentence_without_account: S1"], "workgraph": ["sentence_built_nowhere: S1"]},
    ),
    ("field_left_out_of_a_request", [(0, ("test_binding",), None)], {"WR-1": ["request_does_not_say: test_binding"]}),
    ("carried_part_left_out_of_a_request", [(1, ("carried", "terms"), None)], {"WR-2": ["request_does_not_say: terms of carried"]}),
    ("request_without_an_id", [(0, ("request_id",), None)], {"a request without an id": ["request_does_not_say: request_id"]}),
    ("objective_left_empty", [(1, ("objective",), "")], {"WR-2": ["request_leaves_empty: objective"]}),
    ("objective_that_is_no_text", [(1, ("objective",), [])], {"WR-2": ["request_differs_from_its_form: objective: [] is not of type 'string'"]}),
    (
        "hash_that_is_no_hash",
        [(0, ("passages", 0, "place", "text_sha256"), "retold")],
        {"WR-1": ["request_differs_from_its_form: carried/passages/P1/place/text_sha256: 'retold' does not match '^[0-9a-f]{64}(?![\\\\s\\\\S])'"]},
    ),
    *(
        (f"remark_beside_{what}", [(1, (*path, "remark"), "Look here first.")], {"WR-2": [f"request_differs_from_its_form: carried/{where}: {REMARK_REFUSED}"]})
        for what, path, where in (
            ("a_passage", ("passages", 0), "passages/P1"),
            ("the_account_of_a_sentence", ("passages", 0, "sentences", 0), "passages/P1/sentences/S3"),
            ("a_decision", ("decisions", 0), "decisions/DEC-1"),
            ("a_called_function", ("must_call", 0), "must_call/readRows"),
            ("what_is_not_built_here", ("not_built_here", 0), "not_built_here/S5"),
        )
    ),
    (
        "remark_in_a_field_nobody_knows",
        [(0, ("carried", "remark"), "Add a search box too.")],
        {"WR-1": [f"request_differs_from_its_form: carried: {REMARK_REFUSED}"]},
    ),
    ("waits_for_a_request_nobody_wrote", [(1, ("ordering", "depends_on"), ["WR-1", "WR-9"])], {"workgraph": ["waits_for_no_request: WR-9 in WR-2"]}),
    *(
        (
            f"names_a_request_nobody_wrote_in_{field}",
            [(1, ("ordering", "dependency_type"), "soft"), (1, ("ordering", field), ["WR-1", "WR-9"])],
            {"workgraph": ["waits_for_no_request: WR-9 in WR-2"]},
        )
        for field in ("depends_on", "required_before_start", "required_before_completion")
    ),
    *(
        (
            f"order_that_only_{kind}_in_{field}_gives",
            order_of_the_desk(kind, field),
            {"WR-2": ["file_to_read_not_found: src/member-store.ts", "must_call_not_found: saveMember"], **more},
        )
        for kind, field, more in (
            ("ordering_only", "depends_on", {}),
            ("blocks_completion", "depends_on", {}),
            ("soft", "required_before_completion", {}),
            ("soft", "depends_on", {"workgraph": ["journey_not_held_by_the_last: J-1 in WR-2"]}),
        )
    ),
    (
        "two_requests_that_wait_for_each_other",
        [(0, ("ordering", "depends_on"), ["WR-2"])],
        {"workgraph": ["waits_for_itself: WR-1", "waits_for_itself: WR-2"]},
    ),
    ("meaning_of_the_writer_not_marked", [(0, ("input_meanings", 1, "filled"), BY_THE_PROGRAM)], {"WR-1": ["answer_not_marked: command member find / --phone"]}),
    ("description_of_a_called_function_not_marked", [(1, ("must_call", 0, "filled"), BY_THE_PROGRAM)], {"WR-2": ["answer_not_marked: readRows"]}),
    ("done_condition_not_marked", [(0, ("done_when", 0, "filled"), BY_THE_PROGRAM)], {"WR-1": ["answer_not_marked: DW-1"]}),
    (
        "agreement_of_the_writer_not_marked",
        [(0, ("agreements", 0, "filled"), BY_THE_PROGRAM), (1, ("agreements", 0, "filled"), BY_THE_PROGRAM)],
        {"WR-1": ["answer_not_marked: AG-1"], "WR-2": ["answer_not_marked: AG-1"]},
    ),
    ("carried_text_changed", [(0, ("passages", 0, "place", "text_sha256"), sha256_text("retold"))], {"WR-1": ["changed_text: MSG-1"]}),
    ("definition_changed", [(0, ("terms", 0, "place", "text_sha256"), sha256_text("retold"))], {"WR-1": ["changed_text: MSG-1"]}),
    ("decision_changed", [(0, ("decisions", 0, "place", "text_sha256"), sha256_text("retold"))], {"WR-1": ["changed_text: PLAN-members"]}),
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
            "WR-1": [
                "text_not_carried: PU-1",
                *(f"account_without_its_sentence: PU-1.{number}" for number in (1, 2, 4, 5)),
                "hole_looked_for_not_in_packet: phone_number",
            ],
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
        "sentence_of_a_unit_shown_by_an_item_of_its_neighbour",
        [(0, ("passages", 1, "sentences", 1, "built_here"), ["AI-2"])],
        {"WR-1": ["account_names_nothing: PU-1.2"]},
    ),
    ("sentence_of_an_item_without_an_account", [(1, ("passages", 1, "sentences", 1), None)], {"WR-2": ["sentence_without_account: PU-2.2"]}),
    (
        "item_dropped",
        [(0, ("source_acceptance_unit_ids",), ["AI-1"]), (0, ("acceptance_criteria", 1), None)],
        {
            "WR-1": ["account_names_nothing: S2", "account_names_nothing: S6", "item_not_named: AI-2", "check_of_an_item_not_held: AI-2"],
            "workgraph": ["item_held_0_times: AI-2"],
        },
    ),
    ("file_outside_the_place_of_its_unit", [(0, ("write_set_candidates", 3), "src/session.ts")], {"WR-1": ["file_outside_its_place: src/session.ts"]}),
    ("folder_named_as_file", [(1, ("write_set_candidates", 2), "src")], {"WR-2": ["folder_instead_of_file: src"]}),
    ("folder_of_new_files_named_as_file", [(1, ("write_set_candidates", 2), "tests")], {"WR-2": ["folder_instead_of_file: tests"]}),
    ("file_that_begins_like_a_planned_one", [(0, ("write_set_candidates", 3), "src/member-page.tsx")], {"WR-1": ["file_outside_its_place: src/member-page.tsx"]}),
    ("surface_in_a_file_of_the_project", [(0, ("implementation_surfaces", 2), "src/session.ts")], {"WR-1": ["file_outside_its_place: src/session.ts"]}),
    ("surface_in_the_file_of_another_unit", [(0, ("implementation_surfaces", 2), "src/import-page.ts")], {"WR-1": ["file_outside_its_place: src/import-page.ts"]}),
    ("surface_in_a_file_nobody_planned", [(0, ("implementation_surfaces", 2), "src/numbers.ts")], {"WR-1": ["file_outside_its_place: src/numbers.ts"]}),
    ("surface_that_does_not_say_what_it_is", [(0, ("implementation_surfaces", 2), "/me")], {"WR-1": [no_surface(2, "/me")]}),
    ("surface_that_is_a_pattern_of_names", [(0, ("implementation_surfaces", 2), "src/names/*.ts")], {"WR-1": [no_surface(2, "src/names/*.ts")]}),
    *(
        (f"{what}_behind_a_kind", [(0, ("implementation_surfaces", 2), surface)], {"WR-1": [f"file_behind_a_kind: {surface}"]})
        for what, surface in (
            ("file_of_the_project", "module: src/session.ts"),
            ("file_of_another_unit", "page: src/import-page.ts"),
            ("file_of_its_own", "page: src/member-page.ts"),
            ("file_nobody_planned", "page: src/numbers.ts"),
            ("file_reached_by_a_detour", "module: ./src/../src/session.ts"),
            ("pattern", "page: src/*"),
            ("folder", "folder: src/"),
            ("file_inside_a_longer_name", "function: main in src/session.ts"),
            ("file_in_brackets", "function: main (src/session.ts)"),
            ("file_in_single_marks", "function: main in 'src/session.ts'"),
            ("new_file_inside_a_longer_name", "function: main of src/numbers.ts"),
        )
    ),
    *(
        (f"kind_{what}", [(0, ("implementation_surfaces", 2), surface), (1, ("implementation_surfaces", 1), "table: members")], {"WR-1": [no_surface(2, surface)]})
        for what, surface in (
            ("without_a_blank", "table:members"),
            ("in_capital_letters", "Table: members"),
            ("with_two_blanks", "table:  members"),
            ("before_a_name_in_quotation_marks", 'table: "members"'),
            ("before_a_file_in_code_marks", "module: `src/session.ts`"),
            ("before_a_file_with_the_other_slash", "module: src\\session.ts"),
        )
    ),
    *(
        (
            name,
            [*ITEM_HELD_TWICE, *more],
            {**found, "WR-2": ["item_without_its_plan_unit: AI-1", "check_looks_for_missing: AI-1"], "workgraph": ["item_held_2_times: AI-1"]},
        )
        for name, more, found in (
            ("item_held_twice", [], {}),
            (
                "item_held_twice_and_named_as_built_elsewhere",
                [(0, ("not_built_here", 2), {"what_ref": "AI-1", "built_by_request_id": "WR-2", "because": "It belongs to the import."})],
                {"WR-1": ["item_not_where_said: AI-1 in WR-2"]},
            ),
        )
    ),
    ("term_not_defined", [(1, ("terms",), [])], {"WR-2": ["term_without_definition: quiet member"]}),
    (
        "term_with_the_words_of_another_sentence",
        [(1, ("terms", 0, "place"), place_of("MSG-1", THIRD_PARAGRAPH))],
        {"WR-2": ["term_defined_by_another_text: quiet member", "term_without_definition: quiet member"]},
    ),
    (
        "word_the_plan_never_defined",
        [(1, ("terms", 1), {"term": "bad row", "place": place_of("MSG-1", THIRD_PARAGRAPH)})],
        {"WR-2": ["term_defined_by_another_text: bad row"]},
    ),
    (
        "one_definition_twice",
        [(1, ("terms", 1), {"term": "quiet member", "place": place_of("MSG-1", SECOND_PARAGRAPH)})],
        {"WR-2": [f"stated_twice: terms quiet member / MSG-1:{SOURCES['MSG-1'].index(SECOND_PARAGRAPH)}"]},
    ),
    (
        "acceptance_item_retold",
        [(1, ("acceptance_criteria", 0), "The desk can import members from a file.")],
        {"WR-2": ["item_retold: AI-3", "criterion_of_no_item: The desk can import members from a file."]},
    ),
    ("exclusion_left_out", [(0, ("not_built_here", 0), None)], {"WR-1": ["exclusion_left_out: S5"]}),
    (
        "later_amendment_left_out",
        [(0, ("passages", 4), None)],
        {"WR-1": ["text_not_carried: amendment of PU-1", "answer_without_hole: DW-2 for PU-1-change.2"]},
    ),
    ("answer_without_its_question", [(0, ("passages", 2), None)], {"WR-1": ["text_not_carried: question of ANSWER-1"]}),
    (
        "answer_left_out_with_its_question",
        [(0, ("passages", 3), None), (0, ("passages", 2), None)],
        {"WR-1": ["text_not_carried: S6"], "workgraph": ["sentence_built_nowhere: S6"]},
    ),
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
    ("empty_search_unstated", [(0, ("input_meanings", 1, "empty"), "")], {"WR-1": ["request_leaves_empty: carried/input_meanings/1/empty", "hole_input_without_meaning: command member find / --phone"]}),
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
    *(
        (
            f"sentence_given_to_a_request_that_{does}",
            [(0, ("passages", 0, "sentences", 1), {"sentence_id": "S2", "built_by_request_ids": [request_id]})],
            {"WR-1": ["account_names_nothing: S2"], "workgraph": ["sentence_built_nowhere: S2"]},
        )
        for does, request_id in (("does_not_build_it", "WR-2"), ("nobody_wrote", "WR-9"))
    ),
    (
        "item_said_to_be_held_elsewhere",
        [
            (0, ("source_acceptance_unit_ids",), ["AI-1"]),
            (0, ("acceptance_criteria", 1), None),
            (0, ("passages", 0, "sentences", 1), {"sentence_id": "S2", "built_here": ["AI-1"]}),
            (0, ("passages", 3, "sentences", 0), {"sentence_id": "S6", "built_here": ["AI-1"]}),
            (0, ("not_built_here", 2), {"what_ref": "AI-2", "built_by_request_id": "WR-2", "because": "It belongs to the import."}),
            (0, ("check_looks_for", 1), None),
        ],
        {"WR-1": ["item_not_where_said: AI-2 in WR-2"], "workgraph": ["item_held_0_times: AI-2"]},
    ),
    ("place_wider_than_the_plan_gives", [(0, ("feature_folder", "paths", 2), "src/")], {"WR-1": ["build_rule_the_plan_does_not_give: src/ in paths"]}),
    (
        "comment_rule_turned_off_without_the_plan",
        [(1, ("unit_stage_card", "comment_rule"), {"mode": "off", "decision_ref": "PWIZ-121"})],
        {"WR-2": ["build_rule_not_carried: comment_rule of PU-2"]},
    ),
    ("heavier_test_left_out", [(1, ("unit_stage_card", "heavier_testing_refs"), [])], {"WR-2": ["build_rule_not_carried: heavier_testing_refs of PU-2"]}),
    (
        "feature_folder_differs_from_the_plan",
        [(0, ("feature_folder", "decision_ref"), "DEC-other")],
        {"WR-1": ["build_rule_not_carried: feature_folder of PU-1", "build_rule_the_plan_does_not_give: DEC-other in decision_ref"]},
    ),
    ("card_with_a_second_id", [(0, ("unit_stage_card", "worknode_ref"), "WN-7")], {"WR-1": ["stated_twice: request_id and WN-7"]}),
    (
        "no_file_for_own_tests",
        [(0, ("own_tests",), []), (0, ("write_set_candidates",), ["src/member-page.ts", "src/member-store.ts"])],
        {"WR-1": ["hole_no_file_for_own_tests"]},
    ),
    (
        "own_test_not_among_the_files",
        [(0, ("write_set_candidates",), ["src/member-page.ts", "src/member-store.ts"])],
        {"WR-1": ["own_test_outside_files: tests/member-page.test.ts"]},
    ),
    *(
        (f"{meaning}_value_{what}", [(1, ("input_meanings", 0, meaning), words)], {"WR-2": [*empty, f"{finding}: file on /import / phone column"]})
        for meaning in ("empty", "missing", "repeated")
        for what, words, empty, finding in (
            ("unstated", "", [f"request_leaves_empty: carried/input_meanings/0/{meaning}"], "hole_input_without_meaning"),
            ("contradicts_plan", "the row is refused", [], "meaning_differs_from_plan"),
        )
    ),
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
        NO_ORDER,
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
    ("called_function_undescribed", [(1, ("must_call", 0, "handles"), "")], {"WR-2": ["request_leaves_empty: carried/must_call/readRows/handles", "hole_must_call_without_handling: readRows"]}),
    ("neighbours_disagree", [(1, ("agreements", 0, "value"), "saveMember(name: string, phone: string): Promise<void>")], {"WR-1": ["agreement_differs: AG-1 with WR-2"], "WR-2": ["agreement_differs: AG-1 with WR-1"]}),
    ("agreement_with_a_request_nobody_wrote", [(0, ("agreements", 1, "used_by_request_ids"), ["WR-9"])], {"WR-1": ["agreement_differs: AG-2 with WR-9"]}),
    ("neighbours_silent", [(0, ("agreements", 0), None), (1, ("agreements",), []), (0, ("done_when", 0), None)], {"WR-1": [NOT_TOLD, "hole_sharing_without_agreement: WR-2"], "WR-2": ["hole_sharing_without_agreement: WR-1"]}),
    (
        "function_to_make_never_named",
        [
            (0, ("agreements", 0, "value"), ANSWER_FIRST),
            (1, ("agreements", 0, "value"), ANSWER_FIRST),
            (0, ("done_when", 0, "expected_result"), "a quiet member is in the store"),
        ],
        {"WR-1": [NOT_TOLD]},
    ),
    ("made_for_others_unshown", [(0, ("done_when", 0), None)], {"WR-1": ["hole_made_for_others_unshown: AG-1"]}),
    ("done_condition_for_nothing_agreed", [(0, ("done_when", 2), shows_the_agreement("AG-9", "DW-3"))], {"WR-1": ["answer_without_hole: DW-3"]}),
    ("done_condition_for_what_another_request_makes", [(1, ("done_when", 1), shows_the_agreement("AG-1", "DW-3"))], {"WR-2": ["answer_without_hole: DW-3"]}),
    (
        "done_condition_for_a_name_nobody_else_uses",
        [(0, ("done_when", 2), shows_the_agreement("AG-2", "DW-3"))],
        {"WR-1": ["answer_without_hole: AG-2", "answer_without_hole: DW-3"]},
    ),
    (
        "done_condition_for_a_name_that_a_check_shows",
        [(0, ("agreements", 1), SHARED_ELEMENT), (1, ("agreements", 1), SHARED_ELEMENT), (0, ("done_when", 2), shows_the_agreement("AG-2", "DW-3"))],
        {"WR-1": ["answer_without_hole: AG-2"]},
    ),
    ("check_that_lists_nothing", [(0, ("check_looks_for", 1), None)], {"WR-1": ["check_looks_for_missing: AI-2"]}),
    (
        "same_file_side_by_side",
        [
            *NO_ORDER,
            (1, ("must_call", 1, "made_by_request_id"), "WR-1"),
            (1, ("write_set_candidates",), ["src/import-page.ts", "src/member-store.ts", "tests/import-page.test.ts"]),
        ],
        {
            "WR-2": ["file_outside_its_place: src/member-store.ts", "file_to_read_not_found: src/member-store.ts", "must_call_not_found: saveMember"],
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
    (
        "paragraph_without_an_item_lost_in_the_cut",
        [(1, ("passages", 1, "place"), place_of("PLAN-members", IMPORT_STEPS)), (1, ("done_when", 0), None)],
        {"WR-2": [f"paragraph_left_out: PU-2: {DESK_ONLY[:60]}"]},
    ),
    (
        "paragraph_without_an_item_that_nobody_checks",
        [(1, ("done_when", 0), None)],
        {"WR-2": ["hole_sentence_without_check: PU-2.4", "hole_sentence_without_check: PU-2.5"]},
    ),
    (
        "sentence_called_context_and_checked_as_well",
        [(1, ("passages", 1, "sentences", 3), {"sentence_id": "PU-2.4", "context_because": "src/session.ts keeps everybody else out today."})],
        {"WR-2": ["answer_without_hole: DW-1 for PU-2.4"]},
    ),
    (
        "sentence_of_an_item_called_context",
        [(1, ("passages", 1, "sentences", 1), {"sentence_id": "PU-2.2", "context_because": "background"})],
        {"WR-2": ["account_differs_from_plan: PU-2.2"]},
    ),
    (
        "wish_of_the_user_called_context",
        [(1, ("passages", 0, "sentences", 1), {"sentence_id": "S4", "context_because": "background"})],
        {"WR-2": ["account_differs_from_plan: S4"], "workgraph": ["sentence_built_nowhere: S4"]},
    ),
    (
        "one_sentence_with_two_accounts",
        [(1, ("passages", 1, "sentences", 3), {"sentence_id": "PU-2.2", "built_here": ["J-1"]})],
        {"WR-2": ["stated_twice: account of PU-2.2"]},
    ),
    (
        "definition_cut_to_one_sentence",
        [(0, ("terms", 0, "place"), place_of("MSG-1", "We call a member without a phone a quiet member."))],
        {"WR-1": ["term_cut_short: quiet member"]},
    ),
    ("amendment_of_a_unit_another_request_builds", [(1, ("passages", 2), CHANGE_SEEN_FROM_THE_DESK)], {"WR-2": ["passage_of_another_request: P3"]}),
    ("unit_another_request_builds", [(1, ("passages", 2), UNIT_SEEN_FROM_THE_DESK)], {"WR-2": ["passage_of_another_request: P4"]}),
    (
        "unit_another_request_builds_with_its_later_amendment",
        [(1, ("passages", 2), CHANGE_SEEN_FROM_THE_DESK), (1, ("passages", 3), UNIT_SEEN_FROM_THE_DESK)],
        {"WR-2": ["passage_of_another_request: P3", "passage_of_another_request: P4"]},
    ),
    (
        "unit_another_request_builds_in_one_passage_with_its_own",
        [
            (1, ("passages", 1, "place"), place_of("PLAN-members", f"{PAGE_SECTION}\n\n{IMPORT_SECTION}")),
            (1, ("passages", 1, "sentences"), [*UNIT_SEEN_FROM_THE_DESK["sentences"], *accounts_of(IMPORT_SENTENCES)]),
        ],
        {"WR-2": [f"paragraph_of_another_request: P2: {part[:60]}" for part in PAGE_SECTION.split("\n\n")]},
    ),
    (
        "paragraph_of_another_part_in_one_passage_with_its_own",
        [
            (0, ("passages", 0, "place"), place_of("MSG-1", f"{FIRST_PARAGRAPH}\n\n{SECOND_PARAGRAPH}")),
            (0, ("passages", 0, "sentences", 2), {"sentence_id": "S3", "defines": "quiet member"}),
            (0, ("passages", 0, "sentences", 3), {"sentence_id": "S4", "built_by_request_ids": ["WR-2"]}),
        ],
        {"WR-1": [f"paragraph_of_another_request: P1: {SECOND_PARAGRAPH[:60]}"]},
    ),
    (
        "question_without_any_answer",
        [(1, ("passages", 2), {"passage_id": "P3", "kind": "question", "place": place_of("ASKED-1", QUESTION)})],
        {"WR-2": ["passage_of_another_request: P3"]},
    ),
    (
        "answer_of_another_part_without_its_question",
        [(1, ("passages", 2), {"passage_id": "P3", "kind": "user_words", "place": place_of("ANSWER-1", ANSWER), "sentences": [ANSWER_BUILT_BY_THE_PAGE]})],
        {"WR-2": ["passage_of_another_request: P3"]},
    ),
    (
        "decision_with_a_paragraph_of_another_part",
        [
            (0, ("decisions", 0, "place"), place_of("PLAN-members", f"{DESK_ONLY}\n\n{PHONE_DECISION}")),
            (0, ("decisions", 0, "sentences"), [{"sentence_id": name, "built_by_request_ids": ["WR-2"]} for name in ("PU-2.4", "PU-2.5")]),
        ],
        {"WR-1": [f"paragraph_of_another_request: DEC-1: {DESK_ONLY[:60]}"]},
    ),
    (
        "definition_with_a_paragraph_that_defines_nothing",
        [(1, ("terms", 0, "place"), place_of("MSG-1", f"{SECOND_PARAGRAPH}\n\n{THIRD_PARAGRAPH}"))],
        {"WR-2": [f"term_defined_by_another_text: quiet member: {THIRD_PARAGRAPH}"]},
    ),
    ("card_nobody_was_asked_left_out", [(0, ("context_records", 0), None)], {"WR-1": ["context_record_left_out: CARD-4"]}),
    ("card_of_another_part", [(1, ("context_records", 0), NOT_ASKED)], {"WR-2": ["context_record_of_another_request: CARD-4"]}),
    (
        "card_nobody_was_asked_carried_as_a_decision",
        [(0, ("decisions", 2), {"decision_ref": "CARD-4", "place": NOT_ASKED["place"]})],
        {"WR-1": ["decision_of_another_request: CARD-4", "context_record_carried_as_duty: CARD-4"]},
    ),
    (
        "check_looks_for_a_name_only_the_card_has",
        [(0, ("check_looks_for", 1, "looks_for", 4), "Other phone")],
        {"WR-1": ["name_only_in_a_card: Other phone"]},
    ),
    *(
        (f"name_of_a_card_in_{field}", [(index, path, words)], {f"WR-{index + 1}": ["name_only_in_a_card: Other phone"]})
        for field, index, path, words in (
            ("the_command_of_a_done_condition", 0, ("done_when", 1, "command"), "npm run check -- 'Other phone'"),
            ("the_command_of_the_test_binding", 1, ("test_binding", "completion_commands", 0), "npm run check -- 'Other phone'"),
            ("single_marks_behind_an_apostrophe", 0, ("input_meanings", 0, "repeated"), "the member's 'Other phone' counts"),
            ("the_meaning_of_an_input", 0, ("input_meanings", 0, "repeated"), 'the last "Other phone" counts'),
            ("the_description_of_a_called_function", 1, ("must_call", 1, "handles"), 'Stores one member with its "Other phone".'),
            ("the_reason_for_what_is_not_built", 0, ("not_built_here", 1, "because"), 'It runs once the "Other phone" is there.'),
            ("the_reason_of_the_writer", 0, ("agreements", 1, "filled", "why"), 'It leaves room for the "Other phone".'),
        )
    ),
    *(
        (
            f"split_of_a_unit_{what}",
            [(index, ("unit_splits", 0), {"plan_unit_id": "PU-1", "request_ids": ["WR-1", "WR-3"], "because": "It looked large."})],
            {f"WR-{index + 1}": ["answer_without_hole: split of PU-1"]},
        )
        for index, what in enumerate(("with_one_builder", "that_somebody_else_builds"))
    ),
]


SOUND_COPIES: list[tuple[str, list[Change]]] = [
    (
        "item_of_another_unit_named_with_its_request",
        [(1, ("not_built_here", 1), {"what_ref": "AI-1", "built_by_request_id": "WR-1", "because": "The page is made there."})],
    ),
    (
        "name_the_plan_states_filled_by_the_program",
        [(0, ("agreements", 2), {**SAVED_ELEMENT, "agreement_id": "AG-3", "value": "phone_number", "filled": BY_THE_PROGRAM})],
    ),
    ("shared_name_shown_by_a_check", [(0, ("agreements", 1), SHARED_ELEMENT), (1, ("agreements", 1), SHARED_ELEMENT)]),
    (
        "rule_fixture_and_reused_test_of_the_test_binding",
        [
            (0, ("test_binding", "generated_test_ids"), ["check-AI-1", "check-AI-2", "FIX-1"]),
            (0, ("unit_stage_card", "rule_fixture_refs"), ["FIX-1"]),
            (0, ("test_binding", "reused_test_ids"), ["OLD-1"]),
            (0, ("unit_stage_card", "reused_oracle_refs"), ["OLD-1"]),
        ],
    ),
    ("own_test_among_the_surfaces", [(0, ("implementation_surfaces", 2), "tests/member-page.test.ts")]),
    ("page_and_table_among_the_surfaces", [(0, ("implementation_surfaces", 2), "page: /me"), (0, ("implementation_surfaces", 3), "table: members")]),
    ("address_that_begins_like_a_folder", [(0, ("implementation_surfaces", 2), "route: GET /src/session.ts")]),
    ("function_and_event_among_the_surfaces", [(0, ("implementation_surfaces", 2), "function: main in session.ts"), (0, ("implementation_surfaces", 3), "event: member.saved")]),
    ("source_that_holds_the_unit_among_the_owners", [(0, ("authority", "owner_refs"), ["PU-1", "PLAN-members"])]),
    ("decision_with_the_blank_line_before_it", [(0, ("decisions", 0, "place"), place_of("PLAN-members", f"\n\n{PHONE_DECISION}"))]),
    *(
        (f"order_that_only_{kind}_in_{field}_gives", order_of_the_desk(kind, field))
        for kind, field in (("hard", "depends_on"), ("blocks_start", "depends_on"), ("soft", "required_before_start"))
    ),
    (
        "sentence_listed_as_context_with_its_reason",
        [
            (1, ("done_when", 0, "shows_sentence_ids"), ["PU-2.5"]),
            (1, ("passages", 1, "sentences", 3), {"sentence_id": "PU-2.4", "context_because": "src/session.ts keeps everybody else out today."}),
        ],
    ),
]


def of_sentence(sentence_id: str, *field: str) -> tuple[Any, ...]:
    return "sentences", [entry["sentence_id"] for entry in EXAMPLE_PACK["sentences"]].index(sentence_id), *field


def listed(sentences: list[Record]) -> list[PlanChange]:
    return [(("sentences", len(EXAMPLE_PACK["sentences"]) + index), entry) for index, entry in enumerate(sentences)]


def phone_contract(**changes: Any) -> list[PlanChange]:
    unit = {
        "plan_unit_id": "PU-3",
        "section": place_of("PLAN-members", PHONE_DECISION),
        "requirement_refs": ["REQ-1", "REQ-2"],
        "acceptance_item_refs": [],
        "must_call": [],
    }
    return [(("plan_units", 2), {**unit, **changes}), *listed([sentence("PU-3.1", PHONE_DECISION, "PLAN-members", acceptance_item_refs=["AI-1"])])]


CONTRACT_ACCOUNTS: list[Change] = [
    (0, ("decisions", 0, "sentences"), [{"sentence_id": "PU-3.1", "built_here": ["AI-1"]}]),
    (1, ("decisions", 0, "sentences"), [{"sentence_id": "PU-3.1", "built_by_request_ids": ["WR-1"]}]),
]

UNDER_THE_NAME_OF_THE_CONTRACT: list[Change] = [(index, ("decisions", 0, "decision_ref"), "PU-3") for index in (0, 1)]

MONEY_UNIT: list[PlanChange] = [
    (
        ("plan_units", 2),
        {
            "plan_unit_id": "PU-4",
            "section": place_of("PLAN-money", SOURCES["PLAN-money"]),
            "requirement_refs": ["REQ-2"],
            "acceptance_item_refs": [],
            "must_call": [],
        },
    ),
    *listed(plan_sentences("PU-4", SOURCES["PLAN-money"], {}, "PLAN-money")),
]
WHOLE_MONEY_UNIT = SOURCES["PLAN-money"]


def money_carried(index: int, name: str, text: str, *accounts: Record) -> Change:
    said = [
        {"sentence_id": "PU-4.1", "binds_nothing_because": TITLE},
        {"sentence_id": "PU-4.2", "context_because": "The order page counts what a household owes already."},
        *accounts,
    ]
    return index, ("decisions", 2), {"decision_ref": name, "place": place_of("PLAN-money", text), "sentences": said}


def refusal_shown(index: int, position: int) -> Change:
    condition = {
        "condition_id": "DW-9",
        "shows_sentence_ids": ["PU-4.3", "PU-4.4"],
        "command": "npm run check -- owes-too-much",
        "expected_result": "an order at 61 pounds is refused and names a coordinator, and nobody reads that before an order",
        "filled": {"by": "writer", "why": "No item orders for a household that owes too much."},
    }
    return index, ("done_when", position), condition


RULE_QUOTED_BY_THE_DESK: list[PlanChange] = [
    *MONEY_UNIT,
    (("plan_units", 2, "requirement_refs"), ["REQ-1"]),
    (("decisions", 2), {"decision_ref": "DEC-3", "place": place_of("PLAN-money", MONEY_RULE), "names": ["PU-2"]}),
]
PAGE_HAS_THE_MONEY_UNIT = [money_carried(0, "PU-4", WHOLE_MONEY_UNIT), refusal_shown(0, 2)]
REFUSAL_BUILT_BY_THE_PAGE = [{"sentence_id": name, "built_by_request_ids": ["WR-1"]} for name in ("PU-4.3", "PU-4.4")]

VALUE_SHOWN: list[PlanChange] = [
    (("decisions", 2), {"decision_ref": "DEC-4", "place": place_of("PLAN-words", SHOWS_THE_VALUE), "names": ["PU-2"]}),
    *listed([sentence("W-1", VALUE_MEANS, "PLAN-words", defines="Value"), sentence("W-2", NO_VALUE, "PLAN-words", defines="Value")]),
]
VALUE_CARRIED: Change = (1, ("decisions", 2), {"decision_ref": "DEC-4", "place": place_of("PLAN-words", SHOWS_THE_VALUE)})


def value_defined(index: int, text: str) -> Change:
    return index, ("terms", 1), {"term": "Value", "place": place_of("PLAN-words", text)}


VALUE_DEFINED_FOR_THE_PAGE = value_defined(0, f"{VALUE_MEANS} {NO_VALUE}")

DEFINED_AGAIN_FOR_THE_DESK: list[PlanChange] = listed([sentence("W-3", QUIET_AT_THE_DESK, "PLAN-words", defines="quiet member")])
SECOND_DEFINITION: Record = {"term": "quiet member", "place": place_of("PLAN-words", QUIET_AT_THE_DESK)}
TWO_WORDS_IN_ONE_ENTRY: list[PlanChange] = [
    VALUE_SHOWN[0],
    *listed([sentence("W-1", VALUE_MEANS, "PLAN-words", defines="Value"), sentence("W-2", NO_VALUE, "PLAN-words", defines="value of nothing")]),
]
BOTH_WORDS = place_of("PLAN-words", f"{VALUE_MEANS} {NO_VALUE}")
ONE_OF_THE_TWO_EXPLAINED: list[Change] = [VALUE_CARRIED, *(value_defined(index, f"{VALUE_MEANS} {NO_VALUE}") for index in (0, 1))]


def taken_back_in_turn(*pairs: tuple[str, str]) -> list[PlanChange]:
    return listed(
        [
            {"sentence_id": f"W-{number}", "place": place_of("PLAN-words", words), "taken_back_by": place_of("PLAN-words", later)}
            for number, (words, later) in enumerate(pairs, start=1)
        ]
    )


CONTRACT_IN_PLACE_OF_THE_DECISION: PlanChange = (("decisions", 0), None)
SEARCH_BELONGS_TO_THE_CONTRACT: PlanChange = (("inputs", 1, "plan_unit_id"), "PU-3")

WISH_OF_THE_SECOND_DAY: list[PlanChange] = [
    (("amendments", "S1"), [place_of("MSG-2", LATER_WISH)]),
    *listed([sentence("S7", LATER_WISH, "MSG-2", requirement_refs=["REQ-1"])]),
]


def second_day(**account: Any) -> Change:
    said = {"passage_id": "P6", "kind": "amendment", "place": place_of("MSG-2", LATER_WISH), "sentences": [{"sentence_id": "S7", **account}]}
    return 0, ("passages", 5), said


WISH_WITH_TWO_REQUIREMENTS: PlanChange = (("sentences", 3, "requirement_refs"), ["REQ-1", "REQ-2"])


def place_given(unit: int, *paths: str) -> PlanChange:
    return ("plan_units", unit, "build_rules", "feature_folder", "paths"), list(paths)


def place_carried(index: int, *paths: str) -> Change:
    return index, ("feature_folder", "paths"), list(paths)


def works_in(index: int, *surfaces: str) -> Change:
    return index, ("implementation_surfaces",), list(surfaces)


def new_files(index: int, folder: str, *paths: str) -> Change:
    why = "The plan gives the folder and names no file in it."
    return index, ("new_files", 0), {"folder": folder, "paths": list(paths), "filled": {"by": "writer", "why": why}}


def import_wish_on_the_page(**account: Any) -> Change:
    said = [{"sentence_id": "S3", "defines": "quiet member"}, {"sentence_id": "S4", **account}]
    return 0, ("passages", 5), {"passage_id": "P6", "kind": "user_words", "place": place_of("MSG-1", SECOND_PARAGRAPH), "sentences": said}


def numbered_wishes(*texts: str) -> list[PlanChange]:
    return listed([sentence(f"S{number}", text, "MSG-3", requirement_refs=["REQ-1"]) for number, text in enumerate(texts, start=8)])


def numbered_wishes_for_nobody(*texts: str) -> list[PlanChange]:
    return listed([sentence(f"S{number}", text, "MSG-3", binds_nothing_because="so it is today") for number, text in enumerate(texts, start=8)])


FIRST_WISH, SECOND_WISH = TWO_WISHES.split("\n")
WISHES_BUILT: Change = (
    0,
    ("passages", 5),
    {
        "passage_id": "P6",
        "kind": "user_words",
        "place": place_of("MSG-3", TWO_WISHES),
        "sentences": [{"sentence_id": "S8", "built_here": ["AI-1"]}, {"sentence_id": "S9", "built_here": ["AI-1"]}],
    },
)
NO_LAYOUT: PlanChange = (("has_test_layout",), False)
CHOSEN_BY_THE_WRITER: Record = {"by": "writer", "why": "The project has no tests yet."}

NOTHING_OF_THE_PAGE_NEEDED: PlanChange = (("plan_units", 1, "must_call", 1), None)
DESK_BUILT_BESIDE_THE_PAGE: list[Change] = [
    (1, ("must_call", 1), None),
    (1, ("read_set",), ["src/rows.ts"]),
    (0, ("agreements", 0), None),
    (1, ("agreements", 0), None),
    (0, ("done_when", 0), None),
]
FINISHES_AFTER_THE_PAGE: list[Change] = [*NO_ORDER, (1, ("ordering", "required_before_completion"), ["WR-1"])]
TEXTS_FOR_BOTH: list[PlanChange] = [
    NOTHING_OF_THE_PAGE_NEEDED,
    place_given(0, "src/member-page.ts", "src/member-store.ts", "src/texts.ts"),
    place_given(1, "src/import-page.ts", "src/texts.ts"),
]
TEXTS_WRITTEN_BY_BOTH: list[Change] = [
    place_carried(0, "src/member-page.ts", "src/member-store.ts", "src/texts.ts"),
    place_carried(1, "src/import-page.ts", "src/texts.ts"),
    (0, ("write_set_candidates", 3), "src/texts.ts"),
    (1, ("write_set_candidates", 2), "src/texts.ts"),
]

PAGE_TEXTS: Record = {
    "agreement_id": "AG-1",
    "kind": "name",
    "value": "src/texts.ts keeps the words of each page under its address",
    "owner_request_id": "WR-1",
    "used_by_request_ids": ["WR-2"],
    "keeps_acceptance_item_ref": "AI-1",
    "filled": {"by": "writer", "why": "Both parts write into the old file, and the plan does not say how."},
}
OLD_FILE_FOR_BOTH: list[PlanChange] = [*TEXTS_FOR_BOTH, (("project_files",), {**EXAMPLE_PACK["project_files"], "src/texts.ts": None})]
BOTH_WRITE_THE_FILE: list[Change] = [
    (1, ("must_call", 1), None),
    (0, ("read_set",), ["src/session.ts", "src/texts.ts"]),
    (1, ("read_set",), ["src/rows.ts", "src/texts.ts"]),
    (1, ("ordering", "ordering_reason"), "src/texts.ts was there before and cannot be divided without moving old code."),
    *TEXTS_WRITTEN_BY_BOTH,
    (0, ("agreements", 0), PAGE_TEXTS),
    (1, ("agreements", 0), PAGE_TEXTS),
]


def written_side_by_side(dependency_type: str) -> list[Change]:
    ordering = {"dependency_type": dependency_type, "required_before_start": [], "required_before_completion": ["WR-1"]}
    return [*BOTH_WRITE_THE_FILE, *((1, ("ordering", field), value) for field, value in ordering.items())]


IMPORT_FOLDER: list[PlanChange] = [place_given(1, "src/import/")]
IMPORT_PAGE_IN_THE_FOLDER: list[Change] = [(1, ("write_set_candidates", 0), "src/import/page.ts"), works_in(1, "src/import/page.ts")]
IMPORT_IN_ITS_FOLDER: list[Change] = [place_carried(1, "src/import/"), *IMPORT_PAGE_IN_THE_FOLDER]
IMPORT_FEATURE: Record = {"kind": "feature", "path": "src/import", "wall_refs": []}
IMPORT_IN_A_FEATURE_FOLDER: PlanChange = (("plan_units", 1, "build_rules", "feature_folder"), IMPORT_FEATURE)
IMPORT_IS_A_FEATURE: list[PlanChange] = [
    IMPORT_IN_A_FEATURE_FOLDER,
    (("plan_units", 1, "build_rules", "feature_ref"), "FEAT-import"),
    (("plan_units", 1, "build_rules", "feature_map_entry_ref"), "MAP-import"),
]
IMPORT_BUILT_IN_ITS_FEATURE_FOLDER: list[Change] = [
    (1, ("feature_folder",), IMPORT_FEATURE),
    *IMPORT_PAGE_IN_THE_FOLDER,
    new_files(1, "src/import/", "src/import/page.ts"),
]
IMPORT_CARRIED_AS_A_FEATURE: list[Change] = [
    (1, ("feature_folder",), IMPORT_FEATURE),
    (1, ("unit_stage_card", "feature_ref"), "FEAT-import"),
    (1, ("unit_stage_card", "feature_map_entry_ref"), "MAP-import"),
]


def import_works_in(surface: str) -> list[Change]:
    return [*IMPORT_IN_ITS_FOLDER, new_files(1, "src/import/", "src/import/page.ts"), works_in(1, surface)]


ANSWER_BINDS_EVERYBODY: list[PlanChange] = [(("decisions", 2), {"decision_ref": "DEC-5", "place": place_of("ANSWER-1", ANSWER), "names": []})]
ANSWER_AS_A_DECISION: list[Change] = [
    (0, ("decisions", 2), {"decision_ref": "DEC-5", "place": place_of("ANSWER-1", ANSWER)}),
    (
        1,
        ("decisions", 2),
        {"decision_ref": "DEC-5", "place": place_of("ANSWER-1", ANSWER), "sentences": [ANSWER_BUILT_BY_THE_PAGE]},
    ),
]
QUESTION_BESIDE_IT: Change = (1, ("passages", 2), {"passage_id": "P3", "kind": "question", "place": place_of("ASKED-1", QUESTION)})

SAID_LATER = "the user wants it later"
NO_NUMBER_CHANGED = "the import changes the number of nobody who is a member already"
ANSWER_IS_AN_EXCLUSION: list[PlanChange] = [
    (("questions", "ANSWER-2"), [place_of("ASKED-2", LATER_QUESTION)]),
    *listed([sentence("S8", LATER_ANSWER, "ANSWER-2", binds_nothing_because=SAID_LATER)]),
    (("exclusions", 1), {"what_ref": "S8", "because": SAID_LATER, "names": ["PU-1"]}),
]
EXCLUDED_ANSWER_LISTED: Change = (0, ("not_built_here", 2), {"what_ref": "S8", "built_by_request_id": None, "because": SAID_LATER})

NEW_WORDS_FOR_THE_REFUSAL = place_of("PLAN-refusal", REFUSAL_CHANGED)
TITLES_OF_AN_AMENDMENT = {
    "without_a_blank_line": "Amendment to PU-2",
    "with_a_word_in_front": "Second amendment to PU-2\n",
    "with_a_number_and_a_word_in_front": "## 3. **Second amendment** to PU-2\n",
    "in_the_plural": "Amendments to PU-2\n",
    "with_a_colon": "Amendment: PU-2\n",
    "without_the_word_to": "Amendment PU-2\n",
    "with_the_name_in_front": "PU-2 amendment\n",
    "in_a_plain_sentence": "The amendment to PU-2 was refused.\n",
    "in_stars": "**Amendment to PU-2**\n",
    "with_underlines": "_Amendment_ to _PU-2_\n",
    "in_capital_letters": "AMENDMENT TO PU-2\n",
    "in_small_letters": "# amendment to pu-2\n",
    "with_a_number": "## 3. Amendment to PU-2\n",
}


def said_behind_the_plan(words: str) -> PlanChange:
    return ("sources", "PLAN-members"), f"{SOURCES['PLAN-members']}\n\n{words}"


SECOND_VERSION: list[PlanChange] = [(("plan_versions",), ["PACK-1", "PACK-2"])]
REFUSAL_AMENDED: list[PlanChange] = [
    (("amendments", "PU-2"), [place_of("PLAN-refusal", SOURCES["PLAN-refusal"])]),
    *listed(plan_sentences("PU-2-change", SOURCES["PLAN-refusal"], {}, "PLAN-refusal")),
]
REFUSAL_REPLACED: list[PlanChange] = [
    *REFUSAL_AMENDED,
    *(
        (("sentences", len(EXAMPLE_PACK["sentences"]) - len(CHANGE_SENTENCES) - back), {**IMPORT_SENTENCES[-back], "taken_back_by": NEW_WORDS_FOR_THE_REFUSAL})
        for back in (2, 1)
    ),
]


def refusal_replaced(shown: list[str], *accounts: Record) -> list[Change]:
    said = [{"sentence_id": "PU-2-change.1", "binds_nothing_because": TITLE}]
    changed = {"passage_id": "P3", "kind": "amendment", "place": place_of("PLAN-refusal", SOURCES["PLAN-refusal"]), "sentences": said}
    return [
        (1, ("passages", 2), changed),
        (1, ("done_when", 0, "shows_sentence_ids"), shown),
        *((1, ("passages", 1, "sentences", 3 + index), account) for index, account in enumerate(accounts)),
    ]


TAKEN_BACK = [{"sentence_id": name, "taken_back_by": NEW_WORDS_FOR_THE_REFUSAL} for name in ("PU-2.4", "PU-2.5")]

WISH_REPLACED: list[PlanChange] = [
    *WISH_OF_THE_SECOND_DAY,
    (("sentences", 0), {"sentence_id": "S1", "place": EXAMPLE_PACK["sentences"][0]["place"], "taken_back_by": place_of("MSG-2", LATER_WISH)}),
]

DEFINITION_AMENDED: list[PlanChange] = [
    (("amendments", "S3"), [place_of("MSG-4", DEFINITION_CHANGED)]),
    *listed([sentence("S10", DEFINITION_CHANGED, "MSG-4", requirement_refs=["REQ-2"])]),
]


def new_definition(index: int, position: int, **account: Any) -> Change:
    said = [{"sentence_id": "S10", **account}]
    return index, ("passages", position), {"passage_id": "P9", "kind": "amendment", "place": place_of("MSG-4", DEFINITION_CHANGED), "sentences": said}


LATER_WISH_FOR_THE_DESK: list[PlanChange] = listed([sentence("S7", LATER_WISH, "MSG-2", requirement_refs=["REQ-2"])])
WISH_BESIDE_A_DEFINITION_AMENDED: list[PlanChange] = [(("amendments", "S4"), [place_of("MSG-2", LATER_WISH)]), *LATER_WISH_FOR_THE_DESK]
WISH_BESIDE_A_DEFINITION_REPLACED: list[PlanChange] = [
    (of_sentence("S4"), {"sentence_id": "S4", "place": EXAMPLE_PACK["sentences"][3]["place"], "taken_back_by": place_of("MSG-2", LATER_WISH)}),
    *LATER_WISH_FOR_THE_DESK,
]
WISH_BESIDE_A_DEFINITION_TAKEN_BACK: Change = (1, ("passages", 0, "sentences", 1), {"sentence_id": "S4", "taken_back_by": place_of("MSG-2", LATER_WISH)})

OLD_NUMBER_DEFINED: list[PlanChange] = listed([sentence("W-5", OLD_NUMBER, "PLAN-words", defines="old number")])


def old_number_explained(index: int) -> Change:
    return index, ("terms", 1), {"term": "old number", "place": place_of("PLAN-words", OLD_NUMBER)}


def shape_keeps(item_ref: str) -> list[Change]:
    return [(index, ("agreements", 0), {**PHONE_SHAPE, "keeps_acceptance_item_ref": item_ref}) for index in (0, 1)]


PARAGRAPH_FOR_BOTH: list[PlanChange] = [*WISH_OF_THE_SECOND_DAY, (("sentences", 1, "requirement_refs"), ["REQ-1", "REQ-2"])]
PARAGRAPH_AT_THE_DESK: Change = (
    1,
    ("passages", 2),
    {
        "passage_id": "P3",
        "kind": "user_words",
        "place": place_of("MSG-1", FIRST_PARAGRAPH),
        "sentences": [{"sentence_id": "S1", "built_by_request_ids": ["WR-1"]}, {"sentence_id": "S2", "built_here": ["AI-3"]}],
    },
)
CHANGE_AT_THE_DESK: Change = (1, ("passages", 3), {**second_day(built_by_request_ids=["WR-1"])[2], "passage_id": "P4"})


def stated_by_the_plan(index: int, position: int, words: str, source_ref: str) -> Change:
    stated = {"agreement_id": "AG-9", "kind": "name", "value": words, "owner_request_id": f"WR-{index + 1}", "used_by_request_ids": []}
    return index, ("agreements", position), {**stated, "filled": {"by": "program", "from": source_ref}}


def excluded_too(ref: str) -> tuple[list[PlanChange], list[Change]]:
    plan = [(("exclusions", 1), {"what_ref": ref, "because": SAID_LATER, "names": ["PU-1"]})]
    return plan, [(0, ("not_built_here", 2), {"what_ref": ref, "built_by_request_id": None, "because": SAID_LATER})]


DOCUMENT_FOR_NEITHER: list[PlanChange] = [
    (("exclusions", index + 1), {"what_ref": "DOC-9", "because": why, "names": [unit]}) for index, (why, unit) in enumerate(((SAID_LATER, "PU-1"), (NO_NUMBER_CHANGED, "PU-2")))
]


def document_left_out(index: int, position: int, because: str) -> Change:
    return index, ("not_built_here", position), {"what_ref": "DOC-9", "built_by_request_id": None, "because": because}


def wish_replaced_by(number: int, later: Record, *more: PlanChange) -> tuple[list[PlanChange], list[Change]]:
    name = f"S{number}"
    account = {"sentence_id": name, "taken_back_by": later}
    plan = [(("sentences", number - 1), {**account, "place": EXAMPLE_PACK["sentences"][number - 1]["place"]}), *more]
    return plan, [(0, ("passages", 0, "sentences", number - 1), account)]


def replaced_by_nobody(number: int) -> dict[str, list[str]]:
    return {"workgraph": [f"taken_back_by_no_later_words: S{number}"]}


DECISION_OF_ITS_OWN: Record = {"decision_ref": "DEC-4", "place": place_of("PLAN-words", SHOWS_THE_VALUE)}
BY_A_DECISION_ELSEWHERE = wish_replaced_by(1, DECISION_OF_ITS_OWN["place"], (("decisions", 2), {**DECISION_OF_ITS_OWN, "names": ["PU-1"]}))

LIST_OF_WORDS = place_of("PLAN-words", SOURCES["PLAN-words"].partition("\n\n")[2])
BY_THE_LIST_OF_WORDS = wish_replaced_by(1, place_of("PLAN-words", QUIET_AT_THE_DESK))


AT_THE_END = "at the end"


def user_source(name: str) -> PlanChange:
    return ("user_sources", AT_THE_END), name


MESSAGE_WITH_THE_TITLE: list[PlanChange] = [
    (("sources", "MSG-8"), SOURCES["MSG-8"]),
    *listed([sentence("S14", TITLE_WITH_A_UNIT, "MSG-8", binds_nothing_because=TITLE), sentence("S15", WITH_ITS_SPACES, "MSG-8", requirement_refs=["REQ-1"])]),
]
SPACES_BUILT: Record = {"sentence_id": "S15", "built_here": ["AI-1"]}

STORE_IS_THERE: list[PlanChange] = [(("project_files", "src/member-store.ts"), "export function saveMember() {}")]
FILES_WITHOUT_A_TEXT = {**EXAMPLE_PACK["project_files"], "src/session.ts": None, "docs/readme.txt": None}
OLD_ROWS: Record = {"name": "readRows", "file": "src/old-rows.ts", "made_by_plan_unit_id": None}
PAGE_READS_ITS_STORE: Change = (0, ("read_set",), ["src/session.ts", "src/member-store.ts"])


def own_test_in(index: int, path: str, *files: str) -> list[Change]:
    return [(index, ("own_tests", 0, "path"), path), (index, ("write_set_candidates",), [*files, path])]


PAGE_FILES = ("src/member-page.ts", "src/member-store.ts")
DESK_CHANGES_NO_FILE: list[Change] = [(1, ("write_set_candidates",), []), (1, ("own_tests",), [])]
IMPORT_FOLDER_FOR_BOTH: list[PlanChange] = [*IMPORT_FOLDER, place_given(0, *PAGE_FILES, "src/import/")]
IMPORT_TEXTS_MADE_BY_THE_PAGE: list[Change] = [
    *shape_keeps("AI-1"),
    place_carried(0, *PAGE_FILES, "src/import/"),
    (0, ("write_set_candidates", 3), "src/import/texts.ts"),
    new_files(0, "src/import/", "src/import/texts.ts"),
    *IMPORT_IN_ITS_FOLDER,
    (1, ("write_set_candidates", 2), "src/import/texts.ts"),
]

LINE_ABOUT_THE_SEARCH = PAGE_SECTION.partition("\n\n")[2]
SEARCH_EXPLAINED: Record = {"term": "member find", "place": place_of("PLAN-members", LINE_ABOUT_THE_SEARCH)}
SEARCH_DEFINED_BY_THE_UNIT: PlanChange = (of_sentence("PU-1.5", "defines"), "member find")
BOTH_EXPLAIN_THE_SEARCH: list[Change] = [(index, ("terms", 1), SEARCH_EXPLAINED) for index in (0, 1)]
PAGE_NEVER_CHANGED: list[PlanChange] = [
    (("amendments",), {}),
    (("sources", "PLAN-members"), SOURCES["PLAN-members"].removesuffix(f"\n\n{PAGE_CHANGE}")),
    *((("sentences", -1), None) for _ in CHANGE_SENTENCES),
]
WITHOUT_THE_CHANGE_OF_THE_PAGE: list[Change] = [(0, ("passages", 4), None), (0, ("done_when", 1), None)]
BOTH_SEEN_FROM_THE_DESK: list[Change] = [(1, ("passages", 2), CHANGE_SEEN_FROM_THE_DESK), (1, ("passages", 3), UNIT_SEEN_FROM_THE_DESK)]
FIELD_DEFINED_BY_THE_UNIT: list[PlanChange] = [(of_sentence("PU-1.4", "defines"), "phone_number")]
FIELD_EXPLAINED_IN_BOTH: list[Change] = [
    (index, ("terms", 1), {"term": "phone_number", "place": place_of("PLAN-members", LINE_ABOUT_THE_SEARCH)}) for index in (0, 1)
]

VALUE_IN_A_DECISION: list[PlanChange] = [
    *VALUE_SHOWN,
    (("decisions", 3), {"decision_ref": "DEC-6", "place": place_of("PLAN-words", f"{VALUE_MEANS} {NO_VALUE}"), "names": ["PU-2"]}),
]
VALUE_AMENDED: PlanChange = (("amendments", "DEC-6"), [place_of("PLAN-later-words", VALUE_CHANGED)])


def value_decided(text: str, **accounts: list[Record]) -> Change:
    return 1, ("decisions", 3), {"decision_ref": "DEC-6", "place": place_of("PLAN-words", text), **accounts}


VALUE_EXPLAINED: list[Change] = [
    VALUE_CARRIED,
    VALUE_DEFINED_FOR_THE_PAGE,
    value_defined(1, f"{VALUE_MEANS} {NO_VALUE}"),
    value_decided(f"{VALUE_MEANS} {NO_VALUE}", sentences=[{"sentence_id": name, "defines": "Value"} for name in ("W-1", "W-2")]),
]


def printed_later(index: int, position: int, kind: str, place: Record, *accounts: Record) -> Change:
    return index, ("passages", position), {"passage_id": "P8", "kind": kind, "place": place, "sentences": list(accounts)}


def later_wish_built_at_the_desk(kind: str) -> Change:
    return printed_later(1, 2, kind, place_of("MSG-2", LATER_WISH), {"sentence_id": "S7", "built_here": ["AI-3"]})


def later_wish_of_the_desk_on_the_page(kind: str) -> Change:
    return printed_later(0, 5, kind, place_of("MSG-2", LATER_WISH), {"sentence_id": "S7", "built_by_request_ids": ["WR-2"]})


def printed_change(index: int, position: int, source_ref: str) -> Change:
    return index, ("passages", position), {"passage_id": "P8", "kind": "amendment", "place": place_of(source_ref, SOURCES[source_ref])}


ONLY_TAKES_BACK = "it only takes the import back"


def import_taken_back(*more: Record) -> list[PlanChange]:
    taken_back = {"sentence_id": "S4", "place": EXAMPLE_PACK["sentences"][3]["place"], "taken_back_by": place_of("MSG-10", NO_IMPORT)}
    return [(of_sentence("S4"), taken_back), *listed([sentence("S16", NO_IMPORT, "MSG-10", binds_nothing_because=ONLY_TAKES_BACK), *more])]


NO_IMPORT_PRINTED: list[Change] = [
    (1, ("passages", 0, "sentences", 1), {"sentence_id": "S4", "taken_back_by": place_of("MSG-10", NO_IMPORT)}),
    *(
        printed_later(index, position, "user_words", place_of("MSG-10", NO_IMPORT), {"sentence_id": "S16", "binds_nothing_because": ONLY_TAKES_BACK})
        for index, position in ((0, 5), (1, 2))
    ),
]
BUILT_AT_THE_DESK: Record = {"built_here": ["AI-3"]}
STILL_ASKED_FOR: dict[str, tuple[list[PlanChange], list[Change]]] = {
    "the_answer_of_the_user": (
        [*import_taken_back(), (of_sentence("S6", "requirement_refs"), ["REQ-1", "REQ-2"])],
        [
            (1, ("passages", 3), {"passage_id": "P3", "kind": "question", "place": place_of("ASKED-1", QUESTION)}),
            (
                1,
                ("passages", 4),
                {"passage_id": "P4", "kind": "user_words", "place": place_of("ANSWER-1", ANSWER), "sentences": [{"sentence_id": "S6", **BUILT_AT_THE_DESK}]},
            ),
        ],
    ),
    "a_document_of_the_user": (
        import_taken_back(sentence("S17", RULES_OF_THE_DESK, "HANDBOOK", requirement_refs=["REQ-2"])),
        [
            (
                1,
                ("passages", 3),
                {
                    "passage_id": "P3",
                    "kind": "user_words",
                    "place": place_of("HANDBOOK", RULES_OF_THE_DESK),
                    "sentences": [{"sentence_id": "S17", **BUILT_AT_THE_DESK}],
                },
            )
        ],
    ),
}
ASKED_FOR_BY_THE_QUESTION: list[PlanChange] = [*import_taken_back(sentence("S17", QUESTION, "ASKED-1", requirement_refs=["REQ-2"])), user_source("ASKED-1")]
QUESTION_BUILT_AT_THE_DESK: list[Change] = [
    (0, ("passages", 2, "sentences"), [{"sentence_id": "S17", "built_by_request_ids": ["WR-2"]}]),
    (
        1,
        ("passages", 3),
        {"passage_id": "P3", "kind": "question", "place": place_of("ASKED-1", QUESTION), "sentences": [{"sentence_id": "S17", **BUILT_AT_THE_DESK}]},
    ),
]

FIRST_CHANGE_DEFINES_THE_VALUE: list[PlanChange] = [
    VALUE_SHOWN[0],
    *listed([sentence("W-1", NEW_VALUE, "PLAN-later-words", defines="Value")]),
    (("decisions", 3), {"decision_ref": "DEC-6", "place": place_of("PLAN-words", VALUE_MEANS), "names": ["PU-2"]}),
    (("amendments", "DEC-6"), [place_of(name, SOURCES[name]) for name in ("PLAN-later-words", "PLAN-last-words")]),
]
FIRST_CHANGE_PRINTED: list[Change] = [
    VALUE_CARRIED,
    value_decided(VALUE_MEANS),
    printed_later(1, 2, "amendment", place_of("PLAN-later-words", VALUE_CHANGED), {"sentence_id": "W-1", "defines": "Value"}),
    *((index, ("terms", 1), {"term": "Value", "place": place_of("PLAN-later-words", NEW_VALUE)}) for index in (0, 1)),
]

TWO_WISHES_IN_ONE_LATER_MESSAGE: list[PlanChange] = [
    (("amendments", "S1"), [place_of("MSG-3", FIRST_WISH)]),
    *listed([sentence("S8", FIRST_WISH, "MSG-3", requirement_refs=["REQ-1"]), sentence("S9", SECOND_WISH, "MSG-3", binds_nothing_because="so it is today")]),
]
FIRST_WISH_BUILT: Record = {"sentence_id": "S8", "built_here": ["AI-1"]}

PLUS_NUMBER_EXPLAINED = f"{PLUS_NUMBER} {NO_PLUS_NUMBER_AT_THE_DESK}"
PLUS_NUMBER_PLACES = numbered_sentences("S9", {"source_ref": "MSG-8", "start_offset": 0, "end_offset": len(PLUS_NUMBER_EXPLAINED)}, {"MSG-8": PLUS_NUMBER_EXPLAINED})
PLUS_NUMBER_DEFINED: list[PlanChange] = [
    (("sources", "MSG-8"), PLUS_NUMBER_EXPLAINED),
    user_source("MSG-8"),
    (("sentences", len(EXAMPLE_PACK["sentences"])), {**PLUS_NUMBER_PLACES[0], "defines": "plus number"}),
]
SECOND_SENTENCE_NUMBERED: PlanChange = (
    ("sentences", len(EXAMPLE_PACK["sentences"]) + 1),
    {**PLUS_NUMBER_PLACES[1], "binds_nothing_because": "so it is today"},
)
PLUS_NUMBER_PRINTED: list[Change] = [
    (
        0,
        ("terms", 1),
        {
            "term": "plus number",
            "place": {**PLUS_NUMBER_PLACES[0]["place"], "end_offset": len(PLUS_NUMBER_EXPLAINED), "text_sha256": sha256_text(PLUS_NUMBER_EXPLAINED)},
        },
    ),
    (0, ("input_meanings", 0, "repeated"), "the last plus number counts"),
]

VOLUNTEER_DEFINED: list[PlanChange] = listed([sentence("W-4", VOLUNTEER, "PLAN-words", defines="Volunteer")])
VOLUNTEER_IN_A_REASON: Change = (
    1,
    ("passages", 1, "sentences", 3),
    {"sentence_id": "PU-2.4", "context_because": "The volunteer at the desk is signed in before the page opens."},
)
VOLUNTEER_EXPLAINED: Change = (1, ("terms", 1), {"term": "Volunteer", "place": place_of("PLAN-words", VOLUNTEER)})
VOLUNTEER_IN_THE_WRITERS_REASON: Change = (1, ("done_when", 0, "filled", "why"), "No item opens the page as a volunteer who is not at the desk.")
TITLE_FOR_THE_VOLUNTEER = "the title, which the volunteer reads on the wall"
VOLUNTEER_BESIDE_A_TITLE: list[PlanChange] = [*VOLUNTEER_DEFINED, (of_sentence("PU-2.1", "binds_nothing_because"), TITLE_FOR_THE_VOLUNTEER)]
TITLE_BINDS_NOTHING: Change = (1, ("passages", 1, "sentences", 0, "binds_nothing_because"), TITLE_FOR_THE_VOLUNTEER)
CARD_FIVE: Record = {"decision_id": "CARD-5", "card_version": 1, "cited_plan_unit_ids": ["PU-1"], "place": place_of("MORE-CARDS", VOLUNTEER_ON_THE_PAGE)}
CARD_NAMES_A_VOLUNTEER: PlanChange = (("context_records", 1), CARD_FIVE)

DATES_DEFINED = {"next year": NEXT_YEAR_MEANS, "January": JANUARY_MEANS}
NEXT_YEAR_DEFINED: list[PlanChange] = listed([sentence(f"W-{term}", text, "PLAN-dates", defines=term) for term, text in DATES_DEFINED.items()])
NEXT_YEAR_EXPLAINED: list[Change] = [
    (index, ("terms", number), {"term": term, "place": place_of("PLAN-dates", text)})
    for index in (0, 1)
    for number, (term, text) in enumerate(DATES_DEFINED.items(), start=1)
]


SAID_ON_THE_THIRD_DAY = place_of("MSG-6", NO_TEXT_MESSAGES)
NO_MESSAGES_LISTED: list[PlanChange] = listed([sentence("S11", NO_TEXT_MESSAGES, "MSG-6", binds_nothing_because="it only changes S5")])
LATER_WISH_CHANGED: list[PlanChange] = [(("amendments", "S5"), [SAID_ON_THE_THIRD_DAY]), *NO_MESSAGES_LISTED]
LATER_WISH_TAKEN_BACK: list[PlanChange] = [
    (of_sentence("S5"), {"sentence_id": "S5", "place": place_of("MSG-1", THIRD_PARAGRAPH), "taken_back_by": SAID_ON_THE_THIRD_DAY}),
    *NO_MESSAGES_LISTED,
]


def no_messages_in_both(kind: str) -> list[Change]:
    account = {"sentence_id": "S11", "binds_nothing_because": "it only changes S5"}
    return [printed_later(index, position, kind, SAID_ON_THE_THIRD_DAY, account) for index, position in ((0, 5), (1, 2))]


PLUS_TAKEN_BACK: list[PlanChange] = listed(
    [
        {"sentence_id": "S7", "place": place_of("MSG-2", LATER_WISH), "taken_back_by": place_of("MSG-5", NO_PLUS_AFTER_ALL)},
        sentence("S8", NO_PLUS_AFTER_ALL, "MSG-5", requirement_refs=["REQ-1"]),
    ]
)
NO_PLUS_BUILT: Change = printed_later(0, 5, "user_words", place_of("MSG-5", NO_PLUS_AFTER_ALL), {"sentence_id": "S8", "built_here": ["AI-1"]})
OLD_WISH_BESIDE_IT: Change = (
    0,
    ("passages", 6),
    {
        "passage_id": "P7",
        "kind": "user_words",
        "place": place_of("MSG-2", LATER_WISH),
        "sentences": [{"sentence_id": "S7", "taken_back_by": place_of("MSG-5", NO_PLUS_AFTER_ALL)}],
    },
)

LABEL_OF_THE_CARD: Record = {**SAVED_ELEMENT, "agreement_id": "AG-9", "value": "a second box labelled Other phone"}
LOOKS_FOR_THE_LABEL: Change = (0, ("check_looks_for", 1, "looks_for", 4), "Other phone")
SHOWS_THE_LABEL: Change = (0, ("done_when", 0, "expected_result"), 'saveMember with phone null leaves a quiet member without an "Other phone"')
WITH_THE_OTHER_PHONE = "Stores one member with its Other phone. The caller passes null for no phone."
SAID_OF_THE_BOX: Record = {"source_ref": "MSG-8", "start_offset": 0, "end_offset": len(SECOND_BOX), "text_sha256": sha256_text(SECOND_BOX)}
LABEL_OF_THE_USER: list[PlanChange] = [
    (("sources", "MSG-8"), SECOND_BOX),
    user_source("MSG-8"),
    *listed([{"sentence_id": "S9", "place": SAID_OF_THE_BOX, "requirement_refs": ["REQ-1"]}]),
]
SECOND_BOX_BUILT: Change = printed_later(0, 5, "user_words", SAID_OF_THE_BOX, {"sentence_id": "S9", "built_here": ["AI-1"]})

MESSAGE_NOBODY_LISTED: list[PlanChange] = [(("sources", "MSG-8"), SOURCES["MSG-8"]), user_source("MSG-8")]
NO_COMMENT_RULE: Record = {"mode": "off", "decision_ref": "DEC-2"}

SHOWS_THE_OLD_NUMBER: Record = {"decision_ref": "DEC-7", "place": place_of("PLAN-day-two", OLD_NUMBER_OVER_TWO_LINES)}
KEEPS_THE_ENTRIES: Record = {"decision_ref": "DEC-8", "place": place_of("PLAN-day-two", ENTRIES_BY_DAY)}
OLD_NUMBER_SHOWN: list[PlanChange] = [*OLD_NUMBER_DEFINED, (("decisions", 2), {**SHOWS_THE_OLD_NUMBER, "names": ["PU-2"]})]
ENTRIES_KEPT: list[PlanChange] = [
    (("decisions", 2), {**KEEPS_THE_ENTRIES, "names": ["PU-2"]}),
    *listed([sentence("W-6", ENTRY, "PLAN-day-two", defines="Entry")]),
]
ENTRY_EXPLAINED: Change = (1, ("terms", 1), {"term": "Entry", "place": place_of("PLAN-day-two", ENTRY)})

KEY_DEFINED: list[PlanChange] = listed([sentence("W-8", KEY, "PLAN-day-two", defines="Key")])
KEY_EXPLAINED: Change = (1, ("terms", 1), {"term": "Key", "place": place_of("PLAN-day-two", KEY)})

HELPER_ON_DUTY: Change = (1, ("done_when", 0, "filled", "why"), "No item opens the page as a helper on duty.")


def more_words_explained(term: str, entry: str, *changes: Change) -> tuple[list[PlanChange], list[Change]]:
    explained: Change = (1, ("terms", 1), {"term": term, "place": place_of("PLAN-more-words", entry)})
    return listed([sentence("W-10", entry, "PLAN-more-words", defines=term)]), [explained, *changes]


NO_PLUS_AT_THE_DESK: Record = {"decision_ref": "DEC-9", "place": place_of("PLAN-day-two", WITHOUT_ITS_PLUS)}
DECISION_NOT_FOR_THE_PAGE: list[PlanChange] = [
    (("decisions", 2), {**NO_PLUS_AT_THE_DESK, "names": ["PU-2"]}),
    *listed([sentence("W-7", PLUS, "PLAN-day-two", defines="Plus")]),
    *excluded_too("DEC-9")[0],
]
REQUIREMENT_NOT_FOR_THE_PAGE: list[PlanChange] = [
    *listed([sentence("S7", LATER_WISH, "MSG-2", requirement_refs=["REQ-2"]), sentence("W-7", PLUS, "PLAN-day-two", defines="Plus")]),
    *excluded_too("REQ-2")[0],
]


def plus_explained(index: int) -> Change:
    return index, ("terms", 1), {"term": "Plus", "place": place_of("PLAN-day-two", PLUS)}


NUMBERED_BY_THE_PROGRAM = plan_sentences("PU-2-list", LIST_OF_THE_DESK, {2: ["AI-3"], 3: ["AI-3"], 4: ["AI-3"]}, "PLAN-desk-list")
LIST_FOR_THE_DESK: list[PlanChange] = [(("amendments", "PU-2"), [place_of("PLAN-desk-list", LIST_OF_THE_DESK)]), *listed(NUMBERED_BY_THE_PROGRAM)]
LIST_BUILT_AT_THE_DESK: Change = printed_later(
    1,
    2,
    "amendment",
    place_of("PLAN-desk-list", LIST_OF_THE_DESK),
    {"sentence_id": "PU-2-list.1", "binds_nothing_because": TITLE},
    *({"sentence_id": f"PU-2-list.{number}", "built_here": ["AI-3"]} for number in (2, 3, 4)),
)

DECISION_FOR_THE_DESK: list[Change] = [(1, ("decisions", 2), NO_PLUS_AT_THE_DESK), plus_explained(1), *excluded_too("DEC-9")[1]]
REQUIREMENT_FOR_THE_DESK: list[Change] = [later_wish_built_at_the_desk("user_words"), plus_explained(1), *excluded_too("REQ-2")[1]]

CARD_SIX: Record = {**CARD_FIVE, "decision_id": "CARD-6", "place": place_of("MORE-CARDS", SECOND_NUMBER_ON_THE_PAGE)}
CARD_MARKS_ITS_NAME: PlanChange = (("context_records", 1), CARD_SIX)
SAYS_THE_NAME_OF_THE_CARD: dict[str, Change] = {
    "the_objective": (0, ("objective",), "Build PU-1 with a Second number."),
    "the_meaning_of_an_input": (0, ("input_meanings", 0, "repeated"), "the last Second number counts"),
    "the_reason_of_the_writer": (0, ("agreements", 1, "filled", "why"), "It leaves room for a Second number."),
    "the_reason_of_the_writer_in_small_letters": (0, ("agreements", 1, "filled", "why"), "It leaves room for a second number."),
}
A_SECOND_NUMBER_SOME_DAY = "The page may get a second number one day."
SAID_OF_THE_SECOND_NUMBER: Record = {"source_ref": "MSG-8", "start_offset": 0, "end_offset": len(A_SECOND_NUMBER_SOME_DAY), "text_sha256": sha256_text(A_SECOND_NUMBER_SOME_DAY)}
SECOND_NUMBER_OF_THE_USER: list[PlanChange] = [
    (("sources", "MSG-8"), A_SECOND_NUMBER_SOME_DAY),
    user_source("MSG-8"),
    *listed([{"sentence_id": "S9", "place": SAID_OF_THE_SECOND_NUMBER, "binds_nothing_because": "it is for a later year"}]),
]
MEANINGS_OF_THE_OTHER_PHONE = {"empty": "removes it", "missing": "changes nothing", "repeated": "the last one counts"}
INPUT_FOR_THE_OTHER_PHONE: Record = {"way_in": "command member set", "input": "Other phone", **MEANINGS_OF_THE_OTHER_PHONE}
ITEM_WITHOUT_THE_OTHER_PHONE = f'{EXAMPLE_PACK["acceptance_items"]["AI-2"]} No box is called "Other phone".'
TITLE_WITHOUT_THE_OTHER_PHONE = 'the title, which the "Other phone" does not change'
NEXT_YEAR_WITH_THE_OTHER_PHONE = f'{NEXT_YEAR}, with the "Other phone"'
WRITER_SAYS_THE_NAME: Change = (0, ("agreements", 1, "filled", "why"), 'The plan leaves room for the "Other phone".')
OTHER_PHONE_ELSEWHERE_IN_THE_PLAN: list[tuple[str, list[PlanChange], list[Change]]] = [
    (
        "an_input_of_the_plan",
        [(("inputs", 3), {"plan_unit_id": "PU-1", **INPUT_FOR_THE_OTHER_PHONE})],
        [(0, ("input_meanings", 2), {**INPUT_FOR_THE_OTHER_PHONE, "filled": BY_THE_PROGRAM})],
    ),
    ("an_item_of_the_plan", [(("acceptance_items", "AI-2"), ITEM_WITHOUT_THE_OTHER_PHONE)], [(0, ("acceptance_criteria", 1), ITEM_WITHOUT_THE_OTHER_PHONE)]),
    (
        "a_reason_of_the_plan",
        [(of_sentence("PU-1.1", "binds_nothing_because"), TITLE_WITHOUT_THE_OTHER_PHONE)],
        [(0, ("passages", 1, "sentences", 0, "binds_nothing_because"), TITLE_WITHOUT_THE_OTHER_PHONE)],
    ),
    (
        "an_exclusion_of_the_plan",
        [(("exclusions", 0, "because"), NEXT_YEAR_WITH_THE_OTHER_PHONE)],
        [(index, ("not_built_here", 0, "because"), NEXT_YEAR_WITH_THE_OTHER_PHONE) for index in (0, 1)],
    ),
    ("a_file_of_the_project", [(("project_files", "src/session.ts"), 'export const label = "Other phone"')], []),
]
CARD_SEVEN: Record = {**CARD_FIVE, "decision_id": "CARD-7", "place": place_of("MORE-CARDS", FILES_IN_A_CARD)}
CARD_EIGHT: Record = {**CARD_FIVE, "decision_id": "CARD-8", "place": place_of("MORE-CARDS", ONE_WORD_NAMES_IN_A_CARD)}
CARD_NINE: Record = {**CARD_FIVE, "decision_id": "CARD-9", "cited_plan_unit_ids": ["PU-2"], "place": place_of("MORE-CARDS", FOLDER_IN_A_CARD)}
SAYS_A_NAME_OF_ONE_WORD = {
    "in_small_letters": ("a blank line counts as none", None),
    "at_the_beginning_of_a_sentence": ("Blank lines count as none.", None),
    "at_the_beginning_of_the_next_sentence": ("The last one counts. Blank lines do not.", None),
    "at_the_beginning_of_an_entry": ("- Blank lines count as none.", None),
    "at_the_beginning_of_a_file_name": ("Blank.tsx holds the row.", "Blank"),
    "inside_a_sentence": ("the row says Blank", "Blank"),
    "in_marks": ('the row says "blank"', "Blank"),
    "in_marks_at_the_beginning": ('"Blank" stands in the row', "Blank"),
    "in_single_marks": ("'blank' stands in the row", "Blank"),
    "as_an_address": ("/none stays as it is", "/none"),
}

DRIVER_MADE_BEFORE: Record = {"kind": "prerequisite", "command": "npm run driver", "driver_plan_unit_id": "PU-0"}

OUT_OF_REACH: Record = {"kind": "unreachable", "decision_ref": "DEC-77"}


def rule_of_both(field: str, rule: Any) -> tuple[list[PlanChange], list[Change]]:
    return [(("plan_units", index, "build_rules", field), rule) for index in (0, 1)], [(index, ("unit_stage_card", field), rule) for index in (0, 1)]


def rule_of_the_desk(field: str, rule: Any) -> tuple[list[PlanChange], list[Change]]:
    return [(("plan_units", 1, "build_rules", field), rule)], [(1, ("unit_stage_card", field), rule)]


NAMES_NOBODY_HAS: list[tuple[PlanChange, list[Change], str]] = [
    ((("decisions", 0, "names"), ["PU-1", "PU-9", "REQ-2"]), [], "PU-9 in decisions/DEC-1"),
    ((("exclusions", 0, "names"), ["REQ-9"]), [(0, ("not_built_here", 0), None), (1, ("not_built_here", 0), None)], "REQ-9 in exclusions/S5"),
    ((("journeys", "J-1"), ["PU-1", "PU-2", "PU-8"]), [], "PU-8 in journeys/J-1"),
    ((("inputs", 0, "plan_unit_id"), "PU-9"), [(0, ("input_meanings", 0), None)], "PU-9 in inputs/form on /me / Phone"),
    ((("context_records", 0, "cited_plan_unit_ids"), ["PU-9"]), [(0, ("context_records", 0), None)], "PU-9 in context_records/CARD-4"),
    (
        (("plan_units", 0, "acceptance_item_refs"), ["AI-1", "AI-2", "AI-8"]),
        [
            (0, ("source_acceptance_unit_ids",), ["AI-1", "AI-2", "AI-8"]),
            (0, ("check_looks_for", 2), {"acceptance_item_ref": "AI-8", "looks_for": ["/me"]}),
        ],
        "AI-8 in plan_units/PU-1",
    ),
    (
        (("journeys", "J-9"), ["PU-2"]),
        [
            (1, ("source_acceptance_unit_ids",), ["AI-3", "J-1", "J-9"]),
            (1, ("check_looks_for", 2), {"acceptance_item_ref": "J-9", "looks_for": ["/import"]}),
        ],
        "J-9 in journeys/J-9",
    ),
    ((of_sentence("S1", "requirement_refs"), ["REQ-1", "PU-1"]), [], "PU-1 in sentences/S1"),
    ((of_sentence("PU-1.2", "acceptance_item_refs"), ["AI-9"]), [], "AI-9 in sentences/PU-1.2"),
    ((("plan_units", 1, "must_call", 1, "made_by_plan_unit_id"), "PU-9"), [], "PU-9 in plan_units/PU-2"),
    ((("plan_units", 0, "build_rules", "driver"), DRIVER_MADE_BEFORE), [], "PU-0 in plan_units/PU-1"),
    ((("plan_units", 1, "build_rules", "driver"), MAKES_THE_DRIVER), [], "AI-0 in plan_units/PU-2"),
    ((("plan_units", 0, "build_rules", "feature_folder", "decision_ref"), "DEC-77"), [(0, ("feature_folder", "decision_ref"), "DEC-77")], "DEC-77 in plan_units/PU-1"),
    ((("plan_units", 0, "build_rules", "driver"), OUT_OF_REACH), [(0, ("unit_stage_card", "driver"), OUT_OF_REACH)], "DEC-77 in plan_units/PU-1"),
]

DECISION_CHANGED_BY_A_PARAGRAPH: list[PlanChange] = [
    VALUE_SHOWN[0],
    (("amendments", "DEC-4"), [place_of("PLAN-members", DESK_ONLY)]),
    (("amendments", "PU-1", 1), place_of("PLAN-members", DESK_ONLY)),
]

CHANGED_PLANS: list[tuple[str, list[PlanChange], list[Change], dict[str, list[str]]]] = [
    ("pack_with_a_remark", [(("remark",), "Add a search box too.")], [], {"workgraph": [f"pack_differs_from_its_form: {REMARK_REFUSED}"]}),
    ("two_decisions_under_one_name", [(("decisions", 2), {**EXAMPLE_PACK["decisions"][0], "names": []})], [], {"workgraph": ["stated_twice: DEC-1 in the plan"]}),
    ("two_plan_units_under_one_name", [(("plan_units", 2), EXAMPLE_PACK["plan_units"][1])], [], {"workgraph": ["stated_twice: PU-2 in the plan"]}),
    (
        "document_the_plan_asks_for",
        [(("plan_units", 0, "build_rules", "document_refs"), ["DOC-9"])],
        [(0, ("unit_stage_card", "document_refs"), ["DOC-9"])],
        {},
    ),
    (
        "file_in_the_folder_the_plan_gives_the_unit",
        [place_given(0, "src/")],
        [place_carried(0, "src/"), (0, ("write_set_candidates", 3), "src/session.ts"), new_files(0, "src/", "src/member-page.ts")],
        {},
    ),
    (
        "silencing_switch_the_plan_asks_for",
        [(("plan_units", 0, "build_rules", "silencing_switch_refs"), ["SWITCH-1"])],
        [(0, ("unit_stage_card", "silencing_switch_refs"), ["SWITCH-1"])],
        {},
    ),
    ("plan_unit_without_build_rules", [(("plan_units", 0, "build_rules"), None)], [], {"workgraph": ["pack_does_not_say: build_rules of plan_units/PU-1"]}),
    ("pack_silent_on_its_versions", [(("plan_versions",), None)], [], {"workgraph": ["pack_does_not_say: plan_versions"]}),
    ("request_of_the_first_version_beside_one_of_the_second", SECOND_VERSION, [(1, PLAN_VERSION, "PACK-2")], {}),
    (
        "request_of_the_first_version_whose_unit_the_second_amends",
        [*SECOND_VERSION, *REFUSAL_AMENDED],
        [(0, PLAN_VERSION, "PACK-2")],
        {"WR-2": ["text_not_carried: amendment of PU-2"]},
    ),
    ("pack_silent_on_questions", [(("questions",), None)], [], {"workgraph": ["pack_does_not_say: questions"]}),
    ("pack_silent_on_journeys", [(("journeys",), None)], [], {"workgraph": ["pack_does_not_say: journeys"]}),
    (
        "place_given_as_a_pattern",
        [place_given(0, "src/**")],
        [],
        {
            "workgraph": [
                "pack_differs_from_its_form: plan_units/PU-1/build_rules/feature_folder: "
                "{'kind': 'not_applicable', 'decision_ref': 'DEC-2', 'paths': ['src/**']} is not valid under any of t"
            ]
        },
    ),
    (
        "planned_file_that_nobody_makes",
        [],
        [(1, ("write_set_candidates",), []), (1, ("own_tests",), [])],
        {"workgraph": ["planned_file_nobody_makes: src/import-page.ts"]},
    ),
    (
        "unit_that_changes_no_file_of_the_project",
        [place_given(1, "src/rows.ts")],
        [place_carried(1, "src/rows.ts"), works_in(1, "src/rows.ts"), *DESK_CHANGES_NO_FILE],
        {},
    ),
    ("one_file_written_side_by_side", OLD_FILE_FOR_BOTH, written_side_by_side("parallel_ok"), {"workgraph": ["file_changed_side_by_side: src/texts.ts"]}),
    ("one_file_written_after_a_soft_reference", OLD_FILE_FOR_BOTH, written_side_by_side("soft"), {"workgraph": ["file_changed_side_by_side: src/texts.ts"]}),
    ("one_file_written_before_the_other_is_done", OLD_FILE_FOR_BOTH, written_side_by_side("blocks_completion"), {"workgraph": ["file_changed_side_by_side: src/texts.ts"]}),
    ("one_old_file_written_one_after_the_other", OLD_FILE_FOR_BOTH, BOTH_WRITE_THE_FILE, {}),
    (
        "one_old_file_written_first_by_the_second_request",
        OLD_FILE_FOR_BOTH,
        [
            *BOTH_WRITE_THE_FILE,
            *((index, ("agreements", 0, "keeps_acceptance_item_ref"), "AI-3") for index in (0, 1)),
            *NO_ORDER,
            (0, ("ordering", "required_before_start"), ["WR-2"]),
        ],
        {"workgraph": ["journey_not_held_by_the_last: J-1 in WR-2"]},
    ),
    (
        "one_old_file_changed_and_not_read",
        OLD_FILE_FOR_BOTH,
        [*BOTH_WRITE_THE_FILE, (0, ("read_set",), ["src/session.ts"])],
        {"WR-1": ["file_to_read_left_out: src/texts.ts"]},
    ),
    (
        "one_new_file_in_two_requests_without_an_agreement",
        TEXTS_FOR_BOTH,
        [*DESK_BUILT_BESIDE_THE_PAGE, *TEXTS_WRITTEN_BY_BOTH],
        {"WR-1": ["hole_sharing_without_agreement: WR-2"], "WR-2": ["hole_sharing_without_agreement: WR-1"]},
    ),
    (
        "file_changed_later_without_the_item_that_must_hold",
        OLD_FILE_FOR_BOTH,
        [*BOTH_WRITE_THE_FILE, *((index, ("agreements", 0, "keeps_acceptance_item_ref"), None) for index in (0, 1))],
        {"WR-1": ["hole_changed_later_without_its_item: WR-2"], "WR-2": ["hole_changed_later_without_its_item: WR-1"]},
    ),
    ("journey_over_two_parts_built_side_by_side", [NOTHING_OF_THE_PAGE_NEEDED], [*DESK_BUILT_BESIDE_THE_PAGE, *FINISHES_AFTER_THE_PAGE], {}),
    (
        "one_page_in_two_requests_without_an_agreement",
        [NOTHING_OF_THE_PAGE_NEEDED],
        [*DESK_BUILT_BESIDE_THE_PAGE, *FINISHES_AFTER_THE_PAGE, works_in(0, *PAGE_FILES, "page: /me"), works_in(1, "src/import-page.ts", "page: /me")],
        {"WR-1": ["hole_sharing_without_agreement: WR-2"], "WR-2": ["hole_sharing_without_agreement: WR-1"]},
    ),
    (
        "journey_over_two_parts_without_any_order",
        [NOTHING_OF_THE_PAGE_NEEDED],
        [*DESK_BUILT_BESIDE_THE_PAGE, *NO_ORDER],
        {"workgraph": ["journey_not_held_by_the_last: J-1 in WR-2"]},
    ),
    (
        "feature_in_two_requests_without_a_journey",
        [(("journeys",), {})],
        [],
        {"workgraph": ["feature_without_a_journey: FEAT-phone in WR-1, WR-2"]},
    ),
    (
        "feature_in_two_requests_with_a_journey_through_one",
        [(("journeys", "J-1"), ["PU-2"])],
        [],
        {"workgraph": ["feature_without_a_journey: FEAT-phone in WR-1, WR-2"]},
    ),
    ("answer_carried_as_a_decision_without_its_question", ANSWER_BINDS_EVERYBODY, ANSWER_AS_A_DECISION, {"WR-2": ["text_not_carried: question of ANSWER-1"]}),
    ("answer_carried_as_a_decision_with_its_question", ANSWER_BINDS_EVERYBODY, [*ANSWER_AS_A_DECISION, QUESTION_BESIDE_IT], {}),
    ("answer_listed_as_an_exclusion_without_its_question", ANSWER_IS_AN_EXCLUSION, [EXCLUDED_ANSWER_LISTED], {"WR-1": ["text_not_carried: question of ANSWER-2"]}),
    (
        "answer_listed_as_an_exclusion_with_its_question",
        ANSWER_IS_AN_EXCLUSION,
        [EXCLUDED_ANSWER_LISTED, (0, ("passages", 5), {"passage_id": "P6", "kind": "question", "place": place_of("ASKED-2", LATER_QUESTION)})],
        {},
    ),
    (
        "folder_without_the_files_made_in_it",
        IMPORT_FOLDER,
        IMPORT_IN_ITS_FOLDER,
        {"WR-2": ["hole_folder_without_its_new_files: src/import/", "answer_not_marked: src/import/page.ts"]},
    ),
    ("folder_with_the_files_made_in_it", IMPORT_FOLDER, [*IMPORT_IN_ITS_FOLDER, new_files(1, "src/import/", "src/import/page.ts")], {}),
    (
        "files_made_in_a_folder_by_the_program",
        IMPORT_FOLDER,
        [*IMPORT_IN_ITS_FOLDER, new_files(1, "src/import/", "src/import/page.ts"), (1, ("new_files", 0, "filled"), BY_THE_PROGRAM)],
        {"WR-2": ["answer_not_marked: src/import/"]},
    ),
    ("new_files_in_a_folder_of_nobody", [], [new_files(1, "src/import/")], {"WR-2": ["answer_without_hole: src/import/"]}),
    ("new_files_in_a_place_that_is_a_file", [], [new_files(1, "src/import-page.ts")], {"WR-2": ["answer_without_hole: src/import-page.ts"]}),
    *(
        (
            f"file_of_an_earlier_request_in_one_folder{how}",
            IMPORT_FOLDER_FOR_BOTH,
            [*IMPORT_TEXTS_MADE_BY_THE_PAGE, new_files(1, "src/import/", "src/import/page.ts", *more)],
            found,
        )
        for how, more, found in (("", [], {}), ("_called_new", ["src/import/texts.ts"], {"WR-2": ["answer_without_hole: src/import/texts.ts"]}))
    ),
    (
        "new_file_nobody_may_write",
        IMPORT_FOLDER,
        [*IMPORT_IN_ITS_FOLDER, new_files(1, "src/import/", "src/import/page.ts", "src/import/texts.ts")],
        {"WR-2": ["new_file_outside_files: src/import/texts.ts"]},
    ),
    (
        "own_test_listed_as_a_new_file_too",
        [place_given(1, "src/import/", "tests/")],
        [
            *IMPORT_IN_ITS_FOLDER,
            place_carried(1, "src/import/", "tests/"),
            new_files(1, "src/import/", "src/import/page.ts"),
            (1, ("new_files", 1), {"folder": "tests/", "paths": ["tests/import-page.test.ts"], "filled": {"by": "writer", "why": "It is made there."}}),
        ],
        {"WR-2": ["stated_twice: tests/import-page.test.ts in new_files and own_tests"]},
    ),
    (
        "folder_named_as_file_in_a_new_product",
        IMPORT_FOLDER,
        [place_carried(1, "src/import/"), (1, ("write_set_candidates", 0), "src/import"), works_in(1, "src/import"), new_files(1, "src/import/")],
        {"WR-2": ["folder_instead_of_file: src/import"]},
    ),
    (
        "project_file_beside_the_folders_behind_a_kind",
        [(("project_files", "notes.txt"), "")],
        [(0, ("implementation_surfaces", 2), "page: notes.txt")],
        {"WR-1": ["file_behind_a_kind: page: notes.txt"]},
    ),
    (
        "project_file_with_a_blank_in_its_name_behind_a_kind",
        [(("project_files", "my notes.txt"), "")],
        [(0, ("implementation_surfaces", 2), "page: my notes.txt")],
        {"WR-1": ["file_behind_a_kind: page: my notes.txt"]},
    ),
    (
        "folder_that_only_the_project_has_named_as_file",
        [(("project_files", "docs/readme.txt"), "")],
        [(0, ("write_set_candidates", 3), "docs")],
        {"WR-1": ["folder_instead_of_file: docs"]},
    ),
    (
        "planned_file_beside_the_folders_behind_a_kind",
        [place_given(1, "src/import-page.ts", "import.html")],
        [
            place_carried(1, "src/import-page.ts", "import.html"),
            (1, ("write_set_candidates", 2), "import.html"),
            (0, ("implementation_surfaces", 2), "page: import.html"),
        ],
        {"WR-1": ["file_behind_a_kind: page: import.html"]},
    ),
    ("surface_that_is_the_folder_itself", IMPORT_FOLDER, import_works_in("src/import"), {"WR-2": ["folder_instead_of_file: src/import"]}),
    ("surface_that_is_the_folder_with_its_slash", IMPORT_FOLDER, import_works_in("src/import/"), {"WR-2": [no_surface(0, "src/import/")]}),
    ("surface_that_is_a_pattern", IMPORT_FOLDER, import_works_in("src/import/*.ts"), {"WR-2": [no_surface(0, "src/import/*.ts")]}),
    (
        "file_outside_the_feature_folder",
        IMPORT_IS_A_FEATURE,
        [*IMPORT_CARRIED_AS_A_FEATURE, new_files(1, "src/import/")],
        {"WR-2": ["file_outside_its_place: src/import-page.ts"]},
    ),
    (
        "wall_nobody_planned",
        IMPORT_IS_A_FEATURE,
        [
            *IMPORT_CARRIED_AS_A_FEATURE,
            (1, ("feature_folder",), {**IMPORT_FEATURE, "wall_refs": ["WALL-9"]}),
            *IMPORT_PAGE_IN_THE_FOLDER,
            new_files(1, "src/import/", "src/import/page.ts"),
        ],
        {"WR-2": ["build_rule_the_plan_does_not_give: WALL-9 in wall_refs"]},
    ),
    (
        "file_inside_the_feature_folder",
        IMPORT_IS_A_FEATURE,
        [*IMPORT_CARRIED_AS_A_FEATURE, *IMPORT_PAGE_IN_THE_FOLDER, new_files(1, "src/import/", "src/import/page.ts")],
        {},
    ),
    (
        "words_of_a_unit_taken_back_and_still_built",
        REFUSAL_REPLACED,
        refusal_replaced(["PU-2-change.2", "PU-2.4", "PU-2.5"]),
        {
            "WR-2": [
                "sentence_without_account: PU-2.4",
                "sentence_without_account: PU-2.5",
                "answer_without_hole: DW-1 for PU-2.4",
                "answer_without_hole: DW-1 for PU-2.5",
            ]
        },
    ),
    ("words_of_a_unit_taken_back_and_marked", REFUSAL_REPLACED, refusal_replaced(["PU-2-change.2"], *TAKEN_BACK), {}),
    (
        "new_words_for_everybody_left_out_of_the_other_part",
        [*REFUSAL_REPLACED, (("decisions", 2), {"decision_ref": "DEC-9", "place": NEW_WORDS_FOR_THE_REFUSAL, "names": []})],
        [*refusal_replaced(["PU-2-change.2"], *TAKEN_BACK), (1, ("decisions", 2), {"decision_ref": "DEC-9", "place": NEW_WORDS_FOR_THE_REFUSAL})],
        {"WR-1": ["decision_not_carried: DEC-9"]},
    ),
    (
        "names_before_and_behind_words_taken_back",
        REFUSAL_REPLACED,
        [
            *refusal_replaced(["PU-2-change.2"], *TAKEN_BACK),
            stated_by_the_plan(0, 2, "After a save the page says", "PLAN-members"),
            stated_by_the_plan(1, 1, "exactly as it was typed", "PLAN-members"),
        ],
        {},
    ),
    ("name_of_a_called_function_filled_by_the_program", [], [stated_by_the_plan(1, 1, "readRows", "PLAN-members")], {}),
    (
        "wish_taken_back_and_still_built",
        WISH_REPLACED,
        [second_day(built_here=["AI-1"])],
        {"WR-1": ["account_differs_from_plan: S1"]},
    ),
    (
        "wish_taken_back_and_marked",
        WISH_REPLACED,
        [second_day(built_here=["AI-1"]), (0, ("passages", 0, "sentences", 0), {"sentence_id": "S1", "taken_back_by": place_of("MSG-2", LATER_WISH)})],
        {},
    ),
    (
        "words_of_the_user_for_another_part",
        [],
        [import_wish_on_the_page(built_by_request_ids=["WR-2"])],
        {"WR-1": ["passage_of_another_request: P6"]},
    ),
    ("later_wish_of_the_user_built_here", WISH_OF_THE_SECOND_DAY, [second_day(built_here=["AI-1"])], {}),
    (
        "later_wish_of_the_user_left_out",
        WISH_OF_THE_SECOND_DAY,
        [],
        {"WR-1": ["text_not_carried: S7", "text_not_carried: amendment of S1"], "workgraph": ["sentence_built_nowhere: S7"]},
    ),
    (
        "later_wish_of_the_user_called_context",
        WISH_OF_THE_SECOND_DAY,
        [second_day(context_because="background")],
        {"WR-1": ["account_differs_from_plan: S7"], "workgraph": ["sentence_built_nowhere: S7"]},
    ),
    (
        "sentence_of_the_user_the_plan_never_listed",
        [(("sentences", 1), None)],
        [(0, ("passages", 0, "sentences", 1), None)],
        {"workgraph": ["sentence_not_listed: MSG-1: A phone is optional, and an empty box removes the number."]},
    ),
    ("wishes_in_a_numbered_list", numbered_wishes(FIRST_WISH, SECOND_WISH), [WISHES_BUILT], {}),
    (
        "sentence_built_for_one_of_its_two_requirements",
        [WISH_WITH_TWO_REQUIREMENTS],
        [import_wish_on_the_page(built_by_request_ids=["WR-2"])],
        {"workgraph": ["sentence_half_built: S4 for REQ-1"]},
    ),
    ("sentence_built_for_both_its_requirements", [WISH_WITH_TWO_REQUIREMENTS], [import_wish_on_the_page(built_here=["AI-1"])], {}),
    (
        "one_wish_of_a_numbered_list_never_listed",
        numbered_wishes(FIRST_WISH),
        [WISHES_BUILT, (0, ("passages", 5, "sentences", 1), None)],
        {"workgraph": [f"sentence_not_listed: MSG-3: {SECOND_WISH}"]},
    ),
    (
        "file_for_own_tests_not_marked_as_chosen",
        [NO_LAYOUT],
        [(1, ("own_tests", 0, "filled"), CHOSEN_BY_THE_WRITER)],
        {"WR-1": ["answer_not_marked: tests/member-page.test.ts"]},
    ),
    (
        "files_for_own_tests_chosen_by_the_writer",
        [NO_LAYOUT],
        [(0, ("own_tests", 0, "filled"), CHOSEN_BY_THE_WRITER), (1, ("own_tests", 0, "filled"), CHOSEN_BY_THE_WRITER)],
        {},
    ),
    ("plan_unit_is_silent_on_calls", [(("plan_units", 0, "must_call"), None)], [], {"workgraph": ["pack_does_not_say: must_call of plan_units/PU-1"]}),
    (
        "plan_unit_names_no_requirement",
        [(("plan_units", 1, "requirement_refs"), [])],
        [],
        {
            "workgraph": ["name_not_in_the_pack: REQ-2 in decisions/DEC-1", "name_not_in_the_pack: REQ-2 in sentences/S4"],
        },
    ),
    (
        "two_plan_units_hold_one_item",
        [(("plan_units", 0, "acceptance_item_refs"), ["AI-1", "AI-2", "AI-3"])],
        [],
        {"WR-1": ["item_not_named: AI-3"], "workgraph": ["item_in_2_plan_units: AI-3"]},
    ),
    ("contract_without_items_carried", [CONTRACT_IN_PLACE_OF_THE_DECISION, *phone_contract()], [*CONTRACT_ACCOUNTS, *UNDER_THE_NAME_OF_THE_CONTRACT], {}),
    (
        "contract_without_items_among_the_units_built_here",
        [CONTRACT_IN_PLACE_OF_THE_DECISION, *phone_contract()],
        [*CONTRACT_ACCOUNTS, *UNDER_THE_NAME_OF_THE_CONTRACT, (0, ("source_plan_unit_ids",), ["PU-1", "PU-3"])],
        {"WR-1": ["text_not_carried: S4"]},
    ),
    (
        "contract_without_items_among_the_owners",
        [CONTRACT_IN_PLACE_OF_THE_DECISION, *phone_contract()],
        [*CONTRACT_ACCOUNTS, *UNDER_THE_NAME_OF_THE_CONTRACT, (0, ("authority", "owner_refs"), ["PU-1", "PU-3"])],
        {},
    ),
    ("decision_that_names_another_unit_only", [(("decisions", 0, "names"), ["REQ-2"])], [], {"WR-1": ["decision_of_another_request: DEC-1"]}),
    ("exclusion_that_names_another_unit", [(("exclusions", 0, "names"), ["REQ-2"])], [(0, ("not_built_here", 0), None)], {}),
    ("one_thing_two_units_leave_out_for_a_reason_each", DOCUMENT_FOR_NEITHER, [document_left_out(0, 2, SAID_LATER), document_left_out(1, 1, NO_NUMBER_CHANGED)], {}),
    (
        "one_thing_two_units_leave_out_with_the_reason_of_the_other",
        DOCUMENT_FOR_NEITHER,
        [document_left_out(0, 2, SAID_LATER), document_left_out(1, 1, SAID_LATER)],
        {"WR-2": ["exclusion_differs_from_plan: DOC-9"]},
    ),
    ("exclusion_of_another_unit_listed_here", [(("exclusions", 0, "names"), ["REQ-2"])], [], {"WR-1": ["exclusion_of_another_request: S5"]}),
    (
        "exclusion_that_names_this_unit",
        [(("exclusions", 0, "names"), ["REQ-1"])],
        [(0, ("not_built_here", 0), None), (1, ("not_built_here", 0), None)],
        {"WR-1": ["exclusion_left_out: S5"]},
    ),
    (
        "decision_listed_as_not_built_and_left_out",
        [(("exclusions", 1), {"what_ref": "DEC-1", "because": SAID_LATER, "names": ["PU-2"]})],
        [(1, ("not_built_here", 1), {"what_ref": "DEC-1", "built_by_request_id": None, "because": SAID_LATER}), (1, ("decisions", 0), None)],
        {"WR-2": ["decision_not_carried: DEC-1"]},
    ),
    (
        "contract_without_items_left_out",
        [CONTRACT_IN_PLACE_OF_THE_DECISION, *phone_contract()],
        [*CONTRACT_ACCOUNTS, *UNDER_THE_NAME_OF_THE_CONTRACT, (1, ("decisions", 0), None)],
        {"WR-2": ["decision_not_carried: PU-3"]},
    ),
    (
        "contract_that_no_item_shows",
        phone_contract(requirement_refs=["REQ-9"]),
        CONTRACT_ACCOUNTS,
        {"workgraph": ["requirement_of_nobody: REQ-9 of PU-3", "plan_unit_shown_by_no_item: PU-3"]},
    ),
    ("unit_whose_only_wish_was_taken_back", import_taken_back(), NO_IMPORT_PRINTED, {"workgraph": ["requirement_of_nobody: REQ-2 of PU-2"]}),
    *(
        (f"unit_whose_wish_{what}_still_holds", plan, [*NO_IMPORT_PRINTED, *carried], {})
        for what, (plan, carried) in STILL_ASKED_FOR.items()
    ),
    (
        "unit_whose_wish_only_the_question_holds",
        ASKED_FOR_BY_THE_QUESTION,
        [*NO_IMPORT_PRINTED, *QUESTION_BUILT_AT_THE_DESK],
        {"workgraph": ["requirement_of_nobody: REQ-2 of PU-2"]},
    ),
    (
        "call_a_contract_asks_for_left_out",
        phone_contract(must_call=[{"name": "readRows", "file": "src/rows.ts", "made_by_plan_unit_id": None}]),
        CONTRACT_ACCOUNTS,
        {"WR-1": ["must_call_not_carried: readRows"]},
    ),
    (
        "input_of_a_contract_unstated",
        [*phone_contract(), SEARCH_BELONGS_TO_THE_CONTRACT],
        CONTRACT_ACCOUNTS,
        {"WR-2": ["hole_input_without_meaning: command member find / --phone"]},
    ),
    (
        "one_input_with_two_meanings_in_two_requests",
        [*phone_contract(), SEARCH_BELONGS_TO_THE_CONTRACT],
        [*CONTRACT_ACCOUNTS, (1, ("input_meanings", 1), {**STATED_PHONE_SEARCH, "empty": "the command stops"})],
        {"workgraph": ["meaning_differs_between_requests: command member find / --phone"]},
    ),
    (
        "friendly_refusal_lost_beside_its_rule",
        MONEY_UNIT,
        [money_carried(1, "PU-4", MONEY_RULE)],
        {"WR-2": [f"paragraph_left_out: PU-4: {FRIENDLY_REFUSAL[:60]}"]},
    ),
    (
        "friendly_refusal_that_nobody_checks",
        MONEY_UNIT,
        [money_carried(1, "PU-4", WHOLE_MONEY_UNIT)],
        {"WR-2": ["hole_sentence_without_check: PU-4.3", "hole_sentence_without_check: PU-4.4"]},
    ),
    ("friendly_refusal_carried_and_checked", MONEY_UNIT, [money_carried(1, "PU-4", WHOLE_MONEY_UNIT), refusal_shown(1, 1)], {}),
    (
        "one_quoted_paragraph_without_the_rest_of_its_unit",
        RULE_QUOTED_BY_THE_DESK,
        [*PAGE_HAS_THE_MONEY_UNIT, money_carried(1, "DEC-3", MONEY_RULE)],
        {"WR-2": [f"paragraph_left_out: PU-4: {FRIENDLY_REFUSAL[:60]}"]},
    ),
    (
        "one_quoted_paragraph_with_its_whole_unit",
        RULE_QUOTED_BY_THE_DESK,
        [*PAGE_HAS_THE_MONEY_UNIT, money_carried(1, "DEC-3", WHOLE_MONEY_UNIT, *REFUSAL_BUILT_BY_THE_PAGE)],
        {},
    ),
    (
        "word_of_a_carried_text_without_its_definition",
        VALUE_SHOWN,
        [VALUE_CARRIED, VALUE_DEFINED_FOR_THE_PAGE],
        {"WR-2": ["term_without_definition: Value"]},
    ),
    (
        "definition_without_its_second_sentence",
        VALUE_SHOWN,
        [VALUE_CARRIED, VALUE_DEFINED_FOR_THE_PAGE, value_defined(1, VALUE_MEANS)],
        {"WR-2": ["term_cut_short: Value"]},
    ),
    (
        "word_of_a_carried_text_with_its_whole_entry",
        VALUE_SHOWN,
        [VALUE_CARRIED, VALUE_DEFINED_FOR_THE_PAGE, value_defined(1, f"{VALUE_MEANS} {NO_VALUE}")],
        {},
    ),
    (
        "second_word_of_one_entry_without_its_own_name",
        TWO_WORDS_IN_ONE_ENTRY,
        ONE_OF_THE_TWO_EXPLAINED,
        {name: ["term_without_definition: value of nothing"] for name in ("WR-1", "WR-2")},
    ),
    (
        "second_word_of_one_entry_with_its_own_name",
        TWO_WORDS_IN_ONE_ENTRY,
        [*ONE_OF_THE_TWO_EXPLAINED, *((index, ("terms", 2), {"term": "value of nothing", "place": BOTH_WORDS}) for index in (0, 1))],
        {},
    ),
    (
        "word_defined_in_two_places_with_one_of_them",
        DEFINED_AGAIN_FOR_THE_DESK,
        [(0, ("terms", 1), SECOND_DEFINITION)],
        {"WR-2": ["term_cut_short: quiet member"]},
    ),
    (
        "word_defined_in_two_places_with_both",
        DEFINED_AGAIN_FOR_THE_DESK,
        [(0, ("terms", 1), SECOND_DEFINITION), (1, ("terms", 1), SECOND_DEFINITION)],
        {},
    ),
    (
        "title_alone_names_the_amended_unit",
        [(("amendments",), {})],
        [(1, ("passages", 2), CHANGE_SEEN_FROM_THE_DESK)],
        {"workgraph": ["amendment_left_out: PU-1 in PLAN-members"]},
    ),
    (
        "program_dropped_a_sentence_of_a_unit",
        [(("sentences", len(EXAMPLE_PACK["sentences"]) - len(CHANGE_SENTENCES) - 1), None)],
        [(1, ("done_when", 0, "shows_sentence_ids"), ["PU-2.4"])],
        {"workgraph": [f"sentence_not_listed: PU-2: {DESK_ONLY[32:]}"]},
    ),
    (
        "program_dropped_a_sentence_of_an_amendment",
        [(of_sentence("PU-1-change.2"), None)],
        [(0, ("done_when", 1), None)],
        {"workgraph": ['sentence_not_listed: PU-1: The word "Saved" goes away after five seconds.']},
    ),
    (
        "unit_left_out_whose_paragraph_changes_a_decision_and_another_unit",
        DECISION_CHANGED_BY_A_PARAGRAPH,
        [VALUE_CARRIED, (1, ("passages", 1), None), (1, ("done_when", 0), None)],
        {
            "WR-1": ["text_not_carried: amendment of PU-1"],
            "WR-2": [
                *(f"text_not_carried: {name}" for name in ("PU-1", "PU-2", "amendment of PU-1", "amendment of PU-1")),
                "decision_not_carried: amendment of DEC-4",
            ],
        },
    ),
    ("unit_whose_own_text_holds_its_amendment", [(("amendments", "PU-2"), [place_of("PLAN-members", DESK_ONLY)])], [], {}),
    ("pack_silent_on_cards_nobody_was_asked", [(("context_records",), None)], [], {"workgraph": ["pack_does_not_say: context_records"]}),
    (
        "old_definition_without_its_later_amendment",
        DEFINITION_AMENDED,
        [new_definition(1, 2, built_here=["AI-3"])],
        {"WR-1": ["text_not_carried: amendment of S3"]},
    ),
    (
        "old_definition_with_its_later_amendment",
        DEFINITION_AMENDED,
        [new_definition(1, 2, built_here=["AI-3"]), new_definition(0, 5, built_by_request_ids=["WR-2"])],
        {},
    ),
    (
        "wish_beside_a_definition_without_its_later_amendment",
        WISH_BESIDE_A_DEFINITION_AMENDED,
        [later_wish_built_at_the_desk("amendment")],
        {"WR-1": ["text_not_carried: amendment of S4"]},
    ),
    (
        "wish_beside_a_definition_with_its_later_amendment",
        WISH_BESIDE_A_DEFINITION_AMENDED,
        [later_wish_built_at_the_desk("amendment"), later_wish_of_the_desk_on_the_page("amendment")],
        {},
    ),
    (
        "wish_beside_a_definition_without_the_words_that_took_it_back",
        WISH_BESIDE_A_DEFINITION_REPLACED,
        [WISH_BESIDE_A_DEFINITION_TAKEN_BACK, later_wish_built_at_the_desk("user_words")],
        {"WR-1": ["text_not_carried: what replaced S4"]},
    ),
    (
        "wish_beside_a_definition_with_the_words_that_took_it_back",
        WISH_BESIDE_A_DEFINITION_REPLACED,
        [WISH_BESIDE_A_DEFINITION_TAKEN_BACK, later_wish_built_at_the_desk("user_words"), later_wish_of_the_desk_on_the_page("user_words")],
        {},
    ),
    (
        "word_of_the_item_that_must_hold",
        OLD_NUMBER_DEFINED,
        [*shape_keeps("AI-1"), old_number_explained(0)],
        {"WR-2": ["term_without_definition: old number"]},
    ),
    ("word_of_the_item_that_must_hold_explained", OLD_NUMBER_DEFINED, [*shape_keeps("AI-1"), old_number_explained(0), old_number_explained(1)], {}),
    ("item_that_must_hold_unknown", [], shape_keeps("AI-99"), {name: ["kept_item_not_held: AI-99 in AG-1"] for name in ("WR-1", "WR-2")}),
    (
        "wish_of_another_part_without_its_later_amendment",
        PARAGRAPH_FOR_BOTH,
        [second_day(built_here=["AI-1"]), PARAGRAPH_AT_THE_DESK],
        {"WR-2": ["text_not_carried: amendment of S1"]},
    ),
    (
        "wish_of_another_part_with_its_later_amendment",
        PARAGRAPH_FOR_BOTH,
        [second_day(built_here=["AI-1"]), PARAGRAPH_AT_THE_DESK, CHANGE_AT_THE_DESK],
        {},
    ),
    (
        "name_from_a_card_nobody_was_asked_about",
        [],
        [stated_by_the_plan(0, 2, "a second box labelled Other phone", "CARDS")],
        {"WR-1": ["answer_not_marked: AG-9", "name_only_in_a_card: a second box labelled Other phone"]},
    ),
    (
        "name_from_words_that_were_taken_back",
        REFUSAL_REPLACED,
        [*refusal_replaced(["PU-2-change.2"], *TAKEN_BACK), stated_by_the_plan(1, 1, "the desk can help", "PLAN-members")],
        {"WR-2": ["answer_not_marked: AG-9"]},
    ),
    (
        "name_from_the_words_that_replaced_them",
        REFUSAL_REPLACED,
        [*refusal_replaced(["PU-2-change.2"], *TAKEN_BACK), stated_by_the_plan(1, 1, "finds no /import at all", "PLAN-refusal")],
        {},
    ),
    ("wish_built_here_that_the_plan_excludes_too", *excluded_too("S2"), {"WR-1": ["wrongly_not_built_here: S2"]}),
    ("item_held_here_that_the_plan_excludes_too", *excluded_too("AI-2"), {"WR-1": ["wrongly_not_built_here: AI-2"]}),
    ("wish_taken_back_by_itself", *wish_replaced_by(1, EXAMPLE_PACK["sentences"][0]["place"]), replaced_by_nobody(1)),
    ("wish_taken_back_by_an_earlier_one", *wish_replaced_by(2, EXAMPLE_PACK["sentences"][0]["place"]), replaced_by_nobody(2)),
    ("wish_taken_back_by_a_plan_unit", *wish_replaced_by(1, PAGE_SENTENCES[1]["place"]), replaced_by_nobody(1)),
    ("wish_taken_back_by_the_planners_amendment", *wish_replaced_by(1, CHANGE_SENTENCES[1]["place"]), replaced_by_nobody(1)),
    ("wish_taken_back_by_the_planners_decision", *wish_replaced_by(1, place_of("PLAN-members", PHONE_DECISION)), replaced_by_nobody(1)),
    (
        "wish_taken_back_by_a_decision_in_a_text_of_its_own",
        BY_A_DECISION_ELSEWHERE[0],
        [*BY_A_DECISION_ELSEWHERE[1], (0, ("decisions", 2), DECISION_OF_ITS_OWN)],
        replaced_by_nobody(1),
    ),
    ("wish_taken_back_by_the_question", *wish_replaced_by(1, place_of("ASKED-1", QUESTION)), replaced_by_nobody(1)),
    ("wish_taken_back_by_the_answer", *wish_replaced_by(1, place_of("ANSWER-1", ANSWER)), {}),
    (
        "words_behind_a_wish_changed_since",
        [*WISH_REPLACED, (("sentences", 0, "taken_back_by", "text_sha256"), sha256_text("old"))],
        [],
        {"workgraph": ["changed_text: MSG-2"]},
    ),
    (
        "function_made_anew_called_as_if_it_were_there",
        STORE_IS_THERE,
        [PAGE_READS_ITS_STORE, (1, ("must_call", 1), {**example_requests()[1]["carried"]["must_call"][1], "made_by_request_id": None})],
        {"WR-2": ["must_call_not_found: saveMember"]},
    ),
    ("function_made_anew_called_from_the_request_that_makes_it", STORE_IS_THERE, [PAGE_READS_ITS_STORE], {}),
    ("files_nobody_calls_without_their_texts", [(("project_files",), FILES_WITHOUT_A_TEXT)], [], {}),
    ("called_file_without_its_text", [(("project_files",), {**FILES_WITHOUT_A_TEXT, "src/rows.ts": None})], [], {"workgraph": ["pack_does_not_say: text of src/rows.ts"]}),
    ("called_file_the_project_does_not_have", [(("project_files", "src/rows.ts"), None)], [], {"WR-2": ["file_to_read_not_found: src/rows.ts", "must_call_not_found: readRows"]}),
    ("file_another_unit_adds_to_without_its_text", [(("project_files",), {**EXAMPLE_PACK["project_files"], "src/member-store.ts": None})], [PAGE_READS_ITS_STORE], {}),
    (
        "call_the_plan_does_not_have_into_a_file_without_its_text",
        [(("project_files",), FILES_WITHOUT_A_TEXT)],
        [(1, ("must_call", 2), {**example_requests()[1]["carried"]["must_call"][0], "name": "signedInMember", "file": "src/session.ts"})],
        {"WR-2": ["file_to_read_left_out: src/session.ts", "answer_without_hole: signedInMember", "must_call_not_found: signedInMember"]},
    ),
    ("own_test_in_a_file_the_plan_calls", [], own_test_in(1, "src/rows.ts", "src/import-page.ts"), {"WR-2": ["own_test_in_a_product_file: src/rows.ts"]}),
    (
        "two_called_functions_of_one_name",
        [(("plan_units", 1, "must_call", 2), OLD_ROWS), (("project_files", OLD_ROWS["file"]), "export function readRows() {}")],
        [(1, ("must_call", 2), {**example_requests()[1]["carried"]["must_call"][0], "file": OLD_ROWS["file"]}), (1, ("read_set", 2), OLD_ROWS["file"])],
        {},
    ),
    (
        "own_test_in_the_file_the_plan_gives_its_unit",
        [place_given(0, *PAGE_FILES, "tests/member-page.test.ts")],
        [place_carried(0, *PAGE_FILES, "tests/member-page.test.ts")],
        {},
    ),
    (
        "own_test_in_a_test_file_that_is_there",
        [(("project_files", "tests/member-page.test.ts"), "test()")],
        [(0, ("read_set", 1), "tests/member-page.test.ts")],
        {},
    ),
    (
        "own_test_beside_the_code_it_tests",
        IMPORT_FOLDER,
        [*IMPORT_IN_ITS_FOLDER, *own_test_in(1, "src/import/page.test.ts", "src/import/page.ts"), new_files(1, "src/import/", "src/import/page.ts")],
        {},
    ),
    (
        "own_test_in_the_file_of_another_unit",
        [place_given(1, "src/session.ts")],
        [place_carried(1, "src/session.ts"), works_in(1, "src/session.ts"), *DESK_CHANGES_NO_FILE, *own_test_in(0, "src/session.ts", *PAGE_FILES)],
        {"WR-1": ["own_test_in_a_product_file: src/session.ts"]},
    ),
    (
        "own_test_beside_the_code_of_another_unit",
        IMPORT_FOLDER,
        [*IMPORT_IN_ITS_FOLDER, new_files(1, "src/import/", "src/import/page.ts"), *own_test_in(0, "src/import/member-page.test.ts", *PAGE_FILES)],
        {},
    ),
    (
        "own_test_in_a_file_of_a_project_without_tests",
        [NO_LAYOUT],
        [
            *own_test_in(0, "src/session.ts", *PAGE_FILES),
            (0, ("own_tests", 0, "filled"), CHOSEN_BY_THE_WRITER),
            (1, ("own_tests", 0, "filled"), CHOSEN_BY_THE_WRITER),
        ],
        {"WR-1": ["own_test_in_a_product_file: src/session.ts"]},
    ),
    ("pack_silent_on_whose_words_are_the_users", [(("user_sources",), None)], [], {"workgraph": ["pack_does_not_say: user_sources"]}),
    (
        "plan_unit_named_as_the_users_words",
        [user_source("PLAN-members")],
        [],
        {"workgraph": ["plan_text_named_as_the_users: PLAN-members", f"sentence_not_listed: PLAN-members: {BOTH_DECISIONS_TOGETHER[:60]}"]},
    ),
    (
        "amendment_named_as_the_users_words",
        [*REFUSAL_REPLACED, user_source("PLAN-refusal")],
        refusal_replaced(["PU-2-change.2"], *TAKEN_BACK),
        {
            "WR-2": ["sentence_without_account: PU-2-change.2", "answer_without_hole: DW-1 for PU-2-change.2"],
            "workgraph": ["sentence_without_account: PU-2-change.2"],
        },
    ),
    (
        "amendment_of_a_decision_named_as_the_users_words",
        [*VALUE_IN_A_DECISION, VALUE_AMENDED, user_source("PLAN-later-words")],
        [*VALUE_EXPLAINED, printed_change(0, 5, "PLAN-later-words"), printed_change(1, 2, "PLAN-later-words")],
        {"workgraph": [f"sentence_not_listed: PLAN-later-words: {VALUE_CHANGED[:60]}"]},
    ),
    ("card_named_as_the_users_words", [user_source("CARDS")], [], {"workgraph": ["plan_text_named_as_the_users: CARDS", f"sentence_not_listed: CARDS: {CARD[:60]}"]}),
    ("user_source_nobody_has", [user_source("MSG-99")], [], {"workgraph": ["user_source_unknown: MSG-99"]}),
    ("answer_left_out_of_the_users_words", [(("user_sources", 1), None)], [], {"workgraph": ["user_source_left_out: ANSWER-1"]}),
    ("wishes_left_out_of_the_users_words", [(("user_sources", 0), None)], [], {"workgraph": ["user_source_left_out: MSG-1"]}),
    (
        "answer_without_any_work_left_out_of_the_users_words",
        [*ANSWER_IS_AN_EXCLUSION, (("user_sources", 2), None)],
        [],
        {"workgraph": ["user_source_left_out: ANSWER-2"]},
    ),
    (
        "message_of_the_user_that_calls_itself_an_amendment",
        [
            (("amendments", "S1"), [place_of("MSG-7", SOURCES["MSG-7"])]),
            *listed([sentence("S12", OWN_TITLE, "MSG-7", binds_nothing_because=TITLE), sentence("S13", WITH_ITS_SPACES, "MSG-7", requirement_refs=["REQ-1"])]),
        ],
        [
            printed_later(
                0,
                5,
                "amendment",
                place_of("MSG-7", SOURCES["MSG-7"]),
                {"sentence_id": "S12", "binds_nothing_because": TITLE},
                {"sentence_id": "S13", "built_here": ["AI-1"]},
            )
        ],
        {},
    ),
    ("message_with_a_unit_in_its_title_that_nobody_listed", MESSAGE_NOBODY_LISTED, [], {"workgraph": [f"sentence_not_listed: MSG-8: {SOURCES['MSG-8'][:60]}"]}),
    (
        "message_with_a_unit_in_its_title_listed_in_part",
        [*MESSAGE_NOBODY_LISTED, *listed([sentence("S14", TITLE_WITH_A_UNIT, "MSG-8", binds_nothing_because=TITLE)])],
        [],
        {"workgraph": [f"sentence_not_listed: MSG-8: {WITH_ITS_SPACES}"]},
    ),
    (
        "message_of_the_user_that_nobody_listed",
        [(("sources", "MSG-2"), LATER_WISH), user_source("MSG-2")],
        [],
        {"workgraph": [f"sentence_not_listed: MSG-2: {LATER_WISH}"]},
    ),
    (
        "message_of_which_this_part_of_the_plan_lists_one_sentence",
        numbered_wishes_for_nobody(FIRST_WISH),
        [],
        {"workgraph": [f"sentence_not_listed: MSG-3: {SECOND_WISH}"]},
    ),
    (
        "message_whose_other_sentence_another_feature_builds",
        [*numbered_wishes_for_nobody(FIRST_WISH, SECOND_WISH), (("sentences", len(EXAMPLE_PACK["sentences"]) + 1, "binds_nothing_because"), "Another feature builds it.")],
        [],
        {},
    ),
    ("message_of_the_user_that_the_pack_only_holds", [(("sources", "MSG-2"), LATER_WISH)], [], {"workgraph": ["source_nobody_names: MSG-2"]}),
    ("question_whose_place_the_pack_leaves_out", [(("questions", "ANSWER-1"), None)], [], {"workgraph": ["source_nobody_names: ASKED-1"]}),
    (
        "message_of_the_user_with_a_unit_in_its_title",
        [*MESSAGE_WITH_THE_TITLE, user_source("MSG-8")],
        [printed_later(0, 5, "user_words", place_of("MSG-8", WITH_ITS_SPACES), SPACES_BUILT)],
        {},
    ),
    (
        "message_of_the_user_that_changes_a_unit",
        [*MESSAGE_WITH_THE_TITLE, user_source("MSG-8"), (("amendments", "PU-1", 1), place_of("MSG-8", SOURCES["MSG-8"]))],
        [printed_later(0, 5, "amendment", place_of("MSG-8", SOURCES["MSG-8"]), {"sentence_id": "S14", "binds_nothing_because": TITLE}, SPACES_BUILT)],
        {},
    ),
    (
        "same_title_in_a_source_nobody_names_as_the_users",
        MESSAGE_WITH_THE_TITLE,
        [],
        {"workgraph": ["amendment_left_out: PU-1 in MSG-8", "user_source_left_out: MSG-8"]},
    ),
    (
        "wish_taken_back_by_the_plans_list_of_words",
        [*DEFINED_AGAIN_FOR_THE_DESK, *BY_THE_LIST_OF_WORDS[0]],
        [(0, ("terms", 1), SECOND_DEFINITION), (1, ("terms", 1), SECOND_DEFINITION), *BY_THE_LIST_OF_WORDS[1]],
        replaced_by_nobody(1),
    ),
    (
        "list_of_words_quoted_as_the_users_words",
        DEFINED_AGAIN_FOR_THE_DESK,
        [
            (0, ("terms", 1), SECOND_DEFINITION),
            (1, ("terms", 1), SECOND_DEFINITION),
            printed_later(0, 5, "user_words", LIST_OF_WORDS, {"sentence_id": "W-3", "defines": "quiet member"}),
        ],
        {"WR-1": ["passage_of_another_kind: P8"]},
    ),
    (
        "wish_taken_back_by_words_nobody_numbered",
        *wish_replaced_by(1, place_of("MSG-3", SECOND_WISH), *numbered_wishes_for_nobody(FIRST_WISH)),
        {"workgraph": [f"sentence_not_listed: MSG-3: {SECOND_WISH}"]},
    ),
    (
        "newer_wish_taken_back_by_an_older_one",
        listed([{"sentence_id": "S7", "place": place_of("MSG-2", LATER_WISH), "taken_back_by": EXAMPLE_PACK["sentences"][0]["place"]}]),
        [],
        replaced_by_nobody(7),
    ),
    (
        "two_wishes_that_take_each_other_back",
        [
            *wish_replaced_by(1, place_of("MSG-2", LATER_WISH))[0],
            *listed([{"sentence_id": "S7", "place": place_of("MSG-2", LATER_WISH), "taken_back_by": EXAMPLE_PACK["sentences"][0]["place"]}]),
        ],
        [
            *wish_replaced_by(1, place_of("MSG-2", LATER_WISH))[1],
            (0, ("passages", 5), {**second_day(taken_back_by=EXAMPLE_PACK["sentences"][0]["place"])[2], "kind": "user_words"}),
        ],
        replaced_by_nobody(7),
    ),
    (
        "later_message_cut_short_under_the_name_of_an_amendment",
        TWO_WISHES_IN_ONE_LATER_MESSAGE,
        [printed_later(0, 5, "amendment", place_of("MSG-3", FIRST_WISH), FIRST_WISH_BUILT)],
        {"WR-1": ["passage_cut_short: P8"]},
    ),
    (
        "later_message_whole_under_the_name_of_an_amendment",
        TWO_WISHES_IN_ONE_LATER_MESSAGE,
        [printed_later(0, 5, "amendment", place_of("MSG-3", TWO_WISHES), FIRST_WISH_BUILT, {"sentence_id": "S9", "binds_nothing_because": "so it is today"})],
        {},
    ),
    ("wish_amended_by_the_planner", [(("amendments", "S1"), [CHANGE_SENTENCES[1]["place"]])], [], {"workgraph": ["amended_by_no_later_words: S1"]}),
    ("wish_without_an_account_in_the_plan", listed([sentence("S7", LATER_WISH, "MSG-2")]), [], {"workgraph": ["sentence_without_account: S7"]}),
    (
        "sentence_of_the_plan_taken_back_by_a_decision_higher_up",
        [(of_sentence("PU-1-change.2", "taken_back_by"), BOTH_DECISIONS[0]["place"])],
        [(0, ("passages", 4, "sentences", 1), {"sentence_id": "PU-1-change.2", "taken_back_by": BOTH_DECISIONS[0]["place"]}), (0, ("done_when", 1), None)],
        {},
    ),
    *(
        (
            f"sentence_of_the_plan_taken_back_by_{what}",
            [(of_sentence("PU-1-change.2", "taken_back_by"), place)],
            [(0, ("passages", 4, "sentences", 1), {"sentence_id": "PU-1-change.2", "taken_back_by": place}), (0, ("done_when", 1), None)],
            {"workgraph": ["taken_back_by_no_later_words: PU-1-change.2"]},
        )
        for what, place in (("a_card_nobody_was_asked", NOT_ASKED["place"]), ("a_question", place_of("ASKED-1", QUESTION)))
    ),
    ("sentence_taken_back_by_one_that_is_taken_back_too", taken_back_in_turn((VALUE_MEANS, NO_VALUE), (NO_VALUE, QUIET_AT_THE_DESK)), [], {}),
    (
        "sentence_taken_back_by_one_of_two_that_take_each_other_back",
        taken_back_in_turn((VALUE_MEANS, NO_VALUE), (NO_VALUE, QUIET_AT_THE_DESK), (QUIET_AT_THE_DESK, NO_VALUE)),
        [],
        {"workgraph": ["taken_back_by_no_later_words: W-2", "taken_back_by_no_later_words: W-3"]},
    ),
    (
        "two_sentences_of_the_plan_that_take_each_other_back",
        [*REFUSAL_REPLACED, (("sentences", len(EXAMPLE_PACK["sentences"]) + 1, "taken_back_by"), IMPORT_SENTENCES[-2]["place"])],
        [
            *refusal_replaced([], *TAKEN_BACK),
            (1, ("passages", 2, "sentences", 1), {"sentence_id": "PU-2-change.2", "taken_back_by": IMPORT_SENTENCES[-2]["place"]}),
            (1, ("done_when", 0), None),
        ],
        {"workgraph": ["taken_back_by_no_later_words: PU-2.4", "taken_back_by_no_later_words: PU-2-change.2"]},
    ),
    (
        "term_from_a_unit_without_the_later_amendment_of_the_unit",
        [SEARCH_DEFINED_BY_THE_UNIT],
        BOTH_EXPLAIN_THE_SEARCH,
        {"WR-2": ["text_not_carried: amendment of PU-1"]},
    ),
    (
        "term_from_a_unit_with_the_later_amendment_of_the_unit",
        [SEARCH_DEFINED_BY_THE_UNIT],
        [*BOTH_EXPLAIN_THE_SEARCH, *BOTH_SEEN_FROM_THE_DESK],
        {},
    ),
    (
        "unit_another_request_builds_beside_a_term_it_explains",
        [SEARCH_DEFINED_BY_THE_UNIT, *PAGE_NEVER_CHANGED],
        [*BOTH_EXPLAIN_THE_SEARCH, *WITHOUT_THE_CHANGE_OF_THE_PAGE, (1, ("passages", 2), UNIT_SEEN_FROM_THE_DESK)],
        {"WR-2": ["passage_of_another_request: P4"]},
    ),
    (
        "term_from_a_unit_with_its_later_amendment_and_without_the_unit",
        [SEARCH_DEFINED_BY_THE_UNIT],
        [*BOTH_EXPLAIN_THE_SEARCH, BOTH_SEEN_FROM_THE_DESK[0]],
        {"WR-2": ["text_not_carried: PU-1"]},
    ),
    (
        "unit_another_request_builds_that_explains_only_itself",
        FIELD_DEFINED_BY_THE_UNIT,
        [*FIELD_EXPLAINED_IN_BOTH, *BOTH_SEEN_FROM_THE_DESK],
        {"WR-2": ["passage_of_another_request: P3", "passage_of_another_request: P4", "term_of_another_request: phone_number"]},
    ),
    ("term_from_a_unit_nobody_amended", [SEARCH_DEFINED_BY_THE_UNIT, *PAGE_NEVER_CHANGED], [*BOTH_EXPLAIN_THE_SEARCH, *WITHOUT_THE_CHANGE_OF_THE_PAGE], {}),
    (
        "term_from_a_decision_without_its_later_amendment",
        [*VALUE_IN_A_DECISION, VALUE_AMENDED],
        VALUE_EXPLAINED,
        {"WR-1": ["text_not_carried: amendment of DEC-6"], "WR-2": ["decision_not_carried: amendment of DEC-6"]},
    ),
    ("term_from_a_decision_with_its_later_amendment", [*VALUE_IN_A_DECISION, VALUE_AMENDED], [*VALUE_EXPLAINED, printed_change(0, 5, "PLAN-later-words"), printed_change(1, 2, "PLAN-later-words")], {}),
    ("term_from_a_decision_nobody_amended", VALUE_IN_A_DECISION, VALUE_EXPLAINED, {}),
    (
        "amendment_of_a_decision_under_the_name_of_a_decision_nobody_made",
        [*VALUE_IN_A_DECISION, VALUE_AMENDED],
        [*VALUE_EXPLAINED, printed_change(0, 5, "PLAN-later-words"), (1, ("decisions", 4), {"decision_ref": "DEC-9", "place": place_of("PLAN-later-words", VALUE_CHANGED)})],
        {"WR-2": ["decision_of_another_request: DEC-9"]},
    ),
    (
        "term_from_a_first_amendment_without_the_second",
        FIRST_CHANGE_DEFINES_THE_VALUE,
        FIRST_CHANGE_PRINTED,
        {"WR-1": ["text_not_carried: amendment of DEC-6"], "WR-2": ["decision_not_carried: amendment of DEC-6"]},
    ),
    (
        "term_from_a_first_amendment_with_the_second",
        FIRST_CHANGE_DEFINES_THE_VALUE,
        [*FIRST_CHANGE_PRINTED, printed_change(0, 5, "PLAN-last-words"), (1, ("passages", 3), {**printed_change(1, 3, "PLAN-last-words")[2], "passage_id": "P9"})],
        {},
    ),
    (
        "definition_of_a_word_the_packet_does_not_use",
        [*PLUS_NUMBER_DEFINED, SECOND_SENTENCE_NUMBERED],
        PLUS_NUMBER_PRINTED[:1],
        {"WR-1": ["term_of_another_request: plus number"]},
    ),
    ("definition_of_a_short_word_the_packet_does_not_use", KEY_DEFINED, [KEY_EXPLAINED], {"WR-2": ["term_of_another_request: Key"]}),
    ("definition_of_a_word_that_stands_inside_another", *more_words_explained("Age", AGE), {"WR-2": ["term_of_another_request: Age"]}),
    ("definition_of_two_words_that_stand_apart", *more_words_explained("Quiet page", QUIET_PAGE), {"WR-2": ["term_of_another_request: Quiet page"]}),
    ("definition_of_a_word_in_the_plural", *more_words_explained("Duties", DUTIES, HELPER_ON_DUTY), {}),
    ("definition_that_does_not_say_its_own_word", *more_words_explained("Duties", WHAT_HELPERS_DO, HELPER_ON_DUTY), {}),
    ("word_of_a_wish_for_later_and_a_word_of_its_definition", NEXT_YEAR_DEFINED, NEXT_YEAR_EXPLAINED, {}),
    (
        "word_of_a_card_nobody_was_asked_about_without_its_definition",
        [*VOLUNTEER_DEFINED, CARD_NAMES_A_VOLUNTEER],
        [(0, ("context_records", 1), CARD_FIVE)],
        {"WR-1": ["term_without_definition: Volunteer"]},
    ),
    ("word_behind_an_excluded_decision_without_its_definition", DECISION_NOT_FOR_THE_PAGE, DECISION_FOR_THE_DESK, {"WR-1": ["term_without_definition: Plus"]}),
    ("word_behind_an_excluded_decision_with_its_definition", DECISION_NOT_FOR_THE_PAGE, [*DECISION_FOR_THE_DESK, plus_explained(0)], {}),
    ("entries_and_a_heading_of_a_unit_numbered_one_by_one", LIST_FOR_THE_DESK, [LIST_BUILT_AT_THE_DESK], {}),
    (
        "word_with_the_whole_list_that_defines_it",
        DECISION_NOT_FOR_THE_PAGE,
        [*DECISION_FOR_THE_DESK, (0, ("terms", 1), {"term": "Plus", "place": place_of("PLAN-day-two", SOURCES["PLAN-day-two"].partition(f"{WITHOUT_ITS_PLUS}\n\n")[2])})],
        {"WR-1": [f"term_defined_by_another_text: Plus: {part}" for part in (WORDS_ARE_COMING, ENTRY, KEY)]},
    ),
    ("word_behind_an_excluded_requirement_without_its_definition", REQUIREMENT_NOT_FOR_THE_PAGE, REQUIREMENT_FOR_THE_DESK, {"WR-1": ["term_without_definition: Plus"]}),
    ("word_behind_an_excluded_requirement_with_its_definition", REQUIREMENT_NOT_FOR_THE_PAGE, [*REQUIREMENT_FOR_THE_DESK, plus_explained(0)], {}),
    ("word_over_the_end_of_a_line_without_its_definition", OLD_NUMBER_SHOWN, [(1, ("decisions", 2), SHOWS_THE_OLD_NUMBER), old_number_explained(0)], {"WR-2": ["term_without_definition: old number"]}),
    (
        "word_of_a_plan_that_breaks_its_own_line",
        [*OLD_NUMBER_SHOWN, (("sentences", len(EXAMPLE_PACK["sentences"]), "defines"), "old\nnumber")],
        [(1, ("decisions", 2), SHOWS_THE_OLD_NUMBER), (0, ("terms", 1), {**old_number_explained(0)[2], "term": "old\nnumber"})],
        {"WR-2": ["term_without_definition: old\nnumber"]},
    ),
    ("word_over_the_end_of_a_line_with_its_definition", OLD_NUMBER_SHOWN, [(1, ("decisions", 2), SHOWS_THE_OLD_NUMBER), old_number_explained(0), old_number_explained(1)], {}),
    ("word_in_another_form_with_its_definition", ENTRIES_KEPT, [(1, ("decisions", 2), KEEPS_THE_ENTRIES), ENTRY_EXPLAINED], {}),
    ("word_in_another_form_without_its_definition", ENTRIES_KEPT, [(1, ("decisions", 2), KEEPS_THE_ENTRIES)], {}),
    (
        "word_of_a_card_nobody_was_asked_about",
        [*VOLUNTEER_DEFINED, CARD_NAMES_A_VOLUNTEER],
        [(0, ("context_records", 1), CARD_FIVE), (0, *VOLUNTEER_EXPLAINED[1:])],
        {},
    ),
    ("sentence_without_a_number_beside_a_definition", PLUS_NUMBER_DEFINED, PLUS_NUMBER_PRINTED, {"workgraph": [f"sentence_not_listed: MSG-8: {NO_PLUS_NUMBER_AT_THE_DESK}"]}),
    (
        "numbered_sentence_beside_a_definition",
        [*PLUS_NUMBER_DEFINED, SECOND_SENTENCE_NUMBERED],
        PLUS_NUMBER_PRINTED,
        {},
    ),
    ("wish_for_later_that_no_longer_says_what_the_plan_recorded", [(of_sentence("S5", "place", "text_sha256"), sha256_text("old"))], [], {"workgraph": ["changed_text: MSG-1"]}),
    (
        "new_wish_under_the_number_of_another",
        listed([sentence("S1", LATER_WISH, "MSG-2", requirement_refs=["REQ-1"])]),
        [printed_later(0, 5, "user_words", place_of("MSG-2", LATER_WISH), {"sentence_id": "S1", "built_here": ["AI-1"]})],
        {"workgraph": ["stated_twice: S1 in the plan"]},
    ),
    (
        "new_wish_under_a_number_of_its_own",
        listed([sentence("S7", LATER_WISH, "MSG-2", requirement_refs=["REQ-1"])]),
        [printed_later(0, 5, "user_words", place_of("MSG-2", LATER_WISH), {"sentence_id": "S7", "built_here": ["AI-1"]})],
        {},
    ),
    ("term_in_the_reason_of_a_context_sentence", VOLUNTEER_DEFINED, [VOLUNTEER_IN_A_REASON, (1, ("done_when", 0, "shows_sentence_ids"), ["PU-2.5"])], {"WR-2": ["term_without_definition: Volunteer"]}),
    ("term_in_the_reason_of_a_context_sentence_explained", VOLUNTEER_DEFINED, [VOLUNTEER_IN_A_REASON, (1, ("done_when", 0, "shows_sentence_ids"), ["PU-2.5"]), VOLUNTEER_EXPLAINED], {}),
    ("term_in_the_reason_why_a_sentence_binds_nothing", VOLUNTEER_BESIDE_A_TITLE, [TITLE_BINDS_NOTHING], {"WR-2": ["term_without_definition: Volunteer"]}),
    ("term_in_the_reason_why_a_sentence_binds_nothing_explained", VOLUNTEER_BESIDE_A_TITLE, [TITLE_BINDS_NOTHING, VOLUNTEER_EXPLAINED], {}),
    ("term_in_the_reason_of_the_writer", VOLUNTEER_DEFINED, [VOLUNTEER_IN_THE_WRITERS_REASON], {"WR-2": ["term_without_definition: Volunteer"]}),
    ("term_in_the_reason_of_the_writer_explained", VOLUNTEER_DEFINED, [VOLUNTEER_IN_THE_WRITERS_REASON, VOLUNTEER_EXPLAINED], {}),
    ("wish_for_later_without_the_words_that_changed_it", LATER_WISH_CHANGED, [], {name: ["text_not_carried: amendment of S5"] for name in ("WR-1", "WR-2")}),
    ("wish_for_later_with_the_words_that_changed_it", LATER_WISH_CHANGED, no_messages_in_both("amendment"), {}),
    ("wish_for_later_without_the_words_that_took_it_back", LATER_WISH_TAKEN_BACK, [], {name: ["text_not_carried: what replaced S5"] for name in ("WR-1", "WR-2")}),
    ("wish_for_later_with_the_words_that_took_it_back", LATER_WISH_TAKEN_BACK, no_messages_in_both("user_words"), {}),
    ("wish_taken_back_by_a_later_one_in_the_same_message", *wish_replaced_by(1, place_of("MSG-1", THIRD_PARAGRAPH)), {}),
    ("old_words_of_the_user_beside_the_words_that_replaced_them", PLUS_TAKEN_BACK, [NO_PLUS_BUILT, OLD_WISH_BESIDE_IT], {}),
    ("old_words_of_the_user_left_out", PLUS_TAKEN_BACK, [NO_PLUS_BUILT], {}),
    (
        "old_words_in_a_needed_paragraph_with_the_new_words_of_another_part",
        [*WISH_REPLACED, (("sentences", len(EXAMPLE_PACK["sentences"]), "requirement_refs"), ["REQ-2"]), (("amendments", "S1"), None)],
        [
            (0, ("passages", 0, "sentences", 0), {"sentence_id": "S1", "taken_back_by": place_of("MSG-2", LATER_WISH)}),
            printed_later(0, 5, "user_words", place_of("MSG-2", LATER_WISH), {"sentence_id": "S7", "built_by_request_ids": ["WR-2"]}),
            printed_later(1, 2, "user_words", place_of("MSG-2", LATER_WISH), {"sentence_id": "S7", "built_here": ["AI-3"]}),
        ],
        {},
    ),
    ("amendment_of_a_text_nobody_has", [(("amendments", "REQ-1"), [place_of("PLAN-members", PAGE_CHANGE)])], [], {"workgraph": ["amendment_of_an_unknown_text: REQ-1"]}),
    ("amendment_of_a_unit_the_pack_leaves_out", [said_behind_the_plan(SOURCES["PLAN-refusal"])], [], {"workgraph": ["amendment_left_out: PU-2 in PLAN-members"]}),
    (
        "amendment_of_a_decision_the_pack_leaves_out",
        [said_behind_the_plan("# Later rules\n\n## Amendment to DEC-2\n\nThe site uses one package from outside, for its dates.")],
        [],
        {"workgraph": ["amendment_left_out: DEC-2 in PLAN-members"]},
    ),
    *(
        (
            f"amendment_the_pack_leaves_out_under_a_title_{kind}",
            [said_behind_the_plan(f"{title}\n{REFUSAL_CHANGED}")],
            [],
            {"workgraph": ["amendment_left_out: PU-2 in PLAN-members"]},
        )
        for kind, title in TITLES_OF_AN_AMENDMENT.items()
    ),
    ("amendment_of_a_unit_nobody_plans_here", [said_behind_the_plan("Amendment to PU-9\n\nThe list is printed on both sides.")], [], {}),
    ("sentence_of_the_plan_that_only_speaks_of_an_amendment", [said_behind_the_plan("The desk wrote an amendment to PU-2 and threw it away.")], [], {}),
    (
        "name_of_a_card_agreed_by_the_writer",
        [],
        [(0, ("agreements", 2), LABEL_OF_THE_CARD), LOOKS_FOR_THE_LABEL],
        {"WR-1": ["name_only_in_a_card: Other phone", "name_only_in_a_card: a second box labelled Other phone"]},
    ),
    (
        "name_of_a_card_in_what_a_called_function_handles",
        [],
        [(1, ("must_call", 1, "handles"), WITH_THE_OTHER_PHONE), (1, ("check_looks_for", 0, "looks_for", 3), "Other phone")],
        {"WR-2": ["name_only_in_a_card: Other phone"]},
    ),
    (
        "name_of_a_card_in_a_done_condition",
        [],
        [(0, ("done_when", 0, "expected_result"), "saveMember with phone null leaves a quiet member without an Other phone"), LOOKS_FOR_THE_LABEL],
        {"WR-1": ["name_only_in_a_card: Other phone"]},
    ),
    ("name_of_a_card_only_in_a_done_condition", [], [SHOWS_THE_LABEL], {"WR-1": ["name_only_in_a_card: Other phone"]}),
    *(
        (
            f"name_that_only_the_card_marks_in_{field}",
            [CARD_MARKS_ITS_NAME],
            [(0, ("context_records", 1), CARD_SIX), said],
            {"WR-1": ["name_only_in_a_card: Second number"]},
        )
        for field, said in SAYS_THE_NAME_OF_THE_CARD.items()
    ),
    *((f"name_of_a_card_that_{what}_has_too", plan, [*changes, WRITER_SAYS_THE_NAME], {}) for what, plan, changes in OTHER_PHONE_ELSEWHERE_IN_THE_PLAN),
    ("card_that_names_files_of_the_plan_and_of_the_project", [(("context_records", 1), CARD_SEVEN)], [(0, ("context_records", 1), CARD_SEVEN)], {}),
    (
        "card_that_names_the_feature_folder_of_the_plan",
        [*IMPORT_IS_A_FEATURE, (("context_records", 1), CARD_NINE)],
        [*IMPORT_CARRIED_AS_A_FEATURE, *IMPORT_PAGE_IN_THE_FOLDER, new_files(1, "src/import/", "src/import/page.ts"), (1, ("context_records", 0), CARD_NINE)],
        {},
    ),
    *(
        (
            f"name_of_one_word_from_a_card_{how}",
            [(("context_records", 1), CARD_EIGHT)],
            [(0, ("context_records", 1), CARD_EIGHT), (0, ("input_meanings", 0, "repeated"), words)],
            {"WR-1": [f"name_only_in_a_card: {found}"]} if found else {},
        )
        for how, (words, found) in SAYS_A_NAME_OF_ONE_WORD.items()
    ),
    ("name_of_a_card_that_the_user_says_too", LABEL_OF_THE_USER, [SECOND_BOX_BUILT, LOOKS_FOR_THE_LABEL, SHOWS_THE_LABEL], {}),
    (
        "name_of_a_card_that_the_user_says_in_small_letters",
        [CARD_MARKS_ITS_NAME, *SECOND_NUMBER_OF_THE_USER],
        [(0, ("context_records", 1), CARD_SIX), SAYS_THE_NAME_OF_THE_CARD["the_reason_of_the_writer_in_small_letters"]],
        {},
    ),
    ("unit_built_here_that_the_plan_excludes_too", *excluded_too("PU-1"), {"WR-1": ["wrongly_not_built_here: PU-1"]}),
    ("requirement_built_here_that_the_plan_excludes_too", *excluded_too("REQ-1"), {"WR-1": ["wrongly_not_built_here: REQ-1"]}),
    ("sentence_of_a_unit_shown_here_that_the_plan_excludes_too", *excluded_too("PU-1.2"), {"WR-1": ["wrongly_not_built_here: PU-1.2"]}),
    ("sentence_with_a_check_of_its_own_that_the_plan_excludes_too", *excluded_too("PU-1-change.2"), {"WR-1": ["wrongly_not_built_here: PU-1-change.2"]}),
    ("file_changed_here_that_the_plan_excludes_too", *excluded_too("src/member-page.ts"), {"WR-1": ["wrongly_not_built_here: src/member-page.ts"]}),
    ("folder_with_a_file_changed_here_that_the_plan_excludes_too", *excluded_too("src/"), {"WR-1": ["wrongly_not_built_here: src/"]}),
    ("same_folder_without_its_slash_that_the_plan_excludes_too", *excluded_too("src"), {"WR-1": ["wrongly_not_built_here: src"]}),
    ("feature_built_here_that_the_plan_excludes_too", *excluded_too("FEAT-phone"), {"WR-1": ["wrongly_not_built_here: FEAT-phone"]}),
    ("heavier_test_run_here_that_the_plan_excludes_too", *excluded_too("HT-1"), {"WR-1": ["wrongly_not_built_here: HT-1"]}),
    ("unit_of_another_request_that_the_plan_excludes_here", *excluded_too("PU-2"), {}),
    ("folder_for_later_with_no_file_of_a_request", *excluded_too("src/export/"), {}),
    (
        "journey_held_here_that_the_plan_excludes_too",
        [(("exclusions", 1), {"what_ref": "J-1", "because": SAID_LATER, "names": ["PU-2"]})],
        [(1, ("not_built_here", 1), {"what_ref": "J-1", "built_by_request_id": None, "because": SAID_LATER})],
        {"WR-2": ["wrongly_not_built_here: J-1"]},
    ),
    (
        "document_made_here_that_the_plan_excludes_too",
        [*excluded_too("DOC-9")[0], (("plan_units", 0, "build_rules", "document_refs"), ["DOC-9"])],
        [*excluded_too("DOC-9")[1], (0, ("unit_stage_card", "document_refs"), ["DOC-9"])],
        {"WR-1": ["wrongly_not_built_here: DOC-9"]},
    ),
    (
        "contract_kept_here_that_the_plan_excludes_too",
        [CONTRACT_IN_PLACE_OF_THE_DECISION, *phone_contract(), *excluded_too("PU-3")[0]],
        [*CONTRACT_ACCOUNTS, *UNDER_THE_NAME_OF_THE_CONTRACT, *excluded_too("PU-3")[1]],
        {"WR-1": ["wrongly_not_built_here: PU-3"]},
    ),
    (
        "wish_built_here_that_the_plan_excludes_for_another_part_only",
        [(("exclusions", 1), {"what_ref": "S1", "because": NO_NUMBER_CHANGED, "names": ["PU-2"]})],
        [(1, ("not_built_here", 1), {"what_ref": "S1", "built_by_request_id": None, "because": NO_NUMBER_CHANGED})],
        {},
    ),
    ("unit_for_later_that_nobody_builds", *excluded_too("PU-9"), {}),
    *(
        (f"pack_names_nobody_{number}", [change], filled_from_it, {"workgraph": [f"name_not_in_the_pack: {found}"]})
        for number, (change, filled_from_it, found) in enumerate(NAMES_NOBODY_HAS, start=1)
    ),
    (
        "pack_silent_on_a_recording_recipe",
        [(("plan_units", 0, "build_rules", "recording_recipe_ref"), None)],
        [],
        {"workgraph": ["pack_does_not_say: recording_recipe_ref of plan_units/PU-1/build_rules"]},
    ),
    (
        "decision_that_names_a_unit_outside_the_pack",
        [(("decisions", 0, "names"), ["PU-1", "PU-9"])],
        [(1, ("decisions", 0), None)],
        {"workgraph": ["name_not_in_the_pack: PU-9 in decisions/DEC-1"]},
    ),
    ("same_decision_with_the_names_that_stand_in_the_pack", [(("decisions", 0, "names"), ["PU-1"])], [(1, ("decisions", 0), None)], {}),
    (
        "decision_of_another_unit_behind_the_place_of_a_unit",
        [(("decisions", 1, "names"), ["PU-1"])],
        [(1, ("decisions", 1), None)],
        {"workgraph": ["decision_for_other_units: DEC-2 behind a build rule of PU-2"]},
    ),
    ("decision_of_a_unit_and_of_a_requirement_behind_their_places", [(("decisions", 1, "names"), ["PU-1", "REQ-2"])], [], {}),
    (
        "comment_rule_that_a_decision_nobody_has_turns_off",
        *rule_of_both("comment_rule", {"mode": "off", "decision_ref": "DEC-77"}),
        {"workgraph": ["name_not_in_the_pack: DEC-77 in plan_units/PU-1", "name_not_in_the_pack: DEC-77 in plan_units/PU-2"]},
    ),
    ("comment_rule_that_a_decision_of_the_plan_turns_off", *rule_of_both("comment_rule", NO_COMMENT_RULE), {}),
    ("two_comment_rules_in_one_project", *rule_of_the_desk("comment_rule", NO_COMMENT_RULE), {"workgraph": ["build_rule_differs_in_one_project: comment_rule of PU-2"]}),
    ("two_document_rules_in_one_project", *rule_of_the_desk("document_rule_ref", "DEC-2"), {"workgraph": ["build_rule_differs_in_one_project: document_rule_ref of PU-2"]}),
    ("two_map_entries_in_one_feature", *rule_of_the_desk("feature_map_entry_ref", "MAP-import"), {"workgraph": ["build_rule_differs_in_one_feature: feature_map_entry_ref of PU-2"]}),
    ("two_places_in_one_feature", [IMPORT_IN_A_FEATURE_FOLDER], IMPORT_BUILT_IN_ITS_FEATURE_FOLDER, {}),
    (
        "two_feature_folders_in_one_feature",
        [(("plan_units", 0, "build_rules", "feature_folder"), {**IMPORT_FEATURE, "path": "src/member"}), IMPORT_IN_A_FEATURE_FOLDER],
        IMPORT_BUILT_IN_ITS_FEATURE_FOLDER,
        {"workgraph": ["build_rule_differs_in_one_feature: feature_folder of PU-2"]},
    ),
    (
        "one_feature_folder_with_and_without_its_slash",
        [(("plan_units", index, "build_rules", "feature_folder"), {**IMPORT_FEATURE, "path": path}) for index, path in enumerate(("src/", "src"))],
        [
            *((index, ("feature_folder",), {**IMPORT_FEATURE, "path": path}) for index, path in enumerate(("src", "src/"))),
            *(new_files(index, "src/", path) for index, path in enumerate(("src/member-page.ts", "src/import-page.ts"))),
        ],
        {},
    ),
]

BEFORE_THE_CHECKS: list[Change] = [(0, ("agreements", 1), None), (0, ("check_looks_for",), []), (1, ("check_looks_for",), [])]


def set_at(target: Any, path: tuple[Any, ...], value: Any) -> None:
    for key in path[:-1]:
        target = target[key]
    if value is None:
        del target[path[-1]]
    elif isinstance(target, list) and path[-1] in (AT_THE_END, len(target)):
        target.append(value)
    else:
        target[path[-1]] = value


def with_changes(requests: list[Record], changes: list[Change]) -> list[Record]:
    changed = copy.deepcopy(requests)
    for index, path, value in changes:
        set_at(changed[index] if path[0] in changed[index] else changed[index]["carried"], path, copy.deepcopy(value))
    return changed


def changed_plan(changes: list[PlanChange]) -> Record:
    pack = copy.deepcopy(EXAMPLE_PACK)
    quoted = sources_quoted_in([value for _, value in changes])
    pack["sources"].update({name: SOURCES[name] for name in SOURCES if name in quoted})
    pack["user_sources"] += [name for name in LATER_MESSAGES if name in quoted]
    for path, value in changes:
        set_at(pack, path, copy.deepcopy(value))
    return pack


SETUP_UNIT: list[PlanChange] = [
    (
        ("plan_units", 2),
        {
            "plan_unit_id": "PU-0",
            "section": place_of("PLAN-setup", SOURCES["PLAN-setup"]),
            "requirement_refs": ["PWIZ-134"],
            "acceptance_item_refs": ["AI-0"],
            "must_call": [],
            "build_rules": build_rules("PU-0", "package.json"),
        },
    ),
    (("acceptance_items", "AI-0"), SETUP_ITEM),
    *listed(plan_sentences("PU-0", SOURCES["PLAN-setup"], {2: ["AI-0"]}, "PLAN-setup")),
]


def setup_request() -> Record:
    setup = example_request("WR-0", "PU-0", ["AI-0"], [], ["package.json"], "tests/setup.test.ts", [])
    setup["carried"] = {
        "passages": [
            {
                "passage_id": "P1",
                "kind": "plan_unit_section",
                "place": place_of("PLAN-setup", SOURCES["PLAN-setup"]),
                "sentences": accounts_of(plan_sentences("PU-0", SOURCES["PLAN-setup"], {2: ["AI-0"]}, "PLAN-setup")),
            }
        ],
        "terms": [],
        "decisions": [copy.deepcopy(BOTH_DECISIONS[1])],
        "input_meanings": [],
        "must_call": [],
        "agreements": [],
        "new_files": [],
        "own_tests": [{"path": "tests/setup.test.ts", "filled": {"by": "program", "from": "test_repository_discovery"}}],
        "check_looks_for": [{"acceptance_item_ref": "AI-0", "looks_for": ["npm run setup", "npm run check"]}],
        "done_when": [],
        "not_built_here": [{"what_ref": "S5", "built_by_request_id": None, "because": NEXT_YEAR}],
        "context_records": [],
        "unit_splits": [],
    }
    return setup


AFTER_THE_SETUP: Change = (0, ("ordering", "depends_on"), ["WR-0"])


def driver_from(request_id: str) -> Record:
    return {"kind": "prerequisite", "command": "npm run driver", "driver_request_ref": request_id}


def rule_unit_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    plan = changed_plan(SETUP_UNIT)
    drivers: list[PlanChange] = [
        *SETUP_UNIT,
        (("plan_units", 2, "requirement_refs"), ["PWIZ-117"]),
        (("plan_units", 2, "build_rules", "driver"), MAKES_THE_DRIVER),
        (("plan_units", 0, "build_rules", "driver"), DRIVER_MADE_BEFORE),
    ]
    driver_plan = changed_plan(drivers)
    makes_the_driver: Change = (2, ("unit_stage_card", "driver"), MAKES_THE_DRIVER)
    page_uses_it: Change = (0, ("unit_stage_card", "driver"), driver_from("WR-0"))
    late = {"workgraph": ["starts_before_the_setup_unit: WR-1", "starts_before_the_setup_unit: WR-2"]}
    without_a_journey = changed_plan([*SETUP_UNIT, (("journeys",), {})])

    def built(*changes: Change) -> list[Record]:
        return with_changes([*example_requests(), setup_request()], list(changes))

    def built_as_one(*changes: Change) -> list[Record]:
        both_drivers: Change = (0, ("unit_stage_card", "driver"), [PROVEN_DRIVER, driver_from("WR-0")])
        makes_it: Change = (1, ("unit_stage_card", "driver"), MAKES_THE_DRIVER)
        return with_changes([one_request_for_both_units(), setup_request()], [both_drivers, makes_it, *changes])

    the_desk_builds_it_too = [example_requests()[0], in_one_request(example_requests()[1], setup_request())]
    nobody_waits_for_it: PlanChange = (("plan_units", 0, "build_rules", "driver"), PROVEN_DRIVER)
    second_uses_it = changed_plan([*drivers, nobody_waits_for_it, (("plan_units", 1, "build_rules", "driver"), DRIVER_MADE_BEFORE)])
    made_by_the_page = changed_plan([*drivers, (("plan_units", 1, "build_rules", "driver"), {**DRIVER_MADE_BEFORE, "driver_plan_unit_id": "PU-1"})])

    return [
        ("setup_unit_names_its_rule", plan, built(AFTER_THE_SETUP), {}),
        (
            "feature_in_one_request_behind_the_setup_unit_without_a_journey",
            without_a_journey,
            with_changes([one_request_for_both_units(), setup_request()], [AFTER_THE_SETUP]),
            {},
        ),
        (
            "feature_in_two_requests_behind_the_setup_unit_without_a_journey",
            without_a_journey,
            built(AFTER_THE_SETUP),
            {"workgraph": ["feature_without_a_journey: FEAT-phone in WR-1, WR-2"]},
        ),
        (
            "setup_unit_and_a_part_in_one_request",
            plan,
            the_desk_builds_it_too,
            {"workgraph": ["standing_rule_unit_not_alone: WR-2", "starts_before_the_setup_unit: WR-1"]},
        ),
        (
            "driver_unit_and_a_part_in_one_request",
            changed_plan([*drivers, nobody_waits_for_it]),
            with_changes(the_desk_builds_it_too, [(1, ("unit_stage_card", "driver"), [PROVEN_DRIVER, MAKES_THE_DRIVER])]),
            {"workgraph": ["standing_rule_unit_not_alone: WR-2"]},
        ),
        (
            "driver_unit_with_a_wish_of_the_user",
            changed_plan([*drivers, (("plan_units", 2, "requirement_refs"), ["PWIZ-117", "REQ-9"])]),
            built(AFTER_THE_SETUP, makes_the_driver, page_uses_it),
            {"workgraph": ["requirement_of_nobody: REQ-9 of PU-0", "standing_rule_beside_a_wish: PU-0"]},
        ),
        (
            "driver_from_a_unit_that_is_no_driver_unit",
            made_by_the_page,
            built(AFTER_THE_SETUP, makes_the_driver, page_uses_it, (1, ("unit_stage_card", "driver"), driver_from("WR-1"))),
            {"workgraph": ["starts_before_the_driver_unit: WR-2"]},
        ),
        (
            "driver_of_the_plan_under_another_command",
            driver_plan,
            built(AFTER_THE_SETUP, makes_the_driver, (0, ("unit_stage_card", "driver"), {**driver_from("WR-0"), "command": "npm run other"})),
            {"WR-1": ["build_rule_not_carried: driver of PU-1"]},
        ),
        ("features_start_before_the_setup_unit", plan, built(), late),
        (
            "setup_unit_names_nothing",
            changed_plan([*SETUP_UNIT, (("plan_units", 2, "requirement_refs"), [])]),
            built(AFTER_THE_SETUP),
            {"workgraph": ["plan_unit_without_requirement_refs: PU-0"]},
        ),
        (
            "setup_unit_with_a_wish_of_the_user",
            changed_plan([*SETUP_UNIT, (("plan_units", 2, "requirement_refs"), ["PWIZ-134", "REQ-9"])]),
            built(AFTER_THE_SETUP),
            {"workgraph": ["requirement_of_nobody: REQ-9 of PU-0", "standing_rule_beside_a_wish: PU-0"]},
        ),
        ("driver_unit_before_the_part_that_uses_it", driver_plan, built(AFTER_THE_SETUP, makes_the_driver, page_uses_it), {}),
        (
            "driver_unit_beside_the_feature_folder",
            changed_plan([*drivers, IMPORT_IN_A_FEATURE_FOLDER]),
            built(AFTER_THE_SETUP, makes_the_driver, page_uses_it, *IMPORT_BUILT_IN_ITS_FEATURE_FOLDER),
            {},
        ),
        ("driver_unit_before_the_request_whose_second_unit_uses_it", second_uses_it, built_as_one(AFTER_THE_SETUP), {}),
        ("request_starts_before_the_driver_unit_of_its_second_unit", second_uses_it, built_as_one(), {"workgraph": ["starts_before_the_driver_unit: WR-1"]}),
        (
            "part_starts_before_its_driver_unit",
            driver_plan,
            built(makes_the_driver, page_uses_it),
            {"workgraph": ["starts_before_the_driver_unit: WR-1"]},
        ),
        (
            "driver_unit_names_no_rule",
            changed_plan([*SETUP_UNIT, (("plan_units", 2, "build_rules", "driver"), MAKES_THE_DRIVER)]),
            built(AFTER_THE_SETUP, makes_the_driver),
            {"workgraph": ["driver_unit_and_its_rule_differ: WR-0"]},
        ),
        (
            "part_that_does_not_wait_for_the_planned_driver",
            driver_plan,
            built(AFTER_THE_SETUP, makes_the_driver),
            {"WR-1": ["build_rule_not_carried: driver of PU-1"]},
        ),
        (
            "journey_across_the_driver_unit",
            changed_plan([*drivers, (("journeys", "J-1"), ["PU-0", "PU-1", "PU-2"])]),
            [
                *with_changes(built(AFTER_THE_SETUP, makes_the_driver, page_uses_it)[:2], []),
                *with_changes([built(makes_the_driver)[2]], [(0, ("not_built_here", 1), JOURNEY_ELSEWHERE)]),
            ],
            {"workgraph": ["journey_crosses_the_driver_unit: J-1"]},
        ),
    ]


def split_page(first_reason: str | None, second_reason: str | None) -> list[Record]:
    page, desk = example_requests()
    empty_box = copy.deepcopy(page)
    shared = {**SAVED_ELEMENT, "used_by_request_ids": ["WR-3"], "keeps_acceptance_item_ref": "AI-1"}
    title: Record = {"sentence_id": "PU-1.1", "binds_nothing_because": TITLE}

    def elsewhere(names: list[str], request_id: str) -> list[Record]:
        return [{"sentence_id": name, "built_by_request_ids": [request_id]} for name in names]

    def reason(text: str | None) -> list[Record]:
        return [] if text is None else [{"plan_unit_id": "PU-1", "request_ids": ["WR-1", "WR-3"], "because": text}]

    page["source_acceptance_unit_ids"], page["acceptance_criteria"] = ["AI-1"], page["acceptance_criteria"][:1]
    page["carried"]["passages"][0]["sentences"] = [{"sentence_id": "S1", "built_here": ["AI-1"]}, *elsewhere(["S2"], "WR-3")]
    page["carried"]["passages"][3]["sentences"] = elsewhere(["S6"], "WR-3")
    page["carried"]["agreements"][1] = shared
    page["carried"]["check_looks_for"] = page["carried"]["check_looks_for"][:1]
    page["carried"]["not_built_here"].append({"what_ref": "AI-2", "built_by_request_id": "WR-3", "because": "The second builder makes the empty box."})
    page["carried"]["unit_splits"] = reason(first_reason)

    empty_box["request_id"] = empty_box["unit_stage_card"]["worknode_ref"] = "WR-3"
    empty_box["source_acceptance_unit_ids"], empty_box["acceptance_criteria"] = ["AI-2"], empty_box["acceptance_criteria"][1:]
    empty_box["ordering"]["depends_on"] = ["WR-1"]
    empty_box["ordering"]["ordering_reason"] = "It changes the page that WR-1 makes and says Saved in the element that WR-1 owns."
    empty_box["write_set_candidates"] = ["src/member-page.ts", "tests/empty-box.test.ts"]
    empty_box["implementation_surfaces"] = ["src/member-page.ts"]
    empty_box["carried"].update(
        {
            "agreements": [shared],
            "own_tests": [{"path": "tests/empty-box.test.ts", "filled": {"by": "program", "from": "test_repository_discovery"}}],
            "check_looks_for": empty_box["carried"]["check_looks_for"][1:],
            "done_when": [],
            "unit_splits": reason(second_reason),
        }
    )
    passages = empty_box["carried"]["passages"]
    passages[0]["sentences"] = [*elsewhere(["S1"], "WR-1"), {"sentence_id": "S2", "built_here": ["AI-2"]}]
    passages[1]["sentences"] = [title, *elsewhere(["PU-1.2", "PU-1.3", "PU-1.4", "PU-1.5"], "WR-1")]
    passages[4]["sentences"] += elsewhere(["PU-1-change.2"], "WR-1")
    empty_box["carried"]["not_built_here"].append({"what_ref": "AI-1", "built_by_request_id": "WR-1", "because": "The first builder makes the page."})
    desk["ordering"]["required_before_completion"] = ["WR-3"]
    return [page, desk, empty_box]


SPLIT_REASON = "One builder cannot hold the page and the empty box together."


def split_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    open_split = ["hole_split_without_reason: PU-1 in WR-1, WR-3"]
    unnamed = split_page(SPLIT_REASON, SPLIT_REASON)
    del unnamed[0]["carried"]["not_built_here"][-1]
    cut = split_page(SPLIT_REASON, SPLIT_REASON)
    cut[2]["carried"]["passages"][1]["place"] = place_of("PLAN-members", PAGE_TITLE)
    of_the_others = split_page(SPLIT_REASON, SPLIT_REASON)
    of_the_others[1]["carried"]["agreements"].append(of_the_others[2]["carried"]["agreements"][0])
    return [
        ("one_unit_split_with_its_reason", EXAMPLE_PACK, split_page(SPLIT_REASON, SPLIT_REASON), {}),
        ("agreement_two_other_requests_share", EXAMPLE_PACK, of_the_others, {"WR-2": ["agreement_of_others: AG-2"]}),
        (
            "item_that_must_hold_from_a_third_request",
            EXAMPLE_PACK,
            with_changes(split_page(SPLIT_REASON, SPLIT_REASON), shape_keeps("AI-2")),
            {name: ["kept_item_not_held: AI-2 in AG-1"] for name in ("WR-1", "WR-2")},
        ),
        (
            "item_that_must_hold_from_the_one_that_owns_the_shape",
            EXAMPLE_PACK,
            with_changes(split_page(SPLIT_REASON, SPLIT_REASON), shape_keeps("AI-1")),
            {},
        ),
        ("one_unit_split_without_a_reason", EXAMPLE_PACK, split_page(None, None), {"WR-1": open_split, "WR-3": open_split}),
        (
            "one_unit_split_with_a_reason_about_other_requests",
            EXAMPLE_PACK,
            with_changes(split_page(SPLIT_REASON, SPLIT_REASON), [(index, ("unit_splits", 0, "request_ids"), ["WR-1", "WR-2"]) for index in (0, 2)]),
            {"WR-1": open_split, "WR-3": open_split},
        ),
        (
            "sentence_built_with_an_item_the_other_builder_holds",
            EXAMPLE_PACK,
            with_changes(split_page(SPLIT_REASON, SPLIT_REASON), [(2, ("passages", 1, "sentences", 1), {"sentence_id": "PU-1.2", "built_here": ["AI-1"]})]),
            {"WR-3": ["account_names_nothing: PU-1.2"]},
        ),
        (
            "one_split_with_two_reasons",
            EXAMPLE_PACK,
            split_page(SPLIT_REASON, "It looked large."),
            {"WR-1": ["split_differs: PU-1 with WR-3"], "WR-3": ["split_differs: PU-1 with WR-1"]},
        ),
        ("split_that_does_not_say_what_the_other_builds", EXAMPLE_PACK, unnamed, {"WR-1": ["item_not_named: AI-2"]}),
        (
            "split_with_the_unit_cut_in_one_packet",
            EXAMPLE_PACK,
            cut,
            {
                "WR-3": [
                    f"paragraph_left_out: PU-1: {PAGE_SECTION.partition(chr(10) * 2)[2][:60]}",
                    *(f"account_without_its_sentence: PU-1.{number}" for number in (2, 3, 4, 5)),
                ]
            },
        ),
    ]


def in_one_request(whole: Record, other: Record) -> Record:
    for field in ("source_plan_unit_ids", "source_acceptance_unit_ids", "acceptance_criteria", "read_set", "implementation_surfaces", "write_set_candidates"):
        whole[field] = [*whole[field], *other[field]]
    units = whole["source_plan_unit_ids"]
    whole["model_routing"]["source_plan_unit_ids"] = whole["authority"]["owner_refs"] = units
    whole["feature_folder"]["paths"] += other["feature_folder"]["paths"]
    recipes = [RECIPES[name] for name in units if name in RECIPES]
    whole["unit_stage_card"]["recording_recipe_ref"] = recipes if len(recipes) > 1 else recipes[0]
    carried = whole["carried"]
    for field in ("input_meanings", "own_tests", "check_looks_for"):
        carried[field] += other["carried"][field]
    carried["passages"] += [{**passage, "passage_id": f"P{number}"} for number, passage in enumerate(other["carried"]["passages"], start=len(carried["passages"]) + 1)]
    return whole


def one_request_for_both_units() -> Record:
    page, desk = example_requests()
    desk["read_set"] = ["src/rows.ts"]
    whole = in_one_request(page, desk)
    own, other = whole["carried"], desk["carried"]
    own["must_call"] = other["must_call"]
    own["agreements"] = [copy.deepcopy(SAVED_ELEMENT)]
    own["done_when"] = [copy.deepcopy(REFUSAL_SHOWN), own["done_when"][1]]
    own["not_built_here"] = other["not_built_here"]
    return whole


def one_request_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    made_nowhere: list[Change] = [
        (0, ("write_set_candidates", 1), None),
        (0, ("implementation_surfaces",), ["src/member-page.ts", "src/import-page.ts"]),
    ]
    names_itself: list[Change] = [
        (1, ("must_call", 1, "made_by_request_id"), "WR-2"),
        (1, ("read_set",), ["src/rows.ts"]),
        (1, ("agreements", 0), None),
        (0, ("agreements", 0), None),
        (0, ("done_when", 0), None),
    ]
    alone = {"WR-2": ["must_call_not_found: saveMember", "function_to_make_not_named: saveMember in src/member-store.ts for WR-2"]}
    unreachable: Record = {"kind": "unreachable", "decision_ref": "DEC-2"}
    another_driver = changed_plan([(("plan_units", 1, "build_rules", "driver"), unreachable)])
    another_decision = changed_plan([(("plan_units", 1, "build_rules", "feature_folder", "decision_ref"), "DEC-1")])

    def both(field: str, value: Any) -> list[Record]:
        path = ("feature_folder", field) if field == "decision_ref" else ("unit_stage_card", field)
        return with_changes([one_request_for_both_units()], [(0, path, value)])

    beside_the_folder: list[Change] = [
        (0, ("write_set_candidates", 3), "src/import/page.ts"),
        works_in(0, *PAGE_FILES, "src/import/page.ts"),
        place_carried(0, *PAGE_FILES),
        new_files(0, "src/import/", "src/import/page.ts"),
    ]
    return [
        ("two_units_in_one_request_where_one_calls_the_other", EXAMPLE_PACK, [one_request_for_both_units()], {}),
        (
            "two_units_in_one_request_where_one_has_the_feature_folder",
            changed_plan([IMPORT_IN_A_FEATURE_FOLDER]),
            with_changes([one_request_for_both_units()], beside_the_folder),
            {"WR-1": ["build_rule_not_carried: feature_folder of PU-2"]},
        ),
        (
            "two_units_in_one_request_without_the_recipe_of_the_second",
            EXAMPLE_PACK,
            both("recording_recipe_ref", "FILM-1"),
            {"WR-1": ["build_rule_not_carried: recording_recipe_ref of PU-2"]},
        ),
        (
            "two_units_in_one_request_with_the_recipe_of_nobody",
            EXAMPLE_PACK,
            both("recording_recipe_ref", ["FILM-1", "FILM-2", "FILM-9"]),
            {"WR-1": ["build_rule_the_plan_does_not_give: FILM-9 in recording_recipe_ref"]},
        ),
        ("two_units_in_one_request_with_the_driver_of_each", another_driver, both("driver", [PROVEN_DRIVER, unreachable]), {}),
        (
            "two_units_in_one_request_without_the_driver_of_the_second",
            another_driver,
            both("driver", PROVEN_DRIVER),
            {"WR-1": ["build_rule_not_carried: driver of PU-2"]},
        ),
        (
            "two_units_in_one_request_with_the_driver_of_nobody",
            EXAMPLE_PACK,
            both("driver", [PROVEN_DRIVER, unreachable]),
            {"WR-1": ["build_rule_the_plan_does_not_give: DEC-2 in driver"]},
        ),
        (
            "two_units_in_one_request_with_the_driver_command_of_nobody",
            EXAMPLE_PACK,
            both("driver", [PROVEN_DRIVER, {**PROVEN_DRIVER, "command": "npm run other"}]),
            {"WR-1": ["build_rule_the_plan_does_not_give: npm run other in driver"]},
        ),
        (
            "two_units_in_one_request_with_a_wish_shown_by_an_item_of_the_other",
            EXAMPLE_PACK,
            with_changes([one_request_for_both_units()], [(0, ("passages", 5, "sentences", 1, "built_here"), ["AI-1"])]),
            {"WR-1": ["account_names_nothing: S4"]},
        ),
        ("two_units_in_one_request_with_the_decision_behind_each_place", another_decision, both("decision_ref", ["DEC-2", "DEC-1"]), {}),
        (
            "two_units_in_one_request_without_the_decision_behind_the_second_place",
            another_decision,
            both("decision_ref", "DEC-2"),
            {"WR-1": ["build_rule_not_carried: feature_folder of PU-2"]},
        ),
        (
            "two_units_in_one_request_without_the_file_it_makes",
            EXAMPLE_PACK,
            with_changes([one_request_for_both_units()], made_nowhere),
            {
                "WR-1": ["function_to_make_not_named: saveMember in src/member-store.ts for WR-1"],
                "workgraph": ["planned_file_nobody_makes: src/member-store.ts"],
            },
        ),
        ("calling_unit_alone_names_itself_as_the_maker", EXAMPLE_PACK, with_changes(example_requests(), names_itself), alone),
    ]


def decisions_in_a_list_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    on_the_page, at_the_desk = "- DEC-10. The page has large letters.", "- DEC-11. The import page has small letters."
    sources = {**EXAMPLE_PACK["sources"], "PLAN-letters": f"{on_the_page}\n\n{at_the_desk}"}
    page, desk = (
        {"decision_ref": name, "place": place_of("PLAN-letters", text, sources)} for name, text in (("DEC-10", on_the_page), ("DEC-11", at_the_desk))
    )
    pack = {**EXAMPLE_PACK, "sources": sources, "decisions": [*EXAMPLE_PACK["decisions"], {**page, "names": ["PU-1"]}, {**desk, "names": ["PU-2"]}]}
    both = {**page, "place": place_of("PLAN-letters", sources["PLAN-letters"], sources)}
    return [
        ("decision_in_a_list_with_blank_lines", pack, with_changes(example_requests(), [(0, ("decisions", 2), page), (1, ("decisions", 2), desk)]), {}),
        (
            "decision_of_another_part_in_one_list_with_its_own",
            pack,
            with_changes(example_requests(), [(0, ("decisions", 2), both), (1, ("decisions", 2), desk)]),
            {"WR-1": [f"paragraph_of_another_request: DEC-10: {at_the_desk}"]},
        ),
    ]


def second_version_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    def with_a_new_card(*cards: str) -> tuple[Record, list[Record]]:
        sources = {**EXAMPLE_PACK["sources"], "CARDS": "\n\n".join(cards)}
        earlier = {**NOT_ASKED, "place": place_of("CARDS", CARD, sources)}
        new = {**CARD_FIVE, "cited_plan_unit_ids": ["PU-2"], "place": place_of("CARDS", VOLUNTEER_ON_THE_PAGE, sources)}
        pack = {**EXAMPLE_PACK, "plan_versions": ["PACK-1", "PACK-2"], "sources": sources, "context_records": [earlier, new]}
        return pack, with_changes(example_requests(), [(1, PLAN_VERSION, "PACK-2"), (1, ("context_records", 0), new)])

    moved = ["changed_text: CARDS", "context_record_left_out: CARD-4", "context_record_of_another_request: CARD-4"]
    return [
        ("new_version_that_puts_its_text_in_front_of_an_earlier_one", *with_a_new_card(VOLUNTEER_ON_THE_PAGE, CARD), {"WR-1": moved}),
        ("new_version_that_adds_its_text_behind_the_earlier_ones", *with_a_new_card(CARD, VOLUNTEER_ON_THE_PAGE), {}),
    ]


LISTED_WITH_THEIR_MARKS = (
    "numbers",
    "numbers_with_a_bracket",
    "numbers_in_brackets",
    "letters_with_a_bracket",
    "capital_letters_with_a_bracket",
    "letters_in_brackets",
    "boxes",
    "ticks",
)
INTRODUCED_WITH_BLANK_LINES = {
    "points": "{}\n\n- {}\n\n- {}\n\n- {}",
    "stars": "{}\n\n* {}\n\n* {}\n\n* {}",
    "plus_signs": "{}\n\n+ {}\n\n+ {}\n\n+ {}",
    "round_points": "{}\n\n• {}\n\n• {}\n\n• {}",
    "numbers": "{}\n\n1. {}\n\n2. {}\n\n3. {}",
    "numbers_with_a_bracket": "{}\n\n1) {}\n\n2) {}\n\n3) {}",
    "numbers_in_brackets": "{}\n\n(1) {}\n\n(2) {}\n\n(3) {}",
    "letters_with_a_bracket": "{}\n\na) {}\n\nb) {}\n\nc) {}",
    "capital_letters_with_a_bracket": "{}\n\nA) {}\n\nB) {}\n\nC) {}",
    "letters_in_brackets": "{}\n\n(a) {}\n\n(b) {}\n\n(c) {}",
    "short_dashes": "{}\n\n– {}\n\n– {}\n\n– {}",
    "long_dashes": "{}\n\n— {}\n\n— {}\n\n— {}",
    "points_in_the_middle": "{}\n\n· {}\n\n· {}\n\n· {}",
    "boxes": "{}\n\n☐ {}\n\n☑ {}\n\n☒ {}",
    "ticks": "{}\n\n✓ {}\n\n✓ {}\n\n✔ {}",
    "rows": "{}\n\n| {}\n\n| {}\n\n| {}",
    "lines_that_belong_to_an_entry": "{}\n\n- {}\n\n  {}\n\n- {}",
    "entries_with_an_entry_of_their_own": "{}\n\n- {}:\n\n  - {}\n\n- {}",
    "quoted_lines": "{}\n\n> {}\n\n> {}\n\n> {}",
    "quoted_lines_right_behind_the_introduction": "{}\n> {}\n\n> {}\n\n> {}",
    "lines_of_code": "{}\n\n```\n{}\n\n{}\n\n{}\n```",
    "lines_of_code_right_behind_the_introduction": "{}\n```\n{}\n\n{}\n\n{}\n```",
    "lines_that_are_code_alone": "{}\n\n```{}```\n\n```{}```\n\n```{}```",
    "points_right_behind_the_introduction": "{}\n- {}\n\n- {}\n\n- {}",
    "points_behind_a_bold_introduction": "**{}**\n\n- {}\n\n- {}\n\n- {}",
}


ON_THE_PAGE = "- May the page keep the day?\n  Yes, and it says:\n\n  - the day,\n\n  - the hour."
AT_THE_DESK = "- May the desk print it?\n  Yes."
INTERVIEW = f"{ON_THE_PAGE}\n\n{AT_THE_DESK}"


def heard(message: str, *said: tuple[str, Record]) -> Record:
    sources = {**EXAMPLE_PACK["sources"], "MSG-9": message}
    numbered = [{"sentence_id": f"L{number}", "place": place_of("MSG-9", words, sources), **tie} for number, (words, tie) in enumerate(said, start=1)]
    return {**EXAMPLE_PACK, "sources": sources, "user_sources": [*EXAMPLE_PACK["user_sources"], "MSG-9"], "sentences": [*EXAMPLE_PACK["sentences"], *numbered]}


def quoted_from(pack: Record, index: int, words: str, *accounts: Record) -> Change:
    return printed_later(index, (5, 2)[index], "user_words", place_of("MSG-9", words, pack["sources"]), *accounts)


FOR_THE_PAGE, FOR_THE_DESK = {"requirement_refs": ["REQ-1"]}, {"requirement_refs": ["REQ-2"]}


def interview_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    opening = "The page keeps a day too."
    pack = heard(
        f"{opening}\n\n{INTERVIEW}",
        (opening, {"binds_nothing_because": "the answers say more"}),
        (ON_THE_PAGE[2:], FOR_THE_PAGE),
        (AT_THE_DESK[2:], FOR_THE_DESK),
    )
    desk = quoted_from(pack, 1, AT_THE_DESK, {"sentence_id": "L3", "built_here": ["AI-3"]})

    def with_words(on_the_page: str, *more: Record) -> list[Record]:
        return with_changes(example_requests(), [quoted_from(pack, 0, on_the_page, {"sentence_id": "L2", "built_here": ["AI-1"]}, *more), desk])

    return [
        ("answers_in_a_list_that_no_line_introduces_each_by_itself", pack, with_words(ON_THE_PAGE), {}),
        (
            "answer_of_another_part_in_a_list_that_no_line_introduces",
            pack,
            with_words(INTERVIEW, {"sentence_id": "L3", "built_by_request_ids": ["WR-2"]}),
            {"WR-1": [f"paragraph_of_another_request: P8: {AT_THE_DESK}"]},
        ),
    ]


def message_in_pieces_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    shown, as_well, at_last = "name = Ann", "phone =", "desk = no"
    only_shows = {"binds_nothing_because": "it only shows a second line"}
    built, beside_it = {"sentence_id": "L1", "built_here": ["AI-1"]}, {"sentence_id": "L2", **only_shows}
    half, whole = f"```\n{shown}", f"```\n{shown}\n\n{as_well}\n```"
    alone, entry = f"```{shown}```", f"- {shown}"
    entries = f"{entry}\n- {as_well}"
    deeper = f"{entry}\n\n  {as_well}"
    cases = []
    for name, message, words, accounts, findings in (
        ("whole_block_of_code_with_blank_lines", whole, whole, [built, beside_it], {}),
        ("half_a_block_of_code_with_blank_lines", whole, half, [built], {"WR-1": ["passage_cut_short: P8"]}),
        ("half_a_block_of_code_that_nobody_closed", whole.removesuffix("\n```"), half, [built], {}),
        ("line_of_code_before_words_and_another_line_of_code", f"{alone}\n\n{as_well}\n\n```{at_last}```", alone, [built], {}),
        ("whole_list_without_blank_lines", entries, entries, [built, beside_it], {}),
        ("half_a_list_without_blank_lines", entries, entry, [built], {"WR-1": ["passage_cut_short: P8"]}),
        ("entry_with_its_deeper_paragraph", f"{deeper}\n\n- {at_last}", deeper, [built, beside_it], {}),
        ("entry_without_its_deeper_paragraph", f"{deeper}\n\n- {at_last}", entry, [built], {"WR-1": ["passage_cut_short: P8"]}),
    ):
        said = [(shown, FOR_THE_PAGE), (as_well, only_shows), (at_last, only_shows)]
        pack = heard(message, *((words, tie) for words, tie in said if words in message))
        cases.append((name, pack, with_changes(example_requests(), [quoted_from(pack, 0, words, *accounts)]), findings))
    return cases


MESSAGES_WITH_TWO_WISHES = {
    "in_one_paragraph": ("", "{} {}"),
    "in_two_paragraphs": ("", "{}\n\n{}"),
    "under_a_title": (TITLE_WITH_A_UNIT, "{}\n\n{}\n\n{}"),
    "right_under_a_title": (TITLE_WITH_A_UNIT, "{}\n{}\n\n{}"),
    "under_a_title_in_stars": (TITLE_WITH_A_UNIT, "**{}**\n\n{}\n\n{}"),
    "under_a_title_that_names_nothing": ("What I also want", "# {}\n\n{}\n\n{}"),
}


def message_with_two_wishes_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    cases = []
    for kind, (title, shape) in MESSAGES_WITH_TWO_WISHES.items():
        said = [words for words in (title, LATER_WISH, WITH_ITS_SPACES) if words]
        listed_so = [(words, {"binds_nothing_because": "so it is today"}) for words in said]
        cases += [
            (f"message_{kind}_with_its_last_wish_unlisted", heard(shape.format(*said), *listed_so[:-1]), example_requests(), {"workgraph": [f"sentence_not_listed: MSG-9: {WITH_ITS_SPACES}"]}),
            (f"message_{kind}_with_every_sentence_listed", heard(shape.format(*said), *listed_so), example_requests(), {}),
        ]
    return cases


SO_IT_IS_TODAY = {"binds_nothing_because": "so it is today"}
SAID_WITHOUT_A_WORD = ("👍", "👎", "25.")
ANSWERS_WITHOUT_A_WORD = {
    "in_a_sign_behind_a_sentence": ("One number each.", "👍"),
    "in_a_sign_in_front_of_a_sentence": ("👍", "One number each."),
    "in_a_sign_alone": ("👎",),
    "in_a_number_between_two_sentences": ("Thanks.", "25.", "Good night."),
}
SIGNS_THAT_CAN_BE_AN_ANSWER = {
    "a_number": "20.",
    "a_letter": "b)",
    "a_tick": "✓",
    "a_tick_from_a_phone": "✔\ufe0f",
    "an_empty_box": "☐",
    "a_ticked_box": "☑",
    "a_crossed_box": "☒",
    "a_large_box": "⬜",
    "a_drawn_box": "□",
    "a_typed_box": "[ ]",
    "a_typed_box_without_a_blank": "[]",
    "a_typed_box_with_a_cross": "[x]",
}
SIGNS_THAT_SAY_NOTHING = {
    "a_dash": "- {}",
    "a_star": "* {}",
    "a_dot": "• {}",
    "a_line": "{}\n\n---",
    "a_line_of_underscores": "{}\n\n___",
    "a_drawn_line": "{}\n\n───",
    "stars": "**{}**",
    "underscores": "_{}_",
    "brackets": "[{}]",
    "a_quote_mark": "> {}",
    "a_drawn_point": "● {}",
    "a_small_box_as_a_point": "▪ {}",
    "a_hollow_point": "◦ {}",
    "a_thick_line": "{}\n\n▔▔▔",
    "an_arrow": "{} → {}",
    "a_hollow_arrow": "{} ⇨ {}",
    "an_arrow_from_a_phone": "{} ➡\ufe0f {}",
    "an_arrow_down_from_a_phone": "{} ⬇\ufe0f {}",
}


def answers_without_a_word_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    first, second = "Closed ones too", "The list goes on paper."
    heard_so: list[tuple[str, str, tuple[str, ...], str | None]] = []
    for name, said in ANSWERS_WITHOUT_A_WORD.items():
        words = tuple(part for part in said if part not in SAID_WITHOUT_A_WORD)
        [answer] = {*said} - {*words}
        heard_so += [(f"answer_{name}", " ".join(said), words, answer), (f"answer_{name}_listed", " ".join(said), said, None)]
    for name, sign in SIGNS_THAT_CAN_BE_AN_ANSWER.items():
        whole = f"{sign} {first}"
        heard_so += [(f"sentence_with_{name}_that_nobody_listed", whole, (first,), sign), (f"sentence_with_{name}", whole, (whole,), None)]
    for name, shape in SIGNS_THAT_SAY_NOTHING.items():
        message = shape.format(first, second)
        heard_so.append((f"sentence_with_{name}", message, tuple(words for words in (first, second) if words in message), None))
    return [
        (name, heard(message, *((words, SO_IT_IS_TODAY) for words in listed_so)), example_requests(), {"workgraph": [f"sentence_not_listed: MSG-9: {left}"]} if left else {})
        for name, message, listed_so, left in heard_so
    ]


SIGN_OF_THE_PLAN_AND_OF_THE_USER = {
    "a_straight_apostrophe": ("'", "’", "Helper{}s log", "Don{}t ask again"),
    "a_curly_apostrophe": ("’", "'", "Helper{}s log", "Don{}t ask again"),
    "a_plain_hyphen": ("-", "\u2011", "Check{}in", "Pick{}up"),
    "a_hyphen_that_keeps_its_line": ("\u2011", "-", "Check{}in", "Pick{}up"),
}


def one_word_in_two_spellings_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    cases = []
    for sign, (of_the_plan, of_the_user, term, label) in SIGN_OF_THE_PLAN_AND_OF_THE_USER.items():
        term, name, said_so = term.format(of_the_plan), label.format(of_the_plan), label.format(of_the_user)
        wish = f"The page shows each {term.replace(of_the_plan, of_the_user).lower()}."
        entry, card = f"- {term}: one line of the book at the counter.", f'Card 10, not asked. Should the page say "{name}"? One: no. Two: yes. Suggested: one.'
        texts = {"PLAN-book": entry, "MORE-CARDS": card}
        definition, record = place_of("PLAN-book", entry, texts), {**CARD_FIVE, "decision_id": "CARD-10", "place": place_of("MORE-CARDS", card, texts)}
        heard_it = heard(wish, (wish, FOR_THE_PAGE))
        defined = {**heard_it, "sources": {**heard_it["sources"], "PLAN-book": entry}, "sentences": [*heard_it["sentences"], {"sentence_id": "W-9", "place": definition, "defines": term}]}
        built = quoted_from(heard_it, 0, wish, {"sentence_id": "L1", "built_here": ["AI-1"]})
        explained: Change = (0, ("terms", 1), {"term": term, "place": definition})
        asks = {**EXAMPLE_PACK, "sources": {**EXAMPLE_PACK["sources"], "MORE-CARDS": card}, "context_records": [*EXAMPLE_PACK["context_records"], record]}
        later = f"a wish for the year in which the button says {said_so}"
        reasoned = {**asks, "exclusions": [{**asks["exclusions"][0], "because": later}]}
        reason: list[Change] = [(index, ("not_built_here", 0, "because"), later) for index in (0, 1)]
        answer = f"The button says {said_so}."
        settled = heard(answer, (answer, SO_IT_IS_TODAY))
        settled = {**settled, "sources": {**settled["sources"], "MORE-CARDS": card}, "context_records": asks["context_records"]}

        def saying(words: str, record: Record = record) -> list[Record]:
            return with_changes(example_requests(), [(0, ("context_records", 1), record), (0, ("input_meanings", 0, "repeated"), words)])

        in_plain_signs = label.format(min(of_the_plan, of_the_user))
        only_the_card = {"WR-1": [f"name_only_in_a_card: {in_plain_signs}"]}
        cases += [
            (f"term_with_{sign}_in_the_plan_explained", defined, with_changes(example_requests(), [built, explained]), {}),
            (f"term_with_{sign}_in_the_plan_left_out", defined, with_changes(example_requests(), [built]), {"WR-1": [f"term_without_definition: {term}"]}),
            (f"name_of_a_card_with_{sign}", asks, saying(f"the page never says {said_so}"), only_the_card),
            (f"name_of_a_card_with_{sign}_in_marks", asks, saying(f'the page never says "{said_so.lower()}"'), only_the_card),
            (f"name_of_a_card_with_{sign}_that_the_user_says_too", settled, saying(f"the page never says {name}"), {}),
            (f"name_of_a_card_with_{sign}_that_a_reason_of_the_plan_says_too", reasoned, with_changes(saying(f"the page never says {name}"), reason), {}),
            (
                f"words_of_a_card_with_{sign}_that_a_check_looks_for",
                asks,
                with_changes(example_requests(), [(0, ("context_records", 1), record), (0, ("check_looks_for", 1, "looks_for", 4), f'say "{said_so}"')]),
                {"WR-1": [f'name_only_in_a_card: say "{in_plain_signs}"', f"name_only_in_a_card: {in_plain_signs}"]},
            ),
        ]
    return cases


def label_that_a_check_looks_for_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    as_it_stands, retyped = "Don’t ask again", "Don't ask again"
    wish = f"The button says {as_it_stands}."
    pack = heard(wish, (wish, FOR_THE_PAGE))
    built = quoted_from(pack, 0, wish, {"sentence_id": "L1", "built_here": ["AI-1"]})
    return [
        (f"label_a_check_looks_for_{how}", pack, with_changes(example_requests(), [built, (0, ("check_looks_for", 1, "looks_for", 4), words)]), findings)
        for how, words, findings in (("letter_for_letter", as_it_stands, {}), ("in_another_spelling", retyped, {"WR-1": [f"hole_looked_for_not_in_packet: {retyped}"]}))
    ]


def answers_in_one_message_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    asked = {"ASKED-3": "May other members see the number?", "ASKED-4": "May the file have a line of names on top?", "ASKED-5": "Should the desk print the list?"}
    wanted_later = {"binds_nothing_because": SAID_LATER}
    never, one_line, not_yet = "1. No, never.", "2. Yes, one line.", "3. Not before May."
    pack = heard(f"{never}\n{one_line}\n{not_yet}", (never, FOR_THE_PAGE), (one_line, FOR_THE_DESK), (not_yet, wanted_later))
    sources = {**pack["sources"], **asked}
    questions = [place_of(name, text, sources) for name, text in asked.items()]
    every_question = {**pack, "sources": sources, "questions": {**pack["questions"], "MSG-9": questions}}
    last = {"sentence_id": "L3", **wanted_later}
    accounts = (
        [{"sentence_id": "L1", "built_here": ["AI-1"]}, {"sentence_id": "L2", "built_by_request_ids": ["WR-2"]}, last],
        [{"sentence_id": "L1", "built_by_request_ids": ["WR-1"]}, {"sentence_id": "L2", "built_here": ["AI-3"]}, last],
    )
    behind = (6, 3)

    def answered(printed: list[Record]) -> list[Record]:
        answer = [quoted_from(pack, index, sources["MSG-9"], *said) for index, said in enumerate(accounts)]
        asked_before = [
            (index, ("passages", behind[index] + number), {"passage_id": f"Q{number}", "kind": "question", "place": place})
            for index in (0, 1)
            for number, place in enumerate(printed)
        ]
        return with_changes(example_requests(), [*answer, *asked_before])

    left_out = ["text_not_carried: question of MSG-9"]
    return [
        ("three_answers_in_one_message_with_their_questions", every_question, answered(questions), {}),
        ("three_answers_in_one_message_without_one_of_the_questions", every_question, answered(questions[:2]), {"WR-1": left_out, "WR-2": left_out}),
    ]


def question_inside_a_message_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    quoted, answer = "May other members see the number?", "No, never."
    pack = heard(f"> {quoted}\n\n{answer}", (answer, FOR_THE_PAGE))
    place = place_of("MSG-9", f"> {quoted}", pack["sources"])
    with_its_place = {**pack, "questions": {**pack["questions"], "MSG-9": [place]}}
    requests = with_changes(
        example_requests(),
        [
            quoted_from(pack, 0, answer, {"sentence_id": "L1", "built_here": ["AI-1"]}),
            (0, ("passages", 6), {"passage_id": "P9", "kind": "question", "place": place}),
        ],
    )
    not_listed = [entry for entry in EXAMPLE_PACK["sentences"] if entry["sentence_id"] not in ("PU-2.4", "PU-2.5")]
    questions = {**pack["questions"], "MSG-9": [place, place_of("PLAN-members", DESK_ONLY)]}
    in_a_unit = {**pack, "sentences": [*not_listed, pack["sentences"][-1]], "questions": questions}
    return [
        ("question_that_the_user_repeats_before_the_answer", with_its_place, requests, {}),
        ("question_that_the_user_repeats_under_no_name", pack, requests, {"workgraph": [f"sentence_not_listed: MSG-9: > {quoted}"]}),
        (
            "sentences_of_a_unit_called_a_question",
            in_a_unit,
            with_changes(requests, [(1, ("done_when", 0), None)]),
            {"WR-1": ["text_not_carried: question of MSG-9"], "workgraph": [f"sentence_not_listed: PU-2: {DESK_ONLY[:60]}"]},
        ),
    ]


def message_that_nobody_carries_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    first, second, blue_list = "One number each.", "No, two.", 'The page gets a "Blue list".'
    changed_at_once = f"{first}{second}"
    taken_back = {"taken_back_by": place_of("MSG-9", second, {"MSG-9": changed_at_once})}
    return [
        (
            "wish_taken_back_by_the_words_right_behind_it",
            heard(changed_at_once, (first, taken_back), (second, {"binds_nothing_because": "so it is today"})),
            example_requests(),
            {},
        ),
        (
            "wish_with_a_name_in_marks_that_no_packet_has",
            heard(blue_list, (blue_list, FOR_THE_PAGE)),
            example_requests(),
            {"WR-1": ["text_not_carried: L1"], "workgraph": ["sentence_built_nowhere: L1", "name_in_no_packet: Blue list"]},
        ),
    ]


def longest_packet_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    def described_with(letters: int) -> list[Record]:
        return with_changes(example_requests(), [(1, ("must_call", 0, "handles"), "x" * letters)])

    room = LONGEST_PACKET - len(packet_text(described_with(0)[1], EXAMPLE_PACK))
    return [
        ("packet_as_long_as_it_may_be", EXAMPLE_PACK, described_with(room), {}),
        ("packet_one_letter_too_long", EXAMPLE_PACK, described_with(room + 1), {"WR-2": [f"packet_too_long: more than {LONGEST_PACKET} characters"]}),
    ]


ENTRIES_WITH_MORE_BEHIND_THEM = {
    "a_deeper_paragraph": ("- Badge: what a helper wears at the counter.", "\n\n  ", "A helper without one still gets in."),
    "a_paragraph_behind_a_tab": ("  - Badge: what a helper wears at the counter.", "\n\n\t", "A helper without one still gets in."),
    "entries_of_its_own": ("- Badge: one of two things.", "\n  - ", "Red at the counter, blue at the door."),
    "a_flush_paragraph": ("- Badge: what a helper wears at the counter.", "\n\n", "A helper without one still gets in."),
    "a_deeper_paragraph_and_no_mark": ("Badge: what a helper wears at the counter.", "\n\n  ", "A helper without one still gets in."),
}
BEHIND_THE_ENTRY = ("a_flush_paragraph", "a_deeper_paragraph_and_no_mark")


def entry_with_more_behind_it_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    uses_the_word: Change = (1, ("done_when", 0, "filled", "why"), "No item opens the page as a helper without a badge.")
    cases = []
    for kind, (entry, between, more) in ENTRIES_WITH_MORE_BEHIND_THEM.items():
        whole = f"{entry}{between}{more}"
        sources = {**EXAMPLE_PACK["sources"], "PLAN-badge": f"{KEY}\n\n{whole}\n- Shelf: where the tools lie."}
        defines = {"sentence_id": "W-9", "place": place_of("PLAN-badge", entry, sources), "defines": "Badge"}
        pack = {**EXAMPLE_PACK, "sources": sources, "sentences": [*EXAMPLE_PACK["sentences"], defines]}
        belongs = kind not in BEHIND_THE_ENTRY
        for name, words, findings in (
            ("alone", entry, ["term_cut_short: Badge"] if belongs else []),
            ("whole", whole, [] if belongs else [f"term_defined_by_another_text: Badge: {between.lstrip(chr(10))}{more}"]),
        ):
            explained: Change = (1, ("terms", 1), {"term": "Badge", "place": place_of("PLAN-badge", words, sources)})
            requests = with_changes(example_requests(), [uses_the_word, explained])
            cases.append((f"entry_with_{kind}_{name}", pack, requests, {"WR-2": findings} if findings else {}))
    return cases


def list_with_blank_lines_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    cases = []
    for kind, shape in INTRODUCED_WITH_BLANK_LINES.items():
        whole = shape.format(LIST_IS_COMING, *THREE_THINGS)
        introduces = {"binds_nothing_because": "it introduces the list"}
        ties = [introduces, FOR_THE_PAGE, FOR_THE_PAGE, FOR_THE_DESK, FOR_THE_DESK]
        message = f"{whole}\n\n\n{SAID_BEHIND_THE_LIST}"
        said = [line for line in whole.split("\n") if line] if kind in LISTED_WITH_THEIR_MARKS else [LIST_IS_COMING, *THREE_THINGS]
        pack = heard(f"{message} \n", *zip([*said, SAID_BEHIND_THE_LIST], ties))
        introduced = {"sentence_id": "L1", **introduces}
        of_the_page = [{"sentence_id": name, "built_here": ["AI-1"]} for name in ("L2", "L3")]
        of_the_desk = [{"sentence_id": name, "built_here": ["AI-3"]} for name in ("L4", "L5")]
        for_the_page = [{"sentence_id": name, "built_by_request_ids": ["WR-1"]} for name in ("L2", "L3")]
        for_the_desk = [{"sentence_id": name, "built_by_request_ids": ["WR-2"]} for name in ("L4", "L5")]
        desk = quoted_from(pack, 1, message, introduced, *for_the_page, *of_the_desk)
        entries = whole.partition(LIST_IS_COMING)[2].partition("\n")[2].lstrip("\n")
        cases += [
            (
                f"{kind}_with_blank_lines_{name}",
                pack,
                with_changes(example_requests(), [quoted_from(pack, 0, words, *accounts), desk]),
                findings,
            )
            for name, words, accounts, findings in (
                ("whole", whole, [introduced, *of_the_page, for_the_desk[0]], {}),
                ("without_the_introduction", entries, [*of_the_page, for_the_desk[0]], {"WR-1": ["passage_cut_short: P8"]}),
                (
                    "and_a_paragraph_of_another_part",
                    message,
                    [introduced, *of_the_page, *for_the_desk],
                    {"WR-1": [f"paragraph_of_another_request: P8: {SAID_BEHIND_THE_LIST}"]},
                ),
            )
        ]
    return cases


def namesake_cases() -> list[tuple[str, Record, list[Record], dict[str, list[str]]]]:
    without_a_test_file, desk = with_changes(
        example_requests(), [(0, ("own_tests",), []), (0, ("write_set_candidates",), ["src/member-page.ts", "src/member-store.ts"])]
    )
    without_its_question = with_changes(example_requests(), [(0, ("passages", 2), None)])[0]
    split = "hole_split_without_reason: PU-1 in WR-1, WR-1 (again)"
    unknown_to_each_other = "hole_sharing_without_agreement: WR-1 (again)"
    found = {
        "WR-1": ["hole_no_file_for_own_tests", unknown_to_each_other, split],
        "WR-2": [unknown_to_each_other],
        "WR-1 (again)": ["text_not_carried: question of ANSWER-1", split],
        "workgraph": [
            "request_id_twice: WR-1",
            "journey_not_held_by_the_last: J-1 in WR-2",
            "item_held_2_times: AI-1",
            "item_held_2_times: AI-2",
            "file_changed_side_by_side: src/member-page.ts",
            "file_changed_side_by_side: src/member-store.ts",
        ],
    }
    return [("two_requests_with_one_id_and_a_fault_in_each", EXAMPLE_PACK, [without_a_test_file, desk, without_its_question], found)]


WORD_FORMS = (
    ("Quiet page", "quiet page", True, True),
    ("Quiet page", "quiet pages", True, True),
    ("Quiet page", "the **quiet** page", True, True),
    ("Quiet page", "quiet-page", True, True),
    ("Quiet page", "the quiet_page", True, True),
    ("Quiet page", "the `quiet` page", True, True),
    ("Quiet page", "quiet, page", False, False),
    ("Quiet page", "a page that is quiet", False, False),
    ("T-shirt", "two t-shirts", True, True),
    ("Helper's log", "the helper's logs", True, True),
    ("Helper's log", "the helper’s log", True, True),
    ("Helper’s log", "the helper's log", True, True),
    ("Helpers' log", "the helpers‘ log", True, True),
    ("Helper's log", "the helpers log", False, False),
    ("Check-in", "at check\u2011in", True, True),
    ("Check\u2010in", "at check-in", True, True),
    ("T-shirt", "a t shirt", True, True),
    ("Value", "value", True, True),
    ("Value", "values", True, True),
    ("Age", "page", False, False),
    ("Age", "a", False, False),
    ("Age", "it follows AG-1", False, False),
    ("AGE", "it follows AG-1", False, False),
    ("IDs", "the ID of a member", False, True),
    ("ID", "two ids", True, True),
    ("Step 1", "step 12", False, False),
    ("Step 1234", "step 123", False, False),
    ("Deliveries", "delivery", False, True),
    ("Duties", "duty", False, True),
    ("Boxes", "box", False, True),
    ("Classes", "class", False, True),
    ("Criteria", "criterion", False, True),
    ("Leaf", "leaves", False, True),
    ("Delivery", "deliveries", False, True),
    ("C++", "a file in C++", True, True),
    ("€", "5 €", True, True),
    ("-", "5 - 3", True, True),
    ("_", "the _ between two words", True, True),
    ("Zebra", "no such word", False, False),
)


def word_form_failures() -> list[Record]:
    failures = [
        {"error": "word_form_differs", "case": f"{term} / {said}", "expected": [must, may], "found": found}
        for term, said, must, may in WORD_FORMS
        if (found := [must_be_explained(term, said), may_be_explained(term, said)]) != [must, may]
    ]
    terms, texts = (dict.fromkeys(row[column] for row in WORD_FORMS) for column in (0, 1))
    return failures + [
        {"error": "word_that_must_be_explained_and_may_not", "case": f"{term} / {said}"}
        for term, said in itertools.product(terms, texts)
        if must_be_explained(term, said) and not may_be_explained(term, said)
    ]


NAMES_IN_A_TEXT = (
    ("page", "on the page.", True),
    ("page", "the homepage", False),
    ("rows", "$rows", False),
    ("/me", "club.example/me", True),
    ("/me", "/member", False),
    ("src/import/", "src/import/page.ts", True),
)
TWO_PLACES = (((0, 5), (4, 9), True), ((0, 9), (4, 5), True), ((0, 5), (5, 9), False), ((5, 9), (0, 5), False))


UNITS_OF_THE_TITLES = ("Page", "Page rows")
NAMES_IN_A_TITLE = (
    ("Amendment to Page", ["Page"]),
    ("Amendment to Page.", ["Page"]),
    ("Amendment to Page rows", ["Page rows"]),
    ("Amendment to Page rows and to Page", ["Page rows", "Page"]),
    ("Amendment to Page-old", []),
    ("Amendment to Old-Page", []),
    ("Amendment to Page.2", []),
    ("Amendment to Page_rows", []),
    ("Second amendment to Page", ["Page"]),
    ("2nd Amendment to Page", ["Page"]),
    ("Second\u00a0amendment to Page", ["Page"]),
    ("Ann's amendment to Page", ["Page"]),
    ("# 2. Second **amendment** to Page", ["Page"]),
    ("12) Second amendment to Page", ["Page"]),
    ("Amendments to Page and to Page rows", ["Page", "Page rows"]),
    ("Amendment: Page", ["Page"]),
    ("Amendment 2 (Page)", ["Page"]),
    ("Page amendment", ["Page"]),
    ("Amendment to Page\u2011old", []),
    ("The second amendment to Page", []),
    ("Amendmentary words on Page", []),
    ("Amend Page", []),
    ("Amendment\nPage", []),
    ("Page\namendment", []),
    ("Page \namendment", []),
    ("Amendment to Pages", []),
    ("Amendment to Homepage", []),
)


SENTENCES_OF_A_TEXT = (
    ("One. Two! Three? Four.", ["One.", "Two!", "Three?", "Four."]),
    ("At 5 p.m. on Monday.", ["At 5 p.m. on Monday."]),
    ("\"One.\" Two.", ["\"One.", "Two."]),
    ("“One.” Two.", ["“One.", "Two."]),
    ("'One.' Two.", ["'One.", "Two."]),
    ("(One.) Two.", ["(One.", "Two."]),
    ("One\ntwo", ["One\ntwo"]),
    ("One\n- two\n  1) three", ["One", "- two", "  1) three"]),
    ("One\n12) two", ["One", "12) two"]),
    ("One\n# two", ["One", "# two"]),
)
NAMES_IN_MARKS = (
    ("the \"Blue list\" and the `red list`", {"Blue list", "red list"}),
    ("the “Blue list” and the ‘red list’", {"Blue list", "red list"}),
    ("the 'Blue list'.", {"Blue list"}),
    ("the members' list and the guests' list", set()),
    ("the 'red list' and the members' list", {"red list"}),
    ("the ‘red list’ and the members’ list", {"red list"}),
    ("the 'member's own' list and the 'red list'", {"member's own", "red list"}),
    ("the ‘member’s own’ list and the ‘red list’", {"member’s own", "red list"}),
    ("5\" wide\nand 6\" high", set()),
    ("open 'til nine,\nas the members' list says", set()),
    ("open ‘til nine,\nas the members’ list says", set()),
    ("'Tis the member's row.", set()),
    ("‘Tis the member’s row.", set()),
    ("open ‘til nine, as the ‘red list’ says", {"red list"}),
    ("“ opens a quote\nand ” closes it", set()),
)
NAMES_OF_A_CARD_IN_A_TEXT = (
    ("Blank", "the row says Blank", True),
    ("Blank", "Blank shows it", False),
    ("Blank", "Blank.tsx shows it", True),
    ("Blank", "(Blank lines show it)", False),
    ("Blank", "Two things:\n  1) Blank lines show it", False),
    ("#desk", "#desk shows it", True),
    (".env", ".env shows it", True),
    ("B2", "B2 shows it", True),
    ("Blank_row", "Blank_row shows it", True),
    ("Let's", "Let's show it", False),
    ("Pick-up", "Pick-up lines show it", False),
    ("Pick-up", "Pick\u2011up lines show it", False),
    ("Pick-me-up", "Pick-me-up lines show it", False),
    ("Other phone", "the row says Other\nphone", True),
    ("Member's own", "the row says ‘member’s own’", True),
)
WORDS_OF_THE_PLAN = (
    ("The row says Don't ask.", "Don't ask", True),
    ("The row says Don’t ask.", "Don’t ask", True),
    ("The row says Don’t\nask.", "Don't ask", True),
    ("The row says Don't ask.", "Don’t\nask", True),
    ("The row says Do ask.", "Don't ask", False),
)


def name_and_place_failures() -> list[Record]:
    def place(start: int, end: int) -> Record:
        return {"source_ref": "MSG-1", "start_offset": start, "end_offset": end}

    def named_in(title: str) -> list[str]:
        units = [{"plan_unit_id": name, "section": place(0, 1)} for name in UNITS_OF_THE_TITLES]
        return [name for name, _ in titled_amendments({"sources": {"PLAN-1": title}, "user_sources": [], "plan_units": units, "decisions": []})]

    def sentences_in(text: str) -> list[str]:
        sources = {"MSG-1": text}
        return [text_at(part["place"], sources) for part in numbered_sentences("S", {**place(0, len(text)), "text_sha256": ""}, sources)]

    def is_the_cards(name: str, words: str) -> bool:
        card, texts = {**place(0, len(name) + 2), "source_ref": "CARDS"}, {"CARDS": f'"{name}"'}
        pack = {"sources": texts, "sentences": [], "context_records": [{"place": card}], "plan_units": [], "project_files": {}}
        return bool(names_from_a_card({"objective": words, "carried": {"check_looks_for": [], "agreements": []}}, pack))

    def says(text: str, words: str) -> bool:
        return stands_in_the_plan(words, {"sources": {"MSG-1": text}, "sentences": [], "context_records": [], "plan_units": []})

    rows = [(f"{name} in {said}", expected, stands_in(said, name)) for name, said, expected in NAMES_IN_A_TEXT]
    rows += [(text, expected, sentences_in(text)) for text, expected in SENTENCES_OF_A_TEXT]
    rows += [(text, expected, quoted_names([text])) for text, expected in NAMES_IN_MARKS]
    rows += [(f"{name} of a card in: {words}", expected, is_the_cards(name, words)) for name, words, expected in NAMES_OF_A_CARD_IN_A_TEXT]
    rows += [(f"{words} in: {text}", expected, says(text, words)) for text, words, expected in WORDS_OF_THE_PLAN]
    rows += [(f"{one} and {other}", expected, overlaps(place(*one), place(*other))) for one, other, expected in TWO_PLACES]
    rows += [(title, expected, named_in(title)) for title, expected in NAMES_IN_A_TITLE]
    return [{"error": "name_or_place_differs", "case": case, "expected": expected, "found": found} for case, expected, found in rows if found != expected]


PRINTED_IN_FULL = ("read_set", "write_set_candidates", "feature_folder", "unit_stage_card")
PRINTED_OF_AN_ENTRY = {
    "passages": ("context_because", "binds_nothing_because"),
    "decisions": ("context_because", "binds_nothing_because"),
    "input_meanings": ("way_in", "input", "empty", "missing", "repeated", "why"),
    "must_call": ("name", "file", "handles", "why"),
    "agreements": ("value", "why"),
    "new_files": ("folder", "why"),
    "own_tests": ("path", "why"),
    "done_when": ("expected_result", "why"),
    "not_built_here": ("because",),
    "unit_splits": ("because",),
}
WORDS_OF_THE_FORM = ("kind", "mode")
EVERY_ENTRY_FILLED: list[Change] = [
    (1, ("passages", 1, "sentences", 1), {"sentence_id": "PU-2.2", "context_because": "The page says so."}),
    (1, ("decisions", 0, "sentences"), [{"sentence_id": "PU-3.1", "context_because": "The page keeps it."}]),
    (1, ("decisions", 1, "sentences"), [{"sentence_id": "PU-3.2", "binds_nothing_because": TITLE}]),
    new_files(1, "src/import/", "src/import/page.ts"),
    (1, ("own_tests", 0, "filled"), CHOSEN_BY_THE_WRITER),
    (1, ("unit_splits", 0), {"plan_unit_id": "PU-2", "request_ids": ["WR-2", "WR-3"], "because": "It looked large."}),
]


def places_of_texts(value: Any, path: tuple[Any, ...] = ()) -> list[tuple[Any, ...]]:
    if isinstance(value, str):
        return [path]
    parts = value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else []
    return [found for key, part in parts for found in places_of_texts(part, (*path, key))]


def is_printed(path: tuple[Any, ...]) -> bool:
    if path[0] == "carried":
        return path[-1] in PRINTED_OF_AN_ENTRY.get(path[1], ())
    return path[0] in PRINTED_IN_FULL and path[-1] not in WORDS_OF_THE_FORM


def every_text_failures() -> list[Record]:
    failures = []
    words = 'a second box labelled "Other phone"'
    requests = with_changes(example_requests(), EVERY_ENTRY_FILLED)
    for index, request in enumerate(requests):
        for path in places_of_texts(request):
            named = with_changes(requests, [(index, path, words)])[index]
            expected = [] if path[-1] in WORDS_OF_THE_FORM else ["Other phone"], is_printed(path)
            found = names_from_a_card(named, EXAMPLE_PACK), words in packet_text(named, EXAMPLE_PACK)
            if found != expected:
                failures.append({"error": "name_of_a_card_or_printed_words_differ", "case": f"WR-{index + 1}: {path}", "expected": expected, "found": found})
    page = packet_text(with_changes(example_requests(), shape_keeps("AI-3"))[0], EXAMPLE_PACK)
    return failures + [{"error": "item_not_printed", "case": ref} for ref, item in EXAMPLE_PACK["acceptance_items"].items() if item not in page]


def example_failures() -> list[Record]:
    failures = [*word_form_failures(), *name_and_place_failures(), *every_text_failures()]
    clean = request_carry_check(EXAMPLE_PACK, example_requests())
    if clean:
        failures.append({"error": "valid_example_refused", "findings": clean})
    cases = [(case_id, EXAMPLE_PACK, with_changes(example_requests(), changes), expected) for case_id, changes, expected in BROKEN_COPIES]
    cases += [(case_id, EXAMPLE_PACK, with_changes(example_requests(), changes), {}) for case_id, changes in SOUND_COPIES]
    cases += [
        (case_id, changed_plan(plan_changes), with_changes(example_requests(), changes), expected)
        for case_id, plan_changes, changes, expected in CHANGED_PLANS
    ]
    cases += [*rule_unit_cases(), *split_cases(), *one_request_cases(), *second_version_cases(), *list_with_blank_lines_cases(), *message_in_pieces_cases(), *interview_cases(), *decisions_in_a_list_cases()]
    cases += [*message_with_two_wishes_cases(), *answers_without_a_word_cases(), *one_word_in_two_spellings_cases(), *label_that_a_check_looks_for_cases(), *answers_in_one_message_cases(), *question_inside_a_message_cases(), *entry_with_more_behind_it_cases()]
    cases += [*namesake_cases(), *message_that_nobody_carries_cases(), *longest_packet_cases()]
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
