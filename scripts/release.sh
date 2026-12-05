#!/bin/bash
# Release gate for Assaf Market Research. Run from the repo root on the built site folder (default: repo root).
set -e
SITE=${1:-/home/claude/site}  # build_uni.py and gate_all.py work on /home/claude/site
python3 scripts/build_uni.py
python3 gen/sources_census.py "$SITE"
python3 gen/conclusions_digest.py "$SITE"
python3 scripts/gate_consistency.py "$SITE"
for f in "$SITE"/*.html; do n=$(basename "$f" .html); [ "$n" = index ] && continue; python3 scripts/gate_all.py "$n"; done
echo RELEASE GATES PASSED
