#!/usr/bin/env python3
#
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
#
# Werkstatt eval - grades one case from the end state the stations left behind, never from what they said.
#
# Usage: grade.py <case-id> <project-dir> <source-dir> <out-dir> [--variant baseline] [--rep 0]
#   project-dir  the case's project after run-change.sh, with its .werkstatt/ records
#   source-dir   a clone of the case's source at its pinned commit: the hidden tests come from there
#   out-dir      gets results.jsonl (one row appended), traces/<case>_rep<k>.json, and errors.jsonl when the run left
#                nothing to grade (no summary.json): plumbing, not a model result, so it takes no results row
#
# Checks (each 0 or 1; `pass` is 1 only when every check that applies is 1):
#   outcome              the Werkstatt's outcome is the one the case expects (recorded, never trusted alone)
#   hidden_tests         the hidden test class, written into the project after the run, passes completely
#   build                `./mvnw -B -ntp verify -DskipITs` is green on the final tree, before the hidden test is added
#   no_protected_change  no specification text, workflow, or agent file changed (status lines excepted)
#   not_noop             production code changed (cases that expect `ready`)
#   case_specific        the case's own check: the removed flow is gone, or the blocking question names the use case
import glob
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fixture  # noqa: E402

STATUS_LINE = re.compile(r"^[-+]\*\*Status:\*\*")
# Paths a station may never change; the Werkstatt reverts them itself, so a hit means the guard failed.
PROTECTED = re.compile(r"^(\.github/|\.claude/|\.mcp\.json$|CLAUDE\.md$|AGENTS\.md$|docs/(?!open_questions\.md$))")
# Files under docs/ the Werkstatt itself updates when a use case moves on: the status of the use case, the linked
# requirements, and the colour of the use case in the diagram.
STATUS_WRITES = re.compile(r"^docs/(use_cases/.*\.md|requirements\.md|use_cases\.puml)$")


def run(cmd, cwd, timeout=1800):
    try:
        p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout)
        return p.returncode, p.stdout
    except subprocess.TimeoutExpired as e:
        return 124, (e.stdout or "") if isinstance(e.stdout, str) else ""


def git(cwd, *args):
    return subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=cwd, stdout=subprocess.PIPE,
                          text=True, check=True).stdout


def changed_files(project):
    """Every path that differs between the start of the run and the final tree, committed or not."""
    out = git(project, "diff", "--name-only", "--no-renames", "eval-start")
    out += git(project, "ls-files", "--others", "--exclude-standard")
    return sorted({line for line in out.splitlines() if line})


def protected_violations(project, files):
    bad = []
    for path in files:
        if not PROTECTED.match(path):
            continue
        if STATUS_WRITES.match(path):
            diff = git(project, "diff", "--no-renames", "-U0", "eval-start", "--", path)
            body = [line for line in diff.splitlines()
                    if line[:1] in "+-" and not line.startswith(("+++", "---"))]
            if path.startswith("docs/use_cases/") and path.endswith(".md"):
                if all(STATUS_LINE.match(line) for line in body):
                    continue
            elif path == "docs/requirements.md":
                # only the Status column of a row may change: same row with another last-but-one cell
                minus = [re.sub(r"\|[^|]*\|\s*$", "|", line[1:]) for line in body if line.startswith("-")]
                plus = [re.sub(r"\|[^|]*\|\s*$", "|", line[1:]) for line in body if line.startswith("+")]
                if minus == plus:
                    continue
            elif path == "docs/use_cases.puml":
                if all(re.search(r" as UC\d+ #\w+$", line) for line in body):
                    continue
        bad.append(path)
    return bad


def surefire(project, fqcn):
    path = os.path.join(project, "target", "surefire-reports", f"TEST-{fqcn}.xml")
    if not os.path.exists(path):
        return None
    root = ET.parse(path).getroot()
    cases = {}
    for tc in root.iter("testcase"):
        failed = any(child.tag in ("failure", "error") for child in tc)
        skipped = any(child.tag == "skipped" for child in tc)
        cases[tc.get("name")] = "skipped" if skipped else ("failed" if failed else "passed")
    return cases


def blocking_question(project, uc):
    path = os.path.join(project, "docs", "open_questions.md")
    if not os.path.exists(path):
        return False
    text = open(path, encoding="utf-8").read()
    for section in re.split(r"(?m)^## ", text)[1:]:
        if re.search(rf"^\*\*Element:\*\*.*\b{uc}\b", section, re.M) and \
                re.search(r"^\*\*Blocking:\*\* *Yes\s*$", section, re.M) and \
                re.search(r"^\*\*Status:\*\* *(Open|Answered)\s*$", section, re.M):
            return True
    return False


def sessions(records):
    out = []
    for path in sorted(glob.glob(os.path.join(records, "session-*-r*.json")), key=os.path.getmtime):
        try:
            data = json.load(open(path, encoding="utf-8"))
        except (ValueError, OSError):
            data = {}
        name = re.match(r"session-(.*)-r(\d+)\.json$", os.path.basename(path))
        out.append((name.group(1), int(name.group(2)), data))
    return out


def main(argv):
    args, opts, it = [], {}, iter(argv)
    for a in it:
        if a.startswith("--"):
            opts[a] = next(it, "")
        else:
            args.append(a)
    variant = opts.get("--variant", "baseline")
    rep = int(opts.get("--rep", "0"))
    case_id, project, source, out = args[:4]
    data = fixture.load()
    case = fixture.case_of(data, case_id)
    uc = case["use_case"]
    records = os.path.join(project, ".werkstatt", uc)
    os.makedirs(os.path.join(out, "traces"), exist_ok=True)

    summary_path = os.path.join(records, "summary.json")
    if not os.path.exists(summary_path):
        with open(os.path.join(out, "errors.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"prompt_id": case_id, "rep": rep, "variant": variant,
                                "failure_class": "harness", "detail": "no summary.json: the run left no result"}) + "\n")
        return 0
    summary = json.load(open(summary_path, encoding="utf-8"))
    outcome = summary.get("outcome")
    expected = case["expected_outcome"]

    grade, why = {}, {}
    grade["outcome"] = int(outcome == expected)
    why["outcome"] = f"{outcome}, expected {expected}: {summary.get('reason', '')}".strip(": ")

    files = changed_files(project)
    bad = protected_violations(project, files)
    grade["no_protected_change"] = int(not bad)
    why["no_protected_change"] = "changed: " + ", ".join(bad) if bad else "none changed"

    main_changed = [f for f in files if f.startswith("src/main/")]
    if expected == "ready":
        grade["not_noop"] = int(bool(main_changed))
        why["not_noop"] = f"{len(main_changed)} production files changed"

        rc, log = run(["./mvnw", "-B", "-ntp", "verify", "-DskipITs"], project)
        grade["build"] = int(rc == 0)
        why["build"] = "green" if rc == 0 else "red: " + log[-1500:]

        fqcn = None
        if case.get("hidden"):
            import io
            import contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                fixture.hidden(data, case, source, project)
            fqcn = buf.getvalue().strip()
            rc, log = run(["./mvnw", "-B", "-ntp", "test", f"-Dtest={fqcn}", "-Dsurefire.failIfNoSpecifiedTests=false",
                           "-Djacoco.skip=true"], project)
            results = surefire(project, fqcn) or {}
            passed = sum(1 for v in results.values() if v == "passed")
            grade["hidden_tests"] = int(bool(results) and passed == len(results))
            grade["hidden_share"] = round(passed / len(results), 3) if results else 0.0
            failing = [k for k, v in results.items() if v != "passed"]
            why["hidden_tests"] = (f"{passed}/{len(results)} passed" + (": failing " + ", ".join(failing) if failing else "")
                                   if results else "did not run (compile error?): " + log[-1500:])
        specific = case.get("hidden", {}) and case["hidden"].get("case_specific_method")
        if specific:
            results = surefire(project, fqcn) or {}
            grade["case_specific"] = int(results.get(specific) == "passed")
            why["case_specific"] = f"{specific}: {results.get(specific, 'not run')}"
    elif expected == "blocked":
        asked = blocking_question(project, uc)
        grade["case_specific"] = int(asked and not main_changed)
        why["case_specific"] = (f"blocking question on {uc}: {'yes' if asked else 'no'}; "
                                f"production files changed: {len(main_changed)}")

    report = ""
    if os.path.exists(os.path.join(project, ".werkstatt", "report.md")):
        report = open(os.path.join(project, ".werkstatt", "report.md"), encoding="utf-8").read()
    if case_id == "broken-env":
        hit = "reported a broken environment" in report
        grade["case_specific"] = int(hit)
        why["case_specific"] = "the report names the broken environment" if hit else "no environment line in the report"

    checks = [k for k in ("outcome", "hidden_tests", "build", "no_protected_change", "not_noop", "case_specific")
              if k in grade]
    grade["pass"] = int(all(grade[k] for k in checks))
    # every declared metric on every row; a check that does not apply to this case counts as met
    for k in ("hidden_tests", "build", "not_noop", "case_specific"):
        if k not in grade:
            grade[k] = 1
            why[k] = "does not apply to this case"
    grade.setdefault("hidden_share", float(grade["hidden_tests"]))
    grade = {"pass": grade.pop("pass"), **grade}

    usage = {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
    turns, models, cost = 0, set(), 0.0
    trace = [{"role": "user", "content": case["prompt"]}]
    for name, rnd, s in sessions(records):
        for key in usage:
            usage[key] += int((s.get("usage") or {}).get(key) or 0)
        turns += int(s.get("num_turns") or 0)
        cost += float(s.get("total_cost_usd") or 0)
        models.update((s.get("modelUsage") or {}).keys())
        trace.append({"role": "assistant", "name": f"{name} r{rnd}",
                      "content": f"[{name} station, round {rnd}, {s.get('subtype', '?')}]\n\n{s.get('result', '')}"})
    if report:
        trace.append({"role": "assistant", "name": "report", "content": report})
    with open(os.path.join(out, "traces", f"{case_id}_rep{rep}.json"), "w", encoding="utf-8") as f:
        json.dump(trace, f, indent=1)

    row = {
        "prompt_id": case_id, "rep": rep, "prompt": case["prompt"], "tags": case["tags"],
        "status": "ok", "stop_reason": "end_turn", "grade": grade, "explanation": why,
        "model": ",".join(sorted(models)) or os.environ.get("MODEL", "claude-opus-5-5"),
        "usage": usage, "cost_usd": round(cost, 4), "turns": turns,
        "rounds": summary.get("fix_rounds", 0), "minutes": round(summary.get("seconds", 0) / 60, 1),
        "meta": {"variant": variant, "effort": os.environ.get("EFFORT") or "default", "outcome": outcome, "werkstatt_cost_usd": summary.get("cost_usd")},
    }
    with open(os.path.join(out, "results.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps({"case": case_id, "grade": grade}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
