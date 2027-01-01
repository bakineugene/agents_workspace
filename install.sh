#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-}" in
  --help|-h) echo "bash install.sh [--no-apt | --notebook-only | --check]"; exit 0 ;;
  ""|--no-apt|--notebook-only|--check) mode=${1:-full} ;;
  *) echo "Неизвестный параметр. См. --help" >&2; exit 2 ;;
esac
[[ $EUID != 0 ]] || { echo "Запустите без sudo от имени владельца тетради." >&2; exit 1; }
book="$HOME/Agents/Zim"
base="$HOME/.local/share/ferro"
bin="$HOME/.local/bin"
export PATH="$bin:$PATH"
if [[ $mode == --check ]]; then exec python3 check.py "$book" --full; fi
if [[ $mode != --notebook-only ]]; then
  [[ $(uname -sm) == 'Linux x86_64' ]] || { echo 'Нужна Ubuntu x86-64'; exit 1; }
  for flag in sse4_2 popcnt; do grep -qw "$flag" /proc/cpuinfo || { echo "CPU без $flag"; exit 1; }; done
fi
if [[ $mode == full ]]; then
  sudo apt-get update
  sudo apt-get install -y zim git python3-venv poppler-utils curl ca-certificates desktop-file-utils
fi
python3 check.py Zim
if [[ -e "$book" || -L "$book" ]]; then
  echo "Существующая тетрадь сохранена без изменений: $book"
  python3 check.py "$book"
else
  mkdir -p "$HOME/Agents"
  staging=$(mktemp -d "$HOME/Agents/.zim-install.XXXXXX")
  cp -R Zim/. "$staging/"
  mv -nT "$staging" "$book"
  [[ ! -e "$staging" ]]
fi
if [[ $mode == --notebook-only ]]; then exit 0; fi
mkdir -p "$base" "$bin" "$HOME/Sources"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
# Existing binaries take priority. A retry never overwrites a user's executable.
while read -r hash name url; do
  case $name in
    opencode) if ! grep -qw avx2 /proc/cpuinfo; then continue; fi ;;
    opencode-baseline) if grep -qw avx2 /proc/cpuinfo; then continue; fi ;;
  esac
  tool=${name%-baseline}
  if command -v "$tool" >/dev/null; then echo "Уже установлен: $tool"; continue; fi
  tgz="$tmp/$name.tgz"
  if [[ -n ${FERRO_CACHE:-} && -f "$FERRO_CACHE/$name.tgz" ]]; then
    cp "$FERRO_CACHE/$name.tgz" "$tgz"
  else
    curl -fsSL --retry 3 "$url" -o "$tgz"
  fi
  echo "$hash  $tgz" | sha512sum -c -
  mkdir "$tmp/$name"
  tar -xzf "$tgz" -C "$tmp/$name" --no-same-owner
  if [[ $tool == codex ]]; then
    dest="$base/codex-0.180.0"
    if [[ ! -e "$dest" ]]; then
      mv -T "$tmp/$name/package/vendor/x86_64-unknown-linux-musl" "$dest"
    fi
    for program in bin/codex-code-mode-host codex-path/rg bin/codex; do
      [[ -x "$dest/$program" ]]
      if [[ ! -e "$bin/${program##*/}" ]]; then ln -s "$dest/$program" "$bin/"; fi
    done
  else
    install -m755 "$tmp/$name/package/bin/opencode" "$bin/opencode"
  fi
done < cli.lock
codex --version
opencode --version

if [[ ! -x "$base/tools/bin/uv" ]]; then
  python3 -m venv "$base/tools"
  "$base/tools/bin/pip" install --only-binary=:all: uv==0.14.0
fi
uv="$base/tools/bin/uv"
py="$base/science/bin/python"
if [[ ! -x $py ]]; then "$uv" venv --python 3.12.16 "$base/science"; fi
"$py" -c 'import sys; assert sys.version_info[:2]==(3,12)'
"$uv" pip install --only-binary=:all: --python "$py" -r requirements.lock
"$uv" pip check --python "$py"

for repo in K-Dense-AI/scientific-agent-skills BaratiLab/materials-skills hongyu-yu/matsci-ai-skills; do
  name=${repo##*/}
  dest="$HOME/Sources/$name"
  rev=$(awk -F '\t' -v repo="$name" '$1==repo {print $3; exit}' Zim/.agents/science-index.tsv)
  [[ $rev =~ ^[0-9a-f]{40}$ ]]
  if [[ -e "$dest" ]]; then
    [[ $(git -C "$dest" rev-parse HEAD) == "$rev" ]] || { echo "Другая ревизия, каталог сохранён: $dest"; exit 1; }
    continue
  fi
  clone="$tmp/$name"
  git init -q "$clone"
  git -C "$clone" remote add origin "https://github.com/$repo.git"
  if [[ $name == scientific-agent-skills ]]; then
    git -C "$clone" config remote.origin.promisor true
    git -C "$clone" config remote.origin.partialclonefilter blob:none
    git -C "$clone" fetch --filter=blob:none --depth=1 origin "$rev"
    git -C "$clone" sparse-checkout init --no-cone
    { printf '/LICENSE*\n/README.md\n'; awk -F '\t' -v repo="$name" '$1==repo {print "/skills/"$2"/"}' Zim/.agents/science-index.tsv; } |
      git -C "$clone" sparse-checkout set --no-cone --stdin
  else
    git -C "$clone" fetch --depth=1 origin "$rev"
  fi
  git -C "$clone" checkout --detach "$rev"
  mv -T "$clone" "$dest"
done
apps="$HOME/.local/share/applications"
mkdir -p "$apps"
for tool in zim codex opencode; do
  file="$apps/ferro-zim-$tool.desktop"
  label="Codex — Тетрадь Zim"; icon=utilities-terminal; terminal=true
  if [[ $tool == opencode ]]; then label="OpenCode — Тетрадь Zim"; fi
  if [[ $tool == zim ]]; then
    label="Рабочая тетрадь"; icon=zim; terminal=false; file="$apps/ferro-zim.desktop"
    line="/usr/bin/zim \"$book\" Главная"
  else
    line="/usr/bin/env \"PATH=$bin:/usr/local/bin:/usr/bin:/bin:/snap/bin\" \"$(command -v "$tool")\""
  fi
  [[ ! -e $file ]] || continue
  cat > "$tmp/launcher.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=$label
Path=$book
Exec=$line
Icon=$icon
Terminal=$terminal
Categories=Office;
DESKTOP
  desktop-file-validate "$tmp/launcher.desktop"
  cp -n "$tmp/launcher.desktop" "$file"
done
if [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]]; then zim --index "$book"; fi
python3 check.py "$book" --full
echo "Готово. Откройте «Рабочая тетрадь» в меню приложений."
