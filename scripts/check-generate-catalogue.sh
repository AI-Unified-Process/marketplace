#!/usr/bin/env bash
# Verify that the two shared implementations of the generate workflow agree with each other and with the skills on disk.
#
# The reusable GitHub workflow (.github/workflows/aiup-generate.yml) and the Bitbucket script (pipelines/aiup-generate.sh)
# mirror each other (docs/generate-workflow-versioning.md): the catalogue of allowed plugin/skill pairs, the skills whose
# run gets the specification diff or advances the status, and the plugin selection block are the same in both. A skill
# added to a plugin but not to the catalogue can never be run from the Studio, and one that is renamed leaves a dead
# entry behind; neither fails anywhere else. The blocks that do the work are the same in both as well, line for line
# between their `# >>> name` and `# <<< name` markers: the specification diff against the merge base, the blocking
# questions read through spec_lint.py, the status rank and the status write, and the report of spec-review for the
# Studio - a fix made in one implementation only fails here. Every skill on disk is either in the catalogue or listed
# below as one that is deliberately left out, and every skill of the catalogue is either in the list that gets the
# specification diff and in one that advances the status, or listed below as one that deliberately is not.
set -euo pipefail

cd "$(dirname "$0")/.."

python3 - <<'PY'
import glob, os, re, sys

WORKFLOW = ".github/workflows/aiup-generate.yml"
SCRIPT = "pipelines/aiup-generate.sh"
# Skills the Studio never runs: read-only audits other than spec-review and /next (a run that changes nothing has no result to
# propose), the question log (recording and answering need a person; spec_lint.py --report gives the overview), the
# architecture decisions and their tests (a decision, a new test library, and existing violations need a person), the Transition skills (acceptance needs people, release notes a
# Git baseline, and the user guide follows them as a release step, not a specification change), and the legacy
# Karibu test skill, superseded by browserless-test.
LEFT_OUT = {
    "aiup-core/next", "aiup-core/use-case-coverage", "aiup-core/test-case-coverage",
    "aiup-core/open-questions", "aiup-core/architecture-decision",
    "aiup-core/architecture-test",
    "aiup-core/user-guide", "aiup-core/acceptance-protocol", "aiup-core/release-notes",
    "aiup-vaadin-jooq/coverage-check", "aiup-angular-jpa/coverage-check", "aiup-blazor-dotnet/coverage-check",
    "aiup-vaadin-jooq/karibu-test",
}
# Catalogue skills whose run gets no specification diff: they write a document or a schema as a whole.
NO_DIFF = {
    "requirements", "entity-model", "use-case-diagram", "business-process", "use-case-spec", "test-case",
    "reverse-engineer", "stack", "spec-review", "flyway-migration", "ef-migration", "drizzle-migration",
}
# Skills with a specification diff whose run moves no status: one layer does not make a use case Implemented or
# Tested, and an end-to-end test follows a test case. Everything else with a diff must be in the implement or the
# test list of the status advance.
NO_STATUS = {
    "playwright-test", "test-case-implement", "vaadin-e2e-test", "playwright-e2e-test",
    "flyway-schema", "jooq-persistence", "jooq-persistence-test", "jpa-persistence", "jpa-persistence-test",
    "spring-service", "spring-service-test", "spring-rest", "spring-rest-test", "spring-client", "spring-client-test",
    "vaadin-flow-ui", "vaadin-flow-ui-test", "hilla-ui", "hilla-ui-test", "angular-ui", "angular-ui-test",
    "drizzle-schema", "drizzle-persistence", "drizzle-persistence-test",
    "nest-service", "nest-service-test", "nest-rest", "nest-rest-test", "nextjs-ui", "nextjs-ui-test",
    "shadleaf-e2e-test", "shadleaf-ui", "shadleaf-ui-test",
    "efcore-schema", "efcore-persistence", "efcore-persistence-test",
    "dotnet-client", "dotnet-client-test", "dotnet-service", "dotnet-service-test",
    "blazor-ui", "blazor-ui-test", "blazor-e2e-test",
}
# The blocks both implementations hold word for word, besides the plugin selection.
SHARED_BLOCKS = ("specification diff", "blocking questions", "status rank", "status write", "review report")
NOT_LAYER = {"aiup-core", "aiup-vaadin-jooq", "aiup-angular-jpa", "aiup-blazor-dotnet", "aiup-nestjs-nextjs"}
errors = 0


def error(message):
    global errors
    print(f"ERROR: {message}", file=sys.stderr)
    errors += 1


def catalogue(text):
    return re.findall(r"^\s*(aiup-[a-z0-9-]+/[a-z0-9-]+)\) ;;\s*$", text, re.M)


def skill_cases(text):
    """The patterns of every `case "$SKILL" in` block, in order, as sorted skill lists."""
    arms = []
    for block in re.findall(r'case "\$SKILL" in\n(.*?)\n\s*esac', text, re.S):
        body = "\n".join(re.sub(r"#.*", "", line) for line in block.splitlines())
        body = body.replace("\\\n", " ")
        for match in re.finditer(r"^\s*([a-z0-9-]+(?:\s*\|\s*[a-z0-9-]+)*)\s*\)", body, re.M):
            arms.append(sorted(re.split(r"\s*\|\s*", match.group(1).strip())))
    return arms


def selection(text, name="plugin selection"):
    match = re.search(rf"^[ \t]*# >>> {name}.*?^[ \t]*# <<< {name}", text, re.S | re.M)
    if not match:
        return None
    return [line.strip() for line in match.group(0).splitlines()]


workflow = open(WORKFLOW, encoding="utf-8").read()
script = open(SCRIPT, encoding="utf-8").read()

listed = catalogue(script)
if catalogue(workflow) != listed:
    only_workflow = sorted(set(catalogue(workflow)) - set(listed))
    only_script = sorted(set(listed) - set(catalogue(workflow)))
    error(f"the catalogues differ (only in {WORKFLOW}: {only_workflow or 'none'}; only in {SCRIPT}: "
          f"{only_script or 'none'}; or the order differs)")
for entry, count in ((e, listed.count(e)) for e in set(listed)):
    if count > 1:
        error(f"{SCRIPT}: catalogue lists {entry} {count} times")

if skill_cases(workflow) != skill_cases(script):
    error(f'the `case "$SKILL"` lists (specification diff, status advance) differ between {WORKFLOW} and {SCRIPT}')
else:
    # The lists agree with each other; do they agree with the catalogue? A new implement or test skill in the
    # catalogue but in neither list runs without its specification diff and never moves a status.
    arms = skill_cases(script)
    with_diff = [a for a in arms if "use-case-implement" in a and "use-case-test" in a]
    implement = [a for a in arms if "use-case-implement" in a and "use-case-test" not in a]
    test = [a for a in arms if "use-case-test" in a and "use-case-implement" not in a]
    if len(with_diff) != 1 or len(implement) != 1 or len(test) != 1:
        error(f'{SCRIPT}: expected one `case "$SKILL"` list for the specification diff, one for Implemented and '
              f"one for Tested (found {len(with_diff)}, {len(implement)}, {len(test)})")
    else:
        with_diff, with_status = set(with_diff[0]), set(implement[0]) | set(test[0])
        names = {entry.split("/")[1] for entry in listed}
        for skill in sorted(names - with_diff - NO_DIFF):
            error(f"{skill} is in the catalogue but not in the specification diff list of {SCRIPT} and {WORKFLOW}; "
                  f"add it there (or to NO_DIFF of this script)")
        for skill in sorted(with_diff - with_status - NO_STATUS):
            error(f"{skill} gets the specification diff but is in neither status list of {SCRIPT} and {WORKFLOW}; "
                  f"add it to the implement or the test list (or to NO_STATUS of this script)")
        for skill in sorted((with_diff | with_status | NO_DIFF | NO_STATUS) - names):
            error(f"{skill} is in a skill list of {SCRIPT} or of this script but not in the catalogue")
        for skill in sorted((with_diff & NO_DIFF) | (with_status & NO_STATUS) | (with_status - with_diff)):
            error(f"{skill} is listed two ways: with and without the specification diff or the status advance")

on_disk = {"/".join(p.split("/")[0:3:2]) for p in glob.glob("aiup-*/skills/*/SKILL.md")}
for entry in sorted(set(listed)):
    if entry not in on_disk:
        error(f"catalogue entry {entry} has no {entry.split('/')[0]}/skills/{entry.split('/')[1]}/SKILL.md")
for entry in sorted(on_disk - set(listed) - LEFT_OUT):
    error(f"{entry} is not in the catalogue of {SCRIPT}; add it there and to {WORKFLOW} (or to LEFT_OUT of this "
          f"script)")
for entry in sorted(LEFT_OUT & set(listed)):
    error(f"{entry} is in the catalogue and in LEFT_OUT of this script")

block = selection(script)
if block is None or selection(workflow) is None:
    error("the plugin selection block (# >>> plugin selection ... # <<< plugin selection) is missing")
elif selection(workflow) != block:
    error(f"the plugin selection block differs between {WORKFLOW} and {SCRIPT}")
else:
    text = "\n".join(block)
    mapping = re.search(r'layer_skills="(.*?)"', text, re.S)
    pairs = {tuple(p.split(":")) for p in mapping.group(1).split()} if mapping else set()
    layer_plugins = {os.path.dirname(p) for p in glob.glob("aiup-*/plugin.json")} - NOT_LAYER
    for plugin, skill in sorted(pairs):
        if plugin not in layer_plugins or not os.path.isfile(f"{plugin}/skills/{skill}/SKILL.md"):
            error(f"plugin selection: {plugin}:{skill} is not a skill of a layer plugin")
    for entry in sorted(e for e in on_disk if e.split("/")[0] in layer_plugins):
        if tuple(entry.split("/")) not in pairs:
            error(f"plugin selection: layer_skills lacks {entry.replace('/', ':')}")
    combined = set(re.findall(r"(aiup-[a-z0-9-]+)/\*", text)) - {"aiup-core"}
    if combined != NOT_LAYER - {"aiup-core"}:
        error(f"plugin selection: the combined stack plugins are {sorted(combined)}, expected "
              f"{sorted(NOT_LAYER - {'aiup-core'})}")

# The block is run, not only compared: both copies being identically wrong passes every check above. /stack writes
# the Skill and Test skill columns of the Layers table bare and the Integration layer table in backticks, and the
# selection must find the skills in both forms - the same plugins the Werkstatt takes from the same stack file.
if block is not None and selection(workflow) == block:
    import subprocess, tempfile
    STACK = """# Stack

## Layers

| Layer       | Technology  | Skill            | Test skill            |
|-------------|-------------|------------------|-----------------------|
| Migration   | Flyway      | flyway-schema    | –                     |
| Persistence | jOOQ        | jooq-persistence | jooq-persistence-test |
| Service     | Spring Boot | spring-service   | spring-service-test   |
| API         | –           | –                | –                     |

## Integration layer

| Entry layer | Test skill            |
|-------------|-----------------------|
| Service     | `spring-service-test` |
"""
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, "docs", "architecture"))
        stack = os.path.join(root, "docs", "architecture", "stack.md")
        with open(stack, "w", encoding="utf-8") as handle:
            handle.write(STACK)
        body = "\n".join(line for line in block)
        run = subprocess.run(["bash", "-c", "set -euo pipefail\n" + body + '\necho "RESULT $plugins"'], cwd=root,
                             env={**os.environ, "PLUGIN": "aiup-core", "SKILL": "use-case-implement"},
                             capture_output=True, text=True)
        got = sorted(next((l[7:].split() for l in run.stdout.splitlines() if l.startswith("RESULT ")), []))
        want = sorted(["aiup-core", "aiup-flyway", "aiup-jooq", "aiup-spring-boot"])
        if got != want:
            error(f"plugin selection: a stack file with bare skill names selects {got}, expected {want} "
                  f"({run.stderr.strip()[-200:]})")
        werkstatt = subprocess.run(
            [sys.executable, "pipelines/werkstatt/werkstatt.py", "plugins", "--catalog",
             "aiup-core/skills/stack/references/layer-catalog.md", "--stack", stack],
            capture_output=True, text=True)
        if sorted(werkstatt.stdout.split()) != got:
            error(f"plugin selection: the generate workflow selects {got}, the Werkstatt "
                  f"{sorted(werkstatt.stdout.split())} for the same stack file")

# The report of spec-review is read by the Studio from the log, and the diff, the question check and the status
# advance decide what a run builds and claims; both implementations must hold the same blocks.
for name in SHARED_BLOCKS:
    shared = selection(script, name)
    if shared is None or selection(workflow, name) is None:
        error(f"the {name} block (# >>> {name} ... # <<< {name}) is missing")
    elif selection(workflow, name) != shared:
        error(f"the {name} block differs between {WORKFLOW} and {SCRIPT}")
# What the blocks must not fall back to: the tip of the default branch as the base of the diff, and a parser of
# open_questions.md of their own next to spec_lint.py.
for path, text in ((WORKFLOW, workflow), (SCRIPT, script)):
    if re.search(r"git diff\s+FETCH_HEAD\b", text):
        error(f"{path}: the specification diff is taken against FETCH_HEAD, the tip of the default branch; diff "
              f"against the merge base")
    if re.search(r"\*\*(Blocking|Element):", text):
        error(f"{path}: parses docs/open_questions.md itself; read the blocking questions through spec_lint.py")

if errors:
    sys.exit(1)
print(f"generate catalogue consistent: {len(listed)} plugin/skill pairs, identical in both implementations")
PY
