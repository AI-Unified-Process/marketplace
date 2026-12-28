#!/usr/bin/env python3
#
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Validate AI Unified Process use case specification documents.

Checks UC-*.md files against the normative format described in
references/format-spec.md, the source of truth for the structural grammar,
accepted alternative forms and extensions, and skill content rules:

- ERROR  = the document violates the structural grammar.
- WARN   = the document is structurally readable, but violates the skill
           contract or is not in canonical form (nested lists lose their
           structure when parsed).

Exit code 0 when clean, 1 when any ERROR was found (with --strict also
when any WARN was found), 2 on usage errors.

A folder stands for every use case file in it and in its subfolders
(UC-*.md, SUC-*.md, BUC-*.md), so `docs/use_cases` covers a flat project and
one split by module alike, in any shell.

Usage:
    validate_use_case.py [--strict] [--quiet] FILE|FOLDER...
    validate_use_case.py --self-test

Requires Python 3.9+, standard library only.
"""

import argparse
import os
import re
import sys
import tempfile

# ---------------------------------------------------------------------------
# Language definitions from the normative format
# ---------------------------------------------------------------------------

LANGUAGES = {
    "en": {
        "headings": {
            "overview": "## Overview",
            "preconditions": "## Preconditions",
            "main_scenario": "## Main Success Scenario",
            "alternative_flows": "## Alternative Flows",
            "postconditions": "## Postconditions",
            "success": "### Success Postconditions",
            "failure": "### Failure Postconditions",
            "business_rules": "## Business Rules",
        },
        "fields": {
            "id": "**Use Case ID:**",
            "name": "**Use Case Name:**",
            "actor": "**Primary Actor:**",
            "secondary_actors": "**Secondary Actors:**",
            "goal": "**Goal:**",
            "requirements": "**Requirements:**",
            "layers": "**Layers:**",
            "uc_trigger": "**Trigger:**",
            "trigger": "**Trigger:**",
            "flow": "**Flow:**",
        },
        "uc_trigger_aliases": ["**Trigger:**"],
        "trigger_aliases": ["**Trigger:**"],
        "layers_aliases": ["**Layers:**"],
        "mockup_aliases": ["**Mockup:**"],
        "api_aliases": ["**API:**"],
        "risk_aliases": ["**Risk:**"],
    },
    "de": {
        "headings": {
            "overview": "## Übersicht",
            "preconditions": "## Vorbedingungen",
            "main_scenario": "## Hauptablauf",
            "alternative_flows": "## Alternativabläufe",
            "postconditions": "## Nachbedingungen",
            "success": "### Erfolgsfall",
            "failure": "### Fehlerfall",
            "business_rules": "## Geschäftsregeln",
        },
        "fields": {
            "id": "**Use-Case-ID:**",
            "name": "**Use-Case-Name:**",
            "actor": "**Primärer Akteur:**",
            "secondary_actors": "**Sekundäre Akteure:**",
            "goal": "**Ziel:**",
            "requirements": "**Anforderungen:**",
            "layers": "**Schichten:**",
            # distinct from the alternative-flow label "Auslöser"
            "uc_trigger": "**Auslösendes Ereignis:**",
            "trigger": "**Auslöser:**",
            "flow": "**Ablauf:**",
        },
        "uc_trigger_aliases": ["**Auslösendes Ereignis:**", "**Trigger:**"],
        # German documents in the wild often keep the English "Trigger" label
        "trigger_aliases": ["**Auslöser:**", "**Trigger:**"],
        # and the English "Layers" label, which the skills cite
        "layers_aliases": ["**Schichten:**", "**Layers:**"],
        # "Entwurf" is a status value, so the mockup line keeps its label
        "mockup_aliases": ["**Mockup:**"],
        "api_aliases": ["**API:**"],
        "risk_aliases": ["**Risiko:**", "**Risk:**"],
    },
}

TITLE_PREFIX = "# Use Case:"
STATUS_FIELD = "**Status:**"

# English status names and German values, matched
# case-insensitively after stripping non-letter decoration.
STATUS_VALUES = [
    "Draft", "Reviewed", "Approved", "Implemented", "Tested", "Done",
    "Obsolete",
    "Entwurf", "Geprüft", "Genehmigt", "Implementiert", "Getestet",
    "Abgeschlossen", "Obsolet",
]

NUMBERED_ITEM = re.compile(r"(\d+)\.\s+(.*)")
ID_TITLE = re.compile(r"#\s+[SB]?UC-[A-Za-z0-9_-]+\s*:.*")
FLOW_LABEL = re.compile(r"A\d+\s*:\s*(.*)")
# Hyphenated rule ids (BR-USER-050) are valid.
RULE_LABEL = re.compile(r"BR-[A-Za-z0-9_-]+\s*:\s*.*")
RULE_NUMBER = re.compile(r"BR-(\d+)\s*:")
PLACEHOLDER = re.compile(r"_[^_].*_|\*[^*].*\*")
UC_ID_GRAMMAR = re.compile(r"[SB]?UC-[A-Za-z0-9_-]+")

# The entry layers a use case is offered through (optional **Layers:** line);
# the same tokens in every language. Migration and persistence are implied.
LAYER_VALUES = ["UI", "API", "Service"]

# The risk of a use case (optional **Risk:** line): one value, in either
# language, and the reason in parentheses.
RISK_VALUE = re.compile(r"(?:High|Hoch)\b(.*)", re.IGNORECASE)
RISK_REASON = re.compile(r"\s*\(\s*(.*\S)\s*\)\s*\.?")

# The mockups of a use case (optional **Mockup:** line): Markdown links to a
# Figma file, an image, or a Markdown sketch; bare URLs are tolerated.
MOCKUP_LINK = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?[^)]*\)")
BARE_URL = re.compile(r"https?://[^\s,)>]+")
# The API operations of a use case (optional **API:** line) are links of the
# same form whose fragment names the operation: an OpenAPI operationId, or an
# AsyncAPI channel or operation, e.g. ../api/booking.yaml#createBooking.

STEP_REFERENCE = re.compile(r"\((?:step|schritt)\s*\d", re.IGNORECASE)
FLOW_TERMINATION = re.compile(
    r"continues at step \d+|use case ends"
    r"|wird bei schritt \d+ fortgesetzt|use case endet",
    re.IGNORECASE,
)

# Implementation-level terms banned from scenario and flow steps by the
# use-case-spec skill ("Step writing guidelines").
TECHNICAL_TERMS = [
    (re.compile(r"\bSMTP\b", re.IGNORECASE), "SMTP"),
    (re.compile(r"\bemail server\b", re.IGNORECASE), "email server"),
    (re.compile(r"\bJWT\b", re.IGNORECASE), "JWT"),
    (re.compile(r"\bbcrypt\b", re.IGNORECASE), "bcrypt"),
    (re.compile(r"\bhash(?:es|ed|ing)?\b", re.IGNORECASE), "hash"),
    (re.compile(r"\bsalt(?:ed)?\b", re.IGNORECASE), "salt"),
    (re.compile(r"\btokens?\b", re.IGNORECASE), "token"),
    (re.compile(r"\bSHA-?\d*\b"), "SHA"),
    (re.compile(r"\bSQL\b"), "SQL"),
    (re.compile(r"\bSELECT\b"), "SELECT"),
    (re.compile(r"\bINSERT\b"), "INSERT"),
]

ERROR = "ERROR"
WARN = "WARN"


class Problem:
    def __init__(self, line, severity, code, message):
        self.line = line
        self.severity = severity
        self.code = code
        self.message = message


class Document:
    """The structured content collected while validating (for warn checks)."""

    def __init__(self):
        self.language = "en"
        self.overview = {}
        self.overview_seen = False
        self.sections_seen = set()
        self.preconditions = []
        self.main_scenario = []
        self.main_scenario_numbers = []
        self.main_scenario_placeholder = False
        self.flows = []  # dicts: heading, line, trigger, steps
        self.flows_placeholder = False
        self.success_post = []
        self.success_placeholder = False
        self.failure_post = []
        self.failure_placeholder = False
        self.rules = []  # dicts: heading, line
        self.problems = []

    def add(self, line, severity, code, message):
        self.problems.append(Problem(line, severity, code, message))


# ---------------------------------------------------------------------------
# Low-level helpers for the structural grammar and accepted tolerances
# ---------------------------------------------------------------------------

def detect_language(lines):
    scores = {"en": 0, "de": 0}
    for raw in lines:
        line = raw.strip()
        for key, lang in LANGUAGES.items():
            if line in lang["headings"].values():
                scores[key] += 1
                continue
            markers = list(lang["fields"].values())
            if any(line.startswith(field) for field in markers):
                scores[key] += 1
    return "de" if scores["de"] > scores["en"] else "en"


def parse_status(value):
    """Parse a status, ignoring decoration before/after the value."""
    start, end = 0, len(value)
    while start < end and not value[start].isalpha():
        start += 1
    while end > start and not value[end - 1].isalpha():
        end -= 1
    candidate = value[start:end]
    for status in STATUS_VALUES:
        if candidate.lower().startswith(status.lower()):
            if len(candidate) == len(status) or not candidate[len(status)].isalpha():
                return status
    return None


def skip_blank(lines, index):
    while index < len(lines) and not lines[index].strip():
        index += 1
    return index


def is_continuation(line):
    if not line.strip() or line.startswith("#") or line.startswith("**") \
            or line.startswith("- "):
        return False
    return not NUMBERED_ITEM.fullmatch(line.strip()) or line.startswith(" ")


def join_continuation(doc, lines, index, parts):
    """Joins wrapped lines into the current item; a joined line that itself
    looks like a nested list item loses its list structure (WARN)."""
    while index < len(lines) and is_continuation(lines[index]):
        stripped = lines[index].strip()
        if stripped.startswith(("- ", "* ")) or NUMBERED_ITEM.fullmatch(stripped):
            doc.add(index + 1, WARN, "SUBBULLET_FLATTENED",
                    "nested list item loses its list structure when joined "
                    "into the parent item: " + stripped)
        parts.append(stripped)
        index += 1
    return index


def is_placeholder_start(line):
    return line.strip().startswith(("_", "*"))


def read_placeholder(doc, lines, index, placeholders):
    parts = [lines[index].strip()]
    nxt = join_continuation(doc, lines, index + 1, parts)
    text = " ".join(parts)
    if PLACEHOLDER.fullmatch(text):
        placeholders.append((index + 1, text))
    else:
        doc.add(index + 1, ERROR, "UNEXPECTED_CONTENT", text)
    return nxt


def flush_placeholders(doc, placeholders, section_empty):
    """An italic paragraph standing in for an empty section is data; next to
    real content it is unexpected."""
    for line, text in placeholders:
        if not section_empty:
            doc.add(line, ERROR, "UNEXPECTED_CONTENT", text)
    return bool(placeholders) and section_empty


# ---------------------------------------------------------------------------
# Section parsers
# ---------------------------------------------------------------------------

def parse_title(doc, lines):
    index = skip_blank(lines, 0)
    if index < len(lines) and (lines[index].startswith(TITLE_PREFIX)
                               or ID_TITLE.fullmatch(lines[index])):
        return index + 1
    found = lines[index] if index < len(lines) else ""
    doc.add(index + 1, ERROR, "TITLE_MISSING",
            "expected '# Use Case: <name>' (or '# UC-XXX: <name>') as the "
            "first line, found: " + (found or "<end of file>"))
    return index


def parse_overview(doc, lines, index):
    lang = LANGUAGES[doc.language]
    fields = lang["fields"]
    overview = doc.overview
    while index < len(lines) and not lines[index].startswith("## "):
        line = lines[index]
        if not line.strip():
            index += 1
        elif line.startswith(fields["id"]):
            overview["id"] = line[len(fields["id"]):].strip()
            index += 1
        elif line.startswith(fields["name"]):
            overview["name"] = line[len(fields["name"]):].strip()
            index += 1
        elif line.startswith(fields["actor"]):
            overview["actor"] = line[len(fields["actor"]):].strip()
            index += 1
        elif line.startswith(fields["secondary_actors"]):
            overview["secondary_actors"] = \
                line[len(fields["secondary_actors"]):].strip()
            index += 1
        elif line.startswith(fields["goal"]):
            parts = [line[len(fields["goal"]):].strip()]
            index = join_continuation(doc, lines, index + 1, parts)
            overview["goal"] = " ".join(parts)
        elif line.startswith(STATUS_FIELD):
            parts = [line[len(STATUS_FIELD):].strip()]
            status_line = index + 1
            index = join_continuation(doc, lines, index + 1, parts)
            overview["status"] = " ".join(parts)
            overview["status_line"] = status_line
        elif line.startswith(fields["requirements"]):
            overview["requirements"] = \
                line[len(fields["requirements"]):].strip()
            index += 1
        elif any(line.startswith(a) for a in lang["layers_aliases"]):
            alias = next(a for a in lang["layers_aliases"]
                         if line.startswith(a))
            overview["layers"] = line[len(alias):].strip()
            overview["layers_line"] = index + 1
            index += 1
        elif any(line.startswith(a) for a in lang["mockup_aliases"]):
            alias = next(a for a in lang["mockup_aliases"]
                         if line.startswith(a))
            overview["mockup"] = line[len(alias):].strip()
            overview["mockup_line"] = index + 1
            index += 1
        elif any(line.startswith(a) for a in lang["api_aliases"]):
            alias = next(a for a in lang["api_aliases"]
                         if line.startswith(a))
            overview["api"] = line[len(alias):].strip()
            overview["api_line"] = index + 1
            index += 1
        elif any(line.startswith(a) for a in lang["risk_aliases"]):
            alias = next(a for a in lang["risk_aliases"]
                         if line.startswith(a))
            overview["risk"] = line[len(alias):].strip()
            overview["risk_line"] = index + 1
            index += 1
        elif any(line.startswith(a) for a in lang["uc_trigger_aliases"]):
            alias = next(a for a in lang["uc_trigger_aliases"]
                         if line.startswith(a))
            parts = [line[len(alias):].strip()]
            overview["trigger_line"] = index + 1
            index = join_continuation(doc, lines, index + 1, parts)
            overview["trigger"] = " ".join(parts)
        else:
            # Unknown overview lines are accepted extensions.
            index += 1
    for key in ("id", "name", "actor", "goal", "status"):
        if key not in overview:
            label = STATUS_FIELD if key == "status" else fields[key]
            doc.add(0, ERROR, "FIELD_MISSING",
                    "mandatory overview field missing: " + label)
    return index


def parse_items(doc, lines, index, items):
    """A bullet list ('- '); returns (index, placeholder_present)."""
    placeholders = []
    while index < len(lines) and not lines[index].startswith("#"):
        line = lines[index]
        if not line.strip():
            index += 1
        elif line.startswith("- "):
            parts = [line[2:].strip()]
            index = join_continuation(doc, lines, index + 1, parts)
            items.append(" ".join(parts))
        elif is_placeholder_start(line):
            index = read_placeholder(doc, lines, index, placeholders)
        else:
            doc.add(index + 1, ERROR, "UNEXPECTED_CONTENT", line.strip())
            index += 1
    return index, flush_placeholders(doc, placeholders, not items)


def parse_numbered_items(doc, lines, index, items, numbers):
    placeholders = []
    while index < len(lines) and not lines[index].startswith("#"):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        match = NUMBERED_ITEM.fullmatch(line.strip())
        if match and not line.startswith(" "):
            numbers.append(int(match.group(1)))
            item_line = index + 1
            parts = [match.group(2).strip()]
            index = join_continuation(doc, lines, index + 1, parts)
            items.append((item_line, " ".join(parts)))
        elif is_placeholder_start(line):
            index = read_placeholder(doc, lines, index, placeholders)
        else:
            doc.add(index + 1, ERROR, "UNEXPECTED_CONTENT", line.strip())
            index += 1
    return index, flush_placeholders(doc, placeholders, not items)


def is_note_start(doc, line):
    lang = LANGUAGES[doc.language]
    stripped = line.strip()
    if stripped == lang["fields"]["flow"] \
            or any(stripped.startswith(a) for a in lang["trigger_aliases"]):
        return False
    return stripped.startswith(("**", "_", "*", ">"))


def read_flow_notes(doc, lines, index):
    index = skip_blank(lines, index)
    while index < len(lines) and not lines[index].startswith("#") \
            and is_note_start(doc, lines[index]) \
            and not NUMBERED_ITEM.fullmatch(lines[index].strip()):
        if lines[index].startswith(">"):
            while index < len(lines) and lines[index].startswith(">"):
                index += 1
        else:
            parts = [lines[index].strip()]
            index = join_continuation(doc, lines, index + 1, parts)
        index = skip_blank(lines, index)
    return index


def parse_flow(doc, lines, index):
    lang = LANGUAGES[doc.language]
    line = lines[index]
    if not line.strip():
        return index + 1
    if not line.startswith("### "):
        doc.add(index + 1, ERROR, "UNEXPECTED_CONTENT", line.strip())
        return index + 1
    heading_line = index + 1
    heading = line[4:].strip()
    index = read_flow_notes(doc, lines, index + 1)

    trigger = None
    if index < len(lines):
        alias = next((a for a in lang["trigger_aliases"]
                      if lines[index].startswith(a)), None)
        if alias:
            parts = [lines[index][len(alias):].strip()]
            index = join_continuation(doc, lines, index + 1, parts)
            trigger = " ".join(parts)
    index = read_flow_notes(doc, lines, index)
    flow_field_seen = False
    if index < len(lines) and lines[index].strip() == lang["fields"]["flow"]:
        flow_field_seen = True
        index += 1

    steps = []
    while index < len(lines) and not lines[index].startswith("#"):
        body = lines[index]
        if not body.strip():
            index += 1
            continue
        match = NUMBERED_ITEM.fullmatch(body.strip())
        if match and not body.startswith(" "):
            step_line = index + 1
            parts = [match.group(2).strip()]
            index = join_continuation(doc, lines, index + 1, parts)
            steps.append((step_line, " ".join(parts)))
        elif is_note_start(doc, body):
            index = read_flow_notes(doc, lines, index)
        else:
            doc.add(index + 1, ERROR, "UNEXPECTED_CONTENT", body.strip())
            index += 1

    if trigger is None or not flow_field_seen or not steps:
        missing = [name for present, name in [
            (trigger is not None, "trigger line (" + lang["fields"]["trigger"] + ")"),
            (flow_field_seen, "flow field line (" + lang["fields"]["flow"] + ")"),
            (bool(steps), "numbered steps"),
        ] if not present]
        doc.add(heading_line, ERROR, "FLOW_INCOMPLETE",
                "alternative flow '" + heading + "' is missing: "
                + ", ".join(missing))
    else:
        doc.flows.append({"heading": heading, "line": heading_line,
                          "trigger": trigger, "steps": steps})
    return index


def parse_alternative_flows(doc, lines, index):
    placeholders = []
    while index < len(lines) and not lines[index].startswith("## "):
        line = lines[index]
        if line.strip() and is_placeholder_start(line):
            index = read_placeholder(doc, lines, index, placeholders)
        else:
            index = parse_flow(doc, lines, index)
    doc.flows_placeholder = flush_placeholders(doc, placeholders,
                                               not doc.flows)
    return index


def parse_postconditions(doc, lines, index):
    lang = LANGUAGES[doc.language]
    placeholders = []
    while index < len(lines) and not lines[index].startswith("## "):
        line = lines[index]
        if not line.strip():
            index += 1
        elif line.strip() == lang["headings"]["success"]:
            doc.sections_seen.add("success")
            index, doc.success_placeholder = \
                parse_items(doc, lines, index + 1, doc.success_post)
        elif line.strip() == lang["headings"]["failure"]:
            doc.sections_seen.add("failure")
            index, doc.failure_placeholder = \
                parse_items(doc, lines, index + 1, doc.failure_post)
        elif is_placeholder_start(line):
            index = read_placeholder(doc, lines, index, placeholders)
        else:
            doc.add(index + 1, ERROR, "UNEXPECTED_CONTENT", line.strip())
            index += 1
    flush_placeholders(doc, placeholders,
                       not doc.success_post and not doc.failure_post)
    return index


def parse_rule(doc, lines, index):
    line = lines[index]
    if not line.strip():
        return index + 1
    if not line.startswith("### "):
        doc.add(index + 1, ERROR, "UNEXPECTED_CONTENT", line.strip())
        return index + 1
    doc.rules.append({"heading": line[4:].strip(), "line": index + 1})
    index += 1
    while index < len(lines) and not lines[index].startswith("### ") \
            and not lines[index].startswith("## "):
        index += 1
    return index


def parse_business_rules(doc, lines, index):
    placeholders = []
    while index < len(lines) and not lines[index].startswith("## "):
        line = lines[index]
        if line.strip() and is_placeholder_start(line):
            index = read_placeholder(doc, lines, index, placeholders)
        else:
            index = parse_rule(doc, lines, index)
    flush_placeholders(doc, placeholders, not doc.rules)
    return index


def parse_extra_section(lines, index):
    """Skip an accepted extra section without validating its content."""
    index += 1
    while index < len(lines) and not lines[index].startswith("## "):
        index += 1
    return index


# ---------------------------------------------------------------------------
# Document validation
# ---------------------------------------------------------------------------

def parse_document(text):
    doc = Document()
    # A byte order mark before the title is no content
    lines = [line.rstrip() for line in text.lstrip("\ufeff").splitlines()]
    doc.language = detect_language(lines)
    lang = LANGUAGES[doc.language]
    headings = lang["headings"]
    index = parse_title(doc, lines)
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
        elif line == headings["overview"]:
            doc.overview_seen = True
            doc.sections_seen.add("overview")
            index = parse_overview(doc, lines, index + 1)
        elif line == headings["preconditions"]:
            doc.sections_seen.add("preconditions")
            index, _ = parse_items(doc, lines, index + 1, doc.preconditions)
        elif line == headings["main_scenario"]:
            doc.sections_seen.add("main_scenario")
            index, doc.main_scenario_placeholder = parse_numbered_items(
                doc, lines, index + 1, doc.main_scenario,
                doc.main_scenario_numbers)
        elif line == headings["alternative_flows"]:
            doc.sections_seen.add("alternative_flows")
            index = parse_alternative_flows(doc, lines, index + 1)
        elif line == headings["postconditions"]:
            doc.sections_seen.add("postconditions")
            index = parse_postconditions(doc, lines, index + 1)
        elif line == headings["business_rules"]:
            doc.sections_seen.add("business_rules")
            index = parse_business_rules(doc, lines, index + 1)
        elif line.startswith("#"):
            index = parse_extra_section(lines, index)
        else:
            doc.add(index + 1, ERROR, "UNEXPECTED_CONTENT", line.strip())
            index += 1

    if not doc.overview_seen:
        doc.add(0, ERROR, "OVERVIEW_MISSING",
                "section missing: " + headings["overview"])
    status = doc.overview.get("status")
    if doc.overview_seen and status is not None and parse_status(status) is None:
        doc.add(doc.overview.get("status_line", 0), ERROR, "STATUS_INVALID",
                "not a recognizable status value: " + status)
    return doc


def risk_reason(value):
    """The reason of a **Risk:** line value: '' when High has none, None
    when the value is not High."""
    match = RISK_VALUE.fullmatch(value.strip())
    if not match:
        return None
    reason = RISK_REASON.fullmatch(match.group(1))
    return reason.group(1) if reason else ""


def mockup_targets(value):
    """The link targets of a **Mockup:** line value, in order."""
    targets = MOCKUP_LINK.findall(value)
    if not targets:
        targets = BARE_URL.findall(value)
    return targets


def api_targets(value):
    """The link targets of an **API:** line value, in order."""
    return mockup_targets(value)


def check_contract(doc, path):
    """Check skill content rules and canonical form after parsing (WARN)."""
    lang = LANGUAGES[doc.language]
    headings = lang["headings"]

    for key in ("preconditions", "main_scenario", "alternative_flows",
                "postconditions", "business_rules"):
        if key not in doc.sections_seen:
            doc.add(0, WARN, "SECTION_MISSING",
                    "template section missing: " + headings[key])
    if "postconditions" in doc.sections_seen:
        for key in ("success", "failure"):
            if key not in doc.sections_seen:
                doc.add(0, WARN, "SECTION_MISSING",
                        "postconditions subsection missing: " + headings[key])

    uc_id = doc.overview.get("id")
    if uc_id and not UC_ID_GRAMMAR.fullmatch(uc_id):
        doc.add(0, WARN, "ID_GRAMMAR",
                "use case id does not match [SB]?UC-[A-Za-z0-9_-]+: " + uc_id)
    basename = os.path.basename(path)
    if uc_id and re.match(r"[SB]?UC", basename) \
            and not basename.startswith(uc_id):
        doc.add(0, WARN, "ID_FILENAME_MISMATCH",
                "filename does not start with the use case id " + uc_id)

    # The use case trigger is optional (older documents have none), but when
    # present it must name the starting event, not restate a precondition.
    trigger = doc.overview.get("trigger")
    if trigger is not None:
        trigger_line = doc.overview.get("trigger_line", 0)
        if not trigger.strip():
            doc.add(trigger_line, WARN, "UC_TRIGGER_EMPTY",
                    "the use case trigger line names no event")
        elif STEP_REFERENCE.search(trigger):
            doc.add(trigger_line, WARN, "UC_TRIGGER_STEP_REF",
                    "the use case trigger references a step; '(step N)' "
                    "belongs to alternative-flow triggers only")
        normalized = trigger.strip().rstrip(".").lower()
        for condition in doc.preconditions:
            if condition.strip().rstrip(".").lower() == normalized:
                doc.add(trigger_line, WARN, "UC_TRIGGER_IS_PRECONDITION",
                        "the use case trigger repeats a precondition; a "
                        "trigger is the event that starts the use case, a "
                        "precondition is what is already true: " + trigger)

    # The layers line is optional (absent: every entry layer the project has),
    # but when present it names entry layers only, never a technology.
    layers = doc.overview.get("layers")
    if layers is not None and layers.startswith("[") \
            and layers.endswith("]"):
        doc.add(doc.overview.get("layers_line", 0), WARN, "LAYERS_INVALID",
                "the layers line still holds the template placeholder; name "
                "the entry layers (" + ", ".join(LAYER_VALUES) + ") or omit "
                "the line when every entry layer of the project offers the "
                "use case")
    elif layers is not None:
        layers_line = doc.overview.get("layers_line", 0)
        # Tolerate `UI` in backticks and a trailing period, as for ids.
        tokens = [v.strip().strip("`").strip()
                  for v in layers.strip().rstrip(".").split(",")]
        values, seen, duplicates = [], set(), []
        for v in tokens:
            if not v:
                continue
            if v.lower() in seen:
                duplicates.append(v)
                continue
            seen.add(v.lower())
            values.append(v)
        if duplicates:
            doc.add(layers_line, WARN, "LAYERS_DUPLICATE",
                    "the layers line names a layer twice: "
                    + ", ".join(duplicates))
        known = {v.lower(): v for v in LAYER_VALUES}
        unknown = [v for v in values if v.lower() not in known]
        if not values:
            doc.add(layers_line, WARN, "LAYERS_EMPTY",
                    "the layers line names no layer; omit it when the use "
                    "case uses every entry layer of the project")
        elif unknown:
            doc.add(layers_line, WARN, "LAYERS_INVALID",
                    "unknown layer " + ", ".join(unknown) + "; the layers "
                    "line lists entry layers only: " + ", ".join(LAYER_VALUES))
        elif "service" in [v.lower() for v in values] and len(values) > 1:
            doc.add(layers_line, WARN, "LAYERS_INVALID",
                    "Service means no actor reaches the use case through a "
                    "UI or an API; it is not combined with them: " + layers)

    # The mockup line is optional; when present it links at least one mockup.
    mockup = doc.overview.get("mockup")
    if mockup is not None:
        mockup_line = doc.overview.get("mockup_line", 0)
        if mockup.startswith("[") and mockup.endswith("]") \
                and "](" not in mockup:
            doc.add(mockup_line, WARN, "MOCKUP_NO_LINK",
                    "the mockup line still holds the template placeholder; "
                    "link the mockups or omit the line")
        elif not mockup_targets(mockup):
            doc.add(mockup_line, WARN, "MOCKUP_NO_LINK",
                    "the mockup line links no mockup; write each as a "
                    "Markdown link, e.g. [List view](../mockups/list.png), "
                    "or omit the line")

    # The API line is optional; when present each link names an operation.
    api = doc.overview.get("api")
    if api is not None:
        api_line = doc.overview.get("api_line", 0)
        targets = api_targets(api)
        if api.startswith("[") and api.endswith("]") and "](" not in api:
            doc.add(api_line, WARN, "API_NO_LINK",
                    "the API line still holds the template placeholder; "
                    "link the operations or omit the line")
        elif not targets:
            doc.add(api_line, WARN, "API_NO_LINK",
                    "the API line links no operation; write each as a "
                    "Markdown link to the contract with the operation as "
                    "fragment, e.g. [createBooking](../api/booking.yaml"
                    "#createBooking), or omit the line")
        else:
            for target in targets:
                if "#" not in target or not target.split("#", 1)[1]:
                    doc.add(api_line, WARN, "API_NO_LINK",
                            "the API link " + target + " names no "
                            "operation; add the operationId or the AsyncAPI "
                            "channel as fragment, e.g. booking.yaml"
                            "#createBooking")

    # The risk line is optional; when present it is High with a reason.
    risk = doc.overview.get("risk")
    if risk is not None:
        risk_line = doc.overview.get("risk_line", 0)
        reason = risk_reason(risk)
        if risk.startswith("[") and risk.endswith("]"):
            doc.add(risk_line, WARN, "RISK_INVALID",
                    "the risk line still holds the template placeholder; "
                    "write High with a reason or omit the line")
        elif reason is None:
            doc.add(risk_line, WARN, "RISK_INVALID",
                    "unknown risk '" + risk + "'; the only value is High "
                    "(Hoch), and a use case without a high risk has no line")
        elif not reason:
            doc.add(risk_line, WARN, "RISK_NO_REASON",
                    "the risk line gives no reason; add it in parentheses on "
                    "the same line, e.g. High (a wrong amount is paid out)")

    if not doc.main_scenario and not doc.main_scenario_placeholder \
            and "main_scenario" in doc.sections_seen:
        doc.add(0, WARN, "MAIN_SCENARIO_EMPTY",
                "the main success scenario has no steps")
    if doc.main_scenario_numbers != list(
            range(1, len(doc.main_scenario_numbers) + 1)):
        doc.add(0, WARN, "NUMBERING",
                "main scenario step numbers are not 1..n without gaps")

    if not doc.flows and not doc.flows_placeholder \
            and "alternative_flows" in doc.sections_seen:
        doc.add(0, WARN, "NO_ALTERNATIVE_FLOWS",
                "no alternative flow is defined; analyze every main-scenario "
                "step for alternative or exception conditions, and when "
                "there really is none, state it with an italic placeholder "
                "such as '_None — no step can fail or branch._' instead of "
                "inventing a flow")
    for flow in doc.flows:
        if not STEP_REFERENCE.search(flow["trigger"]):
            doc.add(flow["line"], WARN, "TRIGGER_STEP_REF",
                    "trigger of '" + flow["heading"] + "' does not reference "
                    "a main-scenario step as '(step N)'")
        if flow["steps"] and not FLOW_TERMINATION.search(flow["steps"][-1][1]):
            doc.add(flow["line"], WARN, "FLOW_TERMINATION",
                    "'" + flow["heading"] + "' does not end with 'Use case "
                    "continues at step N.' or 'Use case ends.'")

    if "success" in doc.sections_seen and not doc.success_post \
            and not doc.success_placeholder:
        doc.add(0, WARN, "POSTCONDITIONS_EMPTY",
                "success postconditions are empty")
    if "failure" in doc.sections_seen and not doc.failure_post \
            and not doc.failure_placeholder:
        doc.add(0, WARN, "POSTCONDITIONS_EMPTY",
                "failure postconditions are empty")

    for rule in doc.rules:
        if not RULE_LABEL.fullmatch(rule["heading"]):
            doc.add(rule["line"], WARN, "RULE_LABEL_MISSING",
                    "business rule heading has no BR-XXX label: "
                    + rule["heading"])
    # Rule ids are scoped to their use case: every document numbers its rules
    # from BR-001 without gaps. Check only when every label is numeric,
    # skipping the numbering check for hyphenated ids (BR-USER-050).
    numbers = [RULE_NUMBER.match(rule["heading"]) for rule in doc.rules]
    if numbers and all(numbers):
        values = [int(match.group(1)) for match in numbers]
        if values != list(range(1, len(values) + 1)):
            doc.add(doc.rules[0]["line"], WARN, "RULE_NUMBERING",
                    "business rule ids are not BR-001..BR-%03d without gaps "
                    % len(values) +
                    "(ids restart per document)")

    steps = doc.main_scenario + [s for f in doc.flows for s in f["steps"]]
    for step_line, step in steps:
        for pattern, term in TECHNICAL_TERMS:
            if pattern.search(step):
                doc.add(step_line, WARN, "TECHNICAL_TERM",
                        "implementation-level term '" + term + "' in step: "
                        + step)


def validate_file(path):
    # utf-8-sig drops the byte order mark some editors write
    try:
        with open(path, encoding="utf-8-sig") as handle:
            text = handle.read()
    except UnicodeDecodeError as exc:
        # a file the caller reports as unreadable, not a traceback
        raise OSError("not UTF-8 (byte %d); save the file as UTF-8"
                      % exc.start)
    doc = parse_document(text)
    check_contract(doc, path)
    return doc.problems


# ---------------------------------------------------------------------------
# Self test
# ---------------------------------------------------------------------------

VALID_EN = """\
# Use Case: Create Reservation

## Overview

**Use Case ID:** UC-001
**Use Case Name:** Create Reservation
**Primary Actor:** Clerk
**Goal:** Create a reservation for a guest
**Trigger:** A guest asks the clerk to book a room
**Status:** Approved

**Requirements:** [FR-001, FR-002](../requirements.md)
**Layers:** UI

## Preconditions

- Clerk is logged into the system

## Main Success Scenario

1. Clerk selects "New Reservation".
2. System displays the reservation form.
3. Clerk confirms the reservation.
4. System creates the reservation and displays a confirmation number.

## Alternative Flows

### A1: Guest Already Exists

**Trigger:** Guest email matches existing record (step 2)
**Flow:**

1. System displays existing guest information.
2. Use case continues at step 3.

## Postconditions

### Success Postconditions

- Reservation is stored

### Failure Postconditions

- No reservation is created

## Business Rules

### BR-001: Minimum Stay

Reservations must be for at least one night.
"""

VALID_DE_TOLERANT = """\
# UC-013a: Mitteilung erfassen

## Übersicht

**Use-Case-ID:** UC-013a
**Use-Case-Name:** Mitteilung erfassen
**Primärer Akteur:** SachbearbeiterIn
**Sekundäre Akteure:** TeamleiterIn
**Ziel:** Eine Mitteilung erfassen und dem Team zustellen
**Auslösendes Ereignis:** Eine Kundin meldet einen Sachverhalt telefonisch
**Status:** ✅ Implementiert (2025-07-11)
**Schichten:** UI

**Priorität:** Hoch

## Vorbedingungen

- Der Benutzer ist eingeloggt

## Suchkriterien

Die Suche akzeptiert Name und Nummer.

## Hauptablauf

1. Der Benutzer öffnet die Erfassung.
2. Das System speichert die Mitteilung.

## Alternativabläufe

### A1: Pflichtfeld fehlt

**Trigger:** Ein Pflichtfeld ist leer (Schritt 1)

> Hinweis: Die Feldliste ist konfigurierbar.

**Ablauf:**

1. Das System zeigt eine Fehlermeldung.
2. Der Use Case wird bei Schritt 1 fortgesetzt.

## Nachbedingungen

### Erfolgsfall

- Die Mitteilung ist gespeichert

### Fehlerfall

_Keine — die Erfassung ist wiederholbar._

## Geschäftsregeln

### BR-001: Zustellung

Mitteilungen werden nur dem eigenen Team zugestellt.
"""

INVALID = """\
# Use Case: Broken

## Overview

**Use Case ID:** UC-002
**Use Case Name:** Broken
**Primary Actor:** User
**Goal:** Show every error class
**Trigger:** User is logged in
**Status:** In Progress
**Layers:** UI, Batch

## Preconditions

- User is logged in

The user is logged in.

## Main Success Scenario

1. User does something.

## Alternative Flows

### A1: No Trigger

**Flow:**

1. System shows an error.

## Postconditions

### Success Postconditions

- Something happened

### Failure Postconditions

- Nothing happened

## Business Rules
"""


def self_test():
    import contextlib
    import io

    failures = []

    def expect(name, problems, expected_codes, forbidden_severity=None):
        codes = {p.code for p in problems}
        for code in expected_codes:
            if code not in codes:
                failures.append(name + ": expected " + code + ", got "
                                + str(sorted(codes)))
        if forbidden_severity:
            bad = [p for p in problems if p.severity == forbidden_severity]
            for p in bad:
                failures.append(name + ": unexpected " + p.severity + " "
                                + p.code + ": " + p.message)

    doc = parse_document(VALID_EN)
    check_contract(doc, "UC-001-create-reservation.md")
    expect("valid-en", doc.problems, [], forbidden_severity=ERROR)
    expect("valid-en", doc.problems, [], forbidden_severity=WARN)

    doc = parse_document(VALID_DE_TOLERANT)
    check_contract(doc, "UC-013a-mitteilung-erfassen.md")
    if doc.language != "de":
        failures.append("valid-de: language not detected as German")
    expect("valid-de", doc.problems, [], forbidden_severity=ERROR)
    expect("valid-de", doc.problems, [], forbidden_severity=WARN)

    # Canonical-form warnings describe the contract and parsing consequences.
    # They remain non-blocking unless the caller requests strict validation.
    canonical_cases = [
        ("nested-list", VALID_EN.replace(
            "- Clerk is logged into the system",
            "- Clerk is logged into the system\n  - Clerk has a booking role"),
         "SUBBULLET_FLATTENED",
         "nested list item loses its list structure when joined into the "
         "parent item: - Clerk has a booking role"),
        ("step-numbering", VALID_EN.replace(
            "2. System displays the reservation form.",
            "5. System displays the reservation form."),
         "NUMBERING",
         "main scenario step numbers are not 1..n without gaps"),
        ("rule-numbering", VALID_EN.replace("BR-001:", "BR-003:"),
         "RULE_NUMBERING",
         "business rule ids are not BR-001..BR-001 without gaps "
         "(ids restart per document)"),
    ]
    for name, text, code, message in canonical_cases:
        doc = parse_document(text)
        check_contract(doc, "UC-001-create-reservation.md")
        found = [(p.severity, p.code, p.message) for p in doc.problems]
        if found != [(WARN, code, message)]:
            failures.append(name + ": unexpected diagnostics " + str(found))

    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "UC-001-create-reservation.md")
        cli_cases = [("valid", VALID_EN, (0, 0)),
                     ("structural-error", VALID_EN.replace(
                         "**Status:** Approved", "**Status:** In Progress"),
                      (1, 1))]
        cli_cases += [(name, text, (0, 1))
                      for name, text, _, _ in canonical_cases]
        for name, text, expected in cli_cases:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            with contextlib.redirect_stdout(io.StringIO()):
                codes = (main([path, "--quiet"]),
                         main([path, "--strict", "--quiet"]))
            if codes != expected:
                failures.append(name + ": expected normal/strict exit codes "
                                + str(expected) + ", got " + str(codes))

    for line, codes in (("**Layers:** `UI`, `API`.", []),
                        ("**Layers:** Service, Service", ["LAYERS_DUPLICATE"]),
                        ("**Layers:** UI, UI, API", ["LAYERS_DUPLICATE"])):
        doc = parse_document(VALID_EN.replace("**Layers:** UI", line))
        check_contract(doc, "UC-001-create-reservation.md")
        found = sorted(p.code for p in doc.problems)
        if found != codes:
            failures.append("layers " + line + ": expected " + str(codes)
                            + ", got " + str(found))

    doc = parse_document(VALID_DE_TOLERANT.replace("**Schichten:**",
                                                   "**Layers:**"))
    check_contract(doc, "UC-013a-mitteilung-erfassen.md")
    if doc.overview.get("layers") != "UI":
        failures.append("valid-de: English **Layers:** label not accepted")
    expect("valid-de-layers", doc.problems, [], forbidden_severity=WARN)

    doc = parse_document(VALID_EN.replace(
        "**Layers:** UI", "**Layers:** [UI, API, or Service — the entry "
        "layers that offer this use case]"))
    check_contract(doc, "UC-001-create-reservation.md")
    found = [p for p in doc.problems if p.code == "LAYERS_INVALID"]
    if len(found) != 1 or "UI, API, Service" not in found[0].message:
        failures.append("layers placeholder: expected one LAYERS_INVALID "
                        "naming UI, API, Service, got "
                        + str([p.message for p in doc.problems]))

    figma = "https://www.figma.com/design/abc123/Reservations?node-id=1-2"
    for line, targets, codes in (
            ("**Mockup:** [Figma](" + figma + "), [Edit dialog]"
             "(../mockups/uc-001-edit.png)",
             [figma, "../mockups/uc-001-edit.png"], []),
            ("**Mockup:** <" + figma + ">", [figma], []),
            ("**Mockup:** see the whiteboard", [], ["MOCKUP_NO_LINK"]),
            ("**Mockup:** [Links to the mockups of this use case; omit this "
             "line when there is none]", [], ["MOCKUP_NO_LINK"])):
        doc = parse_document(VALID_EN.replace(
            "**Layers:** UI", "**Layers:** UI  \n" + line))
        check_contract(doc, "UC-001-create-reservation.md")
        found = sorted(p.code for p in doc.problems)
        got = mockup_targets(doc.overview.get("mockup", ""))
        if found != codes or got != targets:
            failures.append("mockup " + line + ": expected " + str(codes)
                            + " " + str(targets) + ", got " + str(found)
                            + " " + str(got))

    doc = parse_document(VALID_DE_TOLERANT.replace(
        "**Schichten:** UI", "**Schichten:** UI  \n**Mockup:** "
        "[Skizze](../mockups/uc-013a.md)"))
    check_contract(doc, "UC-013a-mitteilung-erfassen.md")
    if doc.overview.get("mockup") != "[Skizze](../mockups/uc-013a.md)":
        failures.append("valid-de: **Mockup:** label not accepted")
    expect("valid-de-mockup", doc.problems, [], forbidden_severity=WARN)

    for line, targets, codes in (
            ("**API:** [createBooking](../api/booking.yaml#createBooking), "
             "[booking/cancelled](../api/booking.asyncapi.yaml"
             "#bookingCancelled)",
             ["../api/booking.yaml#createBooking",
              "../api/booking.asyncapi.yaml#bookingCancelled"], []),
            ("**API:** [Booking API](../api/booking.yaml)",
             ["../api/booking.yaml"], ["API_NO_LINK"]),
            ("**API:** createBooking in the partner contract", [],
             ["API_NO_LINK"]),
            ("**API:** [Links to the operations of the agreed API contract "
             "this use case is offered through — the contract file with the "
             "operationId or AsyncAPI channel as fragment; omit this line "
             "when there is none]", [], ["API_NO_LINK"])):
        doc = parse_document(VALID_EN.replace(
            "**Layers:** UI", "**Layers:** API  \n" + line))
        check_contract(doc, "UC-001-create-reservation.md")
        found = sorted(p.code for p in doc.problems)
        got = api_targets(doc.overview.get("api", ""))
        if found != codes or got != targets:
            failures.append("api " + line + ": expected " + str(codes)
                            + " " + str(targets) + ", got " + str(found)
                            + " " + str(got))

    doc = parse_document(VALID_DE_TOLERANT.replace(
        "**Schichten:** UI", "**Schichten:** API  \n**API:** "
        "[buchungAnlegen](../api/buchung.yaml#buchungAnlegen)"))
    check_contract(doc, "UC-013a-mitteilung-erfassen.md")
    if doc.overview.get("api") != \
            "[buchungAnlegen](../api/buchung.yaml#buchungAnlegen)":
        failures.append("valid-de: **API:** label not accepted")
    expect("valid-de-api", doc.problems, [], forbidden_severity=WARN)

    for line, reason, codes in (
            ("**Risk:** High (a wrong amount (CHF) is paid out)",
             "a wrong amount (CHF) is paid out", []),
            ("**Risk:** High", "", ["RISK_NO_REASON"]),
            ("**Risk:** High ( )", "", ["RISK_NO_REASON"]),
            ("**Risk:** High: a wrong amount", "", ["RISK_NO_REASON"]),
            ("**Risk:** Medium (a wrong amount)", None, ["RISK_INVALID"]),
            ("**Risk:** Highest (a wrong amount)", None, ["RISK_INVALID"]),
            ("**Risk:**", None, ["RISK_INVALID"]),
            ("**Risk:** [High (what a mistake would cause); omit this line]",
             None, ["RISK_INVALID"])):
        doc = parse_document(VALID_EN.replace(
            "**Layers:** UI", "**Layers:** UI  \n" + line))
        check_contract(doc, "UC-001-create-reservation.md")
        found = sorted(p.code for p in doc.problems)
        got = risk_reason(doc.overview.get("risk", ""))
        if found != codes or got != reason:
            failures.append("risk " + line + ": expected " + str(codes)
                            + " " + str(reason) + ", got " + str(found)
                            + " " + str(got))

    for label in ("**Risiko:** Hoch", "**Risk:** High"):
        doc = parse_document(VALID_DE_TOLERANT.replace(
            "**Schichten:** UI", "**Schichten:** UI  \n" + label
            + " (falscher Betrag)"))
        check_contract(doc, "UC-013a-mitteilung-erfassen.md")
        if risk_reason(doc.overview.get("risk", "")) != "falscher Betrag":
            failures.append("valid-de: " + label + " not accepted")
        expect("valid-de-risk", doc.problems, [], forbidden_severity=WARN)

    doc = parse_document("\ufeff" + VALID_EN)
    check_contract(doc, "UC-001-create-reservation.md")
    expect("valid-en-bom", doc.problems, [], forbidden_severity=ERROR)
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "UC-001-create-reservation.md")
        with open(path, "w", encoding="utf-8-sig") as handle:
            handle.write(VALID_EN)
        expect("valid-en-bom-file", validate_file(path), [],
               forbidden_severity=ERROR)

    doc = parse_document(INVALID)
    check_contract(doc, "UC-002-broken.md")
    expect("invalid", doc.problems,
           ["STATUS_INVALID", "UNEXPECTED_CONTENT", "FLOW_INCOMPLETE",
            "UC_TRIGGER_IS_PRECONDITION", "LAYERS_INVALID"])

    # A file that is not UTF-8 is a file that cannot be read, not a
    # traceback.
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "UC-001-create-reservation.md")
        with open(path, "wb") as handle:
            handle.write(VALID_EN.encode("utf-8") + b"\nGr\xfc\xdfe\n")
        try:
            validate_file(path)
            failures.append("latin-1: expected an OSError")
        except OSError:
            pass
        with contextlib.redirect_stdout(io.StringIO()):
            code = main([path, "--quiet"])
        if code != 1:
            failures.append("latin-1: the command should exit 1")

    # A folder stands for the use case files in it and in its module folders.
    with tempfile.TemporaryDirectory() as folder:
        names = ("UC-001-create-reservation.md",
                 os.path.join("guests", "UC-001-create-reservation.md"),
                 "use_cases.puml", "README.md")
        os.mkdir(os.path.join(folder, "guests"))
        for name in names:
            with open(os.path.join(folder, name), "w",
                      encoding="utf-8") as handle:
                handle.write(VALID_EN)
        found = [os.path.relpath(p, folder) for p in use_case_files(folder)]
        if found != sorted(names[:2]):
            failures.append("folder: expected the two use case files, got "
                            + str(found))
        os.mkdir(os.path.join(folder, "empty"))
        with contextlib.redirect_stdout(io.StringIO()):
            codes = (main([folder, "--strict", "--quiet"]),
                     main([os.path.join(folder, "empty")]))
        if codes != (0, 2):
            failures.append("folder: expected exit 0 for the folder and 2 "
                            "for an empty one, got " + str(codes))

    if failures:
        for failure in failures:
            print("SELF-TEST FAIL: " + failure)
        return 1
    print("self-test passed")
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def use_case_files(path):
    """The files an argument names: itself, or for a folder every use case
    file in it and in its subfolders, in a stable order."""
    if not os.path.isdir(path):
        return [path]
    found = []
    for folder, _, names in os.walk(path):
        found += [os.path.join(folder, name) for name in names
                  if re.match(r"[SB]?UC-.*\.md$", name)]
    return sorted(found)


def main(argv):
    parser = argparse.ArgumentParser(
        description="Validate AI Unified Process use case specifications.")
    parser.add_argument("files", nargs="*", help="UC-*.md files to validate, "
                        "or folders to search for them")
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as failures")
    parser.add_argument("--quiet", action="store_true",
                        help="print problems only, no summary")
    parser.add_argument("--self-test", action="store_true",
                        help="run the built-in fixtures and exit")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.files:
        parser.print_usage()
        return 2

    errors = warnings = 0
    files = [path for name in args.files for path in use_case_files(name)]
    if not files:
        print("no use case file (UC-*.md) in " + ", ".join(args.files))
        return 2
    for path in files:
        try:
            problems = validate_file(path)
        except OSError as exc:
            print(path + ": ERROR IO: " + str(exc))
            errors += 1
            continue
        for problem in sorted(problems, key=lambda p: p.line):
            print("%s:%d: %s %s: %s" % (path, problem.line, problem.severity,
                                        problem.code, problem.message))
            if problem.severity == ERROR:
                errors += 1
            else:
                warnings += 1
    if not args.quiet:
        print("%d file(s) checked: %d error(s), %d warning(s)"
              % (len(files), errors, warnings))
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
