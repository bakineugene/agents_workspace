"""Read-only checks for the packaged or installed notebook."""
import argparse
import csv
import hashlib
from pathlib import Path
import shutil
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("notebook", type=Path, nargs="?", default=Path("Zim"))
parser.add_argument("--full", action="store_true")
args = parser.parse_args()
book = args.notebook.resolve()
home = Path.home()

def require(condition, message):
    if not condition:
        raise SystemExit(f"Ошибка проверки: {message}")

def run(*command):
    subprocess.run(command, check=True, cwd=book)

for name in ['notebook.zim','AGENTS.md','Главная.txt','Навыки.txt','opencode.json',
             'Промпты/Новинки.txt','.agents/skills/ferro-news/scripts/search.py']:
    require((book/name).is_file(), name)
names = """ferro-news ferro-paper citation-management literature-review
scientific-critical-thinking statistical-analysis pymatgen design-of-experiments
causal-inference-root-cause materials-skills-guide""".split()
for name in names:
    p = book/'.agents/skills'/name/'SKILL.md'
    require(p.is_file() and f'name: {name}' in p.read_text(encoding="utf-8"), p)
with (book/'.agents/science-index.tsv').open(encoding="utf-8") as stream:
    rows = list(csv.DictReader(stream, delimiter='\t'))
require(len({(r['repo'],r['directory']) for r in rows}) == 80, "каталог навыков")
for line in Path(__file__).with_name('pdf.sha256').read_text().splitlines():
    digest, path = line.split('  ',1)
    require(hashlib.sha256((book/path).read_bytes()).hexdigest() == digest, path)
print("Тетрадь, 10 навыков, каталог 80 инструкций и 3 PDF проверены.", flush=True)
if args.full:
    for r in rows:
        path = home/'Sources'/r['repo']/'skills'/r['directory']/'SKILL.md'
        require(path.is_file(),path)
    for repo in {r['repo'] for r in rows}:
        rev = subprocess.check_output(['git','-C',home/'Sources'/repo,'rev-parse','HEAD'],text=True).strip()
        require(all(r['commit']==rev for r in rows if r['repo']==repo),repo)
    for name in ['codex','opencode']:
        run(name,'--version')
    for name in ['zim','pdftotext','pdfinfo','pdftoppm']:
        require(shutil.which(name),name)
    for suffix in ['','-codex','-opencode']:
        run('desktop-file-validate',home/f'.local/share/applications/ferro-zim{suffix}.desktop')
    run(home/'.local/share/ferro/science/bin/python','-c',
        'import scipy.stats,pingouin,requests; from pymatgen.core import Composition; '
        'assert 0.665 < Composition("FeSi").get_wt_fraction("Fe") < 0.666')
    print("Репозитории, приложения, ярлыки и научное окружение проверены.")
