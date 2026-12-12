#!/usr/bin/env python3
#
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
#
# Werkstatt eval - builds the project of one case: a fresh Git repository without the source's history, with the
# base state on `main` (also as `origin/main`) and the change on `change/eval`, checked out. The source clone is
# removed afterwards, so the original code and its tests (the hidden tests) are not on disk while the stations run.
#
# Usage: fixture.py build <case-id> <out-dir>       build the project
#        fixture.py list                             the case ids, one per line
#        fixture.py hidden <case-id> <source-dir> <project-dir>
#                                                    write the case's hidden test into the project (grade.py uses it)
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def load():
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as f:
        data = json.load(f)
    for case in data["cases"]:
        for key in ("base", "change", "hidden"):
            value = case.get(key)
            if isinstance(value, str) and value.startswith("@"):
                case[key] = data["fragments"][value[1:]]
    return data


def case_of(data, case_id):
    for case in data["cases"]:
        if case["id"] == case_id:
            return case
    sys.exit(f"fixture: unknown case '{case_id}'")


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, stdout=subprocess.DEVNULL)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def spec_path(root, uc):
    for dirpath, _, files in os.walk(os.path.join(root, "docs", "use_cases")):
        for name in files:
            if name.startswith(uc + "-") and name.endswith(".md"):
                return os.path.join(dirpath, name)
    sys.exit(f"fixture: no specification of {uc}")


def set_status(path, value, only_from=None):
    text = read(path)
    match = re.search(r"^\*\*Status:\*\* *(\S+)", text, re.M)
    if not match:
        sys.exit(f"fixture: no status line in {path}")
    if only_from and match.group(1) != only_from:
        return
    write(path, text[:match.start(1)] + value + text[match.end(1):])


def apply(root, ops):
    """Every op fails loudly when its target is not exactly where the case says: a fixture that silently
    differs from its definition would measure something else."""
    for op in ops:
        if "delete" in op:
            for rel in op["delete"]:
                path = os.path.join(root, rel)
                if not os.path.exists(path):
                    sys.exit(f"fixture: cannot delete {rel}: missing")
                os.remove(path)
        elif "sub" in op:
            path = os.path.join(root, op["sub"])
            text = read(path)
            if text.count(op["old"]) != 1:
                sys.exit(f"fixture: {op['sub']} holds the text to replace {text.count(op['old'])} times, not once")
            write(path, text.replace(op["old"], op["new"]))
        elif "status" in op:
            set_status(spec_path(root, op["status"]), op["value"])
        elif "test_case_status" in op:
            for tc in op["test_case_status"]:
                folder = os.path.join(root, "docs", "test_cases")
                names = [n for n in os.listdir(folder) if n.startswith(tc + "-")]
                if len(names) != 1:
                    sys.exit(f"fixture: {tc} not found once in docs/test_cases")
                # An Automated test case whose journey test is gone would fail the project's own sensor.
                set_status(os.path.join(folder, names[0]), op["value"], only_from="Automated")
        else:
            sys.exit(f"fixture: unknown op {op}")


def clone(source, into):
    git(None, "clone", "-q", source["repo"], into)
    # by hash: a pinned commit need not be on a branch (GitHub serves it as long as it was ever pushed)
    git(into, "fetch", "-q", "origin", source["commit"])
    git(into, "checkout", "-q", source["commit"])


def build(data, case, out):
    if os.path.exists(out):
        sys.exit(f"fixture: {out} exists")
    work = tempfile.mkdtemp(prefix="werkstatt-eval-src-")
    try:
        src = os.path.join(work, "src")
        clone(data["sources"][case["source"]], src)
        shutil.copytree(src, out, ignore=shutil.ignore_patterns(".git"))
    finally:
        shutil.rmtree(work)
    git(out, "init", "-q", "-b", "main")
    git(out, "config", "user.name", "Werkstatt eval")
    git(out, "config", "user.email", "eval@unifiedprocess.ai")
    apply(out, case["base"])
    git(out, "add", "-A")
    git(out, "commit", "-q", "-m", f"base of {case['id']}")
    git(out, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(out, "checkout", "-q", "-b", "change/eval")
    apply(out, case["change"])
    git(out, "add", "-A")
    git(out, "commit", "-q", "-m", f"change of {case['id']}")
    git(out, "tag", "eval-start")   # grade.py compares the end state with this commit
    with open(os.path.join(out, ".git", "info", "exclude"), "a", encoding="utf-8") as f:
        f.write(".werkstatt/\n")


# ---------------------------------------------------------------- hidden tests

def balanced(text, start):
    """Index after the parenthesis that closes the one at text[start]."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return i + 1
    raise ValueError("unbalanced parentheses")


def split_top(args):
    parts, depth, cur = [], 0, ""
    for ch in args:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def route_expr(template, params):
    pieces = re.split(r"\{(\w+)\}", template)
    expr = []
    for i, piece in enumerate(pieces):
        if i % 2 == 0:
            if piece:
                expr.append(json.dumps(piece))
        else:
            expr.append(f"({params[piece]})")
    return " + ".join(expr)


def navigate_by_route(text, view, template):
    """navigate(View.class[, Map.of(OwnerRouteParameters.OWNER_ID, a, ...)]) -> UI.getCurrent().navigate(route):
    the rebuilt view may have any class name, but it must serve the route the kept views link to."""
    needle = f"navigate({view}.class"
    while True:
        at = text.find(needle)
        if at < 0:
            return text
        end = balanced(text, at + len("navigate"))
        args = split_top(text[at + len("navigate") + 1:end - 1])[1:]
        params = {}
        if args:
            inner = args[0]
            if inner.startswith("Map.of("):
                pairs = split_top(inner[len("Map.of("):-1])
                for key, value in zip(pairs[::2], pairs[1::2]):
                    params[key.split(".")[-1]] = value
            elif inner.startswith("OwnerRouteParameters.forPet("):
                params["OWNER_ID"], params["PET_ID"] = split_top(inner[len("OwnerRouteParameters.forPet("):-1])
            elif inner.startswith("OwnerRouteParameters.forOwner("):
                params["OWNER_ID"], = split_top(inner[len("OwnerRouteParameters.forOwner("):-1])
            else:
                raise ValueError(f"unexpected route parameters: {inner}")
        call = f"UI.getCurrent().navigate({route_expr(template, params)})"
        before = text[:at]
        if before.endswith("UI.getCurrent()."):
            before = before[:-len("UI.getCurrent().")]
        declared = re.search(rf"\b{view}\s+(\w+)\s*=\s*$", before)
        if declared:
            # `View v = navigate(View.class)`: the rebuilt view's class is unknown, so take the current view
            before = before[:declared.start()]
            call += f";\n        Component {declared.group(1)} = (Component) getCurrentView()"
        text = before + call + text[end:]


def drop_scenario(text, scenario):
    marker = f'scenario = "{scenario}"'
    at = text.find(marker)
    if at < 0:
        raise ValueError(f"no test of scenario {scenario}")
    start = text.rfind("\n    @Test", 0, at)
    end = text.find("\n    }\n", at) + len("\n    }\n")
    return text[:start + 1] + text[end:].lstrip("\n")


def hidden(data, case, source_dir, project):
    spec = case["hidden"]
    if "file" in spec:
        # written for the eval from the specification alone, already name-agnostic
        target = os.path.join(project, spec["to"])
        text = read(os.path.join(HERE, spec["file"]))
        write(target, text)
        package = re.search(r"^package (.*);", text, re.M).group(1)
        print(f"{package}.{os.path.splitext(os.path.basename(target))[0]}")
        return
    text = read(os.path.join(source_dir, spec["from"]))
    original = os.path.splitext(os.path.basename(spec["from"]))[0]
    name = "Hidden" + original
    text = re.sub(rf"\b{original}\b", name, text)
    for view, template in spec.get("routes", {}).items():
        text = navigate_by_route(text, view, template)
    for old, new in spec.get("replace", []):
        text = text.replace(old, new)
    for scenario in spec.get("drop_scenarios", []):
        text = drop_scenario(text, scenario)
    if spec.get("append"):
        cut = text.rstrip().rfind("}")
        text = text[:cut] + "\n" + spec["append"] + "}\n"
    for imp in ("com.vaadin.flow.component.UI", "com.vaadin.flow.component.Component"):
        if f"import {imp};" not in text:
            text = re.sub(r"^(package .*;\n)", rf"\1\nimport {imp};", text, count=1, flags=re.M)
    target = os.path.join(project, os.path.dirname(spec["from"]), name + ".java")
    write(target, text)
    package = re.search(r"^package (.*);", text, re.M).group(1)
    print(f"{package}.{name}")


def main(argv):
    data = load()
    if argv[:1] == ["list"]:
        print("\n".join(c["id"] for c in data["cases"]))
    elif argv[:1] == ["build"] and len(argv) == 3:
        build(data, case_of(data, argv[1]), argv[2])
    elif argv[:1] == ["hidden"] and len(argv) == 4:
        hidden(data, case_of(data, argv[1]), argv[2], argv[3])
    else:
        sys.exit(__doc__ or "usage: fixture.py build <case> <out> | list | hidden <case> <source> <project>")


if __name__ == "__main__":
    main(sys.argv[1:])
