#!/usr/bin/env bash
# Link every skill in ./skills into a Claude Code skills folder.
#   ./install.sh                     -> ~/.claude/skills (all your projects)
#   ./install.sh --project <path>    -> <path>/.claude/skills (one project)
#   ./install.sh --uninstall [--project <path>]
set -euo pipefail
REPO="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.claude/skills"; MODE=install
while [ $# -gt 0 ]; do
  case "$1" in
    --project) DEST="$(cd "$2" && pwd)/.claude/skills"; shift 2 ;;
    --uninstall) MODE=uninstall; shift ;;
    *) echo "unknown option $1"; exit 1 ;;
  esac
done
mkdir -p "$DEST"
for s in "$REPO"/skills/*/; do
  name="$(basename "$s")"; link="$DEST/$name"
  if [ "$MODE" = uninstall ]; then
    if [ -L "$link" ]; then rm "$link"; echo "removed $link"; fi
    continue
  fi
  if [ -e "$link" ] && [ ! -L "$link" ]; then
    echo "skip $name: $link exists and is not a link (move it away first)"; continue
  fi
  ln -sfn "${s%/}" "$link"; echo "linked $link -> ${s%/}"
done
