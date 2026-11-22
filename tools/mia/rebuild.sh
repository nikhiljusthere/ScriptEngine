#!/bin/bash
# Re-crawl, splice the wiki's rendering of inline templates, re-index.
# The crawl restores raw wikitext, so `resolve-templates` must follow it every
# time; it runs until a pass finds no call left (an expansion can contain one).
# `--force` keeps the extraction rows: they are remapped onto the rebuilt graph.
#   tools/mia/rebuild.sh mia https://madeinabyss.fandom.com/wiki/Reg [--embed]
set -u
SERIES="${1:?series id}"; URL="${2:?any page of the wiki}"; EMBED="${3:-}"
SE="$(dirname "${BASH_SOURCE[0]}")/se"
"$SE" -m scriptengine.cli crawl --series "$SERIES" --start-url "$URL" --refresh 2>&1 | grep -E "Fetched|failed" | head -3
for pass in 1 2 3 4; do
  out="$("$SE" -m scriptengine.cli resolve-templates --series "$SERIES" 2>&1 | grep -A1 "inline templates" | tr '\n' ' ')"
  echo "$out"; case "$out" in *": 0 calls"*) break;; esac
done
if [ "$EMBED" = "--embed" ]; then "$SE" -m scriptengine.cli index --series "$SERIES" --force 2>&1 | tail -16
else "$SE" -m scriptengine.cli index --series "$SERIES" --no-embed --force 2>&1 | tail -16; fi
"$SE" -m scriptengine.cli chunk-containment --series "$SERIES" 2>&1 | sed -n 3,11p
