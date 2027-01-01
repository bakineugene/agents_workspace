#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $(git rev-parse --show-toplevel) == "$PWD" ]] || { echo 'Запустите из Git-копии проекта'; exit 1; }
[[ -z $(git status --porcelain) ]] || { echo 'Сначала проверьте изменения и создайте коммит.'; exit 1; }
python3 test_profiles.py
git archive --format=zip --prefix=ferroalloys-wiki/ -o ../ferroalloys-wiki.zip HEAD
cd ..
sha256sum ferroalloys-wiki.zip > ferroalloys-wiki.zip.sha256
python3 -m zipfile -t ferroalloys-wiki.zip
