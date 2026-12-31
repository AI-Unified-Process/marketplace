#!/usr/bin/env python3
# Copyright 2026 Simon Martinelli and the AI Unified Process contributors
# SPDX-License-Identifier: Apache-2.0
"""Plan the evals of a pull request: the plugins whose version it bumps, and the scenarios its changes reach.

Run by .github/workflows/run-evals.yml on a pull request. Prints one JSON list to stdout,
[{"plugin": "aiup-core", "cases": "next-blocking-question-first spec-review-..."}], and the reasons to stderr.

A plugin is planned when the version in its root plugin.json differs between the merge base and the head (a new
plugin counts). Its scenarios are those the changes since the merge base reach:

  aiup-<p>/skills/<skill>/...     the scenarios of <skill> (a scenario belongs to the longest skill name it starts
                                  with), and those of every skill whose files name a changed script of <skill>
                                  (load_sibling: spec_lint.py loads validate_use_case.py), transitively
  aiup-<p>/agents/..., or a file  a coverage agent: the scenarios of the skills whose name contains "coverage";
  the "agents" field names        any other agent: the scenarios of the skills whose SKILL.md names it
  aiup-<p>/rules/, .mcp.json,     every scenario of the plugin
  mcp.json
  evals/<p>/<scenario>/...        that scenario
  anything else                   nothing (README, NOTICE, LICENSE, the manifests)

With --before, a plugin is kept only when the changes between --before and the head reach at least one of its
scenarios, so a push that touches no skill of a bumped plugin starts no paid run. The scenarios that then run are
still all those the whole pull request reaches, because the run of the previous push may have been cancelled.

Only the bumped plugin's own scenarios run: a change to a layer skill does not rerun the aiup-core chain scenarios
that load it. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS = ROOT / "evals"
WHOLE_PLUGIN = re.compile(r"^(rules/|\.mcp\.json$|mcp\.json$)")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def version_at(ref: str, plugin: str) -> str | None:
    try:
        return json.loads(git("show", f"{ref}:{plugin}/plugin.json")).get("version")
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return None


def changed_files(base: str, head: str) -> list[str]:
    out = git("-c", "core.quotePath=false", "diff", "--name-only", "-z", "--no-renames", base, head)
    return [p for p in out.split("\0") if p]


def owner(scenario: str, skills: list[str]) -> str | None:
    best = None
    for skill in skills:
        if scenario.startswith(skill + "-") and (best is None or len(skill) > len(best)):
            best = skill
    return best


def script_users(plugin_dir: Path, skills: list[str]) -> dict[str, set[str]]:
    """skill -> the skills whose files name one of its scripts (outside the skill's own folder)."""
    users: dict[str, set[str]] = {s: set() for s in skills}
    texts = {s: "\n".join(f.read_text(encoding="utf-8", errors="replace")
                          for f in (plugin_dir / "skills" / s).rglob("*") if f.is_file())
             for s in skills}
    for skill in skills:
        scripts = [f.name for f in (plugin_dir / "skills" / skill / "scripts").glob("*.py")]
        for other in skills:
            if other != skill and any(name in texts[other] for name in scripts):
                users[skill].add(other)
    return users


def reached(plugin: str, files: list[str]) -> set[str]:
    """The scenarios of evals/<plugin>/ that the changed files reach."""
    plugin_dir = ROOT / plugin
    scenarios = sorted(d.name for d in (EVALS / plugin).iterdir() if d.is_dir()) if (EVALS / plugin).is_dir() else []
    skills = sorted(d.name for d in (plugin_dir / "skills").iterdir() if d.is_dir()) \
        if (plugin_dir / "skills").is_dir() else []
    users = None
    manifest = plugin_dir / ".claude-plugin" / "plugin.json"
    listed = json.loads(manifest.read_text(encoding="utf-8")).get("agents") or [] if manifest.is_file() else []
    agent_files = {a.removeprefix("./") for a in ([listed] if isinstance(listed, str) else listed)}
    hit_skills: set[str] = set()
    hit: set[str] = set()
    for path in files:
        if path.startswith(f"evals/{plugin}/"):
            name = path.split("/")[2] if path.count("/") >= 3 else ""
            if name in scenarios:
                hit.add(name)
            continue
        if not path.startswith(plugin + "/"):
            continue
        rel = path[len(plugin) + 1:]
        is_agent = rel.startswith("agents/") or rel in agent_files
        if rel.startswith("skills/"):
            parts = rel.split("/")
            if len(parts) < 3:
                continue
            hit_skills.add(parts[1])
            if parts[2] == "scripts":
                users = users if users is not None else script_users(plugin_dir, skills)
                todo = [parts[1]]
                while todo:
                    for user in users.get(todo.pop(), ()):
                        if user not in hit_skills:
                            hit_skills.add(user)
                            todo.append(user)
        if is_agent:
            agent = Path(rel).stem
            if "coverage" in agent:
                hit_skills.update(s for s in skills if "coverage" in s)
            else:
                hit_skills.update(s for s in skills if (plugin_dir / "skills" / s / "SKILL.md").is_file()
                                  and f"`{agent}`" in (plugin_dir / "skills" / s / "SKILL.md").read_text(encoding="utf-8"))
        elif WHOLE_PLUGIN.match(rel):
            return set(scenarios)
    hit.update(s for s in scenarios if owner(s, skills) in hit_skills)
    return hit


def plan(base: str, head: str, before: str | None) -> list[dict[str, str]]:
    for ref in (base, head):
        try:
            git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
        except subprocess.CalledProcessError:
            raise SystemExit(f"eval_plan: {ref!r} names no commit (fetch it, or check the spelling)")
    merge_base = git("merge-base", base, head).strip()
    pr_files = changed_files(merge_base, head)
    push_files = None
    if before:
        try:
            git("cat-file", "-e", f"{before}^{{commit}}")
            push_files = changed_files(before, head)
        except subprocess.CalledProcessError:
            print(f"{before} is not in the history (force push): planning the whole pull request", file=sys.stderr)
    result = []
    for plugin_json in sorted(ROOT.glob("aiup-*/plugin.json")):
        plugin = plugin_json.parent.name
        old, new = version_at(merge_base, plugin), version_at(head, plugin)
        if old == new:
            continue
        cases = reached(plugin, pr_files)
        if not cases:
            print(f"{plugin} {old} -> {new}: no scenario reached by the changes", file=sys.stderr)
            continue
        if push_files is not None and not reached(plugin, push_files):
            print(f"{plugin} {old} -> {new}: this push reaches no scenario; skipped", file=sys.stderr)
            continue
        print(f"{plugin} {old} -> {new}: {len(cases)} scenario(s)", file=sys.stderr)
        result.append({"plugin": plugin, "cases": " ".join(sorted(cases))})
    return result


def self_test() -> int:
    failures = []

    def expect(label: str, got: set[str], want: set[str]) -> None:
        if got != want:
            failures.append(f"{label}: got {sorted(got)}, want {sorted(want)}")

    core = sorted(d.name for d in (EVALS / "aiup-core").iterdir() if d.is_dir())
    skills = sorted(d.name for d in (ROOT / "aiup-core" / "skills").iterdir() if d.is_dir())
    for plugin_evals in sorted(EVALS.iterdir()):
        plugin_skills = [d.name for d in (ROOT / plugin_evals.name / "skills").iterdir() if d.is_dir()]
        for scenario in sorted(d.name for d in plugin_evals.iterdir() if d.is_dir()):
            if owner(scenario, plugin_skills) is None:
                failures.append(f"{plugin_evals.name}/{scenario} starts with no skill name of its plugin")
    expect("longest skill name wins", {s for s in core if owner(s, skills) == "test-case"},
           {s for s in core if s.startswith("test-case-")
            and not s.startswith(("test-case-coverage-", "test-case-implement-"))})
    expect("SKILL.md of one skill", reached("aiup-core", ["aiup-core/skills/next/SKILL.md"]),
           {s for s in core if s.startswith("next-")})
    sibling = reached("aiup-core", ["aiup-core/skills/use-case-spec/scripts/validate_use_case.py"])
    for name in ("use-case-spec-completeness", "spec-review-lint-and-semantic", "next-blocking-question-first"):
        if name not in sibling:
            failures.append(f"validate_use_case.py change misses {name} (load_sibling, transitive)")
    expect("agent change", reached("aiup-core", [
        "aiup-core/skills/use-case-coverage/references/uc-coverage-layered.md"]),
           {s for s in core if owner(s, skills) in {"use-case-coverage", "test-case-coverage"}})
    expect("review agent change", reached("aiup-core", ["aiup-core/agents/spec-reviewer.md"]),
           {s for s in core if owner(s, skills) == "spec-review"})
    expect("scenario change", reached("aiup-core", ["evals/aiup-core/next-finishes-started-work/task.md"]),
           {"next-finishes-started-work"})
    expect("README only", reached("aiup-core", ["aiup-core/README.md", "aiup-core/plugin.json"]), set())
    expect("other plugin", reached("aiup-core", ["aiup-jooq/skills/jooq-persistence/SKILL.md"]), set())
    expect(".mcp.json", reached("aiup-jooq", ["aiup-jooq/.mcp.json"]),
           {d.name for d in (EVALS / "aiup-jooq").iterdir() if d.is_dir()})
    for failure in failures:
        print(f"FAIL {failure}", file=sys.stderr)
    print("eval_plan self-test: " + ("FAILED" if failures else "ok"), file=sys.stderr)
    return 1 if failures else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", help="the base branch commit of the pull request")
    ap.add_argument("--head", help="the head commit of the pull request")
    ap.add_argument("--before", help="the head before this push; plugins this push does not reach are skipped")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.base or not args.head:
        ap.error("--base and --head are required")
    print(json.dumps(plan(args.base, args.head, args.before)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
