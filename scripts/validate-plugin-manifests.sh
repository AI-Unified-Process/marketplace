#!/usr/bin/env bash
# Checks that each plugin's Agent Plugins manifests (plugin.json, mcp.json — agent-plugins.org)
# stay consistent with the Claude Code manifests (.claude-plugin/plugin.json, .mcp.json).
set -euo pipefail

cd "$(dirname "$0")/.."

PLUGIN_SCHEMA="https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MCP_SCHEMA="https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"

fail=0
error() { echo "ERROR: $1" >&2; fail=$((fail + 1)); }

# A plugin missing from the release workflow never gets a GitHub release, and one missing from the marketplace is
# never installable in Claude Code; neither fails anywhere else.
publish=".github/workflows/release.yml"
publish_matrix=$(sed -n '/plugin: \[/,/\]/p' "$publish" | tr -d '[],' | tr -s ' \n' '\n\n')
# The entries of on.push.paths, uncommented list items only: a commented-out "# - 'aiup-x/**'" publishes nothing.
publish_paths=$(sed -n "/^ *paths:/,/^ *[a-z_-]*:[^']*\$/p" "$publish" | sed -n "s/^ *- *'\([^']*\)' *\(#.*\)\{0,1\}\$/\1/p")

for dir in aiup-*/; do
  plugin="${dir%/}"
  root="$plugin/plugin.json"
  claude="$plugin/.claude-plugin/plugin.json"
  marketplace=".claude-plugin/marketplace.json"
  root_mcp="$plugin/mcp.json"
  claude_mcp="$plugin/.mcp.json"

  fail_before=$fail
  missing=0
  for f in "$root" "$claude" "$marketplace" "$root_mcp" "$claude_mcp"; do
    if [ ! -f "$f" ]; then
      error "$f is missing"
      missing=1
    fi
  done
  [ "$missing" -eq 0 ] || continue

  [ "$(jq -r '."$schema"' "$root")" = "$PLUGIN_SCHEMA" ] || error "$root: \$schema must be $PLUGIN_SCHEMA"
  [ "$(jq -r '."$schema"' "$root_mcp")" = "$MCP_SCHEMA" ] || error "$root_mcp: \$schema must be $MCP_SCHEMA"

  name=$(jq -r .name "$claude")
  [ "$name" = "$plugin" ] || error "$claude: name must be the plugin directory name $plugin, not $name"
  [ "$(jq -r .name "$root")" = "$name" ] || error "$root: name must be $name (from $claude)"

  version=$(jq -r .version "$claude")
  # A version missing from both files would compare equal ("null" = "null") and publish nothing.
  printf '%s\n' "$version" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$' || error "$claude: version must be MAJOR.MINOR.PATCH, not $version"
  [ "$(jq -r .version "$root")" = "$version" ] || error "version mismatch: $root has $(jq -r .version "$root"), $claude has $version"

  description=$(jq -r .description "$claude")
  [ "$(jq -r .description "$root")" = "$description" ] || error "$root: description must match $claude"

  marketplace_count=$(jq --arg name "$name" '[.plugins[] | select(.name == $name)] | length' "$marketplace")
  [ "$marketplace_count" -eq 1 ] || error "$marketplace: expected exactly one entry for $name"
  marketplace_description=$(jq -r --arg name "$name" '.plugins[] | select(.name == $name) | .description' "$marketplace")
  [ "$marketplace_description" = "$description" ] || error "$marketplace: description for $name must match $claude"

  jq -e --arg name "$name" --arg source "./$plugin" 'any(.plugins[]; .name == $name and .source == $source)' \
    "$marketplace" > /dev/null || error "$marketplace: no entry for $name with source ./$plugin"
  printf '%s\n' "$publish_matrix" | grep -qx "$plugin" || error "$publish: $plugin is missing from the job matrix"
  printf '%s\n' "$publish_paths" | grep -qxF -- "$plugin/**" || error "$publish: '$plugin/**' is missing from on.push.paths"

  # A dependency on a plugin that does not exist, or on a version above the one in this repository, passes
  # everywhere else and breaks every install: Claude Code cannot resolve it. Only the Claude Code manifest
  # carries dependencies (the Agent Plugins manifest has no such field).
  [ "$(jq 'has("dependencies")' "$root")" = false ] || error "$root: dependencies belong in $claude only"
  jq -e '(.dependencies // []) | type == "array" and all(.[]; type == "object" and (.name | type == "string") and (.version | type == "string"))' \
    "$claude" > /dev/null || error "$claude: dependencies must be a list of {name, version}"
  while IFS=$'\t' read -r dep_name dep_constraint; do
    [ -n "$dep_name" ] || continue
    dep_manifest="$dep_name/.claude-plugin/plugin.json"
    if [ "$dep_name" = "$plugin" ]; then
      error "$claude: depends on itself"
    elif [ ! -f "$dep_manifest" ]; then
      error "$claude: dependency $dep_name is not a plugin of this marketplace"
    elif ! printf '%s\n' "$dep_constraint" | grep -Eq '^>=[0-9]+\.[0-9]+\.[0-9]+$'; then
      error "$claude: dependency $dep_name has the constraint '$dep_constraint'; this check knows only >=MAJOR.MINOR.PATCH"
    else
      dep_version=$(jq -r .version "$dep_manifest")
      # jq compares arrays element by element, so [3,16,0] >= [3,7,0]
      jq -en --arg have "$dep_version" --arg want "${dep_constraint#>=}" \
        '($have | split(".") | map(tonumber)) >= ($want | split(".") | map(tonumber))' > /dev/null ||
        error "$claude: requires $dep_name $dep_constraint, but $dep_manifest is at $dep_version"
    fi
  done < <(jq -r '(.dependencies // [])[]? | objects | [.name // "", .version // ""] | @tsv' "$claude" 2>/dev/null)

  # The "agents" field replaces Claude Code's scan of agents/: a file it does not name is never loaded.
  if jq -e 'has("agents")' "$claude" > /dev/null; then
    listed=$(jq -r '.agents | if type == "array" then .[] else . end' "$claude")
    while IFS= read -r agent; do
      [ -f "$plugin/$agent" ] || error "$claude: agents names $agent, which is not a file"
    done <<< "$listed"
    for agent in "$plugin"/agents/*.md; do
      [ -f "$agent" ] || continue
      printf '%s\n' "$listed" | grep -qxF "./${agent#"$plugin"/}" || error "$claude: agents does not name ./${agent#"$plugin"/}"
    done
  fi

  # A "rules" directory declared in a manifest that does not exist ships no rules.
  for manifest in "$root" "$claude"; do
    rules=$(jq -r '.rules // empty | if type == "array" then .[] else . end' "$manifest")
    while IFS= read -r path; do
      [ -n "$path" ] || continue
      [ -e "$plugin/${path#./}" ] || error "$manifest: rules path $path does not exist in $plugin"
    done <<< "$rules"
  done

  # mcp.json must mirror .mcp.json, with Claude Code's "http" transport
  # expressed as the standard's "streamable-http".
  expected=$(jq -S '.mcpServers | map_values(if .type == "http" then .type = "streamable-http" else . end)' "$claude_mcp")
  actual=$(jq -S '.mcpServers' "$root_mcp")
  [ "$expected" = "$actual" ] || error "$root_mcp: mcpServers differ from $claude_mcp (after http -> streamable-http mapping)"

  [ "$fail" -ne "$fail_before" ] || echo "OK: $plugin ($version)"
done

[ "$fail" -eq 0 ]
