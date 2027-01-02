#!/bin/bash
# usage: release.sh NEWNUM VERSION "message"
set -e
cd /home/claude/launchpad; git pull -q
M=/home/claude/work/mod/eternalsnow/src/main/resources
sed -i "s/\"version\":\"[0-9.]*\"/\"version\":\"$2\"/" $M/fabric.mod.json
cp /home/claude/work/sc/*.py /home/claude/work/sc/release.sh items-preview/blender/
rm -f eternalsnow-updated-new.zip
(cd /home/claude/work/mod && zip -qr /home/claude/launchpad/eternalsnow-updated-new.zip eternalsnow)
git rm -q eternalsnow-updated-v*.zip; mv eternalsnow-updated-new.zip eternalsnow-updated-v$1.zip
git add -A; git commit -qm "v$1: $3

Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01ES62LNuX64Lt7E91zkFf1C"
git push -q; sleep 15
gh api "repos/klyuchev2023-droid/launchpad/actions/workflows/build.yml/runs?per_page=1" --jq '.workflow_runs[0]|"\(.id) \(.run_number)"'
