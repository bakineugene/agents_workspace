"""Profile smoke tests for the installer, run as an ordinary user."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

from notebooks import PROFILES, ROOT
from dependencies import HASHES, verify

with tempfile.TemporaryDirectory() as home:
    for key, profile in PROFILES.items():
        cmd = ['bash', 'install.sh', '--notebook-only']
        if key != 'ferro':
            cmd.extend(['--profile', key])
        book = Path(home)/'Agents'/profile['folder']
        for attempt in range(2):
            subprocess.run(cmd, cwd=ROOT, env=dict(os.environ, HOME=home), check=True)
            index = book/'Главная.txt'
            if not attempt:
                index.write_text(index.read_text()+'\nЛичная запись\n')
            assert index.read_text().endswith('Личная запись\n')
        assert {p.parent.name for p in (book/'.agents/skills').glob('*/SKILL.md')} == set(profile['skills'])
        for name in set(profile['skills']) & HASHES.keys():
            verify(name, book/'.agents/skills'/name)
        if key == 'electronics':
            skills = book/'.agents/skills'
            assert (skills/'kicad/scripts/analyze_schematic.py').is_file()
            assert (skills/'kicad-schematic-review/scripts/extract_kicad_sch.py').is_file()
            (skills/'kicad').rename(Path(home)/'original-kicad')
            (skills/'avr-simavr').rename(Path(home)/'original')
            local = skills/'stm32-review/SKILL.md'
            local.write_text('Личная правка')
            subprocess.run(['python3', 'notebooks.py', key, 'add-skills'], cwd=ROOT,
                           env=dict(os.environ, HOME=home), check=True)
            verify('kicad', skills/'kicad')
            assert local.read_text() == 'Личная правка'
            assert (skills/'avr-simavr/SKILL.md').read_bytes() == (Path(home)/'original/SKILL.md').read_bytes()
            assert index.read_text().endswith('Личная запись\n')
        if key in ('general', 'electronics'):
            for page in book.rglob('*.txt'):
                for link in re.findall(r'\[\[:([^|\]]+)', page.read_text()):
                    assert (book/(link.replace(':', '/')+'.txt')).is_file(), (page, link)
