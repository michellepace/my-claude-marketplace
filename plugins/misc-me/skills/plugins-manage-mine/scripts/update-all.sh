#!/usr/bin/env bash
set -uo pipefail

claude plugin marketplace update </dev/null || echo "FAILED  marketplace refresh (see above)"

# @builtin plugins can't be updated
records=$(claude plugin list --json | jq -r '
  .[] | select(.id | endswith("@builtin") | not)
  | [.id, .scope, .version // "", .projectPath // ""] | join("|")' | sort -u) || exit 1

declare -A latest
moved=0 current=0 failed=0 missing=0
while IFS='|' read -r id scope version project; do
  [[ -n $id ]] || continue
  dir=${project:-$HOME}
  if [[ ! -d $dir ]]; then
    echo "MISSING $id  $dir"
    ((missing++))
    continue
  fi
  # Updates are slow, so skip installs already on the latest version
  if [[ -n $version && $version == "${latest[$id]:-}" ]]; then
    ((current++))
    continue
  fi
  # An update only covers the project it runs in. No -y: new commands need my approval
  result=$(cd "$dir" && claude plugin update "$id" --scope "$scope" --json </dev/null 2>/dev/null | tail -n 1)
  IFS='|' read -r outcome old new message < <(
    jq -r '[.updateOutcome // .outcome, .oldVersion, .newVersion, (.message // "" | gsub("\n"; " "))]
      | map(. // "") | join("|")' <<<"$result" 2>/dev/null
  )
  [[ $outcome != failed && -n $new ]] && latest[$id]=$new
  if [[ $outcome == up_to_date ]]; then
    ((current++))
  elif [[ $outcome != failed && -n $new && $old != "$new" ]]; then
    echo "MOVED   $id  ${project:-user}  $old -> $new"
    ((moved++))
  else
    echo "FAILED  $id  $dir  ${message:-no result}"
    ((failed++))
  fi
done <<<"$records"

echo "TALLY   $moved moved, $current already current, $failed failed, $missing missing project"
((failed == 0))
