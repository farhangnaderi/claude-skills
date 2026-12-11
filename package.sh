#!/usr/bin/env bash
# Build dist/<skill>.skill (a zip with the skill folder at its root) for upload to claude.ai.
#   ./package.sh            all skills
#   ./package.sh <name>     one skill
set -euo pipefail
REPO="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$REPO/dist"
names=("$@"); [ ${#names[@]} -eq 0 ] && names=($(ls "$REPO/skills"))
for name in "${names[@]}"; do
  [ -f "$REPO/skills/$name/SKILL.md" ] || { echo "no skills/$name/SKILL.md"; exit 1; }
  out="$REPO/dist/$name.skill"; rm -f "$out"
  (cd "$REPO/skills" && python3 - "$name" "$out" <<'PY'
import os, sys, zipfile
name, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(name):
        dirs[:] = [d for d in dirs if d not in ('__pycache__', '.git', 'evals')]
        for f in files:
            if not f.endswith(('.pyc', '.DS_Store')):
                z.write(os.path.join(root, f))
PY
  )
  echo "built $out"
done
