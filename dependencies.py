"""Resolve pinned skills into a content-addressed, project-local cache."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".skill-cache"
SOURCES = json.loads((ROOT / "skills.lock").read_text())
HASHES = {name: digest for repo in SOURCES for name, digest in repo["skills"].items()}


def digest(folder):
    result = hashlib.sha256()
    if folder.is_symlink():
        raise ValueError(folder)
    for path in sorted(folder.rglob("*")):
        if path.is_symlink():
            raise ValueError(path)
        if path.is_file():
            result.update(path.relative_to(folder).as_posix().encode() + b"\0")
            result.update(hashlib.sha256(path.read_bytes()).digest())
    return result.hexdigest()


def cached(name, cache=CACHE):
    return cache / HASHES[name] / name


def verify(name, folder):
    if digest(folder) != HASHES[name]:
        raise SystemExit(f"Неверная контрольная сумма {name}. Проверьте {folder} и skills.lock.")


def fetch(repo, names):
    if os.getenv("SKILLS_OFFLINE") == "1" or (CACHE / "OFFLINE").exists():
        raise SystemExit(f"Нет навыков в автономном комплекте: {', '.join(names)}")
    if not shutil.which("git"):
        raise SystemExit("Для загрузки навыков установите Git или используйте автономный ZIP.")
    CACHE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        work = Path(tmp) / "repo"
        work.mkdir()
        def git(*args):
            subprocess.run(["git", *args], cwd=work, check=True)

        print(f"Загрузка {repo['url']} @ {repo['commit']}", flush=True)
        git("init", "-q")
        git("remote", "add", "origin", repo["url"])
        git("config", "remote.origin.promisor", "true")
        git("config", "remote.origin.partialclonefilter", "blob:none")
        git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", repo["commit"])
        paths = {name: repo["path"].format(name=name) for name in names}
        if "." not in paths.values():
            git("sparse-checkout", "init", "--no-cone")
            git("sparse-checkout", "set", "--no-cone", "/" + repo["license"],
                *("/" + path + "/" for path in paths.values()))
        git("checkout", "-q", "--detach", repo["commit"])
        if "patch" in repo:
            git("apply", "--unidiff-zero", str(ROOT / repo["patch"]))
        for name, path in paths.items():
            stage = Path(tmp) / name
            shutil.copytree(work / path, stage, symlinks=True,
                            ignore=shutil.ignore_patterns(".git", *repo.get("exclude", [])))
            shutil.copyfile(work / repo["license"], stage / repo["license_as"])
            verify(name, stage)
            dest = cached(name)
            dest.parent.mkdir(exist_ok=True)
            if not dest.exists():
                stage.rename(dest)


def prepare(names):
    for repo in SOURCES:
        selected = [name for name in repo["skills"] if name in names]
        missing = [name for name in selected if not cached(name).exists()]
        if missing:
            fetch(repo, missing)
        for name in selected:
            verify(name, cached(name))


def bundle(destination):
    prepare(HASHES)
    for name in HASHES:
        shutil.copytree(cached(name), cached(name, destination))
    (destination / "OFFLINE").touch()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", type=Path)
    args = parser.parse_args()
    if args.bundle:
        bundle(args.bundle)
    else:
        prepare(HASHES)
