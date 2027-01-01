"""Profile registry and safe initial composition of Zim notebooks."""
import json
from pathlib import Path
import re
import shutil
import tempfile

from dependencies import HASHES, cached, prepare

ROOT = Path(__file__).resolve().parent
PROFILES = json.loads((ROOT / "profiles.json").read_text())
for field in ("folder", "launcher"):
    values = [p[field] for p in PROFILES.values()]
    if len(set(values)) != len(values) or not all(re.fullmatch(r"[a-zA-Z0-9_-]+", v) for v in values):
        raise ValueError(f"Duplicate or invalid {field}")


def template(profile):
    return ROOT / profile["source"]


def destination(profile):
    return Path.home() / "Agents" / profile["folder"]


def skill_path(profile, name):
    if name in HASHES:
        return cached(name)
    local = template(profile) / ".agents/skills" / name
    return local if local.is_dir() else ROOT / "Zim/.agents/skills" / name


def add_skills(profile):
    book = destination(profile)
    target = book / '.agents/skills'
    if (not (book/'notebook.zim').is_file() or not target.is_dir()
            or any(p.is_symlink() for p in (book, target.parent, target))):
        raise SystemExit(f"Проверьте папку тетради и навыков: {book}")
    prepare([name for name in profile['skills'] if not (target/name).exists()])
    for name in profile['skills']:
        dest = target / name
        if dest.exists() or dest.is_symlink():
            continue
        with tempfile.TemporaryDirectory(dir=target) as tmp:
            stage = Path(tmp) / name
            shutil.copytree(skill_path(profile, name), stage,
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            stage.rename(dest)
        print(f"Добавлен навык {name}")


def install(profile):
    book = destination(profile)
    if book.is_symlink():
        raise SystemExit(f"Путь к тетради является ссылкой: {book}")
    if book.exists():
        print(f"Существующая тетрадь сохранена без изменений: {book}")
        return
    prepare(profile["skills"])
    book.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=book.parent) as tmp:
        stage = Path(tmp) / 'book'
        def ignore(folder, files):
            if Path(folder) == template(profile) / '.agents':
                return {'skills'}
            return {'.zim', '__pycache__'}

        shutil.copytree(template(profile), stage, ignore=ignore)
        target = stage / '.agents/skills'
        target.mkdir(parents=True, exist_ok=True)
        for name in profile["skills"]:
            shutil.copytree(skill_path(profile, name), target/name,
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        if not (stage/'opencode.json').exists():
            shutil.copyfile(ROOT/'Zim/opencode.json', stage/'opencode.json')
        stage.rename(book)
    print(f"Создана тетрадь {book}")


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", choices=PROFILES)
    parser.add_argument("operation", choices=["install", "settings", "add-skills"])
    args = parser.parse_args()
    p = PROFILES[args.profile]
    if args.operation == "install":
        install(p)
    elif args.operation == "add-skills":
        add_skills(p)
    else:
        print(destination(p), p["launcher"], p["title"], p["agent_title"],
              int(p.get("science", False)), sep="\n")
