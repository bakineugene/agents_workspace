#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $(git rev-parse --show-toplevel) == "$PWD" ]] || { echo 'Запустите из Git-копии проекта'; exit 1; }
[[ -z $(git status --porcelain) ]] || { echo 'Сначала проверьте изменения и создайте коммит.'; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
git archive --prefix=agents_workspace/ HEAD | tar -x -C "$tmp"
python3 dependencies.py --bundle "$tmp/agents_workspace/.skill-cache"
(
  cd "$tmp"
  PYTHONDONTWRITEBYTECODE=1 SKILLS_OFFLINE=1 python3 agents_workspace/test_profiles.py
  zip -q -r agents_workspace.zip agents_workspace
  python3 -m zipfile -t agents_workspace.zip
)
mv "$tmp/agents_workspace.zip" ../agents_workspace.zip
cd ..
sha256sum agents_workspace.zip > agents_workspace.zip.sha256
