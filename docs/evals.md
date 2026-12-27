<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Running the evals

For maintainers. The plugins have eval scenarios in `evals/<plugin>/<scenario>/`: a task (`task.md`), a fixture
project, and a rubric (`criteria.json`, 100 points). Run a plugin's scenarios after changing one of its skills, to see
whether the skill still does what the rubric asks, and how much better than an agent without the plugins. The
Werkstatt as a whole has an eval of its own: [Measuring the Werkstatt](werkstatt-eval.md).

They run with `claude plugin eval` of Claude Code, on your own Claude plan or API key. They run on a pull request
that bumps a plugin's version (below), never on a push to `main`: each scenario is a full agent session, and a
construction chain scenario costs about $4 with the baseline.

## On a pull request that bumps a version

**Run evals** also runs on every pull request. `scripts/eval_plan.py` plans it:

- **Which plugins:** those whose version in the root `plugin.json` differs from the merge base. A pull request that
  bumps no version starts no paid run.
- **Which scenarios:** only those the pull request's changes reach. A changed skill runs its own scenarios (a
  scenario belongs to the longest skill name it starts with), and those of every skill that names one of its changed
  scripts, transitively: a change to `validate_use_case.py` also runs `/spec-review` and `/next`, through
  `spec_lint.py`. A changed agent runs the scenarios of the coverage skills, a changed `rules/` or MCP configuration
  every scenario of the plugin, a changed scenario itself. README, NOTICE, LICENSE, and the manifests reach nothing.
- **Only the bumped plugin's own scenarios.** A change to a layer skill does not rerun the `aiup-core` chain
  scenarios that load it; start those by hand.
- **Each push** cancels the run of the previous one and plans the whole pull request again, but starts nothing when
  the push itself reaches none of the planned scenarios (a typo in a README after the bump).
- **Settings:** one run per scenario, `ablation: none`, `min_score` 0.8, `claude-opus-5-5`, and a cost ceiling of $40
  per plugin, or the repository variable `EVAL_PR_MAX_COST_USD`. A ceiling reached fails the job as partial.
- **Forks:** secrets do not reach a pull request from a fork, so it gets no evals; start them by hand after review.

To make a failing eval block the merge, require the check **Run evals / result** in the branch protection of `main`.
It passes when nothing was planned and fails when an eval failed or was cancelled. The per-plugin jobs are named
`eval <plugin>` and change from one pull request to the next, so they cannot be required themselves.

To see the plan before you push: `python3 scripts/eval_plan.py --base origin/main --head HEAD`.

## In GitHub Actions

Start the workflow **Run evals** (`.github/workflows/run-evals.yml`) under *Actions → Run evals → Run workflow*. It
needs one repository secret, set once under *Settings → Secrets and variables → Actions → New repository secret*:

- **`CLAUDE_CODE_OAUTH_TOKEN`**, with a Claude subscription (Pro, Max, Team, Enterprise). Run `claude setup-token`
  on your machine, sign in, and paste the token it prints. The runs count against the subscription's usage limits;
  a limit reached in the middle ends the remaining runs with an error, and the job fails.
- **`ANTHROPIC_API_KEY`**, with API billing, from the Claude Console. The runs are billed per token.

With both set, the API key is used. The dollar figures in the result are list-price estimates either way, and
`max_cost_usd` caps that estimate.

| Input          | Default           | Meaning                                                                            |
|----------------|-------------------|------------------------------------------------------------------------------------|
| `plugin`       |                   | The plugin whose scenarios run                                                     |
| `cases`        | all               | A name glob, such as `use-case-implement-chain-*` or `open-questions-*`            |
| `runs`         | `1`               | Runs per scenario and arm; use 3 to tell a change from noise                       |
| `min_score`    | `0.8`             | A scenario below this score with the plugins fails the job                         |
| `max_cost_usd` | `20`              | No new run starts once the estimate reaches it; the job then fails as partial      |
| `model`        | `claude-opus-5-5` | The model of the agent under test; keep it fixed to compare runs                   |
| `ablation`     | `with-without`    | `none` skips the runs without the plugins and halves the cost, but gives no delta  |
| `more_plugins` |                   | Further plugins, separated by spaces, run one after another after `plugin`         |

Start one dispatch at a time: the workflow keeps one run waiting, and a second dispatch cancels the waiting one.
Name several plugins in one dispatch with `more_plugins` instead; `cases`, `runs`, and `max_cost_usd` apply to each.

The job summary shows the table of scores. The artifact `eval-<plugin>-<run>` holds `eval-result.json`, the HTML
report with every grader's verdict, and `runs/<case>/<arm>-<n>/` with each run's `trace.jsonl` and workspace
(`session-log.md` and the files the agent wrote; `scripts/collect_plugin_eval_runs.py` copies them from the
`--keep-temp` scaffolds, and prints each `session-log.md` into the job log, with the agent's writes for a run that failed a regex grader). A run
whose tool call the safety classifier refused to run is reported invalid, not as a low score: rerun it. Read those before changing a grader or
a skill.

`aiup-core` has 54 scenarios; run it with a `cases` glob, not as a whole. The other plugins have 1 to 15;
`aiup-efcore`, `aiup-dotnet`, and `aiup-blazor` have none yet.

## On your machine

Claude Code 2.1.330 or later, from the repository root:

```sh
python3 scripts/build_plugin_evals.py aiup-core
claude plugin eval . --eval-dir build/plugin-evals/aiup-core/evals --case 'open-questions-*' \
  --scaffold --trust-plugin --allow-tools Write Edit Bash \
  --runs 1 -j 1 --threshold 0.8 --no-publish --max-cost-usd 5 --json build/eval-result.json
python3 scripts/check_plugin_eval_result.py build/eval-result.json --min-score 0.8
```

- The first command writes the cases to `build/plugin-evals/` (never committed). Rerun it after changing a scenario.
- The eval runs against `.`, the repository root, because every plugin a case loads must lie under its target.
- `--scaffold` runs each case's `fixture.sh`, which copies the fixture project into the workspace and then runs the
  scenario's `setup` commands (`scenario.json`), before the agent starts. Put there what the agent's shell cannot
  do: it runs in Claude Code's sandbox, which cannot create `.git` in the workspace, so a Git history to compare
  with (`release-notes-*`) is restored by `setup`, not by the task.
- Keep `-j 1`. Parallel runs have hung in API retries until the one-hour timeout.
- Leave out `--json` to watch progress and see each grader's verdict in the terminal. `--keep-temp` keeps the
  workspaces, to look at what the agent wrote.

## Reading the result

`check_plugin_eval_result.py` prints one row per scenario: the score with the plugins, without them, and the
difference. It fails when:

- a scenario scored below the minimum with the plugins;
- a run with the plugins ended on an error (a timeout, an API error): its score counts for nothing;
- the cost ceiling stopped the run, or skipped the llm graders of a run.

A run *without* the plugins that ended on an error makes that baseline invalid; the table shows `–` and a note, and
the job still passes. Do not trust the exit code of `claude plugin eval` alone: runs that hung until their timeout
ended with exit 0.

The score of a partly graded scenario covers only its gradable points (the converter lists them); compare it only
with runs of the same graders.

A low score has two causes: the skill, or the grader. Open the HTML report, or run the scenario locally without
`--json`, and read the failed graders before changing the skill. An `llm` grader judges one file; criteria about code
are judged more reliably by hand graders.

## Changing a scenario

- `evals/<plugin>/` is the only source. Never edit `build/plugin-evals/`.
- A criterion about code gets hand graders in `evals/<plugin>/<scenario>/graders/`: `claude plugin eval` grader
  files with a `criterion:` line that names the checklist item; their weights add up to its points.
- An `llm` grader needs a file to judge. When the converter cannot tell which, the criterion gets no grader, and a
  scenario with fewer than 50 gradable points is not written; the converter lists both. Add hand graders, or a
  `focus.json` in the scenario: `{"<checklist item name>" or "*": "<workspace path>"}`, with `"session-log.md"` for
  what the agent said and `null` for not gradable. `*` stands for every item that names no file.
- `scripts/sync-eval-fixtures.sh --check` validates the hand graders, the rubric totals, and the copies of the layer
  skills; CI runs it. A `file_exists` grader with `exists: false` must not match a file of the fixture, and its glob
  uses only `*`, `**`, and `?`.
- A new plugin folder under `evals/` is also added to the `plugin` choice of `run-evals.yml`; the same check fails
  otherwise.

Why the scenarios look the way they do, how the converter maps them, and how hand graders are anchored:
[eval design](design/evals.md).
