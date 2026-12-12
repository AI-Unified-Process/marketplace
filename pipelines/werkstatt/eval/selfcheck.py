#!/usr/bin/env python3
#
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
#
# Werkstatt eval - checks the fixtures and the grader without a model: for every case, an oracle (the reference
# solution from oracles.json, the outcome the case expects) must pass, and a null (nothing changed, the same outcome
# claimed) must fail. A case where either does not hold measures the eval, not the Werkstatt.
#
# Usage: selfcheck.py <work-dir> [case-id ...]      (runs Maven: about two minutes per case and mode)
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fixture  # noqa: E402


def apply_oracle(project, source, ops):
    for op in ops:
        if "restore" in op:
            for rel in op["restore"]:
                os.makedirs(os.path.dirname(os.path.join(project, rel)), exist_ok=True)
                fixture.write(os.path.join(project, rel), fixture.read(os.path.join(source, rel)))
        elif "drop_scenario" in op:
            path = os.path.join(project, op["drop_scenario"])
            fixture.write(path, fixture.drop_scenario(fixture.read(path), op["scenario"]))
        elif "eval_file" in op:
            target = os.path.join(project, op["to"])
            os.makedirs(os.path.dirname(target), exist_ok=True)
            fixture.write(target, fixture.read(os.path.join(HERE, op["eval_file"])))
        elif "append" in op:
            path = os.path.join(project, op["append"])
            fixture.write(path, fixture.read(path) + op["text"])
        else:
            fixture.apply(project, [op])


def main(argv):
    work = os.path.abspath(argv[0])
    data = fixture.load()
    oracles = json.load(open(os.path.join(HERE, "oracles.json"), encoding="utf-8"))
    ids = argv[1:] or [c["id"] for c in data["cases"] if c["id"] in oracles]
    os.makedirs(work, exist_ok=True)
    failures = 0
    for case_id in ids:
        case = fixture.case_of(data, case_id)
        source = os.path.join(work, "source-" + case["source"])
        if not os.path.isdir(source):
            fixture.clone(data["sources"][case["source"]], source)
        for mode in ("null", "oracle"):
            project = os.path.join(work, f"{mode}-{case_id}")
            if os.path.exists(project):
                subprocess.run(["rm", "-rf", "--", project], check=True)
            fixture.build(data, case, project)
            if mode == "oracle":
                apply_oracle(project, source, oracles[case_id])
            records = os.path.join(project, ".werkstatt", case["use_case"])
            os.makedirs(records)
            json.dump({"uc": case["use_case"], "outcome": case["expected_outcome"], "fix_rounds": 0, "seconds": 0},
                      open(os.path.join(records, "summary.json"), "w"))
            out = os.path.join(work, "graded", mode)
            subprocess.run([sys.executable, os.path.join(HERE, "grade.py"), case_id, project, source, out,
                            "--variant", mode], check=True, stdout=subprocess.DEVNULL)
            row = [json.loads(line) for line in open(os.path.join(out, "results.jsonl"))
                   if json.loads(line)["prompt_id"] == case_id][-1]
            want = 1 if mode == "oracle" else 0
            ok = row["grade"]["pass"] == want
            failures += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {case_id:16} {mode:6} pass={row['grade']['pass']} "
                  + " ".join(f"{k}={v}" for k, v in row["grade"].items() if k != "pass"))
            if not ok:
                for k, v in row["explanation"].items():
                    print(f"       {k}: {v[:400]}")
    print("selfcheck " + ("passed" if not failures else f"failed: {failures}"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
